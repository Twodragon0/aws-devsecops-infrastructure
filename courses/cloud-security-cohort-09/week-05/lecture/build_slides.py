"""Build the week-five lecture deck as one self-contained HTML file (16:9, 1600x900).

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-05/lecture/build_slides.py

Keys in the deck: ←/→/Space/PageUp/PageDown, Home/End, N (speaker notes), F (fullscreen).
`?grid=1&from=1&to=12` lays slides out as thumbnails for visual QA; printing gives one slide per page.
After writing the HTML, the script prints week5_slides.pdf with headless Chrome (skipped if Chrome is missing).
"""

from __future__ import annotations

import base64
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = HERE / "week5_slides.html"
PDF = HERE / "week5_slides.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FOOTER = "클라우드 시큐리티 9기 5주차 · Control Tower와 SCP로 감사 로그 지키기"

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
add(figure("5주차 한눈에 보기", "오늘의 질문과 흐름", img("00_week5_overview.png", "5주차 한눈에 보기: 질문, 여섯 단계, 수업 목표, 결과물")),
    "인사. 오늘은 4주차 개선 과제 W4-002(중요 S3 버킷 읽기 기록 없음)를 여러 계정으로 넓히는 날이라고 소개한다. 상단 질문을 읽고, 여섯 단계(거버넌스 지도 → 계정 구조 → 로그 수집 → SIEM 탐지 → 대응 → ISMS-P 증적)가 오늘 다섯 블록에 어떻게 나뉘는지 다음 장에서 보여 준다고 말한다. 20분 강의·실습 다섯 번, 사이에 5분 휴식. 모든 계정·버킷·로그는 수업용 가상 값이라는 점을 먼저 안내한다.")

add(content("진행", "오늘의 2시간 · 20분 × 5",
    table(["시간", "강의와 활동", "도식", "결과물"], [
        ["10:00–10:20", "4주차 과제 피드백, 거버넌스 지도, 다계정 문제 정의", "00 · 01 · 08", "W4-002의 누락 범위"],
        ["10:25–10:45", "Organizations·OU·Control Tower와 통제 설계", "10 · 02 · 03", "OU 구성도, 통제표"],
        ["10:50–11:10", "SCP 정책 읽기, 적용 범위와 복구 설계", "04 · 07", "정책 판단표"],
        ["11:15–11:35", "CloudTrail 수집, Datadog·Splunk 탐지 질의, Cloudflare", "05 · 09 · 06", "모의 이벤트 분석, 질의 2종"],
        ["11:40–12:00", "통합 실습 발표, 비용·증적, ISMS-P 항목, 과제 안내", "—", "개선 카드와 런북"],
    ], "tight") + '<p class="note">블록 사이 5분 휴식 4회 · 기본 실습은 문서와 모의 로그 분석으로 완료 · 실제 계정 변경은 별도 변경 계획</p>'),
    "휴식 시간을 명확히 안내한다. Control Tower 설치, OU 이동, SCP 부착, 서비스 활성화는 수업 중에 하지 않는다. 실제 계정 데모를 추가하는 경우에도 조회 권한만 사용한다.")

# ---------------------------------------------------------------- block 1 (10:00-10:20)
add(content("블록 1 · 10:00–10:20", "한 계정의 거부 알림으로 두 계정을 말할 수 있을까?",
    cards([
        ("① 정책이 어느 계정에<br>적용되는가", "OU 소속, Control Tower 등록, 통제 활성화를 계정마다 확인합니다.", "blue"),
        ("② 각 버킷의 읽기 작업을<br>기록하도록 설정했나", "추적 기본값은 객체 단위 데이터 이벤트를 기록하지 않습니다.", "orange"),
        ("③ 그 기록이 조사 담당자에게<br>실제로 도착했나", "중앙 보관 위치와 관제에서 같은 이벤트를 다시 찾습니다.", "teal"),
    ]) + '<div class="callout" style="margin-top:32px">해결 순서: 범위 정의 → 통제 → 수집 → 탐지 → 담당자 확인 → 재점검</div>'),
    "지난 시간에는 발견한 위험에 담당자와 기한을 붙였다. 오늘은 같은 위험이 다른 계정에 다시 생겼을 때도 찾아낼 수 있는 운영 구조를 만든다. 세 질문이 오늘 내내 반복된다. 사건 기록이 없으면 수집 상태와 실제 접근 여부를 각각 확인해야 한다는 점을 강조한다.")

