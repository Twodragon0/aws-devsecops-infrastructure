#!/usr/bin/env python3
"""8주차 실습 대응기: Falco 이벤트 → 라우팅 규칙 → 자동 실행 / 승인 후 실행.

AWS의 GuardDuty → EventBridge 규칙 → Systems Manager Automation(aws:approve)을 노트북 크기로 줄인 것이다.
  respond            Falco 로그의 JSON 이벤트를 읽어 router.json과 비교하고, 자동 등급은 바로 실행,
                     승인 등급은 승인 요청 파일을 만든다(제한 시간 포함). 이미 처리한 이벤트는 건너뛴다.
  approve <id>       승인 요청을 실행한다. 제한 시간이 지났으면 실행하지 않고 끝낸다(onFailure: Abort).
  reject <id>        승인 요청을 거절한다.
  status             티켓, 승인 요청, 라우팅되지 않은 이벤트를 요약한다.

표준 라이브러리만 쓴다. kubectl은 항상 --context로 부르고 현재 컨텍스트를 바꾸지 않는다.
환경 변수: CTX(기본 cs9-week8), OUT(기본 ./.out), APPROVER(기본 $USER), APPROVAL_TIMEOUT(초, router.json 값 덮어쓰기),
          DRY_RUN=1(명령만 출력)
"""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CTX = os.environ.get("CTX", "cs9-week8")
OUT = Path(os.environ.get("OUT", HERE / ".out"))
DRY = os.environ.get("DRY_RUN") == "1"
ROUTER = json.loads((HERE / "router.json").read_text(encoding="utf-8"))


def kubectl(*args: str, check: bool = False, capture: bool = True) -> str:
    cmd = ["kubectl", "--context", CTX, *args]
    print("$ " + " ".join(shlex.quote(a) for a in cmd), flush=True)
    if DRY:
        return ""
    r = subprocess.run(cmd, capture_output=capture, text=True)
    if check and r.returncode != 0:
        sys.exit(f"kubectl 실패: {r.stderr.strip()}")
    return r.stdout if capture else ""


def field(event: dict, path: str):
    """'output_fields.k8s.ns.name'처럼 첫 점까지만 중첩으로 보고 나머지는 Falco 필드 이름으로 본다."""
    if path.startswith("output_fields."):
        return event.get("output_fields", {}).get(path[len("output_fields."):])
    return event.get(path)


def route_for(event: dict):
    for route in ROUTER["routes"]:
        if all(field(event, k) in v for k, v in route["match"].items()):
            return route
    return None


def event_id(event: dict) -> str:
    raw = json.dumps([event.get("time"), event.get("rule"), event.get("output_fields", {}).get("k8s.pod.name"),
                      event.get("output_fields", {}).get("proc.cmdline")], ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:10]


def append(name: str, record: dict) -> None:
    if DRY:
        return
    with (OUT / name).open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def falco_events() -> list[dict]:
    logs = kubectl("-n", "falco", "logs", "-l", "app.kubernetes.io/name=falco", "-c", "falco",
                   "--since=30m", "--tail=-1")
    events = []
    for line in logs.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return events


