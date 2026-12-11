"""Render the week-two visual system as SVG, PNG and editable draw.io pages."""

from __future__ import annotations

import base64
import html
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
W, H = 1600, 900
INK = "#14253D"
MUTED = "#60738B"
BLUE = "#2563EB"
TEAL = "#009B84"
ORANGE = "#F39B23"
PURPLE = "#7658C9"
RED = "#DF5B55"


@dataclass
class Item:
    kind: str
    args: tuple


class Scene:
    def __init__(self, number: str, title: str, subtitle: str, takeaway: str):
        self.number, self.title, self.subtitle, self.takeaway = number, title, subtitle, takeaway
        self.items: list[Item] = []

    def box(self, x, y, w, h, fill="#FFFFFF", stroke="#DCE5EF", radius=20, sw=2):
        self.items.append(Item("box", (x, y, w, h, fill, stroke, radius, sw)))

    def text(self, x, y, value, size=22, color=INK, weight=500, anchor="start"):
        self.items.append(Item("text", (x, y, value, size, color, weight, anchor)))

    def path(self, coords, color=BLUE, width=4, dashed=False, arrow=True):
        self.items.append(Item("path", (tuple(coords), color, width, dashed, arrow)))

    def icon(self, x, y, name, size=56):
        self.items.append(Item("icon", (x, y, name, size)))

    def card(self, x, y, w, h, title, sub, icon=None, color=BLUE, fill="#FFFFFF"):
        self.box(x, y, w, h, fill)
        self.box(x, y, 7, h, color, color, 4, 0)
        tx = x + 28
        compact = h < 95
        if icon:
            tile = 48 if compact else 68
            top = 11 if compact else 21
            self.box(tx, y + top, tile, tile, "#F5F8FC", "#E7EDF5", 12, 1)
            self.icon(tx + (7 if compact else 12), y + top + (7 if compact else 12), icon, 34 if compact else 44)
            tx += 64 if compact else 88
        self.text(tx, y + (31 if compact else 43), title, 20 if compact else 23, INK, 700)
        self.text(tx, y + (57 if compact else 76), sub, 15 if compact else 17, MUTED, 450)

    def tag(self, x, y, label, fill="#EAF1FF", color=BLUE, w=None):
        w = w or (len(label) * 15 + 30)
        self.box(x, y, w, 35, fill, fill, 17, 0)
        self.text(x + 15, y + 24, label, 16, color, 700)


def base(n, title, subtitle, takeaway):
    s = Scene(n, title, subtitle, takeaway)
    s.box(0, 0, W, H, "#F7F9FC", "#F7F9FC", 0, 0)
    s.box(0, 0, W, 147, INK, INK, 0, 0)
    s.box(52, 42, 70, 64, "#284263", "#284263", 17, 0)
    s.text(87, 85, n, 26, "#FFFFFF", 800, "middle")
    s.text(147, 73, title, 37, "#FFFFFF", 800)
    s.text(149, 112, subtitle, 18, "#CAD8E7", 450)
    s.box(52, 830, 1496, 48, "#E8F0FA", "#E8F0FA", 13, 0)
    s.text(75, 862, "KEY TAKEAWAY", 16, BLUE, 800)
    s.text(250, 862, takeaway, 18, INK, 600)
    return s


