"""Build the week-six diagrams (container and Kubernetes basics, build/deploy/run controls, runtime response) as SVG, PNG and draw.io.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-06/scripts/build_diagrams.py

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
    s = Scene("01", "1~6주차 흐름: 지난 자료가 이번 실습에 쓰이는 자리",
              "네트워크 경계 → 아키텍처 → 운영표 → 개선 과제 → 계정·로그 → 컨테이너 런타임",
              "5주차 카드 W5-001에서 확보한 읽기 기록이, 6주차에는 파드 역할이 무엇을 읽었는지 확인하는 근거가 됩니다.")
    weeks = [
        ("1주차", ["네트워크와", "신뢰 경계"], ["진입점·파드 통신", "AWS API 경로 구분"], "티스토리 712", BLUE),
        ("2주차", ["AWS 아키텍처"], ["VPC·노드 보안 그룹", "호스트 격리 수단"], "티스토리 713", TEAL),
        ("3주차", ["보안·FinOps", "운영표"], ["스캔·런타임 탐지", "비용 담당자"], "티스토리 714", ORANGE),
        ("4주차", ["개선 과제와", "증적"], ["이미지 취약점을", "담당자·기한으로"], "티스토리 715", PURPLE),
        ("5주차", ["Control Tower", "SCP·감사 로그"], ["W5-001 GetObject", "파드 역할 조사 근거"], "티스토리 716", RED),
        ("6주차", ["K8s 기초와", "런타임 보안"], ["W6-001 단계별", "점검·격리·복구"], "이번 글", RED),
    ]
    for i, (title, topic, use, ref, color) in enumerate(weeks):
        x0 = 60 + i * 250
        fill = "#FFFFFF" if i < 5 else "#FDF3F3"
        s.card(x0, 176, 232, 470, title, topic, color, fill=fill, size=21, step=36)
        s.box(x0 + 16, 344, 200, 2, "#D7E2EF", "#D7E2EF", 0, 0)
        s.text(x0 + 26, 390, "이번 주에 쓰는 것", 18, color, 800, limit=190)
        for k, value in enumerate(use):
            s.text(x0 + 26, 436 + k * 36, value, 17, INK, 600, limit=190)
        s.chip(x0 + 26, 576, ref, color, 16)
        if i < 5:
            s.line([(x0 + 235, 411), (x0 + 247, 411)], INK, 3, False, True)
    s.warn(60, 680, 1480, 110, "질문: 셸 실행 알림을 받았을 때, 파드를 지우기 전에 무엇을 막고 무엇을 남겨야 할까?", 23)
    return s


def stage_checklist() -> Scene:
    s = Scene("02", "단계별 컨테이너 점검표: 빌드 · 배포 · 실행",
              "단계마다 통제 하나와, 그 통제가 동작한다는 증거 하나를 적습니다",
              "탐지가 잘 된다고 빌드·배포의 빈칸이 메워지지는 않습니다. 세 칸을 모두 채워야 카드를 닫습니다.")
    cols = [
        ("빌드", "이미지를 정한다", BLUE,
         ["작은 베이스 이미지", "비root 사용자 (USER · runAsNonRoot)", "digest 고정 · ECR 태그 변경 불가",
          "향상된 스캔 · SBOM · cosign 서명"],
         ["릴리스 기록의 digest", "스캔 결과 · SBOM 파일"]),
        ("배포", "입구에서 거른다", TEAL,
         ["네임스페이스 PSA 레이블", "enforce: restricted (파드에 적용)", "warn · audit로 위반 먼저 정리",
          "서명 검증은 별도 정책 엔진 (선택)"],
         ["레이블 · dry-run 결과", "ReplicaSet 이벤트 · 경고"]),
        ("실행", "보고, 막고, 되돌린다", ORANGE,
         ["Falco 규칙 · GuardDuty 런타임", "EKS 감사 로그 · CloudTrail", "격리 런북: 레이블 + 차단 정책",
          "복구: 승인 digest · 세션 취소"],
         ["시험 알림 수신 기록", "격리 시험 결과"]),
    ]
    for i, (title, sub, color, controls, evidence) in enumerate(cols):
        x0 = 70 + i * 495
        s.box(x0, 170, 460, 630, "#FFFFFF", "#D7E2EF", 18, 2)
        s.box(x0, 170, 8, 630, color, color, 3, 0)
        s.box(x0 + 26, 190, 54, 54, color, color, 14, 0)
        s.text(x0 + 53, 227, str(i + 1), 26, "#FFFFFF", 800, "middle")
        s.text(x0 + 98, 222, title, 28, INK, 800, limit=200)
        s.text(x0 + 98, 252, sub, 17, MUTED, 600, limit=330)
        s.text(x0 + 28, 302, "통제", 18, color, 800)
        for k, value in enumerate(controls):
            y = 318 + k * 64
            s.box(x0 + 26, y, 408, 52, "#F6F9FD", "#D5E2EF", 10, 1)
            s.box(x0 + 40, y + 16, 20, 20, "#FFFFFF", color, 4, 2)
            s.text(x0 + 74, y + 33, value, 17, INK, 600, limit=350)
        s.text(x0 + 28, 610, "증거", 18, color, 800)
        for k, value in enumerate(evidence):
            s.text(x0 + 28, 650 + k * 40, "· " + value, 18, INK, 600, limit=410)
        if i < 2:
            s.line([(x0 + 464, 470), (x0 + 491, 470)], INK, 3, False, True)
        s.text(x0 + 28, 776, "담당자 · 재점검 기한도 함께", 16, MUTED, 600, limit=410)
    return s


def admission_flow() -> Scene:
    s = Scene("03", "배포 판정: Pod Security Admission이 보는 지점",
              "warn · audit는 워크로드 리소스에도, enforce는 만들어지는 파드에만 적용됩니다",
              "PSA는 이미지 서명을 보지 않습니다. PodSecurityPolicy는 v1.25에서 제거됐고 PSA는 v1.25부터 stable입니다.")
    steps = [
        ("Deployment 적용", ["kubectl apply"], BLUE),
        ("warn · audit 검사", ["워크로드 리소스에도", "적용"], TEAL),
        ("파드 생성", ["ReplicaSet이", "템플릿으로 생성"], MUTED),
        ("enforce 판정", ["만들어지는", "파드에만 적용"], RED),
        ("(선택) 서명 검증", ["별도 정책 엔진", "예: policy-controller"], PURPLE),
    ]
    for i, (title, lines, color) in enumerate(steps):
        x0 = 60 + i * 300
        s.card(x0, 170, 270, 160, title, lines, color, size=17, step=30)
        if i < 4:
            s.line([(x0 + 274, 250), (x0 + 296, 250)], INK, 3, False, True)
    s.line([(1035, 334), (1035, 372)], RED, 3, False, True)

    s.box(60, 376, 880, 160, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(86, 414, "위반 시 모드별 결과", 21, INK, 800, limit=820)
    modes = [("enforce", "파드 거부", RED), ("audit", "감사 로그 이벤트에 주석, 요청 허용", ORANGE),
             ("warn", "사용자에게 경고, 요청 허용", TEAL)]
    for k, (mode, result, color) in enumerate(modes):
        y = 450 + k * 30
        s.text(90, y, mode, 18, color, 800, limit=140)
        s.text(240, y, result, 18, INK, 600, limit=680)

    s.box(970, 376, 570, 160, "#FBEAEA", RED, 16, 2)
    s.text(996, 414, "enforce 위반", 21, RED, 800, limit=520)
    s.text(996, 452, "Deployment는 만들어지고 파드는 0개", 18, INK, 600, limit=520)
    s.text(996, 486, "ReplicaSet 이벤트부터 확인합니다", 18, INK, 600, limit=520)
    s.text(996, 518, "레이블 변경 전 --dry-run=server로 영향 확인", 16, MUTED, 600, limit=520)

    s.text(60, 580, "같은 클러스터, 다른 네임스페이스 (수업용 가상 환경)", 20, INK, 800, limit=1400)
    s.box(60, 600, 720, 200, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(60, 600, 8, 200, TEAL, TEAL, 3, 0)
    s.text(88, 642, "orders", 24, INK, 800, limit=300)
    s.text(88, 680, "enforce · audit · warn = restricted", 18, MUTED, 600, limit=660)
    s.box(88, 702, 664, 72, "#E6F4F2", TEAL, 12, 2)
    s.text(420, 746, "위반 파드는 거부됩니다", 20, TEAL, 800, "middle", limit=620)
    s.box(820, 600, 720, 200, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(820, 600, 8, 200, RED, RED, 3, 0)
    s.text(848, 642, "settlement", 24, INK, 800, limit=300)
    s.text(848, 680, "warn: restricted만 설정", 18, MUTED, 600, limit=660)
    s.box(848, 702, 664, 72, "#FBEAEA", RED, 12, 2)
    s.text(1180, 746, "경고 후 실행 · 특권 컨테이너도 들어옵니다", 20, RED, 800, "middle", limit=620)
    return s


def detection_sources() -> Scene:
    s = Scene("04", "런타임 탐지: 출처마다 보는 층이 다릅니다",
              "Kubernetes API · 컨테이너 런타임 · AWS API · 실습 D의 모의 이벤트 E1~E5",
              "Falco와 GuardDuty는 기본으로 파드를 멈추거나 지우지 않습니다. 알림 다음 행동은 런북이 정합니다.")
    layers = [
        ("Kubernetes API", "누가 어떤 API로 파드에 접근했나", BLUE,
         [("GuardDuty EKS Protection", "EKS 감사 로그를 독립 스트림으로 분석"),
          ("Falco (k8saudit 플러그인)", "감사 로그 이벤트에 규칙 적용")], "E1 exec 요청"),
        ("컨테이너 런타임 (노드)", "컨테이너 안에서 무엇이 실행됐나", RED,
         [("Falco", "커널 시스템 호출 + 우리가 정한 규칙"),
          ("GuardDuty Runtime Monitoring", "에이전트: 파일 · 프로세스 · 명령줄 · 네트워크")], "E2~E4 셸 · 새 바이너리"),
        ("AWS API", "파드 역할로 무엇을 읽었나", ORANGE,
         [("CloudTrail", "역할 세션의 API 호출"),
          ("S3 데이터 이벤트 (5주차)", "선택한 버킷의 GetObject")], "E5 GetObject"),
    ]
    for i, (name, question, color, tools, event) in enumerate(layers):
        y = 168 + i * 196
        s.box(60, y, 1480, 176, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(60, y, 8, 176, color, color, 3, 0)
        s.text(88, y + 48, name, 23, INK, 800, limit=330)
        s.text(88, y + 84, question, 17, MUTED, 600, limit=330)
        for k, (tool, what) in enumerate(tools):
            x = 440 + k * 420
            s.box(x, y + 22, 400, 132, "#F6F9FD", "#D5E2EF", 12, 1)
            s.text(x + 20, y + 62, tool, 19, color, 800, limit=360)
            s.text(x + 20, y + 100, what, 16, INK, 600, limit=360)
        s.box(1280, y + 52, 236, 72, "#FFF4DF", WARN_LINE, 12, 1)
        s.text(1398, y + 96, event, 17, WARN_INK, 800, "middle", limit=210)
    s.text(800, 788, "GuardDuty Runtime Monitoring은 Fargate에서 실행되는 EKS 파드를 지원하지 않습니다 · 예전 EKS Runtime Monitoring 설정은 자동 이전되지 않음",
           16, MUTED, 600, "middle", limit=1460)
    return s


def response_flow() -> Scene:
    s = Scene("05", "런타임 탐지 → 격리 → 보존 → 복구 흐름도",
              "EKS 모범 사례 가이드의 순서: 격리하고 증거를 남긴 뒤, 수정본을 띄우고 나서 지웁니다",
              "kubectl delete pod는 첫 행동이 아닙니다. 삭제는 증거 확보와 대체 파드 배포 뒤에 합니다.")
    steps = [
        ("1 알림·확인", BLUE, ["파드 · 노드 · digest · 프로세스", "exec 감사 기록과 티켓 대조"]),
        ("2 격리", RED, ["노드 cordon · 조사 중 표시 (먼저)", "허용 정책 확인 → 차단 정책 · 조사 레이블", "셀렉터 레이블 변경 → 대체 파드"]),
        ("3 보존", PURPLE, ["파드 정의 · 이벤트 · 로그", "노드 런타임 상태 · 메모리 · EBS", "CloudTrail로 역할의 읽기 확인"]),
        ("4 복구", TEAL, ["수정 이미지 또는 승인 digest 배포", "대체 파드 확인 후 조사 파드 정리"]),
        ("5 자격 증명", ORANGE, ["역할 활성 세션 취소", "파드가 읽을 수 있던 Secret 교체", "정상 파드도 새 세션 필요"]),
        ("6 재점검", INK, ["enforce 적용 · 스캔 필터 추가", "시험 알림 → 격리 재시험", "W6-001 카드 종료 판단"]),
    ]
    for i, (title, color, lines) in enumerate(steps):
        row, col = divmod(i, 3)
        x0 = 60 + col * 500
        y0 = 168 + row * 290
        s.card(x0, y0, 460, 230, title, lines, color, size=18, step=40)
        if col < 2:
            s.line([(x0 + 464, y0 + 115), (x0 + 496, y0 + 115)], INK, 3, False, True)
    s.line([(1290, 402), (1290, 430), (290, 430), (290, 454)], INK, 3, False, True)
    s.box(60, 708, 1480, 92, "#FFFFFF", "#D7E2EF", 14, 2)
    s.text(84, 744, "격리의 한계", 18, RED, 800)
    x = 84
    for chip, color in (("지원 플러그인 필요", BLUE), ("허용 정책은 합집합", PURPLE), ("기존 연결은 남을 수 있음", ORANGE),
                        ("VPC CNI: 같은 노드 규칙 공유", TEAL), ("호스트 침해 → 보안 그룹", RED)):
        x = s.chip(x, 754, chip, color, 16) + 12
    return s


def runbook() -> Scene:
    s = Scene("06", "알림을 받은 사람이 처음 15분에 할 일",
              "트리거: settlement 컨테이너에서 셸 프로세스 시작 (모의 이벤트 E1 · E2)",
              "한 사람이 다 하지 않습니다. 확인 · 격리 · 보존이 각자 끝나야 복구를 시작합니다.")
    lanes = [
        ("보안 당번", "0–5분", BLUE, [("알림 원본 확인", "파드 · 노드 · digest · 프로세스"),
                                   ("exec 감사 기록", "같은 시각의 API 요청과 사용자"),
                                   ("변경 티켓 대조", "승인된 디버깅이었나")]),
        ("플랫폼 담당자", "5–10분", RED, [("노드 cordon 먼저", "조사 중 레이블 · 대체 파드는 다른 노드로"),
                                      ("차단 정책 → 조사 레이블", "같은 파드를 고르는 허용 정책도 확인"),
                                      ("셀렉터 레이블 변경", "ReplicaSet에서 분리, 대체 파드 생성")]),
        ("보안 · 서비스 담당", "10–15분", PURPLE, [("파드 증거", "정의 · 이벤트 · 로그 저장"),
                                            ("노드 증거", "런타임 상태 · 메모리 · EBS"),
                                            ("CloudTrail 조회", "역할 세션의 GetObject")]),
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
    s.text(98, 646, "승인된 디버깅", 23, TEAL, 800, limit=660)
    s.text(98, 690, "티켓 ID를 카드에 연결하고 종료", 19, INK, 600, limit=660)
    s.text(98, 728, "탐지 예외는 범위 · 승인자 · 만료일과 함께", 19, INK, 600, limit=660)
    s.text(98, 770, "실제 필드 이름 · 알림 표현은 운영 출력으로 검증", 17, MUTED, 600, limit=660)
    s.box(815, 604, 715, 192, "#FFFFFF", "#D7E2EF", 16, 2)
    s.box(815, 604, 8, 192, RED, RED, 3, 0)
    s.text(843, 646, "미승인 또는 후속 알림", 23, RED, 800, limit=660)
    s.text(843, 690, "격리 · 보존 유지, 사고 대응 담당자에게 인계", 19, INK, 600, limit=660)
    s.text(843, 728, "복구: 승인 digest 배포 → 세션 취소 → Secret 교체", 19, INK, 600, limit=660)
    s.text(843, 770, "조사 파드 정리는 증거 확보와 대체 파드 확인 뒤", 17, MUTED, 600, limit=660)
    return s


def badge(s: Scene, x, y, number, color=INK, r=17):
    """Numbered flow marker (drawn, not a ① glyph, so every font renders it)."""
    s.box(x - r, y - r, 2 * r, 2 * r, color, "#FFFFFF", r, 2)
    s.text(x, y + r * 0.42, number, r * 1.15, "#FFFFFF", 800, "middle")


def overview() -> Scene:
    s = Scene("00", "6주차 한눈에 보기",
              "컨테이너·Kubernetes 기초 → minikube로 Pod 실습 → 빌드·배포·실행 보안",
              "결과물: minikube 실습 기록, 단계별 점검표, 탐지·격리·복구 흐름도, W6-001 카드.")
    s.box(70, 168, 1460, 112, WARN_FILL, WARN_LINE, 16, 1)
    s.text(800, 214, "이번 주 질문", 22, WARN_INK, 800, "middle")
    s.text(800, 258, "셸 실행 알림이 온 파드, 지우면 끝일까? 먼저 파드가 무엇인지부터", 30, WARN_INK, 800, "middle", limit=1400)
    steps = [("컨테이너", "격리된 프로세스", INK),
             ("Kubernetes", "컨트롤 플레인 · 노드", BLUE),
             ("minikube", "로컬 클러스터 실습", TEAL),
             ("Pod 다루기", "Deployment · 레이블", PURPLE),
             ("빌드 · 배포", "digest · PSA", ORANGE),
             ("실행 · 대응", "탐지 · 격리 · 복구", RED)]
    for i, (head, body, color) in enumerate(steps):
        x0 = 70 + i * 246
        s.box(x0, 312, 222, 176, "#FFFFFF", "#D7E2EF", 16, 2)
        s.box(x0, 312, 222, 10, color, color, 4, 0)
        badge(s, x0 + 111, 362, str(i + 1), color, 21)
        s.text(x0 + 111, 424, head, 27, INK, 800, "middle", limit=206)
        s.text(x0 + 111, 464, body, 18, MUTED, 600, "middle", limit=206)
        if i < 5:
            s.line([(x0 + 224, 400), (x0 + 244, 400)], INK, 3, False, True)
    s.text(70 + 111 + 246 * 1.5, 512, "기초와 실습 (블록 1 · 2)", 17, TEAL, 800, "middle", limit=460)
    s.text(70 + 111 + 246 * 4.5, 512, "보안 (블록 3 · 4 · 5)", 17, RED, 800, "middle", limit=700)
    s.box(70, 530, 1460, 276, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(100, 574, "수업이 끝나면 할 수 있는 것", 25, INK, 800)
    goals = [("1", "컨테이너와 VM의 차이, Kubernetes 구성 요소를 설명한다", BLUE),
             ("2", "minikube에 Pod·Deployment를 띄우고 자가 복구와 레이블 분리를 확인한다", TEAL),
             ("3", "빌드·배포·실행 단계마다 통제와 증거를 적는다", ORANGE),
             ("4", "알림을 받으면 지우기 전에 격리하고 보존하는 15분 런북을 쓴다", RED)]
    for i, (no, value, color) in enumerate(goals):
        y = 620 + i * 48
        badge(s, 122, y - 9, no, color, 18)
        s.text(156, y, value, 24, INK, 700, limit=1340)
    return s


def container_basics() -> Scene:
    s = Scene("07", "컨테이너란: 커널을 공유하는 격리된 프로세스",
              "가상 머신과 비교 · 이미지는 바뀌지 않는 층 · 레지스트리에서 받아 실행",
              "컨테이너는 가볍지만 커널을 공유합니다. 격리는 VM이 더 강하므로 root · capability를 줄입니다.")
    # left: VM vs container stacks
    s.box(60, 168, 720, 528, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(88, 212, "가상 머신 vs 컨테이너", 24, INK, 800, limit=660)
    for x0, title, color in ((90, "가상 머신", BLUE), (440, "컨테이너", TEAL)):
        s.text(x0 + 160, 300, title, 22, color, 800, "middle", limit=300)
        s.box(x0, 580, 320, 46, "#EEF3F9", "#D5E2EF", 10, 1)
        s.text(x0 + 160, 610, "하드웨어", 17, INK, 700, "middle", limit=300)
    s.box(90, 526, 320, 46, "#E3ECFB", BLUE, 10, 1)
    s.text(250, 556, "하이퍼바이저", 17, BLUE, 800, "middle", limit=300)
    for k in range(3):
        x = 90 + k * 112
        s.box(x, 440, 96, 78, "#F6F9FD", "#D5E2EF", 10, 1)
        s.text(x + 48, 472, "게스트 OS", 15, INK, 700, "middle", limit=88)
        s.text(x + 48, 500, "+ 커널", 15, RED, 800, "middle", limit=88)
        s.box(x, 388, 96, 46, "#F6F9FD", "#D5E2EF", 10, 1)
        s.text(x + 48, 417, "라이브러리", 15, MUTED, 600, "middle", limit=88)
        s.box(x, 336, 96, 46, "#FFFFFF", BLUE, 10, 2)
        s.text(x + 48, 365, "앱 " + "ABC"[k], 16, BLUE, 800, "middle", limit=88)
    s.box(440, 526, 320, 46, "#FBEAEA", RED, 10, 2)
    s.text(600, 556, "호스트 OS 커널 (모두 공유)", 17, RED, 800, "middle", limit=300)
    s.box(440, 472, 320, 46, "#E6F4F2", TEAL, 10, 1)
    s.text(600, 502, "컨테이너 런타임 (containerd 등)", 16, TEAL, 800, "middle", limit=300)
    for k in range(3):
        x = 440 + k * 112
        s.box(x, 380, 96, 84, "#FFFFFF", TEAL, 10, 2)
        s.text(x + 48, 416, "앱 " + "ABC"[k], 16, TEAL, 800, "middle", limit=88)
        s.text(x + 48, 444, "+ 파일", 15, MUTED, 600, "middle", limit=88)
    for cx, value, color in ((250, "부팅 필요 · 격리 강함", BLUE), (600, "부팅 없음 · 작고 빠름", TEAL)):
        s.chip(cx - (text_width(value, 17) + 30) / 2, 640, value, color, 17)
    # right: image -> registry -> container
    s.box(810, 168, 730, 528, "#FFFFFF", "#D7E2EF", 16, 2)
    s.text(838, 212, "이미지 → 레지스트리 → 컨테이너", 24, INK, 800, limit=680)
    s.text(840, 250, "이미지: 읽기 전용 층", 17, PURPLE, 800, limit=260)
    for k, value in enumerate(["4  앱 파일", "3  의존 패키지", "2  런타임 (nginx 등)", "1  베이스 OS (alpine)"]):
        y = 266 + k * 56
        s.box(840, y, 260, 48, "#F3EEFB", PURPLE, 8, 1)
        s.text(860, y + 31, value, 16, INK, 700, limit=228)
    s.text(840, 512, "바꾸려면 새로 빌드", 16, MUTED, 600, limit=260)
    s.line([(1104, 320), (1146, 320)], INK, 3, False, True)
    s.text(1125, 306, "push", 14, MUTED, 700, "middle")
    s.box(1150, 266, 364, 104, "#FFFFFF", "#D5E2EF", 12, 2)
    s.text(1172, 304, "레지스트리", 21, INK, 800, limit=320)
    s.text(1172, 342, "Docker Hub · Amazon ECR", 17, MUTED, 600, limit=320)
    s.box(1150, 386, 364, 94, "#F6F9FD", "#D5E2EF", 12, 1)
    s.text(1172, 420, "nginxinc/nginx-unprivileged", 16, INK, 700, limit=330)
    s.text(1172, 456, ":1.29-alpine  또는  @sha256:…", 16, PURPLE, 700, limit=330)
    s.line([(1332, 484), (1332, 520)], INK, 3, False, True)
    s.text(1346, 508, "pull · 실행", 14, MUTED, 700)
    s.box(1150, 526, 364, 146, "#E6F4F2", TEAL, 12, 2)
    s.text(1172, 564, "컨테이너", 21, TEAL, 800, limit=320)
    s.text(1172, 602, "이미지 + 쓰기 층", 17, INK, 600, limit=320)
    s.text(1172, 638, "+ 격리된 프로세스", 17, INK, 600, limit=320)
    s.box(840, 540, 280, 132, WARN_FILL, WARN_LINE, 12, 1)
    s.text(860, 578, "태그는 옮겨 갈 수 있음", 16, WARN_INK, 800, limit=244)
    s.text(860, 612, "digest는 내용 해시", 16, WARN_INK, 800, limit=244)
    s.text(860, 646, "→ 빌드 통제에서 다시", 16, WARN_INK, 700, limit=244)
    # bottom: namespaces and cgroups
    s.box(60, 712, 1480, 92, "#FFFFFF", "#D7E2EF", 14, 2)
    s.text(84, 766, "네임스페이스: 보이는 범위", 18, BLUE, 800, limit=240)
    x = 340
    for chip in ("PID", "NET", "MNT", "UTS", "IPC", "USER(기본 꺼짐)"):
        x = s.chip(x, 739, chip, BLUE, 17) + 10
    s.text(x + 30, 766, "cgroup: 쓸 수 있는 양", 18, ORANGE, 800, limit=240)
    x += 250
    for chip in ("CPU", "메모리"):
        x = s.chip(x, 739, chip, ORANGE, 17) + 10
    return s


def k8s_architecture() -> Scene:
    s = Scene("08", "Kubernetes 구조: 컨트롤 플레인과 노드",
              "kubectl은 API 서버에만 말하고, 나머지 구성 요소가 원하는 상태를 맞춥니다",
              "minikube는 이 전부를 노드 한 대에 담고, EKS는 컨트롤 플레인을 AWS가 운영합니다.")
    s.box(60, 238, 180, 112, "#FFFFFF", INK, 14, 2)
    s.text(150, 284, "kubectl", 23, INK, 800, "middle", limit=160)
    s.text(150, 320, "YAML 제출", 16, MUTED, 600, "middle", limit=160)
    s.box(60, 378, 180, 170, "#F6F9FD", "#D5E2EF", 14, 1)
    s.text(150, 414, "선언형", 20, BLUE, 800, "middle", limit=160)
    for k, value in enumerate(["원하는 상태를", "적어 제출하면", "컨트롤러가 맞춤"]):
        s.text(150, 452 + k * 30, value, 15, INK, 600, "middle", limit=164)
    # control plane
    s.box(270, 168, 740, 400, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(270, 168, 8, 400, BLUE, BLUE, 3, 0)
    s.text(298, 212, "컨트롤 플레인", 25, INK, 800, limit=300)
    s.chip(760, 186, "EKS: AWS가 운영", BLUE, 17)
    s.box(300, 238, 320, 112, "#E3ECFB", BLUE, 12, 2)
    s.text(320, 280, "kube-apiserver", 22, BLUE, 800, limit=290)
    s.text(320, 318, "모든 요청의 입구", 17, INK, 600, limit=290)
    s.box(660, 238, 320, 112, "#F6F9FD", "#D5E2EF", 12, 1)
    s.text(680, 280, "etcd", 22, INK, 800, limit=290)
    s.text(680, 318, "클러스터 상태 저장소", 17, INK, 600, limit=290)
    s.line([(624, 294), (656, 294)], INK, 2, False, True)
    comps = [(300, 176, "kube-scheduler", ["파드를 노드에 배정"]),
             (488, 240, "kube-controller-manager", ["원하는 상태 맞추기", "(ReplicaSet 등)"]),
             (740, 250, "cloud-controller-manager", ["(선택) 클라우드 연동"])]
    for x, w, name, lines in comps:
        s.box(x, 400, w, 140, "#F6F9FD", "#D5E2EF", 12, 1)
        s.text(x + 16, 438, name, 17, INK, 800, limit=w - 24)
        for k, value in enumerate(lines):
            s.text(x + 16, 474 + k * 30, value, 15, MUTED if k else INK, 600, limit=w - 24)
    s.line([(460, 352), (460, 376)], INK, 2, False, False)
    s.line([(388, 376), (865, 376)], INK, 2, False, False)
    for x in (388, 608, 865):
        s.line([(x, 376), (x, 400)], INK, 2, False, False)
    s.line([(244, 294), (296, 294)], INK, 3, False, True)
    # node
    s.box(1040, 168, 500, 524, "#FFFFFF", "#D7E2EF", 18, 2)
    s.box(1040, 168, 8, 524, TEAL, TEAL, 3, 0)
    s.text(1068, 212, "노드", 25, INK, 800, limit=200)
    s.chip(1430, 186, "× N대", TEAL, 17)
    s.box(1066, 238, 220, 96, "#E6F4F2", TEAL, 12, 2)
    s.text(1084, 276, "kubelet", 20, TEAL, 800, limit=190)
    s.text(1084, 310, "API 서버를 보고 파드 유지", 15, INK, 600, limit=190)
    s.box(1300, 238, 214, 96, "#F6F9FD", "#D5E2EF", 12, 1)
    s.text(1318, 276, "kube-proxy", 20, INK, 800, limit=184)
    s.text(1318, 310, "Service 규칙 (선택)", 15, INK, 600, limit=184)
    s.box(1066, 352, 448, 86, "#F6F9FD", "#D5E2EF", 12, 1)
    s.text(1084, 388, "컨테이너 런타임 (containerd)", 19, INK, 800, limit=410)
    s.text(1084, 420, "CRI로 kubelet의 지시를 받아 실행", 15, MUTED, 600, limit=410)
    for k in range(2):
        x = 1066 + k * 234
        s.box(x, 458, 214, 210, "#FFFFFF", PURPLE, 14, 2)
        s.text(x + 18, 494, "Pod", 20, PURPLE, 800, limit=180)
        s.text(x + 18, 522, "IP 하나 · 저장소 공유", 14, MUTED, 600, limit=184)
        for j in range(2 if k == 0 else 1):
            s.box(x + 18, 540 + j * 60, 178, 48, "#F3EEFB", "#D5C7EE", 8, 1)
            s.text(x + 107, 570 + j * 60, "컨테이너", 15, INK, 700, "middle", limit=160)
    s.line([(1010, 294), (1062, 294)], INK, 3, False, True)
    # minikube note
    s.box(60, 590, 950, 214, WARN_FILL, WARN_LINE, 14, 1)
    s.text(86, 632, "minikube 실측 (v1.39.0, Kubernetes v1.37.0)", 21, WARN_INK, 800, limit=900)
    for k, value in enumerate(["Docker 컨테이너 1개 = 노드 1대가 컨트롤 플레인과 워커를 겸함",
                               "kube-system 파드: etcd · kube-apiserver · kube-scheduler · kube-controller-manager · kube-proxy",
                               "cloud-controller-manager 없음 · 런타임 containerd 2.3.4 · 2 CPU · 4000MB"]):
        s.text(86, 676 + k * 38, value, 17, INK, 600, limit=900)
    s.box(1040, 708, 500, 96, "#E7EFF9", "#E7EFF9", 14, 0)
    s.text(1066, 748, "EKS: 노드 · 파드 · 권한이", 18, INK, 800, limit=460)
    s.text(1066, 782, "우리 책임 → 빌드 · 배포 · 실행 보안 통제", 17, MUTED, 600, limit=460)
    return s


def pod_lifecycle() -> Scene:
    s = Scene("09", "Pod · Deployment · ReplicaSet · 레이블: 자가 복구와 분리",
              "실습 B 실측 이름 그대로 · ReplicaSet은 레이블 셀렉터로 Pod 수를 맞춥니다",
              "레이블을 바꾼 Pod는 남고 대체 Pod가 생깁니다. 격리 런북의 셀렉터 레이블 변경이 이 원리입니다.")
    s.box(60, 168, 330, 120, "#FFFFFF", "#D7E2EF", 14, 2)
    s.box(60, 168, 8, 120, BLUE, BLUE, 3, 0)
    s.text(86, 208, "Deployment", 22, BLUE, 800, limit=290)
    s.text(86, 240, "hello-web · replicas: 2", 16, INK, 600, limit=290)
    s.text(86, 268, "버전 관리 · 롤링 업데이트", 15, MUTED, 600, limit=290)
    s.line([(225, 292), (225, 316)], INK, 3, False, True)
    s.box(60, 320, 330, 148, "#FFFFFF", "#D7E2EF", 14, 2)
    s.box(60, 320, 8, 148, TEAL, TEAL, 3, 0)
    s.text(86, 360, "ReplicaSet", 22, TEAL, 800, limit=290)
    s.text(86, 394, "selector: app=hello-web", 16, INK, 700, limit=290)
    s.text(86, 424, "이 레이블의 Pod가 2개가", 15, MUTED, 600, limit=290)
    s.text(86, 450, "되도록 만들거나 지움", 15, MUTED, 600, limit=290)
    s.line([(394, 394), (424, 394)], INK, 3, False, True)

    def pod(x, y, name, label, color=TEAL, note=None, dashed=False):
        fill = "#FBEAEA" if dashed else "#FFFFFF"
        s.box(x, y, 330, 82, fill, color, 12, 2)
        s.text(x + 18, y + 34, name, 15, INK if not dashed else RED, 800, limit=226)
        s.text(x + 18, y + 64, label, 15, color, 700, limit=300)
        if note:
            s.text(x + 312, y + 34, note, 14, color, 800, "end", limit=110)

    cols = [("1  적용 직후", [("hello-web-df5b5955b-km4g9", "app=hello-web", TEAL, None, False),
                             ("hello-web-df5b5955b-n6p6h", "app=hello-web", TEAL, None, False)]),
            ("2  km4g9 삭제", [("hello-web-df5b5955b-km4g9", "삭제됨", RED, "delete", True),
                             ("hello-web-df5b5955b-n6p6h", "app=hello-web", TEAL, None, False),
                             ("hello-web-df5b5955b-fk94d", "app=hello-web", TEAL, "새로 1s", False)]),
            ("3  fk94d 레이블 변경", [("hello-web-df5b5955b-fk94d", "app=hello-web-debug", PURPLE, "분리됨", False),
                                 ("hello-web-df5b5955b-n6p6h", "app=hello-web", TEAL, None, False),
                                 ("hello-web-df5b5955b-md67f", "app=hello-web", TEAL, "새로 4s", False)])]
    for i, (title, pods) in enumerate(cols):
        x0 = 430 + i * 372
        s.box(x0, 168, 352, 336, "#F6F9FD", "#D5E2EF", 14, 1)
        s.text(x0 + 176, 204, title, 19, INK, 800, "middle", limit=330)
        for k, (name, label, color, note, dashed) in enumerate(pods):
            pod(x0 + 11, 222 + k * 92, name, label, color, note, dashed)
        if i < 2:
            s.line([(x0 + 354, 336), (x0 + 370, 336)], INK, 3, False, True)
    s.text(985, 532, "3에서 분리된 Pod는 증거와 함께 남아 조사하고, 서비스는 대체 Pod가 이어 갑니다", 17, PURPLE, 800, "middle", limit=1100)
    # lifecycle and errors
    s.box(60, 552, 700, 252, "#FFFFFF", "#D7E2EF", 14, 2)
    s.text(84, 592, "Pod 단계(phase)", 21, INK, 800, limit=640)
    x = 84
    for k, (chip, color) in enumerate((("Pending", ORANGE), ("Running", TEAL), ("Succeeded", BLUE), ("Failed", RED))):
        x = s.chip(x, 614, chip, color, 17)
        if k < 2:
            s.line([(x + 4, 633), (x + 24, 633)], INK, 2, False, True)
            x += 30
        elif k == 2:
            s.text(x + 34, 640, "또는", 16, MUTED, 700, "middle")
            x += 68
    s.text(84, 698, "Unknown: 노드와 통신이 안 될 때", 16, MUTED, 600, limit=640)
    s.text(84, 736, "STATUS 열은 단계가 아닙니다", 17, INK, 800, limit=640)
    s.text(84, 770, "ImagePullBackOff · CrashLoopBackOff는 표시용 값", 16, MUTED, 600, limit=640)
    s.box(790, 552, 750, 252, "#FFFFFF", "#D7E2EF", 14, 2)
    s.text(814, 592, "자주 만나는 오류와 읽을 곳 (실측)", 21, INK, 800, limit=700)
    rows = [("ImagePullBackOff", "단계 Pending · Events: not found", "이미지 이름 · 태그 · 인증", ORANGE),
            ("CrashLoopBackOff", "단계 Running · Exit Code 1", "Last State · kubectl logs", RED)]
    for k, (name, what, where, color) in enumerate(rows):
        y = 612 + k * 94
        s.box(814, y, 702, 82, "#F6F9FD", "#D5E2EF", 10, 1)
        s.text(834, y + 34, name, 18, color, 800, limit=230)
        s.text(1070, y + 34, what, 15, INK, 700, limit=430)
        s.text(1070, y + 64, "→ " + where, 15, MUTED, 600, limit=430)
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
    page = ET.Element("diagram", id="week6_" + scene.number, name=scene.number + " " + scene.title)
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
    ("00_week6_overview", overview),
    ("01_week1_to_6_progression", progression),
    ("02_build_deploy_run_checklist", stage_checklist),
    ("03_admission_decision_flow", admission_flow),
    ("04_runtime_detection_sources", detection_sources),
    ("05_detect_isolate_preserve_recover", response_flow),
    ("06_first_15_minutes_runbook", runbook),
    ("07_container_vs_vm_image", container_basics),
    ("08_kubernetes_architecture", k8s_architecture),
    ("09_pod_deployment_labels", pod_lifecycle),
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
    ET.ElementTree(master).write(drawio_dir / "00_week6_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    for warning in overflows:
        print("TEXT OVERFLOW:", warning, file=sys.stderr)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io); text overflow warnings: {len(overflows)}")
    return 1 if overflows else 0


if __name__ == "__main__":
    sys.exit(main())
