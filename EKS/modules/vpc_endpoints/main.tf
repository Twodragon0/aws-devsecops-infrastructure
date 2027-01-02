# modules/vpc_endpoints/main.tf

# 프라이빗 DNS를 켠 엔드포인트는 VPC에서 서비스당 하나만 만들 수 있다. 하나의 엔드포인트를 모든 프라이빗 서브넷에 연결한다.

resource "aws_vpc_endpoint" "eks_api" {
  service_name        = "com.amazonaws.${var.region}.eks"
  vpc_id              = var.vpc_id
  subnet_ids          = values(var.private_subnet_ids)
  security_group_ids  = var.security_group_ids
  private_dns_enabled = true
  vpc_endpoint_type   = "Interface"

  tags = merge(
    {
      Name = "eks-api-endpoint"
    },
    var.tags
  )
}

resource "aws_vpc_endpoint" "ecr_api" {
  service_name        = "com.amazonaws.${var.region}.ecr.api"
  vpc_id              = var.vpc_id
  subnet_ids          = values(var.private_subnet_ids)
  security_group_ids  = var.security_group_ids
  private_dns_enabled = true
  vpc_endpoint_type   = "Interface"

  tags = merge(
    {
      Name = "ecr-api-endpoint"
    },
    var.tags
  )
}

resource "aws_vpc_endpoint" "ecr_dkr" {
  service_name        = "com.amazonaws.${var.region}.ecr.dkr"
  vpc_id              = var.vpc_id
  subnet_ids          = values(var.private_subnet_ids)
  security_group_ids  = var.security_group_ids
  private_dns_enabled = true
  vpc_endpoint_type   = "Interface"

  tags = merge(
    {
      Name = "ecr-dkr-endpoint"
    },
    var.tags
  )
}
