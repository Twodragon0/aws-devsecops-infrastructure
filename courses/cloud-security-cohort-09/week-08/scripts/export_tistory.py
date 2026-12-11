"""Export the week-eight post for Tistory: body Markdown, body HTML (HTML mode) and a local preview page.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-08/scripts/export_tistory.py

The canonical text is post.md in the same week folder; this script reads it
directly and never keeps a copy. It drops the title line and the closing hashtag line (enter them
in Tistory's own fields) and inserts the diagrams after fixed anchor lines. If an anchor is no
longer found exactly once, the export stops so a reworded draft cannot silently lose an image.
Images keep their ./images/*.png paths: upload each PNG in the editor at the same position
(or replace the src with the uploaded URL) before saving.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
POST = ROOT / "post.md"

# (line prefix in the canonical post, image file, alt text). Inserted after the matching line.
FIGURES = [
    ("온라인 수업은 10시부터 12시까지", "00_week8_overview.png",
     "8주차 한눈에 보기: 보안 운영 자동화 기초, 로컬 실습, 통합 설계서, AWS 자동화, 탁상 훈련, 사후 개선 여섯 단계와 "
     "수업이 끝나면 할 수 있는 네 가지"),
    ("| [7주차 CI/CD와 공급망 보안]", "01_week1_to_8_integration_map.png",
     "1주차 네트워크 신뢰 경계부터 7주차 파이프라인까지 각 주차의 산출물이 8주차 통합 보안 설계서, 자동화와 승인 경계, "
     "탁상 훈련 기록, 후속 개선 계획으로 모이는 통합 지도"),
    ("핵심은 대응 동작을 미리 **세 등급**으로", "07_ir_automation_map.png",
     "한눈에 보는 보안 운영 자동화 지도: 탐지, 분류, 승인, 대응, 복구, 개선 여섯 단계의 질문과 도구, 누가 실행하는지, "
     "그리고 같은 흐름을 노트북 실습(Falco, router.json, responder, approve, 격리, recover)과 AWS(GuardDuty, EventBridge, "
     "Automation, 승인, 역할 차단, 복구 확인)에서 나란히 보여 주는 두 갈래 지도"),
    ("마지막으로 `recover`는", "08_local_ir_lab_sequence.png",
     "로컬 실습 시퀀스 다이어그램: settlement 파드 셸 실행, Falco 탐지, 라우팅 규칙 일치, 자동 증거 수집과 티켓, 규칙 밖 이벤트 "
     "기록, 사고 지휘자 승인 후 격리, 제한 시간 초과 시 Abort, 복구"),
    ("| 탐지·대응 |", "02_integrated_security_design.png",
     "가상 주문·정산 서비스의 경계, 계정·권한, 데이터, 파이프라인, 런타임, 탐지·대응 여섯 층마다 통제, 증명하는 로그, "
     "담당자, 출처 카드를 한 줄씩 적은 통합 보안 설계서 한 장"),
    ("1절의 세 등급을 AWS 동작으로 옮깁니다.", "03_detection_response_approval_gates.png",
     "GuardDuty와 Security Hub 결과가 EventBridge 규칙과 대응 워크플로를 거쳐 자동 실행, 승인 게이트를 거치는 승인 후 자동, "
     "사람만 결정하는 세 등급으로 나뉘는 흐름과 AI 트리아지 보조의 경계"),
    ("읽을 곳이 세 군데 있습니다. 첫째, 제한 시간을", "09_aws_ir_approval_sequence.png",
     "AWS 시퀀스 다이어그램: GuardDuty 결과가 EventBridge 규칙에 맞아 Automation 런북을 시작하고, aws:approve로 사고 지휘자의 "
     "승인을 기다린 뒤 역할에 AWSDenyAll을 연결하며, 30분이 지나면 Abort하고 대리 승인자를 호출하는 과정"),
    ("| 03:40 |", "04_tabletop_timeline_injects.png",
     "강의용 가정 시나리오의 주입 이벤트 I1부터 I10까지를 탐지, 분류, 승인, 대응, 복구 단계로 나눈 탁상 훈련 타임라인"),
    ("역할 카드는 여섯 장입니다.", "05_roles_decision_rights.png",
     "사고 지휘자, 보안 당번, 플랫폼, 정산 리드, 개인정보 보호 담당, 기록 담당과 AI 보조 도구가 사고 선언, 승인, 실행, "
     "억제, 통지, 차단 해제에서 결정·의견·실행·확인 중 무엇을 맡는지 보여 주는 결정 권한표"),
    ("이번 훈련의 교훈도 카드로 닫습니다.", "06_post_incident_improvement_loop.png",
     "훈련 기록, 발견, 개선 카드, 재검증, 설계서 갱신, 다음 훈련으로 이어지는 사후 개선 루프와 NIST SP 800-61 Rev. 3의 "
     "CSF 2.0 기능 대응"),
]

PREVIEW_CSS = """
body{margin:0;background:#f3f4f6;font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;color:#222}
main{max-width:860px;margin:0 auto;background:#fff;padding:48px 56px 80px;line-height:1.8;font-size:16px}
h1{font-size:30px;line-height:1.4}h2{font-size:24px;margin-top:56px;border-bottom:1px solid #e5e7eb;padding-bottom:8px}h3{font-size:19px;margin-top:36px}
img{max-width:100%;height:auto;display:block;margin:20px auto;border:1px solid #e5e7eb}
table{border-collapse:collapse;width:100%;font-size:14px;margin:16px 0;display:block;overflow-x:auto}
th,td{border:1px solid #d1d5db;padding:8px 10px;vertical-align:top}th{background:#f3f4f6}
pre{background:#1f2937;color:#f9fafb;padding:16px;overflow-x:auto;font-size:13px;line-height:1.55;border-radius:6px}
code{font-family:Menlo,Consolas,monospace;font-size:.9em}p code,li code,td code{background:#f3f4f6;padding:1px 5px;border-radius:4px;color:#b42318}
blockquote{margin:20px 0;padding:12px 18px;border-left:4px solid #9ca3af;background:#f9fafb;color:#374151}
.meta{color:#6b7280;font-size:14px}
@media(max-width:600px){body{margin:0}main{padding:28px 16px 48px;overflow-wrap:anywhere}h1{font-size:24px}img{box-sizing:border-box}}
"""


def split_post(text: str) -> tuple[str, str, list[str]]:
    lines = text.rstrip("\n").splitlines()
    assert lines[0].startswith("# "), "first line must be the title"
    title = lines[0][2:].strip()
    assert re.fullmatch(r"(#\S+\s*)+", lines[-1].strip()), "last line must be the hashtag list"
    tags = re.findall(r"#(\S+)", lines[-1])
    body = lines[1:-1]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return title, ", ".join(tags), body


def insert_figures(lines: list[str]) -> list[str]:
    out = list(lines)
    for prefix, image, alt in reversed(FIGURES):
        hits = [i for i, line in enumerate(out) if line.startswith(prefix)]
        if len(hits) != 1:
            sys.exit(f"anchor {prefix!r} matched {len(hits)} lines in {POST.name}; update FIGURES")
        out[hits[0] + 1:hits[0] + 1] = ["", f"![{alt}](./images/{image})"]
    return out


def to_html(markdown: str) -> str:
    result = subprocess.run(
        ["pandoc", "-f", "gfm", "-t", "html", "--no-highlight", "--wrap=none"],
        input=markdown, capture_output=True, text=True, check=True,
    )
    html = result.stdout
    # Tistory's HTML mode may drop <input>; keep the checklist readable as text.
    html = re.sub(r'<input type="checkbox"[^>]*/?>\s*', "□ ", html)
    return html


def main() -> None:
    title, tags, lines = split_post(POST.read_text(encoding="utf-8"))
    body = "\n".join(insert_figures(lines)) + "\n"
    (ROOT / "tistory_body.md").write_text(body, encoding="utf-8")
    body_html = to_html(body)
    (ROOT / "tistory_body.html").write_text(body_html, encoding="utf-8")
    preview = (
        "<!doctype html><html lang=\"ko\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>미리보기 · {title}</title><style>{PREVIEW_CSS}</style></head><body><main>"
        f"<h1>{title}</h1><p class=\"meta\">태그: {tags}</p>{body_html}</main></body></html>"
    )
    (ROOT / "tistory_preview.html").write_text(preview, encoding="utf-8")
    images = re.findall(r'src="(\./images/[^"]+)"', body_html)
    print(f"source: {POST.relative_to(REPO)}")
    print(f"title: {title}\ntags: {tags}")
    print(f"images in order ({len(images)}): " + ", ".join(Path(p).name for p in images))
    missing = [p for p in images if not (ROOT / p).exists()]
    print("missing images:", missing or "none")
    if missing or len(images) != len(FIGURES):
        sys.exit(1)


if __name__ == "__main__":
    main()
