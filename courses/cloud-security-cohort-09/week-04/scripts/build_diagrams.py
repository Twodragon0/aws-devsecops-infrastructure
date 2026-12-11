"""Build week-four diagrams, including the financial cloud workflow, as SVG, PNG and draw.io.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-04/scripts/build_diagrams.py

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
    def __init__(self, number: str, title: str, subtitle: str, takeaway: str, width=WIDTH, height=HEIGHT):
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

    def box(self, x, y, w, h, fill="#FFFFFF", stroke="#D8E3F0", radius=16, sw=2):
        self.items.append(Item("box", (x, y, w, h, fill, stroke, radius, sw)))

    def text(self, x, y, value, size=20, color=INK, weight=500, anchor="start", limit=None):
        if limit is not None and text_width(value, size) > limit:
            self.overflows.append(f"{self.number}: '{value}' ~{text_width(value, size):.0f}px > {limit}px")
        self.items.append(Item("text", (x, y, value, size, color, weight, anchor)))

    def line(self, points, color=BLUE, width=3, dashed=False, arrow=False):
        self.items.append(Item("line", (tuple(points), color, width, dashed, arrow)))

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


def overview() -> Scene:
    s = Scene("01", "4주차 흐름: 미확인 항목에서 개선 과제까지",
              "자산 목록 → 통합 점검 → 위험 평가 → 개선 과제 → 재점검·증적",
              "Finding은 출발점입니다. 담당자·기한·증적이 붙은 과제로 닫혀야 점검이 끝납니다.")
    s.box(70, 168, 1460, 74, WARN_FILL, WARN_LINE, 14, 1)
    s.text(100, 214, "3주차 운영표에서 넘어온 항목", 22, WARN_INK, 800)
    x = 470
    for chip in ("미설정", "미실행", "미기록", "미확인", "검사 범위 밖"):
        x = s.chip(x, 186, chip) + 16
    s.text(x + 8, 213, "→ 4주차 입력값", 19, WARN_INK, 700)
    steps = [
        ("① 자산 목록", ["계정·리전·리소스", "소유자·환경·등급", "점검 범위의 기준", "누락 = 점검 불가"], "1.1.4 · 1.2.1 · 2.1.3", BLUE),
        ("② 통합 점검", ["자동: Prowler 등", "수동: 가이드·정책", "결과 출처를 구분", "PASS ≠ 항목 충족"], "2.10.2 · 2.11.2", TEAL),
        ("③ 위험 평가", ["영향도 × 가능성", "목표 위험수준 설정", "수용은 경영진 승인", "연 1회 + 변경 시"], "1.2.3", ORANGE),
        ("④ 개선 과제", ["검사(원인) 단위", "담당자·기한·예산", "이행계획 승인", "예외는 사유·기한"], "1.2.4 · 1.3.1", PURPLE),
        ("⑤ 재점검·증적", ["같은 범위로 재확인", "증적 위치 기록", "효과성 보고", "다음 주기로 환류"], "1.3.3 · 1.4.3", RED),
    ]
    for i, (title, lines, items, color) in enumerate(steps):
        x0 = 70 + i * 297
        s.card(x0, 280, 272, 390, title, lines, color, size=19, step=46)
        s.box(x0 + 16, 590, 240, 52, "#F1F6FC", "#D5E2EF", 10, 1)
        s.text(x0 + 136, 622, "ISMS-P " + items, 16, color, 800, "middle", limit=226)
        if i < 4:
            s.line([(x0 + 276, 475), (x0 + 293, 475)], INK, 3, False, True)
    s.line([(1394, 672), (1394, 752), (206, 752), (206, 678)], MUTED, 2.5, True, True)
    s.text(800, 734, "재점검 결과는 다음 주기의 자산 목록과 위험 평가로 돌아갑니다", 18, MUTED, 700, "middle", limit=1100)
    s.text(800, 790, "상시 모니터링(6절)은 이 순환을 매일의 알림·대응으로 바꿉니다", 18, MUTED, 600, "middle", limit=1300)
    return s


def asset_inventory() -> Scene:
    s = Scene("02", "자산 식별: 점검 범위는 자산 목록이 정한다",
              "계정·리전 → 클라우드 리소스 → 워크로드 내부를 따로 확인합니다",
              "자산 목록에 없는 자원은 어떤 도구에서도 PASS도 FAIL도 받지 못합니다.")
    s.card(70, 172, 464, 400, "계정·리전 범위", [
        "Organizations 계정·OU 목록", "활성·옵트인 리전 목록", "Control Tower 등록 상태", "점검 제외 계정의 사유·승인",
    ], BLUE, step=50)
    s.card(568, 172, 464, 400, "클라우드 리소스", [
        "Resource Explorer 검색·태그", "Config 리소스 인벤토리", "Config 고급 쿼리·집계기", "태그: Owner · Environment",
    ], TEAL, step=50)
    s.card(1066, 172, 464, 400, "워크로드 내부", [
        "SSM Inventory 설치 SW", "Inspector 패키지·이미지", "관리 노드 수 ↔ 전체 EC2", "에이전트 없는 사각지대",
    ], PURPLE, step=50)
    for x, question, color in ((70, "질문: 모든 계정·리전을 보고 있나?", BLUE),
                               (568, "질문: 인덱스·기록 범위 밖은 없나?", TEAL),
                               (1066, "질문: 관리 노드가 아닌 서버는?", PURPLE)):
        s.box(x + 22, 492, 420, 56, "#F1F6FC", "#D5E2EF", 10, 1)
        s.text(x + 232, 528, question, 19, color, 800, "middle", limit=400)
    for x in (538, 1036):
        s.line([(x, 372), (x + 26, 372)], INK, 3, False, True)
    s.box(70, 598, 1460, 122, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 640, "자산 목록에 남길 필드", 22, INK, 800)
    x = 100
    for chip, color in (("자원 ARN", BLUE), ("계정·리전", BLUE), ("소유자", TEAL), ("환경", TEAL),
                        ("데이터 등급", PURPLE), ("외부 노출", RED), ("점검 도구 커버리지", ORANGE), ("확인 시각", MUTED)):
        x = s.chip(x, 660, chip, color) + 14
    s.warn(70, 742, 1460, 60, "ISMS-P 1.2.1 결함 사례: 온프레미스는 식별했지만 클라우드 등 외부 위탁 IT 서비스의 자산 식별이 누락된 경우")
    return s


def coverage() -> Scene:
    s = Scene("03", "ISMS-P 101개 항목과 자동 점검 범위",
              "Prowler 5.50.0 kisa_isms_p_2023_korean_aws 매핑 · 2026-11-20 확인",
              "자동 검사는 27개 항목에만 연결됩니다. 나머지 74개는 정책·기록·승인 같은 사람의 증적이 필요합니다.")
    s.box(70, 172, 420, 630, "#FFFFFF", "#D7E2EF", 18, 2)
    s.text(110, 320, "27", 120, INK, 800)
    s.text(272, 320, "/ 101", 44, MUTED, 700)
    s.text(110, 372, "자동 검사가 연결된 항목", 23, INK, 700, limit=350)
    s.box(110, 410, 340, 2, "#D7E2EF", "#D7E2EF", 0, 0)
    s.text(110, 545, "74", 96, INK, 800)
    s.text(110, 596, "수동 증적이 필요한 항목", 23, INK, 700, limit=350)
    s.text(110, 680, "562개 검사 중 461개가 2.10.2", 18, MUTED, 600, limit=350)
    s.text(110, 712, "영문 매핑은 자동 연결 26개", 18, MUTED, 600, limit=350)
    s.text(110, 744, "관리체계·개인정보 영역은 0개", 18, MUTED, 600, limit=350)

    s.box(520, 172, 1010, 630, "#FFFFFF", "#D7E2EF", 18, 2)
    s.text(556, 220, "영역별 항목 수", 24, INK, 800)
    s.box(556, 246, 18, 18, AUTO, AUTO, 4, 0)
    s.text(584, 262, "자동 검사 연결", 18, INK, 600)
    s.box(744, 246, 18, 18, MANUAL, MANUAL, 4, 0)
    s.text(772, 262, "수동 증적 필요", 18, INK, 600)
    base, scale, bar = 556, 7.6, 24
    for tick in (0, 25, 50, 75, 101):
        x = base + tick * scale
        s.line([(x, 300), (x, 708)], "#E3EAF2", 1)
        s.text(x, 732, str(tick), 16, MUTED, 500, "middle")
    rows = [("1. 관리체계 수립 및 운영", 0, 16, 330), ("2. 보호대책 요구사항", 27, 37, 430),
            ("3. 개인정보 처리 단계별 요구사항", 0, 21, 530), ("전체", 27, 74, 650)]
    for label, auto, manual, y in rows:
        s.text(base, y - 12, f"{label} ({auto + manual})", 19, INK, 700, limit=700)
        x = base
        if auto:
            s.box(x, y, auto * scale - 2, bar, AUTO, AUTO, 0, 0)
            x += auto * scale
        end = base + (auto + manual) * scale
        s.box(x, y, end - x, bar, MANUAL, MANUAL, 4, 0)
        s.box(x, y, 6, bar, MANUAL, MANUAL, 0, 0)
        s.text(end + 14, y + 19, f"자동 {auto} · 수동 {manual}", 18, INK, 600, limit=1500 - end - 20)
    s.line([(540, 610), (1510, 610)], "#D7E2EF", 1)
    s.text(556, 776, "자동 검사 연결 = Prowler 검사가 1개 이상 매핑된 항목입니다. 연결된 검사의 PASS가 항목 충족을 뜻하지는 않습니다.",
           16, MUTED, 600, limit=960)
    return s


def risk_to_task() -> Scene:
    s = Scene("04", "Finding에서 개선 과제 카드까지",
              "검사 단위로 묶고, 위험을 평가하고, 담당자·기한·증적을 붙입니다",
              "바로 조치하지 못하는 위험은 숨기지 않고 타당성 검토와 승인 이력으로 남깁니다.")
    s.card(70, 172, 420, 548, "① 결과 묶기", [
        "검사 1개 → 인증기준 여러 개", "예: SSH 0.0.0.0/0 허용 검사", "→ 2.6.1 · 2.6.2 · 2.6.6 · 2.10.2",
        "과제는 검사(원인) 단위", "증적은 인증기준 단위", "MUTED는 승인된 예외만",
    ], BLUE, size=18, step=48)
    s.box(530, 172, 540, 548, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(530, 172, 8, 548, ORANGE, ORANGE, 3, 0)
    s.text(557, 215, "② 위험 평가 (영향도 × 가능성)", 25, INK, 800, limit=500)
    fills = {"낮음": "#FCE9D9", "중간": "#F5B98C", "높음": "#C8561E"}
    gx, gy, cw, ch = 680, 266, 118, 92
    labels = ["높음", "중간", "낮음"]
    for r, likelihood in enumerate((3, 2, 1)):
        s.text(gx - 18, gy + r * ch + ch / 2 + 7, labels[r], 17, MUTED, 600, "end")
        for c, impact in enumerate((1, 2, 3)):
            score = impact * likelihood
            level = "높음" if score >= 6 else "중간" if score >= 3 else "낮음"
            ink = "#FFFFFF" if level == "높음" else INK
            s.box(gx + c * cw + 2, gy + r * ch + 2, cw - 4, ch - 4, fills[level], fills[level], 6, 0)
            s.text(gx + c * cw + cw / 2, gy + r * ch + 44, str(score), 26, ink, 800, "middle")
            s.text(gx + c * cw + cw / 2, gy + r * ch + 72, level, 16, ink, 700, "middle")
    s.text(gx - 18, gy - 12, "가능성", 17, INK, 700, "end")
    for c, value in enumerate(("낮음", "중간", "높음")):
        s.text(gx + c * cw + cw / 2, gy + 3 * ch + 26, value, 17, MUTED, 600, "middle")
    s.text(gx + 1.5 * cw, gy + 3 * ch + 56, "영향도 →", 17, INK, 700, "middle")
    s.text(557, 648, "처리 방식: 조치 · 수용 · 이전 · 회피", 20, INK, 800, limit=500)
    s.text(557, 684, "수용은 목표 위험수준과 경영진 승인 근거가 필요합니다", 17, MUTED, 600, limit=500)
    s.card(1110, 172, 420, 548, "③ 개선 과제 카드", [
        "과제ID · CheckId · 관련 항목", "자원 · 소유자 · 노출 경로", "위험도 · 처리 방식",
        "담당자 · 승인자 · 기한", "재점검 기준 · 증적 위치", "상태: 계획 → 조치 → 재점검",
    ], TEAL, size=18, step=48)
    s.box(92, 620, 376, 76, "#F1F6FC", "#D5E2EF", 10, 1)
    s.text(280, 652, "실습 데이터: SSH 검사 FAIL 8행", 17, BLUE, 800, "middle", limit=356)
    s.text(280, 680, "→ 개선 과제 1개 (자원 2 · 기준 4)", 17, BLUE, 800, "middle", limit=356)
    s.box(1132, 620, 376, 76, "#F1F6FC", "#D5E2EF", 10, 1)
    s.text(1320, 652, "완료 = 재점검 결과", 17, TEAL, 800, "middle", limit=356)
    s.text(1320, 680, "+ 증적 위치 + 승인 기록", 17, TEAL, 800, "middle", limit=356)
    for x in (494, 1074):
        s.line([(x, 446), (x + 32, 446)], INK, 3, False, True)
    s.warn(70, 742, 1460, 60, "단기간에 조치할 수 없는 취약점의 타당성 검토·승인 이력이 없으면 ISMS-P 2.11.2 결함 사례에 해당합니다")
    return s


def monitoring() -> Scene:
    s = Scene("06", "통합 보안 모니터링: 수집 → 중앙화 → 알림 → 대응",
              "멀티 계정의 로그와 Finding을 모으고 담당자·런북까지 연결합니다",
              "알림은 받는 사람, 판단 기준, 다음 행동이 정해져야 운영이 됩니다.")
    s.box(60, 170, 340, 560, "#FFFFFF", "#D7E2EF", 18, 2)
    s.text(84, 210, "워크로드 계정들", 24, INK, 800)
    for i, (name, color) in enumerate((("CloudTrail 조직 추적", PURPLE), ("AWS Config 기록", BLUE), ("GuardDuty", RED),
                                        ("Inspector", ORANGE), ("Security Hub", TEAL), ("VPC Flow Logs·앱 로그", MUTED))):
        y = 236 + i * 79
        s.box(84, y, 292, 60, "#F6F9FD", color, 10, 2)
        s.text(230, y + 38, name, 19, INK, 700, "middle", limit=270)
    s.card(470, 170, 420, 275, "보안 도구 계정 (Audit)", [
        "위임 관리자: GuardDuty·Inspector", "Security Hub 통합 보기", "Config 집계기", "Finding 분류·예외 처리",
    ], TEAL, size=18, step=42)
    s.card(470, 470, 420, 260, "로그 보관 계정 (Log Archive)", [
        "조직 CloudTrail → S3", "Config 기록 전달", "보존 기간·접근 최소화", "로그 파일 무결성 검증",
    ], PURPLE, size=18, step=42)
    s.card(960, 170, 300, 165, "EventBridge 규칙", ["심각도·유형 필터", "샘플 Finding으로 검증"], BLUE, size=18, step=40)
    s.card(960, 362, 300, 165, "알림·티켓", ["SNS · 채팅 · 이메일", "티켓 자동 생성"], ORANGE, size=18, step=40)
    s.card(960, 554, 300, 176, "선택: SIEM", ["Security Lake (OCSF)", "OpenSearch · Datadog"], MUTED, size=18, step=40)
    s.card(1330, 170, 210, 560, "담당자", ["1차 판단 기준", "런북 링크", "에스컬레이션", "격리 승인 조건", "종결·재발 방지", "주간 리뷰", "정기 모의훈련"], RED, size=18, step=56)
    s.line([(404, 330), (464, 330)], INK, 3, False, True)
    s.line([(404, 600), (464, 600)], INK, 3, False, True)
    s.line([(894, 252), (954, 252)], INK, 3, False, True)
    s.line([(1110, 339), (1110, 357)], INK, 3, False, True)
    s.line([(894, 640), (954, 640)], MUTED, 2.5, True, True)
    s.line([(1264, 444), (1324, 444)], INK, 3, False, True)
    s.text(800, 770, "Control Tower 기본 공유 계정: 관리 계정 · Log Archive · Audit (랜딩 존 4.0부터 Config·CloudTrail 통합은 선택)", 18, MUTED, 600, "middle", limit=1400)
    return s


def zero_trust_cnapp() -> Scene:
    s = Scene("05", "제로트러스트 핵심 요소 × AWS 점검 근거 × CNAPP",
              "KISA 제로트러스트 가이드라인 2.0의 6개 핵심 요소로 1~4주차 통제를 다시 정렬합니다",
              "제로트러스트와 CNAPP는 제품 이름이 아니라 무엇을 근거로 계속 검증하는지에 대한 지도입니다.",
              height=1000)
    cols = [(70, 250, "핵심 요소"), (330, 470, "AWS에서 확인할 통제"), (810, 470, "점검 근거·도구"), (1290, 240, "CNAPP 기능")]
    s.box(70, 168, 1460, 52, INK, INK, 10, 0)
    for x, w, title in cols:
        s.text(x + 20, 202, title, 20, "#FFFFFF", 800, limit=w - 30)
    rows = [
        ("식별자·신원", "IAM Identity Center·MFA·최소 권한", "Access Analyzer 미사용·외부 접근", "CIEM", BLUE),
        ("기기 및 엔드포인트", "관리 단말·기기 상태 기반 접근", "Verified Access 신뢰 정보·MDM 기록", "범위 밖 (EDR·MDM)", MUTED),
        ("네트워크", "SG·NACL·VPC Endpoint 정책", "Prowler 네트워크 검사·Flow Logs", "CSPM", TEAL),
        ("시스템", "Session Manager·패치·IMDSv2", "SSM Inventory·Patch Compliance", "CSPM · CWPP", PURPLE),
        ("애플리케이션·워크로드", "이미지·함수 취약점·WAF·런타임", "Inspector·GuardDuty Runtime", "CWPP · ASPM", ORANGE),
        ("데이터", "S3 공개 차단·KMS·버전 관리", "Macie·CloudTrail 데이터 이벤트", "DSPM", RED),
    ]
    for i, (pillar, control, evidence, cnapp, color) in enumerate(rows):
        y = 232 + i * 100
        s.box(70, y, 1460, 88, "#FFFFFF", "#D7E2EF", 12, 1)
        s.box(70, y, 8, 88, color, color, 3, 0)
        s.text(96, y + 53, pillar, 20, INK, 800, limit=230)
        s.text(350, y + 53, control, 19, INK, 600, limit=440)
        s.text(830, y + 53, evidence, 19, MUTED, 600, limit=440)
        s.text(1310, y + 53, cnapp, 19, color if color != MUTED else MUTED, 800, limit=210)
    s.warn(70, 846, 1460, 56, "이번 주 기록: 요소별 현재 성숙도 단계와 그 판단 근거 · 다음 단계로 가기 위한 과제 1개")
    return s


def financial_cloud_workflow() -> Scene:
    s = Scene("07", "금융권 클라우드 도입 절차",
              "전자금융감독규정 제14조의2 · 금융회사 및 전자금융업자",
              "CSP 평가 범위와 회사 자체 통제의 근거를 함께 남깁니다.",
              width=820, height=1040)
    s.text(53, 186, "도입 전에 준비할 기록", 27, INK, 800, limit=700)
    s.card(53, 215, 342, 163, "① 이용업무 중요도 평가", [
        "서비스 중단·고객 영향", "CSP 종속 위험",
    ], BLUE, size=23, step=36)
    s.card(425, 215, 342, 163, "② CSP 건전성·안전성", [
        "자체 평가 또는 대표평가 활용", "서비스·리전 범위 확인",
    ], TEAL, size=21, step=36)
    s.line([(399, 296), (420, 296)], MUTED, 2.5, arrow=True)
    s.line([(596, 382), (596, 407)], MUTED, 2.5, arrow=True)
    s.card(425, 412, 342, 163, "③ 연속성·안전성 조치", [
        "복구 계획과 보안 통제", "금융회사가 맡은 조치의 증적",
    ], TEAL, size=21, step=36)
    s.card(53, 412, 342, 163, "④ 위원회 심의·의결", [
        "정보보호위원회 심의 자료", "의결 기록",
    ], BLUE, size=21, step=36)
    s.line([(421, 490), (399, 490)], MUTED, 2.5, arrow=True)
    s.line([(224, 579), (224, 619)], MUTED, 2.5, arrow=True)
    s.card(53, 625, 714, 137, "⑤ 보고 사유가 생기면 금융감독원장에게 보고", [
        "신규 계약·기존 계약으로 신규 업무 처리 등", "보고 사유 발생일부터 3개월 이내 · 별지 제6호서식",
    ], PURPLE, size=22, step=32)
    s.card(53, 795, 714, 137, "별도 요청 시 · CPC 자료제출", [
        "감독·검사 자료요구의 범위와 기한 확인", "제출본과 접수 이력 보관",
    ], ORANGE, size=22, step=32)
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
        elif item.kind == "line":
            points, color, width, dashed, arrow = a
            coords = " ".join(f"{x},{y}" for x, y in points)
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"'
                       + (' stroke-dasharray="8 8"' if dashed else '') + (' marker-end="url(#arrow)"' if arrow else '') + '/>')
    out.append('</svg>')
    return "\n".join(out)


def drawio_page(scene: Scene) -> ET.Element:
    page = ET.Element("diagram", id="week4_" + scene.number, name=scene.number + " " + scene.title)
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
    ("01_week4_overview_flow", overview),
    ("02_asset_inventory_layers", asset_inventory),
    ("03_ismsp_automation_coverage", coverage),
    ("04_finding_to_improvement_task", risk_to_task),
    ("05_zero_trust_cnapp_map", zero_trust_cnapp),
    ("06_integrated_monitoring_architecture", monitoring),
    ("07_financial_cloud_workflow", financial_cloud_workflow),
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
    ET.ElementTree(master).write(drawio_dir / "00_week4_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    for warning in overflows:
        print("TEXT OVERFLOW:", warning, file=sys.stderr)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io); text overflow warnings: {len(overflows)}")
    return 1 if overflows else 0


if __name__ == "__main__":
    sys.exit(main())
