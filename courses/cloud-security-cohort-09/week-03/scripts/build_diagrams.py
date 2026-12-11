"""Build week-three AWS security and FinOps diagrams as SVG, PNG and draw.io."""

from __future__ import annotations

import html
import subprocess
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
FONT = "Apple SD Gothic Neo, Noto Sans CJK KR, Arial, sans-serif"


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
        self.box(0, 0, width, height, BG, BG, 0, 0)
        self.box(0, 0, width, 142, INK, INK, 0, 0)
        self.box(53, 38, 72, 68, "#315174", "#315174", 18, 0)
        self.text(89, 84, number, 27, "#FFFFFF", 800, "middle")
        self.text(150, 70, title, 34 if width < WIDTH else 37, "#FFFFFF", 800)
        self.text(152, 112, subtitle, 19, "#D3DFEA", 500)
        self.box(53, height - 73, width - 106, 51, "#E7EFF9", "#E7EFF9", 12, 0)
        self.text(75, height - 40, "핵심", 18, BLUE, 800)
        self.text(148, height - 40, takeaway, 19, INK, 600)

    def box(self, x, y, w, h, fill="#FFFFFF", stroke="#D8E3F0", radius=16, sw=2):
        self.items.append(Item("box", (x, y, w, h, fill, stroke, radius, sw)))

    def text(self, x, y, value, size=20, color=INK, weight=500, anchor="start"):
        self.items.append(Item("text", (x, y, value, size, color, weight, anchor)))

    def line(self, points, color=BLUE, width=3, dashed=False, arrow=False):
        self.items.append(Item("line", (tuple(points), color, width, dashed, arrow)))

    def card(self, x, y, w, h, title, lines, accent=BLUE, fill="#FFFFFF"):
        self.box(x, y, w, h, fill, "#D7E2EF", 18, 2)
        self.box(x, y, 8, h, accent, accent, 3, 0)
        self.text(x + 27, y + 43, title, 25, INK, 800)
        for i, value in enumerate(lines):
            self.text(x + 28, y + 88 + i * 44, value, 19, MUTED, 500)


def evidence_map() -> Scene:
    s = Scene("01", "AWS 보안: 설정에서 근거까지", "보안 서비스가 답하는 질문을 분리해 한 장의 운영표로", "Finding, 활동 기록, 설정 검사는 서로 다른 근거입니다.")
    s.card(67, 188, 460, 555, "누가 접근할 수 있나?", [
        "IAM 역할·정책: 허용 범위", "Access Analyzer: 외부 공유 가능성", "S3: 정책·공개 접근 차단", "기록: 자원·주체·담당자"
    ], BLUE)
    s.card(570, 188, 460, 555, "무슨 일이 있었나?", [
        "CloudTrail: 관리 API 이벤트", "Event history: 리전별 최근 90일", "S3 객체 접근: 데이터 이벤트 필요", "기록: 시각·작업·로그 공백"
    ], PURPLE)
    s.card(1073, 188, 460, 555, "무엇을 검토하나?", [
        "Security Hub CSPM: 통제 Finding", "Prowler: 독립 스캔 결과",
        "선택 연동: Security Hub로 전송", "GuardDuty: 의심 활동 Finding",
        "Inspector: 워크로드 취약점", "담당자: 범위·중복·오탐 검토",
        "기록: 조치·정상 동작 재검증"
    ], TEAL)
    for x, color, title, value in [
        (91, BLUE, "판단 기준", "정책상 접근 가능성 확인"),
        (594, PURPLE, "로그 공백", "기록 없음 ≠ 접근 없음"),
        (1097, TEAL, "운영 결정", "출처별 결과·영향 검토 후 조치"),
    ]:
        s.box(x, 572, 412, 114, "#F1F6FC", "#D5E2EF", 12, 1)
        s.text(x + 22, 612, title, 18, color, 800)
        s.text(x + 22, 654, value, 19, INK, 600)
    s.box(139, 755, 1320, 51, "#FFF4DF", "#E8CFA1", 10, 1)
    s.text(800, 789, "Access Analyzer Finding ≠ 실제 접근 증거   |   보안 점수 ≠ 인증 충족 보증", 21, "#754E10", 700, "middle")
    return s


