"""Build the week-seven diagrams (pipeline gates, signing and verification, exception and rollback) as SVG, PNG and draw.io.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-07/scripts/build_diagrams.py

Every text item records the width of the box it must fit in; the build fails if an
estimated text width overflows, so clipped labels are caught before the PNG review.
"""

from __future__ import annotations

import html
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1600, 900
INK = "#152A44"
MUTED = "#506782"
BLUE = "#2563EB"
TEAL = "#098C83"
ORANGE = "#C87512"
PURPLE = "#7046B5"
RED = "#B54444"
BG = "#F4F7FB"
WARN_FILL, WARN_LINE, WARN_INK = "#FFF4DF", "#E8CFA1", "#754E10"
# Validated with the dataviz palette checker (light surface #ffffff): all checks pass.
AUTO, MANUAL = "#2a78d6", "#eb6834"
# DevOps 8단계 색 띠: 단계마다 고정색을 쓰고 모든 도식 위쪽에 같은 띠를 반복해 '지금 어느 단계인가'를 보이게 한다.
STAGES = ["계획", "개발", "빌드", "테스트", "릴리스", "배포", "운영", "모니터링"]
STAGE_FILL = ["#4E7A80", "#2F9BB3", "#17A673", "#8DB33A", "#E9B52E", "#EE8434", "#E0637A", "#C8283E"]
STAGE_INK = ["#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#3B2A00", "#FFFFFF", "#FFFFFF", "#FFFFFF"]
GROUPS = [("Dev", "개발", 0, 1), ("CI", "빌드 · 테스트 자동화", 2, 3), ("CD", "배포 자동화", 4, 5), ("Ops", "운영 · 관측", 6, 7)]
FONT = "Apple SD Gothic Neo, Noto Sans CJK KR, Arial, sans-serif"


def text_width(value: str, size: float) -> float:
    """Rough rendered width: Hangul/CJK ~1em, Latin/digits ~0.58em, spaces and dots narrower."""
    width = 0.0
    for ch in str(value):
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 1.0
        elif ch in " .,:;·|'()[]/-":
            width += 0.34
        elif ch.isupper():
            width += 0.66
        else:
            width += 0.56
    return width * size


@dataclass
class Item:
    kind: str
    data: tuple


class Scene:
    def __init__(self, number: str, title: str, subtitle: str, takeaway: str, width=WIDTH, height=HEIGHT,
                 stages=None):
        """stages: indices of DevOps stages this figure covers. When given, a 40px stage band is drawn under
        the header and all later content is shifted down by 40px (canvas grows to 940px)."""
        if stages is not None:
            height += 40
        self.dy = 0
        self.number = number
        self.title = title
        self.width = width
        self.height = height
        self.items: list[Item] = []
        self.overflows: list[str] = []
        self.box(0, 0, width, height, BG, BG, 0, 0)
        self.box(0, 0, width, 142, INK, INK, 0, 0)
        self.box(53, 38, 72, 68, "#315174", "#315174", 18, 0)
        self.text(89, 84, number, 27, "#FFFFFF", 800, "middle")
        self.text(150, 70, title, 36, "#FFFFFF", 800, limit=width - 200)
        self.text(152, 112, subtitle, 19, "#D3DFEA", 500, limit=width - 200)
        self.box(53, height - 73, width - 106, 51, "#E7EFF9", "#E7EFF9", 12, 0)
        self.text(75, height - 40, "핵심", 18, BLUE, 800)
        self.text(148, height - 40, takeaway, 19, INK, 600, limit=width - 230)
        if stages is not None:
            stage_band(self, 60, 152, 1480, 30, set(stages), size=15)
            self.dy = 40

    def box(self, x, y, w, h, fill="#FFFFFF", stroke="#D8E3F0", radius=16, sw=2):
        self.items.append(Item("box", (x, y + self.dy, w, h, fill, stroke, radius, sw)))

    def chevron(self, x, y, w, h, fill, first=False, notch=14):
        """Arrow-shaped stage segment (flat left edge for the first one)."""
        y += self.dy
        pts = [(x, y), (x + w - notch, y), (x + w, y + h / 2), (x + w - notch, y + h), (x, y + h)]
        if not first:
            pts.append((x + notch, y + h / 2))
        self.items.append(Item("poly", (tuple(pts), fill)))

    def text(self, x, y, value, size=20, color=INK, weight=500, anchor="start", limit=None):
        if limit is not None and text_width(value, size) > limit:
            self.overflows.append(f"{self.number}: '{value}' ~{text_width(value, size):.0f}px > {limit}px")
        self.items.append(Item("text", (x, y + self.dy, value, size, color, weight, anchor)))

    def line(self, points, color=BLUE, width=3, dashed=False, arrow=False):
        self.items.append(Item("line", (tuple((px, py + self.dy) for px, py in points), color, width, dashed, arrow)))

    def card(self, x, y, w, h, title, lines, accent=BLUE, fill="#FFFFFF", size=19, step=44):
        self.box(x, y, w, h, fill, "#D7E2EF", 18, 2)
        self.box(x, y, 8, h, accent, accent, 3, 0)
        self.text(x + 27, y + 43, title, 25, INK, 800, limit=w - 40)
        for i, value in enumerate(lines):
            self.text(x + 28, y + 88 + i * step, value, size, MUTED, 500, limit=w - 44)

    def chip(self, x, y, value, color=ORANGE, size=18, fill="#FFFFFF"):
        w = text_width(value, size) + 30
        self.box(x, y, w, 38, fill, color, 19, 2)
        self.text(x + w / 2, y + 26, value, size, color, 700, "middle")
        return x + w

    def warn(self, x, y, w, h, value, size=20):
        self.box(x, y, w, h, WARN_FILL, WARN_LINE, 12, 1)
        self.text(x + w / 2, y + h / 2 + size * 0.36, value, size, WARN_INK, 700, "middle", limit=w - 40)


def stage_band(s: Scene, x, y, w, h, active=None, size=16):
    """The 8-stage DevOps band. Active stages keep their colour; the rest are greyed out."""
    step = w / 8
    for i, name in enumerate(STAGES):
        on = active is None or i in active
        fill = STAGE_FILL[i] if on else "#DCE3EC"
        ink = STAGE_INK[i] if on else "#8A9AB0"
        s.chevron(x + i * step, y, step + 10 if i < 7 else step - 4, h, fill, first=(i == 0))
        s.text(x + i * step + step / 2 + 6, y + h / 2 + size * 0.36, name, size, ink, 800 if on else 600, "middle",
               limit=step - 24)


