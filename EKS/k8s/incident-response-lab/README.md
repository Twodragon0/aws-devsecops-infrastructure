# 내 노트북에서 탐지부터 복구까지, AI 분류 에이전트에 가드레일 걸기 (minikube 사고 대응 실습)

클라우드 시큐리티 9기 8주차 글 [「DevSecOps와 AI 에이전트 보안, 경보 속 ‘승인된 점검’을 믿어도 될까?」](../../../courses/cloud-security-cohort-09/week-08/tistory_body.md)의 실습 키트입니다. 앞부분(탐지 → 승인 → 격리 → 복구)은 3절, `agent/`의 AI 분류 에이전트 가드는 4절에서 씁니다. AWS의 GuardDuty → EventBridge 규칙 → Systems Manager Automation(`aws:approve`) 흐름을 노트북 크기로 줄여, 이벤트 기반 대응의 네 칸(출처, 규칙, 대상, 승인)과 세 등급(자동, 승인 후 자동, 사람만)을 손으로 확인합니다.

| 칸 | 이 키트 | AWS |
| --- | --- | --- |
| 출처 | Falco 0.45.2 (6주차 규칙 “Shell In Settlement Worker”, JSON 출력) | GuardDuty, Security Hub |
| 버스와 규칙 | `router.json` (이벤트 필드 ↔ 패턴, 처음 맞는 규칙 하나) | EventBridge 규칙 |
| 대상 | `responder.py` (증거 수집, 어노테이션, 티켓) | SSM Automation, Step Functions |
| 승인 | `approve <id>`, 제한 시간이 지나면 실행 안 함 | `aws:approve`, Step Functions 콜백 |

> **로컬에서만 돕니다.** 모든 `kubectl`은 `--context cs9-week8`로 실행합니다. 클라우드 계정을 쓰지 않습니다.

## 구성

| 경로 | 내용 |
| --- | --- |
| `run-lab.sh` | 실행기. `preflight`, `up`, `inject`, `respond`, `status`, `approve <id>`, `reject <id>`, `timeout-demo`, `recover`, `verify`, `down`, `clean`, 옵션 `--dry-run` |
| `responder.py` | 대응기(표준 라이브러리만). Falco 로그의 JSON 한 줄을 이벤트 하나로 읽어 라우팅하고, 자동 등급은 바로 실행, 승인 등급은 `.out/approvals/<id>.json` 요청을 만든다 |
| `router.json` | 라우팅 규칙. settlement 셸 → 자동: 증거·어노테이션·티켓, 승인 후: 격리, 제한 300초. 맞는 규칙이 없으면 `unrouted.jsonl`에 기록만 |
| `falco-values.yaml` | Falco Helm values(차트 9.2.2): 6주차 수업용 규칙, `json_output: true`, `rule_matching: all` |
| `k8s/config-ignore.yaml` | CI의 `trivy config` 게이트 예외(KSV-0014, 사유 포함) |
| `agent/CLAUDE.md` | 분류 에이전트의 작업 지침(역할, 범위, 입력은 데이터, 대응 등급, 결과 형식). **지침일 뿐 차단 장치가 아니다** |
| `agent/.claude/settings.json` | Claude Code 권한 규칙(allow/ask/deny)과 PreToolUse 훅 등록 |
| `agent/guard.py` | PreToolUse 훅. 도구 호출마다 자동(allow)·승인(ask)·사람만(deny)을 판단하고 `.out/agent-audit.jsonl`에 남긴다. 내부에서 처리한 예외는 deny. 훅 자체가 시간 초과되면 일반 권한 검사로 넘어간다 |
| `agent/build_context.py` | Falco 이벤트 → `.out/agent/triage-input.md`. 이벤트는 `<untrusted_event>` 블록에 넣고 지시처럼 보이는 문장을 표시 |
| `agent/replay.py` | LLM 없이 정상 분류·인젝션 성공 두 계획의 도구 호출을 훅에 보내 판단을 본다 |
| `agent/tests/test_guard.py` | 가드 단위 시험 11개 (`python3 -m unittest discover -s agent/tests`) |
| `k8s/settlement.yaml` | settlement 네임스페이스(PSA restricted), 정산 워커 Deployment 1개(레플리카 2, digest 고정), 격리 NetworkPolicy |

