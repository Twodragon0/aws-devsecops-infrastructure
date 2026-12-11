"""Build the week-eight lecture deck as one self-contained HTML file (16:9, 1600x900).

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-08/lecture/build_slides.py

Keys in the deck: ←/→/Space/PageUp/PageDown, Home/End, N (speaker notes), F (fullscreen).
`?grid=1&from=1&to=12` lays slides out as thumbnails for visual QA; printing gives one slide per page.
After writing the HTML, the script prints week8_slides.pdf with headless Chrome (skipped if Chrome is missing).
"""

from __future__ import annotations

import base64
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = HERE / "week8_slides.html"
PDF = HERE / "week8_slides.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FOOTER = "클라우드 시큐리티 9기 8주차 · 보안 운영 자동화와 통합 설계"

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
add('''<div class="kicker light">클라우드 시큐리티 9기 · 8주차 (마지막 주)</div>
<h1 class="hero">보안 운영 자동화 기초부터<br>탐지 · 승인 · 격리 · 복구, 그리고 통합 설계</h1>
<p class="lead light">노트북에서 Falco → 라우팅 → 자동 증거 → 사람 승인 → 격리 → 복구 · 통합 설계서 · AWS 자동화 · 탁상 훈련</p>
<p class="meta">온라인 라이브 2시간 · 20분 × 5 블록 · Twodragon</p>''',
    "인사. 과정의 마지막 주다. 7주차 W7-001의 15분 런북은 모든 줄의 주어가 사람이었다. 앞의 두 블록은 기초와 실습(각자 노트북에서 탐지부터 복구까지 직접), 뒤의 세 블록은 통합 설계서, AWS로 옮기기, 탁상 훈련, 사후 개선. 블록 3~5의 조직·계정·파드·digest·로그는 가상 값이고, 블록 2의 실습 출력은 실측이다.",
    "dark")

add(figure("한눈에 보기", "8주차 한눈에 보기", img("00_week8_overview.png", "8주차 한눈에 보기")),
    "여섯 단계 흐름과 수업이 끝나면 할 수 있는 네 가지. 결과물: 로컬 대응 실습 기록, 통합 보안 설계서, 자동화 등급표, 탁상 훈련 기록, W8-001 카드.")

add(content("진행", "오늘의 2시간 · 20분 × 5",
    table(["시간", "강의와 활동", "결과물"], [
        ["10:00–10:20", "과정 복습, 7주차 피드백, 보안 운영 자동화 기초", "등급 예측표"],
        ["10:25–10:45", "실습 A: 노트북에서 탐지 → 승인 → 격리 → 복구", "로컬 대응 실습 기록"],
        ["10:50–11:10", "통합 설계서(실습 B), AWS로 옮기기(실습 C)", "설계서 빈칸 · 등급표"],
        ["11:15–11:35", "탁상 훈련 I1–I10 (실습 D)", "훈련 기록"],
        ["11:40–12:00", "사후 개선, W8-001, 수료 검토, 마무리", "개선 계획과 W8-001 (실습 E)"],
    ]) + '<p class="note">블록 사이 5분 휴식 4회 · 수업 전날 <code>./run-lab.sh preflight up</code> 후 <code>down</code> · 규칙 생성·런북 실행·정책 연결은 별도 변경 계획</p>'),
    "휴식 시간을 안내한다. 실행 환경이 없는 수강생은 강사 화면 시연과 실측 출력 판독으로 블록 2를 대신한다. EventBridge 규칙 생성, Automation 실행, IAM 정책 연결, Security Hub 자동화 규칙 생성은 수업 중에 하지 않는다. 특히 AWSDenyAll 연결은 그 역할을 쓰는 모든 워크로드를 멈춘다.")

# ---------------------------------------------------------------- block 1 (10:00-10:20)
add(content("블록 1 · 10:00–10:05", "새벽 2시, 사람이 오기 전까지 무엇이 일어나야 할까?",
    cards([
        ("자동 실행", "서비스 영향 없이 증거를 늘리는 일", "blue"),
        ("승인 후 자동", "멈추지만 되돌릴 수 있는 일", "orange"),
        ("사람만 결정", "되돌릴 수 없거나 법적·사업 판단", "red"),
        ("연결", "누가 깨어나고, 얼마나 기다리나", "teal"),
    ], cols=4) + '<div class="callout" style="margin-top:32px">W7-001 런북의 모든 줄은 사람이 주어입니다. 각 줄 옆에 “자동으로 해도 되는가”를 예·아니오로 적어 보세요</div>'),
    "7주차 실습 기록 피드백: 태그로 배포하면 무엇이 도는지는 확인했지만 그 상황을 누가 언제 알아채는지는 비어 있었다. 채팅으로 런북 단계마다 예·아니오를 받는다. 예상: SBOM 검색은 예, 롤백 결정은 아니오. 배포 보류에서 답이 갈린다.")

