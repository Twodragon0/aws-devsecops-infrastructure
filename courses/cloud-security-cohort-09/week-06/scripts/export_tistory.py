"""Export the week-six post for Tistory: body Markdown, body HTML (HTML mode) and a local preview page.

Run from the aws-devsecops-infrastructure repository root:
  python3 courses/cloud-security-cohort-09/week-06/scripts/export_tistory.py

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
    ("온라인 수업은 10시부터 12시까지", "00_week6_overview.png",
     "6주차 한눈에 보기: 컨테이너, Kubernetes, minikube, Pod 다루기, 빌드·배포, 실행·대응 여섯 단계와 "
     "수업이 끝나면 할 수 있는 네 가지를 정리한 개요도"),
    ("| [5주차 계정·로그 기준]", "01_week1_to_6_progression.png",
     "1주차 네트워크 신뢰 경계, 2주차 AWS 아키텍처, 3주차 보안·FinOps 운영표, 4주차 개선 과제, 5주차 계정·로그 기준이 "
     "6주차 Kubernetes 기초와 런타임 실습에서 각각 어떻게 쓰이는지 보여 주는 흐름도"),
    ("가상 머신은 VM마다 자기 커널을", "07_container_vs_vm_image.png",
     "가상 머신(게스트 OS와 커널, 하이퍼바이저)과 컨테이너(호스트 커널 공유, 컨테이너 런타임)를 비교하고, "
     "읽기 전용 층으로 된 이미지가 레지스트리를 거쳐 컨테이너로 실행되는 흐름과 네임스페이스·cgroup을 정리한 그림"),
    ("클러스터는 두 부분입니다.", "08_kubernetes_architecture.png",
     "kubectl이 kube-apiserver에 YAML을 제출하고, etcd·kube-scheduler·kube-controller-manager·cloud-controller-manager로 "
     "이뤄진 컨트롤 플레인과 kubelet·kube-proxy·containerd·Pod로 이뤄진 노드를 보여 주는 Kubernetes 구조도와 minikube 실측 메모"),
    ("지운 `km4g9` 자리에", "09_pod_deployment_labels.png",
     "Deployment가 만든 ReplicaSet이 app=hello-web 레이블로 Pod 수를 맞추는 모습: Pod 삭제 뒤 대체 Pod 생성, "
     "레이블 변경 뒤 분리된 Pod가 남고 새 Pod가 생기는 실측 결과, Pod 단계와 ImagePullBackOff·CrashLoopBackOff 읽는 법"),
    ("빌드 단계의 목표는", "02_build_deploy_run_checklist.png",
     "빌드(작은 베이스 이미지, 비root, digest 고정, 스캔·SBOM·서명), 배포(Pod Security Admission 레이블, enforce, "
     "서명 검증 선택), 실행(Falco·GuardDuty 탐지, 감사 로그·CloudTrail, 격리 런북, 복구) 단계별 통제와 증거를 정리한 점검표"),
    ("이 기준은 내장 Pod Security Admission이", "03_admission_decision_flow.png",
     "Deployment 적용부터 warn·audit 검사, 파드 생성, enforce 판정, 선택적 서명 검증까지의 흐름과 모드별 결과, "
     "orders와 settlement 네임스페이스의 판정 차이를 보여 주는 배포 판정도"),
    ("| CloudTrail (5주차)", "04_runtime_detection_sources.png",
     "Kubernetes API(EKS 감사 로그), 컨테이너 런타임(Falco 시스템 호출, GuardDuty Runtime Monitoring 에이전트), "
     "AWS API(CloudTrail, S3 데이터 이벤트) 세 층에서 각 탐지 출처가 보는 것과 모의 이벤트 E1~E5를 연결한 그림"),
    ("정산 워커 파드에서 `Terminal shell in container` 알림이", "05_detect_isolate_preserve_recover.png",
     "알림 확인, 격리, 증거 보존, 복구, 자격 증명 교체, 재점검 여섯 단계와 NetworkPolicy·VPC CNI 격리의 한계를 정리한 "
     "런타임 탐지·격리·복구 흐름도"),
    ("3. 10–15분, **보안 당번과 서비스 담당자**", "06_first_15_minutes_runbook.png",
     "셸 실행 알림을 받은 보안 당번, 플랫폼 담당자, 보안·서비스 담당이 0–5분, 5–10분, 10–15분에 할 일과 "
     "승인된 디버깅·미승인 알림일 때의 다음 행동을 정리한 런북"),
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
