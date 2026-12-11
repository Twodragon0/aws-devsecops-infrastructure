"""Build the week-five diagrams (Control Tower, SCP, CloudTrail evidence) as SVG, PNG and draw.io.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-05/scripts/build_diagrams.py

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


def progression() -> Scene:
    s = Scene("01", "1~5주차 흐름: 지난 자료가 이번 실습에 쓰이는 자리",
              "네트워크 경계 → 아키텍처 → 운영표 → 개선 과제 → 여러 계정의 감사 로그",
              "4주차 카드 W4-002를 5주차에 여러 계정으로 넓힙니다. 계정마다 판정이 다르면 행을 나눕니다.")
    weeks = [
        ("1주차", ["네트워크와", "신뢰 경계"], ["서비스 운영자와", "로그 보관 담당 경계"], "티스토리 712", BLUE),
        ("2주차", ["AWS 아키텍처"], ["역할·버킷·로그", "목적지를 계정별로"], "티스토리 713", TEAL),
        ("3주차", ["보안·FinOps", "운영표"], ["데이터 이벤트 수집량", "보존 기간 검토 담당"], "티스토리 714", ORANGE),
        ("4주차", ["개선 과제와 증적"], ["W4-002: 중요 버킷", "읽기 기록 없음"], "티스토리 715", PURPLE),
        ("5주차", ["Control Tower", "SCP 거버넌스"], ["W5-001: 계정별", "판정과 재점검"], "이번 글", RED),
    ]
    for i, (title, topic, use, ref, color) in enumerate(weeks):
        x0 = 70 + i * 297
        fill = "#FFFFFF" if i < 4 else "#FDF3F3"
        s.card(x0, 176, 272, 470, title, topic, color, fill=fill, size=23, step=40)
        s.box(x0 + 18, 352, 236, 2, "#D7E2EF", "#D7E2EF", 0, 0)
        s.text(x0 + 28, 396, "이번 주에 쓰는 것", 18, color, 800, limit=226)
        for k, value in enumerate(use):
            s.text(x0 + 28, 442 + k * 38, value, 19, INK, 600, limit=226)
        s.chip(x0 + 28, 576, ref, color, 17)
        if i < 4:
            s.line([(x0 + 276, 411), (x0 + 293, 411)], INK, 3, False, True)
    s.warn(70, 680, 1460, 110, "질문: 한 계정의 로그 중지 거부 알림만 보고 두 계정 모두 읽기 기록을 남긴다고 말할 수 있을까?", 23)
    return s


def account_map() -> Scene:
    s = Scene("02", "계정 지도: 정책이 실제로 닿는 계정을 표시합니다",
              "AWS Organizations 루트 → OU → 계정 · 블로그 예시(주문·정산 운영 계정)",
              "OU 이름만 읽지 말고 실제 소속 OU, Control Tower 등록, 통제 활성화를 계정마다 확인합니다.")
    s.box(560, 166, 480, 62, INK, INK, 14, 0)
    s.text(800, 206, "AWS Organizations 루트", 22, "#FFFFFF", 800, "middle", limit=440)
    s.line([(800, 228), (800, 252), (240, 252), (240, 272)], MUTED, 2.5, False, True)
    s.line([(800, 252), (670, 252), (670, 272)], MUTED, 2.5, False, True)
    s.line([(800, 252), (1230, 252), (1230, 272)], MUTED, 2.5, False, True)

    s.card(70, 278, 340, 300, "관리 계정", ["루트 직속 · 업무 워크로드 없음", "조직 정책·조직 추적 관리"], MUTED, size=18, step=40)
    s.box(92, 430, 296, 124, "#F1F6FC", "#D5E2EF", 10, 1)
    s.text(110, 466, "SCP 적용 밖", 19, RED, 800, limit=260)
    s.text(110, 500, "관리 계정 주체", 17, MUTED, 600, limit=260)
    s.text(110, 530, "서비스 연결 역할(모든 계정)", 17, MUTED, 600, limit=260)

    s.box(440, 278, 460, 300, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(440, 278, 8, 300, PURPLE, PURPLE, 3, 0)
    s.text(467, 321, "Security OU", 25, INK, 800, limit=420)
    s.box(467, 346, 410, 92, "#F6F3FC", PURPLE, 12, 2)
    s.text(487, 382, "로그 아카이브 계정", 20, INK, 800, limit=370)
    s.text(487, 416, "중앙 로그 사본 · 열람·삭제 권한 따로 검토", 16, MUTED, 600, limit=370)
    s.box(467, 458, 410, 92, "#F6F3FC", PURPLE, 12, 2)
    s.text(487, 494, "감사(Audit) 계정", 20, INK, 800, limit=370)
    s.text(487, 528, "조회·감사 역할 운영", 16, MUTED, 600, limit=370)

    s.box(930, 278, 600, 300, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(930, 278, 8, 300, BLUE, BLUE, 3, 0)
    s.text(957, 321, "운영 OU (Workloads)", 25, INK, 800, limit=330)
    s.chip(1300, 296, "SCP 부착 지점", RED, 17)
    s.box(957, 346, 270, 92, "#EFF5FF", BLUE, 12, 2)
    s.text(977, 382, "주문 계정", 20, INK, 800, limit=230)
    s.text(977, 416, "자체 추적 · 주문 버킷", 16, MUTED, 600, limit=230)
    s.box(1243, 346, 270, 92, "#EFF5FF", BLUE, 12, 2)
    s.text(1263, 382, "정산 계정", 20, INK, 800, limit=230)
    s.text(1263, 416, "자체 추적 · 정산 버킷", 16, MUTED, 600, limit=230)
    s.box(957, 458, 556, 92, "#FFFFFF", MUTED, 12, 2)
    s.text(977, 494, "새 계정이 들어오면", 19, INK, 800, limit=520)
    s.text(977, 528, "OU 배치 · Control Tower 등록 · 통제 활성화를 다시 확인", 16, MUTED, 600, limit=520)
    s.line([(1100, 582), (1100, 612), (670, 612), (670, 584)], PURPLE, 2.5, True, True)
    s.text(885, 640, "로그 사본 전달", 17, PURPLE, 700, "middle", limit=300)

    s.box(70, 668, 1460, 124, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 708, "계정마다 표시할 항목", 22, INK, 800)
    x = 100
    for chip, color in (("실제 소속 OU", BLUE), ("Control Tower 관리 범위", TEAL), ("원하는 통제 활성화", ORANGE),
                        ("소유 팀", PURPLE), ("로그 목적지", PURPLE)):
        x = s.chip(x, 728, chip, color) + 14
    return s


def control_types() -> Scene:
    s = Scene("03", "통제의 종류는 '언제 개입하나'로 고릅니다",
              "AWS Control Tower 통제: 사전 예방(proactive) · 예방 · 탐지",
              "로그 중지 요청을 그 자리에서 막으려면 예방, 바뀐 설정을 찾으려면 탐지 통제를 검토합니다.")
    s.line([(110, 196), (1490, 196)], MUTED, 3, False, True)
    for x, label in ((290, "배포 전"), (800, "API 요청 시점"), (1310, "배포 후")):
        s.box(x - 95, 178, 190, 36, BG, BG, 0, 0)
        s.text(x, 204, label, 19, MUTED, 800, "middle", limit=180)
    cols = [
        ("사전 예방 (proactive)", TEAL, ["지원 자원을 CloudFormation으로", "배포하기 전에 속성을 검사"],
         "CloudFormation Hooks", ["지원 리소스·배포 경로", "배포 검사 결과"]),
        ("예방", BLUE, ["정책으로 허용 범위를 제한해", "특정 API 동작을 거부"],
         "SCP · RCP 등 조직 정책", ["적용 정책과 대상 OU", "거부 이벤트"]),
        ("탐지", ORANGE, ["이미 배포된 자원의 설정을", "검사해 위반을 발견"],
         "AWS Config 규칙", ["평가 결과·대상 리소스", "평가 시각"]),
    ]
    for i, (title, color, what, impl, evidence) in enumerate(cols):
        x0 = 70 + i * 500
        s.box(x0, 236, 460, 430, "#FFFFFF", "#D7E2EF", 18, 2)
        s.box(x0, 236, 8, 430, color, color, 3, 0)
        s.text(x0 + 28, 282, title, 26, INK, 800, limit=410)
        for k, value in enumerate(what):
            s.text(x0 + 28, 326 + k * 34, value, 19, MUTED, 600, limit=410)
        s.text(x0 + 28, 424, "구현 수단", 17, color, 800)
        s.box(x0 + 26, 438, 408, 50, "#F1F6FC", "#D5E2EF", 10, 1)
        s.text(x0 + 46, 471, impl, 19, INK, 800, limit=370)
        s.text(x0 + 28, 532, "확인할 근거", 17, color, 800)
        for k, value in enumerate(evidence):
            s.text(x0 + 28, 572 + k * 36, "· " + value, 19, INK, 600, limit=410)
        if i < 2:
            s.line([(x0 + 464, 451), (x0 + 496, 451)], INK, 3, False, True)
    s.warn(70, 692, 1460, 104, "수업의 SCP는 예방 통제를 읽기 위한 예시입니다. 도입 전 기존 통제와의 중복 · 시험 OU · 되돌릴 담당자를 확인", 20)
    return s


def scp_vs_evidence() -> Scene:
    s = Scene("04", "SCP가 막는 것과, 따로 입증해야 하는 것",
              "추적 변경 거부(관리 이벤트)  ≠  중요 버킷 읽기 기록(S3 데이터 이벤트)",
              "변경 거부 한 건은 그 요청의 결과만 설명합니다. 읽기 기록은 선택자 · 시험 읽기 · 도착 기록으로 입증합니다.")
    s.box(70, 168, 720, 632, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(70, 168, 8, 632, BLUE, BLUE, 3, 0)
    s.text(98, 212, "SCP가 거부하는 추적 변경", 25, INK, 800, limit=660)
    s.text(98, 246, "멤버 계정 주체 · 자기 계정이 관리하는 추적", 17, MUTED, 600, limit=660)
    actions = [("StopLogging", "기록 중지"), ("DeleteTrail", "추적 삭제"),
               ("UpdateTrail", "목적지 등 설정 변경"), ("PutEventSelectors", "이벤트 선택자 변경")]
    for i, (api, meaning) in enumerate(actions):
        y = 268 + i * 62
        s.box(98, y, 664, 50, "#EFF5FF", "#C9DAF5", 10, 1)
        s.text(118, y + 33, "cloudtrail:" + api, 19, BLUE, 800, limit=380)
        s.text(742, y + 33, meaning, 18, INK, 600, "end", limit=240)
    s.text(98, 552, "예외 (aws:PrincipalArn)", 18, TEAL, 800, limit=660)
    s.text(98, 584, "AWSControlTowerExecution · ExampleSecurityBreakGlass", 17, INK, 600, limit=660)
    s.text(98, 630, "SCP 적용 밖", 18, RED, 800, limit=660)
    s.text(98, 662, "관리 계정 주체 · 서비스 연결 역할", 17, INK, 600, limit=660)
    s.text(98, 708, "이 SCP 범위 밖 (별도 검토)", 18, ORANGE, 800, limit=660)
    s.text(98, 740, "로그 버킷 정책 · KMS 키 권한", 17, INK, 600, limit=660)
    s.text(98, 776, "조직 추적은 멤버 계정에서 조회만, 수정·중지 불가", 16, MUTED, 600, limit=660)

    s.box(830, 168, 700, 632, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(830, 168, 8, 632, ORANGE, ORANGE, 3, 0)
    s.text(858, 212, "SCP로 증명되지 않는 것", 25, INK, 800, limit=640)
    s.text(858, 246, "중요 버킷의 s3:GetObject 읽기 기록", 17, MUTED, 600, limit=640)
    s.box(858, 268, 644, 76, WARN_FILL, WARN_LINE, 10, 1)
    s.text(1180, 300, "추적 기본값: 객체 단위 데이터 이벤트 미기록", 19, WARN_INK, 800, "middle", limit=610)
    s.text(1180, 330, "선택자에 넣은 버킷·작업만 기록 · 소급 생성 없음", 17, WARN_INK, 600, "middle", limit=610)
    s.text(858, 392, "읽기 기록을 입증하는 세 가지 근거", 19, ORANGE, 800, limit=640)
    proofs = [("1", "선택자", "대상 버킷과 읽기 작업을 포함"),
              ("2", "시험 읽기", "승인된 주체 · 시험 시각 기록"),
              ("3", "도착 기록", "중앙 보관 위치의 같은 GetObject")]
    for i, (no, head, body) in enumerate(proofs):
        y = 416 + i * 92
        s.box(858, y, 644, 76, "#FFF8F1", "#F1D6B8", 12, 1)
        s.box(876, y + 16, 44, 44, ORANGE, ORANGE, 22, 0)
        s.text(898, y + 46, no, 22, "#FFFFFF", 800, "middle")
        s.text(940, y + 46, head, 20, INK, 800, limit=150)
        s.text(1090, y + 46, body, 18, MUTED, 600, limit=400)
    s.text(858, 724, "데이터 이벤트는 추가 요금 · 수집량과 보존 기간을", 17, MUTED, 600, limit=640)
    s.text(858, 754, "3주차 운영표 담당자와 함께 정합니다", 17, MUTED, 600, limit=640)
    return s


def evidence_flow() -> Scene:
    s = Scene("05", "로그 흐름과 계정별 판정: 어느 카드를 닫을 수 있나",
              "멤버 계정 추적 → 로그 아카이브(중앙 보관) → 관제(SIEM) · 가상 점검 기록",
              "완료 기준은 '시험 읽기 한 건을 중앙 보관 위치에서 다시 찾을 수 있다'입니다. 정산 계정은 카드를 열어 둡니다.",
              height=1000)
    flow = [
        (70, 300, "운영 계정 추적", ["주문 · 정산 계정", "관리 + 선택한 데이터 이벤트"], BLUE),
        (420, 300, "로그 아카이브 계정", ["중앙 S3 보관", "보존·접근·암호화 확인"], PURPLE),
        (770, 300, "관제 (SIEM)", ["예: Datadog Cloud SIEM", "탐지 규칙 → 보안 신호"], TEAL),
        (1120, 410, "보안 당번 · 담당자", ["15분 런북으로 확인", "카드에 증적 ID 기록"], RED),
    ]
    for i, (x, w, title, lines, color) in enumerate(flow):
        s.card(x, 168, w, 176, title, lines, color, size=17, step=34)
        if i < 3:
            s.line([(x + w + 4, 256), (flow[i + 1][0] - 6, 256)], INK, 3, False, True)
    s.text(800, 382, "조직 추적(organization trail)은 관리 계정이 만들고, 멤버 계정은 조회만 할 수 있습니다", 17, MUTED, 600, "middle", limit=1400)

    s.box(70, 410, 1460, 400, "#FFFFFF", "#D7E2EF", 18, 2)
    cols = [(70, 520, "증적 (가상 점검 기록)"), (590, 470, "주문 계정"), (1060, 470, "정산 계정")]
    s.box(70, 410, 1460, 54, INK, INK, 18, 0)
    s.box(70, 440, 1460, 24, INK, INK, 0, 0)
    for x, w, title in cols:
        s.text(x + 24, 446, title, 20, "#FFFFFF", 800, limit=w - 40)
    rows = [
        ("추적 중지·삭제·선택자 변경 요청", ("명시적 SCP 거부 확인", INK), ("명시적 SCP 거부 확인", INK)),
        ("중요 버킷 객체 읽기 선택자", ("주문 버킷 포함", TEAL), ("정산 버킷 누락", RED)),
        ("승인된 시험 읽기", ("10:00 KST 성공", INK), ("10:02 KST 성공", INK)),
        ("중앙 보관 위치에서 재조회", ("같은 버킷·역할·시각의 GetObject", TEAL), ("시험 이벤트 미확인", RED)),
    ]
    for i, (label, a, b) in enumerate(rows):
        y = 464 + i * 64
        if i:
            s.line([(90, y), (1510, y)], "#E3EAF2", 1)
        s.text(94, y + 41, label, 18, INK, 700, limit=480)
        s.text(614, y + 41, a[0], 18, a[1], 700, limit=430)
        s.text(1084, y + 41, b[0], 18, b[1], 700, limit=430)
    s.box(590, 734, 450, 60, "#E6F4F2", TEAL, 12, 2)
    s.text(815, 772, "판정: 기준 충족", 20, TEAL, 800, "middle", limit=420)
    s.box(1060, 734, 450, 60, "#FBEAEA", RED, 12, 2)
    s.text(1285, 772, "판정: 미충족 · 카드 유지", 20, RED, 800, "middle", limit=420)
    s.text(94, 772, "판정", 20, INK, 800)
    s.warn(70, 836, 1460, 66, "정산팀 다음 행동: 대상 버킷·읽기 작업·예상 이벤트 수로 변경 검토 요청 → 반영 후 새 시험 읽기로 도착 확인", 19)
    return s


def runbook() -> Scene:
    s = Scene("06", "알림을 받은 사람이 처음 15분에 할 일",
              "트리거: 멤버 계정의 일반 IAM 주체가 StopLogging을 호출하고 거부됨 (모의 이벤트 E1)",
              "같은 시각이라는 사실만으로 WAF 차단과 AWS 역할을 같은 행위자로 묶지 않습니다.")
    lanes = [
        ("보안 당번", BLUE, [("관리 이벤트 확인", "계정·역할·대상 추적·시각·오류"),
                          ("SIEM 신호의 원본", "어떤 이벤트에서 신호가 났나"),
                          ("거부 vs 중지 성공", "대응 우선순위가 다릅니다")]),
        ("서비스 담당자", TEAL, [("변경 티켓 대조", "승인된 작업이었나"),
                             ("시험 이벤트 도착", "중요 버킷 기록이 중앙에 있나"),
                             ("지연 의심 시", "조회 시간대·전달 상태·재조회 시각")]),
        ("엣지 담당자", ORANGE, [("WAF 차단 기록", "같은 시각 Cloudflare 이벤트"),
                             ("별도 관측으로", "동일 행위자로 단정하지 않음"),
                             ("연결 근거 확인", "요청 경로·Ray ID·앱 추적 기록")]),
    ]
    for i, (title, color, items) in enumerate(lanes):
        x0 = 70 + i * 495
        s.card(x0, 172, 460, 410, title, [], color)
        for k, (head, body) in enumerate(items):
            y = 236 + k * 112
            s.box(x0 + 24, y, 412, 96, "#F6F9FD", "#D5E2EF", 10, 1)
            s.text(x0 + 44, y + 38, head, 20, color, 800, limit=372)
            s.text(x0 + 44, y + 74, body, 18, INK, 600, limit=372)
        s.box(x0 + 300, 186, 140, 36, "#F1F6FC", "#D5E2EF", 18, 1)
        s.text(x0 + 370, 211, "0–15분", 17, color, 800, "middle", limit=130)
    s.box(70, 604, 715, 192, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(70, 604, 8, 192, RED, RED, 3, 0)
    s.text(98, 646, "미승인 시도", 23, RED, 800, limit=660)
    s.text(98, 690, "사고 대응 담당자에게 인계", 19, INK, 600, limit=660)
    s.text(98, 728, "조사 기록을 카드에 남깁니다", 19, INK, 600, limit=660)
    s.text(98, 770, "실제 필드 이름·오류 표현은 파싱 결과로 검증", 17, MUTED, 600, limit=660)
    s.box(815, 604, 715, 192, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(815, 604, 8, 192, TEAL, TEAL, 3, 0)
    s.text(843, 646, "승인된 시험", 23, TEAL, 800, limit=660)
    s.text(843, 690, "시험 ID와 결과를 카드에 연결", 19, INK, 600, limit=660)
    s.text(843, 728, "수집 점검: 시험 이벤트가 허용 지연 안에 도착?", 19, INK, 600, limit=660)
    s.text(843, 770, "수업용 허용 지연 10분 · 운영 적용 시 다시 정함", 17, MUTED, 600, limit=660)
    return s

def policy_scope() -> Scene:
    s = Scene("07", "SCP와 RCP는 어디에 적용될까?",
              "운영 OU의 주문·정산 계정에서 정책 검토하기",
              "두 정책은 권한의 상한을 정합니다. 기존 IAM·리소스 정책도 함께 확인합니다.",
              width=940, height=780)
    s.card(53, 167, 834, 116, "AWS Organizations · 운영 OU", [
        "주문 계정과 정산 계정의 실제 소속 및 정책 연결을 확인",
    ], BLUE, size=23)
    s.line([(470, 287), (470, 321), (252, 321), (252, 349)], MUTED, 2.5, False, True)
    s.line([(470, 321), (687, 321), (687, 349)], MUTED, 2.5, False, True)
    s.card(53, 354, 399, 213, "SCP · 요청 주체", [
        "IAM 사용자·역할(root 포함)",
        "주문 계정 역할의 감사 설정",
        "변경 요청이 허용되는지 확인",
    ], PURPLE, size=24, step=38)
    s.card(487, 354, 400, 213, "RCP · 접근 대상", [
        "지원 대상 멤버 계정 리소스",
        "정산 버킷에 대한 외부 주체의",
        "접근이 허용되는지 확인",
    ], ORANGE, size=24, step=38)
    s.text(53, 614, "SCP · 관리 계정의 주체와 서비스 연결 역할은 적용 범위에서 제외", 21, MUTED, 700, limit=834)
    s.text(53, 651, "RCP · 서비스와 작업이 RCP를 지원하는지 먼저 확인", 21, MUTED, 700, limit=834)
    return s


def badge(s: Scene, x, y, number, color=INK, r=17):
    """Numbered flow marker (drawn, not a ① glyph, so every font renders it)."""
    s.box(x - r, y - r, 2 * r, 2 * r, color, "#FFFFFF", r, 2)
    s.text(x, y + r * 0.42, number, r * 1.15, "#FFFFFF", 800, "middle")


def overview() -> Scene:
    s = Scene("00", "5주차 한눈에 보기",
              "AWS Control Tower·SCP 거버넌스와 Datadog·Splunk 통합 관제",
              "결과물은 카드 W5-001 한 장: 계정별 판정, 증적 ID, 담당자, 재점검 기한, ISMS-P 항목.")
    s.box(70, 168, 1460, 112, WARN_FILL, WARN_LINE, 16, 1)
    s.text(800, 214, "이번 주 질문", 22, WARN_INK, 800, "middle")
    s.text(800, 258, "로그 중지 거부 알림 한 건으로 두 계정의 읽기 기록을 말할 수 있을까?", 30, WARN_INK, 800, "middle", limit=1400)
    steps = [("거버넌스 지도", "누가 정하고 확인하나", INK),
             ("계정 구조", "OU · SCP · RCP", BLUE),
             ("로그 수집", "CloudTrail · 데이터", TEAL),
             ("SIEM 탐지", "Datadog · Splunk", PURPLE),
             ("대응", "처음 15분 런북", RED),
             ("ISMS-P 증적", "인증 기준에 연결", ORANGE)]
    for i, (head, body, color) in enumerate(steps):
        x0 = 70 + i * 246
        s.box(x0, 312, 222, 176, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x0, 312, 222, 10, color, color, 4, 0)
        badge(s, x0 + 111, 362, str(i + 1), color, 21)
        s.text(x0 + 111, 424, head, 27, INK, 800, "middle", limit=206)
        s.text(x0 + 111, 464, body, 18, MUTED, 600, "middle", limit=206)
        if i < 5:
            s.line([(x0 + 224, 400), (x0 + 244, 400)], INK, 3, False, True)
    s.box(70, 516, 1460, 290, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 562, "수업이 끝나면 할 수 있는 것", 25, INK, 800)
    goals = [("1", "정책이 실제로 닿는 계정을 OU 지도에 표시한다", BLUE),
             ("2", "SCP 거부와 읽기 기록 수집을 서로 다른 근거로 입증한다", TEAL),
             ("3", "같은 탐지를 Datadog 질의와 SPL로 각각 쓴다", PURPLE),
             ("4", "통제와 증적을 ISMS-P 인증 기준 항목에 연결한다", ORANGE)]
    for i, (no, value, color) in enumerate(goals):
        y = 610 + i * 50
        badge(s, 122, y - 9, no, color, 18)
        s.text(156, y, value, 25, INK, 700, limit=1340)
    return s


def governance_map() -> Scene:
    s = Scene("08", "제로트러스트 거버넌스 지도: 이번 주는 어디일까?",
              "참고: QueryPie Zero Trust Framework V4 구성도를 수업용으로 단순화해 다시 그림 · 제품명은 예시",
              "AWS Organizations·Control Tower·SCP·RCP는 '클라우드 계정 가드레일' 층입니다. 모든 층은 로그로 증명합니다.")
    left = [("1", "신원", ["IdP + SSO · MFA", "IAM Identity Center 연동"], BLUE),
            ("2", "기기 신뢰", ["MDM 등록 · EDR 상태", "등록된 기기만 접속"], TEAL),
            ("3", "네트워크 접근", ["평면 VPN 대신 ZTNA", "SSL 검사 · DLP"], PURPLE)]
    for i, (no, head, lines, color) in enumerate(left):
        y = 170 + i * 160
        s.card(70, y, 420, 146, "", lines, color, size=18, step=30)
        badge(s, 112, y + 35, no, color, 17)
        s.text(142, y + 43, head, 25, INK, 800, limit=330)
    s.text(280, 670, "사용자·기기 쪽: 세션마다 확인", 18, MUTED, 700, "middle", limit=420)
    right = [("4", "클라우드 계정 가드레일", ["Organizations · Control Tower", "SCP · RCP  ← 이번 주"], RED, "#FDF3F3"),
             ("5", "자원 접근 통제", ["자원마다 ACL · 특권 접근", "DB·서버 접근 통제(예: DAC/SAC)"], BLUE, "#FFFFFF"),
             ("6", "클라우드 보안 상태", ["CNAPP: CSPM · CWPP", "CIEM · DSPM"], TEAL, "#FFFFFF"),
             ("7", "SaaS", ["CASB · SSPM", "협업 도구 설정 점검"], PURPLE, "#FFFFFF"),
             ("8", "엣지", ["Anti-bot · API 방화벽 · WAF", "IPS · DDoS  (1주차 Cloudflare)"], ORANGE, "#FFFFFF"),
             ("9", "개발 파이프라인", ["SAST · 시크릿 · SCA · IaC", "컨테이너 스캔 · DAST (6~7주차)"], INK, "#FFFFFF")]
    for i, (no, head, lines, color, fill) in enumerate(right):
        x0 = 540 + (i % 2) * 500
        y = 170 + (i // 2) * 160
        s.card(x0, y, 490, 146, "", lines, color, fill=fill, size=18, step=30)
        badge(s, x0 + 42, y + 35, no, color, 17)
        s.text(x0 + 72, y + 43, head, 25, INK, 800, limit=400)
    s.text(1035, 670, "자원 쪽: 요청이 닿는 곳마다 정책 집행", 18, MUTED, 700, "middle", limit=980)
    s.box(70, 692, 1460, 110, "#EEF6F5", TEAL, 16, 2)
    badge(s, 112, 747, "10", TEAL, 19)
    s.text(146, 738, "로그 · SIEM: 위 아홉 층이 실제로 동작했는지 기록으로 증명", 24, INK, 800, limit=1360)
    s.text(146, 776, "CloudTrail · 데이터 이벤트 → 중앙 보관 → Datadog / Splunk 탐지 → 런북 → ISMS-P 증적", 19, MUTED, 600, limit=1360)
    return s


def siem_flow() -> Scene:
    s = Scene("09", "같은 탐지를 Datadog과 Splunk로 쓰기",
              "추적 변경 4종(StopLogging·DeleteTrail·UpdateTrail·PutEventSelectors) · 질의는 수업용 예시",
              "제품이 달라도 판정은 같아야 합니다. E1은 '거부된 변경 시도'이고, 성공한 변경과 우선순위가 다릅니다.",
              height=1000)
    s.card(70, 170, 330, 150, "CloudTrail", ["조직 추적 · 계정 자체 추적", "관리 이벤트 + 데이터 이벤트"], BLUE, size=17, step=32)
    s.card(450, 170, 330, 150, "로그 아카이브 S3", ["중앙 보관 버킷", "새 객체가 쌓일 때마다 전달"], PURPLE, size=17, step=32)
    s.line([(404, 245), (444, 245)], INK, 3, False, True)
    s.line([(784, 225), (830, 225), (830, 380), (850, 380)], INK, 3, False, True)
    s.line([(830, 225), (830, 660), (850, 660)], INK, 3, False, True)

    lanes = [
        (340, "Datadog Cloud SIEM", PURPLE,
         ["수집: S3에서 자동 구독 · Forwarder (Firehose는 CloudWatch Logs 경유)",
          "기본 규칙: AWS CloudTrail configuration modified",
          "기본 규칙: AWS Disable Cloudtrail with event selectors"],
         ["source:cloudtrail @evt.name:(StopLogging OR DeleteTrail", "OR UpdateTrail OR PutEventSelectors) @error.kind:AccessDenied"]),
        (620, "Splunk (Add-on for AWS)", TEAL,
         ["수집: S3 알림 → SNS → SQS → SQS-Based S3 입력",
          "sourcetype=aws:cloudtrail · 탐지 모음: Splunk Security Content",
          "공개 탐지 예: AWS Defense Evasion Stop Logging Cloudtrail"],
         ["sourcetype=aws:cloudtrail eventSource=cloudtrail.amazonaws.com",
          "eventName IN (\"StopLogging\", \"DeleteTrail\", \"UpdateTrail\",",
          "\"PutEventSelectors\") errorCode=\"AccessDenied\""]),
    ]
    for top, title, color, lines, query in lanes:
        s.box(850, top, 680, 256, "#FFFFFF", "#D7E2EF", 18, 2)
        s.box(850, top, 8, 256, color, color, 3, 0)
        s.text(876, top + 40, title, 24, INK, 800, limit=630)
        for k, value in enumerate(lines):
            s.text(876, top + 78 + k * 30, value, 16, MUTED, 600, limit=640)
        s.box(870, top + 162, 640, 84, "#0F1D2E", "#0F1D2E", 10, 0)
        for k, value in enumerate(query):
            s.text(886, top + 186 + k * 26, value, 15, "#E6EDF6", 600, limit=610)
    s.box(70, 360, 710, 250, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(70, 360, 8, 250, RED, RED, 3, 0)
    s.text(98, 402, "모의 기록 E1로 맞춰 보기", 23, INK, 800, limit=660)
    rows = [("E1 11:16", "learning-dev · StopLogging · AccessDenied"),
            ("Datadog", "위 질의에 일치 → 사용자 규칙의 보안 신호"),
            ("Splunk", "위 SPL에 일치 → 탐지 결과(finding)"),
            ("판정", "거부된 시도 · 호출 역할·티켓·추적 상태 확인")]
    for i, (head, body) in enumerate(rows):
        y = 446 + i * 40
        s.text(98, y, head, 18, RED if i == 0 else INK, 800, limit=130)
        s.text(240, y, body, 18, INK, 600, limit=520)
    s.box(70, 636, 710, 240, WARN_FILL, WARN_LINE, 18, 1)
    s.text(98, 678, "기본 제공 규칙을 그대로 믿지 말고 확인할 것", 21, WARN_INK, 800, limit=660)
    notes = ["Splunk 공개 탐지 3종은 errorCode=success만 봅니다 → E1 미탐",
             "PutEventSelectors는 Splunk 공개 탐지에 없어 직접 작성",
             "필드 이름은 실제 수집 로그의 facet·필드로 확인",
             "수집량이 곧 비용: 분석 대상 로그를 범위로 정함"]
    for i, value in enumerate(notes):
        s.text(98, 720 + i * 38, "· " + value, 17, WARN_INK, 600, limit=660)
    return s


def reference_architecture() -> Scene:
    s = Scene("10", "멀티 계정 감사 로그 구성도",
              "번호 순서대로 설명합니다 · 계정·버킷 이름은 수업용 가상 값 · (선택)은 선택 구성",
              "정책(②)은 위에서 아래로, 로그(③④)는 계정에서 로그 아카이브로, 탐지(⑤⑥)는 아카이브에서 SIEM으로 흐릅니다.",
              height=1000)
    # left: IdP + legend
    s.card(70, 172, 230, 132, "외부 IdP", ["예: Okta", "SAML · SCIM"], BLUE, size=17, step=28)
    s.box(70, 330, 230, 540, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(90, 368, "범례", 20, INK, 800)
    legend = [("1", ["IdP → Identity", "Center 연동"], BLUE),
              ("2", ["OU(보안 OU 포함)에", "SCP · RCP 부착"], RED),
              ("3", ["조직 추적 → 로그 보관"], PURPLE),
              ("4", ["계정 자체 추적", "(데이터 이벤트) → 보관"], ORANGE),
              ("5", ["S3 → SNS → SQS", "→ Splunk"], TEAL),
              ("6", ["S3 → Datadog", "(Forwarder·자동 구독)"], PURPLE),
              ("7", ["경보 → 보안 당번"], RED)]
    y = 408
    for no, values, color in legend:
        badge(s, 100, y - 6, no, color, 14)
        for k, value in enumerate(values):
            s.text(124, y + k * 24, value, 15, INK, 600, limit=168)
        y += 30 + 24 * len(values)
    # organizations container
    s.box(330, 160, 840, 720, "#FBFCFE", MUTED, 18, 2)
    s.text(352, 192, "AWS Organizations 루트", 20, MUTED, 800, limit=400)
    s.box(350, 208, 800, 116, "#FFFFFF", INK, 14, 2)
    s.text(372, 244, "관리 계정", 22, INK, 800, limit=300)
    x = 372
    for chip, color in (("Organizations", INK), ("Control Tower", BLUE), ("IAM Identity Center", BLUE), ("조직 추적 생성", PURPLE)):
        x = s.chip(x, 266, chip, color, 16) + 10
    ous = [(350, 200, "Sandbox OU", ORANGE), (570, 280, "Workloads OU", BLUE), (870, 280, "Security OU", PURPLE)]
    for x0, w, name, color in ous:
        s.box(x0, 372, w, 492, "#FFFFFF", color, 14, 2)
        s.text(x0 + 16, 404, name, 19, color, 800, limit=w - 30)
        s.box(x0 + 16, 416, 84, 26, "#FBEAEA", RED, 13, 1)
        s.text(x0 + 58, 434, "SCP·RCP", 13, RED, 800, "middle")
    # sandbox account
    s.box(366, 460, 168, 120, "#FFF8F1", ORANGE, 10, 1)
    s.text(380, 492, "learning-dev", 16, INK, 800, limit=145)
    s.text(380, 522, "실습 계정", 14, MUTED, 600, limit=145)
    s.text(380, 548, "자체 추적", 14, MUTED, 600, limit=145)
    # workload accounts
    for k, (name, sub) in enumerate((("주문 계정", "주문 버킷 포함"), ("정산 계정", "정산 버킷 누락"))):
        y0 = 460 + k * 150
        s.box(586, y0, 248, 130, "#EFF5FF", BLUE, 10, 1)
        s.text(602, y0 + 34, name, 18, INK, 800, limit=220)
        s.text(602, y0 + 66, "CloudTrail 자체 추적", 14, MUTED, 600, limit=220)
        s.text(602, y0 + 94, "선택자: " + sub, 14, RED if k else TEAL, 700, limit=225)
    s.text(586, 784, "강의 실습: learning-prod", 14, MUTED, 600, limit=250)
    # security accounts
    s.box(886, 460, 248, 190, "#F6F3FC", PURPLE, 10, 1)
    s.text(902, 494, "로그 아카이브 계정", 18, INK, 800, limit=225)
    s.box(902, 512, 216, 50, "#FFFFFF", PURPLE, 8, 1)
    s.text(1010, 544, "중앙 S3 버킷", 16, PURPLE, 800, "middle", limit=200)
    s.text(902, 590, "KMS 암호화(선택)", 14, MUTED, 600, limit=225)
    s.text(902, 618, "열람·삭제 권한 따로 검토", 14, MUTED, 600, limit=225)
    s.box(886, 678, 248, 130, "#FFFFFF", MUTED, 10, 1)
    s.text(902, 712, "감사(Audit) 계정", 18, INK, 800, limit=225)
    s.text(902, 742, "조회·감사 역할", 14, MUTED, 600, limit=225)
    s.text(902, 770, "(선택) 보안 서비스 위임 관리자", 14, MUTED, 600, limit=225)
    # SIEM column
    s.box(1210, 160, 320, 104, "#FFFFFF", MUTED, 14, 2)
    s.text(1370, 200, "SIEM (택1 또는 병행)", 19, INK, 800, "middle", limit=300)
    s.text(1370, 234, "같은 탐지 규칙을 양쪽에", 15, MUTED, 600, "middle", limit=300)
    s.card(1210, 300, 320, 170, "Splunk", ["Add-on for AWS", "SQS-Based S3 입력", "aws:cloudtrail"], TEAL, size=16, step=28)
    s.card(1210, 500, 320, 170, "Datadog", ["Cloud SIEM", "S3: Forwarder · 자동 구독", "(Firehose: CloudWatch Logs 경유)"], PURPLE, size=16, step=28)
    s.card(1210, 720, 320, 150, "보안 당번", ["15분 런북", "증적 ID를 카드에 기록"], RED, size=16, step=28)
    # flows
    s.line([(300, 238), (350, 238)], BLUE, 3, False, True)
    badge(s, 325, 216, "1", BLUE, 14)
    s.line([(450, 324), (450, 370)], RED, 2.5, True, True)
    s.line([(710, 324), (710, 370)], RED, 2.5, True, True)
    s.line([(960, 324), (960, 370)], RED, 2.5, True, True)
    badge(s, 580, 348, "2", RED, 14)
    s.line([(1050, 324), (1050, 458)], PURPLE, 3, False, True)
    badge(s, 1078, 350, "3", PURPLE, 14)
    s.line([(834, 525), (884, 525)], ORANGE, 3, False, True)
    s.line([(834, 675), (860, 675), (860, 628), (884, 628)], ORANGE, 3, False, True)
    badge(s, 858, 498, "4", ORANGE, 14)
    s.line([(1134, 537), (1172, 537), (1172, 385), (1208, 385)], TEAL, 3, False, True)
    badge(s, 1190, 460, "5", TEAL, 14)
    s.line([(1134, 588), (1208, 588)], PURPLE, 3, False, True)
    badge(s, 1172, 618, "6", PURPLE, 14)
    s.line([(1370, 670), (1370, 718)], RED, 3, False, True)
    badge(s, 1400, 694, "7", RED, 14)
    s.line([(1530, 385), (1548, 385), (1548, 795), (1532, 795)], RED, 2.5, False, True)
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
    page = ET.Element("diagram", id="week5_" + scene.number, name=scene.number + " " + scene.title)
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
    ("00_week5_overview", overview),
    ("01_week1_to_5_progression", progression),
    ("02_ou_account_map", account_map),
    ("03_control_types_timing", control_types),
    ("04_scp_blocks_vs_evidence", scp_vs_evidence),
    ("05_log_flow_account_verdict", evidence_flow),
    ("06_first_15_minutes_runbook", runbook),
    ("07_scp_rcp_scope", policy_scope),
    ("08_zero_trust_governance_map", governance_map),
    ("09_siem_same_detection", siem_flow),
    ("10_multi_account_reference_architecture", reference_architecture),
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
    ET.ElementTree(master).write(drawio_dir / "00_week5_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    for warning in overflows:
        print("TEXT OVERFLOW:", warning, file=sys.stderr)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io); text overflow warnings: {len(overflows)}")
    return 1 if overflows else 0


if __name__ == "__main__":
    sys.exit(main())