def progression() -> Scene:
    s = Scene("01", "1~7주차 흐름: 지난 자료가 이번 실습에 쓰이는 자리",
              "네트워크 경계 → 아키텍처 → 운영표 → 개선 과제 → 계정·로그 → 컨테이너 런타임 → 파이프라인",
              "6주차 W6-001의 승인 digest를, 7주차에는 파이프라인이 서명하고 배포 전에 검증합니다.")
    weeks = [
        ("1주차", ["네트워크와", "신뢰 경계"], ["저장소·러너·", "레지스트리 경계"], "티스토리 712", BLUE),
        ("2주차", ["AWS", "아키텍처"], ["ECR·EKS 계정", "AWS 진입 경로"], "티스토리 713", TEAL),
        ("3주차", ["보안·FinOps", "운영표"], ["스캔·러너 비용", "예외 승인자"], "티스토리 714", ORANGE),
        ("4주차", ["개선 과제와", "증적"], ["검사 실패를", "기한 있는 과제로"], "티스토리 715", PURPLE),
        ("5주차", ["계정·로그", "기준"], ["CloudTrail에서", "역할·PutImage 조회"], "티스토리 716", RED),
        ("6주차", ["컨테이너", "런타임 보안"], ["W6-001 승인", "digest · 검증 위치"], "티스토리 717", RED),
        ("7주차", ["파이프라인과", "공급망 무결성"], ["W7-001 검사·", "서명·검증·중단"], "이번 글", RED),
    ]
    for i, (title, topic, use, ref, color) in enumerate(weeks):
        x0 = 60 + i * 213
        fill = "#FFFFFF" if i < 6 else "#FDF3F3"
        s.card(x0, 176, 196, 470, title, topic, color, fill=fill, size=19, step=34)
        s.box(x0 + 14, 330, 168, 2, "#D7E2EF", "#D7E2EF", 0, 0)
        s.text(x0 + 22, 376, "이번 주에 쓰는 것", 16, color, 800, limit=160)
        for k, value in enumerate(use):
            s.text(x0 + 22, 420 + k * 34, value, 16, INK, 600, limit=160)
        s.chip(x0 + 22, 576, ref, color, 15)
        if i < 6:
            s.line([(x0 + 198, 411), (x0 + 210, 411)], INK, 3, False, True)
    s.warn(60, 680, 1480, 110, "질문: 승인하지 않은 bbbb… digest는 어떤 경로로 클러스터까지 왔고, 어디서 멈췄어야 할까?", 23)
    return s


def pipeline_gates() -> Scene:
    s = Scene("02", "파이프라인 단계와 중단 게이트",
              "단계마다 하는 일과, 그 단계에서 배포를 멈추는 조건을 함께 적습니다",
              "검사가 돌았다는 기록이 아니라, 결과가 나쁘면 멈췄다는 기록이 증거입니다.", stages=[1, 2, 3, 4, 5])
    stages = [
        ("1 PR · 리뷰", STAGE_FILL[1], ["PR 필수 · force push 차단", "PR 검사에는 시크릿 없음"], "필수 검사 실패"),
        ("2 빌드", STAGE_FILL[2], ["액션 전체 SHA · permissions {}", "OIDC build 역할로 푸시"], "미고정 액션 · 권한 과다"),
        ("3 검사", STAGE_FILL[3], ["SAST · 비밀 값 · SBOM", "빌드한 digest를 스캔"], "임계값 초과 · 결과 없음"),
        ("4 서명 · 증명", STAGE_FILL[4], ["통과한 digest에만 서명", "SLSA 출처 증명 생성"], "서명 · 증명 생성 실패"),
        ("5 승인", STAGE_FILL[5], ["prod 환경 검토자 승인", "self-review 금지 · 예외 기한"], "거절 · 만료된 예외"),
        ("6 배포 전 검증", STAGE_FILL[5], ["cosign verify 신원 지정", "gh attestation verify"], "신원 · 발급자 불일치"),
        ("7 배포", STAGE_FILL[5], ["OIDC deploy 역할", "digest로 배포"], "롤아웃 실패 → 롤백"),
        ("8 클러스터 입구", STAGE_FILL[5], ["ClusterImagePolicy", "warn → 거부 전환"], "증명 없음 · 정책 미일치"),
    ]
    for i, (title, color, lines, gate) in enumerate(stages):
        row, col = divmod(i, 4)
        x0 = 60 + col * 375
        y0 = 166 + row * 318
        s.box(x0, y0, 340, 270, "#FFFFFF", "#D7E2EF", 18, 2)
        s.box(x0, y0, 8, 270, color, color, 3, 0)
        s.text(x0 + 26, y0 + 44, title, 24, INK, 800, limit=300)
        for k, value in enumerate(lines):
            s.text(x0 + 28, y0 + 92 + k * 38, value, 17, MUTED, 600, limit=296)
        s.box(x0 + 22, y0 + 176, 298, 72, "#FBEAEA", "#E7B9B9", 12, 1)
        s.text(x0 + 40, y0 + 205, "중단", 15, RED, 800)
        s.text(x0 + 40, y0 + 234, gate, 17, INK, 700, limit=266)
        if col < 3:
            s.line([(x0 + 344, y0 + 135), (x0 + 371, y0 + 135)], INK, 3, False, True)
    s.line([(1355, 438), (1355, 461), (230, 461), (230, 480)], INK, 3, False, True)
    s.text(800, 808, "빌드 역할과 배포 역할을 나누고, 배포 역할의 OIDC sub는 environment:prod로 제한합니다 (8절)",
           17, MUTED, 600, "middle", limit=1460)
    return s


