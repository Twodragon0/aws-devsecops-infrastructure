# 내 노트북에서 파이프라인 한 바퀴 (minikube 공급망 실습)

클라우드 시큐리티 9기 7주차 글 「CI/CD와 공급망 보안 기초부터, 내 노트북에서 빌드·검사·digest 배포·서명 검증까지」 4절의 실습 키트입니다. GitHub 계정이나 AWS 없이 파이프라인의 핵심 동작 세 가지를 손으로 확인합니다.

1. 검사 결과로 정말 멈추는가 (Trivy `--exit-code`, 검사기 오류는 멈춤, 옵션을 빼면 통과로 보임)
2. 레지스트리가 돌려준 digest로 배포하면 무엇이 보장되는가
3. 같은 태그를 덮어쓰면 태그로 배포한 클러스터에서 무엇이 도는가 (6주차 카드 W6-001의 `bbbb…` 재현)

마지막으로 공개 시험 이미지의 keyless 서명과 SLSA 출처 증명을 읽기만 하는 명령으로 검증해, “누가 만들었나”를 확인하는 방법을 봅니다. 모든 단계는 실행 전에 `$ 명령` 형태로 화면에 찍히므로 복사해서 손으로 따라 해도 됩니다.

> **로컬에서만 돕니다.** 모든 `kubectl`은 `--context cs9-week7`로 실행하고, 레지스트리는 `127.0.0.1:5001`에만 열립니다. GitHub·AWS에 쓰는 단계는 없습니다. `verify-public`은 공개 이미지를 읽기만 합니다.

## 구성

| 경로 | 내용 |
| --- | --- |
| `run-lab.sh` | 실습 실행기. `preflight`, `up`, `build`, `gate`, `sbom`, `deploy`, `drift`, `restore`, `verify-public`, `sbom-query`, `verify`, `down`, `clean`, 옵션 `--dry-run` |
| `app/` | 실습 이미지: 6주차 하드닝 nginx(기준 이미지 digest 고정 + `apk upgrade` + 비root)에 정적 페이지 한 장 |
| `k8s/web-deploy.tmpl.yaml` | digest로 배포하는 Deployment. `${DIGEST}` 자리에 승인 digest가 들어갑니다 |
| `k8s/config-ignore.yaml` | CI의 `trivy config` 게이트 예외(KSV-0014, 사유 포함) |

실행 기록(게이트 결과, 승인 digest, digest 이름의 SBOM)은 이 폴더의 `.out/`에 쌓이고 git에는 올라가지 않습니다.

## 준비물

- Docker Desktop(macOS·Windows) 또는 Docker Engine(Linux)을 **실행한 상태**, `docker buildx`. CPU 2개, Docker 메모리 2.2GB 이상, 디스크 여유 20GB
- minikube, kubectl, trivy, jq, cosign. macOS는 `brew install minikube kubectl trivy jq cosign`
- (선택) GitHub CLI `gh` 로그인 상태: `verify-public`의 출처 증명 검증에 씁니다. 없으면 그 부분만 건너뜁니다
- bash: macOS 기본 bash 3.2에서도 동작합니다. Windows는 WSL2(Ubuntu) 터미널에서 실행합니다

## 빠른 시작

```bash
./run-lab.sh preflight up build              # 수업 전날: 노드 이미지·기준 이미지·registry:3·Trivy DB 미리 받기
./run-lab.sh gate sbom deploy drift verify   # 게이트 → digest·SBOM → digest 배포 → 태그 덮어쓰기
./run-lab.sh restore verify-public verify    # 승인 digest로 복귀 → 공개 이미지 서명 검증
./run-lab.sh sbom-query                      # (선택) 침해 공지 가정: SBOM에서 영향 digest 찾기
./run-lab.sh clean                           # 프로필·레지스트리 컨테이너·.out/ 삭제
```

명령만 보고 싶으면 `--dry-run`을 앞에 붙입니다(`./run-lab.sh --dry-run gate drift`). 환경 변수 `PROFILE`(기본 `cs9-week7`), `REG_PORT`(기본 5001), `PLATFORM`(기본: Docker 엔진의 OS/아키텍처)으로 바꿀 수 있습니다.

