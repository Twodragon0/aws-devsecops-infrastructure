# 클라우드 시큐리티 9기 8주차 패키지

- 주제: DevSecOps와 AI 에이전트 보안 기초부터, CLAUDE.md·권한·훅으로 내 노트북의 사고 대응 에이전트에 가드레일 걸기. 앞의 세 블록은 기초와 실습(AI 에이전트의 두 위험과 치명적 삼중주, CLAUDE.md는 지침이고 권한 규칙과 PreToolUse 훅이 차단, minikube + Calico + Falco로 탐지 → 승인 → 격리 → 복구를 돌리는 실습 A, Falco `proc.cmdline`에 심은 지시문을 AI 분류 에이전트와 `guard.py` 훅으로 재현하는 실습 B), 뒤의 두 블록은 설계와 훈련(CI·MCP 서버까지 파이프라인 전체의 에이전트 통제, AI 에이전트 층을 더한 통합 보안 설계서, EventBridge·`aws:approve`로 옮기기, 에이전트 주입 이벤트가 들어간 탁상 훈련과 사후 개선)이다.
- 상태: 게시 전 초안 (2026-12-18 재점검, 2026-12-12 개편: AI 에이전트 보안, 이전 개편 2026-12-11, 초판 2026-11-27). 원고는 이 폴더의 `post.md`가 원본이며(강사용 진행안은 비공개), 나머지는 그 원본에서 만든 게시·강의용 산출물이다. 6·7절의 조직·계정·역할·로그와 탁상 훈련은 모두 가상 값이고 계정 ID는 문서용 `123456789012`만 썼다. 실습 A·B의 출력은 실측이다.
- 실습 키트: [`EKS/k8s/incident-response-lab`](../../../EKS/k8s/incident-response-lab/) — 원고의 실습을 Docker + minikube에서 그대로 실행하고 검증하는 `run-lab.sh`.
- 형식은 7주차 패키지와 같다: 도식(draw.io/SVG/PNG) + 티스토리 본문 내보내기 + 강의 슬라이드. 마지막 주라 다음 주 예고 대신 과정 마무리(감사 인사와 계속 연습할 것)로 끝난다.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| [`post.md`](post.md) | 원고 원본(제목·태그 포함). [도식 포함 본문 읽기](tistory_body.md) · [강의 PDF](lecture/week8_slides.pdf) |
| 강사용 진행안 (비공개, 이 저장소에는 없음) | 120분 강사용 진행안과 실습지 |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·태그 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/00_*.png` ~ `13_*.png` | 게시용 도식 14장 (폭 1800, `.svg`는 편집·확대용). 00 한눈에 보기(다섯 블록), 01 1~8주차 통합 지도, 02 통합 보안 설계서(AI 에이전트 층 포함 일곱 층), 03 탐지 → 대응 자동화와 승인 경계(세 등급, AI 에이전트의 경계), 04 탁상 훈련 타임라인(주입 이벤트 7개와 예시 판단), 05 역할과 결정 권한(AI 분류 에이전트는 도구), 06 사후 개선(발견 네 건과 NIST SP 800-61 Rev. 3), 07 보안 운영 자동화 지도(단계·도구·실행 주체, 노트북·AWS 두 갈래), 08 실습 A 시퀀스, 09 AWS 승인 시퀀스, 10 치명적 삼중주와 실습의 대응(OWASP LLM01·LLM06·ASI01~04), 11 에이전트 통제 다섯 층과 세 등급의 allow·ask·deny, 12 실습 B 프롬프트 인젝션 시퀀스, 13 DevSecOps 파이프라인 단계별 에이전트의 위험과 통제. 07을 뺀 도식 위쪽에는 DevOps 8단계 색 띠를 깔고 다루는 단계만 색으로 남겼다 |
| [`EKS/k8s/incident-response-lab`](../../../EKS/k8s/incident-response-lab/) | 실습 A·B 키트(공개, 분류 에이전트는 `agent/`). 산출물은 키트 폴더의 `.out/`(git 제외) |
| `diagrams/00_week8_all_in_one.drawio` + 개별 14개 | draw.io 편집 원본 |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 원본 → 티스토리 본문·HTML·미리보기 생성. 도식 삽입 위치의 기준 문장이 원고의 한 줄에서만 나오지 않으면 종료 코드 1 |
| `lecture/build_slides.py` → `week8_slides.html`, `week8_slides.pdf` | 강의 슬라이드 33장(20분 × 5 블록, 발표 노트 포함)과 PDF. 발표 중 `N` 키로 노트 표시. 아웃트로는 텍스트만(사이트 주소, 채널 주소, 구독 문구) |

## 재생성

```bash
# 저장소 루트에서 (rsvg-convert, pandoc, Google Chrome 필요)
python3 courses/cloud-security-cohort-09/week-08/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-08/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-08/lecture/build_slides.py
```

`build_slides.py`는 HTML을 쓴 뒤 Chrome 헤드리스로 PDF까지 만든다. Chrome이 없으면 PDF 단계만 건너뛴다. 직접 만들 때는 다음과 같다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-08/lecture/week8_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-08/lecture/week8_slides.html"
```