add(figure("블록 1 · 지난 네 주", "지난 자료가 이번 실습에 쓰이는 자리", img("01_week1_to_5_progression.png", "1~5주차 흐름도")),
    "1주차 경계, 2주차 계정별 아키텍처, 3주차 운영표의 수집량·보존 기간 담당자, 4주차 W4-002 카드를 차례로 짚는다. 하단 질문을 채팅으로 답하게 한다.")

add(figure("블록 1 · 10:04–10:09 거버넌스 지도", "이번 주는 지도의 어디일까", img("08_zero_trust_governance_map.png", "제로트러스트 거버넌스 지도")),
    "거버넌스 = 누가 기준을 정하고 예외를 승인하나, 어떤 가드레일로 강제하나, 무엇으로 확인하나. 지도는 QueryPie가 GitHub에 공개한 Zero Trust Framework V4 구성도를 참고해 층만 남긴 수업용 재구성이고 제품명은 예시다. 왼쪽 1~3은 사용자·기기 쪽(신원, 기기 신뢰, 네트워크 접근), 오른쪽 4~9는 요청이 닿는 쪽, 맨 아래 10은 모든 층을 증명하는 로그·SIEM. 이번 주는 4번(계정 가드레일)과 10번. NIST SP 800-207 원칙 3·6은 신원~자원 접근, 5는 기기·클라우드 보안 상태, 7은 로그·SIEM에 대응한다. 질문: 가상 환경에서 담당자나 증적이 없는 층은? 예시 답안: 로그·SIEM 층에서 learning-prod 중요 버킷 읽기 기록을 증명할 근거가 없다(W4-002).")

add(content("블록 1 · 증적 위치", "이번 주 통제를 ISMS-P 인증기준에 연결합니다",
    table(["통제·증적", "ISMS-P 인증기준 항목"], [
        ["Control Tower·SCP 가드레일, 예외 역할", "2.10.2 클라우드 보안 · 2.5.5 특수 계정 및 권한 관리"],
        ["IAM Identity Center·IdP 접근(이번 주 실습 범위 밖)", "2.5.1 사용자 계정 관리 · 2.5.3 사용자 인증 · 2.5.6 접근권한 검토"],
        ["조직 추적·S3 데이터 이벤트·중앙 로그 아카이브", "2.9.4 로그 및 접속기록 관리"],
        ["SIEM 탐지와 경보 대응", "2.9.5 로그 및 접속기록 점검 · 2.11.3 이상행위 분석 및 모니터링 · 2.11.5 사고 대응 및 복구"],
    ], "tight") + '<p class="note">ISMS-P 인증기준 안내서(2023.11) 기준 · 항목 충족 판정이 아니라 증적을 모을 위치 · 도구는 4주차에 이은 aws-devsecops-infrastructure/ISMS (Prowler kisa_isms_p_2023_korean_aws)</p>', "orange"),
    "번호와 이름은 PIPC가 게시한 ISMS-P 인증기준 안내서(2023.11.23) 기준이다. 4주차 Prowler → Security Hub 실습처럼 자동 점검의 PASS를 인증기준 충족으로 해석하지 않는다. 블록 5의 W5-001 카드에는 ISMS-P 항목 열이 있다고 미리 알려 준다.")