def region():
    s = base("01", "리전 · AZ · 데이터센터, 어디까지 분리되나?", "물리적 장애 경계와 애플리케이션의 복구 경로를 한 장으로", "AZ는 하나 이상의 데이터센터로 이루어집니다. 다중 AZ 배치 뒤 장애 조치도 검증하세요.")
    s.box(56, 188, 1032, 604, "#FFFFFF", "#C6D6E6", 22, 2)
    s.tag(82, 211, "AWS REGION  /  서울", w=300)
    s.text(83, 282, "가용 영역마다 독립된 물리 인프라", 25, INK, 800)
    for x, az, tint, accent in [(82,"AZ A","#EAF2FF",BLUE),(583,"AZ B","#EAF9F5",TEAL)]:
        s.box(x, 307, 477, 411, tint, "#C9D9E8", 18, 2)
        s.tag(x+23, 329, az, "#FFFFFF", accent, 95)
        s.text(x+139, 354, "독립된 장애 도메인", 18, MUTED, 650)
        s.box(x+23, 391, 431, 155, "#FFFFFF", "#D9E4EE", 14, 1)
        for j, label in enumerate(["전력 · 냉각", "네트워크", "서버 · 스토리지"]):
            s.box(x+42+j*132, 414, 118, 47, "#F3F7FB", "#E2EAF2", 11, 1)
            s.text(x+101+j*132, 445, label, 15, INK, 700, "middle")
        s.text(x+43, 511, "하나 이상의 데이터센터", 19, accent, 800)
        s.card(x+23, 577, 431, 110, "서비스 인스턴스", "워크로드를 AZ별로 분산", "ec2", accent)
    s.path([(536, 737),(536, 759),(817, 759),(817, 737)], PURPLE, 3, True)
    s.tag(558, 739, "다중 AZ 배치", "#F1EBFF", PURPLE, 190)
    s.box(1120, 188, 425, 604, "#14253D", "#14253D", 22, 0)
    s.text(1150, 239, "장애 실험", 26, "#FFFFFF", 800)
    s.text(1150, 278, "AZ A가 응답하지 않으면?", 19, "#CEDBE8")
    s.box(1150, 326, 365, 90, "#3B3444", "#C56660", 15, 1)
    s.text(1172, 366, "AZ A", 21, "#FFB2A8", 800)
    s.text(1172, 394, "요청 처리 불가", 17, "#F5D0CD")
    s.path([(1331, 422),(1331, 466)], "#82C8B7", 4)
    s.box(1150, 476, 365, 94, "#1E504B", "#4AAE97", 15, 1)
    s.text(1172, 517, "AZ B", 21, "#99E5CB", 800)
    s.text(1172, 548, "남은 용량으로 서비스 지속", 17, "#D6F4EA")
    s.box(1150, 613, 365, 125, "#203956", "#405F7E", 15, 1)
    s.text(1172, 655, "검증 항목", 21, "#FFFFFF", 800)
    s.text(1172, 690, "헬스 체크 · 용량 · DB 장애 조치", 16, "#D1DFED")
    return s


