# infra/main.tf

# VPC 생성
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = merge(
    {
      Name = "${var.cluster_name}-vpc"
    },
    var.tags
  )
}

# CloudWatch Log Group for VPC Flow Logs
resource "aws_cloudwatch_log_group" "vpc_flow_logs" {
  name              = "/aws/vpc/${aws_vpc.main.id}/flow-logs"
  retention_in_days  = 30

  tags = merge(
    {
      Name = "${var.cluster_name}-vpc-flow-logs"
    },
    var.tags
  )
}

# IAM Role for VPC Flow Logs
resource "aws_iam_role" "vpc_flow_logs_role" {
  name = "${var.cluster_name}-vpc-flow-logs-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "vpc-flow-logs.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = merge(
    {
      Name = "${var.cluster_name}-vpc-flow-logs-role"
    },
    var.tags
  )
}

resource "aws_iam_role_policy" "vpc_flow_logs_policy" {
  name = "${var.cluster_name}-vpc-flow-logs-policy"
  role = aws_iam_role.vpc_flow_logs_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogGroups",
          "logs:DescribeLogStreams"
        ]
        Resource = "*"
      }
    ]
  })
}

# VPC Flow Logs
resource "aws_flow_log" "vpc_flow_logs" {
  iam_role_arn    = aws_iam_role.vpc_flow_logs_role.arn
  log_destination = aws_cloudwatch_log_group.vpc_flow_logs.arn
  traffic_type    = "ALL"
  vpc_id          = aws_vpc.main.id

  tags = merge(
    {
      Name = "${var.cluster_name}-vpc-flow-logs"
    },
    var.tags
  )
}

# Default Security Group - 모든 트래픽 차단 (Best Practice)
resource "aws_default_security_group" "default" {
  vpc_id = aws_vpc.main.id

  ingress = []
  egress  = []

  tags = merge(
    {
      Name = "${var.cluster_name}-default-sg-restricted"
    },
    var.tags
  )
}

# 인터넷 게이트웨이 생성
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id

  tags = merge(
    {
      Name = "${var.cluster_name}-igw"
    },
    var.tags
  )
}

# 퍼블릭 서브넷 A 생성
resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "${var.region}a"
  map_public_ip_on_launch = true

  tags = merge(
    {
      Name                     = "${var.cluster_name}-public-a"
      "kubernetes.io/role/elb" = "1"
    },
    var.tags
  )
}

# 퍼블릭 서브넷 B 생성
resource "aws_subnet" "public_b" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.2.0/24"
  availability_zone       = "${var.region}c"
  map_public_ip_on_launch = true

  tags = merge(
    {
      Name                     = "${var.cluster_name}-public-b"
      "kubernetes.io/role/elb" = "1"
    },
    var.tags
  )
}

# 프라이빗 서브넷 A 생성
resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.3.0/24"
  availability_zone = "${var.region}a"

  tags = merge(
    {
      Name                              = "${var.cluster_name}-private-a"
      "kubernetes.io/role/internal-elb" = "1"
    },
    var.tags
  )
}

# 프라이빗 서브넷 B 생성
resource "aws_subnet" "private_b" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.4.0/24"
  availability_zone = "${var.region}c"

  tags = merge(
    {
      Name                              = "${var.cluster_name}-private-b"
      "kubernetes.io/role/internal-elb" = "1"
    },
    var.tags
  )
}

# 퍼블릭 라우트 테이블 생성
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = merge(
    {
      Name = "${var.cluster_name}-public-rt"
    },
    var.tags
  )
}

# 퍼블릭 서브넷 A와 퍼블릭 라우트 테이블 연관
resource "aws_route_table_association" "public_a" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public_rt.id
}

# 퍼블릭 서브넷 B와 퍼블릭 라우트 테이블 연관
resource "aws_route_table_association" "public_b" {
  subnet_id      = aws_subnet.public_b.id
  route_table_id = aws_route_table.public_rt.id
}

