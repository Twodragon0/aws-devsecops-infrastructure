"""Export the week-eight post for Tistory: body Markdown, body HTML (HTML mode) and a local preview page.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-08/scripts/export_tistory.py

The canonical text is post.md in the same week folder; this script reads it
directly and never keeps a copy. It drops the title line and the closing hashtag line (enter them
in Tistory's own fields) and inserts the diagrams after the line containing each fixed anchor. If an anchor is no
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

# (anchor text in the canonical post, image file, alt text). Inserted after the one line that contains the anchor.
FIGURES = [
    ("온라인 수업은 10시부터 12시까지", "00_week8_overview.png",
     "8주차 한눈에 보기: AI 에이전트 위험, CLAUDE.md·권한·훅, 실습 A와 B, 파이프라인·설계서·AWS, 탁상 훈련·개선 다섯 블록과 "
     "수업이 끝나면 할 수 있는 네 가지"),
    ("| [7주차 CI/CD와 공급망 보안]", "01_week1_to_8_integration_map.png",
     "1주차 네트워크 신뢰 경계부터 7주차 CI/CD와 공급망 보안까지 각 주차의 산출물이 8주차의 AI 에이전트 가드레일, "
     "통합 보안 설계서, 탁상 훈련 기록, 후속 개선 계획으로 모이는 통합 지도"),
    ("세 가지를 동시에 주지 않는 것이 가장 확실한 방어입니다.", "10_agent_lethal_trifecta.png",
     "치명적 삼중주: 비공개 데이터 접근, 신뢰할 수 없는 입력, 외부 통신 세 다리와 실습 키트가 각각을 자르는 방법"
     "(시크릿·범위 밖 거절, untrusted_event 블록과 보조 수단인 의심 표시, curl·웹 도구·kubectl 외 프로그램 거절), "
     "OWASP LLM01·LLM06·ASI01~ASI04"),
    ("| 사람 | 승인과 기록 확인 |", "11_agent_guardrail_layers.png",
     "에이전트 통제 다섯 층(지침 CLAUDE.md, 권한 규칙, PreToolUse 훅 guard.py, 실행 환경, 사람)이 각각 막는지와 이번 실습의 "
     "파일, 그리고 자동은 allow, 승인은 ask, 사람만은 deny로 옮기는 세 등급"),
    ("구성은 이벤트 기반 대응의 네 칸입니다.", "07_ir_automation_map.png",
     "한눈에 보는 보안 운영 자동화 지도: 탐지, 분류, 승인, 대응, 복구, 개선 여섯 단계의 질문과 도구, 누가 실행하는지, "
     "그리고 같은 흐름을 노트북 실습(Falco, router.json, responder, approve, 격리, recover)과 AWS(GuardDuty, EventBridge, "
     "Automation, 승인, 역할 차단, 복구 확인)에서 나란히 보여 주는 두 갈래 지도"),
    ("마지막으로 `recover`는", "08_local_ir_lab_sequence.png",
     "실습 A 시퀀스 다이어그램: settlement 파드 셸 실행, Falco 탐지, 라우팅 규칙 일치, 자동 증거 수집과 티켓, 규칙 밖 이벤트 "
     "기록, 사고 지휘자 승인 후 격리, 제한 시간을 넘긴 승인은 실행하지 않음, 복구"),
    ("`agent-replay`는 두 계획에 적힌 도구 호출을", "12_prompt_injection_sequence.png",
     "실습 B 시퀀스 다이어그램: 공격자가 정산 파드의 셸 명령줄에 지시문을 심고, Falco proc.cmdline과 JSON 이벤트를 거쳐 "
     "untrusted_event 블록에 들어간다. 별도로 agent-replay가 두 계획을 훅에 보내 격리 제안은 승인 대기, 삭제는 거절, "
     "거짓 어노테이션은 허용하는 판단을 기록한다. 실제 명령은 실행하지 않는다."),
    ("| 보안 운영 에이전트 |", "13_agent_devsecops_pipeline.png",
     "DevOps 8단계 위에 놓은 에이전트의 자리: 코드(코딩 에이전트, 지침 파일), 빌드·테스트(CI 리뷰 에이전트 "
     "claude-code-action), 배포(OIDC 짧은 자격 증명), 운영·모니터(분류 에이전트, MCP 서버)마다 위험과 통제"),
    ("| 탐지·대응 |", "02_integrated_security_design.png",
     "가상 주문·정산 서비스의 경계, 계정·권한, 데이터, 파이프라인, 런타임, AI 에이전트, 탐지·대응 일곱 층마다 통제, "
     "증명하는 로그, 담당자, 출처 카드를 한 줄씩 적은 통합 보안 설계서 한 장"),
    ("세 등급을 AWS 동작으로 옮기는 기준은", "03_detection_response_approval_gates.png",
     "GuardDuty와 Security Hub 결과가 EventBridge 규칙과 대응 워크플로를 거쳐 자동 실행(AI 에이전트의 읽기 전용 분류 포함), "
     "승인 게이트를 거치는 승인 후 자동, 사람만 결정하는 세 등급으로 나뉘는 흐름과 AI 에이전트의 경계"),
    ("**승인과 시간 초과는 서로 다른 경로입니다.**", "09_aws_ir_approval_sequence.png",
     "AWS 시퀀스 다이어그램: GuardDuty 결과가 EventBridge 규칙에 맞아 Automation 런북을 시작하고, aws:approve로 사고 지휘자의 "
     "승인을 기다린 뒤 역할에 AWSDenyAll을 연결하며, 미승인 상태에서 30분이 지나면 중단하는 경로와 별도 통지 절차"),
    ("| 03:40 |", "04_tabletop_timeline_injects.png",
     "강의용 가정 시나리오의 주입 이벤트 7개(02:10부터 03:40까지, 02:22 에이전트의 iam:PutRolePolicy 거부 포함)를 탐지, "
     "분류, 승인, 대응, 복구 단계로 나눈 탁상 훈련 타임라인과 예시 판단"),
    ("역할 카드는 여섯 장입니다.", "05_roles_decision_rights.png",
     "사고 지휘자, 보안 당번, 플랫폼, 정산 리드, 개인정보 보호 담당, 기록 담당과 도구인 AI 분류 에이전트가 사고 선언, "
     "분류 검증, 승인, 실행, 에이전트 행동 기록, 통지, 차단 해제에서 무엇을 맡는지 보여 주는 결정 권한표"),
    ("이번 훈련의 교훈도 카드로 닫습니다.", "06_post_incident_improvement_loop.png",
     "훈련 기록에서 다음 훈련으로 이어지는 개선 루프, 발견 네 건의 개선 과제·담당·기한·재검증·비용과 남은 위험, "
     "NIST SP 800-61 Rev. 3의 CSF 2.0 기능 대응"),
]

PREVIEW_CSS = """
body{margin:0;background:#f3f4f6;font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;color:#222}
main{max-width:860px;margin:0 auto;background:#fff;padding:48px 56px 80px;line-height:1.8;font-size:16px}
h1{font-size:30px;line-height:1.4}h2{font-size:24px;margin-top:56px;border-bottom:1px solid #e5e7eb;padding-bottom:8px}h3{font-size:19px;margin-top:36px}
img{max-width:100%;height:auto;display:block;margin:20px auto;border:1px solid #e5e7eb}
table{border-collapse:collapse;width:100%;font-size:14px;margin:16px 0;display:block;overflow-x:auto}
th,td{border:1px solid #d1d5db;padding:8px 10px;vertical-align:top}tbody tr:first-child{background:#f3f4f6}
pre{background:#1f2937;color:#f9fafb;padding:16px;overflow-x:auto;font-size:13px;line-height:1.55;border-radius:6px}
code{font-family:Menlo,Consolas,monospace;font-size:.9em}p code,li code,td code{background:#f3f4f6;padding:1px 5px;border-radius:4px;color:#b42318}
blockquote{margin:20px 0;padding:12px 18px;border-left:4px solid #9ca3af;background:#f9fafb;color:#374151}
.meta{color:#6b7280;font-size:14px}
@media(max-width:600px){body{margin:0}main{padding:28px 16px 48px;overflow-wrap:anywhere}h1{font-size:24px}img{box-sizing:border-box}table{overflow-wrap:normal;word-break:keep-all}td{min-width:95px}td:nth-child(2){min-width:185px}}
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
    for anchor, image, alt in reversed(FIGURES):
        hits = [i for i, line in enumerate(out) if anchor in line]
        if len(hits) != 1:
            sys.exit(f"anchor {anchor!r} matched {len(hits)} lines in {POST.name}; update FIGURES")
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
    # Tistory moves thead outside the table. Keep the header row inside tbody.
    html = re.sub(r"<thead>\s*(.*?)\s*</thead>\s*<tbody>", r"<tbody>\n\1", html, flags=re.S)
    html = html.replace("<th>", "<td><strong>").replace("</th>", "</strong></td>")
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