def network():
    s = base("02", "2개 AZ의 VPC, 진입·앱·데이터 경로", "ALB 노드 · AZ별 NAT · 프라이빗 EC2 · RDS 장애 조치", "퍼블릭 서브넷은 IGW 경로, 프라이빗 앱은 NAT 또는 Endpoint 경로를 확인하세요.")
    s.box(52, 185, 1151, 610, "#FFFFFF", "#B9CCE0", 22, 2)
    s.tag(78, 205, "VPC 10.0.0.0/16", w=226)
    s.tag(321, 205, "IGW / 0.0.0.0/0", "#EAF1FF", BLUE, 228)
    s.tag(561, 205, "인터넷 요청 · 443", "#EAF1FF", BLUE, 218)
    s.text(943, 231, "같은 리전 · 서로 다른 AZ", 17, MUTED, 600)
    for x, az, cidr in [(75,"가용 영역 A","10.0.0.0/20"),(638,"가용 영역 B","10.0.16.0/20")]:
        s.box(x, 267, 540, 490, "#F7FAFD", "#CAD9E8", 17, 2)
        s.text(x+21, 305, az, 23, INK, 800)
        s.text(x+339, 305, cidr, 16, MUTED, 650)
        for y,label,fill in [(321,"PUBLIC SUBNET","#E8F1FF"),(462,"PRIVATE APP","#E7F8F3"),(603,"PRIVATE DATA","#F2ECFB")]:
            s.box(x+17,y,506,126,fill,fill,13,0)
            s.text(x+340,y+26,label,14,MUTED,800)
        s.card(x+29,357,241,78,"ALB 노드","HTTPS 443","alb",BLUE)
        s.card(x+278,357,236,78,"NAT Gateway","AZ별 egress","nat",ORANGE)
        s.card(x+29,500,340,78,"EC2 애플리케이션","공인 IP 없음","ec2",TEAL)
        s.tag(x+385,513,"App SG","#FFFFFF",TEAL,106)
        s.card(x+29,641,340,78,"RDS Primary" if x<500 else "RDS Standby","DB SG · 프라이빗","rds",PURPLE)
        s.path([(x+156,436),(x+156,492)],BLUE,3)
        s.path([(x+156,579),(x+156,633)],TEAL,3)
        s.path([(x+374,570),(x+493,570),(x+493,441)],ORANGE,3,True)
    s.path([(624,246),(624,284),(220,284),(220,349)],BLUE,4)
    s.path([(624,284),(782,284),(782,349)],BLUE,4)
    s.tag(532,260,"요청 분산", "#FFFFFF",BLUE,130)
    s.path([(452,725),(452,741),(1015,741),(1015,725)],PURPLE,3,True)
    s.tag(626,729,"RDS 복제 · 장애 조치", "#F2ECFB",PURPLE,238)
    s.box(1231,185,315,610,"#14253D","#14253D",22,0)
    s.text(1258,232,"설계 검증",25,"#FFFFFF",800)
    for y,n,title,sub in [(279,"01","인바운드","ALB만 443 공개"),(399,"02","앱·데이터","SG 참조 / 최소 포트"),(519,"03","아웃바운드","AZ별 NAT 또는 VPCE"),(639,"04","운영 접속","SSM / SSH 인바운드 없음")]:
        s.box(1252,y,274,101,"#203956","#3A5977",13,1)
        s.text(1270,y+36,n,18,"#7CBFFF",800)
        s.text(1312,y+36,title,20,"#FFFFFF",750)
        s.text(1270,y+72,sub,15,"#D3E0ED")
    return s


def sequence():
    s = base("03", "SSM Session Manager 접속 시퀀스", "Agent 채널 → 인증 → API 요청 → 세션 → 감사 기록", "CloudTrail API 기록과 세션 콘텐츠 로그는 다릅니다. 콘텐츠 로깅은 별도 설정하세요.")
    xs=[160,470,780,1090,1400]
    actors=[("운영자","콘솔 / CLI",None),("IAM Identity Center","SSO · MFA","identity"),("Session Manager","세션 제어","ssm"),("Private EC2","SSM Agent","ec2"),("로그 목적지","CloudTrail / CW Logs","cloudtrail")]
    for x,(name,sub,icon) in zip(xs,actors):
        s.box(x-133,190,266,103,"#FFFFFF","#DCE5EF",16,2)
        if icon: s.icon(x-115,217,icon,46)
        tx=x-115+(59 if icon else 0)
        s.text(tx,233,name,18,INK,750)
        s.text(tx,263,sub,15,MUTED)
        s.path([(x,295),(x,766)],"#BBC9D8",2,True,False)
    rows=[(342,3,2,"① Agent 아웃바운드 443 채널",ORANGE),(405,0,1,"② SSO · MFA 인증",BLUE),(468,1,0,"③ 임시 자격 증명",TEAL),(531,0,2,"④ StartSession API",BLUE),(594,2,3,"⑤ 양방향 세션 데이터",TEAL),(657,2,4,"⑥ 세션 콘텐츠 로그 (옵션)",PURPLE),(720,2,0,"⑦ 종료 · 세션 이력",PURPLE)]
    for n,(y,a,b,label,color) in enumerate(rows,1):
        s.box(56,y-24,1487,53,"#FFFFFF" if n%2 else "#EFF4FA","#FFFFFF" if n%2 else "#EFF4FA",9,0)
        s.path([(xs[a],y),(xs[b],y)],color,3)
        cx=(xs[a]+xs[b])/2
        tw=293 if n in (1,6) else 254
        s.box(cx-tw/2,y-19,tw,29,"#FFFFFF","#DDE7F0",9,1)
        s.text(cx,y+1,label,15,INK,700,"middle")
    s.tag(58,760,"CloudTrail: 세션 API 이벤트  /  CloudWatch Logs·S3: 설정 시 세션 내용", "#EAF1FF", BLUE, 775)
    return s


