module "networking" {
  source = "../../modules/networking"

  providers = {
    aws = aws.prod_eu_west_2
  }

  label = "raster-scoring-${var.environment_name}"
}

resource "aws_route53_zone" "private_zone" {
  provider      = aws.prod_eu_west_2
  name          = "int.danforge.net"
  force_destroy = true

  vpc {
    vpc_id = module.networking.vpc_id
  }
}

resource "aws_ecr_repository" "this" {
  provider             = aws.prod_eu_west_2
  name                 = "raster-scoring-${var.environment_name}"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}
