#!/usr/bin/env bash
# 수업용 Falco 규칙 "Shell In Settlement Worker"(shell-in-settlement-rule.yaml, values.yaml에 같은 내용)가 탐지할 것만 탐지하는지 T1~T5로 확인한다.
# 설치는 ../run-lab.sh lab-falco가 helm으로 한다(values.yaml). 이 스크립트는 시험만 한다.
# lab-psa가 만든 네임스페이스와 psa-baseline의 nginx-restricted 파드를 쓰고, settlement의 nginx-restricted 파드는
# Falco가 뜬 뒤에 새로 만든다(psa/10-nginx-restricted.yaml).
#
#   ./falco/run-falco-test.sh               # 실행 (현재 kubectl 컨텍스트는 바꾸지 않는다)
#   DRY_RUN=1 ./falco/run-falco-test.sh     # 명령만 출력
#
# 환경 변수: CTX(기본 cs9-week6), DRY_RUN(1이면 출력만), FALCO_NS(기본 falco)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB="$(dirname "$HERE")"
CTX="${CTX:-cs9-week6}"
DRY_RUN="${DRY_RUN:-0}"
FALCO_NS="${FALCO_NS:-falco}"
RULE_FILE="/etc/falco/rules.d/course-week6.yaml"
PASS=0
FAIL=0
cd "$LAB" || exit 1   # 출력하는 경로는 실습 폴더 기준이다

show() {
  local a out=""
  for a in "$@"; do
    case "$a" in
      '|') out="$out |" ;;   # 파이프는 그대로 보여 준다
      *\$\(*) out="$out $a" ;;   # 명령 치환은 복사했을 때 펼쳐지도록 그대로
      ''|*[!A-Za-z0-9_./:=@,+%-]*) out="$out '$a'" ;;
      *) out="$out $a" ;;
    esac
  done
  printf '$%s\n' "$out"
}
run() { show "$@"; [ "$DRY_RUN" = 1 ] && return 0; "$@"; }
k() { kubectl --context "$CTX" "$@"; }
result() { # result 설명 PASS|FAIL 세부
  if [ "$2" = PASS ]; then PASS=$((PASS + 1)); else FAIL=$((FAIL + 1)); fi
  printf '[%s] %s (%s)\n' "$2" "$1" "$3"
}
falco_logs() { k -n "$FALCO_NS" logs ds/falco -c falco --since=40s 2>/dev/null; }

# check 설명 기대(1=탐지, 0=미탐지) 패턴: 알림이 로그로 나올 시간을 5초 준 뒤 최근 40초 로그에서 센다.
check() {
  if [ "$DRY_RUN" = 1 ]; then printf '[DRY] %s (기대: %s)\n' "$1" "$([ "$2" = 1 ] && echo 탐지 || echo 미탐지)"; return 0; fi
  local n r
  sleep 5
  n="$(falco_logs | grep -c "$3")"
  if { [ "$2" = 1 ] && [ "$n" -gt 0 ]; } || { [ "$2" = 0 ] && [ "$n" -eq 0 ]; }; then r=PASS; else r=FAIL; fi
  result "$1" "$r" "기대=$([ "$2" = 1 ] && echo 탐지 || echo 미탐지), 최근 40초 탐지 ${n}건"
}

printf '== Falco 탐지 시험 (context=%s)\n' "$CTX"

echo
echo "== 0. 준비 상태: DaemonSet, 규칙 문법, rule_matching"
run kubectl --context "$CTX" -n "$FALCO_NS" rollout status ds/falco --timeout=180s
show kubectl --context "$CTX" -n "$FALCO_NS" exec ds/falco -c falco -- falco -c /etc/falco/falco.yaml -V /etc/falco/falco_rules.yaml -V "$RULE_FILE"
if [ "$DRY_RUN" = 0 ]; then
  validate="$(k -n "$FALCO_NS" exec ds/falco -c falco -- falco -c /etc/falco/falco.yaml -V /etc/falco/falco_rules.yaml -V "$RULE_FILE" 2>&1)"
  printf '%s\n' "$validate" | grep -E ': (Ok|Invalid)|rror' | sed 's/^/  /'
  if printf '%s\n' "$validate" | grep -q "$RULE_FILE: Ok"; then
    result "커스텀 규칙이 기본 규칙과 함께 검증 통과" PASS "$RULE_FILE: Ok"
  else
    result "커스텀 규칙이 기본 규칙과 함께 검증 통과" FAIL "falco -V 출력 확인"
  fi
  matching="$(k -n "$FALCO_NS" get cm falco -o jsonpath='{.data.falco\.yaml}' 2>/dev/null | awk '/^rule_matching:/{print $2}')"
  if [ "$matching" = all ]; then result "falco.yaml rule_matching" PASS "all"
  else result "falco.yaml rule_matching" FAIL "${matching:-없음}: first면 T5가 실패한다"; fi
fi