def security():
    s=base("04","S3 예방 통제 → GuardDuty S3 Protection","S3 API 이벤트를 분석해 Finding을 만들고, 사람의 검토로 대응", "S3 Protection 활성화 여부와 과금량을 확인하세요. Finding은 자동 격리 명령이 아닙니다.")
    s.box(55,185,662,570,"#FFFFFF","#CBD9E8",20,2)
    s.tag(80,209,"PREVENT  ·  접근과 데이터 보호", "#EAF1FF",BLUE,350)
    s.card(82,284,590,110,"IAM 역할 · 버킷 정책","누가 어떤 객체를 읽고 쓰는가?","identity",BLUE)
    s.card(82,436,590,110,"Amazon S3 버킷","공개 접근 차단 · 암호화 · 복구","s3",TEAL)
    s.path([(379,397),(379,428)],TEAL,4)
    s.path([(677,491),(730,491),(730,346),(768,346)],TEAL,3)
    s.box(82,605,590,103,"#EFF6FD","#D8E8F6",13,1)
    s.text(105,643,"예방 통제 확인",20,INK,800)
    s.text(105,680,"Access Analyzer · 버킷 설정 · 최소 권한",17,MUTED)
    s.box(746,185,798,570,"#FFFFFF","#CBD9E8",20,2)
    s.tag(772,209,"DETECT  ·  이벤트에서 조치까지", "#FFF2E0",ORANGE,355)
    s.box(775,285,320,122,"#F4F7FB","#E0E9F2",14,1)
    s.text(798,325,"S3 API 데이터 이벤트",21,INK,800)
    s.text(798,358,"GetObject · PutObject",17,MUTED)
    s.text(798,384,"DeleteObject 등",17,MUTED)
    s.card(1165,285,330,122,"GuardDuty","S3 Protection","guardduty",ORANGE)
    s.path([(1100,345),(1157,345)],ORANGE,4)
    s.card(775,487,320,122,"EventBridge","Finding 규칙 · 알림",None,PURPLE)
    s.box(1165,487,330,122,"#14253D","#14253D",15,0)
    s.text(1188,531,"운영자 검토",22,"#FFFFFF",800)
    s.text(1188,565,"오탐 · 영향도 · 티켓",16,"#D6E2ED")
    s.path([(1330,413),(1330,450),(935,450),(935,480)],ORANGE,4)
    s.path([(1100,548),(1157,548)],PURPLE,4)
    s.box(777,648,717,67,"#FFF6EA","#F5DFC2",12,1)
    s.text(798,689,"S3 Protection은 별도 활성화 · 사용량 기반 비용 확인",17,"#98601C",700)
    return s