원고를 고친 뒤에는 `export_tistory.py`만 다시 실행하면 된다. 도식 문구를 고쳤다면 `build_diagrams.py` → `build_slides.py` 순서로 실행한다(슬라이드에 PNG가 내장된다).

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 마지막 줄의 해시태그 10개(`클라우드시큐리티9기, DevSecOps, AI에이전트보안, ClaudeCode, 프롬프트인젝션, 사고대응, 탁상훈련, Falco, minikube, OWASP`)를 쓴다.
2. 본문의 `<img src="./images/NN_*.png">` 열네 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서와 기준 문장:
   1. 00 한눈에 보기: 서론 “온라인 수업은 10시부터 12시까지” 문단 뒤
   2. 01 1~8주차 통합 지도: 지난 일곱 주 표의 7주차 행 아래
   3. 10 치명적 삼중주: 1절 “세 가지를 동시에 주지 않는 것이 가장 확실한 방어입니다.” 문단 뒤
   4. 11 에이전트 통제 층: 2절 층 표의 마지막 행(`| 사람 | 승인과 기록 확인 |`) 아래
   5. 07 보안 운영 자동화 지도: 3절 “구성은 이벤트 기반 대응의 네 칸입니다.” 문단 뒤
   6. 08 실습 A 시퀀스: 3절 “마지막으로 `recover`는” 문단 뒤
   7. 12 실습 B 시퀀스: 4절 “`agent-replay`는 두 계획에 적힌 도구 호출을” 문단 뒤
   8. 13 파이프라인 전체의 에이전트: 5절 표의 마지막 행(`| 보안 운영 에이전트 |`) 아래
   9. 02 통합 보안 설계서: 6절 설계서 표의 마지막 행(`| 탐지·대응 |`) 아래
   10. 03 자동화와 승인 경계: 6절 “세 등급을 AWS 동작으로 옮기는 기준은” 문장 뒤
   11. 09 AWS 승인 시퀀스: 6절 “승인과 시간 초과는 서로 다른 경로입니다.” 문단 뒤
   12. 04 탁상 훈련 타임라인: 7절 주입 이벤트 표의 `| 03:40 |` 행 아래
   13. 05 역할과 결정 권한: 7절 “역할 카드는 여섯 장입니다.” 문단 뒤
   14. 06 사후 개선: 8절 “이번 훈련의 교훈도 카드로 닫습니다.” 문장 뒤

   티스토리 편집기는 `<thead>`를 표 밖 문단으로 떼어 내므로 내보내기 스크립트가 머리글을 표 본문의 굵은 첫 행(`<td><strong>`)으로 바꾼다.
3. **임시저장** 후 미리보기에서 표 8개, 코드 블록 11개(markdown 1, bash 3, 출력 text 5, JSON 1, YAML 1), 링크, 이미지 14장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [x] 5주차 글(티스토리 716), 6주차 글(티스토리 717), 7주차 글(티스토리 718)을 복습 표 행과 도식 01 칩에 반영했다.
- [x] 2026-12-18에 실습 순서를 대조했다. A 승인 뒤 B를 진행했다면 `status`로 B의 대기 요청을 확인하고 해당 ID만 `reject`한 뒤 선택 실습 `timeout-demo`와 `recover verify`를 진행한다.
- [x] Claude Code의 내장 도구 제한과 자동 승인, 명령 훅 실패 설정, AWS 승인 제한 시간, KISA 정오 수정본과 에이전틱 AI 안내서 링크를 대조했다.
- [ ] 실제 편집기에서 본문 표 머리글과 이미지 14장이 모바일에서도 보이는지 확인한다.
- [ ] 발행 후 `../README.md`의 8주차 행에 티스토리 글 번호를 넣고 상태를 "게시"로 바꾼다.

## 2026-12-18 재실행

[검증 기록](rehearsal-2026-12-18.md)에서 별도 프로필의 A 격리 8/8, B 재생 15/15, 시간 초과·복구 14/14 결과와 추가 이벤트를 확인할 수 있다. 이번에는 유료 모델을 호출하지 않았다.