add(content("짝 활동 · 10:05–10:15", "수업용 가상 환경에서 누락 범위 찾기",
    table(["계정 별칭", "OU", "소유자", "중요 데이터", "현 상태"], [
        ["management", "조직 루트 직속", "플랫폼 리드", "조직 설정", "업무 워크로드 없음"],
        ["log-archive", "Security", "보안 운영", "중앙 로그", "로그 보관 위치 관리"],
        ["audit", "Security", "보안 운영", "조사 자료", "조회·감사 역할 운영"],
        ["learning-dev", "Sandbox", "개발 리드", "비식별 샘플", "멤버 계정 자체 trail 운영"],
        ["learning-prod", "Workloads", "서비스 리드", "학습자 개인정보", "관리 이벤트 수집, 중요 버킷 읽기 이벤트 누락"],
    ], "tight") + '<p class="note">운영 버킷 별칭 <code>course-sensitive-example</code> · 영향 자산, 누락 로그, 소유자, 재점검 방법을 한 줄씩 적습니다</p>', "blue"),
    "이름·ID·로그는 모두 모의 값이다. 예시 답안: learning-prod의 중요 버킷 객체 접근을 조사할 근거가 부족하며, 서비스 리드와 보안 운영이 수집 범위와 보관·검색 경로를 함께 확인한다. 새 계정이 추가됐을 때 통제와 수집을 누가 확인하는지 묻는다.")

# ---------------------------------------------------------------- block 2 (10:25-10:45)
add(figure("블록 2 · 10:25–10:45", "멀티 계정 감사 로그 구성도", img("10_multi_account_reference_architecture.png", "멀티 계정 감사 로그 구성도")),
    "번호 순서대로 화살표를 하나씩 짚는다. ① 외부 IdP(예: Okta)를 IAM Identity Center와 SAML·SCIM으로 연동한다. 그룹 단위 할당이 권장된다. ② 관리 계정에서 OU(Security OU 포함)에 SCP·RCP를 부착한다. 관리 계정 자신은 SCP 적용 밖이다. ③ 관리 계정이 만든 조직 추적은 로그 아카이브 S3로 모이고, 멤버 계정은 조회만 할 수 있다. ④ 운영 계정의 자체 추적이 데이터 이벤트 선택자로 중요 버킷 읽기를 기록해 같은 버킷으로 보낸다. 정산 계정은 선택자에 버킷이 빠져 있다. ⑤ 새 객체 알림이 SNS → SQS를 거쳐 Splunk Add-on의 SQS-Based S3 입력으로 들어간다. ⑥ Datadog은 S3에서 자동 로그 구독이나 S3 트리거 Forwarder Lambda로 받는다. Firehose를 쓰려면 CloudTrail을 CloudWatch Logs로 보내고 구독 필터로 Firehose에 연결하므로 S3에서 출발하지 않는다. ⑦ 두 SIEM의 경보가 보안 당번에게 가고 15분 런북이 시작된다. 감사 계정의 보안 서비스 위임 관리자와 KMS는 선택 구성이다.")

add(figure("블록 2 · 계정 지도", "계정마다 확인할 항목", img("02_ou_account_map.png", "OU·계정 지도와 SCP 부착 지점")),
    "블로그 예시(주문·정산)로 구조를 먼저 보여 준다. Organizations는 계정을 조직과 OU로 묶고 정책을 적용하는 기반이고, Control Tower는 그 위에 랜딩 존과 계정 등록·통제 상태를 관리한다. 실습 A에서는 같은 방식으로 learning-* 가상 환경을 그린다: 루트 아래 Security·Sandbox·Workloads OU, management는 루트 직속.")

add(figure("블록 2 · 통제 유형", "언제 개입하나", img("03_control_types_timing.png", "사전 예방·예방·탐지 통제 비교")),
    "예방·탐지·사전 예방 통제의 동작을 구분한다. 통제별 구현 수단과 리전 지원은 해당 통제의 레퍼런스에서 확인한다. 사전 예방 통제를 설명할 때 CloudFormation 등 지원하는 배포 경로를 함께 적게 한다.")

add(content("실습 A · 10:33–10:45", "위험마다 범위·방법·담당자·증적을 채웁니다",
    table(["위험", "적용 범위", "예방 또는 탐지 방법 (예시 답안)", "증적"], [
        ["멤버 계정 자체 trail 수집 중지", "Sandbox", "SCP로 추적 변경 거부", "거부 이벤트"],
        ["중요 버킷 데이터 이벤트 누락", "Workloads", "선택자 점검 + 승인된 테스트 이벤트 확인", "선택자 기록, 테스트 이벤트"],
        ["새 계정의 수집 경로 누락", "신규 계정 인수 절차", "계정 인수 체크리스트", "수집 확인 기록"],
    ]) + '<div class="callout" style="margin-top:26px">중앙 보관 계정도 접근 권한 · 보존 정책 · 삭제 통제 · 암호화 · 전달 상태를 각각 확인합니다</div>', "teal"),
    "먼저 빈 표를 보여 주고 8분간 채우게 한 뒤 예시 답안을 공개한다. 운영 담당자 열은 각자 조직에 맞게 적게 한다. 중앙화 설계에는 계정별 운영 책임과 로그 접근 책임도 함께 들어간다.")

