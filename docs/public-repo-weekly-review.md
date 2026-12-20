# 공개 저장소 변경 검토

이 문서는 공개 자료 검토에서 확인된 세 가지 질문을 다음 변경의 검증 항목으로 정리합니다. 기준은 2026-12-18의 `main` 커밋 `850519e`입니다.

## Terraform과 CDK의 관리 범위

Terraform 코드는 [EC2](../EC2/terraform/main.tf)와 [EKS](../EKS/main.tf) 등에 있습니다. CDK 진입점은 [Bedrock](../Bedrock/cdk.json)과 [네트워크 비용 계산기 백엔드](../networking-costs-calculator/backend/cdk.json)에 있습니다. 도구별 파일 위치는 확인했지만, 실제 AWS 계정에서 관리하는 리소스의 중복 여부는 이 파일 목록만으로 확정할 수 없습니다.

동일 계정과 리전에 변경을 적용하기 전에 각 프로젝트의 백엔드, 스택 이름, 리소스 식별자를 표로 대조합니다. Terraform 상태와 `terraform plan`, CDK의 `cdk synth`와 배포된 스택 목록을 함께 확인하고, 한 리소스를 두 도구가 동시에 소유하지 않도록 변경 책임자를 기록합니다. 이 검토는 배포 명령을 실행하지 않습니다.

## GitHub Actions의 현재 검사와 배포 차단 범위

| 검사 | 현재 워크플로에서 확인한 동작 |
| --- | --- |
| [Terraform 보안 검사](../.github/workflows/terraform-security-scan.yml) | tfsec와 Checkov를 실행합니다. 검사 단계의 `soft_fail: true`와 `continue-on-error: true` 때문에 발견 사항만으로 이 작업이 실패하도록 설정되어 있지 않습니다. |
| [비밀정보 검사](../.github/workflows/secret-scanning.yml) | TruffleHog와 Gitleaks 단계를 실행하며 두 단계에 `continue-on-error: true`가 있습니다. |
| [코드 분석](../.github/workflows/codeql.yml) | CodeQL 분석을 실행합니다. 일부 단계에 `continue-on-error: true`가 있어 워크플로 성공만으로 모든 분석의 성공을 단정할 수 없습니다. |
| [의존성 검토](../.github/workflows/dependency-review.yml) | PR에서 의존성 변경을 검사하며 `fail-on-severity: moderate`를 설정했습니다. |

위 워크플로에는 `terraform apply` 또는 `cdk deploy` 단계가 없습니다. 따라서 이 문서에 연결된 보안 스캔만으로 배포 차단을 보장한다고 설명하지 않습니다. 실제 PR 병합과 배포를 막는지 확인하려면 저장소의 브랜치 보호 규칙과 필수 상태 검사, 배포 환경의 승인 규칙을 GitHub 설정에서 별도로 확인해야 합니다.

## 다음 공개 변경의 우선 검증

1. 변경 대상 디렉터리별 Terraform 상태와 CDK 스택·리소스 식별자를 비교해 소유권 중복을 기록합니다.
2. 공개 PR 하나에서 tfsec·Checkov 발견 사항이 작업 결론과 병합 가능 여부에 미치는 영향을 확인합니다. 검사 결과를 병합 조건으로 사용하려면 워크플로의 실패 정책과 필수 상태 검사를 함께 설계합니다.
3. README 실행 절차에 프로젝트별 `terraform plan` 또는 `cdk synth` 결과와 관련 워크플로 링크를 첨부합니다. 변경 이력이 없으면 다음 주 우선순위를 추측하지 않고 공개 이슈로 남깁니다.
