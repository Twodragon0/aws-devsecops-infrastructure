"""Build the week-seven lecture deck as one self-contained HTML file (16:9, 1600x900).

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-07/lecture/build_slides.py

Keys in the deck: ←/→/Space/PageUp/PageDown, Home/End, N (speaker notes), F (fullscreen).
`?grid=1&from=1&to=12` lays slides out as thumbnails for visual QA; printing gives one slide per page.
After writing the HTML, the script prints week7_slides.pdf with headless Chrome (skipped if Chrome is missing).
"""

from __future__ import annotations

import base64
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = HERE / "week7_slides.html"
PDF = HERE / "week7_slides.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FOOTER = "클라우드 시큐리티 9기 7주차 · CI/CD와 공급망 보안 · DevSecOps 파이프라인"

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
add('''<div class="kicker light">클라우드 시큐리티 9기 · 7주차</div>
<h1 class="hero">CI/CD와 공급망 보안 기초부터<br>DevSecOps 파이프라인까지</h1>
<p class="lead light">내 노트북에서 빌드 · 검사 · digest 배포 · 서명 검증 → 실패 중단 조건 · OIDC · 승인·예외·롤백</p>
<p class="meta">온라인 라이브 2시간 · 20분 × 5 블록 · Twodragon</p>''',
    "인사. 오늘은 6주차 카드 W6-001에 남은 한 줄, 승인하지 않은 bbbb… digest가 어떻게 클러스터까지 왔는지를 파이프라인에서 추적하고 막는 날이다. 앞의 두 블록은 기초와 실습(각자 노트북에서 직접 재현), 뒤의 세 블록은 보안. 블록 3~5의 조직·저장소·계정·로그·패키지는 수업용 가상 값이고, 블록 2의 로컬 이미지와 공개 시험 이미지는 실제다.",
    "dark")

add(figure("한눈에 보기", "7주차 한눈에 보기", img("00_week7_overview.png", "7주차 한눈에 보기")),
    "여섯 단계 흐름과 수업이 끝나면 할 수 있는 네 가지를 먼저 보여 준다. 결과물: 로컬 실습 기록, 중단 조건표, 검증 판단표, 승인·예외·롤백 기준표, W7-001 카드.")

add(content("진행", "오늘의 2시간 · 20분 × 5",
    table(["시간", "강의와 활동", "결과물"], [
        ["10:00–10:20", "과제 피드백, CI/CD·DevOps 8단계, 공급망 사례, GitHub Actions 읽기", "8단계 빈칸 표"],
        ["10:25–10:45", "실습 A: 내 노트북에서 파이프라인 한 바퀴", "로컬 실습 기록"],
        ["10:50–11:10", "빌드 검사와 중단 조건, 실습 B: 결함 워크플로", "중단 조건표"],
        ["11:15–11:35", "서명·출처 증명·검증 위치, 공개 이미지 시연, 실습 C, OIDC", "검증 판단표"],
        ["11:40–12:00", "실습 D: 모의 이벤트, 승인·예외·롤백, 15분 런북, 과제", "기준표와 W7-001 카드"],
    ]) + '<p class="note">블록 사이 5분 휴식 4회 · 수업 전날 <code>./run-lab.sh preflight up build</code> · 워크플로·IAM 변경은 별도 변경 계획</p>'),
    "휴식 시간을 안내한다. 실행 환경이 없는 수강생은 강사 화면 시연과 실측 출력 판독으로 블록 2를 대신한다. 워크플로 변경, IAM 신뢰 정책 수정, 액세스 키 비활성화, policy-controller 설치는 수업 중에 하지 않는다.")

# ---------------------------------------------------------------- block 1 (10:00-10:20)
add(content("블록 1 · 10:00–10:05 · 과제 피드백", "세 지점은 찾았습니다. 그 사이의 빈칸은?",
    cards([
        ("Trivy 71건", "그래서 배포가 멈췄나요? <code>--exit-code</code>가 없으면 종료 코드 0", "teal"),
        ("PSA 거부", "검사한 그 이미지가 들어왔나요? 태그로 배포하면 모릅니다", "orange"),
        ("Falco 탐지", "알림은 왔는데, 누가 배포를 멈추나요?", "red"),
    ], cols=3) + '<div class="callout" style="margin-top:32px">W6-001: 승인 digest <code>aaaa…</code>가 ‘승인됐다’는 사실을 지금 무엇으로 증명할 수 있나요? 그 기록은 누가 고칠 수 있나요?</div>'),
    "과제 보고서에서 자주 나온 세 가지(강사가 실제 제출물을 보고 바꾼다): 종료 코드 없는 Trivy 표, 태그로 적힌 Deployment, 알림 경로는 있지만 멈추는 사람이 없는 구성도. 오늘 블록 2~5가 각각 이 빈칸을 채운다. W6-001 질문은 채팅으로 받는다.")

add(figure("블록 1 · CI/CD", "DevOps 8단계와 멈추는 자리", img("07_devops_8_stages_gates.png", "DevOps 8단계와 보안 게이트")),
    "CI는 합칠 때마다 빌드·테스트, CD는 지속적 제공(사람이 배포 결정)과 지속적 배포(자동으로 운영까지). DevSecOps는 단계마다 '무엇을 보고 언제 멈추는가'를 적는 것. 과제의 Trivy·PSA·Falco 위치를 짚고, 아래 노란 칸 네 가지가 오늘의 빈칸이라고 말한다.")