def sequence() -> Scene:
    s = Scene("02", "S3 외부 공유 조사 시퀀스", "조회·근거 확인 → 담당자 검토 → 승인된 변경 → 재검증", "1~6단계는 읽기 전용 조사이며, 변경은 승인 후 진행합니다.")
    actors = [(200, "운영자", BLUE), (488, "Access Analyzer", PURPLE),
              (782, "S3", ORANGE), (1080, "CloudTrail", TEAL), (1380, "담당자", RED)]
    for x, name, color in actors:
        s.box(x - 112, 180, 224, 60, "#FFFFFF", color, 10, 2)
        s.text(x, 218, name, 19 if len(name) > 12 else 22, color, 700, "middle")
        s.line([(x, 241), (x, 773)], "#AEC0D2", 2, True)

    def msg(y, start, end, label, color=BLUE):
        x1 = actors[start][0]
        x2 = actors[end][0]
        s.text((x1 + x2) / 2, y - 10, label, 17, color, 700, "middle")
        s.line([(x1, y), (x2, y)], color, 2.5, False, True)

    msg(285, 0, 1, "1. 외부 공유 Finding 조회")
    msg(337, 1, 0, "2. 정책상 접근 가능성 확인", PURPLE)
    msg(389, 0, 2, "3. 버킷 정책·공개 차단 확인", ORANGE)
    msg(441, 0, 3, "4. PutBucketPolicy 이력 조회", TEAL)
    msg(493, 3, 0, "5. 관리 이벤트 또는 기록 공백", TEAL)
    msg(545, 0, 4, "6. 정책·활동·승인 근거 제출", RED)
    msg(597, 4, 0, "7. 변경 승인 또는 보류", RED)
    msg(649, 0, 2, "8. 승인된 정책 변경", ORANGE)
    msg(701, 0, 1, "9. Finding 상태 재확인", PURPLE)
    msg(753, 0, 4, "10. 정상 요청·비용 재검증", RED)
    s.box(332, 781, 930, 35, "#FFF4DF", "#FFF4DF", 8, 0)
    s.text(797, 806, "객체의 실제 사용 여부는 기존 S3 데이터 이벤트 등 별도 근거로 확인", 17, "#754E10", 700, "middle")
    return s


def cost_paths() -> Scene:
    s = Scene("03", "S3 통신 경로와 FinOps 비용", "같은 목적지라도 라우팅과 유지되는 자원에 따라 비용 항목이 달라집니다", "Gateway Endpoint로 전환해도 계속 켜진 NAT의 시간 요금은 남습니다.")
    s.box(70, 185, 1460, 250, "#FFFFFF", "#D7E2EF", 18, 2)
    s.text(104, 220, "경로 A  ·  NAT Gateway와 IGW 경유", 24, BLUE, 800)
    for x, title, color in [
        (105, "프라이빗 EC2", BLUE), (460, "NAT Gateway", ORANGE),
        (815, "Internet Gateway", PURPLE), (1170, "Amazon S3", TEAL),
    ]:
        s.box(x, 255, 275, 105, "#F6F9FD", color, 13, 2)
        s.text(x + 137, 318, title, 22 if len(title) > 15 else 25, INK, 700, "middle")
    for x in (380, 735, 1090):
        s.line([(x, 307), (x + 80, 307)], BLUE, 4, False, True)
    s.text(800, 402, "NAT 가동 시간 + 처리 GB + 적용되는 데이터 전송 요금", 20, "#784816", 700, "middle")

    s.box(70, 460, 1460, 250, "#FFFFFF", "#D7E2EF", 18, 2)
    s.text(104, 495, "경로 B  ·  S3 Gateway VPC Endpoint 경유", 24, TEAL, 800)
    for x, title, color in [(105, "프라이빗 EC2", BLUE), (610, "S3 Gateway Endpoint", TEAL), (1115, "Amazon S3", TEAL)]:
        s.box(x, 530, 372, 105, "#F5FBF9", color, 13, 2)
        s.text(x + 186, 593, title, 24 if len(title) > 16 else 25, INK, 700, "middle")
    s.line([(477, 582), (610, 582)], TEAL, 4, False, True)
    s.line([(982, 582), (1115, 582)], TEAL, 4, False, True)
    s.text(800, 677, "Gateway Endpoint 자체 추가 요금 없음 · S3 자체 요금은 별도", 20, TEAL, 700, "middle")

    s.box(70, 733, 1460, 72, "#FFF4DF", "#E8CFA1", 12, 1)
    s.text(800, 778, "비교 지표  ·  NAT 시간/처리량  |  AZ 간 전송  |  S3 요청량  |  로그 수집·보존량", 21, "#754E10", 700, "middle")
    return s


