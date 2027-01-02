# ISMS-P 자동화 감사 모듈
# AWS Config, Security Hub, GuardDuty, CloudTrail 리소스 구성을 보여 주는 참고용 예제
#
# 주의: 그대로 배포할 수 없다. 배포하려면 아래를 먼저 추가하고 확인한다.
# - Config 역할의 권한(구성 조회, S3 쓰기, KMS 사용)과 기록 시작(aws_config_configuration_recorder_status)
# - CloudTrail 버킷 정책과 CloudTrail용 KMS 키 정책
# - 계정에 이미 있는 설정과의 충돌: 고객 관리형 Config recorder와 delivery channel은 계정·리전마다 하나이고,
#   Security Hub와 GuardDuty도 계정·리전별로 켠다(Control Tower나 Organizations가 이미 관리할 수 있다)

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# AWS Config (컴플라이언스 모니터링)
resource "aws_config_configuration_recorder" "main" {
  name     = "${var.project_name}-config-recorder"
  role_arn = aws_iam_role.config.arn

  recording_group {
    all_supported                 = true
    include_global_resource_types = true
  }
}

# Config Delivery Channel
resource "aws_config_delivery_channel" "main" {
  name           = "${var.project_name}-config-delivery"
  s3_bucket_name = aws_s3_bucket.config.bucket
  s3_key_prefix  = "config"

  depends_on = [aws_config_configuration_recorder.main]
}

# Config 규칙: 암호화 필수
resource "aws_config_config_rule" "encrypted_volumes" {
  name = "${var.project_name}-encrypted-volumes"

  source {
    owner             = "AWS"
    source_identifier = "ENCRYPTED_VOLUMES"
  }

  depends_on = [aws_config_configuration_recorder.main]
}

# Security Hub 활성화
resource "aws_securityhub_account" "main" {
  enable_default_standards = true
}

# GuardDuty 활성화
resource "aws_guardduty_detector" "main" {
  enable                       = true
  finding_publishing_frequency = "FIFTEEN_MINUTES"
}

# CloudTrail (감사 로깅)
resource "aws_cloudtrail" "main" {
  name                          = "${var.project_name}-trail"
  s3_bucket_name                = aws_s3_bucket.cloudtrail.bucket
  include_global_service_events  = true
  is_multi_region_trail         = true
  enable_logging                = true
  enable_log_file_validation    = true
  kms_key_id                    = aws_kms_key.cloudtrail.arn

  event_selector {
    read_write_type                 = "All"
    include_management_events      = true
    exclude_management_event_sources = []
  }

  tags = {
    Name        = "${var.project_name}-cloudtrail"
    Purpose     = "Audit Logging"
    Environment = var.environment
  }
}

# S3 버킷 (Config)
resource "aws_s3_bucket" "config" {
  bucket = "${var.project_name}-${var.environment}-config-${data.aws_caller_identity.current.account_id}"

  tags = {
    Name        = "${var.project_name}-config-bucket"
    Purpose     = "AWS Config Storage"
    Environment = var.environment
  }
}

resource "aws_s3_bucket_versioning" "config" {
  bucket = aws_s3_bucket.config.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "config" {
  bucket = aws_s3_bucket.config.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.config.arn
    }
  }
}

resource "aws_s3_bucket_public_access_block" "config" {
  bucket = aws_s3_bucket.config.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# S3 버킷 (CloudTrail)
resource "aws_s3_bucket" "cloudtrail" {
  bucket = "${var.project_name}-${var.environment}-cloudtrail-${data.aws_caller_identity.current.account_id}"

  tags = {
    Name        = "${var.project_name}-cloudtrail-bucket"
    Purpose     = "CloudTrail Storage"
    Environment = var.environment
  }
}

resource "aws_s3_bucket_public_access_block" "cloudtrail" {
  bucket = aws_s3_bucket.cloudtrail.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# KMS 키
resource "aws_kms_key" "config" {
  description             = "KMS key for Config"
  deletion_window_in_days = 30
  enable_key_rotation     = true
}

resource "aws_kms_key" "cloudtrail" {
  description             = "KMS key for CloudTrail"
  deletion_window_in_days = 30
  enable_key_rotation     = true
}

# IAM 역할
resource "aws_iam_role" "config" {
  name = "${var.project_name}-config-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "config.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# 변수 및 데이터 소스
variable "project_name" {
  type    = string
  default = "devsecops"
}

variable "environment" {
  type    = string
  default = "dev"
}

data "aws_caller_identity" "current" {}