add(content("블록 1 · 10:05–10:15 · 기초", "이벤트 기반 대응의 네 칸",
    table(["칸", "하는 일", "AWS", "실습 A"], [
        ["출처", "이상 행동을 이벤트로", "GuardDuty · Security Hub", "Falco (6주차 규칙, JSON)"],
        ["버스와 규칙", "패턴으로 갈 곳을 고름", "EventBridge 규칙", "<code>router.json</code>"],
        ["대상", "정해진 동작 실행", "SSM Automation · Step Functions", "<code>responder.py</code>"],
        ["승인", "영향 있는 동작 앞에서 사람을 기다림", "<code>aws:approve</code> · 콜백", "<code>approve &lt;id&gt;</code> · 제한 시간"],
    ]) + '<div class="callout" style="margin-top:26px">등급 기준 세 개: 되돌릴 수 있는가 · 서비스 영향이 있는가 · 증거를 훼손하는가 (6주차 순서: 지우기 전에 격리하고 보존)</div>', "blue"),
    "보안 운영은 탐지 → 분류 → 대응 → 복구를 반복한다. 이런 도구 묶음을 SOAR라고도 부른다. 8기 9주차는 AI 도구로 진단과 자동 대응 워크플로를 설계했다. 이번 기수는 도구 비교 대신 어떤 동작을 어느 등급에 두고 어디서 사람이 결정하는가를 다룬다.")

add(figure("블록 1 · 한눈에 보는 지도", "단계 · 질문 · 도구 · 누가 실행하나", img("07_ir_automation_map.png", "한눈에 보는 보안 운영 자동화 지도")),
    "위: 탐지·분류·승인·대응·복구·개선 여섯 단계(NIST CSF Detect·Respond·Recover·Identify)의 질문과 도구, 실행 주체. 아래: 같은 흐름을 노트북 실습과 AWS에서 나란히. 10:15–10:20에 실습 A에서 일어날 다섯 가지(셸 탐지, 증거 수집, 티켓, 격리, 격리 파드 삭제)의 등급을 미리 적게 한다. 예시 답: 앞의 셋 자동, 격리 승인 후 자동, 삭제는 사람이 증거 확인 뒤.")

add(figure("블록 1 · 통합 지도", "일곱 주의 산출물이 설계서 한 장으로", img("01_week1_to_8_integration_map.png", "1~8주차 통합 지도")),
    "1주차 진입점·인증 경계, 2주차 역할·S3·탐지 출처, 3주차 탐지·로그 비용 담당, 4주차 W4-001·W4-002, 5주차 W5-001 중앙 로그, 6주차 W6-001 격리·보존 순서, 7주차 W7-001 게이트와 확인된 정상 digest(티스토리 718). 블록 3에서 이 칸들을 설계서로 채운다.")

# ---------------------------------------------------------------- block 2 (10:25-10:45)
add(figure("블록 2 · 10:25–10:45 · 실습 A", "노트북에서 탐지 → 승인 → 격리 → 복구", img("08_local_ir_lab_sequence.png", "로컬 대응 실습 시퀀스")),
    "클러스터는 Calico로 띄운다. NetworkPolicy는 정책을 적용하는 네트워크 플러그인이 있어야 효과가 있다(실측은 Calico, 기본 CNI는 시험하지 않음). responder.py는 Falco 로그의 JSON 한 줄을 이벤트 하나로 읽고 router.json의 첫 번째로 맞는 규칙을 적용한다. 맞는 규칙이 없으면 unrouted.jsonl에 기록만.")

add(content("실습 A · 10:28–10:40", "명령은 네 줄, 기록은 표 한 장",
    '<div class="grid cols2 wide-left">' + code('''cd EKS/k8s/incident-response-lab
./run-lab.sh preflight up            # 전날 (약 3분)
./run-lab.sh inject respond status   # 승인 요청 id 확인
./run-lab.sh approve <id>            # 증거를 열어 본 뒤
./run-lab.sh verify
./run-lab.sh timeout-demo recover verify

# router.json (규칙 하나)
match: rule = Shell In Settlement Worker,
       ns = settlement
auto: collect-evidence, annotate, ticket
approve: quarantine-pod  (300초)''').replace('<pre class="code">', '<pre class="code" style="font-size:17px;padding:22px 26px">')
    + cards([
        ("기록 1 · respond", "자동 동작 · 승인 요청 · 규칙 밖 이벤트", "teal"),
        ("기록 2 · approve", "승인자 · 걸린 시간 · verify 8항목", "orange"),
        ("기록 3 · 실패와 복구", "timeout Abort · recover 7항목", "red"),
    ], cols=1) + '</div><p class="note">준비물: Docker Desktop · minikube · kubectl · helm · python3 · 공개 키트 EKS/k8s/incident-response-lab</p>', "teal"),
    "막히면 ./run-lab.sh --dry-run inject respond 처럼 명령만 찍어 보고 손으로 따라 한다. 같은 파드에 대기 중인 승인 요청이 있으면 새 요청을 만들지 않으므로, timeout-demo 전에 앞 요청을 approve나 reject한다.")