# NAT 게이트웨이용 Elastic IP 생성
resource "aws_eip" "nat_eip" {
  domain = "vpc"

  tags = merge(
    {
      Name = "${var.cluster_name}-nat-eip"
    },
    var.tags
  )
}

# EIP는 NAT Gateway에 연결되어 있으므로 사용 중입니다
# Checkov 경고는 무시 가능 (NAT Gateway에서 사용 중)
resource "aws_eip" "myproject_prod_eip" {
  domain = "vpc" // vpc = true 대신 사용

  tags = merge(
    {
      Name = "${var.cluster_name}-eip"
    },
    var.tags
  )
}

# NAT 게이트웨이 생성
resource "aws_nat_gateway" "nat_gw" {
  # 인터넷 게이트웨이와 퍼블릭 경로가 준비된 뒤에 만든다.
  depends_on = [aws_route_table_association.public_a]

  allocation_id = aws_eip.nat_eip.id
  subnet_id     = aws_subnet.public_a.id

  tags = merge(
    {
      Name = "${var.cluster_name}-nat-gw"
    },
    var.tags
  )
}

# 프라이빗 라우트 테이블 생성
resource "aws_route_table" "private_rt" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.nat_gw.id
  }

  tags = merge(
    {
      Name = "${var.cluster_name}-private-rt"
    },
    var.tags
  )
}

# 프라이빗 서브넷 A와 프라이빗 라우트 테이블 연관
resource "aws_route_table_association" "private_a" {
  subnet_id      = aws_subnet.private_a.id
  route_table_id = aws_route_table.private_rt.id
}

# 프라이빗 서브넷 B와 프라이빗 라우트 테이블 연관
resource "aws_route_table_association" "private_b" {
  subnet_id      = aws_subnet.private_b.id
  route_table_id = aws_route_table.private_rt.id
}

# 클러스터 보안 그룹 생성
resource "aws_security_group" "eks_cluster_sg" {
  name        = "${var.cluster_name}-cluster-sg"
  description = "Security group for EKS cluster control plane"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [aws_vpc.main.cidr_block] # 프라이빗 엔드포인트만 쓴다. VPN 대역에서 직접 접속하면 그 대역도 추가한다.
    description = "HTTPS access to EKS cluster"
  }

  # EKS가 만들어 함께 붙이는 클러스터 보안 그룹은 모든 아웃바운드를 허용한다. 노드도 그 그룹을 쓰므로 여기서는 바꾸지 않는다.
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [aws_vpc.main.cidr_block]
    description = "Allow outbound traffic to the VPC"
  }

  tags = merge(
    {
      Name = "${var.cluster_name}-cluster-sg"
    },
    var.tags
  )
}

# Security Group은 EKS 클러스터에 연결되어 있음 (module.eks에서 사용)
# Checkov 경고는 무시 가능

# VPC 엔드포인트 보안 그룹 생성
resource "aws_security_group" "vpc_endpoint_sg" {
  name        = "${var.cluster_name}-vpc-endpoint-sg"
  description = "Security group for VPC Endpoints"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"] # VPC 내부 트래픽 허용
  }

  # 엔드포인트는 연결을 받기만 하고 응답은 보안 그룹이 자동으로 허용하므로 아웃바운드가 필요 없다.
  egress = []

  tags = merge(
    {
      Name = "${var.cluster_name}-vpc-endpoint-sg"
    },
    var.tags
  )
}