# ---------------------------------------------------------------- block 3 (10:50-11:10)
add(content("블록 3 · 10:50–11:10", "SCP를 읽기 전에 정해 둘 네 가지",
    cards([
        ("권한의 상한", "SCP는 멤버 계정 주체가 쓸 수 있는 권한의 상한입니다. 실제 호출에는 IAM 등의 허용이 필요합니다.", "blue"),
        ("명시적 거부", "상위 경로의 Deny는 하위 계정 관리자에게도 적용되고, 하위 Allow로 풀 수 없습니다.", "red"),
        ("적용 밖", "관리 계정 주체와 서비스 연결 역할은 SCP 제한을 받지 않습니다. 멤버 계정 root에는 적용됩니다.", "orange"),
        ("RCP는 리소스 쪽", "SCP: 어느 멤버 계정의 역할이 요청했나? RCP: 어느 멤버 계정의 지원 리소스에 접근하나?", "purple"),
    ], cols=2)),
    "SCP는 관리 계정의 사용자·역할과 서비스 연결 역할에 적용되지 않으며, 멤버 계정의 root 및 위임 관리자 계정의 일반 IAM 주체에는 적용된다. 외부 주체가 우리 버킷에 접근하는 문제라면 버킷 정책과 함께 리소스 측 제한(RCP)을 검토한다.")

add(content("정책 읽기용 예제", "추적 변경 네 가지를 함께 거부합니다",
    '<div class="grid cols2 wide-left">' + code('''{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyMemberAccountTrailTampering",
    "Effect": "Deny",
    "Action": [
      "cloudtrail:StopLogging",
      "cloudtrail:DeleteTrail",
      "cloudtrail:UpdateTrail",
      "cloudtrail:PutEventSelectors"
    ],
    "Resource": "*",
    "Condition": {"ArnNotLike": {"aws:PrincipalArn": [
      "arn:aws:iam::*:role/AWSControlTowerExecution",
      "arn:aws:iam::*:role/ExampleSecurityBreakGlass"
    ]}}
  }]
}''').replace('<pre class="code">', '<pre class="code" style="font-size:18px;padding:22px 28px">') + '<div class="card"><h3>읽는 법</h3><p>중지만 막으면 삭제·목적지 변경·선택자 변경으로 같은 결과를 낼 수 있습니다.</p><p style="margin-top:14px">예외는 Control Tower 실행 역할과 비상 접근 역할뿐. 예외 역할의 사용은 별도로 탐지합니다.</p><p style="margin-top:14px">로그 버킷 정책·KMS 키 권한은 이 예제 범위 밖입니다.</p></div></div>', "blue"),
    "Sandbox의 멤버 계정 자체 trail을 보호하는 정책 읽기용 예제다. 기존 허용 정책이 유지되는 deny-list 구조를 가정한다. ExampleSecurityBreakGlass는 수업용 예시 이름이다. PutEventSelectors를 함께 막는 이유는 S3 데이터 이벤트 선택자를 지우는 경로도 로그를 끄는 것과 같은 결과를 내기 때문이다. 조직 trail은 관리 계정(또는 위임 관리자)이 관리하며 멤버 계정은 조회만 할 수 있다.")

add(figure("블록 3 · 무엇을 막고 무엇을 입증하나", "SCP와 읽기 기록", img("04_scp_blocks_vs_evidence.png", "SCP가 막는 것과 따로 입증할 것")),
    "왼쪽은 관리 이벤트(추적 변경) 거부, 오른쪽은 S3 데이터 이벤트(읽기 기록) 입증이다. 같은 정책이 걸린 두 계정이라도 선택자가 다르면 수집 결과가 다르다. 변경 거부 한 건은 그 요청의 결과만 설명한다.")