add(content("실습 A · 결과 (실측)", "증거는 사람이 오기 전에, 격리는 사람이 승인한 뒤에",
    code('''[398d03e377] Warning Shell In Settlement Worker ns=settlement pod=…-qxdzc
  규칙 settlement-shell: 자동 [collect-evidence, annotate, ticket] / 승인 필요 [quarantine-pod]
  증거 보존: .out/evidence/398d03e377 (event.json, pod.yaml, describe.txt, logs.txt)
  승인 요청 398d03e377 → 제한 300초
[a42f980731] Notice Terminal shell in container ns=default pod=notes
  라우팅 규칙과 맞지 않음 → unrouted.jsonl에 기록만

approve 398d03e377   승인자 twodragon, 요청 후 4초 → quarantine=true · app 레이블 변경
verify               격리 파드 남음 · 2/2 유지 · 정상 파드 응답 · 격리 파드 연결 차단   PASS 8
timeout-demo         제한 시간(5초)을 2초 넘겼다 → 실행하지 않고 끝냄(Abort)
recover → verify     격리 파드 없음 · 모두 승인 digest sha256:0c79…               PASS 7''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;padding:24px 28px">'), "red"),
    "확인 질문: 증거는 왜 승인 전에 모였나(자동 등급), default 셸은 왜 아무 일도 일으키지 않았나(규칙 밖, 블록 3의 Medium 빈칸과 같다), 격리 뒤에도 2/2인 이유(셀렉터 레이블 변경, 6주차 실습 B), 늦은 승인은 왜 실행하지 않나(상황이 바뀐 뒤의 격리), recover가 지우기 전에 보는 것(증거 파일).")

# ---------------------------------------------------------------- block 3 (10:50-11:10)
add(content("실습 B · 10:50–10:58", "가상 환경에서 설계서의 빈칸 찾기",
    table(["자산", "현 상태 (주차)"], [
        ["learning-prod", "GuardDuty S3 Protection·Runtime Monitoring, Security Hub CSPM 위임 관리자는 audit"],
        ["course-sensitive-example", "학습자 개인정보, 읽기 데이터 이벤트 수집 (W4-002 → W5-001)"],
        ["learning-eks · settlement", "PSA <code>restricted</code>, <code>ClusterImagePolicy</code>는 아직 <code>mode: warn</code> (W7-001 미완료)"],
        ["settlement-worker 파이프라인", "OIDC, 중단 조건, 서명·출처 증명, 배포 작업 검증 (W7-001)"],
        ["EventBridge <code>gd-high</code>", "GuardDuty 7.0 이상 → Step Functions <code>ir-guardduty-high</code>"],
        ["<code>ir-triage-assistant</code>", "AI 트리아지 보조의 역할, 조사용 읽기 권한"],
        ["learning-dev", "외부 점검 <code>ext-assessor-role</code>, 11-25~11-28 승인 기록 SEC-REQ-2026-118"],
    ], "tight") + '<p class="note">블로그 3절의 여섯 층 표를 빈 양식으로 채우고 빈칸에 표시 · 같은 시간에 역할 카드 배부</p>', "blue"),
    "예시 빈칸: 사람 관리자 역할(eks-admin)의 사용 탐지 기준 없음, 대량 읽기 시 누가 깨어나는지 없음, settlement 정책 warn, Medium 결과의 경로 없음, 승인자·제한 시간·대리 승인자 미정, AI 도구의 권한 경계 미정. 빈칸이 대부분 '누가'와 '얼마나 기다리나'에 있다. 6명 이하 소그룹에 사고 지휘자·보안 당번·플랫폼·정산 리드·개인정보 보호·기록 역할을 배정한다.")

add(figure("블록 3 · 예시 답안", "통합 보안 설계서 한 장", img("02_integrated_security_design.png", "통합 보안 설계서 한 장")),
    "층마다 통제, 증명하는 로그, 담당, 출처 카드. 칸마다 근거 문서와 적용 조건을 함께 적는다(예: learning-prod에서 S3 Protection 사용, 요금은 3주차 운영표 담당이 확인). 수료 검토의 첫 두 기준, 접근 경로·권한·통제·로그의 연결과 원문 근거·적용 조건이 이 표에서 나온다.")

add(figure("블록 3 · 10:58–11:03 · AWS로 옮기기", "탐지 → 대응 자동화와 승인 경계", img("03_detection_response_approval_gates.png", "탐지에서 대응까지 자동화와 승인 경계")),
    "기준 세 개: 되돌릴 수 있는가, 서비스 영향이 있는가, 증거를 훼손하는가. GuardDuty는 source aws.guardduty, detail-type GuardDuty Finding. 새 결과는 거의 실시간, 반복은 기본 6시간(15분·1시간 변경 가능). 심각도 Low 1.0–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical 9.0–10.0. Extended Threat Detection은 GuardDuty를 켜면 기본으로 켜지고 추가 요금이 없으며 공격 시퀀스는 모두 Critical.")

add(content("블록 3 · 이벤트 규칙과 이름", "같은 결과가 두 길로 옵니다",
    '<div class="grid cols2 wide-left">' + code('''{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "accountId": ["123456789012"],
    "severity": [{ "numeric": [">", 6.9] }]
  }
}''').replace('<pre class="code">', '<pre class="code" style="font-size:18px;padding:22px 26px">')
    + cards([
        ("Security Hub CSPM", "기존 서비스 · ASFF 형식<br><code>Security Hub Findings - Imported</code>", "purple"),
        ("Security Hub", "2025-12-02 정식 출시 · OCSF 형식<br><code>Findings Imported V2</code>", "teal"),
    ], cols=1) + '</div><p class="note">둘 다 <code>aws.securityhub</code> · detail-type으로 구분하지 않으면 알림 중복 · 계정 ID는 문서용 예시 값</p>', "purple"),
    "GuardDuty 문서의 패턴 예시는 심각도 값을 0.1 단위로 나열한다. 수업 예시는 같은 단위를 전제로 숫자 비교 > 6.9로 7.0 이상을 고른다. 문서의 숫자 비교 예시는 >, <, <=, = 표기를 보여 준다. GuardDuty 직접 규칙과 Security Hub CSPM 규칙(ASFF Severity.Label HIGH·CRITICAL)을 둘 다 대응 워크플로에 연결하면 같은 사건으로 두 번 실행된다. 수업 설계는 GuardDuty 직접 규칙을 대응 경로로, Security Hub는 집계·우선순위·오탐 처리 화면으로 쓴다. 문서에 이름을 바꿨다는 문장이 따로 있는 것은 아니고, 기존 서비스 페이지가 모두 CSPM으로 표기되어 있다.")

add(content("블록 3 · 승인 단계를 자동화 안에", "aws:approve와 Step Functions 콜백",
    table(["비교", "Automation <code>aws:approve</code>", "Step Functions <code>.waitForTaskToken</code>"], [
        ["멈춤", "지정 주체가 승인·거절할 때까지", "토큰이 돌아올 때까지 (<code>SendTaskSuccess</code>·<code>SendTaskFailure</code>)"],
        ["승인자", "<code>Approvers</code> 필수, 최대 10명, 최소 승인 수 기본 1", "토큰을 돌려보내는 주체의 권한으로 통제"],
        ["알림", "SNS 주제 이름은 <code>Automation</code>으로 시작", "상태 머신이 SNS 등으로 토큰 전달"],
        ["제한 시간", "기본 7일, 최대 30일 (<code>timeoutSeconds</code>)", "기본값 없음 · <code>TimeoutSeconds</code> 직접 지정"],
    ], "tight") + '<div class="callout" style="margin-top:22px">수업 기준: 승인 30분 · 시간 초과는 실행하지 않고 대리 승인자 호출 · 시간 초과와 거절은 다른 길로</div>', "orange"),
    "aws:approve는 다중 계정·리전 자동화를 지원하지 않는다. 출력 ApprovalStatus는 Approved·Rejected·Waiting. Step Functions 콜백 대기는 제한 시간을 정하지 않으면 서비스 한도인 1년까지 기다린다. 강의안의 상태 머신은 증거 수집(자동) → 승인 요청(사람) → 차단(승인 후 자동) 순서이고 States.Timeout은 대리 승인자 호출, 그 밖의 실패(거절)는 Fail 상태로 보낸다. aws:executeAwsApi 한 단계는 최대 25초. 블로그 런북은 승인 뒤 AttachRolePolicy로 AWSDenyAll을 붙인다. 같은 역할을 쓰는 정상 파드도 멈추므로 승인이 필요하고, 떼어 내는 것은 복구 단계에서 사람이 한다.")

add(figure("블록 3 · AWS 시퀀스", "GuardDuty → EventBridge → 승인 → 역할 차단", img("09_aws_ir_approval_sequence.png", "AWS 탐지·승인·차단 시퀀스")),
    "블록 2의 실습과 같은 모양이다. 규칙이 고르고(severity > 6.9), 런북이 증거를 모으고, aws:approve에서 사람을 기다린다. 제한 시간은 기본 7일이 아니라 30분처럼 짧게, 넘으면 Abort하고 Automation 상태 변경 이벤트로 대리 승인자를 부른다. 복구에서 AWSDenyAll을 떼는 것은 사람이다.")

add(content("실습 C · 11:03–11:10", "결함 런북의 여섯 칸을 채웁니다",
    '<div class="grid cols2 wide-left">' + code('''mainSteps:
  - name: deleteKey
    action: aws:executeAwsApi
    inputs:
      Service: iam
      Api: DeleteAccessKey
      UserName: '{{ UserName }}'
      AccessKeyId: '{{ AccessKeyId }}'
  - name: approve
    action: aws:approve
    onFailure: Continue
    inputs:
      Approvers:
        - arn:aws:iam::123456789012:role/ir-triage-assistant
  - name: notify
    action: aws:executeAwsApi
    inputs: { Service: sns, Api: Publish, ... }''').replace('<pre class="code">', '<pre class="code" style="font-size:15px;padding:18px 22px">')
    + table(["항목", "예시 답안"], [
        ["순서", "삭제가 승인보다 먼저"],
        ["되돌림", "삭제 대신 <code>UpdateAccessKey</code> Inactive"],
        ["승인자", "AI 역할 → 사고 지휘자"],
        ["시간", "기본 7일 · Continue → 30분 · Abort"],
        ["알림", "<code>NotificationArn</code> 없음"],
        ["증거", "격리 전 보존 단계 없음"],
    ], "tight") + '</div><p class="note">수업용 결함 예제(요약) · 전체 YAML과 동작 분류 8문항은 강의안 블록 2</p>', "orange"),
    "먼저 예시 답안 열을 가리고 적게 한다. 분류 예시: 자동 실행은 CloudTrail 조회 결과 보관, 정산 채널 호출, EBS 스냅샷. 승인 후 자동은 AWSDenyAll 연결, 이미지 digest 차단 목록. 사람만 결정은 개인정보 유출 통지, AI가 권고한 억제 규칙, 의심 객체 삭제. 'AI가 권고했다'는 근거가 될 수 없다. 스냅샷 비용은 3주차 운영표 담당이 확인한다.")

# ---------------------------------------------------------------- block 4 (11:15-11:35)
add(content("블록 4 · 11:15–11:17", "조사 도구는 지금 도입할 수 있는지부터",
    table(["서비스", "2026-11-27 문서 기준"], [
        ["Amazon Detective", "결과 묶음의 생성형 AI 요약 기본 제공, 항상 정확하지는 않을 수 있음"],
        ["CloudTrail Lake", "2026-05-31부터 신규 고객 불가 · 기존 고객 계속 · trail 영향 없음"],
        ["Incident Manager", "2025-11-07부터 신규 고객 불가 · 대안 OpsCenter와 파트너"],
        ["Security Incident Response", "CIRT 24시간, 사전 승인 시 격리, 복구는 권고만, 케이스는 고객만 종료"],
        ["Incident Detection and Response", "자격을 갖춘 Enterprise Support 고객 대상"],
        ["CloudWatch investigations", "제안마다 사람이 채택·폐기, CloudTrail 기록 · 문서는 AWS DevOps Agent도 안내"],
    ], "tight") + '<p class="note">수업 조직은 새로 설계한다고 보고 CloudTrail Lake·Incident Manager를 넣지 않음 · 조사는 조직 trail과 Detective, 기록은 티켓</p>', "purple"),
    "Detective 요약은 Amazon Bedrock 모델 기반이며 2026-02-16부터 리전 간 추론을 쓰고, 끌 수 있다. Detective의 가용성 변경 공지는 찾지 못했다. CloudTrail Lake는 중요 버그·보안 수정만 받고 문서는 CloudWatch로 옮기길 권한다. Security IR은 결과를 만들지 않고 GuardDuty·Security Hub CSPM 연동 결과를 받으며 NIST 800-61에 맞춰 운영한다. 2025-11-21 발표된 AI 조사 에이전트는 읽기 전용 역할로 증거를 모으고 AWS 지원 케이스에서만 동작한다. CloudWatch investigations는 운영 문제용이며 보안 사고 대응 서비스가 아니다.")

add(content("블록 4 · AI 트리아지 보조", "요약은 맡기고 결정은 사람에게",
    cards([
        ("① 권한", "읽기 전용 역할 · 승인자 목록에 없음", "blue"),
        ("② 표시", "“검증 전” · 근거 이벤트 ID 필수", "purple"),
        ("③ 확인", "승인 전 원본 로그에서 근거 2건", "teal"),
        ("④ 금지", "억제 · 통지 · 삭제는 AI 권고로 하지 않음", "red"),
    ], cols=4) + '<div class="callout" style="margin-top:28px">뉴스 · AWS Security Blog (2026-11-25 미국 시각): AWS Sign-In이 ID-JAG 기반 EMA를 지원해 기존 IdP로 AI 에이전트의 AWS MCP Server 접근을 승인. 짧은 assertion · 최소 권한 · CloudTrail 확인 권고, 예시는 읽기 전용 역할</div>', "teal"),
    "출처: 2026-11-26(KST) tech 블로그 주간 다이제스트가 AWS Security Blog 글을 인용했다. 원문: IdP가 접근 정책을 평가해 짧게 사는 서명된 ID-JAG assertion을 발급하고, AWS Sign-In이 검증한 뒤 STS로 IAM 역할 신뢰 정책을 평가해 세션을 만든다. 에이전트가 할 수 있는 작업은 그 역할의 IAM 정책이 정한다. 다이제스트의 위협 분석 해설은 원문에 없는 의견이므로 사실로 말하지 않는다. 질문: 우리 트리아지 보조의 역할은 7주차 파이프라인 역할과 무엇이 같아야 하나. 예시 답: 짧은 자격 증명, 읽기 전용 최소 권한, CloudTrail 세션 추적, 승인자 제외. NIST AI RMF MAP 3.5(인간 감독 절차), MANAGE 2.4(대체·분리·비활성화 장치)도 근거로 든다.")

add(figure("블록 4 · 역할 카드", "누가 결정하고, 누가 의견을 내고, 누가 실행하나", img("05_roles_decision_rights.png", "역할과 결정 권한표")),
    "역할 카드 여섯 장: 사고 지휘자(보안 리드), 보안 당번, 플랫폼 담당, 정산 리드(서비스 소유자), 개인정보 보호 담당, 기록 담당. AI 트리아지 보조는 역할이 아니라 도구다. 대리 승인자는 사전에 지정한다(사고 지휘자 30분(TimeoutSeconds 1800) 무응답 시 플랫폼 리드). 진행 규칙: 진행자가 주입 이벤트를 읽고, 역할마다 2분 안에 확인할 것과 결정할 것을 말한다. 결정하지 못한 것은 미결정으로 적고 넘어간다.")

add(content("실습 D-1 · 11:17–11:26", "강의용 가정 시나리오 I1–I5 (KST, 훈련일 D)",
    table(["ID", "시각", "출처", "내용"], [
        ["I1", "01:58", "감사 로그", "settlement 이미지 → <code>dddd…</code>, <code>eks-admin</code> 세션, <code>203.0.113.45</code>, 파이프라인 실행 없음, 정책 <code>warn</code> 경고만"],
        ["I2", "02:10", "GuardDuty", "<code>Execution:Runtime/NewBinaryExecuted</code> Medium, settlement 파드 · <code>gd-high</code> 불일치"],
        ["I3", "02:16", "GuardDuty", "<code>Exfiltration:S3/AnomalousBehavior</code> High, <code>settlement-worker-role</code>, 6분간 <code>GetObject</code> 4,800건 · 증거 수집 자동 → 02:17 승인 요청, 지휘자 미지정"],
        ["I4", "02:19", "AI 요약", "“월말 정산 배치의 정상 읽기, 이미지 서명 검증 통과, 억제 규칙 권고” · 근거 ID 없음"],
        ["I5", "02:24", "GuardDuty", "<code>AttackSequence:EKS/CompromisedCluster</code> Critical, I1–I3 묶음 · <code>ir-guardduty-high</code> 두 번째 실행(중복)"],
    ], "tight") + '<p class="note">추가 자료: 정산 배치 CronJob은 03:00 시작, 오늘 실행 기록 없음 · 서명된 digest 목록에 <code>dddd…</code> 없음</p>', "blue"),
    "모든 값은 모의 값이고 203.0.113.45는 문서용 예약 주소다. 결과 유형 이름과 기본 심각도는 GuardDuty 문서의 실제 값이다(NewBinaryExecuted Medium, Exfiltration:S3/AnomalousBehavior High, 공격 시퀀스 Critical). 다섯 질문: I2는 왜 아무도 깨우지 못했나, I3의 자동 동작과 순서, I4의 주장 세 개 확인, I5 시점의 분류와 지휘자 지정, I1이 뜻하는 것.")

add(content("실습 D-1 · 예시 답안", "AI 요약의 주장 두 개가 원본과 다릅니다",
    table(["질문", "예시 답안"], [
        ["I2", "Medium이라 규칙 불일치, CSPM 이후 경로 없음 → 설계서 빈칸. 운영 네임스페이스 Medium은 티켓"],
        ["I3", "증거 수집·요약 요청은 자동 실행 등급. 그러나 02:17 승인 요청이 지휘자 지정 전에 나감 → 빈칸"],
        ["I4", "배치는 03:00 시작 · 읽은 파드는 I2 파드 → 틀림. <code>dddd…</code>는 서명 목록에 없음 → 틀림. 억제는 사람만 결정 → 기각"],
        ["I5", "사고 선언, 최상위 심각도, 개인정보 관련 가능성. 보안 리드가 지휘자. 같은 사건 실행 2건 → 중복 방지를 개선 카드에"],
        ["I1", "파이프라인 우회 배포, 입구 정책은 <code>warn</code> (7주차 실습 C 4번 행). <code>eks-admin</code> 경로는 아직 가설"],
    ], "tight"), "blue"),
    "AI 요약은 지우지 않고 '검증 결과: 주장 2건 사실과 다름, 근거 I1·CronJob 일정'을 붙여 티켓에 남긴다. 다음 훈련에서 요약 정확도를 재는 자료다. AWS 문서도 Detective의 생성형 AI 요약이 항상 정확하지 않을 수 있다고 적는다. 확인된 사실과 가설을 기록에서 나눈다.")

add(figure("블록 4 · 2부", "탁상 훈련 타임라인", img("04_tabletop_timeline_injects.png", "탁상 훈련 타임라인과 주입 이벤트")),
    "1부의 분류가 끝났으니 이제 사람이 결정할 차례다. 승인 단계에서 볼 것: 무엇이 멈추는가, 되돌리는 방법이 있는가, 지금 멈추지 않으면 무엇이 계속되는가. 사업 영향을 설명하는 사람(정산 리드)과 결정하는 사람(사고 지휘자)은 다르고, 반대 의견도 기록에 남긴다.")

add(content("실습 D-2 · 11:27–11:35", "주입 I6–I10: 승인, 대응, 복구",
    table(["ID", "시각", "내용"], [
        ["I6", "02:27", "02:17 승인 요청을 지휘자가 검토(02:47 만료): 역할 <code>AWSDenyAll</code>, settlement 파드 격리, <code>eks-admin</code> 세션 차단"],
        ["I7", "02:31", "정산 리드: “03:00 배치가 밀리니 차단은 07:00 이후로. AI도 정상이라고 했잖아요.”"],
        ["I8", "02:40", "learning-dev <code>PenTest:S3/KaliLinux</code> Medium, <code>ext-assessor-role</code>, 승인 기록 SEC-REQ-2026-118"],
        ["I9", "02:45", "지휘자 승인 → 연결 완료, 이후 <code>AccessDenied</code> 312건 · 새 <code>GetObject</code> 성공 0건"],
        ["I10", "03:40", "정상 digest <code>eeee…</code> 배포, 정책 거부 전환, 04:05 정책 분리, 04:10 배치 재실행"],
    ], "tight") + '<p class="note">질문: 결정자와 근거 · I8의 성격과 억제 범위 · 차단 효과의 증거와 남은 위험 · 정책 분리 전 확인 · 승인 시간 초과 시</p>', "orange"),
    "Security Hub CSPM 자동화 규칙은 조건에 맞는 결과를 억제·심각도 변경·메모할 수 있고, 관리자 계정에서만 만들며 만든 리전에만 적용되고 관리자 계정당 최대 100개다. 새 Security Hub 자동화 규칙은 OCSF 속성을 조건으로 심각도·상태·코멘트를 바꾸거나 Jira Cloud·ServiceNow 티켓을 만들며, 계정·리전당 최대 100개, 홈 리전의 규칙이 연결된 리전에 적용된다.")

add(content("실습 D-2 · 예시 답안", "결정은 지휘자가, 의견은 기록에",
    table(["질문", "예시 답안"], [
        ["I6·I7", "지휘자 결정. 근거 I3·I5·I4 검증. 배치 지연 수용, 복구 digest로 재실행. 정산 리드 의견 기록, AI 판단은 근거 아님"],
        ["I8", "오탐이 아니라 예정된 활동. learning-dev · 결과 유형 · <code>ext-assessor-role</code> · 11-28까지로 좁혀 억제, 승인 기록 ID 메모"],
        ["I9", "새 <code>GetObject</code> 0건이 증거. 남은 위험: 이미 읽힌 객체, <code>eks-admin</code> 경로, 파드·노드 상태"],
        ["I10", "7주차 게이트를 거친 digest, 같은 경로 닫음. 분리 전: <code>dddd…</code> 파드 없음, 세션 차단, 새 파드 <code>eeee…</code>"],
        ["시간 초과", "<code>EscalateToDeputy</code> → 대리 승인자 호출, 자동 차단 없음. 다른 기본값을 고르면 그 결정을 설계서에"],
    ], "tight"), "orange"),
    "오탐(탐지가 틀림), 예정된 활동(탐지는 맞고 승인됨), 정상 업무(탐지는 맞고 위험 없음)를 나눠 적는 것이 수료 검토의 '정상·실패·오탐 설명' 기준이다. 재검토일에 억제 규칙을 끄거나 갱신하는 일을 개선 카드에 넣는다. 6주차 순서대로 파드 격리와 증거 보존을 먼저 하고, AWSDenyAll 분리는 사람이 시각을 기록하며 한다.")

# ---------------------------------------------------------------- block 5 (11:40-12:00)
add(figure("블록 5 · 11:40–12:00", "사후 개선 루프", img("06_post_incident_improvement_loop.png", "사후 개선 루프와 NIST SP 800-61 Rev. 3")),
    "NIST SP 800-61 Rev. 3은 2025년 4월 확정, 2012년 8월의 Rev. 2를 대체한다. 부제는 CSF 2.0 Community Profile. 생애 주기를 CSF 2.0 여섯 기능으로 설명하고, Govern·Identify·Protect의 준비 활동은 사고 대응 자체에 포함하지 않으며, 모든 교훈은 Identify의 개선(ID.IM) 범주로 들어간다. 문서는 조직에 맞는 모델을 쓰라고 하므로 Rev. 2의 네 단계를 금지한 것은 아니다. RS.MA-02(사고 보고 분류·검증)는 I4, RS.MI-01(격리)은 I9에 대응한다. AWS 사고 대응 가이드 백서(2023)는 Rev. 2 기준이다.")

add(content("실습 E · 11:45–11:55", "개선 계획과 W8-001 카드 (예시)",
    table(["발견", "개선 과제", "담당·기한", "재검증", "비용·남은 위험"], [
        ["<code>warn</code>이 서명 없는 이미지 허용", "settlement 정책 거부 전환", "플랫폼·1주", "서명 없는 이미지 적용 실패", "사이드카 정리 전 배포 실패"],
        ["<code>eks-admin</code> 장기 키 의심", "키 폐기, 세션 전환, 사용 탐지", "플랫폼 리드·1주", "장기 키 0개", "전환 기간 불편"],
        ["Medium 경로 없음", "Medium 티켓 · 시퀀스 호출", "보안 리드·2주", "시험 결과가 티켓 도착", "주간 검토 시간"],
        ["AI 요약 오류 2건", "근거 ID 필수, 원본 확인 2건", "보안 리드·2주", "다음 훈련 확인 기록", "요약 대기 시간"],
    ], "tight") + '<p class="note">W8-001 연결: W4-002 → W5-001 → W6-001 → W7-001 · 1~3주차는 구성도·운영표 첨부 · 시나리오는 “강의용 가정” 표기</p>', "teal"),
    "다음 날 모의 검토 메모: 읽힌 객체 4,800건 중 개인정보 포함 1,950건(모의 값), eks-admin 세션은 플랫폼 당번 노트북의 장기 키로 추정(가설), AI 요약 오류 2건, Medium 경로 없음, 같은 사건에 실행 2건, 승인 요청 발송부터 승인까지 28분(02:17 → 02:45, 그중 7분은 지휘자 미지정). 통지·신고 필요성과 기한은 개인정보 보호 담당과 법무가 판단하며 이 강의는 법적 기준을 다루지 않는다.")

add(content("수료 검토 · 11:55–12:00", "다섯 가지 기준과 평가 항목",
    '<div class="grid cols2">'
    + cards([
        ("수료 검토 기준", "① 접근 경로·권한·통제·로그의 연결<br>② 설계 결정의 원문 근거와 적용 조건<br>③ 위험의 우선순위와 책임자<br>④ 정상·실패·오탐과 재검증·롤백<br>⑤ 남은 위험과 비용·다음 개선 항목", "blue"),
    ], cols=1)
    + table(["평가 항목", "배점", "핵심"], [
        ["통합 보안 설계서", "25", "층별 연결, 근거·조건"],
        ["자동화와 승인 경계", "25", "세 등급, 승인·시간, AI 권한"],
        ["탁상 훈련 기록", "25", "결정자·근거, 오탐, 롤백"],
        ["후속 개선 계획", "25", "우선순위, 비용, 남은 위험"],
    ], "tight")
    + '</div><p class="note">제출: 설계서 · 자동화 등급표와 흐름도 · 훈련 기록 · 개선 계획과 W8-001 / 모의면 ‘모의 분석’, 가정이면 ‘강의용 가정’ · 계정 ID·조직·역할 ARN은 별칭으로</p>', "blue"),
    "질문 세 개: 새벽 알림에 사람이 오기 전까지 자동으로 일어나야 할 일과 절대 일어나면 안 될 일은? AI 요약이 틀렸다는 것을 무엇으로 알았는가? 복구가 끝났다는 증거는 무엇인가? 평가 항목 네 개는 수료 검토 기준 다섯 가지를 나눠 담았다.")

add('''<div class="kicker light">과정을 마치며</div>
<h1 class="hero">여덟 주 동안<br>함께해 주셔서 감사합니다</h1>
<p class="lead light">계속 연습할 것: 분기마다 30분 탁상 훈련 · 재검증 증적이 있을 때만 카드 닫기 · 도입 전 서비스 상태와 비용 확인 · 자동화를 늘릴 때 되돌리는 방법과 승인자부터</p>
<p class="lead light" style="margin-top:28px">edu.2twodragon.com · twodragon.tistory.com · youtube.com/@tech-2twodragon</p>
<p class="meta">구독(Subscribe) · Q&amp;A · 수고하셨습니다</p>''',
    "네 가지 연습을 읽고 Q&A로 넘어간다. 다음 주 예고는 없다. 이전 기수 8기 9주차 글(티스토리 710)을 통합 정리와 AI 활용 보안 자동화 참고 자료로 안내한다. 질문과 훈련 기록 공유는 블로그 댓글로 받는다.",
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
.cols4{grid-template-columns:repeat(4,1fr)}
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
            "<title>클라우드 시큐리티 9기 8주차 강의 슬라이드</title>"
            f"<style>{CSS}</style></head><body><div id=\"deck\">{''.join(parts)}</div><script>{JS}</script></body></html>")


def print_pdf() -> None:
    """Print the deck to PDF with headless Chrome (one 1600x900 page per slide)."""
    if not Path(CHROME).exists():
        print("Chrome not found; skipped PDF. Print week8_slides.html manually.")
        return
    subprocess.run([CHROME, "--headless=new", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    OUT.resolve().as_uri()], check=True, capture_output=True)
    print(f"Wrote {PDF.relative_to(HERE.parents[2])} ({PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parents[2])} with {len(SLIDES)} slides ({OUT.stat().st_size // 1024} KB)")
    print_pdf()
