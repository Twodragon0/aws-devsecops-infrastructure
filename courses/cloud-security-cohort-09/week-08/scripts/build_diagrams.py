"""Build the week-eight diagrams (integration map, design one-pager, automation gates, tabletop timeline, decision rights, improvement loop) as SVG, PNG and draw.io.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-08/scripts/build_diagrams.py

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


def integration_map() -> Scene:
    s = Scene("01", "1~8주차 통합 지도: 일곱 주의 산출물이 설계서 한 장으로",
              "경계 → 아키텍처 → 운영표 → 개선 과제 → 계정·로그 → 런타임 → 파이프라인 → 운영 자동화",
              "마지막 주는 새 도구가 아니라 지난 산출물 사이의 연결(누가, 얼마나 기다리나)을 채웁니다.")
    weeks = [
        ("1주차", ["네트워크와", "신뢰 경계"], ["진입점·인증", "경계·격리선"], "티스토리 712", BLUE),
        ("2주차", ["AWS", "아키텍처"], ["역할·S3·탐지", "출처 주소록"], "티스토리 713", TEAL),
        ("3주차", ["보안·FinOps", "운영표"], ["탐지·로그", "비용 담당"], "티스토리 714", ORANGE),
        ("4주차", ["개선 과제와", "증적"], ["W4-001", "W4-002 카드"], "티스토리 715", PURPLE),
        ("5주차", ["계정·로그", "기준"], ["W5-001", "중앙 로그"], "티스토리 716", RED),
        ("6주차", ["컨테이너", "런타임 보안"], ["W6-001", "격리·보존 순서"], "티스토리 717", RED),
        ("7주차", ["파이프라인과", "공급망 무결성"], ["W7-001", "게이트·정상 digest"], "티스토리 718", RED),
    ]
    for i, (title, topic, use, ref, color) in enumerate(weeks):
        x0 = 60 + i * 213
        s.card(x0, 170, 196, 400, title, topic, color, size=19, step=34)
        s.box(x0 + 14, 314, 168, 2, "#D7E2EF", "#D7E2EF", 0, 0)
        s.text(x0 + 22, 352, "설계서에 넣을 것", 16, color, 800, limit=160)
        for k, value in enumerate(use):
            s.text(x0 + 22, 394 + k * 34, value, 16, INK, 600, limit=160)
        s.chip(x0 + 22, 508, ref, color, 15)
        s.line([(x0 + 98, 574), (x0 + 98, 604)], INK, 3, False, True)
    s.box(60, 610, 1480, 186, "#FDF3F3", RED, 18, 2)
    s.text(84, 652, "8주차 W8-001: 보안 운영 자동화와 통합 설계 (이번 글)", 23, RED, 800, limit=1400)
    steps = [("① 통합 보안 설계서", "층별 통제 · 로그 · 담당 · 근거"),
             ("② 자동화와 승인 경계", "자동 · 승인 후 자동 · 사람만"),
             ("③ 탁상 훈련 기록", "탐지 → 분류 → 승인 → 대응 → 복구"),
             ("④ 후속 개선 계획", "우선순위 · 담당 · 비용 · 남은 위험")]
    for k, (head, body) in enumerate(steps):
        x = 84 + k * 364
        s.box(x, 676, 340, 100, "#FFFFFF", "#E7B9B9", 12, 1)
        s.text(x + 18, 714, head, 19, INK, 800, limit=304)
        s.text(x + 18, 752, body, 15, MUTED, 600, limit=304)
        if k < 3:
            s.line([(x + 342, 726), (x + 360, 726)], INK, 3, False, True)
    return s


def design_one_pager() -> Scene:
    s = Scene("02", "통합 보안 설계서 한 장: 주문·정산 서비스 (가상)",
              "층마다 통제, 그 통제를 증명하는 로그, 담당자, 출처 카드를 한 줄로 적습니다 (수업 예시)",
              "통제가 없는 칸보다 통제 사이의 연결(누가 깨어나나, 얼마나 기다리나)이 빈 칸이 더 많습니다.", stages=[0, 1, 2, 3, 4, 5, 6, 7])
    heads = [(84, "층"), (300, "통제 (수업 예시)"), (860, "증명하는 로그 · 증적"), (1250, "담당"), (1420, "출처")]
    s.box(60, 166, 1480, 48, INK, INK, 10, 0)
    for x, h in heads:
        s.text(x, 198, h, 18, "#FFFFFF", 800)
    rows = [
        ("경계", BLUE, "인터넷 진입은 로드 밸런서만 · 관리 접근은 Session Manager", "보안 그룹 변경 기록 · 세션 기록", "플랫폼", "W4-001"),
        ("계정 · 권한", TEAL, "OU · SCP로 로그 중지 거부 · Pod Identity · OIDC 역할", "조직 CloudTrail · 거부 이벤트", "플랫폼·보안", "5주차"),
        ("데이터", ORANGE, "중요 버킷 읽기 데이터 이벤트 수집", "S3 데이터 이벤트 · 버킷 정책", "서비스 리드", "W5-001"),
        ("파이프라인", PURPLE, "숫자 중단 조건 · 서명 · 출처 증명 · 배포 전 검증", "실행 기록 · 출처 증명 · SBOM", "플랫폼", "W7-001"),
        ("런타임", INK, "PSA restricted · policy-controller · 런타임 탐지", "EKS 감사 로그 · 탐지 결과", "플랫폼·정산", "W6-001"),
        ("탐지 · 대응", RED, "GuardDuty → EventBridge → 승인 단계가 있는 런북", "실행 · 승인 기록 · 티켓", "보안 리드", "W8-001"),
    ]
    for i, (layer, color, control, log, owner, card) in enumerate(rows):
        y = 226 + i * 88
        last = i == len(rows) - 1
        s.box(60, y, 1480, 76, "#FDF3F3" if last else "#FFFFFF", RED if last else "#D7E2EF", 12, 2 if last else 1)
        s.box(60, y, 8, 76, color, color, 3, 0)
        s.text(84, y + 46, layer, 20, color, 800, limit=200)
        s.text(300, y + 46, control, 17, INK, 600, limit=540)
        s.text(860, y + 46, log, 17, MUTED, 600, limit=370)
        s.text(1250, y + 46, owner, 17, INK, 700, limit=160)
        s.chip(1414, y + 19, card, color, 15)
    s.warn(60, 762, 1480, 46, "칸마다 근거 문서와 적용 조건을 함께: “learning-prod에서 S3 Protection 사용, 요금은 3주차 운영표 담당이 확인”", 17)
    return s


def automation_gates() -> Scene:
    s = Scene("03", "탐지 → 대응 자동화와 승인 경계",
              "되돌릴 수 있는가 · 서비스 영향이 있는가 · 증거를 훼손하는가로 세 등급을 나눕니다",
              "승인 시간이 지나면 자동 실행이 아니라 대리 승인자 호출입니다. 기본값을 고르지 않은 채 두지 않습니다.", stages=[6, 7])
    s.box(60, 166, 330, 300, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(60, 166, 8, 300, BLUE, BLUE, 3, 0)
    s.text(86, 208, "탐지 출처", 23, INK, 800, limit=280)
    for k, value in enumerate(["GuardDuty High · Critical", "공격 시퀀스 (모두 Critical)", "Security Hub CSPM · Security Hub",
                               "detail-type으로 구분"]):
        s.text(88, 252 + k * 46, value, 16, INK if k < 3 else MUTED, 600, limit=290)
    s.line([(394, 236), (436, 236)], INK, 3, False, True)
    s.box(440, 166, 330, 140, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(440, 166, 8, 140, PURPLE, PURPLE, 3, 0)
    s.text(466, 206, "EventBridge 규칙", 22, INK, 800, limit=290)
    s.text(468, 244, "source: aws.guardduty", 16, INK, 600, limit=290)
    s.text(468, 278, "severity numeric > 6.9", 16, INK, 600, limit=290)
    s.line([(605, 310), (605, 336)], INK, 3, False, True)
    s.box(440, 340, 330, 126, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(440, 340, 8, 126, PURPLE, PURPLE, 3, 0)
    s.text(466, 380, "대응 워크플로", 22, INK, 800, limit=290)
    s.text(468, 418, "Step Functions 콜백", 16, INK, 600, limit=290)
    s.text(468, 448, "또는 Automation 런북", 16, INK, 600, limit=290)
    s.line([(774, 400), (800, 400), (800, 245), (816, 245)], INK, 3, False, True)
    s.line([(800, 400), (816, 400)], INK, 3, False, True)
    s.line([(800, 400), (800, 640), (816, 640)], INK, 3, False, True)

    lanes = [
        (170, 150, "자동 실행", AUTO, "서비스 영향 없음 · 증거를 늘리기만 함",
         ["증거 수집 (로그 조회 결과 · 스냅샷)", "티켓 · 호출 · 태그", "AI 요약 (읽기 전용 · 근거 ID)"]),
        (338, 226, "승인 후 자동", MANUAL, "서비스 영향 있음 · 되돌릴 수 있음",
         ["역할 접근 차단 (AWSDenyAll 연결)", "액세스 키 비활성화 · 네트워크 격리", "이미지 digest 차단"]),
        (582, 150, "사람만 결정", RED, "되돌릴 수 없음 · 법적 · 사업 판단",
         ["데이터 삭제 · 복원 범위 · 서비스 중단", "외부 통지 · 신고", "억제 규칙의 영구화"]),
    ]
    for y, h, title, color, rule, items in lanes:
        s.box(820, y, 720, h, "#FFFFFF", color, 16, 2)
        s.box(820, y, 10, h, color, color, 3, 0)
        s.text(848, y + 40, title, 22, color, 800, limit=220)
        s.text(1070, y + 40, rule, 16, MUTED, 600, limit=450)
        for k, value in enumerate(items):
            s.text(850 + (k % 2) * 340 if title != "승인 후 자동" else 1120, y + 82 + (k // 2) * 36 if title != "승인 후 자동" else y + 116 + k * 36,
                   value, 16, INK, 600, limit=320 if title != "승인 후 자동" else 400)
    s.box(844, 404, 252, 142, WARN_FILL, WARN_LINE, 12, 1)
    s.text(860, 436, "승인 게이트", 18, WARN_INK, 800, limit=220)
    for k, value in enumerate(["사고 지휘자 승인", "제한 시간 30분", "초과 → 대리 승인자"]):
        s.text(860, 470 + k * 26, value, 15, WARN_INK, 700, limit=224)

    s.box(60, 500, 710, 140, "#F6F9FD", "#D5E2EF", 14, 1)
    s.text(84, 538, "Medium 결과는 어디로?", 20, INK, 800, limit=660)
    s.text(86, 576, "규칙에 걸리지 않으면 티켓으로 보냅니다 (사람을 깨우지 않음)", 16, MUTED, 600, limit=660)
    s.text(86, 610, "여러 단계가 묶이면 공격 시퀀스(Critical)로 호출됩니다", 16, MUTED, 600, limit=660)
    s.box(60, 660, 710, 136, WARN_FILL, WARN_LINE, 14, 1)
    s.text(84, 698, "AI 트리아지 보조의 경계", 20, WARN_INK, 800, limit=660)
    s.text(86, 736, "읽기 전용 역할 · 승인자 목록에 없음 · 요약은 검증 전 표시", 16, WARN_INK, 700, limit=660)
    s.text(86, 770, "승인 전 원본 근거 2건 확인 · 억제 · 통지 · 삭제는 AI 권고로 하지 않음", 16, WARN_INK, 700, limit=660)
    s.box(820, 752, 720, 44, "#E7EFF9", "#E7EFF9", 10, 0)
    s.text(1180, 781, "증거 수집이 격리보다 먼저 (6주차 순서)", 17, BLUE, 800, "middle", limit=680)
    return s


def tabletop_timeline() -> Scene:
    s = Scene("04", "탁상 훈련 타임라인: 주입 이벤트 I1–I10",
              "강의용 가정 시나리오 · 모든 값은 모의 값 · 시각은 KST (훈련일 D)",
              "AI 요약은 가설입니다. 배치 일정과 서명 목록이라는 원본 두 개가 그 요약을 뒤집었습니다.", stages=[6, 7])
    phases = [("탐지 I1–I3", BLUE, 60, 290), ("분류 I4–I5", PURPLE, 356, 290), ("승인 I6–I7", ORANGE, 652, 290),
              ("판정·대응 I8–I9", RED, 948, 290), ("복구 I10", TEAL, 1244, 296)]
    x = 60
    s.text(x, 197, "단계 (카드 위 색 띠)", 17, MUTED, 700)
    x += 200
    for k, (name, color, _x, _w) in enumerate(phases):
        end = s.chip(x, 170, name, color, 17)
        if k < len(phases) - 1:
            s.line([(end + 8, 189), (end + 34, 189)], INK, 2, False, True)
        x = end + 44
    injects = [
        ("I1 01:58", "감사 로그", ["dddd… 직접 배포", "정책 warn · 경고만"], BLUE),
        ("I2 02:10", "GuardDuty Medium", ["새 실행 파일 실행", "규칙 불일치 · 경로 없음"], BLUE),
        ("I3 02:16", "GuardDuty High", ["버킷 GetObject 4,800건", "증거 수집 → 02:17 승인 요청"], BLUE),
        ("I4 02:19", "AI 요약", ["“정상 배치 · 서명 통과”", "→ 원본 확인: 둘 다 틀림"], PURPLE),
        ("I5 02:24", "공격 시퀀스", ["Critical · 실행 2건째(중복)", "사고 선언 · 지휘자 지정"], PURPLE),
        ("I6 02:27", "승인 검토", ["역할 차단 · 파드 격리", "02:17 요청 · 02:47 만료"], ORANGE),
        ("I7 02:31", "정산 리드", ["“07:00 이후 차단”", "의견 기록 · 지휘자 결정"], ORANGE),
        ("I8 02:40", "learning-dev", ["승인된 외부 점검", "예정된 활동 · 범위 억제"], RED),
        ("I9 02:45", "차단 실행", ["AccessDenied 312건", "새 GetObject 0건"], RED),
        ("I10 03:40", "복구", ["정상 digest eeee…", "정책 거부 · 배치 재실행"], TEAL),
    ]
    for i, (head, src, lines, color) in enumerate(injects):
        row, col = divmod(i, 5)
        x0 = 60 + col * 296
        y0 = 236 + row * 262
        s.box(x0, y0, 282, 236, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x0, y0, 282, 8, color, color, 3, 0)
        s.text(x0 + 20, y0 + 48, head, 22, color, 800, limit=244)
        s.text(x0 + 20, y0 + 84, src, 16, MUTED, 700, limit=244)
        for k, value in enumerate(lines):
            s.text(x0 + 20, y0 + 132 + k * 40, value, 16, INK, 600, limit=244)
    s.warn(60, 762, 1480, 44, "기록 한 줄 = 시각 · 결정자 · 근거(이벤트 ID) · 자동화가 한 일 · 반대 의견", 18)
    return s


def decision_rights() -> Scene:
    s = Scene("05", "역할과 결정 권한",
              "탁상 훈련의 역할 카드 여섯 장과 도구 하나 · 누가 결정하고, 누가 의견을 내고, 누가 실행하나",
              "사업 영향을 설명하는 사람과 결정하는 사람은 다릅니다. 반대 의견도 기록에 남깁니다.", stages=[6, 7])
    cols = ["사고 지휘자", "보안 당번", "플랫폼", "정산 리드", "개인정보", "기록", "AI 보조"]
    rows = [
        ("사고 선언 · 분류", ["결정", "확인", "", "알림", "알림", "기록", ""]),
        ("AI 요약 검증", ["", "결정", "확인", "", "", "기록", "요약"]),
        ("승인 후 자동 동작 승인", ["결정", "의견", "의견", "의견", "", "기록", ""]),
        ("사업 영향 설명", ["확인", "", "", "설명", "", "기록", ""]),
        ("격리 · 복구 실행", ["승인", "", "실행", "확인", "", "기록", ""]),
        ("억제 규칙 생성", ["결정", "실행", "", "", "", "기록", ""]),
        ("통지 · 신고 판단", ["알림", "", "", "의견", "결정", "기록", ""]),
        ("차단 해제", ["결정", "확인", "실행", "", "", "기록", ""]),
    ]
    styles = {"결정": (RED, "#FBEAEA"), "승인": (RED, "#FBEAEA"), "실행": (TEAL, "#E6F4F2"), "의견": (ORANGE, "#FFF4DF"), "설명": (ORANGE, "#FFF4DF"),
              "확인": (BLUE, "#EAF1FD"), "알림": (BLUE, "#EAF1FD"), "기록": (MUTED, "#F1F4F8"), "요약": (PURPLE, "#F1ECFA")}
    x_label, w_label = 60, 330
    cw = (1540 - (x_label + w_label + 10)) / len(cols)
    s.box(60, 164, 1480, 52, INK, INK, 10, 0)
    s.text(84, 197, "결정 항목", 18, "#FFFFFF", 800)
    for j, c in enumerate(cols):
        cx = x_label + w_label + 10 + j * cw + cw / 2
        s.text(cx, 197, c, 17, "#FFFFFF", 800, "middle", limit=cw - 8)
    for i, (label, cells) in enumerate(rows):
        y = 224 + i * 64
        s.box(60, y, 1480, 56, "#FFFFFF", "#D7E2EF", 10, 1)
        s.text(84, y + 36, label, 18, INK, 700, limit=w_label - 30)
        for j, v in enumerate(cells):
            if not v:
                continue
            color, fill = styles[v]
            cx = x_label + w_label + 10 + j * cw + cw / 2
            s.box(cx - 46, y + 11, 92, 34, fill, color, 17, 1.5)
            s.text(cx, y + 34, v, 16, color, 800, "middle", limit=80)
    s.warn(60, 752, 1480, 50, "AI 보조는 역할이 아니라 도구: 읽기 전용 · 승인 · 실행 · 억제 · 통지 칸이 모두 비어 있어야 합니다", 18)
    return s


def improvement_loop() -> Scene:
    s = Scene("06", "사후 개선 루프: 훈련 기록을 다음 카드로",
              "NIST SP 800-61 Rev. 3 (2025-04 확정)은 사고 대응을 CSF 2.0 여섯 기능으로 설명합니다",
              "카드는 재검증 증적이 붙었을 때만 닫고, 닫은 결과는 설계서와 다음 훈련으로 돌아갑니다.", stages=[0, 6, 7])
    boxes = [
        (70, 176, "1 훈련 기록", ["시각 · 결정자 · 근거", "자동화가 한 일"], BLUE),
        (380, 176, "2 발견", ["설계서의 빈칸", "늦어진 결정 · 틀린 요약"], PURPLE),
        (690, 176, "3 개선 카드", ["우선순위 · 담당 · 기한", "비용 · 남은 위험"], ORANGE),
        (690, 446, "4 재검증", ["시험 결과 1건 이상", "증적 위치 기록"], TEAL),
        (380, 446, "5 설계서 갱신", ["층별 통제 · 로그 · 담당", "근거 문서 · 적용 조건"], INK),
        (70, 446, "6 다음 훈련", ["주입 이벤트 하나 교체", "분기마다 30분"], RED),
    ]
    for x, y, head, lines, color in boxes:
        s.box(x, y, 280, 210, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x, y, 8, 210, color, color, 3, 0)
        s.text(x + 26, y + 46, head, 22, color, 800, limit=240)
        for k, value in enumerate(lines):
            s.text(x + 28, y + 104 + k * 40, value, 16, INK, 600, limit=238)
    s.line([(354, 281), (376, 281)], INK, 3, False, True)
    s.line([(664, 281), (686, 281)], INK, 3, False, True)
    s.line([(830, 390), (830, 442)], INK, 3, False, True)
    s.line([(686, 551), (664, 551)], INK, 3, False, True)
    s.line([(376, 551), (354, 551)], INK, 3, False, True)
    s.line([(210, 442), (210, 390)], INK, 3, False, True)
    s.box(70, 684, 900, 112, WARN_FILL, WARN_LINE, 14, 1)
    s.text(92, 724, "이번 훈련의 첫 카드 (예시)", 19, WARN_INK, 800, limit=860)
    s.text(92, 764, "settlement 정책 거부 전환 · 플랫폼 · 1주 · 서명 없는 이미지 적용 실패 확인", 17, WARN_INK, 700, limit=860)

    s.box(1010, 176, 530, 620, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(1010, 176, 8, 620, TEAL, TEAL, 3, 0)
    s.text(1036, 220, "NIST SP 800-61 Rev. 3", 23, INK, 800, limit=480)
    s.text(1038, 254, "CSF 2.0 Community Profile · Rev. 2 대체", 16, MUTED, 600, limit=480)
    fns = [("Govern · Identify · Protect", "준비 (사고 대응 자체에는 미포함)", MUTED),
           ("Detect", "I1–I5 탐지 · 분석", BLUE),
           ("Respond", "I6–I9 관리 · 분석 · 완화 · 소통", RED),
           ("Recover", "I10 복구 계획 실행 · 소통", TEAL),
           ("Identify: 개선 (ID.IM)", "모든 기능의 교훈이 모이는 곳", ORANGE)]
    for k, (head, body, color) in enumerate(fns):
        y = 282 + k * 100
        s.box(1034, y, 482, 84, "#F6F9FD", color, 12, 2)
        s.text(1054, y + 34, head, 18, color, 800, limit=440)
        s.text(1054, y + 66, body, 16, INK, 600, limit=440)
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


IR = [("탐지", "#C8283E"), ("분류", "#E9B52E"), ("승인", "#EE8434"), ("대응", "#17A673"), ("복구", "#2F9BB3"), ("개선", "#4E7A80")]
IR_INK = ["#FFFFFF", "#3B2A00", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"]


def overview() -> Scene:
    s = Scene("00", "8주차 한눈에 보기",
              "보안 운영 자동화 기초 → 노트북에서 탐지·승인·격리·복구 → 통합 설계서 → AWS 자동화 → 탁상 훈련",
              "결과물: 로컬 대응 실습 기록, 통합 보안 설계서, 자동화 등급표, 탁상 훈련 기록, W8-001 카드.")
    s.box(70, 168, 1460, 112, WARN_FILL, WARN_LINE, 16, 1)
    s.text(800, 214, "이번 주 질문", 22, WARN_INK, 800, "middle")
    s.text(800, 258, "새벽 2시 알림, 사람이 오기 전까지 무엇이 자동으로 일어나고 무엇은 절대 자동이면 안 될까?", 28, WARN_INK,
           800, "middle", limit=1400)
    steps = [("자동화 기초", "출처 · 규칙 · 대상 · 승인", INK), ("로컬 실습", "Falco → 승인 → 격리", BLUE),
             ("통합 설계서", "여섯 층 × 통제 · 로그", TEAL), ("AWS 자동화", "규칙 · aws:approve", PURPLE),
             ("탁상 훈련", "탐지 → 복구", ORANGE), ("사후 개선", "W8-001 · 과정 마무리", RED)]
    for i, (head, body, color) in enumerate(steps):
        x0 = 70 + i * 246
        s.box(x0, 312, 222, 176, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x0, 312, 222, 10, color, color, 4, 0)
        badge(s, x0 + 111, 362, str(i + 1), color, 21)
        s.text(x0 + 111, 424, head, 25, INK, 800, "middle", limit=206)
        s.text(x0 + 111, 464, body, 16, MUTED, 600, "middle", limit=206)
        if i < 5:
            s.line([(x0 + 224, 400), (x0 + 244, 400)], INK, 3, False, True)
    s.text(70 + 111 + 246 * 0.5, 512, "기초와 실습 (블록 1 · 2)", 17, TEAL, 800, "middle", limit=460)
    s.text(70 + 111 + 246 * 3.5, 512, "설계 · 훈련 (블록 3 · 4 · 5)", 17, RED, 800, "middle", limit=900)
    s.box(70, 530, 1460, 276, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 574, "수업이 끝나면 할 수 있는 것", 25, INK, 800)
    goals = [("1", "이벤트 기반 대응의 네 칸(출처 · 규칙 · 대상 · 승인)과 세 등급을 설명한다", BLUE),
             ("2", "노트북에서 탐지 → 자동 증거 수집 → 승인 → 격리 → 복구를 돌리고 결과를 검증한다", TEAL),
             ("3", "1~7주차 산출물을 통합 설계서로 묶고, 같은 흐름을 EventBridge · Automation으로 옮긴다", ORANGE),
             ("4", "탁상 훈련에서 결정자 · 근거 · 자동화 동작을 기록하고 W8-001 카드로 닫는다", RED)]
    for i, (no, value, color) in enumerate(goals):
        y = 620 + i * 48
        badge(s, 122, y - 9, no, color, 18)
        s.text(156, y, value, 23, INK, 700, limit=1340)
    return s


def ir_map() -> Scene:
    s = Scene("07", "한눈에 보는 보안 운영 자동화: 단계 · 질문 · 도구 · 누가 실행하나",
              "위: 사고 대응 단계마다 무엇을 묻고 무엇으로 답하나  ·  아래: 같은 흐름을 노트북 실습과 AWS에서",
              "자동화는 ‘자동 · 승인 후 자동 · 사람만’ 칸을 먼저 정한 뒤에 붙입니다. 칸이 없으면 엉뚱한 곳을 빠르게 고칩니다.",
              height=940)
    x0, step = 60, 1480 / 6
    groups = [("Detect", "탐지 · 분류", 0, 1), ("Respond", "승인 · 대응", 2, 3), ("Recover", "복구", 4, 4), ("Identify", "개선 (ID.IM)", 5, 5)]
    for name, sub, i1, i2 in groups:
        gx = x0 + i1 * step
        gw = (i2 - i1 + 1) * step - 6
        s.box(gx, 154, gw, 30, "#2E5A8A", "#2E5A8A", 6, 0)
        s.text(gx + gw / 2, 175, f"{name}  {sub}", 16, "#FFFFFF", 800, "middle", limit=gw - 10)
    for i, (name, color) in enumerate(IR):
        s.chevron(x0 + i * step, 190, step + 10 if i < 5 else step - 4, 34, color, first=(i == 0))
        s.text(x0 + i * step + step / 2 + 6, 213, name, 17, IR_INK[i], 800, "middle")
    questions = [("무슨 일이 났나", "신호 · 출처"), ("얼마나 심각, 누구 일", "심각도 · 담당"), ("멈춰도 되나", "영향 · 승인자 · 제한 시간"),
                 ("막고 남긴다", "격리 · 증거 · 알림"), ("정상으로 돌아왔나", "정상 digest · 재검증"), ("다음엔 무엇을", "카드 · 기한 · 비용")]
    tools = [["GuardDuty", "Falco 실습"], ["EventBridge 규칙", "router.json 실습"], ["aws:approve", "approve 실습"],
             ["Automation 런북", "격리 레이블 실습"], ["7주차 게이트", "recover 실습"], ["NIST 800-61r3", "W8-001"]]
    tiers = [("자동", TEAL), ("자동", TEAL), ("사람", RED), ("승인 후 자동", ORANGE), ("사람 확인", RED), ("사람", RED)]
    for i in range(6):
        cx = x0 + i * step
        s.box(cx + 2, 232, step - 10, 52, "#DCE6F2", "#9DB3D6", 6, 1)
        s.text(cx + step / 2 - 3, 254, questions[i][0], 15, INK, 800, "middle", limit=step - 20)
        s.text(cx + step / 2 - 3, 275, questions[i][1], 13, MUTED, 700, "middle", limit=step - 20)
        s.box(cx + 2, 292, step - 10, 124, "#FFFFFF", IR[i][1], 8, 2)
        for k, tname in enumerate(tools[i]):
            s.text(cx + 18, 324 + k * 34, tname, 16, INK, 800, limit=step - 36)
        label, col = tiers[i]
        s.box(cx + 14, 382, step - 34, 26, "#FFFFFF", col, 13, 1.5)
        s.text(cx + step / 2 - 3, 400, "실행: " + label, 13, col, 800, "middle", limit=step - 40)
    # two lanes
    s.box(60, 434, 1480, 410, "#EAF0F7", "#C5D3E4", 10, 1)

    def lane(y, title, items):
        s.box(76, y, 1448, 186, "#FFFFFF", "#B9C6D6", 6, 1)
        s.box(76, y, 1448, 32, "#A9B4C2", "#A9B4C2", 6, 0)
        s.text(800, y + 22, title, 16, INK, 800, "middle", limit=1400)
        w = 224
        for k, (head, body, color, tier) in enumerate(items):
            bx = 92 + k * 240
            s.box(bx, y + 48, w, 120, "#F6F9FD", color, 8, 2)
            s.box(bx, y + 48, 6, 120, color, color, 2, 0)
            s.text(bx + 16, y + 76, head, 16, INK, 800, limit=w - 24)
            for j, line_ in enumerate(body):
                s.text(bx + 16, y + 102 + j * 24, line_, 14, MUTED, 700, limit=w - 24)
            if tier:
                tc = {"자동": TEAL, "승인": ORANGE, "사람": RED}[tier]
                s.box(bx + w - 60, y + 56, 50, 22, tc, tc, 11, 0)
                s.text(bx + w - 35, y + 72, tier, 12, "#FFFFFF", 800, "middle")
            if k < 5:
                s.line([(bx + w + 2, y + 108), (bx + 236, y + 108)], INK, 3, False, True)
    lane(450, "노트북 실습 (minikube · Calico · Falco 0.45.2)", [
        ("Falco 탐지", ["셸 실행 → JSON 이벤트", "WARNING · digest 포함"], IR[0][1], "자동"),
        ("router.json", ["규칙 일치 → 등급 결정", "규칙 밖 → unrouted 기록"], IR[1][1], "자동"),
        ("responder 자동", ["증거 4종 · 어노테이션 · 티켓", "승인 요청(300초)"], IR[1][1], "자동"),
        ("approve <id>", ["사람이 증거 확인 후", "늦으면 Abort"], IR[2][1], "사람"),
        ("격리", ["quarantine=true 차단", "ReplicaSet에서 분리"], IR[3][1], "승인"),
        ("recover · verify", ["격리 파드 정리", "승인 digest 2/2"], IR[4][1], "사람")])
    lane(648, "AWS (같은 흐름)", [
        ("GuardDuty", ["Finding 이벤트", "High 7.0 이상"], IR[0][1], "자동"),
        ("EventBridge 규칙", ["severity > 6.9", "Medium → 티켓"], IR[1][1], "자동"),
        ("Automation 시작", ["증거 · 티켓 · 태그", "aws:approve 알림"], IR[1][1], "자동"),
        ("사고 지휘자 승인", ["원본 로그 2건 확인", "30분 넘으면 Abort"], IR[2][1], "사람"),
        ("역할 차단 · 격리", ["AWSDenyAll 연결", "ContainEC2Instance"], IR[3][1], "승인"),
        ("복구 확인", ["GetObject 0건 확인", "정책 제거 · 정상 digest"], IR[4][1], "사람")])
    return s


def local_ir_sequence() -> Scene:
    s = Scene("08", "실습 시퀀스: 노트북에서 탐지 → 승인 → 격리 → 복구",
              "Falco 이벤트를 라우팅 규칙이 고르고, 자동 등급은 바로, 격리는 사람이 승인한 뒤에만 실행합니다",
              "격리 전에 증거가 먼저 모입니다. 승인이 제한 시간을 넘기면 실행하지 않고 다음 사람에게 올립니다.", stages=[6, 7])
    actors = [("me", "공격 흉내", "run-lab.sh inject", INK), ("falco", "Falco", "탐지 · JSON", IR[0][1]),
              ("router", "router.json", "규칙 · 등급", IR[1][1]), ("resp", "responder", "자동 동작", IR[3][1]),
              ("ic", "사고 지휘자", "사람 승인", IR[2][1]), ("k8s", "settlement", "정산 워커 2개", IR[4][1])]
    msgs = [("me", "k8s", "exec … sh -c 'id; cat /etc/hostname'", "call"),
            ("falco", "router", "Shell In Settlement Worker (Warning)", "call"),
            ("router", "resp", "settlement-shell 규칙 일치", "call"),
            ("resp", "k8s", "pod.yaml · describe · logs 수집 · 어노테이션", "call"),
            ("resp", "resp", "티켓 · 승인 요청 (제한 300초)", "ok"),
            ("falco", "router", "Terminal shell in container (default)", "call"),
            ("router", "router", "맞는 규칙 없음 → 기록만", "stop"),
            ("resp", "ic", "승인 요청 398d03e377", "call"),
            ("ic", "resp", "증거 확인 후 approve (4초)", "reply"),
            ("resp", "k8s", "quarantine=true · app 레이블 변경", "call"),
            ("k8s", "k8s", "대체 파드 2/2 · 격리 파드 연결 차단", "ok"),
            ("ic", "resp", "제한 5초 요청을 7초 뒤 approve", "reply"),
            ("resp", "resp", "expired → 실행 안 함 (Abort)", "stop"),
            ("resp", "k8s", "recover: 격리 파드 정리 · 승인 digest 확인", "call")]
    sequence(s, actors, msgs, top=160)
    return s


def aws_ir_sequence() -> Scene:
    s = Scene("09", "시퀀스: GuardDuty → EventBridge → Automation 승인 → 역할 차단",
              "같은 흐름을 AWS 서비스로: 규칙이 고르고, 런북이 증거를 모으고, aws:approve에서 사람을 기다립니다",
              "승인 제한 시간은 기본 7일이 아니라 30분처럼 짧게. 넘으면 Abort하고 상태 변경 이벤트로 대리 승인자를 부릅니다.",
              stages=[6, 7])
    actors = [("gd", "GuardDuty", "Finding", IR[0][1]), ("eb", "EventBridge", "규칙", IR[1][1]),
              ("ssm", "SSM Automation", "런북", IR[3][1]), ("ic", "사고 지휘자", "SNS 알림 · 승인", IR[2][1]),
              ("iam", "IAM 역할", "settlement-worker", PURPLE), ("ct", "CloudTrail", "5주차 수집", IR[4][1])]
    msgs = [("gd", "eb", "Exfiltration:S3/AnomalousBehavior (High 8.0)", "call"),
            ("eb", "eb", "severity > 6.9 · accountId 일치", "ok"),
            ("eb", "ssm", "런북 시작 (FindingId, RoleName)", "call"),
            ("ssm", "ic", "aws:approve → SNS Automation-ir-approval", "call"),
            ("ic", "ct", "근거 2건을 원본 로그에서 확인", "call"),
            ("ic", "ssm", "Approve (30분 안)", "reply"),
            ("ssm", "iam", "AttachRolePolicy AWSDenyAll", "call"),
            ("iam", "ct", "정책 연결 · 거부된 요청 기록", "call"),
            ("ssm", "ssm", "30분 초과면 onFailure: Abort", "stop"),
            ("eb", "ic", "Automation 상태 변경 이벤트 → 대리 승인자 호출", "call"),
            ("ic", "ct", "차단 뒤 GetObject 0건 확인", "call"),
            ("ic", "iam", "복구: 사람이 AWSDenyAll 제거", "call")]
    sequence(s, actors, msgs, top=160)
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
    page = ET.Element("diagram", id="week8_" + scene.number, name=scene.number + " " + scene.title)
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
    ("00_week8_overview", overview),
    ("01_week1_to_8_integration_map", integration_map),
    ("02_integrated_security_design", design_one_pager),
    ("03_detection_response_approval_gates", automation_gates),
    ("04_tabletop_timeline_injects", tabletop_timeline),
    ("05_roles_decision_rights", decision_rights),
    ("06_post_incident_improvement_loop", improvement_loop),
    ("07_ir_automation_map", ir_map),
    ("08_local_ir_lab_sequence", local_ir_sequence),
    ("09_aws_ir_approval_sequence", aws_ir_sequence),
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
    ET.ElementTree(master).write(drawio_dir / "00_week8_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    for warning in overflows:
        print("TEXT OVERFLOW:", warning, file=sys.stderr)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io); text overflow warnings: {len(overflows)}")
    return 1 if overflows else 0


if __name__ == "__main__":
    sys.exit(main())