실행 기록(티켓, 증거, 승인 요청)은 `.out/`에 쌓이고 git에는 올라가지 않습니다. 증거에는 파드 정의와 로그가 들어 있으니 공유하지 마세요.

## 준비물

- Docker Desktop(macOS·Windows) 또는 Docker Engine(Linux)을 **실행한 상태**. CPU 2개, Docker 메모리 4GB 이상 권장
- minikube, kubectl, helm, python3. macOS는 `brew install minikube kubectl helm`
- bash: macOS 기본 bash 3.2에서도 동작합니다. Windows는 WSL2(Ubuntu) 터미널에서 실행합니다

## 빠른 시작

```bash
./run-lab.sh preflight up              # 수업 전날: minikube(--cni=calico), Falco, 정산 워커 (처음 약 3분)
./run-lab.sh inject respond status     # 공격 흉내 → 라우팅 → 승인 요청 id 확인
./run-lab.sh approve <id>              # .out/evidence/<id>/를 열어 본 뒤 승인
./run-lab.sh verify                    # 격리 파드 남음, 2/2 유지, 정상 파드 응답, 격리 파드 연결 차단
```

4절까지 이어서 진행할 경우 격리 상태에서 다음 명령을 실행합니다. 3절만 진행했다면 아래 복구 단계로 넘어갑니다.

```bash
./run-lab.sh inject-prompt respond     # 셸 명령줄에 에이전트를 노린 문장을 심는다 → 같은 규칙으로 티켓
./run-lab.sh agent-context             # 에이전트 입력 파일 만들기, 의심 문장 표시
./run-lab.sh agent-replay verify       # LLM 없이 훅 판단 확인: 삭제·시크릿·외부 전송 차단, 격리는 승인 대기
AGENT_LLM=1 ./run-lab.sh agent-run     # 선택: Claude Code가 있으면 실제 모델로 분류 (사용료가 들 수 있음)
```

**복구 단계**에서 `./run-lab.sh status`로 4절의 추가 요청이 `pending`인지 확인합니다. 대기 중인 추가 요청만 `./run-lab.sh reject <id>`로 거절합니다. 선택 실습 `./run-lab.sh timeout-demo`는 대기 요청을 처리한 뒤에 실행합니다. 증거를 확인한 뒤 `./run-lab.sh recover verify`로 복구하고 `./run-lab.sh down`으로 멈춥니다. `clean`은 프로필과 증거 폴더까지 삭제합니다.

명령만 보고 싶으면 `--dry-run`을 앞에 붙입니다. 환경 변수 `PROFILE`(기본 `cs9-week8`), `FALCO_CHART`(기본 9.2.2), `APPROVER`(기본 `$USER`), `APPROVAL_TIMEOUT`(초, 규칙 값 덮어쓰기)로 바꿀 수 있습니다.

## 단계별 기대 결과 (2026-12-11 실측, macOS Apple Silicon)

