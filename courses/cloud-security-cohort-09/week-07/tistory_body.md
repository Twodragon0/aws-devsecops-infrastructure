안녕하세요, Twodragon입니다.

지난주 카드 `W6-001`에 답하지 못한 줄이 하나 남아 있습니다. 정산 워커 파드의 셸 알림을 격리하고 증거를 남겼는데, 릴리스 기록의 승인 digest는 `sha256:aaaa…`, 실제로 돌던 이미지는 `sha256:bbbb…`, 매니페스트는 `:latest`였습니다. **승인하지 않은 이미지가 어떻게 클러스터까지 왔을까요?**

그 답은 코드가 이미지가 되어 클러스터에 닿기까지의 길, 곧 CI/CD 파이프라인에 있습니다. 그래서 앞부분에서는 **CI/CD와 소프트웨어 공급망이 무엇인지, GitHub Actions 워크플로를 어떻게 읽는지 보고, 내 노트북에서 빌드 → 검사 → 레지스트리 → digest 배포를 한 바퀴 돌리면서 `bbbb…` 상황을 직접 재현합니다.** 뒷부분에서는 그 길에 검사·서명·검증·실패 중단 조건을 놓고, 파이프라인 자격 증명과 승인·예외·롤백 기준을 정합니다.

이번 주 과제(12월 10일 마감)에서 Trivy·Pod Security Admission·Falco를 DevOps 8단계 위에 배치해 보셨을 겁니다. 오늘은 그 세 지점 **사이의 빈칸**을 채웁니다. 검사 결과로 정말 멈추는지, 검사한 그 이미지가 배포되는지, 배포하는 자격 증명은 누가 쓸 수 있는지입니다.

온라인 수업은 10시부터 12시까지, 20분씩 다섯 번 집중하고 사이에 5분씩 쉽니다. 앞의 두 블록은 기초와 실습, 뒤의 세 블록은 보안입니다. 실습 명령과 출력은 모두 이 글을 쓰며 macOS의 Docker Desktop(Engine 29.9.2), minikube v1.39.0(Kubernetes v1.37.0), Trivy 0.69.3, cosign v3.1.6에서 직접 실행한 결과입니다.

![7주차 한눈에 보기: CI/CD, 공급망, GitHub Actions 읽기, 로컬 실습, 서명과 검증, 자격 증명과 예외 여섯 단계와 수업이 끝나면 할 수 있는 네 가지](./images/00_week7_overview.png)

## 지난 여섯 주가 이번 실습에 어떻게 쓰일까요?