add(content("실습 B · 10:57–11:10", "허용 가능 · 거부 · 추가 확인",
    table(["상황 (별도 표기 없으면 일반 IAM 역할)", "판단", "이유"], [
        ["Sandbox 계정 관리자 역할이 자체 trail에 StopLogging", "거부", "명시적 거부 대상"],
        ["같은 역할이 S3 GetObject, IAM에 허용 있음", "추가 확인", "이 SCP는 GetObject를 거부하지 않음. 다른 정책·조건 확인"],
        ["management 계정 역할이 StopLogging", "추가 확인", "관리 계정은 SCP 적용 밖. IAM 등 권한 확인"],
        ["learning-prod에서 중요 버킷 읽기 기록을 찾음", "추가 확인", "선택자·수집 상태·검색 경로 확인 필요"],
        ["하위 계정 Allow로 상위 OU의 StopLogging Deny 해제", "거부", "하위 Allow로 SCP의 Deny를 풀 수 없음"],
        ["같은 관리자 역할이 PutEventSelectors로 선택자 제거", "거부", "예외 역할이 아님. 예외 역할이면 탐지·티켓으로 확인"],
    ], "tight") + '<p class="note">도입 계획: 테스트 OU · 예상 거부 API · 정상 운영 검증 · 승인자 · 정책 변경 주체 · 되돌릴 이전 정책 버전</p>', "red"),
    "먼저 판단·이유 열을 가린 채로 보여 주고 8분간 적게 한 뒤 공개한다. 실제 정책 도입은 작은 범위에서 영향을 검증한 뒤 넓힌다. 관리 계정에서 조직 정책을 수정할 수 있는 담당 경로도 확인한다(AWS SCP 테스트 권고).")

# ---------------------------------------------------------------- block 4 (11:15-11:35)
add(content("블록 4 · 11:15–11:35", "읽기 기록은 선택자와 비용 계획부터",
    cards([
        ("기본값은 미기록", "trail과 event data store는 기본적으로 데이터 이벤트를 기록하지 않습니다. 중요 버킷·객체 경로·읽기 API를 선택자로 정의합니다.", "orange"),
        ("소급되지 않음", "선택자를 나중에 추가해도 이미 지난 시험의 기록은 생기지 않습니다. 반영 후 새 시험 읽기로 확인합니다.", "red"),
        ("비용을 따로 적기", "하루 2만 건 × 30일 = 60만 건에 리전 요율 적용. 중앙 저장소 보존, SIEM 전송·분석 비용은 별도 항목.", "teal"),
    ]) + '<p class="note">Datadog Cloud SIEM: AWS 연동 상태와 CloudTrail 로그 전달 상태를 각각 확인하고, 실제 파싱된 필드로 탐지 조건을 작성</p>', "orange"),
    "데이터 이벤트에는 추가 비용이 발생한다. 3주차 운영표의 수집량·보존 기간 담당자가 여기서 다시 등장한다. 변경 후에는 실제 수집량과 비교한다. 수집 범위에는 보관과 검색까지 연결해 넣는다.")

add(figure("블록 4 · 계정별 판정", "로그 흐름과 판정", img("05_log_flow_account_verdict.png", "로그 흐름과 주문·정산 계정 판정")),
    "블로그 미니 실습이다. 주문 계정만 기준을 충족한다. 정산 계정도 파일 읽기 자체는 성공했지만 수집 범위에서 버킷이 빠졌다. 두 계정을 한 카드로 관리한다면 정산 계정 재점검까지 카드를 열어 둔다.")

