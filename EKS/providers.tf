# EKS/providers.tf

terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
      # terraform-aws-modules/eks 20.x는 AWS provider 6.x에서 제거된
      # elastic_gpu_specifications 등을 사용하므로 5.x로 제한
      version = ">= 5.40, < 6.0"
    }
  }
}

provider "aws" {
  region = var.region
}