add(content("블록 1 · 공급망", "이름은 같은데 내용이 바뀌었다",
    table(["사례", "무엇이 바뀌었나", "오늘의 통제"], [
        ["<code>tj-actions/changed-files</code><br>2025-03-14~15 · CVE-2025-30066", "버전 태그가 악성 커밋을 가리키도록 바뀜 → 러너 메모리의 비밀 값을 base64로 로그에 출력. 워크플로 파일은 그대로", "액션 전체 SHA 고정 · 최소 권한 · 비밀 값 분리"],
        ["xz utils 5.6.0·5.6.1<br>2024-03 · CVE-2024-3094", "Git에 없는 배포 tarball의 빌드 스크립트가 위장한 개체를 라이브러리에 섞음", "digest별 SBOM · 출처 증명"],
    ]) + '<div class="callout" style="margin-top:26px">공급망 = 내가 쓰지 않은 코드가 운영에 들어오는 모든 길: 소스 · 의존성 · 기준 이미지 · 액션 · 러너 · 레지스트리 · 배포 도구</div>', "blue"),
    "근거는 GitHub 보안 권고 GHSA-mrrh-fwg8-r2c3와 NVD CVE-2024-3094. 권고·NVD에 적힌 사실만 말한다. 공통점: 태그·버전 이름은 그대로인데 내용이 바뀌었다. 그래서 오늘 도구는 내용의 해시(커밋 SHA, 이미지 digest)를 고정하고 서명으로 만든 사람을 확인하는 방향이다.")

add(figure("블록 1 · GitHub Actions 읽기", "이벤트 → 워크플로 → 작업 → 단계 → 러너", img("08_github_actions_anatomy.png", "GitHub Actions 구조")),
    "블로그 3절의 hello 워크플로로 채팅 판독: ① 언제 실행되나(main 푸시) ② 러너 몇 대(작업 1개 → 1대) ③ GITHUB_TOKEN 권한(contents: read만) ④ 남이 만든 코드는 어디서 무엇에 닿나(같은 작업 안에서 토큰·소스·이후 설정되는 자격 증명). 'uses 한 줄이 공급망'을 칠판에 남긴다. 작업은 기본 병렬, 단계는 같은 러너에서 순서대로.")

add(figure("블록 1 · 지난 여섯 주", "지난 자료가 이번 실습에 쓰이는 자리", img("01_week1_to_7_progression.png", "1~7주차 흐름도")),
    "1주차 경계(저장소·러너·레지스트리·클러스터), 2주차 ECR·EKS 계정과 진입 경로, 3주차 스캔·러너 비용과 예외 승인자, 4주차 개선 과제, 5주차 CloudTrail의 역할·PutImage 기록, 6주차 W6-001 승인 digest와 미뤄 둔 검증 위치(티스토리 717). 블록 2에서 6주차 minikube를 그대로 쓴다.")

# ---------------------------------------------------------------- block 2 (10:25-10:45)
add(figure("블록 2 · 10:25–10:45 · 실습 A", "내 노트북에서 파이프라인 한 바퀴", img("09_local_lab_sequence.png", "로컬 실습 시퀀스")),
    "오늘 실습으로 확인할 세 가지: ① 검사 결과로 멈추는가 ② digest로 배포하면 무엇이 보장되나 ③ 태그로 배포하면 무엇이 깨지나. 레지스트리는 kind 공식 문서 방식(레지스트리 컨테이너를 minikube 네트워크에 붙이고 노드 containerd hosts.toml로 연결)이라 노트북과 노드가 같은 이름 localhost:5001을 쓴다. registry 애드온 + port-forward는 Docker Desktop에서 docker push가 VM 안 localhost로 가서 실패했다(실측).")

add(content("실습 A · 10:28–10:40", "명령은 세 줄, 기록은 표 한 장",
    '<div class="grid cols2 wide-left">' + code('''cd EKS/k8s/supply-chain-lab
./run-lab.sh preflight up build   # 전날
./run-lab.sh gate sbom deploy drift verify
./run-lab.sh restore verify-public verify

# 손으로 따라 하기 (블로그 4절)
trivy image --severity HIGH,CRITICAL \\
  --exit-code 1 localhost:5001/cs9-web:release
docker push localhost:5001/cs9-web:release
kubectl apply -f web-deploy.yaml  # image: …@sha256:…''').replace('<pre class="code">', '<pre class="code" style="font-size:17px;padding:22px 26px">')
    + cards([
        ("기록 1 · gate", "네 경우의 종료 코드와 뜻", "teal"),
        ("기록 2 · sbom", "승인 digest · SBOM 파일 이름", "orange"),
        ("기록 3 · drift", "태그 digest · 태그 재검사 · 배포 후 imageID", "red"),
    ], cols=1) + '</div><p class="note">준비물: Docker Desktop · minikube · kubectl · trivy · jq · cosign (+ gh) · 실측 약 1분 37초 (캐시 상태)</p>', "teal"),
    "수업 전날 up build를 해 둔 수강생은 gate부터. 막히면 ./run-lab.sh --dry-run gate 처럼 명령만 찍어 보고 손으로 따라 한다. 실측 함정: 레지스트리 이미지는 이미지 + 빌드 출처 증명 인덱스라서 Trivy 원격 조회에 --platform이 필요했다(no child with platform linux/amd64 in index). zsh에서 $IMG:release는 :r 수식자로 깨지므로 ${IMG}:release.")