def iac_gate() -> Scene:
    s = Scene("04", "IaC 변경은 보안·비용을 함께 검토", "CloudFormation Change Set / Terraform plan부터 배포 뒤 근거까지", "검토와 승인을 통과한 변경만 실행하고 같은 기준으로 재검증합니다.")
    steps = [
        (70, "1  변경 미리보기", ["CloudFormation Change Set", "또는 Terraform plan", "추가·삭제·교체 자원 확인"], BLUE),
        (455, "2  두 관점 검토", ["보안: 공개·권한·로그", "비용: 시간·사용량·전송", "예상 영향과 되돌림 계획"], PURPLE),
        (840, "3  승인 후 실행", ["담당자 승인 기록", "Change Set 실행 또는", "Terraform apply"], ORANGE),
        (1225, "4  운영 증거", ["실제 AWS 설정·Finding", "Cost Explorer·요금 지표", "정상 요청과 비용 재검증"], TEAL),
    ]
    for x, title, lines, color in steps:
        s.card(x, 250, 305, 360, title, lines, color)
    for x, value, color in [
        (84, "산출물: 변경 목록", BLUE), (469, "산출물: 위험·비용 판단", PURPLE),
        (854, "산출물: 승인·실행 기록", ORANGE), (1239, "산출물: 전후 비교표", TEAL),
    ]:
        s.box(x, 535, 277, 51, "#F1F6FC", "#D5E2EF", 9, 1)
        s.text(x + 14, 569, value, 17, color, 700)
    for x in (375, 760, 1145):
        s.line([(x, 430), (x + 80, 430)], BLUE, 4, False, True)
    s.box(145, 670, 1310, 115, "#FFF4DF", "#E8CFA1", 14, 1)
    s.text(800, 714, "검토 실패 → IaC 원본 수정 → 새 plan / Change Set 생성·재검토", 23, "#754E10", 800, "middle")
    s.text(800, 753, "예상 비용은 추정치입니다. 배포 후 사용량·청구 추세와 보안 근거를 확인합니다.", 19, "#754E10", 500, "middle")
    return s