add(content("실습 C · 11:20–11:30", "정규화한 가상 기록 E1–E7 (KST)",
    table(["ID", "시각", "출처", "계정/호스트", "행동", "결과와 근거"], [
        ["E1", "11:16", "CloudTrail", "learning-dev", "StopLogging", "AccessDenied, 담당자 등록 없는 역할"],
        ["E2", "11:17", "수집 점검표", "learning-prod", "선택자 조회", "중요 버킷 S3 읽기 데이터 이벤트 제외"],
        ["E3", "11:18", "Cloudflare", "course.example", "/login 요청", "block, Ray ID <code>ray-demo-01</code>"],
        ["E4", "11:19", "앱 로그", "course.example", "/login 요청", "성공 응답, request ID <code>app-demo-02</code>"],
        ["E5", "11:20", "수집 점검표", "learning-prod", "선택자 재점검", "승인 T-005로 읽기 수집 설정 확인"],
        ["E6", "11:22", "CloudTrail", "learning-prod", "GetObject", "승인 테스트 주체, <code>event-demo-06</code>"],
        ["E7", "11:24", "관제 수신 기록", "learning-prod", "E6 수신", "같은 이벤트 ID, 수집 지연 2분"],
    ], "tight"), "teal"),
    "AWS 원본 JSON이나 제품별 필드 이름과 다를 수 있는 연습용 정규화 기록이다. 다섯 질문: E1의 최초 조사 담당자와 확인할 자료 두 가지, E2가 W4-002의 어떤 부분을 뒷받침하는지, E3·E4를 같은 요청으로 연결하려면 필요한 근거, E5만 있을 때와 E5·E6·E7이 모두 있을 때의 차이, 로그 0건과 수집 경로 장애를 구별하는 방법.")

add(content("실습 C · 예시 답안", "거부, 설정, 원본, 도착을 각각 다른 근거로 읽습니다",
    table(["질문", "예시 답안"], [
        ["E1", "보안 당번이 호출 주체·세션·변경 티켓과 실제 trail 상태 확인. AccessDenied만으로 악의를 확정하지 않음"],
        ["E2", "중요 버킷 읽기 수집 범위가 빠진 설정 근거. 설정 담당자와 변경 티켓을 연결"],
        ["E3·E4", "E3는 엣지에서 차단됨. E4는 별도 요청으로 조사. Ray ID·시각·경로 대조, IP만으로 묶지 않음"],
        ["E5–E7", "E5 설정 확인 · E6 원본 기록 · E7 관제 도착. 세 가지를 연결해야 수집 경로 검증"],
        ["0건", "최근 전달 시각·파이프라인 오류·테스트 이벤트 수신 확인. '공격 없음'과 '수집 미확인'을 따로 기록"],
    ], "tight") + '<p class="note">Cloudflare 오탐 해제: Ray ID·규칙 ID·경로로 정상 요청을 확인하고 예외 범위·승인자·만료일·재점검 시각을 카드에 기록</p>', "teal"),
    "Cloudflare Security Events는 보안 기능이 표시하거나 조치한 이벤트를 검토하는 화면이다. 표본과 플랜별 제공 범위를 확인하고, 전체 요청 분석에는 적절한 트래픽 자료를 함께 쓴다. 근거 없이 규칙 전체를 끄지 않는다.")

add(figure("블록 4 · 11:15–11:19 수집 경로", "같은 탐지를 두 도구로", img("09_siem_same_detection.png", "CloudTrail에서 Datadog과 Splunk로 가는 탐지 흐름")),
    "로그 아카이브 S3까지는 같고 그다음이 다르다. Datadog: S3에서 자동 로그 구독 또는 S3 트리거 Forwarder Lambda(Firehose는 CloudWatch Logs 구독 필터 경유), 기본 규칙 AWS CloudTrail configuration modified와 AWS Disable Cloudtrail with event selectors. Splunk: S3 알림 → SNS → SQS(실패 메시지용 큐 포함) → Add-on for AWS의 SQS-Based S3 입력, sourcetype aws:cloudtrail. Splunk Security Content의 AWS Defense Evasion Stop Logging/Delete/Update Cloudtrail은 errorCode=success만 보고 콘솔 호출(userAgent=console.amazonaws.com)도 제외하므로 E1(거부)은 걸리지 않는다. PutEventSelectors용 공개 탐지는 없다.")