| 가져올 자료 | 이번에 할 일 |
| --- | --- |
| [1주차 네트워크와 신뢰 경계](https://twodragon.tistory.com/712) | 코드 저장소, CI 러너, 이미지 레지스트리, 클러스터 사이에 신뢰 경계를 긋습니다. 러너는 우리 VPC 밖에 있습니다. |
| [2주차 AWS 아키텍처](https://twodragon.tistory.com/713) | ECR과 EKS가 놓인 계정, 그리고 파이프라인이 AWS로 들어오는 경로를 그림에 표시합니다. |
| [3주차 보안·FinOps 운영표](https://twodragon.tistory.com/714) | 스캔 요금과 러너 시간의 비용 담당자, 예외를 승인할 사람을 운영표에서 찾습니다. |
| [4주차 개선 과제와 증적](https://twodragon.tistory.com/715) | 검사 실패와 예외 승인을 담당자·기한·재검증이 있는 개선 과제로 남깁니다. |
| [5주차 계정·로그 기준](https://twodragon.tistory.com/716) | 파이프라인 역할의 `AssumeRoleWithWebIdentity`와 ECR `PutImage` 기록을 CloudTrail에서 찾습니다. |
| [6주차 컨테이너·Kubernetes 런타임 보안](https://twodragon.tistory.com/717) | minikube와 digest 고정을 그대로 쓰고, `W6-001`의 승인 digest와 미뤄 둔 서명 검증 위치를 파이프라인 게이트로 옮깁니다. |

![1주차 네트워크 신뢰 경계부터 6주차 컨테이너 런타임 보안까지의 자료가 7주차 DevSecOps 파이프라인·공급망 무결성 실습에서 각각 어떻게 쓰이는지 보여 주는 흐름도](./images/01_week1_to_7_progression.png)

## 1. CI/CD와 DevSecOps: 코드가 운영까지 가는 길

**CI**(Continuous Integration, 지속적 통합)는 여러 사람이 고친 코드를 자주 합치고, 합칠 때마다 자동으로 빌드하고 테스트하는 습관입니다. **CD**는 두 가지 뜻으로 씁니다. 지속적 제공(Delivery)은 언제든 배포할 수 있는 결과물을 만들어 두고 사람이 배포를 결정하는 방식이고, 지속적 배포(Deployment)는 검사를 통과하면 운영까지 자동으로 나가는 방식입니다. 이 과정을 자동으로 돌리는 일련의 단계를 **파이프라인**이라고 부릅니다.

과제에서 쓴 DevOps 8단계(계획·개발·빌드·테스트·릴리스·배포·운영·모니터링, [일프로님의 데브옵스 한방정리](https://www.inflearn.com/blogs/4047) 구성)로 보면, 빌드와 테스트가 CI, 릴리스와 배포가 CD, 나머지가 운영과 관측입니다. **DevSecOps**는 이 단계마다 보안 검사를 넣자는 생각인데, 도구를 붙이는 것만으로는 부족합니다. 단계마다 **무엇을 보고, 결과가 나쁘면 멈추는가**를 정해 두어야 합니다. 과제의 Trivy(테스트), PSA(배포), Falco(운영)는 이미 세 단계에 자리를 잡았습니다.

![한눈에 보는 DevSecOps 지도: 계획부터 모니터링까지 8단계 색 띠, 단계별 보안 질문과 도구, 멈춤 조건, 그리고 개발 환경·GitHub Actions의 build·deploy 작업·레지스트리·EKS로 이어지는 환경 지도와 과제의 Trivy·PSA·Falco 위치](./images/07_devops_8_stages_gates.png)

8기 8주차 글은 Jenkins, GitHub Actions, GitLab CI, ArgoCD를 비교하고 SonarQube·Trivy를 붙이는 예시를 보여 줬습니다. 이번 기수는 도구 비교 대신 GitHub Actions 하나로 **멈추는 조건과 증거**에 집중합니다. 원리는 다른 CI 도구에도 그대로 옮겨집니다.

## 2. 소프트웨어 공급망: 내가 쓰지 않은 코드가 들어오는 길

우리 이미지에는 우리가 쓴 코드보다 남이 쓴 코드가 훨씬 많습니다. 이번 주 실습 이미지 하나도 Trivy가 만든 구성 목록(SBOM)에 구성 요소가 71개 들어 있었습니다. 소스 저장소, 오픈소스 의존성, 기준 이미지, 빌드에 쓰는 도구와 GitHub 액션, 빌드가 도는 러너, 결과를 보관하는 레지스트리, 배포 도구까지, 코드가 운영에 닿기까지 거치는 모든 것을 **소프트웨어 공급망**이라고 합니다. 이 중 어디 하나만 바뀌어도 운영에서 도는 것이 바뀝니다.

실제로 일어난 일 두 가지를 봅니다.

- **빌드 도구가 바뀐 경우.** 2025년 3월 14~15일, 널리 쓰이던 GitHub 액션 `tj-actions/changed-files`의 여러 버전 태그가 악성 커밋을 가리키도록 바뀌었습니다. 그 태그로 액션을 부른 워크플로는 러너 메모리의 비밀 값을 base64로 인코딩해 실행 로그에 찍었고, 공개 저장소의 로그가 가장 위험했습니다(CVE-2025-30066). 워크플로 파일은 한 글자도 바뀌지 않았습니다. [GitHub 보안 권고 GHSA-mrrh-fwg8-r2c3](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3)
- **의존성의 배포본이 바뀐 경우.** 2024년 3월, 압축 라이브러리 xz의 5.6.0·5.6.1 배포 tarball에서 악성 코드가 발견됐습니다. Git 저장소에는 없는 빌드 스크립트가 테스트 파일로 위장한 개체를 꺼내 라이브러리에 섞었습니다(CVE-2024-3094). 소스를 리뷰해도 배포본이 다르면 보이지 않습니다. [NVD CVE-2024-3094](https://nvd.nist.gov/vuln/detail/CVE-2024-3094)

두 사건 모두 “이름은 같은데 내용이 바뀌었다”는 점이 같습니다. 그래서 이번 주의 도구들은 이름(태그, 버전) 대신 **내용의 해시(커밋 SHA, 이미지 digest)를 고정하고, 누가 만들었는지 서명으로 확인하는 방향**입니다.

## 3. GitHub Actions 워크플로 읽는 법

GitHub Actions 문서의 용어로 정리하면, 저장소에서 일어난 **이벤트**(푸시, PR 등)가 **워크플로**(`.github/workflows/*.yml` 파일 하나)를 실행합니다. 워크플로는 **작업**(job) 여러 개로 이뤄지고, 작업은 **러너**라는 서버 한 대에서 돌며, 작업 안의 **단계**(step)는 셸 명령(`run`)이거나 남이 만든 **액션**(`uses`)입니다. 작업끼리는 기본으로 병렬로 돌고, 단계는 같은 러너에서 순서대로 돕니다. [GitHub Actions 이해하기](https://docs.github.com/en/actions/get-started/understand-github-actions)

```yaml
name: hello
on:
  push:
    branches: [main]
permissions: {}
jobs:
  test:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: echo "commit $GITHUB_SHA on $RUNNER_OS"
```

`on`은 “main에 푸시하면”, `permissions: {}`는 “이 워크플로가 받는 GitHub 토큰(`GITHUB_TOKEN`)의 권한을 0에서 시작”, `runs-on`은 “GitHub이 빌려주는 우분투 러너 한 대”, `uses`는 “`actions/checkout` 저장소의 이 커밋 코드를 내 작업 안에서 실행”이라는 뜻입니다.

보안 관점에서 기억할 것은 하나입니다. **`uses` 한 줄이 공급망입니다.** 그 액션은 같은 작업의 토큰, 앞 단계에서 설정한 AWS 자격 증명, 체크아웃한 소스에 닿을 수 있습니다. 2절의 `tj-actions` 사건이 바로 이 경로였고, 그래서 위 예시는 태그(`@v7`) 대신 전체 커밋 SHA로 액션을 고정했습니다.

![GitHub Actions 워크플로 파일의 이벤트, 권한, 작업, 단계가 실행될 때 이벤트 하나, 러너 한 대씩의 build·deploy 작업, 같은 작업 안의 단계가 공유하는 토큰과 자격 증명으로 이어지는 구조](./images/08_github_actions_anatomy.png)

## 4. 실습: 내 노트북에서 파이프라인 한 바퀴

GitHub 계정이나 AWS 없이 파이프라인의 핵심 동작을 손으로 확인합니다. 6주차의 minikube를 쓰고, Docker로 빌드하고, Trivy로 검사하고, 로컬 레지스트리에 올려 digest로 배포합니다. 준비물은 Docker Desktop, minikube, kubectl, Trivy, jq입니다(macOS: `brew install minikube kubectl trivy jq cosign`). 전체 명령은 공개 실습 키트 [supply-chain-lab](https://github.com/Twodragon0/aws-devsecops-infrastructure/tree/main/EKS/k8s/supply-chain-lab)의 `run-lab.sh`에 있고(수업 전날 `./run-lab.sh preflight up build`로 이미지와 DB를 미리 받아 두세요), 글에서는 핵심만 봅니다.

먼저 클러스터와, 노트북과 노드가 같은 이름(`localhost:5001`)으로 쓰는 레지스트리를 만듭니다. 레지스트리를 minikube 네트워크에 붙이고 노드의 containerd에 그 주소를 알려 주는 방식으로, kind 공식 문서의 로컬 레지스트리 구성과 같습니다. [kind 로컬 레지스트리](https://kind.sigs.k8s.io/docs/user/local-registry/)

```bash
minikube start -p cs9-week7 --driver=docker
docker run -d --restart=always -p 127.0.0.1:5001:5000 --name cs9-registry registry:3
docker network connect cs9-week7 cs9-registry
minikube -p cs9-week7 ssh -- "sudo mkdir -p /etc/containerd/certs.d/localhost:5001 && printf '[host.\"http://cs9-registry:5000\"]\n  capabilities = [\"pull\", \"resolve\"]\n' | sudo tee /etc/containerd/certs.d/localhost:5001/hosts.toml"
```

**① 빌드와 검사 게이트.** 실습 이미지는 6주차 과제의 하드닝 nginx(기준 이미지 digest 고정 + `apk upgrade` + 비root)에 정적 페이지 한 장을 얹은 것입니다. 검사 기준은 “HIGH·CRITICAL 1건 이상이면 멈춘다”이고, Trivy에서는 `--exit-code 1`이 그 뜻입니다. 네 가지 경우를 돌려 종료 코드를 봤습니다.

```text
# 아래 trivy 명령에는 모두 --platform linux/arm64를 붙였습니다(Apple Silicon 기준, 이유는 ②에서)
$ trivy image --quiet --severity HIGH,CRITICAL --exit-code 1 <기준 nginx 1.29-alpine@sha256:0c79…>
종료 코드 1 → 중단   (CRITICAL 1, HIGH 70)
$ trivy image --quiet --severity HIGH,CRITICAL --exit-code 1 localhost:5001/cs9-web:release
종료 코드 0 → 통과   (alpine 3.23.4, 0건)
$ trivy image --quiet --severity HIGH,CRITICAL --exit-code 1 localhost:5001/cs9-web:no-such-tag
종료 코드 1 → 중단   (이미지를 찾지 못한 검사기 오류)
$ trivy image --quiet --severity HIGH,CRITICAL <기준 nginx>      # --exit-code 없음
종료 코드 0 → 파이프라인은 '통과'로 읽는다
```

마지막 줄이 이번 주의 첫 함정입니다. Trivy의 기본 종료 코드는 결과와 관계없이 0이라, `--exit-code`를 빼면 71건이 나와도 파이프라인은 초록색입니다. 반대로 셋째 줄처럼 검사기 자체가 실패해도 종료 코드가 0이 아니어서 멈춥니다. **결과가 없으면 통과가 아니라 중단**(fail closed)이 되도록 설계한 셈입니다. [Trivy 종료 코드](https://trivy.dev/latest/docs/configuration/others/#exit-code)

**② 레지스트리와 digest, SBOM.** 통과한 이미지를 올리면 레지스트리가 내용의 해시인 digest를 돌려줍니다. 이 값이 이번 실행의 승인 후보입니다. 같은 digest 이름으로 CycloneDX SBOM(소프트웨어 구성 목록)도 저장합니다.

```bash
docker push localhost:5001/cs9-web:release
docker buildx imagetools inspect localhost:5001/cs9-web:release --format '{{json .Manifest}}' | jq -r .digest
# Apple Silicon은 linux/arm64, Intel·Windows(WSL2)는 linux/amd64
trivy image --platform linux/arm64 --format cyclonedx -o sboms/<digest>.cdx.json localhost:5001/cs9-web@<digest>
```

이번 실행의 digest는 `sha256:b6d9895cf057…`였고(`apk upgrade` 때문에 빌드할 때마다 바뀝니다), SBOM은 CycloneDX 1.6에 구성 요소 71개였습니다. `--platform`이 필요한 이유는 이렇습니다. Docker Desktop처럼 containerd 이미지 저장소를 쓰는 Docker는 빌드할 때 최소 수준(`mode=min`)의 **빌드 출처 증명**(attestation manifest)을 이미지 옆에 붙여 올립니다. 그래서 레지스트리의 digest는 이미지 하나가 아니라 “이미지 + 출처 증명” 묶음(인덱스)을 가리키고, Trivy는 플랫폼을 지정하지 않으면 `no child with platform linux/amd64 in index`로 실패했습니다. 그 출처 증명에는 기준 이미지 digest `nginx-unprivileged@1.29-alpine?digest=sha256:0c79…`가 적혀 있었지만 **서명은 없었습니다.** 누구나 쓸 수 있는 기록이라는 뜻이고, 6절에서 서명된 출처 증명과 비교합니다. [Docker 빌드 증명](https://docs.docker.com/build/metadata/attestations/) · [Docker 빌드 출처 증명](https://docs.docker.com/build/metadata/attestations/slsa-provenance/)

**③ digest로 배포하고, 태그를 바꿔치기해 봅니다.** 6주차 매니페스트처럼 `image:`에 digest를 적어 배포한 뒤, “파이프라인 밖의 누군가”가 패치하지 않은 이미지를 **같은 태그** `:release`로 다시 올렸다고 해 봅시다.

```text
승인 digest   sha256:b6d9895cf05716e3a7a0c0b3cee241474675bebb395837a9880c12edf2531e95
:release 태그 sha256:11f07ca10fa7041f4b4c7f983329f46402895e133ac231be58965523f4a81d80  ← 태그가 옮겨졌다

$ kubectl get pods -l app=cs9-web -o custom-columns=NAME:.metadata.name,IMAGEID:.status.containerStatuses[0].imageID
cs9-web-7bd4cfc567-wzvr4   localhost:5001/cs9-web@sha256:b6d9895cf05716e3a7a0c0b3cee241474675bebb395837a9880c12edf2531e95      # digest로 고정한 배포는 그대로

$ trivy image --exit-code 1 ... localhost:5001/cs9-web:release
HIGH·CRITICAL 71건 → 중단                              # 같은 게이트를 태그에 걸면 멈춘다

$ kubectl set image deploy/cs9-web web=localhost:5001/cs9-web:release   # 게이트를 건너뛴 배포
$ kubectl get pods ...
cs9-web-95dff4fbc-6zmrm   localhost:5001/cs9-web@sha256:11f07ca10fa7041f4b4c7f983329f46402895e133ac231be58965523f4a81d80      # 승인하지 않은 이미지가 돈다
```

이것이 `W6-001`의 `bbbb…`입니다. 매니페스트에는 태그만 있으니 “무엇이 돌고 있나”는 레지스트리에 마지막으로 올린 사람이 정하고, 그 사람이 파이프라인을 거쳤는지는 아무도 확인하지 않았습니다. 승인 digest를 지금 게이트에 다시 통과시킨 뒤 그 digest로 재적용하자 파드는 `b6d9895cf057…`로 돌아왔습니다.

![로컬 실습 시퀀스 다이어그램: 빌드, Trivy 게이트의 중단과 통과, 레지스트리 digest, SBOM 저장, digest 배포, 파이프라인 밖의 같은 태그 푸시, 태그 배포로 승인되지 않은 digest가 실행되는 과정](./images/09_local_lab_sequence.png)

이 실습에서 빠진 것이 두 가지입니다. 하나는 **“승인 digest가 정말 우리 파이프라인에서 나왔나”를 증명하는 방법**(서명과 출처 증명), 다른 하나는 **레지스트리에 아무나 올리지 못하게 하는 자격 증명 관리**입니다. 뒷부분에서 차례로 채웁니다. 실습이 끝나면 `minikube delete -p cs9-week7`과 `docker rm -f cs9-registry`로 정리합니다.

## 5. 빌드 단계 검사: 무엇을 보고, 언제 멈출까요?

빌드 단계에서 보는 것은 소스 코드의 위험한 패턴(SAST), 커밋에 섞인 비밀 값, 의존성과 그 목록(SBOM)입니다. AWS에서는 Inspector SBOM Generator가 이미지에서 CycloneDX 호환 SBOM을 만들고 Inspector Scan API가 구성 요소별 취약점을 평가하며, 이 결과로 워크플로를 통과시키거나 실패시키도록 구성할 수 있습니다. [Inspector CI/CD 연동](https://docs.aws.amazon.com/inspector/latest/user/scanning-cicd.html) · [Inspector GitHub Actions](https://docs.aws.amazon.com/inspector/latest/user/cicd-inspector-github-actions.html)

![PR·리뷰, 빌드, 검사, 서명·증명, 승인, 배포 전 검증, 배포, 클러스터 입구 여덟 단계와 각 단계에서 배포를 멈추는 조건을 정리한 파이프라인 게이트 지도](./images/02_pipeline_stage_gates.png)

여기에도 4절과 같은 함정이 있습니다. Inspector GitHub Action 설명서에 따르면 **액션 자체는 임계값을 넘어도 실패하지 않습니다.** `vulnerability_threshold_exceeded` 출력을 `1`로 바꿀 뿐이라, 멈추려면 그 값을 보는 단계를 따로 둬야 합니다. 반대로 `fail_on_malicious_packages`를 켜면 악성 패키지가 하나라도 보고되거나 개수를 읽지 못할 때 실패하고, 무시 목록으로도 건너뛸 수 없습니다. [Inspector 취약점 스캔 액션](https://github.com/aws-actions/vulnerability-scan-github-action-for-amazon-inspector)

그래서 중단 조건을 숫자로 적습니다. 아래 값은 수업용 가상 서비스의 **예시 기준**입니다. 값은 팀마다 달라도 “몇 건부터 멈추는가”와 “예외가 가능한가” 칸은 반드시 채웁니다.

| 검사 | 중단 조건 (수업용 예시) | 예외 |
| --- | --- | --- |
| 비밀 값 검출 | 1건 이상 | 불가. 값을 폐기·교체한 뒤 다시 빌드 |
| 악성 패키지 | 1건 이상 | 불가 |
| 수정본이 있는 Critical 취약점 | 1건 이상 | 최대 7일, 보안 리드 승인 |
| 수정본이 있는 High 취약점 | 1건 이상 | 최대 30일, 서비스 리드와 보안 리드 승인 |
| SAST 높은 심각도 | 1건 이상 | 오탐 판정 시 규칙 단위 예외, 최대 30일 |
| 검사기 오류, SBOM 생성 실패, 결과 누락 | 발생 즉시 | 불가. 결과가 없으면 통과가 아니라 중단 |
| 서명·출처 증명 검증 실패 | 발생 즉시 | 불가 |

마지막 두 줄이 핵심입니다. 검사기가 결과를 내지 못했거나 서명을 확인하지 못했다면, 그것은 “문제 0건”이 아니라 “모른다”이므로 예외 없이 멈춥니다. 수정본이 없는 Critical은 중단 개수에서 뺐지만 담당자와 재검토일이 있는 개선 과제로 남깁니다. 중단 조건은 일부러 실패시키는 시험(4절의 기준 nginx처럼)으로 정말 멈추는지 확인해야 증거가 됩니다.

## 6. 서명과 출처 증명: “이 digest는 우리 파이프라인이 만들었다”

검사를 통과한 이미지에는 두 가지를 붙입니다. 하나는 **서명**, 다른 하나는 **출처 증명**(provenance attestation)입니다. 서명은 “이 digest를 이 신원이 승인했다”를, 출처 증명은 “이 digest가 어떤 저장소의 어떤 커밋에서, 어떤 워크플로로, 어떤 빌드 플랫폼에서 만들어졌다”를 말합니다. 4절의 Docker 출처 증명과 다른 점은 **빌드 플랫폼이 서명해서, 빌드 뒤에 내용을 바꾸면 검증에서 드러난다**는 것입니다.

cosign은 GitHub Actions 같은 OIDC 공급자로 인증해 키 파일 없이(keyless) 서명합니다. GitHub Actions에서 서명하면 인증서의 발급자는 `https://token.actions.githubusercontent.com`, 신원은 서명한 워크플로 파일의 경로와 참조입니다. 그래서 검증할 때 “누가 서명했어야 하는지”를 정확히 적습니다. 서명이 “있다”만 확인하면 공격자가 자기 저장소에서 만든 서명도 통과합니다. [cosign 컨테이너 서명](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) · [cosign 검증](https://docs.sigstore.dev/cosign/verifying/verify/)

출처 증명은 SLSA 형식을 따릅니다. 현재 명세는 v1.2(승인 상태)이고, Build 트랙은 L1(출처 정보 있음), L2(호스팅된 빌드 플랫폼이 서명한 출처 정보로 빌드 이후 변조 방지), L3(강화된 빌드 플랫폼으로 빌드 도중 변조 방지)로 올라갑니다. 출처 정보는 `predicateType`이 `https://slsa.dev/provenance/v1`인 in-toto Statement로 대상 digest와 묶입니다. GitHub의 artifact attestations는 이 출처 증명을 Sigstore로 서명해 만들어 주며, GitHub 문서는 이것만으로 SLSA v1.0 Build Level 2를 제공한다고 설명합니다. Free·Pro·Team 플랜에서는 공개 저장소에서만 쓸 수 있습니다. [SLSA v1.2](https://slsa.dev/spec/v1.2/) · [Build 트랙 단계](https://slsa.dev/spec/v1.2/build-track-basics) · [artifact attestations 개념](https://docs.github.com/en/actions/concepts/security/artifact-attestations)

아래는 정산 워커의 빌드 작업 예시입니다. **계정 ID, 저장소·역할 이름은 수업용 예시 값**이고, `./ci/scan-source.sh`는 팀의 SAST·비밀 값 검사 도구로 바꿀 자리입니다. 액션 SHA와 버전 주석은 2026-11-27에 최신 릴리스와 대조한 값이니 쓰기 전에 다시 확인하세요.

```yaml
name: release
on:
  push:
    branches: [main]
permissions: {}
env:
  IMAGE: 123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/settlement-worker
jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write
      attestations: write
      artifact-metadata: write
    outputs:
      digest: ${{ steps.push.outputs.digest }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - name: SAST와 비밀 값 검사 (수업용 자리표시자, 1건 이상이면 실패)
        run: ./ci/scan-source.sh
      - uses: aws-actions/configure-aws-credentials@45666896f5d8e0f10ae255413f3a4cdd03bdc8f5 # v6.3.1
        with:
          role-to-assume: arn:aws:iam::123456789012:role/gha-settlement-build
          aws-region: ap-northeast-2
      - uses: aws-actions/amazon-ecr-login@7290e214a610b32bc0eef81748948b6d466a8783 # v2.2.0
      - uses: docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069 # v4.4.1
      - id: push
        uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc # v7.4.0
        with:
          push: true
          tags: ${{ env.IMAGE }}:${{ github.sha }}
      - id: inspector
        uses: aws-actions/vulnerability-scan-github-action-for-amazon-inspector@6b57bbc6000f30afb3cfc2d00b9c442ddc4f1fc9 # v1.7.0
        with:
          artifact_type: container
          artifact_path: ${{ env.IMAGE }}@${{ steps.push.outputs.digest }}
          critical_threshold: 1
          high_threshold: 1
          threshold_fixable_only: true
          fail_on_malicious_packages: true
          output_sbom_path: sbom.json
      - name: 임계값을 넘으면 중단
        if: steps.inspector.outputs.vulnerability_threshold_exceeded != '0'
        run: exit 1
      - uses: sigstore/cosign-installer@881c63bd87e38389154debd8331404ce7ca8a3ab # v4.1.4
      - name: 검사를 통과한 digest에만 서명
        env:
          DIGEST: ${{ steps.push.outputs.digest }}
        run: cosign sign --yes "$IMAGE@$DIGEST"
      - name: 출처 증명
        uses: actions/attest@1e69f48acb82d1966a394da916b4c1698aa569d6 # v4.2.2
        with:
          subject-name: ${{ env.IMAGE }}
          subject-digest: ${{ steps.push.outputs.digest }}
          push-to-registry: true
```

임계값 확인은 `!= '0'`으로 써서 출력이 비거나 이상하면 중단으로 떨어지게 했습니다. 이미지는 검사 전에 레지스트리에 올라가지만 서명은 모든 검사를 통과한 뒤에만 붙습니다. **레지스트리에 있다는 것과 배포해도 된다는 것은 다른 뜻**이고, 그 차이를 서명이 표시합니다. 비공개 저장소에서 기본 설정의 cosign으로 keyless 서명을 하면 서명 기록이 공개 투명성 로그(Rekor)에 남아 저장소·워크플로 경로가 함께 공개된다는 점은 미리 알아 둡니다. `artifact-metadata: write`는 `push-to-registry`가 저장 기록을 남길 때 쓰는 권한입니다. [keyless 서명의 동작](https://docs.sigstore.dev/cosign/signing/overview/) · [actions/attest](https://github.com/actions/attest)

이 워크플로를 GHCR로 옮겨 공개 시험 저장소에서 실제로 돌렸습니다. 그 결과 이미지는 누구나 검증해 볼 수 있으니, 4절의 노트북에서 그대로 실행해 보세요(읽기만 합니다).

```text
$ cosign verify ghcr.io/twodragon0/cs9-supply-chain-lab@sha256:83e4… \
    --certificate-identity https://github.com/Twodragon0/cs9-supply-chain-lab/.github/workflows/release.yml@refs/heads/main \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com
  - The cosign claims were validated
  - The code-signing certificate was verified using trusted certificate authority certificates
종료 코드 0

$ cosign verify ... --certificate-identity https://github.com/attacker-org/cs9-supply-chain-lab/.github/workflows/release.yml@refs/heads/main ...
종료 코드 1
Error: no matching attestations: failed to verify certificate identity: no matching CertificateIdentity found, …

$ gh attestation verify oci://ghcr.io/twodragon0/cs9-supply-chain-lab@sha256:83e4… -R Twodragon0/cs9-supply-chain-lab --format json
predicateType  https://slsa.dev/provenance/v1
커밋           394fe76a8f02a9aac563a79fa952f28126d1e294
워크플로       https://github.com/Twodragon0/cs9-supply-chain-lab/.github/workflows/release.yml@refs/heads/main
실행           https://github.com/Twodragon0/cs9-supply-chain-lab/actions/runs/45980276115/attempts/1
```

서명 자체는 유효해도 **기대한 신원이 아니면 거부**됩니다. 출처 증명은 그 digest가 어느 커밋에서, 어느 실행으로 빌드됐는지까지 알려 줍니다. 4절의 `11f07ca10fa7…`에는 이 둘이 모두 없으니, 검증하는 곳이 한 군데만 있었어도 배포는 멈췄을 겁니다.

## 7. 배포 전 검증: 6주차의 질문, 검증은 어디서 하나요?

6주차에 “서명만 하고 배포 단계에서 검증하지 않으면 통제가 아니다”라고 하고 검증 위치는 이번 주로 미뤘습니다. 답은 두 곳입니다.

첫째는 **파이프라인의 배포 작업**입니다. 배포 직전에 서명과 출처 증명을 확인하고 실패하면 멈춥니다. 빨리 실패하고 이유가 로그에 남지만, 4절의 `kubectl set image`처럼 다른 경로의 배포는 이 검사를 거치지 않습니다.

둘째는 **클러스터 입구**입니다. Sigstore policy-controller는 `policy.sigstore.dev/include: "true"` 레이블을 붙인 네임스페이스에서, 이미지 digest가 `ClusterImagePolicy`의 패턴과 맞으면 증명을 확인합니다. 6주차의 Pod Security Admission과 달리 Deployment 같은 상위 리소스에도 정책을 적용하고, 어떤 정책과도 맞지 않는 이미지는 `no-match-policy` 설정이 없으면 거부합니다. [Sigstore policy-controller](https://docs.sigstore.dev/policy-controller/overview/)

![keyless 서명 시퀀스 다이어그램: build 작업이 Fulcio 인증서로 서명하고 출처 증명을 저장한 뒤, deploy 작업의 cosign verify·gh attestation verify와 클러스터 입구의 policy-controller가 신원과 출처 증명을 확인하는 과정](./images/03_sign_attest_verify_sequence.png)

그래서 수업의 권장안은 **둘 다**입니다. 파이프라인 검증은 빠른 피드백, 클러스터 입구 검증은 우회할 수 없는 마지막 관문입니다. 배포 작업은 다음과 같이 씁니다.

```yaml
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: prod
    permissions:
      contents: read
      id-token: write
      attestations: read
    env:
      DIGEST: ${{ needs.build.outputs.digest }}
    steps:
      - uses: aws-actions/configure-aws-credentials@45666896f5d8e0f10ae255413f3a4cdd03bdc8f5 # v6.3.1
        with:
          role-to-assume: arn:aws:iam::123456789012:role/gha-settlement-deploy
          aws-region: ap-northeast-2
      - uses: aws-actions/amazon-ecr-login@7290e214a610b32bc0eef81748948b6d466a8783 # v2.2.0
      - uses: sigstore/cosign-installer@881c63bd87e38389154debd8331404ce7ca8a3ab # v4.1.4
      - name: 서명 검증 (서명한 워크플로와 발급자까지 확인)
        run: |
          cosign verify "$IMAGE@$DIGEST" \
            --certificate-identity "https://github.com/learning-org/settlement-worker/.github/workflows/release.yml@refs/heads/main" \
            --certificate-oidc-issuer "https://token.actions.githubusercontent.com"
      - name: 출처 증명 검증
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh attestation verify "oci://$IMAGE@$DIGEST" -R learning-org/settlement-worker
      - name: digest로 배포 (수업용 자리표시자)
        run: ./ci/deploy.sh "$IMAGE@$DIGEST"
```

검증도 레지스트리를 읽어야 하므로 배포 역할을 먼저 받고 ECR에 로그인합니다. 배포 역할에는 ECR 읽기 권한(`ecr:GetAuthorizationToken`, `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`)과 배포에 필요한 권한만 줍니다. `gh attestation verify`는 공개 이미지라도 GitHub API 토큰(`GH_TOKEN`, `attestations: read`)이 있어야 동작하고, 터미널이 아닌 곳에서는 성공해도 아무것도 출력하지 않으므로 증적으로는 `--format json`을 남깁니다. [artifact attestations 검증](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)

클러스터 쪽 정책은 처음에는 `mode: warn`으로 걸어 위반 워크로드를 먼저 찾고, 정리한 뒤 `mode` 줄을 지워 기본값인 거부로 바꿉니다. `mode: warn`은 이 정책에 맞는 이미지에만 적용되므로, 도입 기간에는 `config-policy-controller` ConfigMap의 `no-match-policy`도 `warn`으로 두고 사이드카·다른 서비스 이미지를 함께 정리합니다. 6주차에 PSA를 `warn`·`audit`에서 `enforce`로 옮긴 순서와 같습니다.

```yaml
apiVersion: policy.sigstore.dev/v1beta1
kind: ClusterImagePolicy
metadata:
  name: settlement-release-provenance
spec:
  mode: warn
  images:
    - glob: "123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/settlement-worker**"
  authorities:
    - name: settlement-release-workflow
      keyless:
        identities:
          - issuer: https://token.actions.githubusercontent.com
            subjectRegExp: "^https://github.com/learning-org/settlement-worker/\\.github/workflows/release\\.yml@refs/heads/main$"
      signatureFormat: bundle
      attestations:
        - name: require-slsa-provenance
          predicateType: https://slsa.dev/provenance/v1
```

cosign v3부터 번들 형식이 기본입니다. policy-controller 0.13.1로 시험해 보니 `actions/attest` 출처 증명은 통과했지만, `cosign sign` 번들 서명만 요구하는 정책은 'bundle support for image signatures is not yet implemented'로 거부됐습니다. 그래서 클러스터 입구에서는 출처 증명(`attestations`)을 확인하고, `cosign verify`는 배포 작업에서 합니다.

## 8. 파이프라인 자격 증명: 오래 사는 키 대신 짧은 토큰

검사와 서명을 갖춰도 파이프라인 자격 증명이 새면 공격자는 파이프라인을 건너뛰고 레지스트리에 직접 이미지를 올릴 수 있습니다. 4절에서 우리가 `:release`를 덮어쓴 일을 남의 손으로 하는 셈입니다. 네 가지를 점검합니다.

![가상 저장소 settlement-worker의 장기 액세스 키, 토큰 권한, 태그 참조 액션, 바로 배포, force push 허용 상태를 OIDC 역할, 최소 권한, SHA 고정, 보호된 환경, 규칙 집합으로 바꾸는 목표와 OIDC 신뢰 사슬](./images/04_pipeline_credential_hardening.png)

**AWS 접근은 OIDC로 받습니다.** 장기 자격 증명을 시크릿에 두지 않고 실행마다 짧은 토큰을 받습니다. 작업이 GitHub에서 서명된 ID 토큰을 받아 STS에 내밀면, STS는 IAM 역할의 신뢰 정책과 토큰의 `aud`·`sub`를 비교해 맞을 때만 임시 자격 증명을 줍니다. `id-token: write`는 토큰을 요청하는 권한일 뿐 리소스를 바꾸는 권한이 아닙니다. 신뢰 정책에는 반드시 `token.actions.githubusercontent.com:sub` 조건을 넣습니다. 이 조건이 없거나 와일드카드뿐이면 IAM이 정책 저장을 거부합니다. [GitHub OIDC로 AWS 연결](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) · [IAM의 GitHub OIDC 역할](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html#idp_oidc_Create_GitHub)

![OIDC 시퀀스 다이어그램: deploy 작업이 GitHub ID 토큰을 받아 STS에 제출하고, 신뢰 정책의 aud·sub 조건이 맞을 때 임시 자격 증명을 받아 배포하며, 그 기록이 CloudTrail에 남는 과정](./images/10_oidc_to_aws_sequence.png)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:learning-org/settlement-worker:environment:prod"
        }
      }
    }
  ]
}
```

위 신뢰 정책은 `prod` 환경을 참조하는 작업만 배포 역할을 맡게 합니다. 예시의 `sub`는 2026-07-15 이전에 만든 저장소 형식이고, 그 뒤에 만든 저장소는 `sub`에 소유자·저장소 ID가 들어가는 변경 불가 형식을 쓰므로 저장소의 형식에 맞춰 정책을 적습니다(9절에서 실제로 확인). [OIDC 변경 불가 subject](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims)

**GITHUB_TOKEN은 최소 권한으로 시작합니다.** 맨 위에 `permissions: {}`를 두고 작업마다 필요한 권한만 켭니다. 하나라도 적으면 나머지는 `none`이 되고, 조직 저장소는 조직의 기본 권한을 물려받으니 확인이 필요합니다. [GITHUB_TOKEN 권한](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) · [permissions 문법](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions)

**서드파티 액션은 커밋으로 고정합니다.** 8기 예시처럼 `@master`나 `@v4`로 부르면 실행 시점에 그 태그·브랜치가 가리키는 코드가 돌고, 2절의 `tj-actions` 사건이 바로 그 경로였습니다. 최근 GitHub 문서는 간접 의존성과 원본 저장소 신원까지 기록하는 워크플로 의존성 lockfile을 더 강한 방식으로 권합니다. 이번 예시는 어디서나 동작하는 전체 SHA 고정으로 썼습니다. [Actions 안전한 사용](https://docs.github.com/en/actions/reference/security/secure-use) · [워크플로 의존성 lockfile](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)

**운영 배포는 보호된 환경을 거칩니다.** 필수 검토자와 “Prevent self-review”를 켜면 배포를 시작한 사람이 스스로 승인하지 못하고, 환경 시크릿은 보호 규칙을 통과한 작업에만 열립니다. 브랜치 쪽에서는 규칙 집합으로 force push를 막습니다. 이 네 가지를 자동으로 점검하려면 [OpenSSF Scorecard](https://scorecard.dev/)의 검사 항목을 참고하세요. [배포 환경 관리](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [규칙 집합: force push 차단](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#block-force-pushes)

## 9. 실제 AWS에서: OIDC로 ECR에 올리고, 막혀야 할 것은 막히는지

4절은 노트북 안에서, 6~8절은 원고의 YAML로 설명했습니다. 이번에는 같은 흐름을 **실제 AWS 계정과 GitHub**에서 돌렸습니다. 공개 시험 저장소 `Twodragon0/cs9-supply-chain-lab`에 [ECR·OIDC 워크플로](https://github.com/Twodragon0/cs9-supply-chain-lab/blob/main/.github/workflows/ecr-oidc.yml)를 두고, AWS 계정에는 GitHub OIDC 공급자, 태그 변경 불가 ECR 저장소 하나, 역할 두 개(빌드는 main 브랜치만, 배포는 `prod` 환경만)를 만들었습니다.

정상 흐름 하나만 보면 “잘 된다”까지만 알 수 있습니다. 그래서 **막혀야 할 다섯 가지**를 같은 실행에 함께 넣고, 기대한 오류가 정확히 났을 때만 그 작업이 성공하도록 짰습니다. 결과는 [실행 48813650121](https://github.com/Twodragon0/cs9-supply-chain-lab/actions/runs/48813650121)이고, 여덟 작업이 모두 기대대로 끝났습니다.

![실제 AWS 실측 시나리오: GitHub OIDC로 build 역할을 맡아 ECR에 푸시하고 Inspector 게이트, cosign 서명, 출처 증명, prod 승인, 배포 전 검증을 거치는 정상 흐름과, prod 환경 없는 배포 역할, 같은 태그 재푸시, 배포 역할의 푸시, 취약 이미지, 예전 형식 sub 다섯 가지가 각각 기대한 오류로 막힌 결과](./images/11_aws_ecr_oidc_scenarios.png)

| 시나리오 | 무엇을 했나 | 실제 결과 | 막은 통제 (절) |
| --- | --- | --- | --- |
| 정상 | main 푸시 → OIDC build 역할 → ECR 푸시 → Inspector 게이트 → cosign 서명 → 출처 증명 → `prod` 승인 → 검증 후 배포 | `assumed-role/cs9-gha-build/GitHubActions`, `cosign verify OK`, `https://slsa.dev/provenance/v1` | 전부 (5~8절) |
| N1 | `prod` 환경이 없는 작업이 배포 역할을 맡으려 함 | `Not authorized to perform sts:AssumeRoleWithWebIdentity` | 신뢰 정책의 `sub` (8절) |
| N2 | 이미 있는 태그에 다른 이미지를 푸시 | `already exists ... and cannot be overwritten because the tag is immutable` | ECR 태그 변경 불가 (4절의 `bbbb…`) |
| N3 | 배포 역할로 새 이미지를 푸시 | 레이어 확인 요청이 `403 Forbidden` | 역할별 최소 권한 (8절) |
| N4 | 기준 nginx를 Inspector로 스캔 | 액션은 `success`, 출력은 `vulnerability_threshold_exceeded=1` → 다음 단계가 멈춤 | 출력을 보는 중단 단계 (5절) |
| N5 | 예전 형식 `sub`(`repo:Twodragon0/cs9-supply-chain-lab:…`)로 쓴 신뢰 정책 | N1과 같은 거부 | 변경 불가 `sub` 형식 (8절) |

실제로 돌려 보니 원고만으로는 보이지 않던 것이 네 가지 나왔습니다.

**첫째, `sub`가 예상과 달랐습니다.** 시험 저장소는 2026-11-27에 만들어서 변경 불가 형식을 씁니다. 토큰을 풀어 보니 `sub`는 `repo:Twodragon0@<owner_id>/cs9-supply-chain-lab@<repo_id>:ref:refs/heads/main`이었습니다. 저장소 설정은 `gh api repos/OWNER/REPO/actions/oidc/customization/sub`로 확인할 수 있습니다. 8절 예시처럼 `repo:OWNER/REPO:…`로 쓰면 N5처럼 아무 설명 없이 거부되니, 신뢰 정책을 쓰기 전에 이 값부터 확인합니다.

**둘째, 거부도 CloudTrail에 남습니다.** N1의 실패는 `AssumeRoleWithWebIdentity` `AccessDenied` 이벤트로 기록됐고, 사용자 이름 칸에 시도한 `sub`가 그대로 찍혔습니다. 자격 증명 액션이 재시도하느라 한 번의 실패가 이벤트 10건으로 늘었습니다. 5주차 수집 경로에서 “누가 어느 역할을 맡으려다 실패했나”를 이 값으로 찾습니다.

**셋째, 스캐너마다 숫자가 다릅니다.** 같은 기준 nginx를 4절의 Trivy는 Critical 1·High 70으로, Inspector는 Critical 22·High 101로 셌습니다. 빌드 이미지는 Inspector가 Critical 1·High 4를 찾았지만, 수정본이 있는 것만 세는 `threshold_fixable_only` 설정 때문에 게이트를 통과했습니다. 중단 조건표에 **어느 스캐너의 어떤 기준인지**까지 적어야 하는 이유입니다.

**넷째, 서명과 증명은 ECR 안에 이미지 곁에 저장됩니다.** 저장소에는 이미지 인덱스 옆에 cosign 서명과 출처 증명이 `application/vnd.dev.sigstore.bundle.v0.3+json` 형식의 별도 아티팩트로 들어갔습니다. 이 아티팩트에는 태그가 없습니다. 그래서 “태그 없는 이미지 정리” 같은 수명 주기 규칙을 만들기 전에, 서명과 증명이 함께 지워지지 않는지 먼저 확인해야 합니다(이 부분은 시험하지 않았습니다).

비용은 ECR 저장 용량과 Inspector 스캔 API 요금 정도입니다. 계정에 만든 리소스에는 모두 `Purpose=cs9-week7-lab` 태그를 달았고, 실습이 끝나면 역할 3개, OIDC 공급자, ECR 저장소를 지웁니다.

## 10. 미니 실습 | 어느 서비스의 파이프라인을 운영 배포에 연결할까요?

(공개 저장소로 가정) 같은 GitHub 조직의 두 저장소에 대해 얻었다고 가정한 **가상 점검 기록**입니다. 완료 기준은 ‘검사·서명·검증·자격 증명 네 칸마다 통제 하나와 그 통제가 실제로 배포를 멈춘다는 증거가 있다’입니다.

| 단계 | 증적 | 주문 API (`orders-api`) | 정산 워커 (`settlement-worker`) |
| --- | --- | --- | --- |
| 검사 | 이미지 스캔과 중단 단계 | Inspector 임계값 + `!= '0'`이면 `exit 1` | Inspector 실행, 중단 단계 없음 |
| 검사 | 실패 시험 기록 | 시험용 취약 이미지에서 작업 실패 확인 | 없음 |
| 서명 | 서명·출처 증명 | 검사 후 cosign 서명, 출처 증명 생성 | 없음, `:latest` 태그로 푸시 |
| 검증 | 배포 직전과 클러스터 입구 | `cosign verify` 신원 지정, `ClusterImagePolicy` `warn` 운영 중 | 없음 |
| 자격 증명 | AWS 접근 | OIDC, `sub`를 `environment:prod`로 제한 | 저장소 시크릿의 IAM 사용자 액세스 키 |
| 자격 증명 | 액션 참조와 토큰 권한 | 전체 SHA 고정, 작업별 최소 권한 | `@v4`·`@master`, 권한 설정 없음(조직 기본값 상속) |

**주문 API만 이번 기준을 충족합니다.** 정산 워커도 스캔은 돌지만 멈추는 단계가 없어 Critical이 나와도 배포가 진행되고(4절의 `--exit-code` 없는 Trivy와 같습니다), 서명이 없어 어떤 이미지가 파이프라인을 거쳤는지 구분할 수 없습니다. 무엇보다 장기 액세스 키는 러너 밖에서도 쓸 수 있어 우회 푸시를 막지 못합니다. 정산팀은 OIDC 전환과 키 비활성화, 중단 단계와 실패 시험, 서명·출처 증명, 클러스터 정책 `warn` 후 거부 전환을 차례로 진행합니다. 주문 API도 정책이 아직 `warn`이니 거부로 바꾸는 날짜를 카드에 적어 둡니다.

## 11. 승인·예외·롤백: 멈춘 다음에 누가 무엇을 결정하나요?

중단 조건만 있고 그다음 절차가 없으면 급한 날 누군가 검사 단계를 지웁니다. 그래서 세 가지를 미리 정합니다.

![검사기 오류, 예외 불가 항목, 임계값 초과, 유효한 예외 기록을 차례로 묻는 중단·예외 판정 흐름과 확인된 정상 digest의 세 조건, 같은 게이트를 거치는 롤백 기준](./images/05_failstop_exception_rollback.png)

**승인.** 운영 배포는 `prod` 환경의 필수 검토자가 승인합니다. 검토자는 서명·출처 검증 통과 여부, 열린 예외의 기한, 롤백 대상 digest를 봅니다. 배포를 시작한 사람은 스스로 승인하지 않습니다.

**예외.** 예외는 “이번만 넘어가자”가 아니라 기한이 있는 기록입니다. 대상 발견 항목, 적용 범위(저장소와 digest), 사유, 보완 통제, 담당자, 승인자(요청자와 다른 사람), 만료일을 남깁니다. Inspector 액션은 저장소 루트의 `.inspector-ignore`에 발견 항목 ID와 `# SNOOZE:YYYY-MM-DD`를 적으면 그 날짜(UTC, 당일 포함)까지만 무시하고 다음 날부터 다시 임계값에 포함시킵니다. Trivy라면 `.trivyignore.yaml`의 `expired_at`이 같은 역할입니다. “예외 불가” 항목은 이런 파일로도 넘기지 않습니다. [Inspector 액션의 무시 목록](https://github.com/aws-actions/vulnerability-scan-github-action-for-amazon-inspector) · [Trivy 무시 파일](https://trivy.dev/latest/docs/configuration/filtering/#trivyignoreyaml)

**롤백.** 롤백할 곳은 “어제 버전”이 아니라 **확인된 정상 digest**(known-good digest)입니다. 운영에 배포된 적이 있고, 우리 워크플로 신원의 서명·출처 검증을 지금 다시 통과하며, 현재 취약점 데이터로 중단 조건에 걸리지 않는 digest입니다. 4절에서 승인 digest를 게이트에 다시 통과시킨 뒤에야 되돌린 이유입니다. 그 digest마저 같은 침해 의존성을 담고 있다면 수정본으로 앞으로 나아가거나(roll forward) 서비스 리드가 기능 중단을 결정합니다.

## 12. 의존성 침해 공지를 받은 뒤 처음 15분

정산 워커가 쓰는 오픈소스 의존성이 악성 버전으로 공지됐다고 해 봅시다(**강의용 가정**). 버전을 올리기 전에 “어디에 들어갔고, 파이프라인에서 실행됐는가”부터 확인합니다. CI에서 설치하고 테스트를 돌리는 순간 그 코드는 러너에서 실행되고 그 작업의 자격 증명에 닿을 수 있기 때문입니다.

1. 0–5분, **보안 당번**은 공지의 출처와 영향 버전을 확인하고, digest별로 보관한 SBOM에서 영향 digest 목록을 만들어 지금 운영에서 도는지 표시합니다. 4절에서 SBOM을 digest 이름으로 저장한 이유가 이것이고, 키트의 `sbom-query` 단계가 이 검색을 합니다. SBOM이 없으면 15분 안에 답할 수 없습니다.
2. 5–10분, **플랫폼 담당자**는 운영 배포를 보류하고 영향 버전을 차단 목록에 올려 빌드가 실패하게 만듭니다. 그 의존성을 설치한 워크플로 실행이 가진 시크릿·역할·토큰 권한을 적고, 장기 키는 바로 교체합니다. OIDC 역할이었다면 5주차 수집 경로로 그 역할의 CloudTrail 기록을 조회합니다.
3. 10–15분, **서비스 담당자와 보안 당번**은 영향 버전이 없는 확인된 정상 digest로 게이트를 거쳐 롤백할지, 수정 버전으로 다시 빌드할지 고르고, 실행 로그·출처 증명·SBOM·잠금 파일 이력을 남깁니다. 런타임 침해가 의심되면 6주차 런북으로 넘깁니다.

![의존성 악성 버전 공지를 받은 보안 당번, 플랫폼 담당자, 서비스 담당·보안 당번이 0–5분, 5–10분, 10–15분에 할 일과 롤백·자격 증명 교체 등 15분 뒤 조치를 정리한 런북](./images/06_dependency_compromise_15min_runbook.png)

15분 뒤에는 닿을 수 있었던 비밀 값을 교체하고, 의심 역할은 IAM 활성 세션 취소로 기존 세션을 끊습니다. [IAM 역할 세션 취소](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)

이 가정이 먼 이야기가 아니라는 보도도 있었습니다. 2026-11-27(KST) tech 블로그 다이제스트가 정리한 The Hacker News 기사에 따르면, SafeDep은 PolinRider 캠페인의 Python 로더를 260개 계정의 공개 저장소 375곳에서 확인했고(PyPI·npm 배포 증거는 없음), Apiiro는 최소 7,609개 저장소(2,330개 계정)에서 탐지됐다고 추정했습니다. 한 메인테이너는 공격자 계정이 연 PR 브랜치에 페이로드가 30~40분 머문 뒤 force-push로 지워져 최종 diff는 깨끗해 보였다고 말했습니다. 수업에서는 이 보도를 “리뷰한 diff와 빌드한 커밋이 같다는 것을 무엇으로 증명하는가?”라는 질문으로만 씁니다. 답은 보호 브랜치의 force push 차단과 ‘가장 최근 푸시에 대한 승인 요구’, 커밋 SHA가 기록된 출처 증명(6절의 `394fe76…`처럼), PR 검사와 테스트·설치 단계에 비밀 값을 주지 않는 작업 분리입니다. [tech 블로그 2026-11-27 다이제스트](https://2twodragon.com/posts/2026/11/26/Tech_Security_Weekly_Digest_Malware_Security_Data_Vulnerability/) · [The Hacker News 원문 (2026-11-26 UTC 게시)](https://thehackernews.com/2026/11/north-korea-linked-polinrider-poisons.html) · [규칙 집합](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)

## 이번 주 제출물

첫째, **파이프라인 실습 기록**입니다(로컬, 그리고 AWS 계정이 있다면 9절의 시나리오). 게이트 네 경우의 종료 코드, 승인 digest와 SBOM 파일 이름, 태그를 덮어쓴 뒤 digest 배포와 태그 배포의 `imageID` 비교, 공개 이미지의 `cosign verify` 통과·거부 화면에 한 줄씩 설명을 붙입니다. 과제 보고서의 Trivy 결과와 이어 붙여도 좋습니다.

둘째, 6주차 카드에서 이어지는 카드 한 장입니다(수업 예시 `W7-001`, 연결 과제 `W6-001`). **대상 저장소·워크플로·이미지, 숫자로 적은 중단 조건, 서명·출처 증명 방식과 검증 위치, 파이프라인 자격 증명, 예외 형식과 최대 기한, 확인된 정상 digest와 롤백 절차, 담당자와 재점검 기한**을 채웁니다. 확인할 수 없는 칸에는 다음 확인 방법을 적고, 공유본에서는 계정 ID·조직·저장소 이름·역할 ARN을 별칭으로 바꿔 주세요.

마지막으로 동료에게 기준표를 건네 보세요. 그 사람이 표만 보고 “High 취약점 2건, 수정본 있음, 예외 기록 없음”인 빌드를 멈출지 통과시킬지 나와 같은 답을 낸다면 이번 주 목표를 달성한 것입니다.

이전 기수에서 다룬 CI/CD 도구 비교와 코드·이미지 스캔, Kubernetes 보안 기본 설정도 함께 참고할 수 있습니다. [8기 8주차 강의](https://twodragon.tistory.com/709)

다음 시간은 과정의 마지막 주입니다. 1주차 경계부터 이번 주 파이프라인까지의 산출물을 하나의 설계서로 묶고, 보안 운영 자동화와 통합 설계를 다룹니다. 탐지부터 복구까지를 탁상 훈련으로 돌려 보면서, 자동 대응에 맡길 일과 사람이 판단해야 할 경계를 정하겠습니다.