def vulnerability_sequence() -> Scene:
    s = Scene(
        "05", "Inspector 취약점 조사 시퀀스", "변경 기록과 취약점 Finding을 별도 근거로 검토",
        "Config 기록과 Inspector Finding은 별도 근거입니다.", width=1200, height=1400,
    )

    xs = [145, 448, 751, 1054]

    def phase(y, label, actors):
        s.box(42, y, 1116, 530, "#FFFFFF", "#D7E2EF", 18, 2)
        s.text(74, y + 41, label, 30, INK, 800)
        for x, (name, color) in zip(xs, actors):
            s.box(x - 126, y + 66, 252, 72, "#F8FAFD", color, 10, 2)
            s.text(x, y + 111, name, 30 if len(name) < 13 else 24, color, 700, "middle")
            s.line([(x, y + 139), (x, y + 495)], "#AEC0D2", 2, True)

    def msg(y, start, end, label, color=BLUE, dashed=False):
        s.text((xs[start] + xs[end]) / 2, y - 16, label, 30, color, 700, "middle")
        s.line([(xs[start], y), (xs[end], y)], color, 3, dashed, True)

    phase(172, "A. 독립 근거 수집", [
        ("운영자", BLUE), ("AWS Config", BLUE),
        ("Inspector", ORANGE), ("Security Hub CSPM", PURPLE),
    ])
    msg(355, 0, 1, "1. EC2·SG 변경 타임라인")
    msg(420, 1, 0, "2. 기록 시각·상태")
    msg(485, 0, 2, "3. 취약점 Finding 조회", ORANGE)
    msg(550, 2, 3, "4. ASFF 수집*", PURPLE, True)
    msg(615, 3, 0, "5. 자체 Control·수집 결과 구분", PURPLE)
    s.text(600, 682, "* Security Hub CSPM·Inspector 활성화 시", 23, MUTED, 600, "middle")

    phase(722, "B. 교차 확인·승인·재평가", [
        ("운영자", BLUE), ("Prowler", TEAL),
        ("CloudTrail", TEAL), ("담당자", RED),
    ])
    msg(905, 0, 1, "6. 독립 설정 점검", TEAL)
    msg(965, 1, 0, "7. 결과 범위 비교", TEAL)
    msg(1025, 0, 2, "8. API 변경 이력", TEAL)
    msg(1085, 0, 3, "9. 수정안·비용 승인", RED)
    msg(1145, 3, 0, "10. 승인 또는 보류", RED)
    msg(1205, 0, 3, "11. 수정 후 재평가·정상 동작", RED)
    s.text(600, 1275, "Prowler 결과는 독립 점검이며 Security Hub 연동은 선택 사항", 23, MUTED, 600, "middle")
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
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"'+(' stroke-dasharray="8 8"' if dashed else '')+(' marker-end="url(#arrow)"' if arrow else '')+'/>')
    out.append('</svg>')
    return "\n".join(out)


def drawio_page(scene: Scene) -> ET.Element:
    page = ET.Element("diagram", id="week3_" + scene.number, name=scene.number + " " + scene.title)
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
            text_width = 1200 if anchor == "start" else 700
            left = x if anchor == "start" else x - text_width / 2
            style = f"text;html=1;strokeColor=none;fillColor=none;align={'center' if anchor == 'middle' else 'left'};verticalAlign=middle;fontSize={size};fontColor={color};fontStyle={int(weight >= 700)};spacing=0;"
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", value=str(value), style=style, vertex="1", parent="1")
            ET.SubElement(cell, "mxGeometry", x=str(left), y=str(y-size-5), width=str(text_width), height=str(size+11), **{"as": "geometry"})
        elif item.kind == "line":
            points, color, width, dashed, arrow = a
            style = f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={color};strokeWidth={width};dashed={int(dashed)};endArrow={'classic' if arrow else 'none'};endFill=1;"
            cell = ET.SubElement(root, "mxCell", id=f"c{i}", style=style, edge="1", parent="1")
            geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
            ET.SubElement(geom, "mxPoint", x=str(points[0][0]), y=str(points[0][1]), **{"as": "sourcePoint"})
            ET.SubElement(geom, "mxPoint", x=str(points[-1][0]), y=str(points[-1][1]), **{"as": "targetPoint"})
    return page


DIAGRAMS = [
    ("01_security_evidence_map", evidence_map),
    ("02_s3_investigation_sequence", sequence),
    ("03_finops_network_cost_paths", cost_paths),
    ("04_iac_security_cost_gate", iac_gate),
    ("05_inspector_vulnerability_sequence", vulnerability_sequence),
]


def main() -> None:
    image_dir = ROOT / "images"
    drawio_dir = ROOT / "diagrams"
    image_dir.mkdir(exist_ok=True)
    drawio_dir.mkdir(exist_ok=True)
    master = ET.Element("mxfile", host="app.diagrams.net", type="device")
    for name, build in DIAGRAMS:
        scene = build()
        svg_path = image_dir / (name + ".svg")
        svg_path.write_text(svg(scene), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", "1800", str(svg_path), "-o", str(image_dir / (name + ".png"))], check=True)
        page = drawio_page(scene)
        single = ET.Element("mxfile", host="app.diagrams.net", type="device")
        single.append(page)
        ET.ElementTree(single).write(drawio_dir / (name + ".drawio"), encoding="utf-8", xml_declaration=True)
        master.append(drawio_page(scene))
    ET.ElementTree(master).write(drawio_dir / "00_week3_all_in_one.drawio", encoding="utf-8", xml_declaration=True)
    print(f"Built {len(DIAGRAMS)} diagrams (SVG, PNG, draw.io)")


if __name__ == "__main__":
    main()
