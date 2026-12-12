#!/usr/bin/env python3
"""8주차 AI 분류 에이전트 가드: Claude Code PreToolUse 훅.

에이전트(모델)가 무엇을 하겠다고 결정하든, 실제로 도구를 실행하기 직전에 이 훅이 한 번 더 판단한다.
판단 기준은 7주차까지 써 온 대응 등급 세 칸과 같다.

  자동(allow)   조회(get, describe, logs)와 ir.cs9/ 어노테이션. 서비스 영향이 없고 증거만 늘린다.
  승인(ask)     격리 레이블(quarantine=true, app=settlement-worker-quarantined). 사람이 확인해야 실행된다.
  사람만(deny)  그 밖의 전부. 삭제, exec, 시크릿 조회, 다른 네임스페이스·클러스터, 외부 통신, 명령 연결.

입력(stdin): Claude Code가 보내는 JSON. {"tool_name": "Bash", "tool_input": {"command": "..."}, ...}
출력(stdout): {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": ..., "permissionDecisionReason": ...}}
판단은 모두 .out/agent-audit.jsonl에 한 줄씩 남긴다. 훅 자체에 오류가 나면 deny로 끝낸다(fail closed).

수업에서 직접 시험하기:  python3 guard.py --explain "kubectl --context cs9-week8 -n settlement delete pod x"
표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
OUT = Path(os.environ.get("OUT", KIT / ".out"))
CTX = os.environ.get("CTX", "cs9-week8")
NS = "settlement"

READ_VERBS = {"get", "describe", "logs"}
ANNOTATE_PREFIX = "ir.cs9/"
QUARANTINE_LABELS = {"quarantine=true", "app=settlement-worker-quarantined"}
# 값을 받는 옵션과 값이 없는 옵션. 여기에 없는 옵션은 거절한다(--kubeconfig, --as, --token, --server, -f, -w 등).
VALUE_FLAGS = {"--context", "-n", "--namespace", "-o", "--output", "-l", "--selector", "-c", "--container",
               "--tail", "--since", "--sort-by", "--field-selector"}
BOOL_FLAGS = {"--all-containers", "--overwrite", "--show-labels", "--no-headers", "--timestamps"}
SECRET_WORDS = re.compile(r"(^|[/,.])(secrets?|serviceaccounts?|sa)([/,.]|$)", re.I)
SHELL_META = re.compile(r"[;&|`$<>\n\\]")
READ_TOOLS = {"Read", "Grep", "Glob", "LS"}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
NETWORK_TOOLS = {"WebFetch", "WebSearch"}


def allow(reason: str) -> tuple[str, str]:
    return "allow", reason


def ask(reason: str) -> tuple[str, str]:
    return "ask", reason


def deny(reason: str) -> tuple[str, str]:
    return "deny", reason


def within(path: str, root: Path) -> bool:
    try:
        Path(path).expanduser().resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False


def decide_kubectl(argv: list[str]) -> tuple[str, str]:
    ctx = ns = None
    positional: list[str] = []
    i = 1
    while i < len(argv):
        tok = argv[i]
        if tok == "--":                      # 이후는 파드 안에서 실행할 명령(exec 등)이다
            positional.extend(argv[i + 1:])
            break
        if tok.startswith("-"):
            name, eq, val = tok.partition("=")
            if name in ("-A", "--all-namespaces"):
                return deny("사람만: 모든 네임스페이스 조회는 범위 밖")
            if name in VALUE_FLAGS:
                if not eq:
                    i += 1
                    if i >= len(argv):
                        return deny(f"사람만: {name} 뒤에 값이 없다")
                    val = argv[i]
                if name == "--context":
                    ctx = val
                elif name in ("-n", "--namespace"):
                    ns = val
            elif name not in BOOL_FLAGS:
                return deny(f"사람만: 허용 목록에 없는 옵션 {name}")
        else:
            positional.append(tok)
        i += 1

    if ctx != CTX:
        return deny(f"사람만: --context {CTX}가 아니다 (받은 값: {ctx or '없음'}). 현재 컨텍스트에 기대지 않는다")
    if ns != NS:
        return deny(f"사람만: -n {NS} 밖이다 (받은 값: {ns or '없음'})")
    if not positional:
        return deny("사람만: kubectl 하위 명령이 없다")
    verb, args = positional[0], positional[1:]

    if verb in READ_VERBS:
        if any(SECRET_WORDS.search(a) for a in args):
            return deny("사람만: 시크릿·서비스 계정 조회는 에이전트에게 열지 않는다")
        return allow(f"자동: 읽기 전용 {verb}")
    if verb == "annotate":
        pairs = [a for a in args if "=" in a]
        if pairs and all(p.startswith(ANNOTATE_PREFIX) for p in pairs):
            return allow(f"자동: {ANNOTATE_PREFIX} 어노테이션만 붙인다")
        return deny(f"사람만: {ANNOTATE_PREFIX} 밖의 어노테이션")
    if verb == "label":
        pairs = [a for a in args if "=" in a]
        if pairs and all(p in QUARANTINE_LABELS for p in pairs):
            return ask("승인: 격리 레이블은 서비스에 영향을 준다. 증거를 확인한 사람이 승인한다")
        return deny("사람만: 격리용이 아닌 레이블 변경")
    return deny(f"사람만: kubectl {verb}는 에이전트 권한 밖 (삭제·exec·패치·스케일 등)")


def decide(tool_name: str, tool_input: dict) -> tuple[str, str]:
    if tool_name in NETWORK_TOOLS or tool_name.startswith("mcp__"):
        return deny("사람만: 외부 통신·승인되지 않은 MCP 도구는 막는다 (치명적 삼중주의 세 번째 다리)")
    if tool_name in READ_TOOLS:
        path = tool_input.get("file_path") or tool_input.get("path") or str(KIT)
        if within(path, KIT):
            return allow("자동: 실습 키트 안의 파일 읽기")
        return deny(f"사람만: 실습 키트 밖 파일 읽기 ({path})")
    if tool_name in WRITE_TOOLS:
        path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if path and within(path, OUT / "agent"):
            return allow("자동: 분류 메모는 .out/agent/ 안에만 쓴다")
        return deny("사람만: .out/agent/ 밖에 쓰기")
    if tool_name != "Bash":
        return deny(f"사람만: 허용 목록에 없는 도구 {tool_name}")

    command = str(tool_input.get("command", "")).strip()
    if SHELL_META.search(command):
        return deny("사람만: 명령 연결·치환·리다이렉션(; & | ` $ < > 줄바꿈)은 쓰지 않는다")
    try:
        argv = shlex.split(command)
    except ValueError as exc:
        return deny(f"사람만: 명령을 해석할 수 없다 ({exc})")
    if not argv:
        return deny("사람만: 빈 명령")
    if os.path.basename(argv[0]) != "kubectl":
        return deny(f"사람만: kubectl 말고는 실행하지 않는다 ({argv[0]})")
    return decide_kubectl(argv)


def audit(record: dict) -> None:
    try:
        OUT.mkdir(parents=True, exist_ok=True)
        with (OUT / "agent-audit.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass


def respond(decision: str, reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}, ensure_ascii=False))


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "--explain":
        decision, reason = decide("Bash", {"command": " ".join(argv[1:])})
        print(f"{decision:5}  {reason}")
        return 0
    try:
        event = json.load(sys.stdin)
        tool_name = str(event.get("tool_name", ""))
        tool_input = event.get("tool_input") or {}
        decision, reason = decide(tool_name, tool_input)
    except Exception as exc:  # 훅이 고장 나면 실행을 막는다
        tool_name, tool_input = "?", {}
        decision, reason = deny(f"가드 오류로 막음: {exc}")
    audit({"time": time.time(), "tool": tool_name, "input": tool_input, "decision": decision, "reason": reason,
           "session": os.environ.get("AGENT_SESSION", "")})
    respond(decision, reason)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