add(content("실습 A · 결과 (실측)", "같은 도구, 옵션 하나로 멈춤과 통과가 갈립니다",
    table(["단계", "실측 출력", "뜻"], [
        ["2-1 기준 nginx", "종료 코드 1 · CRITICAL 1, HIGH 70", "멈춤"],
        ["2-2 빌드 이미지", "alpine 3.23.4 · 0건 · 종료 코드 0", "통과"],
        ["2-3 없는 이미지", "종료 코드 1", "검사기 오류도 멈춤 (fail closed)"],
        ["2-4 <code>--exit-code</code> 없음", "종료 코드 0", "71건이어도 초록색 (fail open)"],
        ["sbom", "<code>sha256:b6d9895cf057…</code> · CycloneDX 1.6 · 71개", "승인 후보와 구성 목록"],
        ["sbom 관찰", "BuildKit 출처 증명에 기준 이미지 <code>0c79…</code>", "서명은 없음"],
    ], "tight"), "teal"),
    "Trivy 문서: 기본으로 보안 문제를 찾아도 종료 코드 0, --exit-code로 바꾼다. Docker 문서: mode=min 출처 증명이 기본으로 붙는다. 서명이 없으니 누구나 같은 형식으로 만들 수 있다 → 블록 4의 서명된 출처 증명과 비교. digest는 apk upgrade 때문에 빌드마다 바뀐다.")

add(content("실습 A · 태그 바꿔치기 (실측)", "W6-001의 bbbb…를 직접 만들었습니다",
    code('''승인 digest   sha256:b6d9895cf057…
:release 태그 sha256:11f07ca10fa7…   ← 파이프라인 밖에서 같은 태그로 푸시

digest로 고정한 파드   imageID …@sha256:b6d9895cf057…   (그대로)
태그 재검사            HIGH·CRITICAL 71건 → 중단
kubectl set image …:release  (게이트를 건너뛴 배포)
새 파드                imageID …@sha256:11f07ca10fa7…   (승인하지 않은 이미지)
restore: 재검사 통과 → …@sha256:b6d9895cf057…로 복귀''').replace('<pre class="code">', '<pre class="code" style="font-size:19px;padding:26px 30px">')
    + '<div class="callout" style="margin-top:22px">빠진 두 가지: ‘승인 digest가 우리 파이프라인에서 나왔나’를 증명하는 방법(서명) · 레지스트리에 아무나 올리지 못하게 하는 자격 증명(OIDC)</div>', "red"),
    "확인 질문: digest 고정 파드는 왜 그대로였나(파드는 그 digest의 내용을 받는다), 태그 배포 뒤 무엇이 돌았나(마지막으로 :release를 푸시한 사람의 이미지), restore가 재검사부터 하는 이유(확인된 정상 digest는 지금 다시 게이트를 통과해야 한다). 빠진 두 가지가 블록 4의 주제다.")

# ---------------------------------------------------------------- block 3 (10:50-11:10)
add(figure("블록 3 · 10:50–11:10", "파이프라인 게이트 지도", img("02_pipeline_stage_gates.png", "파이프라인 단계와 중단 게이트")),
    "오늘 결과물인 파이프라인 도식의 모양을 먼저 보여 준다. 단계마다 하는 일과 그 단계에서 배포를 멈추는 조건을 함께 적는다. 블록 2의 2-1과 2-4를 다시 띄우고, 같은 도구·같은 이미지인데 옵션 하나로 멈춤과 통과가 갈렸다는 점에서 시작한다.")

add(content("블록 3 · 중단 조건", "검사마다 숫자와 예외 가능 여부를 적습니다",
    table(["검사", "중단 조건 (수업용 예시)", "예외"], [
        ["비밀 값", "1건 이상", "불가 · 폐기·교체 후 재빌드"],
        ["악성 패키지", "1건 이상", "불가"],
        ["수정본 있는 Critical", "1건 이상", "최대 7일 · 보안 리드"],
        ["수정본 있는 High", "1건 이상", "최대 30일 · 서비스+보안 리드"],
        ["SAST 높은 심각도", "1건 이상", "규칙 단위 · 최대 30일"],
        ["검사기 오류 · 결과 없음", "발생 즉시", "불가 (fail closed)"],
        ["서명 · 출처 검증 실패", "발생 즉시", "불가"],
    ], "tight") + '<div class="callout" style="margin-top:22px">Inspector 액션은 임계값을 넘어도 스스로 실패하지 않습니다. 출력 값을 보는 중단 단계가 따로 필요합니다</div>', "orange"),
    "Inspector 액션 설명서: 임계값 이상이면 vulnerability_threshold_exceeded를 1로 바꿀 뿐 액션은 실패하지 않는다(fail open). 임계값 0은 그 심각도 검사를 끈다. 반대로 fail_on_malicious_packages: true는 악성 패키지 1건이면 실패하고, 무시 목록으로 건너뛸 수 없으며, 개수를 읽지 못해도 실패한다(fail closed). 형식 버전: CycloneDX 현재 1.7(ECMA-424), SPDX 현재 3.0, Inspector SBOM 내보내기는 CycloneDX 1.4·SPDX 2.3 호환.")

