# Infracost 설정 가이드

이 리포지토리는 [Infracost](https://www.infracost.io/)를 사용하여 Terraform 인프라의 비용을 추정합니다.

## 개요

Infracost는 Terraform 코드를 분석하여 AWS 리소스의 월별 예상 비용을 계산합니다. 이를 통해 인프라 변경사항이 비용에 미치는 영향을 사전에 파악할 수 있습니다.

## 설정 방법

PR 비용 분석은 저장소에 설치된 [Infracost GitHub App](https://www.infracost.io/docs/integrations/github_app/)이 수행합니다. 별도의 GitHub Actions 워크플로우나 `INFRACOST_API_KEY` 저장소 시크릿은 필요하지 않습니다.

- App은 PR마다 변경된 Terraform 프로젝트를 감지해 월별 비용 추정과 FinOps 정책 결과를 PR 코멘트로 남깁니다.
- 프로젝트 목록, 정책, 주기적 비용 현황은 Infracost Cloud 대시보드에서 관리합니다.
- 이전에 사용하던 `infracost.yml`, `infracost-schedule.yml` 워크플로우는 API 키가 설정되지 않아 결과를 만들지 못했고, App과 중복되어 제거했습니다.

## 지원되는 프로젝트

Infracost GitHub App은 Terraform 프로젝트를 자동으로 감지합니다. 이 저장소의 주요 Terraform 프로젝트는 다음과 같으며, 실제 분석 범위는 Infracost Cloud 대시보드의 저장소 설정에서 확인합니다:

1. **EC2/terraform** - EC2 인프라 (VPC, 서브넷, EC2 인스턴스 등)
2. **EKS** - EKS 클러스터 인프라
3. **Cloudfront/s3-cloudfront-cdn** - CloudFront 및 S3 CDN 설정
4. **ControlTower/aws/audit** - Control Tower 감사 설정

## 사용 방법

### Pull Request에서 비용 확인

1. Terraform 파일을 변경하는 PR 생성
2. Infracost GitHub App이 자동으로 분석
3. PR 코멘트에 비용 정보와 정책 결과가 표시됨

### 로컬에서 실행

```bash
# Infracost 설치
brew install infracost/tap/infracost

# API 키 설정 (선택사항, Cloud 사용 시)
export INFRACOST_API_KEY=your-api-key

# 특정 프로젝트 분석
cd EC2/terraform
terraform init
terraform plan -out=tfplan.binary
terraform show -json tfplan.binary > tfplan.json
infracost breakdown --path tfplan.json

# 또는 직접 Terraform 파일 분석
infracost breakdown --path .
```

### 비용 비교

```bash
# 현재 상태와 변경사항 비교
infracost diff --path EC2/terraform
```

## 비용 최적화 팁

1. **사용하지 않는 리소스 제거**: Infracost 리포트에서 0 USD로 표시되는 리소스 확인
2. **인스턴스 타입 최적화**: EC2 인스턴스 타입 변경 시 비용 영향 확인
3. **스토리지 최적화**: S3 스토리지 클래스 및 EBS 볼륨 타입 검토
4. **예약 인스턴스**: 장기 운영 시 Reserved Instances 고려

## 문제 해결

### PR 코멘트가 표시되지 않는 경우
- 저장소 Settings > GitHub Apps에서 Infracost App이 이 저장소에 접근 가능한지 확인
- Infracost Cloud 대시보드에서 저장소가 연결되어 있는지 확인

### Terraform 초기화 실패
- Terraform 백엔드 설정 확인
- 필요한 변수 파일 존재 여부 확인
- AWS 자격 증명 설정 확인

### 비용 추정이 0으로 표시되는 경우
- 리소스가 Infracost에서 지원되지 않을 수 있음
- Terraform plan이 올바르게 생성되었는지 확인

## 참고 자료

- [Infracost 문서](https://www.infracost.io/docs/)
- [Infracost GitHub App](https://www.infracost.io/docs/integrations/github_app/)
- [AWS 가격 정보](https://aws.amazon.com/pricing/)