add(content("실습 C2 · 11:29–11:35", "같은 탐지를 Datadog 질의와 SPL로 써 보기",
    '<p class="note" style="margin:0 0 14px">조건: 추적 변경 4종 중 거부된 호출 · 수업용 예시 · 필드 이름은 각 제품 문서 기준</p>'
    + '<div class="card" style="padding:18px 24px;margin-bottom:16px"><h3 style="font-size:24px;margin-bottom:8px">Datadog 로그 검색</h3>'
    + code('source:cloudtrail @evt.name:(StopLogging OR DeleteTrail OR UpdateTrail OR PutEventSelectors) @error.kind:AccessDenied').replace('<pre class="code">', '<pre class="code" style="font-size:18px;padding:14px 20px">') + '</div>'
    + '<div class="card" style="padding:18px 24px"><h3 style="font-size:24px;margin-bottom:8px">Splunk SPL</h3>'
    + code('''sourcetype=aws:cloudtrail eventSource=cloudtrail.amazonaws.com
    eventName IN ("StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors")
| eval outcome=if(isnull(errorCode) OR errorCode="success", "success", errorCode)
| where outcome="AccessDenied"
| stats count min(_time) as firstTime max(_time) as lastTime by recipientAccountId, userIdentity.arn, eventName''').replace('<pre class="code">', '<pre class="code" style="font-size:18px;padding:14px 20px">') + '</div>'
    + '<p class="note">E1은 두 질의 모두 일치 · E6·E7은 탐지가 아니라 같은 이벤트 ID로 도착을 확인하는 수집 점검 · 범위가 넓을수록 SIEM 분석량과 비용 증가</p>', "purple"),
    "Datadog 질의만 3분 동안 직접 쓰고, SPL은 예시 답안을 3분 동안 Datadog 질의와 한 줄씩 대조한다. 먼저 조건만 보여 주고 질의 부분은 가린다. Datadog에서는 API 이름이 @evt.name, 오류 코드가 @error.kind(기본 규칙 설명에 쓰인 속성)다. Splunk는 CloudTrail 원본 필드를 쓴다. 원본 JSON은 성공 시 errorCode가 없고 Add-on은 success로 채우는 것으로 보이므로(공개 탐지가 errorCode=success로 거름) eval로 두 경우를 함께 처리한다. ES 8에서는 예약 검색을 탐지(detection, 이전 이름 correlation search)라 부른다. 인덱스 조건은 환경에 맞게 붙인다. 확인 질문: E1이 두 질의에 같은 판정으로 걸리는가? 기본 제공 탐지로 충분한가(Splunk 공개 탐지는 성공 호출만 봄)? E6·E7은 어떻게 보는가? Datadog Cloud SIEM은 분석한 GB 기준 과금, Splunk는 계약 조건 확인. 추가 학습: Datadog Learning Center의 Configure Cloud SIEM for AWS 과정.")

add(figure("블록 4 · 런북", "처음 15분", img("06_first_15_minutes_runbook.png", "알림을 받은 뒤 15분 런북")),
    "탐지 조건은 '멤버 계정의 일반 IAM 주체가 StopLogging을 호출하고 거부됨'이고 모의 데이터에서 E1이 일치한다. 보안 당번은 15분 안에 역할 소유자, 티켓, trail 상태와 최근 수신 기록을 확인한다. 별도 수집 점검 규칙은 정해진 테스트 이벤트가 허용 지연(연습용 10분) 안에 도착했는가이다.")

