"""Export the week-five post for Tistory: body Markdown, body HTML (HTML mode) and a local preview page.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-05/scripts/export_tistory.py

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
    ("온라인 수업은 10시부터 12시까지", "00_week5_overview.png",
     "5주차 한눈에 보기: 이번 주 질문, 거버넌스 지도·계정 구조·로그 수집·SIEM 탐지·대응·ISMS-P 증적의 여섯 단계, "
     "수업 목표 네 가지와 결과물 W5-001 카드를 정리한 개요도"),
    ("| [4주차 개선 과제와 증적]", "01_week1_to_5_progression.png",
     "1주차 네트워크 신뢰 경계, 2주차 AWS 아키텍처, 3주차 보안·FinOps 운영표, 4주차 개선 과제 W4-002가 "
     "5주차 Control Tower·SCP 실습에서 각각 어떻게 쓰이는지 보여 주는 흐름도"),
    ("[6기](https://twodragon.tistory.com/643)", "08_zero_trust_governance_map.png",
     "QueryPie Zero Trust Framework V4 구성도를 참고해 단순화한 제로트러스트 거버넌스 지도. 신원, 기기 신뢰, 네트워크 접근, "
     "클라우드 계정 가드레일(이번 주), 자원 접근 통제, 클라우드 보안 상태, SaaS, 엣지, 개발 파이프라인과 이를 증명하는 로그·SIEM 층"),
    ("주문 서비스와 정산 서비스가 각각", "10_multi_account_reference_architecture.png",
     "멀티 계정 감사 로그 구성도. 외부 IdP와 IAM Identity Center 연동, 관리 계정에서 OU로 SCP·RCP 부착, 조직 추적과 운영 계정 "
     "자체 추적이 로그 아카이브 S3로 모이고, S3에서 SNS·SQS를 거쳐 Splunk로, 또 Datadog으로 수집되어 보안 당번에게 경보가 가는 흐름을 번호로 표시"),
    ("AWS Organizations의 OU는 공통 정책을", "02_ou_account_map.png",
     "AWS Organizations 루트 아래 관리 계정, 로그 아카이브·감사 계정이 있는 Security OU, 주문·정산 계정이 있는 "
     "운영 OU와 SCP 부착 지점, 로그 사본 전달 경로, 계정마다 확인할 항목을 표시한 계정 지도"),
    ("여기서 통제의 종류를 고르는 기준은", "03_control_types_timing.png",
     "배포 전 사전 예방(CloudFormation Hooks), API 요청 시점 예방(SCP·RCP 등 조직 정책), 배포 후 탐지(AWS Config 규칙) "
     "통제를 개입 시점과 확인할 근거로 비교한 그림"),
    ("이제 똑같은 정책이 걸린 두 계정에서", "04_scp_blocks_vs_evidence.png",
     "SCP가 거부하는 StopLogging·DeleteTrail·UpdateTrail·PutEventSelectors와 예외 역할, 적용 밖 주체를 왼쪽에, "
     "SCP로 증명되지 않는 S3 GetObject 읽기 기록과 선택자·시험 읽기·도착 기록 세 가지 근거를 오른쪽에 둔 비교도"),
    ("권한을 검토하다 보면 RCP도 만납니다.", "07_scp_rcp_scope.png",
     "운영 OU의 주문·정산 계정을 예로 SCP는 멤버 계정 IAM 주체의 작업을, "
     "RCP는 지원 대상 리소스에 대한 접근을 제한한다는 점을 비교한 그림"),
    ("**주문 계정만 이번 기준을 충족합니다.**", "05_log_flow_account_verdict.png",
     "운영 계정 추적에서 로그 아카이브 계정, 관제(SIEM), 보안 당번으로 이어지는 로그 흐름과 주문·정산 계정의 "
     "가상 점검 기록, 주문 계정 기준 충족과 정산 계정 카드 유지 판정을 정리한 그림"),
    ("Datadog Cloud SIEM은 수집된 CloudTrail 로그에", "09_siem_same_detection.png",
     "CloudTrail에서 로그 아카이브 S3를 거쳐 Datadog Cloud SIEM과 Splunk Add-on for AWS로 가는 수집 경로, 두 도구의 기본 제공 탐지와 "
     "같은 조건을 쓴 Datadog 로그 질의·SPL 예시, 모의 기록 E1로 판정을 맞춰 보는 표"),
    ("3. **엣지 담당자**", "06_first_15_minutes_runbook.png",
     "StopLogging 거부 알림을 받은 보안 당번, 서비스 담당자, 엣지 담당자가 처음 15분에 확인할 항목과 "
     "미승인 시도·승인된 시험일 때의 다음 행동을 정리한 런북"),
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
