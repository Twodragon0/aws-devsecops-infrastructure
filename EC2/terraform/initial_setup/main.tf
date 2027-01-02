# =============================================================================
# Terraform State Backend Resources
# =============================================================================
# This module creates the S3 bucket and DynamoDB table required for Terraform
# remote state management with state locking.
#
# Security Best Practices:
# - S3 bucket encryption enabled
# - Versioning enabled for state file recovery
# - Public access blocked
# - DynamoDB point-in-time recovery enabled
# - Comprehensive tagging for cost allocation and compliance
# =============================================================================

resource "aws_s3_bucket" "terraform_state_bucket" {
  bucket = "aws-sso-tfstate" # 고유한 S3 버킷 이름이어야 합니다.

  # 다른 구성의 상태 파일과 이전 버전이 모두 이 버킷에 있으므로 삭제를 막는다
  force_destroy = false

  lifecycle {
    prevent_destroy = true
  }

  tags = {
    Name        = "TerraformStateBucket"
    ManagedBy   = "Terraform"
    Environment = "Production"
    Purpose     = "Terraform State Storage"
  }
}

# S3 버킷 버전 관리 활성화 (상태 파일 복구를 위해)
resource "aws_s3_bucket_versioning" "terraform_state_bucket_versioning" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  versioning_configuration {
    status = "Enabled"
  }
}

# S3 버킷 암호화 설정 (KMS 사용 - 보안 강화)
resource "aws_kms_key" "terraform_state_kms_key" {
  description             = "KMS key for Terraform state bucket encryption"
  deletion_window_in_days = 10
  enable_key_rotation     = true

  # 이 키가 삭제되면 버킷이 남아 있어도 상태 파일을 복호화할 수 없다
  lifecycle {
    prevent_destroy = true
  }

  tags = {
    Name        = "TerraformStateBucketKMSKey"
    ManagedBy   = "Terraform"
    Environment = "Production"
  }
}

resource "aws_kms_alias" "terraform_state_kms_alias" {
  name          = "alias/terraform-state-bucket"
  target_key_id = aws_kms_key.terraform_state_kms_key.key_id
}

resource "aws_s3_bucket_server_side_encryption_configuration" "terraform_state_bucket_encryption" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.terraform_state_kms_key.arn
    }
    bucket_key_enabled = true
  }
}

# S3 버킷 퍼블릭 액세스 차단
resource "aws_s3_bucket_public_access_block" "terraform_state_bucket_pab" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# S3 버킷 액세스 로깅 설정 (보안 감사 및 모니터링)
resource "aws_s3_bucket" "terraform_state_logs" {
  bucket = "aws-sso-tfstate-logs"

  tags = {
    Name        = "TerraformStateBucketLogs"
    ManagedBy   = "Terraform"
    Environment = "Production"
    Purpose     = "Terraform State Bucket Access Logs"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "terraform_state_logs_encryption" {
  bucket = aws_s3_bucket.terraform_state_logs.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
    bucket_key_enabled = false
  }
}

resource "aws_s3_bucket_public_access_block" "terraform_state_logs_pab" {
  bucket = aws_s3_bucket.terraform_state_logs.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_logging" "terraform_state_bucket_logging" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  target_bucket = aws_s3_bucket.terraform_state_logs.id
  target_prefix = "access-logs/"
}

# S3 버킷 이벤트 알림 설정 (보안 모니터링)
resource "aws_s3_bucket_notification" "terraform_state_bucket_notification" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  # CloudTrail 이벤트는 별도로 설정 필요
  # 여기서는 기본 이벤트 알림만 설정
  depends_on = [aws_s3_bucket.terraform_state_bucket]
}

# S3 버킷 수명 주기 정책 (오래된 버전 정리)
resource "aws_s3_bucket_lifecycle_configuration" "terraform_state_bucket_lifecycle" {
  bucket = aws_s3_bucket.terraform_state_bucket.id

  rule {
    id     = "delete_old_versions"
    status = "Enabled"

    noncurrent_version_expiration {
      noncurrent_days = 90
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}


# S3 버킷 크로스 리전 복제 설정 (선택 사항)
# 주의: 크로스 리전 복제는 추가 비용이 발생하며,
# DR(Disaster Recovery) 요구사항이 있는 경우에만 활성화하세요.
# 
# 크로스 리전 복제를 활성화하려면:
# 1. 대상 리전의 S3 버킷 생성
# 2. IAM 역할 생성 (복제 권한)
# 3. 아래 주석을 해제하고 설정
#
# resource "aws_s3_bucket_replication_configuration" "terraform_state_bucket_replication" {
#   role   = aws_iam_role.replication.arn
#   bucket = aws_s3_bucket.terraform_state_bucket.id
# 
#   rule {
#     id     = "replicate-to-backup-region"
#     status = "Enabled"
# 
#     destination {
#       bucket        = aws_s3_bucket.terraform_state_bucket_backup.arn
#       storage_class = "STANDARD"
#     }
#   }
# }

# KMS 키 for DynamoDB 암호화
resource "aws_kms_key" "dynamodb_kms_key" {
  description             = "KMS key for DynamoDB Terraform state lock table encryption"
  deletion_window_in_days = 10
  enable_key_rotation     = true

  tags = {
    Name        = "DynamoDBStateLockKMSKey"
    ManagedBy   = "Terraform"
    Environment = "Production"
  }
}

resource "aws_kms_alias" "dynamodb_kms_alias" {
  name          = "alias/dynamodb-state-lock"
  target_key_id = aws_kms_key.dynamodb_kms_key.key_id
}

# DynamoDB 테이블 - Terraform State Lock
resource "aws_dynamodb_table" "terraform_state_lock" {
  name         = "TerraformStateLock"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"

  attribute {
    name = "LockID"
    type = "S"
  }

  # Point-in-time recovery 활성화 (데이터 복구를 위해)
  point_in_time_recovery {
    enabled = true
  }

  # KMS를 사용한 서버 측 암호화 활성화
  server_side_encryption {
    enabled     = true
    kms_key_arn = aws_kms_key.dynamodb_kms_key.arn
  }

  tags = {
    Name        = "Terraform State Lock"
    ManagedBy   = "Terraform"
    Environment = "Production"
    Purpose     = "Terraform State Locking"
  }
}