def finops():
    s=base("05","개발자가 반복하는 FinOps 루프","측정 → 추천 검토 → 작은 변경 → 성능·비용 재검증", "FinOps는 한 번의 절감 작업이 아닙니다. 변경 전후 사용량과 서비스 품질을 함께 보세요.")
    steps=[(57,"01","INFORM","사용량을 측정","Cost Explorer · 태그","costexplorer",BLUE),(430,"02","OPTIMIZE","추천을 검토","Compute Optimizer · Hub","optimizer",PURPLE),(803,"03","OPERATE","작게 변경","종료 · 크기 조정 · 경로","ec2",TEAL),(1176,"04","VERIFY","결과를 재검증","지연 · 오류 · 실제 비용","budgets",ORANGE)]
    for i,(x,n,phase,title,sub,icon,color) in enumerate(steps):
        s.box(x,215,342,248,"#FFFFFF","#D8E3EE",18,2)
        s.box(x,215,342,8,color,color,4,0)
        s.tag(x+22,239,n,"#F0F4FA",color,51)
        s.text(x+88,265,phase,17,color,800)
        s.box(x+22,291,67,67,"#F4F7FB","#E2EAF2",13,1)
        s.icon(x+34,303,icon,43)
        s.text(x+22,397,title,24,INK,800)
        s.text(x+22,432,sub,16,MUTED,600)
        if i<3: s.path([(x+346,338),(x+366,338)],color,3)
    s.path([(1350,478),(1350,497),(228,497),(228,478)],"#AFC0D2",3,True)
    s.tag(641,481,"반복 개선", "#EAF1FF",BLUE,146)
    s.text(66,559,"개발팀이 먼저 볼 세 가지 비용 신호",25,INK,800)
    hotspots=[(57,"EC2 · GPU","유휴 시간 / 사용률","종료 · 크기 조정","ec2",BLUE),(557,"NAT · AZ 전송","처리 GB / 교차 AZ 경로","같은 AZ 경로 · S3 Endpoint","nat",ORANGE),(1057,"S3 · 로그","저장 GB / 요청 / 보존일","수명주기 · 로그 보존","s3",TEAL)]
    for x,title,measure,action,icon,color in hotspots:
        s.box(x,588,462,178,"#FFFFFF","#D8E3EE",16,2)
        s.box(x+20,608,65,65,"#F4F7FB","#E2EAF2",13,1)
        s.icon(x+32,620,icon,41)
        s.text(x+102,635,title,22,INK,800)
        s.text(x+24,709,"관측  "+measure,16,MUTED,600)
        s.text(x+24,741,"행동  "+action,16,color,700)
    return s


def network_cost():
    s=base("06","AWS 네트워크 비용: 경로를 바꾸면 달라진다","S3 요청 · NAT Gateway · AZ 간 전송을 라우팅 관점에서 비교","정확한 절감액은 리전·트래픽·구성에 따라 달라집니다. Cost Explorer로 확인하세요.")
    for x,title,tag,color,fill in [(61,"기본 경로: NAT를 통한 S3","비용 발생 지점",RED,"#FFF6F4"),(820,"대안 경로: S3 Gateway Endpoint","요금 구조 확인",TEAL,"#F1FBF7")]:
        s.box(x,198,717,535,"#FFFFFF","#DCE5EF",21,2)
        s.box(x+20,219,677,69,fill,fill,13,0)
        s.text(x+40,264,title,24,INK,800)
        s.tag(x+30,311,tag,"#FCE7E4" if color==RED else "#E1F6EE",color,190)
    # Left: an instance in AZ B crossing to NAT in A, then S3.
    s.card(97,383,236,96,"EC2 · AZ B","Private Subnet","ec2",BLUE)
    s.card(384,383,236,96,"NAT · AZ A","Public Subnet","nat",ORANGE)
    s.card(238,563,247,96,"Amazon S3","같은 리전","s3",TEAL)
    s.path([(336,430),(377,430)],RED,4)
    s.path([(502,485),(502,531),(359,531),(359,557)],ORANGE,4)
    s.tag(123,503,"교차 AZ 데이터 전송", "#FCE7E4",RED,220)
    s.tag(493,503,"NAT 처리량 + 시간", "#FFF0D8",ORANGE,210)
    # Right: direct S3 gateway endpoint path, NAT reserved for external traffic.
    s.card(859,383,236,96,"EC2 · AZ B","Private Subnet","ec2",BLUE)
    s.card(1154,383,236,96,"Gateway EP","S3 라우트 테이블",None,TEAL)
    s.card(1010,563,247,96,"Amazon S3","같은 리전","s3",TEAL)
    s.path([(1099,430),(1147,430)],TEAL,4)
    s.path([(1272,485),(1272,531),(1133,531),(1133,557)],TEAL,4)
    s.tag(866,503,"엔드포인트 추가 요금 없음", "#E1F6EE",TEAL,275)
    s.box(61,750,1486,61,"#14253D","#14253D",14,0)
    s.text(87,789,"비교식",18,"#8FC3FF",800)
    s.text(188,789,"NAT 시간 + 처리량 + 교차 AZ 전송   ↔   Gateway Endpoint 추가 요금 없음 (S3 자체 요금은 별도)",19,"#FFFFFF",600)
    return s