## 단계별 기대 결과 (2026-12-10 실측, macOS Apple Silicon)

| 단계 | 기대 결과 |
| --- | --- |
| `gate` 2-1 기준 nginx | 종료 코드 1, CRITICAL 1 · HIGH 70 → 멈춤 |
| `gate` 2-2 빌드 이미지 | 0건, 종료 코드 0 → 통과 |
| `gate` 2-3 없는 이미지 | 종료 코드 1 → 검사기 오류도 멈춤 (fail closed) |
| `gate` 2-4 `--exit-code` 없음 | 종료 코드 0 → 71건이어도 통과로 읽힘 (fail open) |
| `sbom` | 승인 후보 digest, CycloneDX 1.6 SBOM(구성 요소 71개), BuildKit 출처 증명에 기록된 기준 이미지 digest |
| `deploy` | 파드 `imageID`가 승인 digest와 같음 |
| `drift` | `:release` 태그가 다른 digest로 옮겨짐, digest 고정 파드는 그대로, 태그 재검사 71건으로 멈춤, 태그로 배포하자 승인하지 않은 digest가 실행됨 |
| `restore` | 승인 digest를 게이트에 다시 통과시킨 뒤 그 digest로 복귀 |
| `verify-public` | 기대 신원으로 `cosign verify` 통과, 다른 조직 신원은 `no matching CertificateIdentity found`로 거부, 출처 증명의 커밋·워크플로·실행 출력, 다른 저장소 기준 증명 조회는 HTTP 404 |
| `verify` | 실행한 단계의 기대 결과를 PASS/FAIL로 셉니다. 하나라도 FAIL이면 종료 코드 1 |

digest 값은 `apk upgrade` 때문에 빌드할 때마다 바뀝니다. 처음부터 끝까지 한 번에 실행하면 노드·기준 이미지가 캐시된 상태에서 2~3분(Trivy DB 갱신 포함) 걸렸습니다.

## 알아 둘 점

- **레지스트리 구성.** minikube registry 애드온 + `kubectl port-forward`는 Docker Desktop에서 `docker push`가 VM 안의 localhost로 가서 실패했습니다. 그래서 kind 문서의 로컬 레지스트리 방식처럼 레지스트리 컨테이너를 minikube 네트워크에 붙이고 노드 containerd의 `hosts.toml`로 연결해, 노트북과 노드가 같은 이름 `localhost:5001`을 씁니다.
- **`--platform`.** Docker Desktop(containerd 이미지 저장소)은 빌드할 때 서명 없는 출처 증명을 이미지 옆에 붙여 올리므로, 레지스트리 digest가 인덱스를 가리킵니다. Trivy는 플랫폼을 지정하지 않으면 `no child with platform linux/amd64 in index`로 실패해, 키트는 Docker 엔진의 아키텍처를 넘깁니다. 클래식 이미지 저장소를 쓰는 Linux Docker에서는 출처 증명이 붙지 않아 `sbom` 단계의 관찰 줄이 “출처 증명 없음”으로 나옵니다.
- **zsh에서 손으로 따라 할 때** `$IMG:release`는 `:r` 수식자로 해석돼 이름이 깨집니다. `${IMG}:release`로 쓰세요.
- **로컬 키 서명은 넣지 않았습니다.** 서명은 공개 시험 이미지 `ghcr.io/twodragon0/cs9-supply-chain-lab`(GitHub Actions에서 cosign keyless 서명, `actions/attest` 출처 증명)을 검증하는 방식으로 봅니다.
- macOS(Apple Silicon)·Docker 드라이버에서만 실측했습니다. Intel Mac, Windows(WSL2), Linux에서 결과가 다르면 이슈로 알려 주세요.

## 실제 AWS에서 해 보기

노트북 실습 다음 단계로, 같은 흐름을 실제 AWS 계정과 GitHub Actions(OIDC, ECR, Inspector, cosign, 출처 증명)에서 돌리고 막혀야 할 시나리오 5개를 함께 확인하는 예시는 [`aws/`](aws/README.md)에 있습니다. 계정 ID는 파일에 적지 않고 실행 시점에 읽습니다.
