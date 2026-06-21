locals {
  default_tags = {
    app  = "raster-scoring-on-k8s"
    env  = var.environment_name
    repo = "https://github.com/danwiltshire/raster-scoring-on-k8s"
  }
}

provider "aws" {
  profile = "admin"
  region  = "eu-west-2"
  alias   = "prod_eu_west_2"

  default_tags {
    tags = local.default_tags
  }
}