def nat_modes():
    s=base("07","AZ별 NAT와 Regional NAT, 무엇이 달라졌나?","AWS 공식 2025–2026 네트워크 자료를 바탕으로 다시 그린 비교도","Regional NAT는 단일 ID로 AZ별 확장을 관리합니다. 비용과 지원 조건은 별도 확인하세요.")
    for x,title,sub,tint,accent in [
        (56,"AZ별 NAT Gateway","기존 설계 · AZ마다 NAT와 라우트", "#FFF8ED",ORANGE),
        (812,"Regional NAT Gateway","새 선택지 · 하나의 NAT ID와 자동 확장", "#EEF6FF",BLUE),
    ]:
        s.box(x,189,728,555,"#FFFFFF","#C9D9E8",20,2)
        s.box(x+18,208,692,79,tint,tint,12,0)
        s.text(x+37,243,title,26,INK,800)
        s.text(x+37,273,sub,17,MUTED,550)
    # Zonal NAT: each AZ has its own public subnet, gateway and private route.
    for y,az,idx in [(322,"AZ A","A"),(495,"AZ B","B")]:
        s.box(85,y,668,143,"#F7FAFD","#D4E1EE",14,1)
        s.tag(105,y+16,az,"#EAF1FF",BLUE,98)
        s.card(217,y+34,213,76,"EC2 · Private","0.0.0.0/0","ec2",TEAL)
        s.card(493,y+34,223,76,"NAT · "+idx,"Public Subnet","nat",ORANGE)
        s.path([(434,y+72),(485,y+72)],ORANGE,4)
    s.text(98,688,"각 AZ의 프라이빗 라우트 → 같은 AZ의 NAT",18,INK,650)
    # Regional NAT: one gateway ID expands its data plane into AZs with workloads.
    s.tag(851,304,"단일 NAT Gateway ID", "#EAF1FF",BLUE,232)
    for y,az in [(354,"AZ A"),(510,"AZ B")]:
        s.box(842,y,666,136,"#F7FAFD","#D4E1EE",14,1)
        s.tag(861,y+15,az,"#FFFFFF",BLUE,98)
        s.card(966,y+37,232,76,"EC2 · Private","0.0.0.0/0","ec2",TEAL)
        s.card(1260,y+37,218,76,"NAT 처리 지점","AZ별 자동 확장","nat",BLUE)
        s.path([(1205,y+75),(1252,y+75)],BLUE,4)
    s.text(855,688,"NAT용 퍼블릭 서브넷 없이 VPC 수준에서 관리",18,INK,650)
    s.box(57,763,1485,48,"#E8F0FA","#E8F0FA",11,0)
    s.text(81,795,"판단 기준",17,BLUE,800)
    s.text(209,795,"가용성 · 지원 리전/AZ · 기존 연결 전환 · NAT 시간/처리량/전송 요금",18,INK,650)
    return s


SCENES=[region(),network(),sequence(),security(),finops(),network_cost(),nat_modes()]


def icon_uri(name):
    payload=(ROOT/"assets"/"aws"/(name+".png")).read_bytes()
    return "data:image/png;base64,"+base64.b64encode(payload).decode()


def svg(scene):
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Apple SD Gothic Neo, Noto Sans CJK KR, Arial, sans-serif">',
         '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="context-stroke"/></marker></defs>']
    for item in scene.items:
        a=item.args
        if item.kind=="box":
            x,y,w,h,fill,stroke,r,sw=a
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        elif item.kind=="text":
            x,y,value,size,color,weight,anchor=a
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(value))}</text>')
        elif item.kind=="path":
            points,color,width,dashed,arrow=a
            pts=" ".join(f"{x},{y}" for x,y in points)
            out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'+(' stroke-dasharray="8 7"' if dashed else '')+(' marker-end="url(#arr)"' if arrow else '')+'/>')
        elif item.kind=="icon":
            x,y,name,size=a
            out.append(f'<image x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="{icon_uri(name)}"/>')
    out.append('</svg>')
    return "\n".join(out)