# ---------- 자동 등급 동작: 서비스 영향 없음, 증거를 늘리기만 한다 ----------
def collect_evidence(eid: str, ns: str, pod: str, event: dict) -> None:
    d = OUT / "evidence" / eid
    if not DRY:
        d.mkdir(parents=True, exist_ok=True)
        (d / "event.json").write_text(json.dumps(event, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, args in (("pod.yaml", ("-n", ns, "get", "pod", pod, "-o", "yaml")),
                       ("describe.txt", ("-n", ns, "describe", "pod", pod)),
                       ("logs.txt", ("-n", ns, "logs", pod, "--all-containers"))):
        text = kubectl(*args)
        if not DRY:
            (d / name).write_text(text, encoding="utf-8")
    print(f"  증거 보존: {d.relative_to(HERE) if d.is_relative_to(HERE) else d} (event.json, pod.yaml, describe.txt, logs.txt)")


def annotate(eid: str, ns: str, pod: str, event: dict) -> None:
    kubectl("-n", ns, "annotate", "pod", pod, f"ir.cs9/finding={eid}", "--overwrite")


def ticket(eid: str, ns: str, pod: str, event: dict, tier: str = "auto") -> None:
    append("tickets.jsonl", {"id": eid, "time": event.get("time"), "rule": event.get("rule"),
                             "priority": event.get("priority"), "namespace": ns, "pod": pod, "tier": tier})
    print(f"  티켓: {eid} {event.get('rule')} {ns}/{pod}")


AUTO = {"collect-evidence": collect_evidence, "annotate": annotate, "ticket": ticket}


# ---------- 승인 등급 동작: 서비스 영향 있음, 되돌릴 수 있음 ----------
def quarantine_pod(ns: str, pod: str) -> None:
    # 6주차 순서: 조사 레이블로 차단 정책에 걸고, 셀렉터 레이블을 바꿔 ReplicaSet에서 떼어 낸다(파드와 증거는 남는다).
    kubectl("-n", ns, "label", "pod", pod, "quarantine=true", "--overwrite", check=True)
    kubectl("-n", ns, "label", "pod", pod, "app=settlement-worker-quarantined", "--overwrite", check=True)


APPROVE = {"quarantine-pod": quarantine_pod}


def cmd_respond() -> None:
    if not DRY:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "approvals").mkdir(exist_ok=True)
    seen_file = OUT / "seen.txt"
    seen = set(seen_file.read_text().split()) if seen_file.exists() else set()
    events = falco_events()
    print(f"Falco JSON 이벤트 {len(events)}건 (최근 30분)")
    new = 0
    for ev in events:
        eid = event_id(ev)
        if eid in seen:
            continue
        seen.add(eid)
        new += 1
        of = ev.get("output_fields", {})
        ns, pod = of.get("k8s.ns.name"), of.get("k8s.pod.name")
        route = route_for(ev)
        print(f"\n[{eid}] {ev.get('priority')} {ev.get('rule')} ns={ns} pod={pod} cmd={of.get('proc.cmdline')}")
        if route is None:
            append("unrouted.jsonl", {"id": eid, "time": ev.get("time"), "rule": ev.get("rule"),
                                      "priority": ev.get("priority"), "namespace": ns, "pod": pod})
            print("  라우팅 규칙과 맞지 않음 → unrouted.jsonl에 기록만 (설계서의 빈칸 후보)")
            continue
        print(f"  규칙 {route['name']}: 자동 {route['auto']} / 승인 필요 {route['approve']}")
        for action in route["auto"]:
            AUTO[action](eid, ns, pod, ev)
        if route["approve"]:
            reqs = [json.loads(p.read_text()) for p in (OUT / "approvals").glob("*.json")]
            pending = [r["id"] for r in reqs if r.get("pod") == pod and r["status"] == "pending"]
            if pending:
                print(f"  같은 파드의 승인 요청 {pending[0]}가 이미 대기 중 → 새 요청을 만들지 않음")
                continue
            timeout = int(os.environ.get("APPROVAL_TIMEOUT", route["timeout_seconds"]))
            req = {"id": eid, "namespace": ns, "pod": pod, "actions": route["approve"], "approvers": route["approvers"],
                   "requested_at": time.time(), "deadline": time.time() + timeout, "timeout_seconds": timeout,
                   "status": "pending", "evidence": f"evidence/{eid}"}
            if not DRY:
                (OUT / "approvals" / f"{eid}.json").write_text(json.dumps(req, ensure_ascii=False, indent=2))
            print(f"  승인 요청 {eid}: {route['approve']} → {ns}/{pod}, 제한 {timeout}초, 승인자 {route['approvers']}")
            print(f"  → 사람이 원본 증거를 확인한 뒤: ./run-lab.sh approve {eid}  (거절: ./run-lab.sh reject {eid})")
    if not DRY:
        seen_file.write_text("\n".join(sorted(seen)))
    print(f"\n새 이벤트 {new}건 처리")


def load_request(eid: str) -> tuple[Path, dict]:
    p = OUT / "approvals" / f"{eid}.json"
    if not p.exists():
        sys.exit(f"승인 요청 {eid}가 없다. ./run-lab.sh status로 확인")
    return p, json.loads(p.read_text())


def cmd_approve(eid: str) -> int:
    if DRY:
        print(f"(dry-run) .out/approvals/{eid}.json의 제한 시간을 확인하고, 시간 안이면 격리를 실행한다:")
        quarantine_pod("<namespace>", "<pod>")
        return 0
    p, req = load_request(eid)
    if req["status"] != "pending":
        print(f"승인 요청 {eid}는 이미 {req['status']}")
        return 1
    now = time.time()
    who = os.environ.get("APPROVER") or os.environ.get("USER", "unknown")
    if now > req["deadline"]:
        req.update(status="expired", closed_at=now, closed_by=who)
        p.write_text(json.dumps(req, ensure_ascii=False, indent=2))
        late = int(now - req["deadline"])
        print(f"제한 시간({req['timeout_seconds']}초)을 {late}초 넘겼다 → 실행하지 않고 끝냄(Abort). 대리 승인자 호출로 올린다.")
        append("tickets.jsonl", {"id": eid, "tier": "escalation", "reason": "approval timeout", "pod": req["pod"]})
        return 1
    print(f"승인자 {who}, 요청 후 {int(now - req['requested_at'])}초, 동작 {req['actions']}")
    for action in req["actions"]:
        APPROVE[action](req["namespace"], req["pod"])
    req.update(status="approved", closed_at=now, closed_by=who)
    if not DRY:
        p.write_text(json.dumps(req, ensure_ascii=False, indent=2))
    return 0


def cmd_reject(eid: str) -> int:
    if DRY:
        print(f"(dry-run) .out/approvals/{eid}.json을 rejected로 바꾼다")
        return 0
    p, req = load_request(eid)
    req.update(status="rejected", closed_at=time.time(),
               closed_by=os.environ.get("APPROVER") or os.environ.get("USER", "unknown"))
    p.write_text(json.dumps(req, ensure_ascii=False, indent=2))
    print(f"승인 요청 {eid} 거절. 사유는 티켓에 남긴다.")
    return 0


def cmd_status() -> None:
    def lines(name):
        f = OUT / name
        return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
    print("티켓:")
    for t in lines("tickets.jsonl"):
        print(f"  {t.get('id')} {t.get('tier')} {t.get('rule', t.get('reason'))} {t.get('namespace', '')}/{t.get('pod')}")
    print("승인 요청:")
    for p in sorted((OUT / "approvals").glob("*.json")) if (OUT / "approvals").exists() else []:
        r = json.loads(p.read_text())
        print(f"  {r['id']} {r['status']} {r['actions']} {r['namespace']}/{r['pod']} (제한 {r['timeout_seconds']}초, 처리 {r.get('closed_by', '-')})")
    print("라우팅되지 않은 이벤트:")
    for u in lines("unrouted.jsonl"):
        print(f"  {u['id']} {u['priority']} {u['rule']} {u['namespace']}/{u['pod']}")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "respond":
        cmd_respond()
        return 0
    if cmd in ("approve", "reject") and len(argv) == 2:
        return cmd_approve(argv[1]) if cmd == "approve" else cmd_reject(argv[1])
    if cmd == "status":
        cmd_status()
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
