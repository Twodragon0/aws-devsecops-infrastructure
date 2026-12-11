"""Turn a Prowler KISA ISMS-P compliance CSV into a requirement summary and remediation task candidates.

Read-only helper for the week-four lab. It reads the CSV written by
`prowler aws --compliance kisa_isms_p_2023_korean_aws` (and, optionally, the main
findings CSV for severity) and writes Markdown/CSV worksheets. It never calls AWS.

Usage:
  python3 prowler_ismsp_to_tasks.py COMPLIANCE_CSV [--findings-csv FINDINGS_CSV] [--out-dir DIR] [--top N]
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path


REQUIRED_COLUMNS = {
    "REQUIREMENTS_ID", "REQUIREMENTS_NAME", "REQUIREMENTS_ATTRIBUTES_DOMAIN",
    "STATUS", "STATUSEXTENDED", "CHECKID", "RESOURCEID", "MUTED", "ACCOUNTID", "REGION",
}
SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "informational": 4}
TASK_COLUMNS = [
    "과제ID", "CheckId", "점검 제목", "심각도", "관련 ISMS-P 항목", "영향 자원 수", "대표 자원",
    "계정", "리전", "Prowler 설명(예시)", "영향도(1-3)", "가능성(1-3)", "위험도",
    "처리 방식(조치/수용/이전/회피)", "담당자", "기한", "재점검 기준", "증적 위치",
]


@dataclass
class Requirement:
    rid: str
    name: str
    domain: str
    status: Counter = field(default_factory=Counter)
    muted: int = 0

    @property
    def verdict(self) -> str:
        if self.status["FAIL"]:
            return "개선 과제 후보 (자동 FAIL)"
        if self.status["PASS"]:
            return "관리적 증적 별도 확인 (자동 PASS)"
        if self.status["MANUAL"]:
            return "수동 증적 필요 (자동 검사 없음)"
        if self.muted:
            return "승인 근거 확인 (예외만 존재)"
        return "점검 범위 확인 (결과 없음)"


@dataclass
class Task:
    check_id: str
    requirements: set[str] = field(default_factory=set)
    resources: set[str] = field(default_factory=set)
    accounts: set[str] = field(default_factory=set)
    regions: set[str] = field(default_factory=set)
    example: str = ""
    title: str = ""
    severity: str = ""


def requirement_key(rid: str) -> list:
    return [int(part) if part.isdigit() else part for part in rid.split(".")]


def is_true(value: str) -> bool:
    return str(value).strip().lower() == "true"


def safe_cell(value: str) -> str:
    """Neutralise spreadsheet formulas in resource names before writing a worksheet."""
    text = str(value)
    if text.startswith(("\t", "\r")) or text.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"{path}: 필요한 컬럼이 없습니다 {sorted(missing)}. Prowler 출력 CSV(구분자 ';')인지 확인하세요.")
        return list(reader)


def load_severity(path: Path | None) -> dict[str, tuple[str, str]]:
    """Map CHECK_ID to (most severe SEVERITY, CHECK_TITLE) from the main Prowler findings CSV."""
    if path is None:
        return {}
    result: dict[str, tuple[str, str]] = {}
    for row in read_csv(path, {"CHECK_ID", "SEVERITY", "CHECK_TITLE"}):
        check, severity = row["CHECK_ID"], row["SEVERITY"].strip().lower()
        current = result.get(check)
        if current is None or SEVERITY_RANK.get(severity, 9) < SEVERITY_RANK.get(current[0], 9):
            result[check] = (severity, row["CHECK_TITLE"])
    return result


def summarise(rows: list[dict[str, str]], severity: dict[str, tuple[str, str]]):
    requirements: dict[str, Requirement] = {}
    tasks: dict[str, Task] = {}
    for row in rows:
        rid = row["REQUIREMENTS_ID"].strip()
        req = requirements.setdefault(rid, Requirement(rid, row["REQUIREMENTS_NAME"].strip(), row["REQUIREMENTS_ATTRIBUTES_DOMAIN"].strip()))
        if is_true(row["MUTED"]):
            req.muted += 1
            continue
        status = row["STATUS"].strip().upper()
        req.status[status] += 1
        if status != "FAIL":
            continue
        task = tasks.setdefault(row["CHECKID"], Task(row["CHECKID"]))
        task.requirements.add(rid)
        task.resources.add(row["RESOURCEID"])
        task.accounts.add(row["ACCOUNTID"])
        task.regions.add(row["REGION"])
        task.example = task.example or row["STATUSEXTENDED"]
    for task in tasks.values():
        task.severity, task.title = severity.get(task.check_id, ("", ""))
    ordered = sorted(tasks.values(), key=lambda t: (SEVERITY_RANK.get(t.severity, 5), -len(t.resources), t.check_id))
    return dict(sorted(requirements.items(), key=lambda item: requirement_key(item[0]))), ordered


def task_rows(tasks: list[Task]) -> list[dict[str, str]]:
    rows = []
    for number, task in enumerate(tasks, 1):
        sample = sorted(task.resources)
        rows.append({
            "과제ID": f"W4-{number:03d}",
            "CheckId": task.check_id,
            "점검 제목": task.title,
            "심각도": task.severity or "미확인",
            "관련 ISMS-P 항목": ", ".join(sorted(task.requirements, key=requirement_key)),
            "영향 자원 수": str(len(task.resources)),
            "대표 자원": safe_cell(sample[0]) + (f" 외 {len(sample) - 1}건" if len(sample) > 1 else ""),
            "계정": ", ".join(sorted(task.accounts)),
            "리전": ", ".join(sorted(task.regions)),
            "Prowler 설명(예시)": safe_cell(task.example),
            **{column: "" for column in TASK_COLUMNS[10:]},
        })
    return rows


def write_outputs(out_dir: Path, requirements: dict[str, Requirement], tasks: list[Task], top: int, source: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "improvement_tasks.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=TASK_COLUMNS)
        writer.writeheader()
        writer.writerows(task_rows(tasks))

    verdicts = Counter(req.verdict for req in requirements.values())
    domains = defaultdict(Counter)
    for req in requirements.values():
        domains[req.domain][req.verdict] += 1
    lines = [
        "# Prowler ISMS-P 결과 요약 (개선 과제 후보)",
        "",
        f"- 원본: `{source.name}`",
        f"- 인증기준 항목 수: {len(requirements)}",
        *(f"- {verdict}: {count}" for verdict, count in sorted(verdicts.items())),
        f"- 개선 과제 후보(FAIL 검사 단위): {len(tasks)}",
        "",
        "> PASS는 해당 자동 검사의 통과 결과입니다. 인증기준 전체의 충족을 뜻하지 않습니다.",
        "",
        "## 영역별 판정",
        "",
        "| 영역 | " + " | ".join(sorted(verdicts)) + " |",
        "| :--- | " + " | ".join("---:" for _ in verdicts) + " |",
    ]
    for domain in sorted(domains):
        lines.append(f"| {domain} | " + " | ".join(str(domains[domain][v]) for v in sorted(verdicts)) + " |")
    lines += ["", f"## 개선 과제 후보 상위 {min(top, len(tasks))}건", "",
              "| 과제ID | CheckId | 심각도 | 관련 항목 | 자원 수 |", "| :--- | :--- | :--- | :--- | ---: |"]
    for row in task_rows(tasks)[:top]:
        lines.append(f"| {row['과제ID']} | `{row['CheckId']}` | {row['심각도']} | {row['관련 ISMS-P 항목']} | {row['영향 자원 수']} |")
    lines += ["", "## 인증기준별 상태", "", "| 항목 | 이름 | FAIL | PASS | MANUAL | 예외 | 판정 |",
              "| :--- | :--- | ---: | ---: | ---: | ---: | :--- |"]
    for req in requirements.values():
        lines.append(f"| {req.rid} | {req.name} | {req.status['FAIL']} | {req.status['PASS']} | {req.status['MANUAL']} | {req.muted} | {req.verdict} |")
    (out_dir / "ismsp_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prowler KISA ISMS-P CSV를 개선 과제 후보표로 변환합니다 (AWS 호출 없음).")
    parser.add_argument("compliance_csv", type=Path)
    parser.add_argument("--findings-csv", type=Path, help="심각도·점검 제목을 붙일 Prowler 기본 CSV (선택)")
    parser.add_argument("--out-dir", type=Path, default=Path("week4-ismsp-output"))
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args(argv)

    rows = read_csv(args.compliance_csv, REQUIRED_COLUMNS)
    requirements, tasks = summarise(rows, load_severity(args.findings_csv))
    write_outputs(args.out_dir, requirements, tasks, args.top, args.compliance_csv)
    manual = sum(1 for req in requirements.values() if req.verdict.startswith("수동 증적 필요"))
    print(f"인증기준 {len(requirements)}개 | 수동 증적 필요 {manual}개 | 개선 과제 후보 {len(tasks)}건 -> {args.out_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