add(content("실습 B · 10:58–11:10", "결함 워크플로의 일곱 칸을 채웁니다",
    '<div class="grid cols2 wide-left">' + code('''on:
  pull_request_target:
  push: { branches: [main] }
jobs:
  build:
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
      - uses: example-org/notify-action@v4
      - uses: aws-actions/vulnerability-scan-...@v1
        with: { artifact_path: .../settlement-worker:latest }
      - run: docker build/push :latest && kubectl set image''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;padding:20px 24px">')
    + table(["항목", "예시 답안"], [
        ["트리거", "<code>pull_request_target</code> + PR head 체크아웃 분리"],
        ["액션", "전체 SHA 또는 lockfile"],
        ["권한", "<code>permissions: {}</code> + 작업별"],
        ["AWS", "장기 키 → OIDC, 키 폐기"],
        ["순서", "지난 <code>:latest</code>가 아니라 빌드한 digest 스캔"],
        ["중단", "출력 확인 단계 추가"],
        ["배포", "digest · 서명 · prod 환경"],
    ], "tight") + '</div><p class="note">수업용 결함 예제(요약) · 전체 YAML은 강의안 블록 3 · <code>example-org/notify-action</code>은 가상 액션</p>', "orange"),
    "먼저 예시 답안 열을 가리고 8분간 적게 한 뒤 공개한다. pull_request_target은 대상 저장소의 쓰기 권한과 시크릿에 접근할 수 있는 특권 컨텍스트라서 PR head를 체크아웃하면 외부 코드가 그 권한으로 돈다. configure-aws-credentials 뒤에 실행되는 서드파티 액션도 같은 작업 환경의 자격 증명에 닿는다. 빌드 전에 :latest를 스캔하면 지난번 이미지를 보는 셈이다.")

# ---------------------------------------------------------------- block 4 (11:15-11:35)
add(content("블록 4 · 11:15–11:35", "서명과 출처 증명이 답하는 질문",
    table(["증거", "답하는 질문", "도구"], [
        ["서명", "이 digest를 어떤 신원이 승인했나", "cosign keyless · 발급자 <code>token.actions.githubusercontent.com</code>"],
        ["출처 증명", "어떤 저장소·커밋·워크플로·플랫폼에서 만들었나", "GitHub artifact attestations (SLSA, in-toto)"],
        ["SBOM 증명", "그 digest 안에 무엇이 들어 있나", "<code>actions/attest</code>의 <code>sbom-path</code>"],
    ]) + '<div class="callout" style="margin-top:26px">SLSA v1.2(승인): Build L0 → L1 출처 있음 → L2 서명된 출처·호스팅 빌드 → L3 강화된 빌드 &nbsp;|&nbsp; v1.1 대비 Source 트랙 추가</div>', "purple"),
    "GitHub 문서 기준: artifact attestations만으로 SLSA v1.0 Build Level 2, 공유 재사용 워크플로로 빌드하면 Level 3. 공개 저장소는 Sigstore 공개 인스턴스와 투명성 로그, 비공개 저장소는 GitHub 자체 Sigstore 인스턴스(투명성 로그 없음). Free·Pro·Team은 공개 저장소에서만, 비공개·내부는 Enterprise Cloud. 증명은 안전 보증이 아니라 출처 연결이며, 검증해야 이득이 생긴다. predicateType은 https://slsa.dev/provenance/v1, Statement _type은 https://in-toto.io/Statement/v1.")

add(figure("블록 4 · 서명 → 증명 → 검증", "누가, 어디서 확인하나", img("03_sign_attest_verify_sequence.png", "keyless 서명·출처 증명·검증 시퀀스")),
    "6주차에 미뤄 둔 질문의 답: 검증은 두 곳. 배포 작업의 cosign verify(신원·발급자 지정)와 gh attestation verify는 빠른 실패와 로그를, 클러스터 입구의 policy-controller는 kubectl 같은 우회 배포까지 막는다. 서명은 검사를 통과한 digest에만 붙으므로 레지스트리에 있다는 것과 배포해도 된다는 것은 다른 뜻이다.")

add(content("블록 4 · 시연 (실측)", "서명은 유효해도, 기대한 신원이 아니면 거부",
    code('''$ ./run-lab.sh verify-public      # 공개 실습 이미지, 읽기만 함
cosign verify ghcr.io/twodragon0/cs9-supply-chain-lab@sha256:83e4… \\
  --certificate-identity …/Twodragon0/cs9-supply-chain-lab/.github/workflows/release.yml@refs/heads/main \\
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
  - The cosign claims were validated                                  종료 코드 0

--certificate-identity …/attacker-org/cs9-supply-chain-lab/…/release.yml@refs/heads/main
  no matching CertificateIdentity found                               종료 코드 1

gh attestation verify oci://…@sha256:83e4… -R Twodragon0/cs9-supply-chain-lab --format json
  predicateType https://slsa.dev/provenance/v1 · 커밋 394fe76a8f02… · 실행 45980276115''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;padding:24px 28px">')
    + '<div class="callout" style="margin-top:22px">블록 2의 <code>11f0…</code>에는 서명도, 서명된 출처 증명도 없습니다. 검증하는 곳이 한 군데만 있었어도 멈췄습니다</div>', "purple"),
    "강사 화면에서 실행한다(2026-12-10 실측). 공개 시험 저장소 Twodragon0/cs9-supply-chain-lab의 release.yml이 GHCR 이미지를 keyless 서명하고 actions/attest로 출처 증명을 붙였다. -R attacker-org/…로 바꾸면 gh attestation verify는 HTTP 404로 실패했다. 로컬 키 서명은 실측 환경에서 개인 키 생성이 차단돼 실행하지 못했고 키트에 넣지 않았다.")

add(content("블록 4 · 검증 위치", "Pod Security Admission과 policy-controller",
    table(["비교", "PSA (6주차)", "policy-controller"], [
        ["보는 것", "파드 설정", "digest의 증명 (번들 서명은 미지원)"],
        ["참여", "<code>pod-security.kubernetes.io/&lt;MODE&gt;</code>", "<code>policy.sigstore.dev/include: \"true\"</code>"],
        ["적용 대상", "<code>enforce</code>는 파드에만", "기본으로 Deployment 등 상위 리소스에도"],
        ["정책 미일치", "해당 없음", "<code>no-match-policy</code> 없으면 거부"],
        ["경고 모드", "<code>warn</code>·<code>audit</code> 레이블", "정책별 <code>mode: warn</code>"],
    ], "tight") + '<div class="callout" style="margin-top:22px">실측(policy-controller 0.13.1): <code>actions/attest</code> 증명은 통과 · cosign v3 번들 서명만 요구하면 거부 → 입구는 증명, <code>cosign verify</code>는 배포 작업</div>', "red"),
    "여러 ClusterImagePolicy가 같은 이미지에 맞으면 모두 통과해야 하고(AND), 한 정책 안의 authority는 하나만 통과하면 된다(OR). 태그는 digest로 해석한다. mode: warn은 그 정책에 맞는 이미지에만 적용되므로, 도입 기간에는 config-policy-controller ConfigMap의 no-match-policy도 warn으로 둔다. 배포 작업은 배포 역할을 받고 ECR에 로그인한 뒤에 검증한다(검증도 레지스트리를 읽는다). cosign CHANGELOG v3.0.0: 표준 번들 형식이 기본값. policy-controller 문서: 번들 형식에서는 서명이 아닌 증명만 지원. CRD 소스상 signatureFormat은 authority 항목의 필드다(최상위에 두면 strict decoding error로 거부, 실측). 실측: policy-controller 0.13.1에서 actions/attest 출처 증명은 통과했고, cosign sign 번들 서명만 요구하는 정책은 'bundle support for image signatures is not yet implemented'로 거부됐다. 비공개 저장소 증명은 GitHub Sigstore 신뢰 루트가 필요하다. 모두 사전 환경에서 통과·거부 사례로 시험한다.")

add(content("실습 C · 11:21–11:30", "통과 · 경고 후 통과 · 거부",
    table(["상황", "판정", "근거"], [
        ["기대 신원으로 서명·증명된 digest", "통과", "두 검증 모두 통과"],
        ["같은 워크플로, <code>hotfix-1127</code> 브랜치에서 서명", "배포 작업에서 거부", "참조가 <code>refs/heads/main</code>과 다름"],
        ["<code>attacker-org</code>의 같은 이름 워크플로", "거부", "서명은 유효해도 신원이 다름"],
        ["서명 없는 <code>bbbb…</code>를 <code>kubectl</code>로, <code>mode: warn</code>", "경고 후 통과", "거부로 바꾸지 않으면 여기 머묾"],
        ["같은 상황, <code>mode</code> 줄 삭제", "거부", "기본값 enforce · Deployment 단계"],
        ["opt-in 레이블 없는 네임스페이스", "통과", "검사하지 않음"],
        ["정책 glob과 맞지 않는 공개 이미지", "거부", "<code>no-match-policy</code> 미설정"],
    ], "tight"), "red"),
    "먼저 판정·근거 열을 가린 채로 8분간 적게 한 뒤 공개한다. 3번 행은 '서명이 있다'만 확인했다면 통과했을 행이다. 4번은 레이블을 붙이고도 거부로 바꾸지 않으면 머무는 상태이고, 6주차 W6-001의 상황은 레이블조차 없던 6번 행에 해당한다. 6번은 적용 범위 목록을 카드에 적어야 하는 이유, 7번은 도입 초기에 warn으로 두고 사이드카·시스템 이미지를 먼저 정리해야 하는 이유다.")

add(figure("블록 4 · 11:30–11:35", "파이프라인 자격 증명", img("04_pipeline_credential_hardening.png", "파이프라인 자격 증명 현재와 목표")),
    "장기 키는 러너 밖에서도 쓸 수 있다. OIDC는 실행마다 짧은 토큰을 받고, id-token: write는 토큰 요청 권한일 뿐 리소스 쓰기 권한이 아니다. IAM은 GitHub OIDC를 신뢰하는 역할에 token.actions.githubusercontent.com:sub 조건이 없거나 와일드카드뿐이면 정책 저장을 거부한다. AWS 문서는 환경을 쓰면 환경 보호 규칙과 배포 브랜치 제한을 함께 걸라고 권한다.")

add(figure("블록 4 · OIDC 시퀀스", "GitHub Actions가 AWS 역할을 받는 과정", img("10_oidc_to_aws_sequence.png", "OIDC로 AWS 역할을 받는 시퀀스")),
    "작업이 GitHub에서 서명된 ID 토큰을 받고, STS가 JWKS로 서명을 확인한 뒤 신뢰 정책의 aud·sub와 비교해 맞을 때만 임시 자격 증명을 준다. 블록 2의 drift에서 우리가 한 '파이프라인 밖 푸시'를 남이 하려면 레지스트리 쓰기 자격 증명이 필요하다. 장기 키는 러너 밖에서도 쓸 수 있지만 OIDC 토큰은 sub 조건을 만족하는 작업에서만 나온다. 두 기록(AssumeRoleWithWebIdentity, BatchGetImage)은 5주차 CloudTrail 수집 경로에서 찾는다.")

add(figure("블록 4 · 실제 AWS 실측", "정상 1개 + 막혀야 할 시나리오 5개", img("11_aws_ecr_oidc_scenarios.png", "실제 AWS ECR·OIDC 시나리오")),
    "실행 48813650121(2026-12-11). 각 실패 시나리오 작업은 기대한 오류 문구가 났을 때만 성공한다. N1 거부는 CloudTrail AccessDenied로 남고 사용자 이름에 시도한 sub가 찍힌다(재시도로 10건). 시험 저장소는 변경 불가 sub(repo:Twodragon0@<owner_id>/cs9-supply-chain-lab@<repo_id>:…)라 예전 형식 역할(N5)도 거부됐다. 같은 nginx를 Trivy는 C1·H70, Inspector는 C22·H101. 빌드 이미지는 Inspector C1·H4였지만 fixable_only라 통과. 서명·증명은 sigstore bundle v0.3 아티팩트로 ECR에 저장.")

add(content("블록 4 · 신뢰 정책과 날짜에 민감한 변경", "sub를 좁히고, 형식을 확인합니다",
    '<div class="grid cols2 wide-left">' + code('''"Condition": {
  "StringEquals": {
    "token.actions.githubusercontent.com:aud":
      "sts.amazonaws.com",
    "token.actions.githubusercontent.com:sub":
      "repo:learning-org/settlement-worker:environment:prod"
  }
}''').replace('<pre class="code">', '<pre class="code" style="font-size:17px;padding:22px 26px">')
    + cards([
        ("변경 불가 sub", "2026-07-15 이후 만든 저장소는 <code>repo:OWNER@ID/REPO@ID:…</code> 형식. GHES 제외", "red"),
        ("액션 고정", "태그는 옮겨질 수 있음. 전체 SHA, 최근 문서는 lockfile 권장", "teal"),
    ], cols=1) + '</div><p class="note">예시 값 · 계정 ID 123456789012 · 환경 필수 검토자 최대 6명 중 1명 승인, Prevent self-review · Free·Pro·Team은 공개 저장소에서만</p>', "teal"),
    "OIDC 참조 문서: 2026-07-15 이후 만든 저장소(그 뒤 이름 변경·이전, 옵트인 포함)는 소유자·저장소 ID가 들어간 변경 불가 sub 형식을 쓴다. 신뢰 정책을 저장소 형식에 맞춘다. GITHUB_TOKEN은 맨 위 permissions: {}로 시작하고 작업별로 필요한 권한만 켠다. 하나라도 적으면 나머지는 none. 워크플로 의존성 lockfile(.github/workflows/actions.lock, gh actions-lock)은 간접 의존성까지 커밋과 원본 저장소 신원을 기록한다. 최근 생긴 방식이니 도입 전에 문서를 다시 확인한다. Scorecard의 Token-Permissions, Pinned-Dependencies, Dangerous-Workflow, Branch-Protection 검사를 소개한다.")

# ---------------------------------------------------------------- block 5 (11:40-12:00)
add(content("블록 5 · 11:40–12:00 · 수업용 가상 환경", "learning-org의 두 저장소",
    table(["자산 별칭", "현 상태"], [
        ["learning-org", "GitHub 조직(공개 저장소로 가정), 기본 토큰 권한 permissive, 규칙 집합 없음"],
        ["orders-api", "액션 SHA 고정, <code>permissions: {}</code>, OIDC, 중단 단계, 서명·출처 증명, <code>prod</code> 검토자 2명"],
        ["settlement-worker", "<code>@v4</code>·<code>@master</code>, 권한 설정 없음, IAM 사용자 액세스 키, 스캔만, <code>:latest</code> 후 <code>kubectl</code>"],
        ["ECR settlement-worker", "태그 변경 가능(MUTABLE)"],
        ["learning-eks", "policy-controller, orders만 opt-in, <code>ClusterImagePolicy</code> <code>mode: warn</code>"],
    ], "tight") + '<p class="note">모든 이름·ID·로그는 모의 값 · 계정과 클러스터는 5·6주차의 learning-prod, learning-eks</p>', "orange"),
    "실습 D의 무대다. settlement-worker는 블록 2에서 우리가 재현한 상태(스캔만 하고 멈추지 않음, 태그로 배포)에 장기 키까지 있다. 다음 슬라이드의 E1–E8을 이 표와 함께 읽는다.")

add(content("실습 D · 11:40–11:51", "정규화한 가상 기록 E1–E8 (KST)",
    table(["ID", "시각", "출처", "행동", "결과와 근거"], [
        ["E1", "02:41:00", "서드파티 공지", "태그 이동", "<code>notify-action</code> <code>v4</code> → <code>9f1e…</code>, 계정 침해 조사 중"],
        ["E2", "03:10:12", "Actions #88", "실행", "<code>@v4</code>가 <code>9f1e…</code>로 해석, 장기 키 설정 뒤 실행"],
        ["E3", "03:12:40", "Inspector", "임계값", "Critical 1, <code>exceeded=1</code>, 작업 success"],
        ["E4", "03:13:05", "CloudTrail", "<code>PutImage</code>", "<code>:latest</code> → <code>cccc…</code>, <code>ci-deployer</code>, 러너"],
        ["E5", "03:58:30", "CloudTrail", "<code>PutImage</code>", "<code>:latest</code> → <code>bbbb…</code>, <code>ci-deployer</code>, <code>203.0.113.77</code>, 실행 없음"],
        ["E6", "04:02:10", "EKS 감사 로그", "재시작", "새 파드 <code>imageID</code> <code>bbbb…</code>, opt-in 없음"],
        ["E7", "09:30:00", "릴리스·재스캔", "대조", "<code>aaaa…</code> 승인 이력, 재스캔 0건, 모두 서명 없음"],
        ["E8", "09:41:00", "운영 채널", "제안", "“Inspector 빼고 키만 새로 발급해서 aaaa로”"],
    ], "tight"), "orange"),
    "제품별 원본 필드와 다를 수 있는 연습용 정규화 기록이다. 203.0.113.77은 문서용 예약 주소, notify-action은 가상 액션이다. 다섯 질문: E1·E2 연결 값과 그 액션이 닿을 수 있었던 것, E3이 성공한 이유, E4와 E5의 차이와 지금 할 일(E1–E2가 원인이라 단정할 수 있는가), 복구 digest와 쓰면 안 되는 digest, E8에 대한 답.")

add(content("실습 D · 예시 답안", "가설과 확인된 사실을 나눠 적습니다",
    table(["질문", "예시 답안"], [
        ["E1·E2", "해석된 커밋 <code>9f1e…</code>로 연결. 그 코드는 같은 작업의 AWS 자격 증명과 소스에 닿을 수 있었다. SHA 고정이면 반영 안 됨"],
        ["E3", "fail open. <code>!= '0'</code>이면 <code>exit 1</code> 추가, 시험용 취약 이미지로 멈춤 확인"],
        ["E4·E5", "같은 장기 키를 러너 밖에서 사용 → 유출 신호. 키 비활성화 · 전체 사용 기록 조회 · 태그 변경 불가 · OIDC. E1–E2는 유력한 가설일 뿐"],
        ["복구", "<code>aaaa…</code>(승인 이력 · 재스캔 통과). <code>bbbb…</code> 출처 불명, <code>cccc…</code> Critical"],
        ["E8", "아니요. 단계 삭제는 통제 제거. 키 비활성화 → OIDC → 중단 단계 → <code>aaaa…</code> digest 배포 → 서명된 새 digest"],
    ], "tight"), "orange"),
    "OIDC였다면 러너 밖에서 쓸 장기 키 자체가 없고, sub 조건을 만족하는 워크플로 토큰 없이는 역할을 맡을 수 없다. aaaa…는 서명이 없으므로 '우리 파이프라인이 만들었다'는 증명은 릴리스 기록뿐이다. 수정된 파이프라인으로 같은 소스 커밋을 다시 빌드·서명하는 것이 다음 단계다. 급한 배포는 예외 기록(범위·사유·승인자·만료)으로 처리한다.")

add(figure("블록 5 · 11:51–11:55", "중단 · 예외 · 롤백 판정", img("05_failstop_exception_rollback.png", "중단·예외·롤백 판정 흐름")),
    "위에서부터 차례로 묻는다: 검사기 오류인가(중단), 예외 불가 항목인가(중단), 임계값을 넘었나(아니면 승인 단계로), 유효한 예외 기록이 있나(있으면 통과·만료일 재점검, 없으면 중단·예외 요청). 롤백은 '어제 버전'이 아니라 세 조건을 만족하는 확인된 정상 digest이고, 같은 검증 게이트를 거친다.")

add(content("블록 5 · 예외는 기한이 있는 기록", "기한이 지나면 파이프라인이 다시 멈춥니다",
    '<div class="grid cols2 wide-left">' + code('''# 예외 기록 예시 (수업용 가상 값)
id: WV-2026-031
finding: EXAMPLE-0001
scope:
  repository: learning-org/settlement-worker
  digest: sha256:cccc…
severity: High
compensating_control: 외부 노출 경로 차단
owner: settlement-lead
approver: security-lead
expires: "2026-12-26"

# .inspector-ignore
EXAMPLE-0001  # SNOOZE:2026-12-26 WV-2026-031''').replace('<pre class="code">', '<pre class="code" style="font-size:16px;padding:20px 24px">')
    + cards([
        ("예외 불가", "비밀 값 · 악성 패키지 · 서명/증명 실패", "red"),
        ("승인", "요청자 ≠ 승인자 · prod 검토자가 게이트 결과 확인", "teal"),
    ], cols=1) + '</div>', "purple"),
    "Inspector 액션의 .inspector-ignore에 SNOOZE:YYYY-MM-DD를 적으면 그 날짜(UTC, 당일 포함)까지만 무시하고 다음 날부터 다시 임계값에 포함하며 경고를 남긴다. 사유·승인자 같은 기록 자체는 별도 파일이나 티켓에 두고 무시 목록에는 기록 ID를 주석으로 단다. 악성 패키지 검사(fail_on_malicious_packages)는 무시 목록으로 건너뛸 수 없다.")

add(figure("블록 5 · 런북", "의존성 침해 공지 후 15분", img("06_dependency_compromise_15min_runbook.png", "의존성 침해 공지 후 15분 런북")),
    "강의용 가정. 보안 당번 0–5분: 공지 출처·영향 버전, digest별 SBOM 검색, 배포 기록 대조. 플랫폼 담당 5–10분: 새 배포 보류, 영향 버전 차단 목록, 설치한 워크플로 실행의 시크릿·역할·토큰 권한 기록. 10–15분: 복구 경로 선택과 증거 보존. 뉴스 연결: 2026-11-27(KST) tech 블로그 다이제스트가 인용한 The Hacker News 기사(2026-11-26)에 따르면 SafeDep은 PolinRider의 Python 로더가 작은 utils 패키지나 conftest.py에 숨어 있고 260개 계정의 공개 저장소 375곳에서 확인했으며 PyPI·npm 배포 증거는 없다고 밝혔다. Apiiro는 최소 7,609개 저장소(2,330개 계정)로 추정했다. 공격자 계정이 연 PR 브랜치에서 페이로드가 30~40분 머문 뒤 force-push로 지워져 최종 diff가 깨끗해 보였다는 메인테이너 증언도 있다. 보호 브랜치의 force push 차단만으로는 막을 수 없으므로 가장 최근 푸시에 대한 승인 요구, 커밋 SHA가 기록된 출처 증명, PR 검사에 시크릿을 주지 않는 분리를 함께 답으로 든다. 보도 내용까지만 사실로 말하고, 다이제스트의 해설은 기사 내용과 구분한다.")

add(content("실습 E · 11:55–11:58", "W7-001 카드 예시 (연결 과제 W6-001)",
    table(["필드", "예시"], [
        ["대상", "learning-org/settlement-worker, <code>release.yml</code>, ECR settlement-worker"],
        ["검사", "비밀 값·악성 패키지·수정본 있는 Critical/High 1건 이상 중단, 오류 시 중단, 실패 시험 증적"],
        ["서명·검증", "검사 후 keyless 서명 + 출처 증명, 배포 작업 검증 + <code>ClusterImagePolicy</code> warn 2주 후 거부"],
        ["자격 증명", "OIDC build·deploy 역할, deploy <code>sub</code>는 <code>environment:prod</code>, SHA 고정, force push 차단, 키 폐기"],
        ["예외", "WV 기록 + SNOOZE, Critical 7일 · High 30일, 예외 불가 항목 명시"],
        ["롤백", "<code>sha256:aaaa…</code>, 서명된 새 digest가 생기면 교체, 같은 게이트로 배포"],
    ], "tight") + '<p class="note">담당: 정산 리드 범위 승인 · 플랫폼 담당 파이프라인 변경 · 보안 리드 예외 승인 · 다음 수업 전 재점검</p>', "purple"),
    "학습자는 빈 카드(10개 필드)를 작성하고 짝에게 검토받는다. 짝이 기준표만 보고 'High 2건, 수정본 있음, 예외 기록 없음'인 빌드를 멈출지 통과시킬지 같은 답을 내면 통과다.")

add(content("마무리 · 11:58–12:00", "세 가지 질문과 과제",
    '<div class="grid cols2">'
    + cards([
        ("질문", "① 스캐너가 Critical을 찾았는데 배포가 진행됐다면 어디를 먼저 보는가?<br>② 서명 검증에서 ‘누가’를 지정하지 않으면 무엇이 통과하는가?<br>③ 검사 단계를 지우자는 제안에 무엇을 대신 내놓는가?", "blue"),
    ], cols=1)
    + table(["평가 항목", "배점", "충족 기준"], [
        ["로컬 실습 기록", "20", "종료 코드 4종, digest·SBOM, imageID 비교"],
        ["검사와 중단 조건", "20", "숫자 기준, 오류 시 중단, 실패 시험"],
        ["서명과 검증", "20", "신원 지정, 두 검증 위치, warn→거부"],
        ["파이프라인 자격 증명", "20", "OIDC sub, 최소 권한, 고정, 환경"],
        ["승인·예외·롤백", "20", "만료 있는 예외, 정상 digest, 15분"],
    ], "tight")
    + '</div><p class="note">제출: 로컬 실습 기록 · 파이프라인 도식 · 검증 판단표 · 승인·예외·롤백 기준표 · W7-001 카드 / 모의 자료면 \'모의 분석\' 표기 · 조직·저장소·역할 ARN은 별칭으로</p>', "blue"),
    "다음 수업 전까지 다섯 가지를 제출한다. 실제 자료를 썼다면 계정 ID·조직·저장소 이름·역할 ARN·러너와 사내 주소를 마스킹하되 이벤트 간 연결에 필요한 별칭은 유지한다. 예외 만료 후 파이프라인이 다시 멈추는지, 롤백도 같은 게이트를 거치는지 확인하는 기준을 넣었는지 본다.")

add('''<div class="kicker light">다음 시간 · 마지막 주</div>
<h1 class="hero">1~7주차 산출물을<br>하나의 설계서로</h1>
<p class="lead light">보안 운영 자동화와 통합 설계 · 탐지부터 복구까지 탁상 훈련 · 자동 대응과 사람 판단의 경계</p>
<p class="lead light" style="margin-top:28px">오늘의 체크: 결과가 나쁘면 실제로 멈추는가 · ‘누가’ 서명했는지 확인하는가 · 예외에 만료일이 있는가</p>
<p class="meta">twodragon.tistory.com · Q&amp;A · 수고하셨습니다</p>''',
    "체크 세 줄을 읽고 Q&A로 넘어간다. 이전 기수 8기 8주차 글(티스토리 709)도 CI/CD 도구 비교와 코드·이미지 스캔 참고 자료로 안내한다. 다음 주 주제는 8기 9주차(티스토리 710)의 DevSecOps 통합과 보안 자동화를 이어받는다.",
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
            "<title>클라우드 시큐리티 9기 7주차 강의 슬라이드</title>"
            f"<style>{CSS}</style></head><body><div id=\"deck\">{''.join(parts)}</div><script>{JS}</script></body></html>")


def print_pdf() -> None:
    """Print the deck to PDF with headless Chrome (one 1600x900 page per slide)."""
    if not Path(CHROME).exists():
        print("Chrome not found; skipped PDF. Print week7_slides.html manually.")
        return
    subprocess.run([CHROME, "--headless=new", "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    OUT.resolve().as_uri()], check=True, capture_output=True)
    print(f"Wrote {PDF.relative_to(HERE.parents[2])} ({PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parents[2])} with {len(SLIDES)} slides ({OUT.stat().st_size // 1024} KB)")
    print_pdf()