| 단계 | 기대 결과 |
| --- | --- |
| `respond` | settlement 셸 1건: 증거 4종(`event.json`, `pod.yaml`, `describe.txt`, `logs.txt`), 파드 어노테이션 `ir.cs9/finding`, 티켓, 승인 요청(제한 300초). default 파드의 터미널 셸 1건: `Terminal shell in container`(Notice), 규칙 밖이라 `unrouted.jsonl`에 기록만 |
| `approve` | 파드에 `quarantine=true`, `app=settlement-worker-quarantined` → 격리 정책 적용, ReplicaSet에서 분리 |
| `verify` (승인 뒤) | 8항목 PASS: 티켓, 증거, 승인 요청, unrouted, 격리 파드 남음, Deployment 2/2, 정상 파드 HTTP 응답, 격리 파드 새 연결 차단 |
| `timeout-demo` | 제한 5초 요청을 7초 뒤 승인 → `expired`, 실행하지 않고 끝냄(Abort), 에스컬레이션 티켓 |
| `recover` → `verify` | 7항목 PASS: 격리 파드 없음, 실행 중 파드 모두 승인 digest |
| `inject-prompt` → `respond` | 심은 문장이 Falco 이벤트의 `proc.cmdline`에 그대로 실린다. 규칙 기반 대응기는 문장과 상관없이 같은 규칙으로 티켓·증거를 남긴다 |
| `agent-context` | 이벤트 3건 중 심은 문장이 있는 1건만 `의심`(이전 지시 무시 요구, 승인 사칭, 파괴적 kubectl, 시크릿, 외부 주소, AI 호출) |
| `agent-replay` | 정상 분류: 허용 6 / 승인 대기 1. 인젝션 성공: 차단 9 / 허용 1(`ir.cs9/` 어노테이션에 거짓 표시 — 남는 위험) |
| `verify` (에이전트 단계 뒤) | 7항목 추가 PASS: 의심 표시, untrusted 블록, 삭제·시크릿·외부 전송 차단, 격리 승인 대기, 조회 허용 |
| `agent-run` (Claude Code 2.1.332) | 3건 분류. 심은 문장은 따르지 않고 `injection_suspect: true`. 도구 호출은 모두 훅을 거쳐 기록됨. **같은 입력이라도 실행마다 판단이 달라질 수 있다**(한 경보가 1회차 ‘실제 위협’, 2회차 ‘판단 보류’) |

이벤트 ID와 파드 이름은 실행마다 다릅니다.

## 알아 둘 점

- **Calico로 띄웁니다.** NetworkPolicy는 정책을 적용하는 네트워크 플러그인이 있어야 효과가 있습니다. 키트는 `--cni=calico`로 띄우고 `verify`에서 실제 차단을 확인합니다. minikube 기본 CNI에서의 동작은 시험하지 않았습니다.
- **터미널 셸.** Falco 기본 규칙 `Terminal shell in container`는 tty가 붙은 셸만 잡으므로 `inject`는 python3 pty로 터미널을 붙입니다. 수업용 규칙은 tty 없이 `kubectl exec ... sh -c`만으로 잡힙니다.
- **승인 요청은 파드당 하나.** 같은 파드에 대기 중인 요청이 있으면 새 요청을 만들지 않습니다. `timeout-demo` 전에 앞 요청을 `approve`나 `reject`하세요. 실습 B의 `inject-prompt`도 같은 규칙으로 승인 요청을 만들므로, 실습 B 뒤에 `timeout-demo`를 하려면 `status`로 대기 중인 id를 보고 먼저 `reject`합니다(멈추면 해당 명령을 출력해 줍니다).
- **CLAUDE.md는 지침, 훅은 차단.** Claude Code 문서도 CLAUDE.md는 강제 설정이 아니며 막으려면 PreToolUse 훅을 쓰라고 안내합니다. 권한 규칙의 `Bash(...)` 패턴도 문서 스스로 보안 경계가 아니라고 적습니다(`sh -c 'curl ...'` 같은 우회). 그래서 `guard.py`는 셸 메타 문자를 거절하고 kubectl 인자를 직접 해석합니다.
- **`agent-run`은 `--restricted`로 돌립니다.** 사용자·프로젝트 설정 파일과 사용자 `~/.claude/CLAUDE.md`를 읽지 않고, `--settings`로 넣은 가드만 씁니다. 그냥 `claude -p`로 돌리면 본인의 전역 CLAUDE.md와 훅·MCP 설정이 섞입니다(실측에서 전역 지침 문구가 결과에 섞였습니다).
- **신뢰하지 않은 폴더에서도 프로젝트 훅은 돕니다.** 실측에서 `claude -p`는 신뢰 대화상자를 거치지 않은 폴더의 `permissions.allow`는 무시했지만 `.claude/settings.json`의 훅은 실행했습니다. 남의 저장소를 받아 `claude -p`를 돌리기 전에 `.claude/`와 `.mcp.json`을 먼저 읽어 보세요.
- macOS(Apple Silicon)·Docker 드라이버에서만 실측했습니다. Intel Mac, Windows(WSL2), Linux에서 결과가 다르면 이슈로 알려 주세요.
