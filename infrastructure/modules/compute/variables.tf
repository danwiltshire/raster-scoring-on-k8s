variable "vpc_id" {
  type        = string
  description = "ID of the VPC to deploy the EKS cluster into."
}

variable "subnet_ids" {
  type        = list(string)
  description = "IDs of the subnets for EKS nodes and control plane ENIs."
}

variable "label" {
  type        = string
  description = "A label used to identify resources, typically used as a prefix."
}