SP="nginx-restricted"   # settlement의 시험 대상 (restricted 준수 파드)
BP="nginx-restricted"   # psa-baseline의 같은 파드 (대조군)
if [ "$DRY_RUN" = 0 ] && ! k -n psa-baseline get pod "$BP" >/dev/null 2>&1; then
  echo "ERROR: psa-baseline/nginx-restricted가 없다. ./run-lab.sh lab-psa를 먼저 실행한다" >&2
  exit 1
fi

echo
echo "== 시험 대상 파드를 Falco가 뜬 뒤에 새로 만든다"
echo "    # 실측: Falco보다 먼저 시작한 컨테이너에서는 같은 대화형 셸에도 기본 규칙(proc.tty != 0 조건)이 자주 빠졌다"
run kubectl --context "$CTX" -n settlement delete pod "$SP" --ignore-not-found --wait=true --timeout=90s
run kubectl --context "$CTX" -n settlement apply -f psa/10-nginx-restricted.yaml
run kubectl --context "$CTX" -n settlement wait --for=condition=Ready "pod/$SP" --timeout=120s

echo
echo "== T1 settlement 파드에서 sh 실행 → 탐지"
run kubectl --context "$CTX" -n settlement exec "$SP" -- sh -c id
check "T1 settlement 파드의 sh" 1 "shell in settlement container.*proc=sh"

echo
echo "== T2 다른 네임스페이스(psa-baseline)에서 sh 실행 → 미탐지"
run kubectl --context "$CTX" -n psa-baseline exec "$BP" -- sh -c id
check "T2 psa-baseline 파드의 sh" 0 "shell in settlement container.*ns=psa-baseline"

echo
echo "== T3 settlement 파드에서 셸이 아닌 명령(nginx -v) → 미탐지"
run kubectl --context "$CTX" -n settlement exec "$SP" -- nginx -v
check "T3 settlement 파드의 nginx -v" 0 "shell in settlement container.*proc=nginx"

echo
echo "== T4·T5 터미널이 붙은 대화형 셸 → 기본 규칙과 커스텀 규칙이 함께 발화 (rule_matching: all)"
show kubectl --context "$CTX" -n settlement exec -it "$SP" -- sh -c 'tty; sleep 1'
# 스크립트에는 터미널이 없을 수 있어 python3 pty로 가짜 터미널을 붙여 -it를 재현한다.
tty_exec() {
  python3 - "$CTX" "$SP" >/dev/null 2>&1 <<'PY'
import os, pty, sys
pid, fd = pty.fork()
if pid == 0:
    os.execvp("kubectl", ["kubectl", "--context", sys.argv[1], "-n", "settlement", "exec", "-it", sys.argv[2], "--", "sh", "-c", "tty; sleep 1"])
try:
    while os.read(fd, 1024):
        pass
except OSError:
    pass
os.waitpid(pid, 0)
PY
}
if [ "$DRY_RUN" = 1 ]; then
  check "T4 기본 규칙: A shell was spawned in a container with an attached terminal" 1 ""
  check "T5 같은 이벤트(같은 타임스탬프)에 커스텀 규칙도 발화" 1 ""
elif ! command -v python3 >/dev/null 2>&1; then
  echo "    # python3가 없어 T4·T5를 건너뛴다. 위 명령을 터미널에서 직접 실행하고 falco 로그를 본다"
else
  # 알림이 로그에 늦게 찍히는 경우를 대비해 최대 3번 시도한다.
  ts=""
  attempt=0
  while [ -z "$ts" ] && [ "$attempt" -lt 3 ]; do
    attempt=$((attempt + 1))
    tty_exec
    sleep 5
    ts="$(falco_logs | grep 'attached terminal' | grep "k8smeta_pod_name=$SP" | tail -1 | awk '{print $1}')"
  done
  if [ -n "$ts" ]; then result "T4 기본 규칙: A shell was spawned in a container with an attached terminal" PASS "시도 ${attempt}회, 이벤트 시각 ${ts%:}"
  else result "T4 기본 규칙: A shell was spawned in a container with an attached terminal" FAIL "3회 시도에도 기본 규칙 알림 없음"; fi
  if [ -n "$ts" ] && falco_logs | grep "^$ts" | grep -q 'shell in settlement container'; then
    result "T5 같은 이벤트(같은 타임스탬프)에 커스텀 규칙도 발화" PASS "rule_matching: all"
  else
    result "T5 같은 이벤트(같은 타임스탬프)에 커스텀 규칙도 발화" FAIL "rule_matching: first면 먼저 맞은 규칙 하나만 나온다"
  fi
fi

echo
echo "== 최근 탐지 원문"
show kubectl --context "$CTX" -n "$FALCO_NS" logs ds/falco -c falco --since=40s
[ "$DRY_RUN" = 1 ] || falco_logs | grep -E 'shell in settlement|attached terminal' | tail -3 | cut -c1-260

echo
if [ "$DRY_RUN" = 1 ]; then echo "lab-falco: dry-run"; exit 0; fi
echo "lab-falco: PASS $PASS, FAIL $FAIL"
[ "$FAIL" = 0 ]
