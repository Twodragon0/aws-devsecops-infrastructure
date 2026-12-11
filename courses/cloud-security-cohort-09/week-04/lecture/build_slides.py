"""Build the week-four lecture deck as one self-contained HTML file (16:9, 1600x900).

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-04/lecture/build_slides.py

Keys in the deck: ←/→/Space/PageUp/PageDown, Home/End, N (speaker notes), F (fullscreen).
`?grid=1&from=1&to=12` lays slides out as thumbnails for visual QA; printing gives one slide per page.
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = HERE / "week4_slides.html"
FOOTER = "클라우드 시큐리티 9기 4주차 · 자산 목록에서 ISMS-P 증적까지"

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


# ---------------------------------------------------------------- opening (10:00-10:20)
add('''<div class="kicker light">클라우드 시큐리티 9기 · 4주차</div>
<h1 class="hero">자산 목록에서 ISMS-P 증적까지,<br>점검 결과를 개선 과제로 닫기</h1>
<p class="lead light">통합 취약점 점검 · ISMS-P 인증 대응 · 제로트러스트 · 통합 모니터링 · CNAPP</p>
<p class="meta">온라인 라이브 2시간 · Twodragon</p>''',
    "인사. 오늘은 3주차 운영표의 빈칸을 개선 과제로 바꾸는 날이라고 소개한다. 20분 강의 + 5분 휴식 리듬, 실습은 읽기 전용이 기본이라는 점을 먼저 말한다.",
    "dark")

add(content("오늘의 질문", "두 가지 질문으로 시작합니다",
    cards([
        ("① 우리가 점검한 범위가<br>자산 전체인가?", "어떤 계정·리전·리소스를 봤는지 말할 수 없으면 PASS도 FAIL도 근거가 약합니다.", "blue"),
        ("② 찾아낸 문제는 누가, 언제까지,<br>무엇을 근거로 닫는가?", "Finding은 출발점입니다. 담당자·기한·증적이 붙은 과제가 되어야 끝납니다.", "orange"),
    ], cols=2) + '''<div class="callout" style="margin-top:34px">오늘의 결과물: ① 자산 목록 ② ISMS-P 점검 요약 ③ 개선 과제 카드 3건 ④ 알림 흐름도</div>'''),
    "수강생에게 3주차 운영표에서 가장 많이 남은 칸이 무엇이었는지 채팅으로 받아 본다. 결과물 네 가지는 오늘 과제와 같다.")

add(content("진행", "오늘의 2시간",
    table(["시간", "주제", "화면에서 확인할 결과"], [
        ["10:00–10:20", "근황, 3주차 운영표 피드백, 이번 주 보안 이슈", "미확인 항목 목록"],
        ["10:25–10:50", "자산 식별, 금융권 클라우드 평가·보고, 통합 점검", "자산 목록, Prowler ISMS-P 요약"],
        ["11:00–11:30", "ISMS-P 증적, 위험 평가와 개선 과제, 제로트러스트", "증적 매핑표, 개선 과제 카드"],
        ["11:40–12:00", "통합 모니터링과 CNAPP, 실습 정리", "알림 흐름도, 과제 안내"],
    ]) + '<p class="note">세션 사이 5~10분 휴식 · 실습은 읽기 전용 조회가 기본</p>'),
    "휴식 시간을 명확히 안내한다. 실습 계정이 없는 사람은 모의 데이터로 같은 흐름을 따라 할 수 있다고 미리 말한다.")

add(content("3주차 회고", "운영표에 남은 빈칸이 오늘의 입력값입니다",
    '<div class="chips big">' + "".join(f'<span class="chip">{c}</span>' for c in ["미설정", "미실행", "미기록", "미확인", "검사 범위 밖"]) + '</div>'
    + cards([
        ("자산 목록이 없어서", "기록 범위 밖·검사 범위 밖은 대부분 무엇을 봐야 하는지 몰라서 생깁니다.", "blue"),
        ("근거가 흩어져서", "Config·CloudTrail·Prowler·Inspector 결과가 서로 연결되지 않으면 결론을 못 냅니다.", "teal"),
        ("담당자가 없어서", "Finding을 봤다는 기록만 있고, 누가 언제까지 닫는지는 비어 있습니다.", "orange"),
    ])),
    "3주차 결과물(운영표)을 화면에 띄우고 빈칸 유형을 세어 본다. 오늘의 다섯 단계 흐름이 이 빈칸을 어떻게 채우는지 다음 장으로 넘어간다.")

add(figure("오늘의 흐름", "미확인 항목에서 개선 과제까지", img("01_week4_overview_flow.png", "4주차 흐름도")),
    "다섯 단계를 왼쪽부터 짚는다. 각 카드 아래의 ISMS-P 번호가 오늘 계속 나온다. 마지막 점선은 재점검 결과가 다음 주기의 자산 목록과 위험 평가로 돌아간다는 뜻이다.")

add(content("숫자로 보는 지금", "점검이 왜 '근거'를 요구하게 됐나",
    '<div class="grid cols3 stats">'
    '<div class="card stat"><div class="v">2,383</div><div class="l">2025년 침해사고 신고<br>전년 대비 +26.3%</div><div class="src">과기정통부·KISA, 2026-01</div></div>'
    '<div class="card stat"><div class="v">24h</div><div class="l">침해사고 신고 기한<br>ISMS 강화와 함께 시행</div><div class="src">정보통신망법 · 2026-10-01</div></div>'
    '<div class="card stat"><div class="v">27<span class="of">/101</span></div><div class="l">Prowler 자동 검사가 연결된<br>ISMS-P 인증기준</div><div class="src">Prowler 5.50.0 한글 매핑</div></div>'
    '</div><p class="note">ISMS-P 의무 인증 조항은 2027-07-01 시행 예정이며, 대상 기준(대통령령)은 아직 확정되지 않았습니다.</p>'),
    "숫자 세 개만 기억하게 한다. 사고는 늘었고, 심사는 현장·기술 중심으로 바뀌고 있으며, 자동 점검이 덮는 범위는 4분의 1 정도라는 것. 의무화는 아직 시행 전이라는 점을 정확히 구분해서 말한다.")

add(content("이번 주 보안 이슈", "외부 접점 자산과 권한 승인",
    table(["날짜", "이슈", "클라우드 점검 포인트"], [
        ["10-03", "KISA 기업 보안강화 권고: SSRF로 클라우드 인증정보 경로 접근 차단, 임시 인증정보", "EC2 IMDSv2 강제, 장기 액세스 키 정리"],
        ["10-22", "PHP2Shell (CVE-2026-109618·109619) 비인증 원격 명령 실행", "외부 접점 PHP 자산 식별, 이미지 재빌드, 비밀 교체"],
        ["11-07", "OpenSSH (CVE-2026-123158) musl·PAM 미사용 환경 비밀번호 인증 우회", "Alpine 기반 이미지 목록 (3주차 ECR 실습과 연결)"],
        ["11-09", "금융보안원 정보보호 상시평가 시스템에서 비정상 접근과 일부 행정서식 등 유출 확인", "권한 부여 승인 기록(2.5.1), 이상 조회 탐지(2.11.3)"],
    ], "tight") + '<p class="note">상세 버전·조치: 보호나라 보안공지 (boho.or.kr)</p>', "red"),
    "네 건 모두 '무엇이 외부와 연결돼 있고 누가 어떤 권한을 받았는가'라는 목록이 있어야 대응 범위를 정할 수 있다는 공통점으로 묶는다. 특히 OpenSSH 건은 3주차에 Alpine 3.16 이미지를 다뤘던 기억과 연결한다.")

# ---------------------------------------------------------------- session 1 (10:25-10:50)
add('''<div class="section-no">1</div><h1 class="hero">자산 식별과 통합 취약점 점검</h1>
<p class="lead light">10:25–10:50 · 실습 A 자산 스냅샷 · 실습 B Prowler ISMS-P 요약</p>''',
    "세션 1 시작. 여기서 25분 동안 자산 목록과 점검 결과 읽는 법까지 간다.", "dark")

add(content("1 · 자산 식별", "점검 범위는 자산 목록이 정합니다",
    cards([
        ("1.1.4 범위 설정", "관리체계 범위와 서비스·자산·조직을 문서화", "blue"),
        ("1.2.1 정보자산 식별", "범위 안의 모든 자산을 분류하고 최신으로 유지", "teal"),
        ("2.1.3 정보자산 관리", "자산별 책임자·관리자와 취급 절차", "purple"),
    ]) + '<div class="callout" style="margin-top:30px">1.2.1 결함 사례: "온프레미스 자산은 식별했으나, 클라우드 등 외부 위탁 IT 서비스의 자산 식별이 누락된 경우"</div>'),
    "결함 사례 문장을 그대로 읽어 준다. 클라우드 자산은 콘솔 몇 번 클릭으로 생기고 사라지기 때문에 엑셀 대장만으로는 이 결함을 피하기 어렵다.")

add(figure("1 · 자산 식별", "세 층으로 나눠 확인합니다", img("02_asset_inventory_layers.png", "자산 식별 3계층")),
    "계정·리전, 클라우드 리소스, 워크로드 내부를 각각 다른 도구로 본다. 각 카드 아래 질문을 수강생에게 던진다.")

add(content("1 · 자산 식별", "도구마다 답하는 질문이 다릅니다",
    table(["도구", "잘하는 것", "빠지는 것", "비용"], [
        ["Resource Explorer", "빠른 검색, 조직 단위 검색, <code>tag:none</code>", "쿼리당 최대 1,000건, 태그 필터는 태그 포함 뷰 필요", "추가 요금 없음"],
        ["AWS Config", "구성 이력이 남는 기준 대장, 고급 쿼리·aggregator", "기록 대상으로 설정된 리소스만 조회", "구성 항목·규칙 평가 과금"],
        ["SSM Inventory", "서버 안의 설치 소프트웨어", "SSM 관리 노드가 아닌 서버", "Inventory 추가 요금 없음"],
    ]) + '<p class="note">증적용 기준 대장은 Config, 빠른 검색은 Resource Explorer, 서버 내부는 SSM으로 역할을 나눕니다.</p>'),
    "도구를 하나만 고르라는 질문이 나오면, 목적이 다르다고 답한다. 증적(이력)이 필요하면 Config, 빠른 탐색은 Resource Explorer.")

add(content("실습 A · 15분", "읽기 전용 자산 스냅샷",
    '<div class="grid cols2 wide-left">' + code('''aws resource-explorer-2 search \\
  --query-string "tag:none" --max-results 100

aws configservice select-resource-config \\
  --expression "SELECT resourceType, COUNT(*) GROUP BY resourceType"

aws ssm describe-instance-information \\
  --query "InstanceInformationList[].InstanceId"
aws ec2 describe-instances \\
  --filters Name=instance-state-name,Values=running \\
  --query "Reservations[].Instances[].InstanceId"''') +
    '<div class="card"><h3>차이를 봅니다</h3><p>실행 중 EC2 5대, SSM 관리 노드 3대라면 2대는 패치·설치 SW를 증명할 수 없는 사각지대입니다.</p><p style="margin-top:16px">SKIP은 자원이 없다는 증거가 아닙니다. 미설정·권한 부족·범위 밖을 구분해 적습니다.</p></div></div>', "teal"),
    "스크립트 week4-readonly-asset-inventory.sh를 먼저 보여 준다. 프로필·리전·예상 계정 ID가 맞아야 실행되는 가드가 있다. 2026-11-20 twodragon 계정의 서울 리전 EC2·보안 그룹·SSM 관리 노드는 조회 성공 0건이었다. 0건과 SKIP을 구분하고, 5행 자산 목록은 모의 데이터로 작성한다. 보충 실습은 lab/aws_sso_live_practice.md를 사용한다.")

add(content("1 · 생성형 AI 활용", "AI로 자산 목록을 정리할 때의 세 가지 규칙",
    cards([
        ("마스킹 먼저", "계정 ID·ARN·내부 IP는 붙여 넣기 전에 가립니다.", "red"),
        ("개수 대조", "AI가 만든 표의 행 수를 원본 JSON 개수와 맞춰 봅니다.", "blue"),
        ("추정 표시", "AI가 채운 소유자·등급은 담당자 확인 전까지 '추정'입니다.", "orange"),
    ]) + '<p class="note">OT에서 다룬 AI 산출물 교차 검증을 자산 목록에 적용한 것입니다.</p>', "purple"),
    "OT의 'AI 환각 검증 체계'와 연결한다. 시간 절약은 크지만, 검증 단계를 빼면 틀린 자산 목록이 증적으로 남는다.")

add(content("2 · 점검 가이드", "2026 주통 상세가이드에 클라우드 분야가 생겼습니다",
    table(["분야 (CA 항목)", "AWS에서 확인할 곳", "Prowler 검사 예시"], [
        ["계정 관리 (CA-01~04)", "IAM 사용자·Identity Center, 자격 증명 보고서", "<code>iam_root_mfa_enabled</code>, <code>iam_user_accesskey_unused</code>"],
        ["권한 관리 (CA-05~06)", "인스턴스 프로파일, 메타데이터 설정", "<code>ec2_instance_imdsv2_enabled</code>"],
        ["가상 리소스 (CA-07~10)", "서브넷·NACL·보안 그룹, S3 공개 차단", "<code>s3_account_level_public_access_blocks</code>"],
        ["운영 관리 (CA-11~19)", "암호화, CloudTrail·S3 로깅, 보존 기간, Backup, GuardDuty", "<code>cloudtrail_multi_region_enabled</code>, <code>guardduty_is_enabled</code>"],
    ], "tight") + '<p class="note">KISA 2025-12 게시 · 클라우드 CA-01~19, 웹 서비스 WEB-01~26 신설 · 원문은 CSP 중립이며 AWS 대응은 강의용 예시</p>', "teal"),
    "가이드 원문은 교육 자료로 배포하는 것을 권장하지 않으므로 항목 이름과 링크로만 소개한다. 원문이 CSP 중립이라 AWS 매핑은 우리가 만들어야 한다는 점이 포인트.")

add(content("2 · 금융권 클라우드", "CSP 안전성 평가와 금융감독원 보고",
    table(["절차", "확인할 근거"], [
        ["① 중요도 평가 → CSP 평가", "업무 중단·고객 영향 확인. 대표평가 활용 시 서비스·리전 범위를 대조"],
        ["② 연속성 계획·안전조치 → 심의·의결", "복구·보안 통제 계획 및 정보보호위원회 의결 기록"],
        ["③ 금융감독원장 사후보고", "신규 계약·기존 계약으로 신규 업무 처리 등 보고 사유 발생일부터 3개월 이내"],
        ["요청 시 · 감독·검사 자료 제출", "CPC 요청 범위·기한·제출 이력 확인. 법정 보고는 별도 안내 확인"],
    ], "tight") + '<p class="note"><a href="https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000282622">전자금융감독규정 제14조의2</a> · <a href="https://www.fsc.go.kr/no010101/68624">CPC 제도 안내</a></p>', "teal"),
    "CPC는 Central Point of Contact. 비중요업무는 별표의 필수 항목으로 평가·조치 범위를 줄일 수 있다. 규정상 침해사고대응기관의 평가 결과를 활용할 수 있고, 금융회사는 자체 통제와 심의 기록을 남긴다. 보고 양식·첨부·경로는 시행세칙과 담당 부서 안내에서 확인한다.")

add(content("2 · 금융권 평가 동향", "2026년 안내서와 2027년 적용 계획",
    cards([
        ("상용 클라우드 보안 안내서", "2026년 8월 개정. CSP 9곳, 8개 분야 47개 기준. CloudTrail 설정에 보존 정책과 승인 기록을 연결합니다.", "teal"),
        ("CSP 안전성 대표평가", "2026년 시범평가. 2027년부터 사전협의한 CSP의 외부 노출 운영·개발·테스트 자산까지 확대할 계획입니다.", "blue"),
        ("전자금융기반시설 평가", "금융위 11월 개정예고. 자산 식별·관리, 대형 금융사 연 2회 평가, 연결 시스템으로 범위 확대를 추진합니다.", "orange"),
    ]) + '<p class="note"><a href="https://www.fsec.or.kr/bbs/detail?bbsNo=12056&amp;menuNo=222">금융보안원 안내서</a> · <a href="https://www.fsec.or.kr/bbs/detail?bbsNo=12136&amp;menuNo=69">대표평가 계획</a> · <a href="https://fsc.go.kr/no010101/88162">금융위 개정예고</a></p>', "teal"),
    "보안 안내서는 운영 통제 참고 자료다. 대표평가는 CSP를, 전자금융기반시설 취약점 분석·평가는 금융회사 등의 시스템을 본다. 금융위 개정안은 2027년 1분기 시행 목표이며 평가 주기와 범위 관련 두 과제는 행정지도로 먼저 추진할 계획이다.")

add(content("2 · Prowler", "ISMS-P 프레임워크로 점검하기",
    code('''prowler aws --list-compliance | grep -i isms
#   kisa_isms_p_2023_aws  /  kisa_isms_p_2023_korean_aws

prowler aws --profile "$PROFILE" --region ap-northeast-2 \\
  --compliance kisa_isms_p_2023_korean_aws \\
  --output-formats csv html --output-directory ./week4-prowler

# 결과: ./week4-prowler/compliance/prowler-output-<계정>-<시각>_kisa_isms_p_2023_korean_aws.csv''')
    + '<p class="note">--compliance를 주면 그 프레임워크에 매핑된 검사만 실행합니다 · 허가된 실습 계정에서만 실행</p>', "teal"),
    "2026-11-20 Prowler 5.50.0으로 twodragon 계정 서울 리전에서 555개 검사를 실행했다. 출력된 고유 인증기준은 95개, FAIL 검사 기준 과제 후보는 86개다. 101개 전체를 평가했다고 말하지 않는다. 실제 Finding과 자원 식별자는 화면 공유하지 않고 모의 데이터로 다음 장을 진행한다. 사용 버전은 결과 보고서에 남긴다.")

add(figure("2 · 자동 점검의 범위", "101개 중 27개, 나머지 74개는 사람이 만드는 증적", img("03_ismsp_automation_coverage.png", "ISMS-P 자동 점검 범위")),
    "관리체계 16개와 개인정보 처리 단계 21개에는 자동 검사가 하나도 없다. 1.2.1 정보자산 식별, 1.2.3 위험 평가, 2.9.1 변경관리도 자동 검사 0개. 영문 매핑은 26개라 판별로 숫자가 다르다.")

add(content("2 · 결과 읽기", "네 가지 상태를 다르게 다룹니다",
    table(["결과", "뜻", "다음 행동"], [
        ["<b>FAIL</b>", "자동 검사가 설정 위험을 찾음", "검사(원인) 단위로 개선 과제 후보"],
        ["<b>PASS</b>", "해당 자동 검사를 통과", "정책·절차·검토 기록은 따로 확인"],
        ["<b>MANUAL</b>", "자동 검사가 없는 인증기준", "수동 증적 목록으로"],
        ["<b>예외 (MUTED)</b>", "mutelist로 제외한 결과", "승인자·사유·기한 확인"],
    ]) + '<div class="callout" style="margin-top:28px">PASS는 그 검사의 통과 결과입니다. 인증기준 전체의 충족을 뜻하지 않습니다.</div>', "teal"),
    "PASS를 인증 충족으로 말하는 순간 심사에서 막힌다는 점을 강조한다. MANUAL 행이 사람이 증적을 만들어야 하는 목록이다.")

add(content("실습 B · 20분", "FAIL 8행이 개선 과제 1개가 되는 이유",
    '<div class="grid cols2 wide-left">' + code('''python3 prowler_ismsp_to_tasks.py \\
  ./week4-prowler/compliance/*_kisa_isms_p_2023_korean_aws.csv \\
  --findings-csv ./week4-prowler/prowler-output-*.csv \\
  --out-dir ./week4-ismsp

인증기준 16개 | 수동 증적 필요 5개 | 개선 과제 후보 3건   (모의 데이터)
W4-001  SSH(22) 인터넷 허용      high  2.6.1·2.6.2·2.6.6·2.10.2
W4-002  S3 데이터 읽기 이벤트     low   2.9.4·2.10.1·2.10.2·2.11.3
W4-003  태그 정책 미적용          low   2.1.3''') +
    '<div class="card"><h3>검사 단위로 묶기</h3><p>SSH 검사 하나가 네 인증기준에 걸려 보안 그룹 2개 → FAIL 8행.</p><p style="margin-top:14px">실계정(11-20, 서울 필터): FAIL 140행 → 과제 86건, 인증기준 95/101개 출현. 결과 없음 ≠ PASS.</p><p style="margin-top:16px">과제는 원인(검사) 단위로, 증적은 인증기준 단위로 정리합니다. 승인된 예외는 과제가 아니라 예외 목록으로 갑니다.</p></div></div>', "teal"),
    "스크립트는 AWS를 호출하지 않고 CSV만 읽는다. 모의 데이터는 Prowler 5.50.0 출력 형식 그대로 만들었고 계정 ID는 문서 예시 값(123456789012)이다. 여기까지가 세션 1. 10분 휴식.")

# ---------------------------------------------------------------- session 2 (11:00-11:30)
add('''<div class="section-no">2</div><h1 class="hero">ISMS-P 증적, 위험 평가와 개선 과제,<br>제로트러스트</h1>
<p class="lead light">11:00–11:30 · 실습 C 증적 매핑표 · 실습 D 개선 과제 카드</p>''',
    "세션 2 시작. 제도 변화부터 정확히 짚고, 증적과 과제 카드로 넘어간다.", "dark")

add(content("3 · 제도 변화", "시행 중인 것과 발표만 된 것을 나눠 말합니다",
    table(["구분", "내용", "시점"], [
        ["<b>시행 중</b>", "정보통신망법: ISMS 강화인증, 서면·현장 병행 심사, 강화 대상·사고 기업 기술심사, 침해사고 24시간 신고", "2026-10-01"],
        ["<b>시행 중</b>", "개인정보 보호법: 징벌적 과징금, 유출 가능성 통지", "2026-09-11"],
        ["<b>시행 예정</b>", "ISMS-P 의무 인증 조항 (대상 기준은 대통령령, 미확정)", "2027-07-01"],
        ["<b>발표안</b>", "강화·표준·간편 3단계, 강화기준 20개, 예비심사·기술심사", "2026-04-10 발표"],
        ["<b>그대로</b>", "인증기준 101개 (관리체계 16 · 보호대책 64 · 개인정보 21)", "2023-10 개정 체계"],
    ], "tight") + '<p class="note">강화방안 예비심사 핵심항목: 외부 접점 자산 식별, 취약점·패치 → 오늘 실습 A·B가 만드는 근거</p>', "orange"),
    "발표안을 확정된 것처럼 말하지 않도록 주의한다. 실제 대응은 국가법령정보센터의 현행 조문을 확인하라고 안내한다. ISMS-P 누리집은 11-17부터 임시 중단이라 안내서는 공공데이터포털에서 받는다.")

add(content("3 · 증적 매핑", "AWS가 주는 근거와 사람이 만드는 증적",
    table(["인증기준", "AWS 근거", "사람이 만드는 증적", "결함 사례(요약)"], [
        ["1.2.1 정보자산 식별", "Resource Explorer, Config", "분류 기준, 보안등급, 실사 내역", "클라우드 자산 식별 누락"],
        ["1.2.3 위험 평가", "Prowler·Inspector 결과", "위험관리 계획, 평가 결과, 경영진 승인", "자산 변경 없다며 평가 생략"],
        ["2.10.2 클라우드 보안", "Config·CSPM·CloudTrail", "설정 기준, 변경 승인 기록", "승인 없이 바뀐 접근제어 룰"],
        ["2.11.2 취약점 점검", "Inspector, ECR 스캔", "점검 계획·결과·조치 이력", "조치 불가 취약점 승인 없음"],
        ["2.11.3 이상행위 모니터링", "GuardDuty, Security Hub", "판단 기준·임계치, 대응 증거", "관제 보고서 검토 이력 없음"],
    ], "tight"), "orange"),
    "실습 C는 이 표를 각자 환경 기준으로 채우는 것. 결함 사례는 KISA 인증기준 안내서에서 가져왔다. 2.10.2 사례로 다음 장을 연다.")

add(content("3 · 도구가 만들지 않는 칸", "변경이 '승인됐는지'는 티켓이 증명합니다",
    cards([
        ("Config 타임라인", "보안 그룹 규칙이 언제 어떻게 바뀌었는가", "blue"),
        ("CloudTrail", "누가 어떤 API로 바꿨는가 (호출 주체)", "purple"),
        ("변경 티켓·결재", "그 변경이 승인된 것인가 ← 도구가 만들어 주지 않음", "red"),
    ]) + '<div class="callout" style="margin-top:30px">2.10.2 결함 사례: 내부 지침에 보안책임자 승인을 받도록 했으나, 승인 없이 등록·변경된 접근제어 룰이 다수 발견</div>', "orange"),
    "3주차 조사 카드에서 Config·CloudTrail로 했던 대조를 다시 떠올리게 한다. 이번 주에는 거기에 승인 기록 칸을 추가한다.")

add(figure("4 · 개선 과제", "Finding에서 개선 과제 카드까지", img("04_finding_to_improvement_task.png", "Finding에서 개선 과제까지")),
    "1.2.3은 연 1회 이상 위험 평가와 경영진 승인, 1.2.4는 우선순위·일정·담당자·예산이 있는 이행계획을 요구한다. 과제 카드는 이 둘을 운영 단위로 쪼갠 것.")

add(content("4 · 위험도 다시 매기기", "도구의 심각도는 출발점입니다",
    table(["과제", "Prowler", "우리 환경 판단", "위험도", "처리"], [
        ["W4-001 SSH(22) 인터넷 허용", "high", "운영 서버 원격 접속 경로 노출", "3×2 = <b>6 높음</b>", "조치: Session Manager로 전환"],
        ["W4-002 S3 데이터 읽기 이벤트 미기록", "low", "개인정보·로그 버킷이면 유출 조사 불가", "3×1 = <b>3 중간</b>", "범위 축소: 중요 버킷만"],
        ["W4-003 태그 정책 미적용", "low", "소유자 모르는 자산 증가 → 1.2.1 결함", "2×2 = <b>4 중간</b>", "조치: 필수 태그 정책"],
    ], "tight") + '<p class="note">위험도 = 영향도(1~3) × 가능성(1~3) · 6 이상 높음, 3~4 중간, 1~2 낮음 · 처리: 조치·수용·이전·회피</p>', "orange"),
    "W4-002가 핵심 사례. Prowler는 low지만 개인정보 버킷이면 영향도가 높다. 반대로 공개 웹사이트 버킷이면 수용이 맞을 수도 있다. 데이터 이벤트 비용은 3주차 계산법으로.")

add(content("실습 D · 15분", "개선 과제 카드 한 장",
    '<div class="grid cols2 wide-left">' + code('''과제ID: W4-001
CheckId: ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22
관련 ISMS-P: 2.6.1, 2.6.2, 2.6.6, 2.10.2
자원 / 소유자: 보안 그룹 2개 / platform-team
위험도 / 처리: 6(높음) / 조치
담당자 / 승인자 / 기한: 플랫폼 / 보안 책임자 / 7일
재점검 기준: 같은 검사 PASS + Session Manager 접속 정상
증적 위치: 변경 티켓, CloudTrail 이벤트, 재점검 보고서''') +
    '<div class="card"><h3>완료 기준</h3><p>CLOSED·PASS 표시만으로 닫지 않습니다.</p><p style="margin-top:14px"><b>재점검 결과 + 증적 위치 + 승인 기록</b>이 채워졌을 때 닫습니다.</p><p style="margin-top:14px">바로 못 고치면 수용으로 적고 사유·보완 통제·재검토 기한·승인자를 남깁니다.</p></div></div>', "orange"),
    "수강생에게 자기 환경의 과제 하나를 카드로 써 보게 한다. 수용을 택한 경우의 기록 항목을 꼭 짚는다(2.11.2 결함 사례).")

add(content("5 · 제로트러스트", "KISA 가이드라인 2.0을 점검 항목으로",
    cards([
        ("6개 핵심 요소", "식별자·신원 · 기기 및 엔드포인트 · 네트워크 · 시스템 · 애플리케이션 및 워크로드 · 데이터", "blue"),
        ("4단계 성숙도", "기존 → 초기 → 향상 → 최적화<br>요소별 현재 단계와 판단 근거를 기록", "teal"),
        ("새 후속 문서", "성숙도 모델 해설서(2025-12)<br>에이전틱 AI 제로트러스트 안내서(2026-11-06)", "purple"),
    ]) + '<p class="note">에이전틱 AI 안내서는 입력 처리·도구 호출·작업 위임·외부 통신을 검증 지점으로 봅니다 → OT의 AI 에이전트 위협과 연결</p>', "purple"),
    "1주차의 Never Trust, Always Verify를 '무엇을 근거로 계속 검증하는가'로 바꾼다. 기능을 다 켜는 것보다 요소별로 현재 단계·근거·다음 과제 하나를 적는 것이 실습.")

add(figure("5 · 제로트러스트 × CNAPP", "요소별 AWS 통제와 점검 근거", img("05_zero_trust_cnapp_map.png", "제로트러스트와 CNAPP 지도")),
    "기기 및 엔드포인트는 클라우드 콘솔 밖 영역이라 CNAPP 범위 밖이다. 1~3주차에 만든 근거(MFA, SG, Session Manager, Access Analyzer, Inspector)를 요소별로 짚는다. 세션 2 끝, 10분 휴식.")

# ---------------------------------------------------------------- session 3 (11:40-12:00)
add('''<div class="section-no">3</div><h1 class="hero">통합 모니터링과 CNAPP</h1>
<p class="lead light">11:40–12:00 · 실습 E 알림 패턴 시험 · 과제 안내</p>''',
    "세션 3 시작. 점검은 특정 시점의 사진, 모니터링은 그 사이를 채우는 장치라는 비유로 연다.", "dark")

add(figure("6 · 통합 모니터링", "수집 → 중앙화 → 알림 → 대응", img("06_integrated_monitoring_architecture.png", "통합 모니터링 아키텍처")),
    "이전 기수와 같은 뼈대(CloudTrail → Config → Security Hub → 알림)에 담당자·런북 열을 붙인 것이 9기의 차이. 오른쪽 담당자 열의 정기 모의훈련은 ISMS-P 2.11.4(연 1회 이상)와 연결.")

add(content("6 · 2025~2026 변화", "이전 기수 자료를 그대로 쓰면 틀리는 부분",
    table(["항목", "변화", "시점"], [
        ["Security Hub", "새 Security Hub GA (OCSF·노출 상관분석·리소스 단위 과금), 기존은 Security Hub CSPM", "2025-12"],
        ["Control Tower", "랜딩 존 4.0: Config·CloudTrail 통합 선택, 기존 S3 버킷으로 로그 전달(2026-11)", "2025-11"],
        ["GuardDuty", "Extended Threat Detection: IAM·S3 → EKS → EC2·ECS 공격 시퀀스, 추가 비용 없음", "~2025-12"],
        ["Audit Manager", "신규 고객 설정 불가 (유지보수 모드, ISMS-P 프레임워크 없음)", "2026-04-30"],
        ["CloudTrail Lake", "신규 고객 불가", "2026-05-31"],
    ], "tight") + '<p class="note">새 Security Hub 서울 단가: EC2 1대 시간당 약 $0.0057 (월 약 $4.10, 2026-11-19 공개 단가) · 30일 무료 체험</p>', "blue"),
    "6기·7기 4주차 자료의 Audit Manager, CloudTrail Lake는 신규 계정에서 시작할 수 없다. ISMS-P 증적은 Config 적합성 팩·CSPM·Prowler와 사람의 기록을 조합하는 방식이 현실적.")

add(content("실습 E · 10분", "규칙을 만들기 전에 패턴부터 시험합니다",
    '<div class="grid cols2">' + code('''{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}

aws events test-event-pattern \\
  --event-pattern file://guardduty_high_pattern.json \\
  --event file://sample_guardduty_event_high.json
# → true (8.0) / false (5.0 샘플)''') +
    '<div class="card"><h3>운영에서 놓치기 쉬운 것</h3><p>심각도: Low 1.0–3.9 · Medium 4.0–6.9 · High 7.0–8.9 · Critical 9.0–10.0</p><p style="margin-top:14px">억제 규칙으로 자동 보관된 Finding은 EventBridge로 <b>가지 않습니다</b> → 억제도 예외 승인 대상</p><p style="margin-top:14px">반복 발생은 기본 6시간 단위로 묶여 전송 · 새 Security Hub는 detail-type <code>Findings Imported V2</code></p></div></div>', "blue"),
    "test-event-pattern은 아무것도 만들지 않고 true/false만 돌려준다. 실제 규칙·SNS 구독은 실습 계정에서만. 강의 전 CLI 동작 확인 필수.")

add(content("6 · 알림 설계", "알림마다 받는 사람과 다음 행동을 정합니다",
    table(["알림", "판단 기준", "받는 사람", "1차 행동 (15분)", "에스컬레이션"], [
        ["GuardDuty High 이상", "샘플 여부, 자원 소유자", "보안 당번", "CloudTrail·자원 상태 확인", "격리는 책임자 승인"],
        ["Security Hub 노출 Finding", "인터넷 도달성, 자산 중요도", "자원 소유자", "노출 경로·취약 버전 확인", "개선 과제 등록"],
        ["Config 보안 그룹 변경", "승인 티켓 존재", "변경 승인자", "티켓과 호출 주체 대조", "미승인이면 사고 대응"],
    ], "tight") + '<div class="callout" style="margin-top:26px">알림은 받는 사람, 판단 기준, 다음 행동이 정해져야 운영이 됩니다.</div>', "blue"),
    "세 번째 줄이 2.10.2 결함 사례(승인 없는 접근제어 변경)를 상시 탐지로 바꾼 것. 런북 템플릿은 워크시트에 있다.")

add(content("7 · CNAPP", "4주 동안 다룬 통제를 한 장의 지도로",
    table(["기능", "답하는 질문", "AWS 네이티브", "오픈소스 (2026-11)"], [
        ["CSPM", "설정이 기준을 벗어났나?", "Security Hub CSPM, Config", "Prowler 5.51.0, Steampipe"],
        ["CIEM", "권한이 과하거나 안 쓰이나?", "IAM Access Analyzer", "Cloudsplaining"],
        ["CWPP", "워크로드에 취약점·위협이?", "Inspector, GuardDuty Runtime", "Falco, Trivy"],
        ["DSPM", "민감 데이터는 어디에, 누가?", "Macie", "드묾"],
        ["코드·IaC", "배포 전에 막았나?", "Inspector Code Security", "Checkov"],
    ], "tight") + '<div class="callout" style="margin-top:22px">보안 도구도 공급망 자산: 2026-03 Trivy v0.69.4 악성 배포·Action 태그 탈취(CVE-2026-33634) → 버전을 자산 목록에, Action은 커밋 SHA로 고정</div>', "purple"),
    "CNAPP는 제품명이 아니라 기능 묶음. 도입 검토 질문은 '무엇을 대체하나'보다 '어떤 근거를 같은 자산 목록 위에서 자동으로 보여주나'.")

add(content("정리", "실습과 과제",
    table(["실습", "결과물"], [
        ["A. 자산 스냅샷", "자산 목록 5행 이상, SSM 관리 밖 서버 목록"],
        ["B. Prowler ISMS-P 요약", "ismsp_summary.md (모의 데이터 가능)"],
        ["C. 증적 매핑표", "7개 인증기준의 자동 근거·수동 증적·담당자"],
        ["D. 개선 과제 카드", "3건: 위험도·처리 방식·기한·재점검 기준"],
        ["E. 알림 흐름도", "패턴 시험 결과와 런북 1개"],
    ]) + '<p class="note">과제: A·B(+ MANUAL 5개 증적 계획)·D·E를 다음 주차 전까지 제출 · 계정 ID·ARN·내부 IP는 마스킹</p><p class="note">보충 실습: 외부 SSH 후보 0건/조회 실패 구분 → 변경·승인 증적 → 재점검 기준 (lab/aws_sso_live_practice.md)</p>'),
    "제출 채널과 마감일은 운영 공지 기준으로 안내한다. 실제 후보가 없으면 0건과 범위를 기록하고 모의 W4-001로 증적 대조를 연습한다. 실습 중 켠 서비스와 지속 과금 항목을 정리하라고 다시 말한다.")

add('''<div class="kicker light">다음 시간</div>
<h1 class="hero">이 구조를 여러 계정으로:<br>Control Tower와 SCP 기반 거버넌스</h1>
<p class="lead light">오늘의 체크: 범위를 말할 수 있는가 · PASS와 충족을 구분하는가 · 수용한 위험에 승인자가 있는가 · 알림마다 다음 행동이 있는가</p>
<p class="meta">Q&amp;A · 수고하셨습니다</p>''',
    "체크리스트 네 줄을 읽고 Q&A로 넘어간다. 다음 주 예고는 운영 커리큘럼과 맞는지 강의 전에 확인한다.",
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
            "<title>클라우드 시큐리티 9기 4주차 강의 슬라이드</title>"
            f"<style>{CSS}</style></head><body><div id=\"deck\">{''.join(parts)}</div><script>{JS}</script></body></html>")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parents[2])} with {len(SLIDES)} slides ({OUT.stat().st_size // 1024} KB)")
