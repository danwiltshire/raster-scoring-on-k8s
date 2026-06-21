# raster-scoring-on-k8s

A small project to self-teach basic Kubernetes concepts in AWS EKS.

![Raster Scoring Screenshot](./docs/images/raster_scoring_screenshot.png)

## Objectives

| Objective                          | Achieved |
| ---------------------------------- | -------- |
| Asynchronous raster score requests | ✅       |
| Auto-managed DNS entries           | ✅       |
| SSL certificates                   | ✅       |
| API routed on `/api/`              | ✅       |
| EKS Auto Mode managed by OpenTofu  | ✅       |
| Images hosted in ECR               | ✅       |
| Zero-downtime deployments          | ⚠️       |

## Future Objectives

| Objective                                 |
| ----------------------------------------- |
| Argo CD                                   |
| Complete zero-downtime deployments        |
| Use AWS-managed services e.g. Elasticache |
| Autoscaling based on custom metrics       |
| Manifest templating (Helm, Kustomize)     |

### Asynchronous raster score requests

Raster scoring is handled by a Celery worker pod, requested by an endpoint running
in FastAPI. The frontend polls `/jobs/[job_id]` endpoint until complete.

The celery worker pod must be able to communicate with Valkey, this is true by default
in Kubernetes unless network policies are configured.

### Auto-managed DNS entries

Using the `external-dns` addon with an EKS Pod Identity created using
[terraform-aws-modules/eks-pod-identity/aws](./infrastructure/modules/compute/main.tf#L25).

The controller synchronises changes to Route 53 and the record is created
by specifying the [external-dns.alpha.kubernetes.io/hostname](./manifests/ingress.yml#L15) annotation
on an Ingress resource.

```bash
# View logs
kubectl logs -n external-dns deploy/external-dns --tail=100 -f
```

### SSL certificates

Managing SSL certificates seemed a little challenging in EKS Auto Mode because
they're using a [customised variant](https://docs.aws.amazon.com/eks/latest/userguide/auto-configure-alb.html)
of the AWS Load Balancer Controller which does not support all the features of the
[open source variant](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/).

In the open source variant, you can use [Certificate Management](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/ingress/certificate_management/)
which can create ACM certificates automatically.

In EKS Auto Mode, the only option appears to be supplying certificate ARNs.
This could be challenging in self-service environments.

For this project, I created a [wildcard ACM certificate](./infrastructure/environments/prod/main.tf#L40).
The ARN could be passed to Kubernetes manifests using `templatefile()` but I'm not sure
how common this is in practice.

### API routed on `/api/`

I'm letting the underlying ALB perform [path-based routing](./manifests/ingress.yml#L28)
which works nicely. FastAPI must be given the [root path](./raster_scoring/api.py#L9)
so that API documentation and other features work correctly.

### EKS Auto Mode managed by OpenTofu

Surprisingly simple when using [terraform-aws-modules](./infrastructure/modules/compute/main.tf#L1).

The subnets provided to the EKS cluster are used for the control plane and
should generally be private. They are also used for image pulls so you'll want
a NAT Gateway or VPC endpoints if using ECR.

### Images hosted in ECR

EKS Auto Mode appears to be authenticated to ECR by default, unless that's something
defined in `terraform-aws-modules`.

### Zero-downtime deployments

I mostly achieved zero-downtime deployments after configuring a
[Pod Readiness Gate](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v3.4/deploy/pod_readiness_gate/).

This ensures targets are registered and healthy in a Target Group
before other targets are deregistered.

It's not perfect though, I noticed a few 504s during deployments which
may be resolved with a [Pod Disruption Budget](https://kubernetes.io/docs/tasks/run-application/configure-pdb/).

```bash
# Enable the pod readiness gate for the default namespace
kubectl label namespaces default eks.amazonaws.com/pod-readiness-gate-inject=enabled --overwrite=false

# Verify
kubectl label namespace default --list=true

# Check for Readiness Gates (may be <none> until triggered)
kubectl get pods -o wide

# Trigger a restart and run the previous command to check readiness gates.
kubectl rollout restart deployment api-deployment
```

## Developing

### Prerequisites

```bash
uv sync
pre-commit install
```

Then run this project using Docker Compose.

```bash
docker compose up --watch
```

🚀 You can now visit the application in your browser at http://localhost:3000/

## Infrastructure

Shared infrastructure will need to be deployed first which includes the VPC and ECR repo.

```bash
cd infrastructure/environments/shared
tofu apply
```

Followed by pushing the Docker images to ECR.

```bash
ACCOUNT_ID=123456789012
ECR_REPOSITORY_URI="${ACCOUNT_ID}.dkr.ecr.eu-west-2.amazonaws.com/raster-scoring-shared"

aws ecr get-login-password --region eu-west-2 | docker login --username AWS --password-stdin "${ACCOUNT_ID}.dkr.ecr.eu-west-2.amazonaws.com"

docker build -t "${ECR_REPOSITORY_URI}:api-latest" --platform linux/amd64 --file raster_scoring/Dockerfile .
docker push "${ECR_REPOSITORY_URI}:api-latest"

docker build -t "${ECR_REPOSITORY_URI}:frontend-latest" --platform linux/amd64 --file frontend/Dockerfile frontend
docker push "${ECR_REPOSITORY_URI}:frontend-latest"
```

And finally environment-specific compute resources.

```bash
cd infrastructure/environments/prod
tofu apply
```