def decision_flow() -> Scene:
    s = Scene("05", "중단 · 예외 · 롤백 판정",
              "게이트 결과를 받으면 위에서부터 차례로 묻습니다 (수업용 예시 기준)",
              "예외는 기한이 있는 기록이고, 롤백도 같은 검증 게이트를 거칩니다.", stages=[3, 4])
    qs = [
        ("① 검사기 오류 · 결과 없음?", "예", "중단 (fail closed)", RED),
        ("② 예외 불가 항목?", "예", "중단 · 원인 제거 후 재빌드", RED),
        ("③ 임계값 초과?", "아니오", "승인 단계로", TEAL),
        ("④ 유효한 예외 기록?", "예", "통과 · 만료일 재점검", ORANGE),
    ]
    subs = ["시간 초과 · 결과 파일 누락 · 출력 값 이상", "비밀 값 · 악성 패키지 · 서명/증명 실패",
            "수정본 있는 Critical/High 1건 이상", "범위 · 승인자(≠요청자) · 만료 전"]
    for i, (q, label, outcome, color) in enumerate(qs):
        y = 164 + i * 142
        s.box(60, y, 520, 108, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(60, y, 8, 108, BLUE, BLUE, 3, 0)
        s.text(86, y + 44, q, 21, INK, 800, limit=470)
        s.text(88, y + 80, subs[i], 16, MUTED, 600, limit=470)
        s.line([(584, y + 54), (656, y + 54)], color, 3, False, True)
        s.text(616, y + 40, label, 15, color, 800, "middle")
        fill = {RED: "#FBEAEA", TEAL: "#E6F4F2", ORANGE: "#FFF4DF"}[color]
        s.box(660, y + 18, 290, 72, fill, color, 12, 2)
        s.text(805, y + 62, outcome, 18, color, 800, "middle", limit=262)
        if i < 3:
            s.line([(320, y + 110), (320, y + 138)], INK, 3, False, True)
            s.text(336, y + 130, "예" if i == 2 else "아니오", 15, INK, 800)
    s.line([(320, 698), (320, 726)], INK, 3, False, True)
    s.text(336, 718, "아니오", 15, INK, 800)
    s.box(60, 730, 890, 66, "#FBEAEA", RED, 12, 2)
    s.text(505, 772, "중단 → 예외 요청: Critical 최대 7일 · High 최대 30일", 19, RED, 800, "middle", limit=840)

    s.box(990, 164, 550, 632, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(990, 164, 8, 632, TEAL, TEAL, 3, 0)
    s.text(1016, 208, "롤백: 확인된 정상 digest", 23, INK, 800, limit=500)
    s.text(1018, 242, "‘어제 버전’이 아니라 세 조건을 모두 만족하는 digest", 16, MUTED, 600, limit=500)
    for k, value in enumerate(["운영에 배포된 이력이 있다", "지금 다시 서명 · 출처 검증을 통과한다",
                               "현재 취약점 데이터로 중단 조건에 안 걸린다"]):
        y = 270 + k * 76
        s.box(1014, y, 502, 60, "#F6F9FD", "#D5E2EF", 10, 1)
        s.box(1030, y + 20, 20, 20, "#FFFFFF", TEAL, 4, 2)
        s.text(1064, y + 37, value, 17, INK, 700, limit=440)
    s.box(1014, 512, 502, 72, "#E6F4F2", TEAL, 12, 2)
    s.text(1265, 556, "같은 검증 게이트를 거쳐 배포", 19, TEAL, 800, "middle", limit=470)
    s.box(1014, 604, 502, 168, WARN_FILL, WARN_LINE, 12, 1)
    s.text(1034, 642, "정상 digest도 침해 의존성을 담고 있다면", 17, WARN_INK, 800, limit=462)
    s.text(1034, 682, "롤백하지 않습니다", 17, WARN_INK, 700, limit=462)
    s.text(1034, 718, "수정본 빌드(roll forward)", 17, WARN_INK, 700, limit=462)
    s.text(1034, 754, "또는 서비스 리드가 기능 중단 결정", 17, WARN_INK, 700, limit=462)
    return s


def credential_map() -> Scene:
    s = Scene("04", "파이프라인 자격 증명: 오래 사는 키 대신 짧은 토큰",
              "수업용 가상 저장소 settlement-worker의 현재 상태와 목표",
              "장기 키는 러너 밖에서도 쓸 수 있습니다. OIDC와 sub 조건이 있어야 파이프라인을 우회한 푸시를 막습니다.", stages=[2, 5])
    s.text(320, 196, "지금 (가상)", 22, RED, 800, "middle")
    s.text(1170, 196, "목표", 22, TEAL, 800, "middle")
    rows = [
        ("AWS 접근", "저장소 시크릿의 IAM 사용자 액세스 키", "OIDC 역할 · sub 조건 · 키 삭제"),
        ("토큰 권한", "permissions 없음 → 조직 기본값 상속", "permissions: {} + 작업별 최소 권한"),
        ("액션 참조", "@v4 · @master (태그는 옮겨질 수 있음)", "전체 커밋 SHA 또는 lockfile"),
        ("운영 배포", "build 작업에서 바로 kubectl", "prod 환경 · 검토자 · self-review 금지"),
        ("브랜치", "force push 허용 · PR 선택", "규칙 집합: force push 차단 · PR 필수"),
    ]
    for i, (name, before, after) in enumerate(rows):
        y = 216 + i * 82
        s.box(60, y, 540, 66, "#FBEAEA", "#E7B9B9", 12, 1)
        s.text(80, y + 41, before, 17, INK, 600, limit=500)
        s.box(650, y + 8, 200, 50, "#FFFFFF", "#D7E2EF", 25, 2)
        s.text(750, y + 40, name, 18, INK, 800, "middle", limit=180)
        s.line([(604, y + 33), (646, y + 33)], MUTED, 2, False, False)
        s.line([(854, y + 33), (896, y + 33)], INK, 3, False, True)
        s.box(900, y, 640, 66, "#E6F4F2", "#A9D6D1", 12, 1)
        s.text(920, y + 41, after, 17, INK, 700, limit=600)
    s.box(60, 640, 1480, 156, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(84, 678, "OIDC 신뢰 사슬 (예시 값)", 20, INK, 800, limit=600)
    chain = [("GitHub OIDC 토큰", "id-token: write", BLUE), ("aud = sts.amazonaws.com", "IAM 신뢰 정책", PURPLE),
             ("sub = repo:…:environment:prod", "와일드카드뿐이면 IAM이 거부", RED),
             ("짧은 세션", "STS 세션 · CloudTrail에 기록", TEAL)]
    for k, (head, body, color) in enumerate(chain):
        x = 84 + k * 365
        s.box(x, 700, 340, 80, "#F6F9FD", color, 12, 2)
        s.text(x + 18, 732, head, 17, color, 800, limit=308)
        s.text(x + 18, 764, body, 15, INK, 600, limit=308)
        if k < 3:
            s.line([(x + 342, 740), (x + 362, 740)], INK, 3, False, True)
    return s


def runbook() -> Scene:
    s = Scene("06", "의존성 침해 공지를 받은 뒤 처음 15분",
              "트리거: settlement-worker가 쓰는 오픈소스 의존성의 악성 버전 공지 (강의용 가정)",
              "SBOM이 digest별로 보관돼 있어야 ‘어디에 들어갔나’에 15분 안에 답할 수 있습니다.", stages=[6, 7])
    lanes = [
        ("보안 당번", "0–5분", BLUE, [("공지 출처 · 영향 버전", "패키지 이름과 버전 범위 확정"),
                                   ("digest별 SBOM 검색", "영향받는 digest 목록"),
                                   ("배포 기록 대조", "지금 운영에서 도는가")]),
        ("플랫폼 담당자", "5–10분", RED, [("새 배포 보류", "prod 환경 배포 멈춤"),
                                      ("영향 버전 차단 목록", "같은 의존성이면 빌드 실패"),
                                      ("설치한 워크플로 실행", "시크릿 · 역할 · 토큰 권한 기록")]),
        ("서비스 담당 · 보안 당번", "10–15분", PURPLE, [("복구 경로 선택", "정상 digest 롤백 / 수정 빌드"),
                                              ("같은 게이트로 배포", "서명 · 출처 검증 통과 후"),
                                              ("증거 보존", "실행 로그 · 증명 · SBOM · 잠금 파일")]),
    ]
    for i, (title, slot, color, items) in enumerate(lanes):
        x0 = 70 + i * 495
        s.card(x0, 172, 460, 410, title, [], color)
        for k, (head, body) in enumerate(items):
            y = 236 + k * 112
            s.box(x0 + 24, y, 412, 96, "#F6F9FD", "#D5E2EF", 10, 1)
            s.text(x0 + 44, y + 38, head, 20, color, 800, limit=372)
            s.text(x0 + 44, y + 74, body, 17, INK, 600, limit=372)
        s.box(x0 + 300, 186, 140, 36, "#F1F6FC", "#D5E2EF", 18, 1)
        s.text(x0 + 370, 211, slot, 17, color, 800, "middle", limit=130)
    s.box(70, 604, 715, 192, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(70, 604, 8, 192, TEAL, TEAL, 3, 0)
    s.text(98, 646, "영향 버전 없는 정상 digest 있음", 23, TEAL, 800, limit=660)
    s.text(98, 690, "검증 게이트를 거쳐 그 digest로 롤백", 19, INK, 600, limit=660)
    s.text(98, 728, "수정 버전으로 새 digest 빌드 · 서명 후 교체", 19, INK, 600, limit=660)
    s.text(98, 770, "게이트를 건너뛰는 롤백은 공격자에게도 열린 길", 17, MUTED, 600, limit=660)
    s.box(815, 604, 715, 192, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(815, 604, 8, 192, RED, RED, 3, 0)
    s.text(843, 646, "15분 뒤: 자격 증명과 런타임", 23, RED, 800, limit=660)
    s.text(843, 690, "닿을 수 있던 비밀 값 교체 · 장기 키 폐기", 19, INK, 600, limit=660)
    s.text(843, 728, "의심 역할 활성 세션 취소 · CloudTrail 조회", 19, INK, 600, limit=660)
    s.text(843, 770, "런타임 침해 의심 시 6주차 런북으로 인계", 17, MUTED, 600, limit=660)
    return s


def badge(s: Scene, x, y, number, color=INK, r=17):
    """Numbered flow marker (drawn, not a ① glyph, so every font renders it)."""
    s.box(x - r, y - r, 2 * r, 2 * r, color, "#FFFFFF", r, 2)
    s.text(x, y + r * 0.42, number, r * 1.15, "#FFFFFF", 800, "middle")


def sequence(s: Scene, actors, messages, top=166, bottom=None, left=60, right=1540, step=None):
    """Draw a sequence diagram.

    actors:   [(key, title, subtitle, color)]
    messages: [(src, dst, label, kind)] where kind is "call" (solid arrow), "reply" (dashed arrow),
              "self" (note on one lifeline), "stop" (red note on one lifeline) or "ok" (teal note).
    Messages are numbered with drawn badges in order.
    """
    bottom = bottom or s.height - 92 - s.dy
    n = len(actors)
    col = (right - left) / n
    xs = {}
    head_h = 74
    for i, (key, title, sub, color) in enumerate(actors):
        cx = left + col * i + col / 2
        xs[key] = cx
        w = col - 22
        s.box(cx - w / 2, top, w, head_h, "#FFFFFF", color, 14, 2)
        s.box(cx - w / 2, top, w, 8, color, color, 4, 0)
        s.text(cx, top + 38, title, 19, INK, 800, "middle", limit=w - 16)
        s.text(cx, top + 62, sub, 14, MUTED, 600, "middle", limit=w - 16)
        s.line([(cx, top + head_h + 2), (cx, bottom)], "#B8C7D9", 2, True, False)
    y0 = top + head_h + 34
    step = step or (bottom - y0 - 10) / max(len(messages), 1)
    for k, (src, dst, label, kind) in enumerate(messages):
        y = y0 + k * step + step * 0.55
        no = str(k + 1)
        if kind in ("self", "stop", "ok"):
            cx = xs[src]
            fill, line, ink = {"self": ("#F1F6FC", "#C9D8EA", INK), "stop": ("#FBEAEA", RED, RED),
                               "ok": ("#E6F4F2", TEAL, TEAL)}[kind]
            w = min(col * 1.9, text_width(label, 15) + 70)
            x0 = min(max(cx - w / 2, left), right - w)
            s.box(x0, y - 18, w, 30, fill, line, 9, 1.5)
            badge(s, x0 + 18, y - 3, no, ink if kind != "self" else MUTED, 11)
            s.text(x0 + 36, y + 2, label, 15, ink, 700, limit=w - 44)
            continue
        x1, x2 = xs[src], xs[dst]
        color = INK if kind == "call" else MUTED
        s.line([(x1, y), (x2 + (-6 if x2 > x1 else 6), y)], color, 2.4, kind == "reply", True)
        lx = min(x1, x2) + 34
        tw = text_width(label, 15)
        if lx + tw > right - 4:          # long label on a right-hand arrow: shift left so it stays inside
            lx = max(left + 4, right - 4 - tw)
        s.box(lx - 6, y - 28, tw + 12, 24, BG, BG, 6, 0)
        badge(s, lx - 18, y - 15, no, BLUE if kind == "call" else MUTED, 11)
        s.text(lx, y - 9, label, 15, INK if kind == "call" else MUTED, 700 if kind == "call" else 600,
               limit=right - left - 8)
    return xs


def overview() -> Scene:
    s = Scene("00", "7주차 한눈에 보기",
              "CI/CD · 공급망 기초 → 내 노트북에서 파이프라인 한 바퀴 → 검사 · 서명 · 검증 · 자격 증명 · 예외",
              "결과물: 로컬 실습 기록, 중단 조건표, 검증 판단표, 승인·예외·롤백 기준표, W7-001 카드.")
    s.box(70, 168, 1460, 112, WARN_FILL, WARN_LINE, 16, 1)
    s.text(800, 214, "이번 주 질문", 22, WARN_INK, 800, "middle")
    s.text(800, 258, "승인하지 않은 이미지는 어떻게 클러스터까지 왔고, 파이프라인 어디서 멈췄어야 할까?", 29, WARN_INK, 800,
           "middle", limit=1400)
    steps = [("CI/CD", "코드가 운영까지 가는 길", INK),
             ("공급망", "남이 만든 코드의 경로", BLUE),
             ("Actions 읽기", "이벤트 · 작업 · 러너", TEAL),
             ("로컬 실습", "빌드 · 검사 · digest", PURPLE),
             ("서명 · 검증", "누가 만들었나", ORANGE),
             ("자격 증명 · 예외", "OIDC · 롤백", RED)]
    for i, (head, body, color) in enumerate(steps):
        x0 = 70 + i * 246
        s.box(x0, 312, 222, 176, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x0, 312, 222, 10, color, color, 4, 0)
        badge(s, x0 + 111, 362, str(i + 1), color, 21)
        s.text(x0 + 111, 424, head, 25, INK, 800, "middle", limit=206)
        s.text(x0 + 111, 464, body, 17, MUTED, 600, "middle", limit=206)
        if i < 5:
            s.line([(x0 + 224, 400), (x0 + 244, 400)], INK, 3, False, True)
    s.text(70 + 111 + 246 * 1.5, 512, "기초와 실습 (블록 1 · 2)", 17, TEAL, 800, "middle", limit=700)
    s.text(70 + 111 + 246 * 4.5, 512, "보안 (블록 3 · 4 · 5)", 17, RED, 800, "middle", limit=700)
    s.box(70, 530, 1460, 276, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 574, "수업이 끝나면 할 수 있는 것", 25, INK, 800)
    goals = [("1", "CI/CD 단계와 공급망 구성 요소를 설명하고, GitHub Actions 워크플로를 읽는다", BLUE),
             ("2", "이미지를 빌드해 검사 게이트로 멈추고, digest로 배포해 태그 바꿔치기를 재현한다", TEAL),
             ("3", "서명 · 출처 증명을 ‘누가 만들었나’까지 검증하고, 검증 위치 두 곳을 정한다", ORANGE),
             ("4", "OIDC로 장기 키를 없애고, 승인 · 예외 · 롤백 기준과 침해 15분 런북을 쓴다", RED)]
    for i, (no, value, color) in enumerate(goals):
        y = 620 + i * 48
        badge(s, 122, y - 9, no, color, 18)
        s.text(156, y, value, 23, INK, 700, limit=1340)
    return s


def devops_loop() -> Scene:
    s = Scene("07", "한눈에 보는 DevSecOps: 8단계 · 보안 질문 · 도구 · 멈추는 자리",
              "위: 단계마다 무엇을 묻고 무엇으로 답하나  ·  아래: 코드가 개발 환경 → CI/CD → 레지스트리 → 클러스터로 가는 길",
              "도구를 붙이는 것으로 끝나지 않습니다. 빨간 ‘멈춤’ 자리마다 숫자로 적은 조건이 있어야 DevSecOps입니다.",
              height=940)
    x0, step = 60, 185
    # group headers (Dev / CI / CD / Ops)
    for name, sub, i1, i2 in GROUPS:
        gx = x0 + i1 * step
        gw = (i2 - i1 + 1) * step - 6
        s.box(gx, 154, gw, 30, "#2E5A8A", "#2E5A8A", 6, 0)
        s.text(gx + gw / 2, 175, f"{name}  {sub}", 16, "#FFFFFF", 800, "middle", limit=gw - 10)
    stage_band(s, x0, 190, step * 8, 34, None, size=17)
    questions = [("무엇을 지킬까", "위협 · 요구사항"), ("코드에 섞였나", "비밀 값 · 리뷰"),
                 ("빌드를 믿을까", "액션 · 권한"), ("취약한가", "SAST · SCA · 이미지"),
                 ("무엇이 들었나", "SBOM · 서명 · 증명"), ("검증했나", "신원 · 정책 · 승인"),
                 ("이상 행동은", "런타임 탐지"), ("누가 했나", "로그 · 알림")]
    tools = [["위협 모델", "보안 요구사항"], ["PR 리뷰", "gitleaks", "규칙 집합"],
             ["SHA 고정", "permissions {}", "OIDC"], ["Trivy 과제", "Inspector", "Semgrep"],
             ["CycloneDX", "cosign", "attest"], ["prod 승인", "PSA 과제", "policy-ctrl"],
             ["Falco 과제", "GuardDuty"], ["CloudTrail", "Slack 알림"]]
    stops = ["", "비밀 값 1건", "미고정 액션", "Critical·High", "서명 실패", "검증 실패", "", ""]
    for i in range(8):
        cx = x0 + i * step
        s.box(cx + 2, 232, step - 10, 52, "#DCE6F2", "#9DB3D6", 6, 1)
        s.text(cx + step / 2 - 3, 254, questions[i][0], 15, INK, 800, "middle", limit=step - 20)
        s.text(cx + step / 2 - 3, 275, questions[i][1], 13, MUTED, 700, "middle", limit=step - 20)
        s.box(cx + 2, 292, step - 10, 150, "#FFFFFF", STAGE_FILL[i], 8, 2)
        for k, tname in enumerate(tools[i]):
            hw = tname.endswith(" 과제")
            label = tname.replace(" 과제", "")
            ty = 322 + k * 34
            s.text(cx + 16, ty, label, 16, INK, 800, limit=step - 70 if hw else step - 30)
            if hw:
                s.box(cx + step - 58, ty - 16, 44, 22, "#FFF4DF", ORANGE, 11, 1.5)
                s.text(cx + step - 36, ty, "과제", 12, ORANGE, 800, "middle")
        if stops[i]:
            s.box(cx + 10, 410, step - 26, 26, "#FBEAEA", RED, 13, 1.5)
            s.text(cx + step / 2 - 3, 428, "멈춤 · " + stops[i], 13, RED, 800, "middle", limit=step - 34)
    # environment map
    s.box(60, 458, 1480, 380, "#EAF0F7", "#C5D3E4", 10, 1)
    cols = [(76, 300, "개발 환경 (노트북 · PR)"), (392, 560, "CI/CD 환경 (GitHub Actions 러너)"),
            (968, 220, "레지스트리 (ECR)"), (1204, 320, "인프라 환경 (EKS)")]
    for cx, cw, title in cols:
        s.box(cx, 474, cw, 350, "#FFFFFF", "#B9C6D6", 6, 1)
        s.box(cx, 474, cw, 34, "#A9B4C2", "#A9B4C2", 6, 0)
        s.text(cx + cw / 2, 497, title, 16, INK, 800, "middle", limit=cw - 12)
    def item(x, y, w, label, color, stop=None):
        s.box(x, y, w, 40, "#F6F9FD", color, 6, 2)
        s.box(x, y, 6, 40, color, color, 2, 0)
        s.text(x + 16, y + 26, label, 15, INK, 700, limit=w - (80 if stop else 24))
        if stop:
            s.box(x + w - 60, y + 9, 52, 22, RED, RED, 11, 0)
            s.text(x + w - 34, y + 25, "멈춤", 13, "#FFFFFF", 800, "middle")
    # dev
    item(92, 524, 268, "코드 작성 · 커밋", STAGE_FILL[1])
    item(92, 574, 268, "비밀 값 검사 (pre-commit)", STAGE_FILL[1], True)
    item(92, 624, 268, "PR 리뷰 · 최근 푸시 승인", STAGE_FILL[1])
    item(92, 674, 268, "force push 차단", STAGE_FILL[1])
    s.text(226, 760, "main 병합 → 워크플로 실행", 15, MUTED, 700, "middle", limit=270)
    # ci/cd: build job and deploy job
    s.box(406, 518, 532, 182, "#F2F8F5", STAGE_FILL[2], 6, 1.5)
    s.text(420, 540, "build 작업  (OIDC build 역할 · permissions 최소)", 14, STAGE_FILL[2], 800, limit=500)
    item(420, 552, 250, "체크아웃 (SHA 고정)", STAGE_FILL[2])
    item(676, 552, 250, "SAST · 비밀 값", STAGE_FILL[3], True)
    item(420, 600, 250, "이미지 빌드 · 푸시", STAGE_FILL[2])
    item(676, 600, 250, "Trivy · Inspector", STAGE_FILL[3], True)
    item(420, 648, 506, "검사 통과 digest에만 cosign 서명 · SLSA 출처 증명 · SBOM", STAGE_FILL[4])
    s.box(406, 712, 532, 104, "#FFF5EC", STAGE_FILL[5], 6, 1.5)
    s.text(420, 734, "deploy 작업  (prod 승인 · OIDC deploy 역할 sub=environment:prod)", 14, STAGE_FILL[5], 800, limit=505)
    item(420, 748, 250, "서명 · 증명 검증", STAGE_FILL[5], True)
    item(676, 748, 250, "digest로 배포", STAGE_FILL[5])
    # registry
    for k, (lab, col) in enumerate((("image@sha256:…", STAGE_FILL[4]), ("서명 · 출처 증명", STAGE_FILL[4]),
                                    ("SBOM (digest 이름)", STAGE_FILL[4]), ("태그 변경 불가", STAGE_FILL[4]))):
        item(982, 524 + k * 50, 192, lab, col)
    s.text(1078, 760, "있다 ≠ 배포해도 된다", 15, RED, 800, "middle", limit=200)
    # infra
    item(1218, 524, 292, "입구: PSA · 서명 정책", STAGE_FILL[5], True)
    item(1218, 574, 292, "파드: digest 고정 실행", STAGE_FILL[5])
    item(1218, 624, 292, "운영: Falco · GuardDuty", STAGE_FILL[6])
    item(1218, 674, 292, "모니터링: CloudTrail · 알림", STAGE_FILL[7])
    s.text(1364, 760, "알림 → 6주차 15분 런북", 15, MUTED, 700, "middle", limit=290)
    # flow arrows
    s.line([(362, 644), (402, 644)], INK, 3, False, True)
    s.line([(940, 620), (978, 620)], INK, 3, False, True)
    s.line([(1176, 620), (1214, 620)], INK, 3, False, True)
    s.line([(940, 788), (1196, 788), (1196, 544), (1214, 544)], STAGE_FILL[5], 2.5, True, True)
    return s


def actions_anatomy() -> Scene:
    s = Scene("08", "GitHub Actions 읽는 법: 이벤트 → 워크플로 → 작업 → 단계 → 러너",
              "작업은 기본으로 병렬, 단계는 같은 러너에서 순서대로 · uses는 남이 만든 코드를 내 작업 안에서 실행",
              "uses 한 줄이 공급망입니다. 그 코드는 같은 작업의 토큰 · 자격 증명 · 소스에 닿을 수 있습니다.", stages=[2, 3, 4, 5])
    # left: yaml-like structure
    s.box(60, 166, 700, 632, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(86, 206, ".github/workflows/release.yml", 21, INK, 800, limit=650)
    rows = [
        (0, "on: push (branches: main)", "이벤트: 언제 시작하나", BLUE),
        (0, "permissions: {}", "토큰 권한 0에서 시작", RED),
        (0, "jobs:", "", INK),
        (1, "build:  runs-on: ubuntu-latest", "작업 1 · 러너 한 대", TEAL),
        (2, "- uses: actions/checkout@<SHA>", "단계: 액션 (남의 코드)", PURPLE),
        (2, "- run: ./ci/scan-source.sh", "단계: 셸 명령", INK),
        (2, "- uses: docker/build-push-action@<SHA>", "단계: 액션", PURPLE),
        (1, "deploy:  needs: build", "작업 2 · build 뒤에", TEAL),
        (2, "environment: prod", "승인 · 환경 시크릿", ORANGE),
        (2, "- run: cosign verify …", "단계: 검증 후 배포", INK),
    ]
    for i, (indent, code, note, color) in enumerate(rows):
        y = 252 + i * 52
        x = 88 + indent * 30
        s.box(x, y - 26, 404 - indent * 30, 38, "#F6F9FD", "#D5E2EF", 8, 1)
        s.text(x + 12, y, code, 15, INK, 700, limit=380 - indent * 30)
        if note:
            s.line([(500, y - 7), (526, y - 7)], color, 2, False, True)
            s.text(534, y, note, 15, color, 800, limit=214)
    # right: runtime view
    s.box(790, 166, 750, 632, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(816, 206, "실행되면", 21, INK, 800)
    s.box(816, 230, 696, 60, "#E3ECFB", BLUE, 12, 2)
    s.text(1164, 268, "이벤트: main에 푸시 → 워크플로 실행 하나", 18, BLUE, 800, "middle", limit=660)
    for j, (job, color, steps) in enumerate((("build 작업", TEAL, ["checkout", "scan", "build · push", "sign · attest"]),
                                              ("deploy 작업", ORANGE, ["cosign verify", "attestation verify", "digest로 배포"]))):
        x0 = 816 + j * 356
        s.box(x0, 316, 340, 330, "#F6F9FD", color, 14, 2)
        s.text(x0 + 20, 352, job, 20, color, 800, limit=300)
        s.text(x0 + 20, 380, "러너 VM 한 대 · 끝나면 폐기" if j == 0 else "prod 승인 뒤에 러너가 시작", 14, MUTED, 600, limit=300)
        for k, st in enumerate(steps):
            y = 400 + k * 58
            s.box(x0 + 20, y, 300, 44, "#FFFFFF", "#D5E2EF", 10, 1)
            s.text(x0 + 40, y + 29, f"{k + 1}. {st}", 16, INK, 700, limit=260)
    s.line([(1158, 470), (1170, 470)], INK, 3, False, True)
    s.text(1164, 668, "needs: build → deploy는 build가 성공해야 시작", 16, MUTED, 700, "middle", limit=680)
    s.box(816, 690, 696, 88, "#FBEAEA", "#E7B9B9", 12, 1)
    s.text(836, 726, "같은 작업 안의 모든 단계가 공유하는 것", 17, RED, 800, limit=650)
    s.text(836, 758, "GITHUB_TOKEN · 설정된 AWS 자격 증명 · 체크아웃한 소스 · 작업 디렉터리", 16, INK, 600, limit=660)
    return s


def local_lab_sequence() -> Scene:
    s = Scene("09", "실습 시퀀스: 내 노트북에서 파이프라인 한 바퀴",
              "Docker로 빌드 → Trivy 게이트 → 레지스트리 digest → SBOM → digest 배포 → 태그 바꿔치기 재현",
              "digest로 배포하면 태그가 옮겨져도 승인한 이미지가 돕니다. 태그로 배포하면 레지스트리에 마지막으로 올린 이미지가 돕니다.", stages=[2, 3, 4, 5])
    actors = [("dev", "나 (학습자)", "run-lab.sh", INK),
              ("docker", "Docker", "빌드 · 푸시", STAGE_FILL[2]),
              ("trivy", "Trivy", "검사 게이트", STAGE_FILL[3]),
              ("reg", "레지스트리", "localhost:5001", STAGE_FILL[4]),
              ("k8s", "minikube", "cs9-week7", STAGE_FILL[5]),
              ("rogue", "파이프라인 밖", "같은 태그로 푸시", RED)]
    msgs = [("dev", "docker", "docker build  cs9-web:release", "call"),
            ("dev", "trivy", "기준 이미지 --exit-code 1", "call"),
            ("trivy", "trivy", "HIGH 70 · CRITICAL 1 → 종료 코드 1, 멈춤", "stop"),
            ("dev", "trivy", "빌드 이미지 --exit-code 1", "call"),
            ("trivy", "trivy", "0건 → 종료 코드 0, 통과", "ok"),
            ("docker", "reg", "docker push → digest sha256:b6d9…", "call"),
            ("dev", "reg", "SBOM(CycloneDX)을 digest 이름으로 저장", "call"),
            ("dev", "k8s", "image: …/cs9-web@sha256:b6d9… 적용", "call"),
            ("k8s", "reg", "digest로 pull", "reply"),
            ("rogue", "reg", "패치 안 한 이미지를 :release로 푸시 → 11f0…", "call"),
            ("k8s", "k8s", "digest 고정 배포: 여전히 b6d9…", "ok"),
            ("dev", "k8s", "kubectl set image …:release (게이트 건너뜀)", "call"),
            ("k8s", "k8s", "실행 imageID 11f0… ≠ 승인 b6d9… (W6-001 재현)", "stop")]
    sequence(s, actors, msgs, top=160)
    return s


def oidc_sequence() -> Scene:
    s = Scene("10", "시퀀스: GitHub Actions가 AWS 역할을 받는 과정 (OIDC)",
              "장기 액세스 키 없이, 실행마다 짧은 토큰을 받아 sub 조건이 맞을 때만 역할을 맡습니다",
              "토큰의 sub가 신뢰 정책과 맞지 않으면 AssumeRoleWithWebIdentity가 거부됩니다. 러너 밖에는 쓸 키가 없습니다.", stages=[5])
    actors = [("job", "deploy 작업", "environment: prod", STAGE_FILL[5]),
              ("gh", "GitHub OIDC", "token.actions…", BLUE),
              ("sts", "AWS STS", "AssumeRoleWithWebIdentity", ORANGE),
              ("iam", "IAM 역할", "gha-settlement-deploy", PURPLE),
              ("ecr", "ECR · EKS", "learning-prod", STAGE_FILL[5]),
              ("ct", "CloudTrail", "5주차 수집 경로", STAGE_FILL[7])]
    msgs = [("job", "gh", "ID 토큰 요청 (id-token: write)", "call"),
            ("gh", "job", "JWT: aud=sts.amazonaws.com, sub=repo:…:environment:prod", "reply"),
            ("job", "sts", "AssumeRoleWithWebIdentity(역할 ARN, JWT)", "call"),
            ("sts", "gh", "JWKS로 토큰 서명 확인", "call"),
            ("sts", "iam", "신뢰 정책: aud · sub 조건 비교", "call"),
            ("iam", "iam", "sub 일치 → 허용 (불일치면 AccessDenied)", "ok"),
            ("sts", "job", "임시 자격 증명 (기본 1시간)", "reply"),
            ("job", "ecr", "검증 후 digest로 배포", "call"),
            ("sts", "ct", "AssumeRoleWithWebIdentity 기록", "call"),
            ("ecr", "ct", "BatchGetImage · 배포 API 기록", "call"),
            ("job", "job", "작업 종료 → 자격 증명은 러너와 함께 사라짐", "self")]
    sequence(s, actors, msgs, top=160)
    return s


def sign_verify_sequence() -> Scene:
    s = Scene("03", "시퀀스: keyless 서명 · 출처 증명 · 배포 전 검증",
              "검사를 통과한 digest에만 서명하고, 배포 작업과 클러스터 입구가 ‘누가 만들었나’를 확인합니다",
              "검증할 때 신원(워크플로 경로 · 브랜치)과 발급자를 지정해야, 다른 저장소에서 만든 유효한 서명을 거릅니다.", stages=[4, 5])
    actors = [("build", "build 작업", "release.yml@main", STAGE_FILL[2]),
              ("fulcio", "Fulcio · Rekor", "인증서 · 투명성 로그", PURPLE),
              ("reg", "레지스트리", "image@sha256", STAGE_FILL[4]),
              ("deploy", "deploy 작업", "prod 환경", STAGE_FILL[5]),
              ("pc", "클러스터 입구", "policy-controller", RED)]
    msgs = [("build", "reg", "푸시 → digest 확정, 검사 게이트 통과", "call"),
            ("build", "fulcio", "OIDC 토큰으로 10분짜리 서명 인증서 요청", "call"),
            ("fulcio", "build", "인증서: 신원 = …/release.yml@refs/heads/main", "reply"),
            ("build", "reg", "cosign sign → 서명 저장 (Rekor에 기록)", "call"),
            ("build", "reg", "actions/attest → SLSA 출처 증명 저장", "call"),
            ("deploy", "reg", "cosign verify --certificate-identity … --certificate-oidc-issuer …", "call"),
            ("deploy", "deploy", "신원 일치 → 통과 / 다른 저장소 서명 → 거부", "ok"),
            ("deploy", "reg", "gh attestation verify oci://… -R org/repo", "call"),
            ("deploy", "pc", "digest로 Deployment 적용", "call"),
            ("pc", "reg", "출처 증명(predicateType slsa provenance v1) 확인", "call"),
            ("pc", "pc", "kubectl로 직접 올린 증명 없는 이미지 → 거부", "stop")]
    sequence(s, actors, msgs, top=160)
    return s


def aws_scenarios() -> Scene:
    s = Scene("11", "실제 AWS에서: 정상 1개 + 막혀야 할 시나리오 5개 (실측)",
              "GitHub OIDC → IAM 역할 → ECR · Inspector · cosign · 출처 증명 · prod 승인 — 실행 48813650121, 여덟 작업 모두 기대대로",
              "정상만 돌리면 ‘된다’까지만 압니다. 기대한 오류가 정확히 나는지까지 시험해야 통제가 있다고 말할 수 있습니다.",
              stages=[2, 3, 4, 5])
    # left: normal path
    s.box(60, 166, 560, 632, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(60, 166, 8, 632, TEAL, TEAL, 3, 0)
    s.text(86, 206, "정상 흐름", 23, INK, 800)
    steps = [("OIDC 토큰 (변경 불가 sub 형식)", "repo:OWNER@ID/REPO@ID:ref:refs/heads/main", STAGE_FILL[2]),
             ("build 역할", "assumed-role/cs9-gha-build/GitHubActions", STAGE_FILL[2]),
             ("ECR 푸시", "태그 = 커밋 SHA, 저장소 태그 변경 불가", STAGE_FILL[2]),
             ("Inspector", "Critical 1 · High 4, 수정본 기준 0 → 통과", STAGE_FILL[3]),
             ("서명 · 증명", "sigstore bundle v0.3 아티팩트로 ECR에 저장", STAGE_FILL[4]),
             ("prod 승인", "deploy 역할 (sub = …:environment:prod)", STAGE_FILL[5]),
             ("배포 전 검증", "cosign verify OK · slsa.dev/provenance/v1", STAGE_FILL[5])]
    y = 236
    for head, body, color in steps:
        if head:
            s.box(84, y, 512, 62, "#F6F9FD", color, 10, 1.5)
            s.box(84, y, 6, 62, color, color, 2, 0)
            s.text(104, y + 26, head, 16, INK, 800, limit=480)
            s.text(104, y + 50, body, 14, MUTED, 700, limit=480)
            y += 70
        else:
            s.text(104, y - 4, body, 14, MUTED, 700, limit=480)
            y += 14
    # right: five negative scenarios
    s.text(660, 206, "막혀야 할 것 (기대한 오류가 정확히 나야 통과)", 22, INK, 800, limit=860)
    negs = [("N1", "prod 환경 없이 배포 역할", "Not authorized to perform sts:AssumeRoleWithWebIdentity", "sub 조건", RED),
            ("N2", "같은 태그로 다른 이미지 푸시", "tag … cannot be overwritten because the tag is immutable", "태그 변경 불가", ORANGE),
            ("N3", "배포 역할로 새 이미지 푸시", "HEAD blob → 403 Forbidden", "역할별 최소 권한", PURPLE),
            ("N4", "취약한 기준 nginx 스캔", "액션 success, threshold_exceeded=1 → 다음 단계에서 중단", "출력을 보는 게이트", BLUE),
            ("N5", "예전 형식 sub(repo:OWNER/REPO)", "N1과 같은 거부 — 변경 불가 sub 저장소", "sub 형식 확인", RED)]
    for i, (nid, what, result, ctl, color) in enumerate(negs):
        yy = 230 + i * 114
        s.box(650, yy, 890, 100, "#FFFFFF", "#D7E2EF", 12, 2)
        s.box(650, yy, 8, 100, color, color, 3, 0)
        badge(s, 694, yy + 34, nid, color, 22)
        s.text(730, yy + 40, what, 18, INK, 800, limit=520)
        s.text(730, yy + 76, result, 15, MUTED, 700, limit=780)
        s.box(1300, yy + 18, 224, 32, "#FBEAEA", "#E7B9B9", 16, 1)
        s.text(1412, yy + 40, ctl, 14, RED, 800, "middle", limit=210)
    return s


def svg(scene: Scene) -> str:
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {scene.width} {scene.height}" width="{scene.width}" height="{scene.height}" font-family="{FONT}">',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="context-stroke"/></marker></defs>',
    ]
    for item in scene.items:
        a = item.data
        if item.kind == "box":
            x, y, w, h, fill, stroke, radius, sw = a
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        elif item.kind == "text":
            x, y, value, size, color, weight, anchor = a
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(value))}</text>')
        elif item.kind == "poly":
            points, fill = a
            coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
            out.append(f'<polygon points="{coords}" fill="{fill}"/>')
        elif item.kind == "line":
            points, color, width, dashed, arrow = a
            coords = " ".join(f"{x},{y}" for x, y in points)
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"'
                       + (' stroke-dasharray="8 8"' if dashed else '') + (' marker-end="url(#arrow)"' if arrow else '') + '/>')
    out.append('</svg>')
    return "\n".join(out)


def drawio_page(scene: Scene) -> ET.Element:
    page = ET.Element("diagram", id="week7_" + scene.number, name=scene.number + " " + scene.title)
    model = ET.SubElement(page, "mxGraphModel", page="1", pageWidth=str(scene.width), pageHeight=str(scene.height), background=BG)
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    for i, item in enumerate(scene.items):
        a = item.data
        if item.kind == "box":
            x, y, w, h, fill, stroke, radius, sw = a
            style = f"rounded={int(bool(radius))};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", style=style, vertex="1", parent="1")
            ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})
        elif item.kind == "text":
            x, y, value, size, color, weight, anchor = a
            text_w = 1200 if anchor == "start" else 700
            left = x if anchor == "start" else x - text_w / 2 if anchor == "middle" else x - text_w
            align = {"start": "left", "middle": "center", "end": "right"}[anchor]
            style = (f"text;html=1;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;fontSize={size};"
                     f"fontColor={color};fontStyle={int(weight >= 700)};spacing=0;")
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", value=str(value), style=style, vertex="1", parent="1")
            ET.SubElement(cell, "mxGeometry", x=str(left), y=str(y - size - 5), width=str(text_w), height=str(size + 11), **{"as": "geometry"})
        elif item.kind == "poly":
            points, fill = a
            xs = [px for px, _ in points]; ys = [py for _, py in points]
            style = f"shape=step;perimeter=stepPerimeter;fixedSize=1;size=14;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=none;"
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", style=style, vertex="1", parent="1")
            ET.SubElement(cell, "mxGeometry", x=str(min(xs)), y=str(min(ys)), width=str(max(xs) - min(xs)),
                          height=str(max(ys) - min(ys)), **{"as": "geometry"})
        elif item.kind == "line":
            points, color, width, dashed, arrow = a
            style = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={color};strokeWidth={width};"
                     f"dashed={int(dashed)};endArrow={'classic' if arrow else 'none'};endFill=1;")
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", style=style, edge="1", parent="1")
            geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
            ET.SubElement(geom, "mxPoint", x=str(points[0][0]), y=str(points[0][1]), **{"as": "sourcePoint"})
            if len(points) > 2:
                arr = ET.SubElement(geom, "Array", **{"as": "points"})
                for px, py in points[1:-1]:
                    ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))
            ET.SubElement(geom, "mxPoint", x=str(points[-1][0]), y=str(points[-1][1]), **{"as": "targetPoint"})
    return page




