# 컨테이너·Kubernetes 런타임 보안 실습 (minikube)

클라우드 시큐리티 9기 6주차 글 [컨테이너·Kubernetes 기초부터 런타임 보안까지, minikube로 Pod 띄우고 지키기 (티스토리 717)](https://twodragon.tistory.com/717)의 실습을 로컬 minikube에서 그대로 재현하는 키트입니다. Pod Security Admission(PSA), Falco 런타임 탐지, Trivy 이미지·설정 점검을 각각 스크립트 하나로 돌리고, 결과가 기대값과 같은지 PASS/FAIL로 셉니다.

`manifests/`와 `psa/`의 YAML은 717 글의 YAML을 그대로 옮긴 것입니다(글을 고치면 이 폴더도 함께 고칩니다). 모든 단계는 실행 전에 `$ 명령` 형태로 화면에 찍히므로 복사해서 손으로 따라 해도 됩니다.

> **실습은 로컬 minikube에서만 돕니다.** EKS나 다른 클러스터를 건드리지 않도록 `lab-psa`·`lab-falco`·`lab-trivy`는 모든 명령에 `kubectl --context cs9-week6`를 붙이고 현재 컨텍스트를 바꾸지 않습니다. AWS에 쓰기가 일어나는 것은 선택 실습인 `ecr/push-to-ecr.sh` 하나뿐이고, 직접 실행해야만 돕니다.

## 구성

| 경로 | 내용 |
| --- | --- |
| `run-lab.sh` | 실습 실행기. `preflight`, `up`, `lab-a`, `lab-b`, `lab-psa`, `lab-falco`, `lab-trivy`, `verify`, `down`, `clean`, 옵션 `--dry-run`·`--no-port-forward` |
| `manifests/` | 글 4·7·10절의 YAML: `hello-pod.yaml`, `hello-deploy.yaml`, `settlement-namespace.yaml`(enforce/audit/warn 모두 restricted), `quarantine-deny-all.yaml`(격리 라벨이 붙은 파드의 인그레스·이그레스 전부 차단) |
| `psa/` | PSA 단계 비교용 네임스페이스 3개, nginx 파드 7종(`10`–`16`), 위반·준수 Deployment(`20`·`21`), `run-psa-test.sh` |
| `falco/` | Helm values(`values.yaml`, 커스텀 규칙 포함), 같은 규칙의 단독 사본(`shell-in-settlement-rule.yaml`), 탐지 시험 `run-falco-test.sh`(T1–T5) |
| `trivy/` | 하드닝 이미지 `Dockerfile`, 예외 예시 `.trivyignore.yaml`, `run-trivy-test.sh`, CI 설정 게이트용 예외 `config-ignore.yaml` |
| `ecr/` | (선택) ECR 푸시·스캔·digest 배포 `push-to-ecr.sh`, digest 배포 매니페스트 `nginx-hardened-deploy.yaml` |

실행 기록과 스캔 결과는 실습 폴더의 `.state` 폴더에 쌓이고 git에는 올라가지 않습니다(`.gitignore`). 결과에는 클러스터 리소스 이름이 들어 있으니 공유하지 마세요.

## 준비물

- Docker Desktop(macOS·Windows) 또는 Docker Engine(Linux)을 **실행한 상태**. CPU 2개, Docker 메모리 2.2GB 이상, 디스크 여유 20GB
- minikube, kubectl: macOS는 `brew install minikube kubectl`, Linux는 [minikube 시작하기](https://minikube.sigs.k8s.io/docs/start/)와 [kubectl 설치](https://kubernetes.io/docs/tasks/tools/)
- helm(`lab-falco`), trivy와 jq(`lab-trivy`): macOS는 `brew install helm trivy jq`
- python3: `lab-falco`의 대화형 셸 시험(T4·T5)이 가짜 터미널을 붙일 때 씁니다
- (선택) aws CLI와 Docker buildx, 본인 AWS 계정: `ecr/push-to-ecr.sh`에만 필요
- bash: macOS 기본 bash 3.2에서도 동작합니다. Windows는 PowerShell·Git Bash가 아니라 WSL2(Ubuntu) 터미널에서 실행합니다

## 빠른 시작

```bash
cd EKS/k8s/container-security-lab
./run-lab.sh preflight            # 도구와 여유 자원 확인
./run-lab.sh up                   # minikube start -p cs9-week6 --driver=docker
./run-lab.sh lab-a lab-b          # 글 4절: 파드·Deployment 기초
./run-lab.sh lab-psa              # 글 7절: PSA 단계 비교 (lab-falco보다 먼저)
./run-lab.sh lab-falco            # Falco 설치 후 T1–T5
./run-lab.sh lab-trivy            # 이미지·설정·클러스터 점검
./run-lab.sh verify               # 실행한 실습의 기대 상태를 다시 확인
```

명령만 보고 싶으면 `--dry-run`을 붙입니다(`./run-lab.sh --dry-run lab-psa lab-falco`). 클러스터, Docker, AWS에 아무것도 하지 않고, 클러스터에서 읽어야 하는 값은 `<pod>`처럼 표시합니다. 같은 명령을 여러 번 실행해도 되고, 각 실습은 이전 실행이 남긴 리소스를 먼저 지웁니다. 환경 변수 `CS9_PROFILE`(기본 `cs9-week6`), `CS9_PORT`(기본 18080), `CS9_CPUS`·`CS9_MEMORY`, `CS9_FALCO_CHART`(기본 9.2.2)로 바꿀 수 있습니다.

## 실습별 기대 결과

아래 숫자는 2026-12-05 Apple Silicon 맥의 minikube(Kubernetes v1.37.0)에서 실측한 값이고, 스크립트가 기대값으로 비교합니다.

### lab-a, lab-b: 파드와 Deployment

- `lab-a`: `hello-pod`의 `id`가 `uid=101(nginx)`(비root), hostname이 파드 이름, PID 1이 nginx master. port-forward 너머 `curl -I`가 `HTTP/1.1 200 OK`. 지운 파드는 다시 생기지 않습니다.
- `lab-b`: 파드를 지우면 ReplicaSet이 새 파드를 만들고, 레이블을 바꾼 파드는 셀렉터에서 빠져 살아남은 채 대체 파드가 생깁니다. 일부러 만든 `bad-image`는 `ErrImagePull`/`ImagePullBackOff`, `crash`는 재시작을 반복합니다. `default`에 restricted를 `--dry-run=server`로 걸어 보면 `bad-image (and 1 other pod)`만 위반으로 나오고 `securityContext`를 갖춘 hello-web은 나오지 않습니다.

### lab-psa: 같은 파드, 네 단계

`psa-privileged`(레이블 없음), `psa-baseline`(`enforce: baseline`, `warn: restricted`), `psa-warn-only`(`audit`·`warn`만 restricted), `settlement`(세 모드 모두 restricted)에 같은 파드 7종을 넣습니다.

| 파드 | privileged | baseline | warn-only | restricted |
| --- | --- | --- | --- | --- |
| restricted 준수 nginx (`10`) | 허용 | 허용 | 허용 | 허용 |
| securityContext 없음 (`11`) | 허용 | 허용+경고 | 허용+경고 | 거부 |
| `privileged: true` (`12`) | 허용 | 거부 | 허용+경고 | 거부 |
| `NET_BIND_SERVICE`만 추가 (`13`) | 허용 | 허용 | 허용 | 허용 |
| `NET_ADMIN` 추가 (`14`) | 허용 | 거부 | 허용+경고 | 거부 |
| `hostNetwork: true` (`15`) | 허용 | 거부 | 허용+경고 | 거부 |
| `hostPath` 볼륨 (`16`) | 허용 | 거부 | 허용+경고 | 거부 |

- 위반 Deployment(`20`)는 경고와 함께 만들어지지만 `0/2`이고, ReplicaSet 이벤트에 `FailedCreate ... violates PodSecurity "restricted:latest"`가 남습니다. `enforce`는 파드에만 적용됩니다.
- 준수 Deployment(`21`)는 `2/2`로 뜹니다.
- `kubectl label --dry-run=server`로 `psa-privileged`에 restricted를 걸어 보면 위반 파드 5개(`11`, `12`, `14`, `15`, `16`)를 경고로 나열하고 레이블은 바꾸지 않습니다. 운영 네임스페이스에 enforce를 걸기 전에 쓰는 점검입니다.
- warn-only의 `nginx-hostnetwork`는 `Pending`으로 남을 수 있습니다. 노드가 1대라 `psa-privileged`의 같은 파드가 호스트 포트 8080을 먼저 잡았기 때문이고 PSA와는 관계가 없습니다.

실측: `lab-psa` PASS 12, FAIL 0.

### lab-falco: 규칙이 볼 것만 보는지

falcosecurity/falco 차트 9.2.2(Falco 0.45.2)를 `modern_ebpf` 드라이버, `collectors.kubernetes.enabled: true`, `falco.rule_matching: all`로 설치하고, 커스텀 규칙 "Shell In Settlement Worker"(settlement 네임스페이스 컨테이너의 셸 실행)를 넣습니다. 시험 전에 `falco -V`로 기본 규칙과 함께 문법을 검증하고, 시험 대상 파드는 Falco가 뜬 뒤에 새로 만듭니다.

| 시험 | 행동 | 기대 |
| --- | --- | --- |
| T1 | settlement 파드에서 `sh -c id` | 커스텀 규칙 탐지 |
| T2 | psa-baseline의 같은 파드에서 `sh -c id` | 미탐지(네임스페이스 조건) |
| T3 | settlement 파드에서 `nginx -v` | 미탐지(셸 아님) |
| T4 | `kubectl exec -it ... sh` (터미널 할당) | 기본 규칙 `A shell was spawned in a container with an attached terminal` 탐지 |
| T5 | T4와 같은 이벤트 | 커스텀 규칙도 같은 타임스탬프로 발화 |

**`rule_matching: first`와 `all`**: T5는 이 설정을 보는 시험입니다. 처음 설치할 때는 기본값 `first`였고, 대화형 셸 이벤트에 기본 규칙만 찍히고 커스텀 규칙은 나오지 않았습니다. 한 이벤트에 맞는 규칙이 여럿이면 `first`는 먼저 맞은 하나만 알리기 때문입니다. `all`로 바꾼 뒤에는 같은 이벤트에 두 알림이 모두 찍혔습니다. 커스텀 규칙이 기본 규칙과 같은 행동을 본다면 이 설정부터 확인하세요.

실측: `lab-falco` PASS 7, FAIL 0. 함께 관찰한 것:

- arm64 노드에서는 시작 로그에 `creat`·`open` TOCTOU 경고가 나옵니다. arm64 커널에는 두 시스템 호출이 없어(`openat`만 있음) 생기는 경고이고, 탐지는 계속 동작했습니다.
- Falco보다 **먼저** 시작한 파드에서는 같은 `exec -it`에도 기본 규칙(T4)이 자주 빠졌습니다(16번 중 4번만 탐지). 원인은 확인하지 못했고, 그래서 스크립트는 시험 파드를 새로 만듭니다. 운영 노드에서 Falco를 워크로드보다 먼저 띄워야 하는 근거이기도 합니다.

### lab-trivy: 게이트가 막을 것만 막는지

| 단계 | 명령 | 2026-12-05 결과 |
| --- | --- | --- |
| 기준 이미지 | `trivy image --severity HIGH,CRITICAL --exit-code 1 nginxinc/nginx-unprivileged:1.29-alpine@sha256:0c79d5…` (태그가 아닌 digest) | HIGH/CRITICAL **71**(HIGH 70, CRITICAL 1), 모두 고칠 버전 있음, 게이트가 막음 |
| 예외 파일 | 같은 스캔에 `--ignorefile trivy/.trivyignore.yaml` | 71 → 70 |
| 하드닝 이미지 | `docker build` (digest 고정 + `apk upgrade` + `USER 101` + `HEALTHCHECK`) 후 같은 게이트 | **0**, 게이트 통과, 실행 사용자 101 |
| SBOM | `trivy image --format cyclonedx` → `trivy sbom` | 기준 이미지 SBOM 재스캔 71(이미지 스캔과 같음), 하드닝 이미지 0 |
| Dockerfile | `trivy config --exit-code 1 trivy/Dockerfile` | 0 |
| 매니페스트 | `trivy config --severity HIGH,CRITICAL psa` | `12`에 KSV-0017(privileged), `15`에 KSV-0009(hostNetwork), 모든 파드 파일에 KSV-0014(readOnlyRootFilesystem) |
| 클러스터 | `trivy k8s cs9-week6 --include-namespaces settlement --disable-node-collector --report summary` | 기준 이미지를 쓰는 워크로드마다 CRITICAL 1·HIGH 70 |

- **결과는 취약점 DB가 갱신되면 바뀝니다.** 71→0은 2026-12-05의 DB와 그날 빌드한 이미지 기준입니다. 같은 digest라도 날이 지나면 새 CVE가 붙고, 하드닝 이미지도 빌드한 날의 Alpine 저장소에 따라 달라집니다. 숫자보다 "기준은 막히고 하드닝은 통과한다"는 관계를 보세요.
- PSA restricted를 통과한 `10`도 Trivy에서는 KSV-0014(HIGH)가 나옵니다. restricted는 `readOnlyRootFilesystem`을 요구하지 않습니다. 두 기준은 다르고, 게이트를 어디에 둘지는 팀이 정합니다.
- `.trivyignore.yaml`의 예외에는 사유(`statement`)와 만료일(`expired_at`)을 함께 씁니다. 만료일이 지나면 Trivy가 다시 잡습니다. 기본 스캔은 이 파일을 쓰지 않습니다.
- 옵션: `TRIVY_IGNORE_UNFIXED=1`, `TRIVY_COMPARE=1`(공식 `nginx:1.29-alpine`, `nginx:1.29`와 비교), `SKIP_K8S=1`. DB 캐시는 `.state` 폴더 안의 `trivy-cache`에 따로 둡니다(첫 실행에 약 140MB 내려받음).

### (선택) ECR 푸시와 digest 배포

하드닝 이미지를 **본인 계정**의 ECR에 amd64+arm64로 올리고, 플랫폼별 스캔 결과를 읽은 뒤 digest로 고정해 minikube의 `settlement`에 배포합니다. 기본값이 없는 필수 변수를 모두 지정해야 실행되고, 시작하자마자 `aws sts get-caller-identity`의 계정이 `AWS_ACCOUNT_ID`와 같은지 확인합니다.

```bash
DRY_RUN=1 ./ecr/push-to-ecr.sh     # 먼저 명령만 확인 (예시 계정 123456789012로 채움)

AWS_ACCOUNT_ID=123456789012 \
AWS_REGION=ap-northeast-2 \
ECR_REPOSITORY=container-security-lab/nginx-hardened \
AWS_PROFILE=my-profile \
./ecr/push-to-ecr.sh
```

- `AWS_PROFILE`은 기본값이 없습니다. 비워 두면 aws CLI의 기본 자격 증명 체인을 씁니다.
- 저장소는 태그 변경 불가(IMMUTABLE), 푸시 스캔, AES256으로 만듭니다. "태그 없는 이미지 만료" 수명 주기 규칙은 멀티 아키텍처 이미지의 플랫폼별 매니페스트를 지워 pull을 깨뜨리므로 만들지 않고, 있으면 경고합니다.
- ECR 기본 스캔 결과는 플랫폼별 이미지 매니페스트에 붙고 인덱스 태그로는 읽히지 않습니다.
- `ecr/nginx-hardened-deploy.yaml`의 계정·digest는 예시이고, 스크립트가 실제 값으로 바꾼 사본을 `.state`에 만들어 적용합니다. 저장소와 이미지 요금은 본인 계정에 청구됩니다.

## 정리

```bash
CTX=cs9-week6
kubectl --context $CTX delete pod hello-pod bad-image crash --ignore-not-found
kubectl --context $CTX delete deployment hello-web --ignore-not-found
kubectl --context $CTX delete pod -l app=hello-web-debug --ignore-not-found
kubectl --context $CTX delete namespace settlement psa-privileged psa-baseline psa-warn-only --ignore-not-found
helm uninstall falco -n falco --kube-context $CTX
kubectl --context $CTX delete namespace falco --ignore-not-found
docker image rm cs9-week6/nginx-hardened:local
docker buildx rm cs9-week6-builder            # ECR 실습을 했다면
# ECR 저장소까지 지우려면(되돌릴 수 없음):
# aws ecr delete-repository --region "$AWS_REGION" --repository-name "$ECR_REPOSITORY" --force

./run-lab.sh down      # 클러스터 멈추기 (이미지 유지)
./run-lab.sh clean     # cs9-week6 프로필 지우기 (다른 프로필과 Docker 이미지는 그대로)
```

`clean`은 `minikube delete -p cs9-week6`만 실행하고, 같은 이름의 Docker 볼륨이 남아 있으면 그것까지 지웁니다(남은 볼륨이 있으면 다음 `up`이 `K8S_APISERVER_MISSING`으로 실패합니다). 실행 시간 기록과 Trivy 캐시가 든 `.state` 폴더는 남으니 필요 없으면 직접 지우세요.

## 안전 수칙

- 실습 대상은 로컬 minikube 프로필 `cs9-week6`뿐입니다. `lab-a`·`lab-b`·`verify`는 현재 컨텍스트를 `cs9-week6`로 바꾸고, 나머지는 `--context`로만 가리킵니다. 운영 클러스터 컨텍스트에서 실행하지 마세요.
- `psa/11`·`12`·`14`·`15`·`16`·`20`은 **일부러 위험하게 만든** 매니페스트입니다(privileged, hostNetwork, hostPath 등). PSA가 거부하는 모습을 보려는 것이니 실제 클러스터에 적용하지 마세요.
- ECR 실습은 선택이고 본인 계정에 쓰기가 일어납니다. 계정 ID·리전·저장소 이름은 환경 변수로만 받고 저장소에 적지 않습니다.
- `.state`(실행 기록, 스캔 결과, 렌더링한 배포 매니페스트)는 커밋하지 마세요.

## CI

`.github/workflows/container-security-lab.yml`이 이 폴더가 바뀔 때만 돕니다. 클러스터는 띄우지 않고 다음을 확인합니다.

- 모든 스크립트의 ShellCheck와 `bash -n`
- 모든 YAML 파싱, `falco/values.yaml`의 규칙과 `falco/shell-in-settlement-rule.yaml`이 같은지, `rule_matching: all`인지
- `run-lab.sh --dry-run`을 하위 명령마다, `DRY_RUN=1 ecr/push-to-ecr.sh`
- `trivy config`(버전·체크섬 고정 바이너리): Dockerfile은 모든 심각도 0건, 준수 매니페스트는 HIGH/CRITICAL 0건(KSV-0014만 `trivy/config-ignore.yaml`에 사유와 함께 제외), 일부러 위험한 PSA 파일은 게이트에서 빼되 KSV-0017·KSV-0009가 여전히 잡히는지 확인
