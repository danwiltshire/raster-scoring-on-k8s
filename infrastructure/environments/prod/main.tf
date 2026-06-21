data "aws_vpc" "this" {
  provider = aws.prod_eu_west_2

  filter {
    name   = "tag:Name"
    values = ["raster-scoring-*"]
  }
}

data "aws_subnets" "this" {
  provider = aws.prod_eu_west_2

  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.this.id]
  }

  filter {
    name = "tag:Name"
    values = [
      # Important that the EKS control plane goes into private subnets
      # with NAT Gateway or VPC endpoints for ECR, etc.
      "raster-scoring-shared-private-*",
    ]
  }
}

module "compute" {
  source = "../../modules/compute"

  providers = {
    aws = aws.prod_eu_west_2
  }

  vpc_id     = data.aws_vpc.this.id
  subnet_ids = data.aws_subnets.this.ids
  label      = "raster-scoring-${var.environment_name}"
}

module "wildcard_certificate" {
  source = "../../modules/dns_validated_certificate"

  providers = {
    aws = aws.prod_eu_west_2
  }

  domain_name = "*.danforge.net"
}