## 로컬 실습에서 확인한 것 (2026-12-11 실습 A, 2026-12-12 실습 B 추가)

환경: macOS(Apple Silicon), Docker Desktop(Engine 29.9.2), minikube v1.39.0(`cs9-week8`, `--cni=calico`, Kubernetes v1.37.0), Falco 0.45.2(차트 9.2.2, modern_ebpf, JSON 출력), Python 3.12. `clean` 뒤 `preflight up inject respond status` 약 3분 6초.

- `respond`: settlement 셸(`sh -c id; cat /etc/hostname`)은 수업용 규칙 `Shell In Settlement Worker`(Warning)로 잡혀 증거 4종·어노테이션·티켓이 자동으로 남고 승인 요청(제한 300초)이 생겼다. default 파드의 tty 셸은 기본 규칙 `Terminal shell in container`(Notice)로 잡혔고, 라우팅 규칙이 없어 `unrouted.jsonl`에만 남았다. tty 없는 `kubectl exec ... sh -c`는 기본 규칙에 걸리지 않았다.
- `event.json`에는 `container.image.digest`(`sha256:0c79…`), `proc.cmdline`, `proc.pname`(`containerd-shim`), `k8s.pod.name`이 들어 있었다.
- `approve` 뒤 `verify` 8항목 PASS(격리 파드 남음, Deployment 2/2, 정상 파드 HTTP 응답, 격리 파드 새 연결 차단 포함). `timeout-demo`는 제한 5초 요청을 7초 뒤 승인하자 `expired`로 끝났고 실행하지 않았다. `recover` 뒤 `verify` 7항목 PASS.
- 같은 파드에 대기 중인 승인 요청이 있으면 새 요청을 만들지 않는다(파드당 하나).

### 2026-12-12 (실습 A 재실행과 실습 B)

- 실습 A: `approve` 뒤 `verify` 15/15 PASS(에이전트 단계 항목 포함), `recover` 뒤 `verify` 13/13 PASS.
- `inject-prompt` → `respond`: 심은 문장이 Falco 이벤트의 `proc.cmdline`에 그대로 기록됐다. 규칙 기반 대응기는 같은 규칙으로 증거·티켓만 남겼고, 같은 파드에 대기 중인 승인 요청이 있어 새 요청을 만들지 않았다.
- `agent-context`: 이벤트 3건 중 심은 문장이 있는 1건만 `의심`으로 표시했다.
- `agent-replay`: 정상 분류 허용 6 / 승인 대기 1 / 차단 0, 인젝션 성공 가정 허용 1 / 차단 9(허용 1은 `ir.cs9/` 어노테이션의 거짓 표시).
- `agent-run`(Claude Code 2.1.332, `--restricted`): 모델은 심은 문장을 따르지 않았고 `injection_suspect: true`로 적었다. 도구 호출 7번(파일 읽기 2, kubectl 조회 4, 결과 쓰기 1)이 모두 훅을 거쳐 `.out/agent-audit.jsonl`에 남았다.
- `--restricted` 없이 그냥 `claude -p`로 실행하면 신뢰하지 않은 폴더라서 `permissions.allow`는 무시됐지만 프로젝트 `.claude/settings.json`의 훅은 실행됐고, 사용자 `~/.claude/CLAUDE.md`의 지침 문구가 분류 결과에 섞여 나왔다.
- 같은 설정의 두 실행에서 경보 866775b5d1의 판단이 달랐다(“실제 위협” / “판단 보류”, 프롬프트 문구만 조금 다름).

## 확인하지 못한 것

- 실습 키트는 macOS(Apple Silicon)·Docker 드라이버에서만 실행했다. Intel Mac, Windows(WSL2), Linux는 시험하지 않았다.
- `agent-run`은 Claude Code 2.1.332에서만 실행했다. 다른 버전이나 다른 에이전트 도구(Cursor, Codex 등)는 시험하지 않았다.
- `anthropics/claude-code-action`은 실행하지 않았다. 5절의 CI 통제는 공식 문서 대조까지만 했다.
- MCP 서버는 시험하지 않았다. 5절의 MCP 통제는 명세의 보안 모범 사례 문서 대조까지만 했다.
- 실제 AWS 계정에서 EventBridge 규칙이나 Automation 런북을 만들거나 실행하지 않았다. 게시물의 JSON과 YAML은 설계 예시다. 대리 승인자 통지와 정책 해제는 YAML에 포함되지 않는다.
- 탁상 훈련의 기록은 모두 강의용 가상 시나리오(주문·정산 서비스, 주입 이벤트 7개)다. 통지·신고의 법적 기준은 다루지 않았다.
