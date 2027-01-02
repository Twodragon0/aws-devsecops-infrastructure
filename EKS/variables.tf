# EKS/variables.tf

variable "region" {
  description = "AWS Region"
  type        = string
  default     = "ap-northeast-2"
}

variable "cluster_name" {
  description = "EKS Cluster Name"
  type        = string
  default     = "myproject-prod-eks"
}

variable "cluster_version" {
  description = "EKS Cluster Version"
  type        = string
  default     = "1.36"
}

variable "ami_release_version" {
  description = "AMI Release Version for EKS Node Groups. null이면 클러스터 버전에 맞는 최신 버전을 쓴다."
  type        = string
  default     = null
}

variable "tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default = {
    Environment = "production"
    Project     = "myproject"
  }
}