DIAGRAMS = [
    ("00_week7_overview", overview),
    ("01_week1_to_7_progression", progression),
    ("02_pipeline_stage_gates", pipeline_gates),
    ("03_sign_attest_verify_sequence", sign_verify_sequence),
    ("04_pipeline_credential_hardening", credential_map),
    ("05_failstop_exception_rollback", decision_flow),
    ("06_dependency_compromise_15min_runbook", runbook),
    ("07_devops_8_stages_gates", devops_loop),
    ("08_github_actions_anatomy", actions_anatomy),
    ("09_local_lab_sequence", local_lab_sequence),
    ("10_oidc_to_aws_sequence", oidc_sequence),
    ("11_aws_ecr_oidc_scenarios", aws_scenarios),
]
def main() -> int:
    image_dir = ROOT / "images"
    drawio_dir = ROOT / "diagrams"
    image_dir.mkdir(exist_ok=True)
    drawio_dir.mkdir(exist_ok=True)
    master = ET.Element("mxfile", host="app.diagrams.net", type="device")
    overflows: list[str] = []
    for name, build in DIAGRAMS:
        scene = build()
        overflows += scene.overflows
        svg_path = image_dir / (name + ".svg")
        svg_path.write_text(svg(scene), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", "1800", str(svg_path), "-o", str(image_dir / (name + ".png"))], check=True)
        single = ET.Element("mxfile", host="app.diagrams.net", type="device")
        single.append(drawio_page(scene))
        ET.ElementTree(single).write(drawio_dir / (name + ".drawio"), encoding="utf-8", xml_declaration=True)
        master.append(drawio_page(scene))
    ET.ElementTree(master).write(drawio_dir / "00_week7_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    for warning in overflows:
        print("TEXT OVERFLOW:", warning, file=sys.stderr)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io); text overflow warnings: {len(overflows)}")
    return 1 if overflows else 0


if __name__ == "__main__":
    sys.exit(main())
