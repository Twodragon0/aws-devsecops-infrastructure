# 클라우드 시큐리티 9기 6주차 패키지

- 주제: 컨테이너·Kubernetes 기초부터 런타임 보안까지. 앞부분은 기초와 실습(컨테이너와 VM, 네임스페이스·cgroup, 이미지·레지스트리, Kubernetes 컨트롤 플레인·노드, minikube로 Pod·Deployment 배포, 자가 복구와 레이블 분리, Pod 단계와 오류 읽기), 뒷부분은 빌드(작은 베이스 이미지, 비root, digest 고정, ECR 향상된 스캔·SBOM, cosign 서명), 배포(Pod Security Standards와 Pod Security Admission의 `enforce`·`audit`·`warn`, 선택적 서명 검증), 실행(Falco, GuardDuty Runtime Monitoring·EKS Protection, CloudTrail), 격리·증거 보존·복구(조사 레이블과 기본 차단 NetworkPolicy, cordon, 승인 digest 재배포, 역할 세션 취소와 Secret 교체), 알림 후 15분 런북. 5주차 개선 과제 W5-001의 후속(W6-001)이다.
- 상태: 발행 완료 (2026-12-04, https://twodragon.tistory.com/717)
- 형식은 5주차 패키지와 같다: 도식(draw.io/SVG/PNG) + 티스토리 본문 내보내기 + 강의 슬라이드.
- 실습 키트: [`EKS/k8s/container-security-lab`](../../../EKS/k8s/container-security-lab/) — 원고의 실습을 Docker + minikube에서 그대로 실행하고 검증하는 `run-lab.sh`. 강사용 확장판(추가 실습 포함)은 비공개로 따로 둔다.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| [`post.md`](post.md) | 원고 원본(제목·태그 포함). 이 폴더에 복사본을 두지 않는다 |
| 강사용 진행안 (비공개, 이 저장소에는 없음) | 120분 강사용 진행안과 실습지(실습 A~E, minikube 실측 출력, 모의 이벤트 E1~E8, 평가 기준) |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·태그 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/00_*.png` ~ `09_*.png` | 게시용 도식 10장 (모두 1800×1013). `.svg`는 편집·확대용 |
| `diagrams/00_week6_all_in_one.drawio` + 개별 10개 | draw.io 편집 원본 |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 원본 → 티스토리 본문·HTML·미리보기 생성. 도식 삽입 위치의 기준 문장이 원고에서 정확히 한 번 나오지 않으면 종료 코드 1 |
| `lecture/build_slides.py` → `week6_slides.html`, `week6_slides.pdf` | 강의 슬라이드 30장(20분 × 5 블록, 발표 노트 포함)과 PDF. 발표 중 `N` 키로 노트 표시. 아웃트로는 텍스트만 |

## 재생성

```bash
# 저장소 루트에서 (rsvg-convert, pandoc, Google Chrome 필요)
python3 courses/cloud-security-cohort-09/week-06/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-06/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-06/lecture/build_slides.py
```

`build_slides.py`는 HTML을 쓴 뒤 Chrome 헤드리스로 PDF까지 만든다. Chrome이 없으면 PDF 단계만 건너뛴다. 직접 만들 때는 다음과 같다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-06/lecture/week6_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-06/lecture/week6_slides.html"
```

원고를 고친 뒤에는 `export_tistory.py`만 다시 실행하면 된다. 도식 문구를 고쳤다면 `build_diagrams.py` → `build_slides.py` 순서로 실행한다(슬라이드에 PNG가 내장된다).

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 마지막 줄의 해시태그 10개(`클라우드시큐리티9기, Kubernetes, minikube, 컨테이너보안, AmazonEKS, PodSecurityAdmission, NetworkPolicy, Falco, GuardDuty, 런타임보안`)를 쓴다.
2. 본문의 `<img src="./images/0N_*.png">` 열 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서: 00 6주차 한눈에 보기(수업 시간 문단 뒤) → 01 1~6주차 흐름(지난 다섯 주 표 아래) → 07 컨테이너와 VM·이미지(1절 VM 비교 문단 뒤) → 08 Kubernetes 구조(2절 구성 요소 문단 뒤) → 09 Pod·Deployment·레이블(4절 자가 복구 결과 문단 뒤) → 02 단계별 컨테이너 점검표(6절 첫 문단 뒤) → 03 배포 판정 흐름(7절 Pod Security Admission 문단 뒤) → 04 런타임 탐지 출처(8절 표 아래) → 05 탐지·격리·보존·복구 흐름도(10절 첫 문단 뒤) → 06 처음 15분 런북(10절 번호 목록 뒤).
3. **임시저장** 후 미리보기에서 표 3개, 코드 블록 12개(YAML 5, bash 4, 출력 3), 링크, 이미지 10장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [x] 5주차 글(티스토리 716)이 발행되어 원고의 복습 표 "5주차 계정·로그 기준" 행과 도식 01 칩에 링크·번호를 반영했다.
- [ ] 발행 직전에 원고의 kubernetes.io, minikube, Docker, AWS, Falco, Sigstore 문서 링크와 Killercoda, tech 블로그·BleepingComputer 링크가 열리는지 다시 본다.
- [ ] 뉴스 문단(2026-11-22 tech 블로그 다이제스트의 Rackspace Spot 보도)은 발행 시점에 원문을 다시 열어 후속 정정이 없는지 확인한다.
- [ ] 강의 날짜와 참석 플랫폼은 강사가 확정한 뒤 공지한다(원고·강의안에는 10:00–12:00만 적었다).
- [ ] 발행 후 `../README.md`의 6주차 행에 티스토리 글 번호를 넣고 상태를 "게시"로 바꾼다.

## 실습 환경에서 확인한 것 (2026-11-27)

### minikube 기초 실습 (원고 3~5절, 강의안 실습 A·B)

환경: macOS(Apple Silicon), Docker Desktop 4.98.0(Engine 29.9.2), minikube v1.39.0(프로필 `cs9-week6`, `--driver=docker`, kicbase v0.0.51), Kubernetes 서버 v1.37.0, kubectl 클라이언트 v1.37.2, containerd 2.3.4, 노드 커널 7.0.14-linuxkit. 자동 배정 2 CPU·4000MB, 노드 이미지 캐시 상태에서 시작 약 36초. 실습이 끝난 뒤 `minikube delete -p cs9-week6`으로 지우고 Docker Desktop을 종료했다.

- 원고의 Pod·Deployment YAML을 그대로 파일로 저장해 `kubectl apply`했다(PyYAML로 두 파일 모두 파싱 확인). `get nodes`·`status`·`kube-system` 파드 목록, `get pods -o wide`, `describe` Events, `logs`, `exec`(uid 101, PID 1 nginx, hostname = Pod 이름), `port-forward` 후 `curl -I` 200, `delete` 후 재생성 없음을 확인했다.
- Deployment: Pod 삭제 후 대체 Pod 생성(1초), `app=hello-web-debug`로 레이블 변경 후 분리된 Pod 유지와 대체 Pod 생성, `scale --replicas=3`으로 3/3.
- 오류: 없는 태그는 단계 `Pending`, STATUS `ErrImagePull`→`ImagePullBackOff`, Events에 `not found`. `exit 1` 컨테이너는 단계 `Running`, STATUS가 `Error`와 `CrashLoopBackOff`를 오가며(2초 간격 30회 중 29회 `Error`) RESTARTS 증가. `kubectl logs --previous`는 `unable to retrieve container logs`로 실패해 원고·강의안에서 현재 로그(`kubectl logs crash`)로 안내했다.
- `kubectl label --dry-run=server ... enforce=restricted`: `securityContext`를 적은 hello-web 파드 4개는 통과, `kubectl run`으로 만든 두 파드만 경고.
- `minikube dashboard --url`: dashboard 애드온이 켜지고 프록시 URL이 출력됐다(브라우저 화면은 보지 않았다). `minikube -p cs9-week6 ssh -- sudo crictl ps --name web`으로 노드의 컨테이너 4개를 확인했다.

### 런타임 보안 실습 (원고 6~10절)

환경: kind v0.33.0, Kubernetes v1.37.0(워커 2대), Calico v3.33.1(iptables 데이터플레인), Falco 0.45.2(modern_ebpf, Docker Desktop linuxkit 커널). 원고와 강의안의 "(실측)" 표시는 이 환경의 결과다.

- Pod Security Admission: `restricted` 준수 파드 허용, 위반 파드 거부, `warn` 경고, 기존 위반 파드가 있는 네임스페이스에 `kubectl label --dry-run=server`로 `enforce`를 걸 때의 경고. 정산 워커 Deployment(원고 6절은 일부, 강의안 블록 3은 전체)는 그대로 적용하면 `serviceaccount "settlement-worker" not found`로 파드가 만들어지지 않아, 강의안에 서비스 계정을 먼저 만들고 비root `USER` 이미지를 쓰라는 문장을 넣었다.
- NetworkPolicy 격리(Calico): 조사 레이블 + 기본 차단 정책으로 새 연결이 즉시 막혔다. 격리 전에 열린 TCP 연결은 양방향으로 2분 넘게 유지됐다. `podSelector: {}` 허용 정책이 있으면 격리가 무력화됐고, `quarantine NotIn ["true"]` 제외 조건을 넣자 다시 막혔다.
- Falco: 수업용 규칙은 기본 규칙과 함께 로드하면 `falco -V`를 통과하고, 단독으로는 `Undefined macro 'spawned_process'`로 실패한다. 시험 셸에서 알림이 났고 `digest=`가 실행 중 이미지와 일치했다. 진입점이 `sh -c`인 컨테이너는 시작 시에도 알림이 나고, `/etc/passwd`에 없는 uid는 `user=<NA>`, exec 셸의 부모는 `containerd-shim`으로 찍혔다.

## 확인하지 못한 것

- Amazon EKS에서는 아무것도 시연하지 않았다. 위 결과는 kind 클러스터 기준이다.
- Amazon VPC CNI 네트워크 정책이 같은 노드의 같은 워크로드 파드에 규칙을 공유하는 동작, Admin 티어 `ClusterNetworkPolicy`, 노드 보안 그룹 격리는 EKS 사용자 가이드의 설명을 옮긴 것이며 재현하지 않았다.
- GuardDuty Runtime Monitoring·EKS Protection 발견 항목, IAM 활성 세션 취소, EKS Pod Identity 세션 태그(`kubernetes-pod-name`) 거부 정책은 시연하지 않았다.
- 슬라이드와 도식의 보안 파트 기록은 모두 강의안의 가상 시나리오(orders·settlement 네임스페이스, E1~E8)다. 도식 08·09와 실습 A·B 슬라이드의 이름·출력은 위 minikube 실측 값이다.
- minikube는 macOS·Docker 드라이버에서만 실행했다. Windows·Linux 설치와 다른 드라이버, Killercoda 플레이그라운드에서의 명령 실행은 시험하지 않았다(Killercoda는 페이지 응답 200만 확인).