# ---------------------------------------------------------------- block 5 (11:40-12:00)
add(content("블록 5 · 실습 D 11:40–11:56", "W5-001 카드 예시 (연결 과제 W4-002)",
    table(["필드", "예시"], [
        ["영향 범위", "learning-prod, 서울 리전, 중요 버킷 테스트 객체 경로"],
        ["위험", "객체 읽기 조사 근거 부족, E2"],
        ["예방 통제", "자체 trail 중지 통제는 테스트 OU에서 영향 확인 후 별도 변경으로 검토"],
        ["수집 범위", "중요 버킷 객체 읽기를 호출 주체와 관계없이 수집, 기존 관리 이벤트 수집도 보존"],
        ["담당자", "서비스 리드 범위 승인 · 플랫폼 담당 변경 · 보안 운영 검증 · 다음 수업 전"],
        ["종료 근거", "승인 T-005, E5 설정, E6 원본, E7 도착 연결 + 접근 권한·보존 기간 기록"],
        ["후속 조치", "수신 실패나 범위 누락이면 과제 유지, 수집 담당자에게 전달"],
        ["ISMS-P 항목", "2.9.4 선택자·보존·접근 권한 · 2.9.5 E7 도착 확인 · 2.10.2 SCP 가드레일"],
    ], "tight") + '<p class="note">비용 항목: CloudTrail 데이터 이벤트, S3 저장·요청, 전달, Datadog 또는 Splunk 수집·보관·분석 · 개인정보·자격 증명은 적지 않습니다</p>', "purple"),
    "학습자는 빈 카드(10개 필드, ISMS-P 항목 열 포함)를 작성하고 짝에게 검토받는다. ISMS-P 항목은 충족 판정이 아니라 증적 위치로 적는다. 짝이 카드만 보고 '어느 계정에서 어떤 읽기 기록을 다시 찾으면 이 과제가 끝나는지' 설명할 수 있으면 통과다.")

add(content("마무리 · 11:56–12:00", "세 가지 질문과 과제",
    '<div class="grid cols2">'
    + cards([
        ("질문", "① SCP를 설정한 뒤에도 왜 IAM을 확인하는가?<br>② StopLogging 차단과 중요 버킷 읽기 수집은 각각 어떤 근거로 확인하는가?<br>③ 관제 화면 0건이면 먼저 무엇을 확인하는가?", "blue"),
    ], cols=1)
    + table(["평가 항목", "배점", "충족 기준"], [
        ["범위", "25", "OU·계정·리전·자원·소유자 연결"],
        ["권한 판단", "25", "관리 계정 예외, 명시적 거부, IAM 허용"],
        ["수집 검증", "25", "선택자·도착 근거, Datadog 질의 또는 SPL"],
        ["운영 완료", "25", "담당자·기한·비용·증적·ISMS-P 위치"],
    ], "tight")
    + '</div><p class="note">제출: OU 구성도 · 정책 판단표 · W5-001 카드 · 런북 / 모의 자료면 \'모의 분석\' 표기 · 계정 ID·ARN·버킷명은 별칭으로 마스킹</p>', "blue"),
    "다음 수업 전까지 네 가지를 제출한다. 실제 자료를 썼다면 계정 ID·ARN·사용자·내부 주소·버킷명을 마스킹하되 이벤트 간 연결에 필요한 별칭은 유지한다. 재점검 실패 시 과제를 계속 유지하는 기준을 넣었는지 확인한다.")

add('''<div class="kicker light">다음 시간</div>
<h1 class="hero">계정·로그 기준을 컨테이너와<br>Kubernetes 런타임으로</h1>
<p class="lead light">빌드 · 배포 · 실행 단계마다 필요한 통제와 탐지 · 격리 · 복구 흐름</p>
<p class="lead light" style="margin-top:28px">오늘의 체크: 정책이 닿는 계정을 말할 수 있는가 · 거부와 기록을 따로 입증하는가 · 0건과 수집 미확인을 구분하는가</p>
<p class="meta">twodragon.tistory.com · Q&amp;A · 수고하셨습니다</p>''',
    "체크 세 줄을 읽고 Q&A로 넘어간다. 이전 기수 8기 5주차 글(티스토리 706)도 거버넌스와 통합 관제 참고 자료로 안내한다.",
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
            "<title>클라우드 시큐리티 9기 5주차 강의 슬라이드</title>"
            f"<style>{CSS}</style></head><body><div id=\"deck\">{''.join(parts)}</div><script>{JS}</script></body></html>")


def print_pdf() -> None:
    """Print the deck to PDF with headless Chrome (one 1600x900 page per slide)."""
    if not Path(CHROME).exists():
        print("Chrome not found; skipped PDF. Print week5_slides.html manually.")
        return
    subprocess.run([CHROME, "--headless=new", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    OUT.resolve().as_uri()], check=True, capture_output=True)
    print(f"Wrote {PDF.relative_to(HERE.parents[2])} ({PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parents[2])} with {len(SLIDES)} slides ({OUT.stat().st_size // 1024} KB)")
    print_pdf()
