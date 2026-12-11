# 실제 AWS에서: GitHub OIDC로 ECR에 올리고, 막혀야 할 것은 막히는지

[상위 실습](../README.md)은 노트북(Docker + minikube)에서 돕니다. 이 폴더는 같은 흐름을 **실제 AWS 계정과 GitHub Actions**에서 돌리는 예시입니다. 클라우드 시큐리티 9기 7주차 글 9절에 해당합니다. 계정 ID는 어느 파일에도 적지 않습니다. 스크립트는 실행할 때 `aws sts get-caller-identity`로 읽고, 워크플로는 저장소 시크릿 `AWS_ACCOUNT_ID`에서 읽습니다. 시크릿에서 나온 값은 Actions 로그에서 `***`로 가려집니다.

> **비용과 권한 주의.** IAM 역할·OIDC 공급자를 만들고 ECR에 이미지를 올리며 Inspector 스캔 API(`inspector-scan:ScanSbom`)를 호출합니다. 실습 전용 계정에서, 관리자 권한으로 실행하세요. 기본 실행은 **출력만** 하고 `APPLY=1`일 때만 바꿉니다.

## 구성

| 경로 | 내용 |
| --- | --- |
| `setup.sh OWNER/REPO` | OIDC 공급자, 태그 변경 불가 ECR 저장소, 역할 `cs9-gha-build`·`cs9-gha-deploy`·`cs9-gha-legacysub`, GitHub `prod` 환경, 시크릿 `AWS_ACCOUNT_ID` |
| `cleanup.sh` | 위 리소스 삭제 (`KEEP_PROVIDER=1`이면 OIDC 공급자는 남김) |
| `policies/trust-*.json` | 신뢰 정책 템플릿. build는 `…:ref:refs/heads/main`, deploy는 `…:environment:prod`, legacysub는 일부러 예전 형식 `repo:OWNER/REPO:…` |
| `policies/perm-*.json` | 권한 템플릿. build는 이 ECR 저장소 푸시와 `inspector-scan:ScanSbom`, deploy는 읽기만 |
| `workflows/ecr-oidc.yml` | 대상 저장소의 `.github/workflows/`로 복사할 워크플로: 정상 흐름 + 막혀야 할 시나리오 N1~N5 |

## 시나리오

| | 무엇을 하나 | 기대 결과 | 확인하는 통제 |
| --- | --- | --- | --- |
| 정상 | main 푸시 → build 역할 → ECR 푸시 → Inspector 게이트 → cosign 서명 → 출처 증명 → `prod` → 검증 후 배포 | 모든 단계 통과 | 전부 |
| N1 | `prod` 환경 없는 작업이 deploy 역할을 맡음 | `Not authorized to perform sts:AssumeRoleWithWebIdentity` | 신뢰 정책 `sub` |
| N2 | 이미 있는 태그로 다른 이미지 푸시 | `cannot be overwritten because the tag is immutable` | ECR 태그 변경 불가 |
| N3 | deploy 역할로 새 이미지 푸시 | `403 Forbidden` | 역할별 최소 권한 |
| N4 | 취약한 기준 nginx를 Inspector로 스캔 | 액션은 `success`, `vulnerability_threshold_exceeded=1` | 출력을 보는 중단 단계 |
| N5 | 예전 형식 `sub`로 쓴 역할 | N1과 같은 거부 | 변경 불가 `sub` 형식 |

실패 시나리오 작업은 **기대한 오류 문구가 정확히 났을 때만** 성공으로 끝나게 짰습니다. 정상만 돌리면 “된다”까지만 알 수 있기 때문입니다.

## 실행

```bash
cd EKS/k8s/supply-chain-lab/aws
aws sso login --sso-session <세션>            # 또는 실습 계정 자격 증명
./setup.sh <OWNER>/<REPO>                       # 만들 것 확인 (출력만)
APPLY=1 ./setup.sh <OWNER>/<REPO>               # 실제 생성
cp workflows/ecr-oidc.yml <대상 저장소>/.github/workflows/   # 커밋·푸시하면 실행
APPLY=1 ./cleanup.sh                            # 실습 뒤 정리
```

대상 저장소는 공개 저장소를 가정합니다(artifact attestations는 Free·Pro·Team 플랜에서 공개 저장소만). 워크플로의 ECR 리전은 `ap-northeast-2`이며, 다른 리전이면 파일의 `AWS_REGION`과 `IMAGE`를 함께 바꿉니다.

## 실측에서 알게 된 것 (2026-12-11)

- **sub 형식.** 2026-07-15 이후 만든 저장소는 `sub`가 `repo:OWNER@<owner_id>/REPO@<repo_id>:…`입니다. `setup.sh`는 `gh api repos/OWNER/REPO/actions/oidc/customization/sub`로 접두사를 읽어 신뢰 정책에 넣습니다. 예전 형식으로 쓴 역할(N5)은 아무 설명 없이 거부됩니다.
- **거부도 CloudTrail에 남습니다.** N1은 `AssumeRoleWithWebIdentity` `AccessDenied`로 기록되고 사용자 이름 칸에 시도한 `sub`가 찍힙니다. 자격 증명 액션이 재시도해 실패 1회가 이벤트 여러 건이 됩니다.
- **스캐너마다 숫자가 다릅니다.** 같은 기준 nginx를 Trivy 0.69.3은 Critical 1·High 70, Inspector는 Critical 22·High 101로 셌습니다. 빌드 이미지는 Inspector가 Critical 1·High 4를 찾았지만 `threshold_fixable_only: true`라 통과했습니다.
- **서명과 증명은 ECR 안에 태그 없는 아티팩트**(`application/vnd.dev.sigstore.bundle.v0.3+json`)로 저장됩니다. 태그 없는 이미지를 지우는 수명 주기 규칙을 만들기 전에 함께 지워지지 않는지 확인하세요(시험하지 않음).
- **셸 함정.** zsh에서 `"$A:repository/…"`, `"$P:ref:…"`, `"$P:environment:…"`는 `:r`·`:e` 수식자로 해석돼 ARN과 `sub`가 조용히 깨집니다. 이 폴더의 스크립트는 정책을 python으로 채웁니다.
- docker 빌드 액션은 GitHub 이벤트 정보(소유자·저장소 숫자 ID 등)를 로그에 찍습니다. 공개 저장소라면 API로도 보이는 값이지만, 비공개 저장소에서는 로그 공개 범위를 확인하세요.