def drawio_page(scene):
    page=ET.Element("diagram", id="week2_"+scene.number, name=scene.number+" "+scene.title)
    model=ET.SubElement(page,"mxGraphModel",page="1",pageWidth=str(W),pageHeight=str(H),background="#F7F9FC")
    root=ET.SubElement(model,"root")
    ET.SubElement(root,"mxCell",id="0")
    ET.SubElement(root,"mxCell",id="1",parent="0")
    for i,item in enumerate(scene.items):
        a=item.args
        if item.kind=="box":
            x,y,w,h,fill,stroke,r,sw=a
            style=f"rounded={1 if r else 0};arcSize=12;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
            cell=ET.SubElement(root,"mxCell",id=f"c{i}",style=style,vertex="1",parent="1")
            ET.SubElement(cell,"mxGeometry",x=str(x),y=str(y),width=str(w),height=str(h),**{"as":"geometry"})
        elif item.kind=="text":
            x,y,value,size,color,weight,anchor=a
            width=850 if anchor=="start" else 450
            left=x if anchor=="start" else x-width/2
            style=f"text;html=1;strokeColor=none;fillColor=none;align={'center' if anchor=='middle' else 'left'};verticalAlign=middle;fontSize={size};fontColor={color};fontStyle={1 if weight>=700 else 0};spacing=0;"
            cell=ET.SubElement(root,"mxCell",id=f"c{i}",value=str(value),style=style,vertex="1",parent="1")
            ET.SubElement(cell,"mxGeometry",x=str(left),y=str(y-size-3),width=str(width),height=str(size+10),**{"as":"geometry"})
        elif item.kind=="path":
            points,color,width,dashed,arrow=a
            style=f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={color};strokeWidth={width};dashed={1 if dashed else 0};endArrow={'classic' if arrow else 'none'};endFill=1;"
            cell=ET.SubElement(root,"mxCell",id=f"c{i}",style=style,edge="1",parent="1")
            geom=ET.SubElement(cell,"mxGeometry",relative="1",**{"as":"geometry"})
            ET.SubElement(geom,"mxPoint",x=str(points[0][0]),y=str(points[0][1]),**{"as":"sourcePoint"})
            ET.SubElement(geom,"mxPoint",x=str(points[-1][0]),y=str(points[-1][1]),**{"as":"targetPoint"})
            if len(points)>2:
                arr=ET.SubElement(geom,"Array",**{"as":"points"})
                for x,y in points[1:-1]: ET.SubElement(arr,"mxPoint",x=str(x),y=str(y))
        elif item.kind=="icon":
            x,y,name,size=a
            style=f"shape=image;aspect=fixed;image={icon_uri(name)};"
            cell=ET.SubElement(root,"mxCell",id=f"c{i}",style=style,vertex="1",parent="1")
            ET.SubElement(cell,"mxGeometry",x=str(x),y=str(y),width=str(size),height=str(size),**{"as":"geometry"})
    return page


def main():
    images=ROOT/"images"; drawio=ROOT/"drawio"
    images.mkdir(exist_ok=True); drawio.mkdir(exist_ok=True)
    names=["01_region_az_datacenter","02_vpc_network_architecture","03_ssm_sequence","04_s3_guardduty_response","05_finops_cost_drivers","06_network_cost_paths","07_zonal_vs_regional_nat"]
    master=ET.Element("mxfile",host="app.diagrams.net",type="device")
    for scene,name in zip(SCENES,names):
        (images/(name+".svg")).write_text(svg(scene))
        page=drawio_page(scene)
        mx=ET.Element("mxfile",host="app.diagrams.net",type="device")
        mx.append(page)
        ET.ElementTree(mx).write(drawio/(name+".drawio"),encoding="utf-8",xml_declaration=True)
        master.append(drawio_page(scene))
    ET.ElementTree(master).write(drawio/"00_week2_all_in_one.drawio",encoding="utf-8",xml_declaration=True)
    print("Rendered",len(SCENES),"SVG + editable draw.io pages")


if __name__=="__main__": main()
