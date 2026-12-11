"""Build the week-six lecture deck as one self-contained HTML file (16:9, 1600x900).

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-06/lecture/build_slides.py

Keys in the deck: ←/→/Space/PageUp/PageDown, Home/End, N (speaker notes), F (fullscreen).
`?grid=1&from=1&to=12` lays slides out as thumbnails for visual QA; printing gives one slide per page.
After writing the HTML, the script prints week6_slides.pdf with headless Chrome (skipped if Chrome is missing).
"""

from __future__ import annotations

import base64
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = HERE / "week6_slides.html"
PDF = HERE / "week6_slides.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FOOTER = "클라우드 시큐리티 9기 6주차 · 컨테이너·Kubernetes 기초와 런타임 보안"

e = html.escape


def img(name: str, alt: str) -> str:
    data = base64.b64encode((IMAGES / name).read_bytes()).decode()
    return f'<img class="diagram" alt="{e(alt)}" src="data:image/png;base64,{data}">'


def table(headers, rows, cls="") -> str:
    head = "".join(f"<th>{e(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="t {cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def code(text: str) -> str:
    return f'<pre class="code">{e(text.strip())}</pre>'


def cards(items, cols=3) -> str:
    out = []
    for head, body, color in items:
        out.append(f'<div class="card" style="--accent:var(--{color})"><h3>{head}</h3><p>{body}</p></div>')
    return f'<div class="grid cols{cols}">{"".join(out)}</div>'


def content(kicker, title, body, color="blue"):
    return (f'<div class="kicker" style="color:var(--{color})">{e(kicker)}</div>'
            f'<h1 class="title">{title}</h1><div class="content">{body}</div>')


def figure(kicker, title, image, color="blue"):
    """Diagrams are already 16:9 slides with their own header, so they fill the slide."""
    return f'<div class="figure-full" data-kicker="{e(kicker)}" data-title="{e(title)}">{image}</div>'


SLIDES: list[tuple[str, str, str]] = []  # (css class, html, notes)


def add(body: str, notes: str, cls: str = "") -> None:
    if body.startswith('<div class="figure-full"'):
        cls = (cls + " figure-slide").strip()
    SLIDES.append((cls, body, notes))


# ---------------------------------------------------------------- opening
add('''<div class="kicker light">클라우드 시큐리티 9기 · 6주차</div>
<h1 class="hero">컨테이너·Kubernetes 기초부터<br>런타임 보안까지</h1>
<p class="lead light">minikube로 Pod 띄우기 · Deployment 자가 복구와 레이블 · 빌드·배포·실행 통제 · 격리와 증거 보존 · 복구</p>
<p class="meta">온라인 라이브 2시간 · 20분 × 5 블록 · Twodragon</p>''',
    "인사. 오늘은 앞의 40분에 컨테이너와 Kubernetes 기초를 다지고 각자 minikube에 Pod를 띄운 뒤, 뒤의 60분에 그 Pod를 빌드·배포·실행 단계에서 지키는 법을 다룬다고 소개한다. 사전 준비(Docker Desktop, minikube, kubectl 설치와 첫 minikube start)를 못 한 사람은 Killercoda 또는 강사 화면으로 따라오면 된다고 먼저 안내한다. 보안 파트의 클러스터·이미지·로그는 모두 수업용 가상 값이다.",
    "dark")

add(figure("오늘 한눈에", "6주차 한눈에 보기", img("00_week6_overview.png", "6주차 한눈에 보기")),
    "여섯 단계를 왼쪽부터 짚는다. 1~4는 기초와 실습(블록 1·2), 5~6은 보안(블록 3·4·5)이다. 오늘의 질문 '셸 실행 알림이 온 파드, 지우면 끝일까?'에 답하려면 먼저 파드가 무엇인지 알아야 한다는 흐름을 강조한다. 결과물 네 가지를 하단에서 확인한다.")

add(content("진행", "오늘의 2시간 · 20분 × 5",
    table(["시간", "강의와 활동", "결과물"], [
        ["10:00–10:20", "블록 1: 컨테이너와 Kubernetes 기초, 실습 A minikube 기동과 Pod 배포", "노드·Pod 조회 출력"],
        ["10:25–10:45", "블록 2: Deployment·레이블·Pod 수명 주기, 실습 B 자가 복구와 레이블", "자가 복구·레이블 분리 출력"],
        ["10:50–11:10", "블록 3: 빌드·배포 통제(digest·스캔·서명, PSA), 실습 C", "빌드 점검표·배포 판단표"],
        ["11:15–11:35", "블록 4: 런타임 탐지(Falco, GuardDuty, 감사 로그, CloudTrail), 실습 D", "모의 이벤트 분석"],
        ["11:40–12:00", "블록 5: 격리·증거 보존·복구, 실습 E W6-001, 과제", "흐름도와 W6-001 카드"],
    ], "tight") + '<p class="note">블록 사이 5분 휴식 4회 · 수강생이 손대는 클러스터는 각자의 minikube뿐 · Docker Desktop이 없으면 Killercoda 또는 시연 관찰</p>'),
    "휴식 시간을 명확히 안내한다. 운영 클러스터의 네임스페이스 레이블 변경, NetworkPolicy 적용, 노드 cordon, GuardDuty·Falco 설치는 수업 중에 하지 않는다. minikube 프로필은 cs9-week6으로 통일해 기존 클러스터와 섞이지 않게 한다.")

# ---------------------------------------------------------------- block 1 (10:00-10:20)
add(content("블록 1 · 10:00–10:20", "셸 실행 알림, 파드를 지우면 끝일까?",
    cards([
        ("① 실행 중인 이미지가<br>승인한 그 이미지인가", "빌드: digest로 특정하고 릴리스 기록과 대조합니다.", "blue"),
        ("② 그 파드는 어떤 기준을<br>통과해 들어왔나", "배포: 네임스페이스의 Pod Security Admission 모드를 봅니다.", "teal"),
        ("③ 누가 보고, 어떤 순서로<br>격리·보존·복구하나", "실행: 지우기 전에 막고 남긴 뒤 되돌립니다.", "orange"),
    ]) + '<div class="callout" style="margin-top:32px">세 질문 모두 “파드가 무엇인가”에서 시작합니다 → 컨테이너 · Kubernetes · minikube · Pod 순서로 먼저 만들어 봅니다</div>'),
    "W5-001을 짧게 상기시킨다: 지난주에는 중요 버킷의 읽기 기록이 중앙에 도착하는지 확인했고, 오늘 그 버킷을 읽는 쪽이 EKS 파드다. 채팅으로 '컨테이너와 VM의 차이를 한 단어로'를 받아 다음 슬라이드에서 이어 쓴다.")

add(figure("블록 1 · 컨테이너", "컨테이너와 VM, 이미지와 레지스트리", img("07_container_vs_vm_image.png", "컨테이너와 가상 머신 비교, 이미지·레지스트리 흐름")),
    "컨테이너는 격리된 프로세스다. 네임스페이스(PID, NET, MNT, UTS, IPC)는 보이는 범위를, cgroup은 CPU·메모리 사용량을 나눈다. USER 네임스페이스는 Docker·Kubernetes 모두 기본으로 꺼져 있어(Docker userns-remap 꺼짐, Kubernetes는 hostUsers: false로 선택) 컨테이너 안의 root(uid 0)가 호스트의 uid 0과 같다. 이것이 비root 실행을 요구하는 이유다. Docker는 컨테이너를 시작할 때 이 묶음을 만든다. 이미지는 바뀌지 않는 층의 묶음이고 레지스트리·저장소·태그로 부른다. OCI 표준이라 Docker로 빌드한 이미지를 containerd가 실행한다. VM은 자기 커널을 부팅하므로 격리가 더 강하고, 컨테이너는 커널을 공유하므로 root·capability·hostPath를 줄여야 한다. 이게 블록 3의 restricted 기준으로 이어진다. Docker Desktop은 macOS에서 내부 리눅스 VM 위에 컨테이너를 돌린다(실측 노드 커널 7.0.14-linuxkit).")

add(figure("블록 1 · Kubernetes", "컨트롤 플레인과 노드", img("08_kubernetes_architecture.png", "Kubernetes 컨트롤 플레인과 노드 구조")),
    "Kubernetes가 맡는 일: 스케줄링, 자가 복구, 확장, 롤링 업데이트, 서비스 디스커버리. 컨트롤 플레인은 kube-apiserver(입구), etcd(상태 저장), kube-scheduler(배정), kube-controller-manager(원하는 상태 맞추기), cloud-controller-manager(선택). 노드는 kubelet, kube-proxy(선택), 컨테이너 런타임(CRI, containerd). kubectl은 API 서버에만 말한다. 선언형: YAML로 원하는 상태를 제출하면 컨트롤러가 맞춘다. EKS는 컨트롤 플레인을 AWS가 운영하고 노드·파드·권한은 우리 책임이다. 실습 A에서 kube-system 파드로 이 구성 요소를 직접 찾는다.")

add(content("실습 A · 10:10–10:18", "minikube 기동과 Pod 배포",
    '<div class="grid cols2">' + code('''minikube start -p cs9-week6 --driver=docker
kubectl get nodes -o wide
minikube status -p cs9-week6
kubectl get pods -n kube-system

kubectl apply -f hello-pod.yaml
kubectl get pods -o wide
kubectl describe pod hello-pod
kubectl logs hello-pod
kubectl exec -it hello-pod -- sh
#   안에서 id, ps, hostname 후 exit
kubectl port-forward pod/hello-pod 18080:8080
#   (선택) Ctrl+C로 종료, 다른 터미널:
#   curl -I http://127.0.0.1:18080
kubectl delete pod hello-pod''').replace('<pre class="code">', '<pre class="code" style="font-size:19px">')
    + code('''apiVersion: v1
kind: Pod
metadata:
  name: hello-pod
  labels: {app: hello}
spec:
  securityContext:
    runAsNonRoot: true
    seccompProfile: {type: RuntimeDefault}
  containers:
    - name: web
      image: nginxinc/nginx-unprivileged:1.29-alpine
      ports: [{containerPort: 8080}]
      resources:
        requests: {cpu: 50m, memory: 64Mi}
        limits: {cpu: 200m, memory: 128Mi}
      securityContext:
        allowPrivilegeEscalation: false
        capabilities: {drop: ["ALL"]}''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;line-height:1.45">')
    + '</div><p class="note">오른쪽은 강의안 YAML을 줄여 쓴 같은 내용 · 실측: minikube v1.39.0 · Kubernetes v1.37.0 · containerd 2.3.4 · Docker Desktop 4.98.0</p>', "teal"),
    "사전 준비에서 만든 프로필을 다시 켠다. 처음이면 노드 이미지를 내려받느라 더 걸리므로 그동안 YAML을 읽게 한다. requests는 스케줄러가 쓰는 예약량, limits는 cgroup 상한이다. securityContext 네 줄은 블록 3의 restricted 기준 예고편이다. 노드가 몇 초간 NotReady일 수 있으니 kubectl wait --for=condition=Ready node/cs9-week6 --timeout=120s를 안내한다. 필수 경로는 apply → get pods -o wide → exec에서 id → delete이고, port-forward와 curl은 시간이 남을 때만 한다. 로컬 8080은 다른 프로그램이 쓰고 있을 수 있어 18080으로 넘긴다. Docker Desktop이 없는 수강생은 Killercoda에서 minikube 줄만 빼고 따라 한다.")

add(content("실습 A · 실측 출력", "구성 요소와 네임스페이스가 눈에 보입니다",
    '<div class="grid cols2">' + code('''$ kubectl get pods -n kube-system
NAME                                READY   STATUS
etcd-cs9-week6                      1/1     Running
kube-apiserver-cs9-week6            1/1     Running
kube-controller-manager-cs9-week6   1/1     Running
kube-proxy-gjpdr                    1/1     Running
kube-scheduler-cs9-week6            1/1     Running
(coredns · kindnet · storage-provisioner 생략)

$ kubectl get pods -o wide
NAME        READY  STATUS   IP          NODE
hello-pod   1/1    Running  10.244.0.3  cs9-week6''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;line-height:1.45">')
    + code('''# describe의 Events
Scheduled  default-scheduler  ... to cs9-week6
Pulling    kubelet  ... nginx-unprivileged:1.29-alpine
Started    kubelet  ... Container started

# exec 안에서
$ id
uid=101(nginx) gid=101(nginx)
$ hostname
hello-pod
$ ps
PID   USER   COMMAND
    1 nginx  nginx: master process

$ curl -I http://127.0.0.1:18080   # (선택)
HTTP/1.1 200 OK''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;line-height:1.45">')
    + '</div><p class="note">확인 질문: Scheduled와 Pulling은 누가 남겼나? · PID 1이 nginx인 이유는? · delete 뒤 Pod가 다시 생기지 않은 이유는?</p>', "teal"),
    "답: Scheduled는 컨트롤 플레인의 스케줄러, Pulling·Started는 노드의 kubelet이 남긴다. PID 1이 nginx이고 hostname이 Pod 이름인 것은 PID·UTS 네임스페이스 때문이다. delete한 Pod는 관리하는 컨트롤러가 없어서 다시 생기지 않는다(실측: No resources found). 블록 2에서 Deployment로 바꿔 본다. 열 일부는 슬라이드에서 생략했다. 전체 출력은 강의안에 있다.")

# ---------------------------------------------------------------- block 2 (10:25-10:45)
add(figure("블록 2 · 10:25–10:45", "Deployment와 레이블", img("09_pod_deployment_labels.png", "Pod·Deployment·ReplicaSet·레이블 자가 복구와 분리")),
    "Pod는 일회용이다. Deployment가 ReplicaSet을 만들고, ReplicaSet은 레이블 셀렉터로 Pod 수를 맞춘다. 그림의 이름은 실습 B 실측 그대로다. Pod를 지우면 대체 Pod가 생기고, 레이블을 바꾸면 그 Pod는 남고 대체 Pod가 생긴다. 블록 5 격리 런북이 바로 이 3번 동작을 쓴다. 아래쪽: 단계(phase)는 Pending·Running·Succeeded·Failed·Unknown이고 STATUS 열은 단계가 아니다.")

add(content("실습 B · 10:30–10:40", "자가 복구와 레이블 분리 (실측)",
    '<div class="grid cols2">' + code('''kubectl apply -f hello-deploy.yaml
kubectl get pods --show-labels

# B-1 자가 복구
kubectl delete pod <pod>
kubectl get pods -l app=hello-web

# B-2 레이블 분리
kubectl label pod <pod> \\
  app=hello-web-debug --overwrite
kubectl get pods -L app

# B-3 확장
kubectl scale deployment hello-web --replicas=3''').replace('<pre class="code">', '<pre class="code" style="font-size:17px;line-height:1.45">')
    + code('''$ kubectl delete pod hello-web-df5b5955b-km4g9
$ kubectl get pods -l app=hello-web
NAME                        STATUS   AGE
hello-web-df5b5955b-fk94d   Running  1s
hello-web-df5b5955b-n6p6h   Running  5s

$ kubectl label pod hello-web-df5b5955b-fk94d \\
    app=hello-web-debug --overwrite
$ kubectl get pods -L app
NAME                        AGE   APP
hello-web-df5b5955b-fk94d   13s   hello-web-debug
hello-web-df5b5955b-md67f   4s    hello-web
hello-web-df5b5955b-n6p6h   17s   hello-web''').replace('<pre class="code">', '<pre class="code" style="font-size:15px;line-height:1.45">')
    + '</div><p class="note">hello-deploy.yaml은 replicas: 2, selector·template 레이블 app: hello-web, 컨테이너는 실습 A와 같음 (강의안 참조)</p>', "purple"),
    "각 단계 뒤에 Pod 이름과 AGE가 어떻게 바뀌었는지 적게 한다. B-1: ReplicaSet이 1개 모자란 것을 보고 fk94d를 만들었다(events에 SuccessfulCreate). B-2: 레이블을 바꾼 fk94d는 계속 돌고, 셀렉터에서 빠졌으니 md67f가 새로 생겼다. 같은 레이블을 고르는 Service에서도 빠진다. B-3: replicas를 3으로 바꾸면 3/3이 되고, 레이블을 바꾼 Pod는 셈에 들어가지 않는다.")

add(content("실습 B-4 · 오류 읽기", "STATUS는 단계가 아닙니다 · Events와 로그를 읽습니다",
    table(["일부러 만든 오류", "단계(phase)", "STATUS", "어디를 읽나 (실측)"], [
        ["<b>bad-image</b><br>없는 태그 no-such-tag", "Pending", "ErrImagePull<br>→ ImagePullBackOff", "describe Events<br>failed to resolve reference … not found"],
        ["<b>crash</b><br>busybox, echo starting; exit 1", "Running", "Error ↔ CrashLoopBackOff<br>RESTARTS 증가", "Last State: Terminated, Exit Code 1<br>kubectl logs crash → starting"],
    ]) + '<div class="callout" style="margin-top:26px">원인 구분: 이미지 이름·태그·인증 문제인가, 앱이 스스로 죽는가 → Events → State·Last State → logs 순서</div>', "orange"),
    "실측에서 crash Pod의 STATUS를 2초마다 30번 봤더니 29번 Error, 1번 CrashLoopBackOff였다. 한 번 조회로 CrashLoopBackOff가 안 보여도 RESTARTS가 늘면 같은 상태다. (실측) kubectl logs crash --previous는 이 환경에서 unable to retrieve container logs로 실패했다. 바로 종료되는 컨테이너는 kubectl logs가 가장 최근 인스턴스의 출력을 보여 준다. --previous는 재시작 뒤 다시 돌고 있는 컨테이너의 직전 로그를 볼 때 쓴다. 이 읽기 순서가 블록 5에서 증거를 남기는 순서(describe, events, logs)와 같다.")

add(content("실습 B-5 · 다음 질문", "이제 이 Pod를 어떻게 지킬까요?",
    code('''$ kubectl label --dry-run=server --overwrite ns default \\
    pod-security.kubernetes.io/enforce=restricted
Warning: existing pods in namespace "default" violate the new PodSecurity enforce level "restricted:latest"
Warning: bad-image (and 1 other pod): allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
namespace/default labeled (server dry run)''').replace('<pre class="code">', '<pre class="code" style="font-size:18px">')
    + '<div style="margin-top:26px">' + cards([
        ("통과", "securityContext를 적은 hello-web 파드 4개 (레이블을 바꾼 것 포함)", "teal"),
        ("경고", "설정 없이 kubectl run으로 만든 bad-image, crash", "red"),
    ], cols=2) + '</div>', "red"),
    "--dry-run=server라 실제로 바뀌지 않는다. 경고 네 항목이 블록 3의 restricted 요구 사항이다. '앞에서 쓴 securityContext 몇 줄이 바로 배포 단계의 통제였습니다'라고 말하며 휴식 후 블록 3으로 넘어간다. 휴식 전에 정리 명령(kubectl delete deployment hello-web, delete pod -l app=hello-web-debug, delete pod bad-image crash, minikube stop -p cs9-week6)을 화면에 남긴다.")

# ---------------------------------------------------------------- block 3 (10:50-11:10)
add(figure("블록 3 · 10:50–11:10", "지난 자료가 이번 실습에 쓰이는 자리", img("01_week1_to_6_progression.png", "1~6주차 흐름도")),
    "이제 정산 워커 시나리오로 돌아간다. 1주차 경계(진입점·파드 통신·AWS API 경로), 2주차 노드 보안 그룹, 3주차 스캔·탐지 비용 담당자, 4주차 개선 과제, 5주차 W5-001 GetObject 기록을 차례로 짚는다.")

add(content("블록 3 · 가상 환경", "블록 1–2의 Pod가 EKS에서는 이렇게 놓입니다",
    table(["자산 별칭", "위치", "소유자", "현 상태"], [
        ["learning-eks", "learning-prod, EC2 Linux 관리형 노드", "플랫폼 담당", "GuardDuty Runtime Monitoring, Falco 운영"],
        ["orders", "learning-eks 네임스페이스", "주문 리드", "<code>enforce</code>·<code>audit</code>·<code>warn</code> = <code>restricted</code>, digest 배포"],
        ["settlement", "learning-eks 네임스페이스", "정산 리드", "<code>warn: restricted</code>만, <code>:latest</code> 태그 배포"],
        ["settlement-worker-role", "learning-prod IAM", "정산 리드", "EKS Pod Identity로 서비스 계정에 연결"],
        ["course-sensitive-example", "learning-prod S3", "서비스 리드", "W5-001로 객체 읽기 수집 확인"],
    ], "tight") + '<p class="note">settlement의 빈칸: 태그 배포(빌드) · warn만(배포) · 격리 미시험(실행). 탐지 도구가 빌드·배포의 빈칸을 메우지 않습니다</p>', "blue"),
    "이름·ID·로그는 모두 모의 값이다. 해결 순서는 빌드 통제 → 배포 통제 → 탐지 → 격리·보존 → 복구 → 재점검이다.")

add(figure("블록 3 · 단계별 점검표", "단계별 점검표", img("02_build_deploy_run_checklist.png", "빌드·배포·실행 단계별 컨테이너 점검표")),
    "오늘 결과물 중 하나인 단계별 점검표의 모양이다. 단계마다 통제 하나와 그 통제가 동작한다는 증거 하나, 그리고 담당자와 재점검 기한을 적는다. 이 블록은 빌드와 배포 칸을 채운다.")

add(content("블록 3 · 빌드 통제", "실행될 이미지를 한 값으로 특정합니다",
    cards([
        ("digest 고정", "태그는 다른 이미지로 옮겨 갈 수 있고, digest는 내용 해시라 고정됩니다. ECR 태그 변경 불가 설정은 같은 태그 덮어쓰기를 거부합니다.", "blue"),
        ("비root · 작은 베이스", "Dockerfile의 <code>USER</code>, 매니페스트의 <code>runAsNonRoot: true</code>. 실습 A의 nginx-unprivileged가 uid 101로 돈 것과 같은 원리입니다.", "teal"),
        ("스캔 · SBOM", "ECR 향상된 스캔은 Inspector와 연동해 OS·언어 패키지를 봅니다. 처음 켤 때는 최근 14일 안에 푸시된 이미지만 인식합니다.", "orange"),
        ("서명", "cosign으로 digest에 서명합니다. 배포 단계에서 검증하지 않으면 통제가 아닙니다.", "purple"),
    ], cols=2), "blue"),
    "스캔 필터에 맞지 않는 저장소는 스캔 빈도가 Off가 된다. 실습 환경의 settlement 저장소가 이 경우다. Inspector는 SBOM을 CycloneDX·SPDX 호환 형식으로 내보낸다. 비용은 Inspector 요금이므로 3주차 운영표의 비용 담당자에게 넘긴다. 정산 워커 전체 매니페스트는 강의안에 있다(실측: 서비스 계정을 먼저 만들지 않으면 serviceaccount not found로 파드가 만들어지지 않는다).")

add(content("블록 3 · 배포 통제", "Pod Security Standards와 Admission 모드",
    table(["모드", "위반 시 동작", "Deployment 등 워크로드 리소스"], [
        ["<code>enforce</code>", "파드 거부", "적용 안 됨. 만들어지는 파드에만"],
        ["<code>audit</code>", "감사 로그 이벤트에 주석, 요청 허용", "적용"],
        ["<code>warn</code>", "사용자에게 경고, 요청 허용", "적용"],
    ]) + '<div class="callout" style="margin-top:26px">레벨: privileged · baseline · restricted &nbsp;|&nbsp; PSA는 v1.25부터 stable · PodSecurityPolicy는 v1.21 deprecated, v1.25 제거 &nbsp;|&nbsp; 실습 B-5의 경고 네 항목 = restricted 요구 사항</div>', "teal"),
    "restricted는 runAsNonRoot true, runAsUser 0 금지, allowPrivilegeEscalation false, capability ALL 제거(NET_BIND_SERVICE만 추가 허용), seccomp RuntimeDefault 또는 Localhost, 허용된 볼륨 유형을 요구한다. readOnlyRootFilesystem은 어느 레벨에서도 필수가 아니다. PSP 기준의 옛 자료는 그대로 따르지 않는다.")

add(figure("블록 3 · 배포 판정", "PSA가 보는 지점", img("03_admission_decision_flow.png", "Pod Security Admission 배포 판정 흐름")),
    "enforce 위반이면 Deployment는 만들어지고 파드는 0개가 된다. '배포는 성공했는데 파드가 없다'면 블록 2에서처럼 ReplicaSet의 Events부터 본다. 기존 네임스페이스에 enforce 레이블을 추가하면 기존 파드를 검사해 위반을 경고로 돌려준다(실습 B-5). PSA는 서명을 보지 않으므로 서명 검증은 Sigstore policy-controller 같은 별도 엔진이 필요하다. policy-controller 0.13.1은 cosign v3 번들 서명을 아직 검증하지 못해 7주차에 도입 여부를 정한다.")

add(content("실습 C-1 · 11:00–11:10", "결함 Dockerfile의 다섯 칸",
    '<div class="grid cols2 wide-left">' + code('''FROM python:3.12
COPY . /app
RUN pip install -r /app/requirements.txt
ENV DB_PASSWORD=change-me
CMD ["python", "/app/worker.py"]''')
    + table(["항목", "예시 답안"], [
        ["베이스", "승인된 작은 베이스, digest 고정,<br><code>.dockerignore</code>로 불필요한 파일 제외"],
        ["사용자", "<code>USER</code> 비root + <code>runAsNonRoot</code>"],
        ["비밀값", "빌드에서 빼고 실행 시 주입, 이미 배포된 값은 교체"],
        ["참조", "<code>:latest</code> 대신 릴리스 digest"],
        ["스캔", "스캔 필터 추가, SBOM을 릴리스에 연결"],
    ], "tight") + '</div><p class="note">짝마다 C-1 또는 C-2를 맡아 7분간 적고 서로 설명 · 배포 매니페스트는 <code>settlement-worker:latest</code>, <code>securityContext</code> 비어 있음</p>', "teal"),
    "예시 답안 열을 가린 채로 시작한다. ENV에 넣은 값은 이미지 설정에 남는다는 점, 이미 배포된 값은 노출된 것으로 보고 교체해야 한다는 점을 강조한다.")

add(content("실습 C-2", "허용 · 경고 후 허용 · 거부",
    table(["상황", "판정", "확인 위치"], [
        ["orders에 <code>restricted</code> 준수 Deployment", "허용", "-"],
        ["orders에 <code>runAsNonRoot</code> 빠진 Deployment", "Deployment 생성, 파드 거부", "apply 경고, ReplicaSet 이벤트"],
        ["settlement에 root 파드", "경고 후 허용", "apply 경고"],
        ["settlement에 <code>privileged: true</code> 파드", "경고 후 허용", "apply 경고 · 카드 유지 이유"],
        ["orders에 서명 없는 준수 파드", "허용", "PSA는 서명을 보지 않음"],
        ["settlement에 <code>enforce</code> 추가, root 파드 실행 중", "기존 파드 위반 경고", "<code>--dry-run=server</code> (실습 B-5 형식)"],
    ], "tight") + '<p class="note">레이블 변경 뒤 새로 만들어지는 파드부터 enforce 판정 · warn·audit 결과로 위반 워크로드를 먼저 고칩니다</p>', "red"),
    "판정·확인 위치 열을 가린 채로 시작한다. 4번 행이 settlement 카드를 열어 둘 가장 큰 이유다. enforce가 없으면 baseline 위반인 특권 컨테이너도 들어온다.")

# ---------------------------------------------------------------- block 4 (11:15-11:35)
add(figure("블록 4 · 11:15–11:35", "탐지 출처", img("04_runtime_detection_sources.png", "런타임 탐지 출처와 보는 층")),
    "Falco는 커널 시스템 호출과 플러그인 이벤트를 우리가 정한 규칙으로 평가하고 알림만 보낸다. 컨테이너가 호스트 커널을 공유하는 프로세스라서(블록 1) 커널을 보면 컨테이너 안이 보인다. 실습 A의 kubectl exec -it ... -- sh는 운영 클러스터라면 기본 규칙 Terminal shell in container에 걸리는 행동이다. GuardDuty Runtime Monitoring은 에이전트로 파일·프로세스·명령줄·네트워크를 보며 Fargate의 EKS 파드는 지원하지 않는다. EKS Protection은 감사 로그를 본다. 둘 다 기본으로 파드를 멈추지 않는다.")

add(content("블록 4 · 수업용 Falco 규칙", "settlement 네임스페이스의 셸 실행을 봅니다",
    '<div class="grid cols2 wide-left">' + code('''- rule: Shell In Settlement Worker
  desc: settlement 네임스페이스 셸 시작 (수업용)
  condition: >
    spawned_process and container
    and k8s.ns.name = settlement
    and proc.name in (bash, sh, ash, dash)
  output: >
    shell in settlement container
    (ns=%k8s.ns.name pod=%k8s.pod.name
    digest=%container.image.digest
    proc=%proc.name parent=%proc.pname)
  priority: WARNING''').replace('<pre class="code">', '<pre class="code" style="font-size:18px;padding:22px 28px">')
    + '<div class="card"><h3>읽는 법</h3><p>필수 키: rule · desc · condition · output · priority</p><p style="margin-top:14px"><code>spawned_process</code>, <code>container</code>는 기본 규칙 파일의 매크로입니다. 기본 규칙과 함께 로드해야 합니다.</p><p style="margin-top:14px">digest를 출력에 넣어 릴리스 기록과 바로 대조합니다.</p></div></div>', "red"),
    "기본 규칙 Terminal shell in container(NOTICE)는 터미널이 연결된 셸만 보지만, 이 예제는 터미널 여부와 관계없이 셸 프로세스를 본다. k8s.*·container.* 필드는 컨테이너 플러그인이 런타임 소켓에서 채운다. 실측(Falco 0.45.2, kind): 이 규칙만 로드하면 Undefined macro 'spawned_process'로 실패하고 기본 규칙과 함께면 falco -V 통과. 알림의 digest는 실행 중 이미지와 일치했다. 진입점이 sh -c인 컨테이너는 시작 시에도 알림이 나므로 진입점 제외 조건을 검토하고 user.uid도 출력에 넣는다. exec 셸의 부모는 containerd-shim으로 보인다(블록 1의 CRI).")

add(content("실습 D · 11:20–11:30", "정규화한 가상 기록 E1–E8 (KST)",
    table(["ID", "시각", "출처", "행동", "결과와 근거"], [
        ["E1", "11:16:00", "EKS 감사 로그", "<code>pods/exec</code>", "<code>oncall-dev</code> → settlement 파드, 티켓 없음"],
        ["E2", "11:16:02", "Falco", "셸 실행", "같은 파드, <code>bash</code>, <code>sha256:bbbb…</code>"],
        ["E3", "11:17:40", "GuardDuty", "<code>NewBinaryExecuted</code>", "새로 만든 <code>/tmp/.cache/x</code> 실행"],
        ["E4", "11:18:30", "GuardDuty", "<code>ReverseShell</code>", "원격 <code>203.0.113.50:4444</code>"],
        ["E5", "11:19:10", "CloudTrail", "<code>GetObject</code>", "settlement-worker-role, 정상 작업도 같은 역할"],
        ["E6", "11:20:00", "릴리스 기록", "이미지 대조", "승인 <code>aaaa…</code> ≠ 실행 <code>bbbb…</code>, <code>:latest</code>"],
        ["E7", "11:21:00", "운영 채널", "제안", "“파드 지우고 다시 띄우면 됩니다”"],
        ["E8", "11:26:00", "격리 점검", "확인", "새 외부 연결 실패, 대체 파드 2개 Ready(다른 노드), E4 종료 미확인"],
    ], "tight"), "orange"),
    "제품별 원본 필드와 다를 수 있는 연습용 정규화 기록이다. 203.0.113.50은 문서용 예약 주소다. 다섯 질문: E1–E5의 층과 E1·E2 연결 값, E7에 대한 답과 대신 할 첫 행동 세 가지, E5만으로 단정할 수 있는지, E6의 의미와 복구 이미지 기준, E8 이후 남은 일.")

add(content("실습 D · 예시 답안", "층마다 다른 근거를 같은 사건으로 묶습니다",
    table(["질문", "예시 답안"], [
        ["층", "E1 Kubernetes API · E2–E4 컨테이너 런타임 · E5 AWS API. E1·E2는 네임스페이스·파드·시각으로 연결"],
        ["E7", "삭제 대신 ① 노드 cordon ② 차단 정책 + 조사 레이블 → 셀렉터 레이블 변경(실습 B-2) ③ 파드·노드 증거 보존. 삭제는 수정본 배포 뒤"],
        ["E5", "역할이 읽었다는 사실만. 세션·출발지·시각·객체 키를 E2–E4와 대조. W5-001이 없었다면 답할 수 없음"],
        ["E6", "승인되지 않은 이미지 실행. 복구는 스캔·서명이 연결된 승인 digest, 같은 취약점 없는지 확인"],
        ["E8", "새 연결 차단만 입증. E4 기존 연결은 Flow Logs·연결 추적으로 확인, 계속되면 보안 그룹·NACL. 남은 일: 세션 취소 · Secret 교체 · 수정본 배포 · enforce"],
    ], "tight"), "orange"),
    "E7: 실습 A에서 지운 Pod는 다시 생기지 않았고 Deployment의 Pod는 새 이름으로 대체됐다. 둘 다 원래 컨테이너의 실행 상태는 사라진다. E5는 정상 정산 작업도 같은 역할로 읽기 때문에 역할 이름만으로 공격자의 읽기라고 단정하지 않는다. E6의 :latest가 다른 이미지를 가리키게 된 경로도 조사 범위에 넣는다.")

# ---------------------------------------------------------------- block 5 (11:40-12:00)
add(figure("블록 5 · 11:40–12:00", "탐지·격리·복구 흐름도", img("05_detect_isolate_preserve_recover.png", "런타임 탐지·격리·보존·복구 흐름도")),
    "EKS 모범 사례 가이드의 항목을 따르되 순서를 조정한다: 노드 cordon과 조사 레이블을 먼저, 같은 파드를 고르는 허용 정책 확인, 기본 차단 NetworkPolicy와 파드 조사 레이블, 마지막에 셀렉터 레이블 변경. 셀렉터 레이블 변경은 실습 B-2에서 직접 해 본 동작이다. cordon이 먼저여야 대체 파드가 같은 노드에 놓여 VPC CNI 차단 규칙을 공유하지 않는다. 증거 수집 명령(describe, get events, logs)은 실습 B-4에서 쓴 것과 같다.")

add(content("블록 5 · 격리의 한계와 복구", "막는 수단마다 조건이 있습니다",
    cards([
        ("NetworkPolicy", "지원 플러그인이 필요하고, 허용은 합집합이라 다른 허용 정책이 남습니다. 이미 맺어진 연결은 남을 수 있습니다(Calico 실측 2분 이상).", "blue"),
        ("Amazon VPC CNI", "EC2 Linux 노드에만 적용됩니다. 같은 노드의 같은 워크로드 파드(이름 앞부분이 같은 ReplicaSet 파드)는 규칙을 공유하므로 cordon을 먼저 합니다.", "teal"),
        ("호스트 침해 의심", "노드 보안 그룹으로 격리합니다. 그 노드의 모든 컨테이너에 영향이 갑니다.", "red"),
        ("자격 증명", "세션 취소는 기존 세션만 막으므로 Pod Identity 세션 태그로 조사 파드를 따로 거부합니다. 읽을 수 있던 Secret도 교체합니다.", "orange"),
    ], cols=2), "purple"),
    "IAM 활성 세션 취소는 AWSRevokeOlderSessions 인라인 정책으로 그 시점 이전과 약 30초 뒤까지 발급된 세션을 거부한다. 정상 파드도 새 세션을 받아야 하고, 그 뒤 새로 역할을 맡는 주체에는 적용되지 않으므로 Pod Identity라면 aws:PrincipalTag/kubernetes-pod-name이 조사 파드 이름일 때 거부하는 정책을 함께 붙인다. Kubernetes 자체 기본값으로는 Secret이 etcd에 암호화되지 않은 채 저장되고(블록 1의 etcd), EKS 1.28 이상은 모든 API 데이터를 KMS 봉투 암호화로 저장한다. 그러나 API로 읽을 권한이 있으면 평문으로 받으므로 문제 파드가 읽을 수 있었던 Secret은 교체한다. 뉴스 연결: 2026-11-22 tech 블로그 다이제스트가 인용한 BleepingComputer 기사(2026-11-21)에 따르면, Rackspace는 유출된 자격 증명으로 Rackspace Spot 플랫폼 일부에 무단 접근이 있었고 영향을 받은 고객 클러스터의 Kubernetes Secret이 읽혔을 수 있다고 알렸으며, Secret에 저장된 자격 증명 교체를 권고했다. 보도 내용까지만 사실로 말하고, 원인·피해 범위는 단정하지 않는다.")

add(figure("블록 5 · 런북", "처음 15분", img("06_first_15_minutes_runbook.png", "알림을 받은 뒤 15분 런북")),
    "트리거는 settlement 컨테이너의 셸 프로세스 시작이고 모의 데이터에서 E2가 일치한다. 보안 당번은 5분 안에 파드·노드·digest와 exec 감사 기록, 티켓을 대조한다. 미승인이거나 후속 알림이 있으면 플랫폼 담당자가 10분 안에 격리, 15분 안에 증거 보존을 시작한다. 삭제와 재배포는 그 뒤다.")

add(content("실습 E · 11:45–11:57", "W6-001 카드 예시 (연결 과제 W5-001)",
    table(["필드", "예시"], [
        ["대상", "learning-eks, settlement 네임스페이스, settlement-worker"],
        ["빌드", "릴리스 digest 배포, ECR 태그 변경 불가, 스캔 필터·SBOM"],
        ["배포", "warn·audit로 위반 정리 후 <code>enforce: restricted</code>, dry-run 결과 첨부"],
        ["실행", "Falco 예제 규칙 + GuardDuty, 시험 셸 알림 수신 기록"],
        ["격리·증거", "cordon → 차단 정책 + 조사 레이블 → 셀렉터 변경 · 파드·노드 증거, 같은 시간대 <code>GetObject</code>"],
        ["복구", "승인 digest <code>sha256:aaaa…</code> 배포 후 조사 파드 정리"],
        ["자격 증명", "settlement-worker-role 활성 세션 취소 + 조사 파드 이름 태그 거부, Secret 교체"],
    ], "tight") + '<p class="note">담당: 정산 리드 범위 승인 · 플랫폼 담당 변경 · 보안 운영 검증 · 다음 수업 전 재점검</p>', "purple"),
    "학습자는 빈 카드(10개 필드)를 작성하고 짝에게 검토받는다. 짝이 흐름도만 보고 '파드를 지우기 전에 무엇을 막고 무엇을 남기는지' 같은 순서로 설명할 수 있으면 통과다.")

add(content("마무리 · 11:57–12:00", "세 가지 질문과 과제",
    '<div class="grid cols2">'
    + cards([
        ("질문", "① ReplicaSet은 무엇으로 Pod를 세며, 레이블을 바꾼 Pod는 왜 지워지지 않는가?<br>② <code>warn</code>만 걸린 네임스페이스에서는 무엇이 실행되는가?<br>③ <code>kubectl delete pod</code>보다 먼저 할 일 세 가지는?", "blue"),
    ], cols=1)
    + table(["평가 항목", "배점", "충족 기준"], [
        ["기초와 실습", "25", "컨테이너·VM 차이, 구성 요소, minikube 출력으로 배포·자가 복구·레이블 분리"],
        ["빌드·배포 통제", "25", "점검표 빌드·배포 칸, 모드 차이, enforce는 파드에만"],
        ["탐지와 격리", "25", "출처 구분, 삭제 전 격리·보존"],
        ["복구와 완료", "25", "승인 digest, 세션·Secret 교체, 재점검"],
    ], "tight")
    + '</div><p class="note">제출: minikube 실습 기록 · 단계별 점검표 · 배포 판단표 · 탐지·격리·복구 흐름도 · W6-001 카드 / 모의 자료면 \'모의 분석\' 표기 · 계정 ID·클러스터·이미지 경로는 별칭으로</p>', "blue"),
    "다음 수업 전까지 다섯 가지를 제출한다. minikube 실습 기록은 kubectl get nodes, get pods -o wide, 대체 Pod 생성 화면, get pods -L app 화면에 한 줄씩 설명을 붙인다. Killercoda나 시연 관찰이면 그렇게 표시한다. 실습이 끝나면 minikube stop 또는 delete -p cs9-week6으로 정리하도록 안내한다.")

add('''<div class="kicker light">다음 시간</div>
<h1 class="hero">승인된 digest를<br>파이프라인 안으로</h1>
<p class="lead light">DevSecOps 파이프라인과 공급망 무결성 · 검사 · 서명 · 검증 · 실패 시 중단 조건 · 예외 승인과 롤백</p>
<p class="lead light" style="margin-top:28px">오늘의 체크: Pod와 Deployment의 차이를 설명할 수 있는가 · 실행 중인 이미지를 digest로 말할 수 있는가 · 지우기 전에 막고 남기는가</p>
<p class="meta">twodragon.tistory.com · Q&amp;A · 수고하셨습니다</p>''',
    "체크 세 줄을 읽고 Q&A로 넘어간다. 이전 기수 8기 7주차 글(티스토리 708)도 Docker·Kubernetes 기본 개념과 보안 체크리스트 참고 자료로 안내한다.",
    "dark")


CSS = """
:root{--ink:#152A44;--muted:#506782;--bg:#F4F7FB;--blue:#2563EB;--teal:#098C83;--orange:#C87512;--purple:#7046B5;--red:#B54444;--line:#D7E2EF}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#0b1420;font-family:"Apple SD Gothic Neo","Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;-webkit-font-smoothing:antialiased}
#deck{position:absolute;left:50%;top:50%;width:1600px;height:900px;margin:-450px 0 0 -800px;transform-origin:center center}
.slide{position:absolute;inset:0;width:1600px;height:900px;padding:56px 80px 84px;background:var(--bg);color:var(--ink);display:none;flex-direction:column;overflow:hidden;word-break:keep-all;overflow-wrap:break-word}
.slide.active{display:flex}
.slide.dark{background:var(--ink);color:#fff;padding:150px 120px 84px;justify-content:flex-start}
.kicker{font-size:24px;font-weight:800;color:var(--blue);margin-bottom:8px;letter-spacing:.01em}
.kicker.light{color:#8FB3FF}
h1.title{font-size:50px;line-height:1.25;margin:0;font-weight:800}
.content{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0;padding-top:20px}
h1.hero{font-size:66px;line-height:1.3;margin:0 0 34px;font-weight:800}
.lead{font-size:29px;line-height:1.55;color:var(--muted);max-width:1340px;margin:0}
.lead.light{color:#C9D7E8}
.meta{position:absolute;left:120px;bottom:100px;font-size:24px;color:#9fb3c8;margin:0}
.section-no{display:inline-flex;align-items:center;justify-content:center;width:104px;height:104px;border-radius:26px;background:#315174;font-size:56px;font-weight:800;margin-bottom:40px}
.grid{display:grid;gap:28px}
.cols2{grid-template-columns:1fr 1fr}
.cols3{grid-template-columns:repeat(3,1fr)}
.wide-left{grid-template-columns:1.75fr 1fr;align-items:stretch}
.grid pre.code{font-size:19px}
.card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:30px 32px;box-shadow:0 2px 0 rgba(21,42,68,.04)}
.card h3{margin:0 0 16px;font-size:32px;line-height:1.3;color:var(--accent,var(--ink))}
.card p{font-size:24px;line-height:1.55;color:var(--muted);margin:0}
.stats .card{padding:40px 36px}
.stat .v{font-size:110px;font-weight:800;line-height:1;color:var(--ink)}
.stat .of{font-size:46px;color:var(--muted);margin-left:6px}
.stat .l{font-size:26px;line-height:1.45;color:var(--ink);margin-top:22px;font-weight:600}
.stat .src{font-size:19px;color:var(--muted);margin-top:16px}
table.t{width:100%;border-collapse:separate;border-spacing:0;font-size:24px;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden}
table.t th{background:var(--ink);color:#fff;text-align:left;padding:15px 20px;font-size:21px;font-weight:700}
table.t td{padding:15px 20px;border-top:1px solid var(--line);vertical-align:top;line-height:1.45;color:var(--ink)}
table.t.tight td{padding:12px 18px;font-size:21px}
table.t code,.card code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:.82em;background:#EEF3F9;padding:1px 6px;border-radius:6px;color:#22406A;word-break:break-all}
pre.code{background:#0f1d2e;color:#e6edf6;font-family:"SF Mono",Menlo,Consolas,monospace;font-size:20px;line-height:1.55;padding:26px 30px;border-radius:16px;margin:0;white-space:pre-wrap;word-break:break-all}
.figure-slide{padding:0;background:#F4F7FB;align-items:center;justify-content:center}
.figure-full{width:1600px;height:900px;display:flex;align-items:center;justify-content:center}
.figure-full img.diagram{width:1600px;height:900px;object-fit:contain;display:block}
.figure-slide .footer span:first-child{display:none}
.figure-slide .footer{top:22px;bottom:auto;left:auto;right:36px;color:#9fb3c8}
.chips.big{margin:0 0 36px}
.chip{display:inline-block;padding:10px 26px;border-radius:999px;border:2px solid var(--orange);color:var(--orange);font-weight:800;font-size:27px;margin:0 14px 14px 0;background:#fff}
.callout{background:#FFF4DF;border:1px solid #E8CFA1;color:#754E10;border-radius:16px;padding:20px 28px;font-size:24px;font-weight:700;line-height:1.5}
.note{font-size:20px;color:var(--muted);margin:20px 0 0}
.footer{position:absolute;left:80px;right:80px;bottom:30px;display:flex;justify-content:space-between;font-size:17px;color:#8193A8}
.dark .footer{left:120px;right:120px;color:#7f97b2}
.notes{display:none}
body.show-notes .slide.active .notes{display:block;position:absolute;left:0;right:0;bottom:0;background:rgba(15,29,46,.95);color:#fff;font-size:22px;line-height:1.55;padding:20px 80px 52px;max-height:42%;overflow:auto;z-index:5}
body.grid-mode{background:#dfe6ef;height:auto}
body.grid-mode #deck{position:static;margin:0;transform:none!important;width:auto;height:auto;display:grid;grid-template-columns:repeat(3,533px);gap:0;padding:0}
body.grid-mode .thumb{width:533px;height:300px;overflow:hidden;position:relative;outline:1px solid #b9c6d6}
body.grid-mode .thumb .slide{display:flex;transform:scale(.333125);transform-origin:top left}
@page{size:1600px 900px;margin:0}
@media print{*{-webkit-print-color-adjust:exact;print-color-adjust:exact}html,body{background:#fff;height:auto}#deck{position:static;margin:0;transform:none!important;width:1600px;height:auto}.slide{display:flex!important;position:relative;page-break-after:always;break-after:page}.notes{display:none!important}}
"""

JS = """
(function(){
  const slides=[...document.querySelectorAll('.slide')];
  const params=new URLSearchParams(location.search);
  if(params.get('grid')){
    const from=+(params.get('from')||1), to=+(params.get('to')||slides.length);
    document.body.classList.add('grid-mode');
    const deck=document.getElementById('deck');
    slides.forEach((s,i)=>{ if(i+1<from||i+1>to){s.remove();return;} const w=document.createElement('div'); w.className='thumb'; deck.appendChild(w); w.appendChild(s); });
    return;
  }
  let cur=Math.min(Math.max(parseInt(location.hash.slice(1))||1,1),slides.length)-1;
  const deck=document.getElementById('deck');
  function fit(){ const s=Math.min(innerWidth/1600, innerHeight/900); deck.style.transform='scale('+s+')'; }
  function show(i){ cur=Math.max(0,Math.min(slides.length-1,i)); slides.forEach((s,k)=>s.classList.toggle('active',k===cur)); history.replaceState(null,'','#'+(cur+1)); }
  addEventListener('resize',fit); fit(); show(cur);
  addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
  addEventListener('keydown',ev=>{
    if(['ArrowRight','PageDown',' '].includes(ev.key)){ev.preventDefault();show(cur+1);}
    else if(['ArrowLeft','PageUp'].includes(ev.key)){ev.preventDefault();show(cur-1);}
    else if(ev.key==='Home')show(0); else if(ev.key==='End')show(slides.length-1);
    else if(ev.key==='n'||ev.key==='N')document.body.classList.toggle('show-notes');
    else if(ev.key==='f'||ev.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
  });
  addEventListener('click',ev=>{ if(ev.target.closest('a,pre,table'))return; show(cur+(ev.clientX>innerWidth/2?1:-1)); });
})();
"""


def build() -> str:
    total = len(SLIDES)
    parts = []
    for i, (cls, body, notes) in enumerate(SLIDES, 1):
        parts.append(
            f'<section class="slide {cls}" data-n="{i}">{body}'
            f'<div class="footer"><span>{e(FOOTER)}</span><span>{i} / {total}</span></div>'
            f'<aside class="notes"><b>발표 노트 {i}.</b> {e(notes)}</aside></section>'
        )
    return ("<!doctype html><html lang=\"ko\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>클라우드 시큐리티 9기 6주차 강의 슬라이드</title>"
            f"<style>{CSS}</style></head><body><div id=\"deck\">{''.join(parts)}</div><script>{JS}</script></body></html>")


def print_pdf() -> None:
    """Print the deck to PDF with headless Chrome (one 1600x900 page per slide)."""
    if not Path(CHROME).exists():
        print("Chrome not found; skipped PDF. Print week6_slides.html manually.")
        return
    subprocess.run([CHROME, "--headless=new", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    OUT.resolve().as_uri()], check=True, capture_output=True)
    print(f"Wrote {PDF.relative_to(HERE.parents[2])} ({PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parents[2])} with {len(SLIDES)} slides ({OUT.stat().st_size // 1024} KB)")
    print_pdf()