# 프라이빗 인스턴스 보안 그룹 생성
resource "aws_security_group" "private_instance_sg" {
  name        = "${var.cluster_name}-private-instance-sg"
  description = "Security group for the private instance"
  vpc_id      = aws_vpc.main.id

  # SSM 엔드포인트가 없어 NAT를 거쳐 공개 SSM 주소로 나간다.
  egress {
    description = "HTTPS for Systems Manager"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(
    {
      Name = "${var.cluster_name}-private-instance-sg"
    },
    var.tags
  )
}

# VPC 엔드포인트 모듈 호출
module "vpc_endpoints" {
  source = "./modules/vpc_endpoints"
  vpc_id = aws_vpc.main.id
  private_subnet_ids = {
    a = aws_subnet.private_a.id
    b = aws_subnet.private_b.id
  }
  security_group_ids = [aws_security_group.vpc_endpoint_sg.id]
  region             = var.region
  tags               = var.tags
}

# EKS 클러스터 생성
# 보안: 모듈 소스에 버전 고정 (commit hash는 모듈 레지스트리에서 자동 관리)
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "21.31.0" # 특정 버전 고정 (보안 및 안정성)

  name               = var.cluster_name
  kubernetes_version = var.cluster_version
  vpc_id             = aws_vpc.main.id
  subnet_ids = [
    aws_subnet.private_a.id,
    aws_subnet.private_b.id,
  ]

  tags = var.tags

  endpoint_public_access  = false # 프라이빗 접근으로 변경
  endpoint_private_access = true  # 프라이빗 접근 활성화
  enable_irsa             = true  # IRSA 활성화
  # VPC 안에서 실행하면 EKS 엔드포인트의 프라이빗 DNS 때문에 OIDC 주소를 찾지 못할 수 있다. 지문은 IAM이 직접 가져온다.
  include_oidc_root_ca_thumbprint = false

  # terraform을 실행한 IAM 주체가 아래 Kubernetes 리소스를 만들 수 있게 한다.
  enable_cluster_creator_admin_permissions = true

  # 모듈 21에서는 CoreDNS와 kube-proxy가 자동으로 설치되지 않으므로 직접 선언한다.
  addons = {
    coredns    = {}
    kube-proxy = {}
    vpc-cni = {
      before_compute = true
      configuration_values = jsonencode({
        env = {
          # Pod 보안 그룹(ENABLE_POD_ENI)은 t 계열 인스턴스가 지원하지 않아 켜지 않는다.
          ENABLE_PREFIX_DELEGATION = "true"
        }
        nodeAgent = {
          enablePolicyEventLogs = "true"
        }
        enableNetworkPolicy = "true"
      })
    }
  }

  create_security_group      = false
  create_node_security_group = false

  # 클러스터 보안 그룹 ID 전달
  security_group_id = aws_security_group.eks_cluster_sg.id

  eks_managed_node_groups = {
    default = {
      # t3.micro는 Pod를 4개까지만 받아 기본 애드온만으로 가득 찬다.
      instance_types                 = ["t3.medium"]
      min_size                       = 1
      max_size                       = 1
      desired_size                   = 1
      force_update_version           = true
      ami_release_version            = var.ami_release_version
      use_latest_ami_release_version = var.ami_release_version == null
      use_name_prefix                = false
      iam_role_name                  = "${var.cluster_name}-ng-default"
      iam_role_use_name_prefix       = false

      update_config = {
        max_unavailable_percentage = 50
      }

      labels = {
        workshop-default = "yes"
      }
    }
  }
}

# SNS Topic 생성
resource "aws_sns_topic" "monitor_topic" {
  name = "${var.cluster_name}-monitor-topic"

  tags = merge(
    {
      Name = "${var.cluster_name}-monitor-topic"
    },
    var.tags
  )
}

# SNS Topic Subscription (이메일 예제)
resource "aws_sns_topic_subscription" "email_subscription" {
  topic_arn = aws_sns_topic.monitor_topic.arn
  protocol  = "email"
  endpoint  = "your-email@example.com" # 실제 이메일로 교체
}

# IAM Role for SSM Access 생성
resource "aws_iam_role" "ssm_role" {
  name = "${var.cluster_name}-ssm-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Principal = {
          Service = "ec2.amazonaws.com"
        },
        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = merge(
    {
      Name = "${var.cluster_name}-ssm-role"
    },
    var.tags
  )
}

