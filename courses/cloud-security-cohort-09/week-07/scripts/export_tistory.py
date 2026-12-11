"""Export the week-seven post for Tistory: body Markdown, body HTML (HTML mode) and a local preview page.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-07/scripts/export_tistory.py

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
    ("온라인 수업은 10시부터 12시까지", "00_week7_overview.png",
     "7주차 한눈에 보기: CI/CD, 공급망, GitHub Actions 읽기, 로컬 실습, 서명과 검증, 자격 증명과 예외 여섯 단계와 "
     "수업이 끝나면 할 수 있는 네 가지"),
    ("| [6주차 컨테이너·Kubernetes 런타임 보안]", "01_week1_to_7_progression.png",
     "1주차 네트워크 신뢰 경계부터 6주차 컨테이너 런타임 보안까지의 자료가 7주차 DevSecOps 파이프라인·공급망 무결성 실습에서 "
     "각각 어떻게 쓰이는지 보여 주는 흐름도"),
    ("과제에서 쓴 DevOps 8단계", "07_devops_8_stages_gates.png",
     "한눈에 보는 DevSecOps 지도: 계획부터 모니터링까지 8단계 색 띠, 단계별 보안 질문과 도구, 멈춤 조건, 그리고 개발 환경·"
     "GitHub Actions의 build·deploy 작업·레지스트리·EKS로 이어지는 환경 지도와 과제의 Trivy·PSA·Falco 위치"),
    ("보안 관점에서 기억할 것은 하나입니다.", "08_github_actions_anatomy.png",
     "GitHub Actions 워크플로 파일의 이벤트, 권한, 작업, 단계가 실행될 때 이벤트 하나, 러너 한 대씩의 build·deploy 작업, "
     "같은 작업 안의 단계가 공유하는 토큰과 자격 증명으로 이어지는 구조"),
    ("이것이 `W6-001`의 `bbbb…`입니다.", "09_local_lab_sequence.png",
     "로컬 실습 시퀀스 다이어그램: 빌드, Trivy 게이트의 중단과 통과, 레지스트리 digest, SBOM 저장, digest 배포, "
     "파이프라인 밖의 같은 태그 푸시, 태그 배포로 승인되지 않은 digest가 실행되는 과정"),
    ("빌드 단계에서 보는 것은 소스 코드의", "02_pipeline_stage_gates.png",
     "PR·리뷰, 빌드, 검사, 서명·증명, 승인, 배포 전 검증, 배포, 클러스터 입구 여덟 단계와 각 단계에서 배포를 멈추는 조건을 "
     "정리한 파이프라인 게이트 지도"),
    ("둘째는 **클러스터 입구**입니다.", "03_sign_attest_verify_sequence.png",
     "keyless 서명 시퀀스 다이어그램: build 작업이 Fulcio 인증서로 서명하고 출처 증명을 저장한 뒤, deploy 작업의 cosign verify·"
     "gh attestation verify와 클러스터 입구의 policy-controller가 신원과 출처 증명을 확인하는 과정"),
    ("검사와 서명을 갖춰도", "04_pipeline_credential_hardening.png",
     "가상 저장소 settlement-worker의 장기 액세스 키, 토큰 권한, 태그 참조 액션, 바로 배포, force push 허용 상태를 OIDC 역할, "
     "최소 권한, SHA 고정, 보호된 환경, 규칙 집합으로 바꾸는 목표와 OIDC 신뢰 사슬"),
    ("**AWS 접근은 OIDC로 받습니다.**", "10_oidc_to_aws_sequence.png",
     "OIDC 시퀀스 다이어그램: deploy 작업이 GitHub ID 토큰을 받아 STS에 제출하고, 신뢰 정책의 aud·sub 조건이 맞을 때 임시 "
     "자격 증명을 받아 배포하며, 그 기록이 CloudTrail에 남는 과정"),
    ("정상 흐름 하나만 보면 “잘 된다”까지만", "11_aws_ecr_oidc_scenarios.png",
     "실제 AWS 실측 시나리오: GitHub OIDC로 build 역할을 맡아 ECR에 푸시하고 Inspector 게이트, cosign 서명, 출처 증명, prod 승인, "
     "배포 전 검증을 거치는 정상 흐름과, prod 환경 없는 배포 역할, 같은 태그 재푸시, 배포 역할의 푸시, 취약 이미지, 예전 형식 sub "
     "다섯 가지가 각각 기대한 오류로 막힌 결과"),
    ("중단 조건만 있고 그다음 절차가 없으면", "05_failstop_exception_rollback.png",
     "검사기 오류, 예외 불가 항목, 임계값 초과, 유효한 예외 기록을 차례로 묻는 중단·예외 판정 흐름과 확인된 정상 digest의 "
     "세 조건, 같은 게이트를 거치는 롤백 기준"),
    ("3. 10–15분, **서비스 담당자와 보안 당번**", "06_dependency_compromise_15min_runbook.png",
     "의존성 악성 버전 공지를 받은 보안 당번, 플랫폼 담당자, 서비스 담당·보안 당번이 0–5분, 5–10분, 10–15분에 할 일과 "
     "롤백·자격 증명 교체 등 15분 뒤 조치를 정리한 런북"),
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