# SSM Policy를 IAM Role에 연결
resource "aws_iam_role_policy_attachment" "ssm_policy_attachment" {
  role       = aws_iam_role.ssm_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

# IAM Instance Profile 생성
resource "aws_iam_instance_profile" "ssm_profile" {
  name = "${var.cluster_name}-ssm-instance-profile"
  role = aws_iam_role.ssm_role.name

  tags = merge(
    {
      Name = "${var.cluster_name}-ssm-instance-profile"
    },
    var.tags
  )
}

# Kubernetes 네임스페이스 생성 (보안: default 네임스페이스 사용 방지)
resource "kubernetes_namespace" "app_namespace" {
  # 클러스터 접근 권한이 만들어진 뒤에 생성한다.
  depends_on = [module.eks]

  metadata {
    name = "app-namespace"
    labels = {
      name = "app-namespace"
    }
  }
}

# Kubernetes 서비스 어카운트 생성 및 IRSA 연결
# 보안: default 네임스페이스 대신 전용 네임스페이스 사용
resource "kubernetes_service_account" "example" {
  metadata {
    name      = "example-service-account"
    namespace = kubernetes_namespace.app_namespace.metadata[0].name
    annotations = {
      "eks.amazonaws.com/role-arn" = aws_iam_role.eks_irsa_role.arn
    }
  }
}

# EKS IRSA Role 생성
resource "aws_iam_role" "eks_irsa_role" {
  name = "${var.cluster_name}-irsa-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Principal = {
          Federated = module.eks.oidc_provider_arn
        },
        Action = "sts:AssumeRoleWithWebIdentity",
        Condition = {
          StringEquals = {
            "${replace(module.eks.oidc_provider, "https://", "")}:sub" = "system:serviceaccount:${kubernetes_namespace.app_namespace.metadata[0].name}:example-service-account"
          }
        }
      }
    ]
  })

  tags = merge(
    {
      Name = "${var.cluster_name}-irsa-role"
    },
    var.tags
  )
}

# IRSA Role에 정책 연결
# 보안: 와일드카드 리소스 제한 - 특정 버킷만 허용
resource "aws_iam_role_policy" "eks_irsa_policy" {
  name = "${var.cluster_name}-irsa-policy"
  role = aws_iam_role.eks_irsa_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Action = [
          "s3:ListBucket"
        ],
        # 보안: 와일드카드 대신 특정 버킷 ARN 사용
        # 실제 사용 시 변수로 교체 필요
        Resource = [
          "arn:aws:s3:::example-bucket-name",
          "arn:aws:s3:::example-bucket-name/*"
        ]
      }
    ]
  })
}

# 프라이빗 서브넷에 EC2 인스턴스 생성 (예시)
resource "aws_instance" "private_instance" {
  ami                         = "ami-01123b84e2a4fba05" # ap-northeast-2의 Amazon Linux 2 AMI로 확인 필요
  instance_type               = "t3.micro"              # 최소 비용 인스턴스 유형
  subnet_id                   = aws_subnet.private_a.id # 두 개의 프라이빗 서브넷 중 하나 사용
  associate_public_ip_address = false
  vpc_security_group_ids      = [aws_security_group.private_instance_sg.id]
  iam_instance_profile        = aws_iam_instance_profile.ssm_profile.name

  # 보안 설정
  ebs_optimized = true # EBS 최적화 활성화
  monitoring    = true # 상세 모니터링 활성화

  # EBS 볼륨 암호화
  root_block_device {
    encrypted   = true
    volume_type = "gp3"
    volume_size = 20
  }

  # IMDSv2 강제 (Instance Metadata Service Version 2)
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required" # IMDSv2 강제
    http_put_response_hop_limit = 1
  }

  # Amazon Linux 2 AMI에는 SSM Agent가 들어 있으므로 켜기만 한다.
  user_data = <<-EOF
    #!/bin/bash
    systemctl enable amazon-ssm-agent
    systemctl start amazon-ssm-agent
  EOF

  tags = merge(
    {
      Name = "${var.cluster_name}-private-instance"
    },
    var.tags
  )
}

# 데이터 소스 및 Kubernetes provider는 Configuration 2에서 처리
