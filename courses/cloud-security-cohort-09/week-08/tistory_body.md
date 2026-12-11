안녕하세요, Twodragon입니다.

지난주 개선 과제 `W7-001`부터 이어 가겠습니다. 정산 워커 파이프라인에 숫자로 적은 중단 조건, 서명과 출처 증명, 배포 전 검증 두 곳을 넣었고 의존성 침해 공지 후 15분 런북도 만들었습니다. 그런데 런북을 다시 읽어 보면 모든 줄의 주어가 사람입니다. 새벽 2시에 알림이 오면 그 사람들이 노트북을 열기 전까지 **무엇이 자동으로 일어나야 하고, 무엇은 절대 자동으로 일어나면 안 될까요?**

마지막 주는 이 질문으로 과정을 묶습니다. 앞부분에서는 **보안 운영 자동화가 무엇인지 보고, 내 노트북의 minikube에서 탐지 → 라우팅 → 자동 증거 수집 → 사람 승인 → 격리 → 복구를 직접 한 바퀴 돌립니다.** 뒷부분에서는 1주차 경계부터 7주차 파이프라인까지의 산출물을 **주문·정산 서비스 하나의 통합 보안 설계서**로 모으고, 같은 흐름을 AWS(GuardDuty, EventBridge, Systems Manager)로 옮긴 뒤 **탐지 → 분류 → 승인 → 대응 → 복구**를 탁상 훈련으로 돌립니다. 결과물은 실습 기록, 통합 보안 설계서, 탁상 훈련 기록, 후속 개선 계획입니다.

온라인 수업은 10시부터 12시까지, 20분씩 다섯 번 집중하고 사이에 5분씩 쉽니다. 앞의 두 블록은 기초와 실습, 뒤의 세 블록은 설계와 훈련입니다. 실습 명령과 출력은 모두 이 글을 쓰며 macOS의 Docker Desktop, minikube v1.39.0(Kubernetes v1.37.0, Calico), Falco 0.45.2(차트 9.2.2)에서 직접 실행한 결과입니다. 마지막에는 동료가 내 설계서만 보고 “이 알림이 오면 무엇이 자동으로 실행되고, 누가 언제 승인하는가”를 같은 답으로 말할 수 있는지 확인합니다.

![8주차 한눈에 보기: 보안 운영 자동화 기초, 로컬 실습, 통합 설계서, AWS 자동화, 탁상 훈련, 사후 개선 여섯 단계와 수업이 끝나면 할 수 있는 네 가지](./images/00_week8_overview.png)

## 지난 일곱 주가 설계서의 어느 칸이 될까요?

| 가져올 자료 | 통합 설계서에서 맡는 칸 |
| --- | --- |
| [1주차 네트워크와 신뢰 경계](https://twodragon.tistory.com/712) | 인터넷 진입점, 인증 경계, 내부 통신. 격리할 때 끊을 연결을 미리 표시합니다. |
| [2주차 AWS 아키텍처](https://twodragon.tistory.com/713) | VPC·IAM 역할·S3·GuardDuty의 위치. 탐지 출처와 대응 대상의 주소록입니다. |
| [3주차 보안·FinOps 운영표](https://twodragon.tistory.com/714) | 탐지·로그 서비스의 비용과 담당자. 자동화를 늘릴 때 늘어나는 비용을 누가 보는지 적습니다. |
| [4주차 개선 과제와 증적](https://twodragon.tistory.com/715) | `W4-001`(인터넷 SSH)·`W4-002`(읽기 기록 누락) 카드 형식. 훈련 결과를 같은 형식으로 닫습니다. |
| [5주차 계정·로그 기준](https://twodragon.tistory.com/716) | `W5-001` 중앙 로그와 중요 버킷 읽기 기록. 조사와 복구 확인의 근거입니다. |
| [6주차 컨테이너 런타임 보안](https://twodragon.tistory.com/717) | `W6-001` 탐지·격리·증거 보존 순서. 자동화가 이 순서를 어기면 증거가 사라집니다. |
| [7주차 CI/CD와 공급망 보안](https://twodragon.tistory.com/718) | `W7-001` 중단 조건·서명 검증·확인된 정상 digest. 복구도 이 게이트를 거칩니다. |

![1주차 네트워크 신뢰 경계부터 7주차 파이프라인까지 각 주차의 산출물이 8주차 통합 보안 설계서, 자동화와 승인 경계, 탁상 훈련 기록, 후속 개선 계획으로 모이는 통합 지도](./images/01_week1_to_8_integration_map.png)

## 1. 보안 운영 자동화란 무엇일까요?

보안 운영은 네 단계를 반복합니다. **탐지**(이상한 일이 일어났다는 신호), **분류**(얼마나 심각하고 누구 일인가), **대응**(막고, 남기고, 알린다), **복구**(정상 상태로 되돌리고 확인한다). 사람이 모든 단계를 손으로 하면 새벽 알림 하나에 30분이 지나가고, 그사이 공격은 계속됩니다. 보안 운영 자동화는 이 중 **사람이 판단하지 않아도 되는 일을 기계에 넘기고, 판단이 필요한 일은 판단에 필요한 자료를 미리 모아 사람 앞에 놓는 것**입니다. 이런 도구를 묶어 SOAR(Security Orchestration, Automation and Response)라고 부르기도 합니다.

클라우드에서 이 자동화는 거의 **이벤트 기반**으로 짭니다. 구성은 네 칸입니다.

| 칸 | 하는 일 | AWS | 이번 실습(노트북) |
| --- | --- | --- | --- |
| 출처 | 이상 행동을 이벤트로 만든다 | GuardDuty, Security Hub | Falco (6주차 규칙, JSON 출력) |
| 버스와 규칙 | 이벤트 필드를 패턴과 비교해 갈 곳을 고른다 | EventBridge 규칙 | `router.json` |
| 대상 | 정해진 동작을 실행한다 | Systems Manager Automation, Step Functions, Lambda | `responder.py` |
| 승인 | 서비스에 영향이 있는 동작 앞에서 멈추고 사람을 기다린다 | `aws:approve`, Step Functions 콜백 | `approve <id>`와 제한 시간 |

핵심은 대응 동작을 미리 **세 등급**으로 나눠 두는 것입니다. 서비스 영향이 없고 증거를 늘리기만 하는 일(증거 수집, 티켓, 태그)은 **자동 실행**, 서비스에 영향이 있지만 되돌릴 수 있는 일(격리, 접근 차단)은 **승인 후 자동**, 되돌릴 수 없거나 법적·사업 판단이 필요한 일(데이터 삭제, 외부 통지)은 **사람만 결정**입니다. 6주차 런북의 순서(지우기 전에 격리하고 보존)가 그대로 자동화의 순서가 됩니다.

![한눈에 보는 보안 운영 자동화 지도: 탐지, 분류, 승인, 대응, 복구, 개선 여섯 단계의 질문과 도구, 누가 실행하는지, 그리고 같은 흐름을 노트북 실습(Falco, router.json, responder, approve, 격리, recover)과 AWS(GuardDuty, EventBridge, Automation, 승인, 역할 차단, 복구 확인)에서 나란히 보여 주는 두 갈래 지도](./images/07_ir_automation_map.png)

## 2. 실습: 내 노트북에서 탐지부터 복구까지 한 바퀴

GitHub 계정이나 AWS 없이 이벤트 기반 대응의 네 칸을 손으로 돌려 봅니다. 6주차의 Falco 규칙 “Shell In Settlement Worker”를 그대로 쓰고, 출력만 JSON으로 바꿨습니다. 준비물은 Docker Desktop, minikube, kubectl, helm, python3입니다(macOS: `brew install minikube kubectl helm`). 전체 명령은 공개 실습 키트 [incident-response-lab](https://github.com/Twodragon0/aws-devsecops-infrastructure/tree/main/EKS/k8s/incident-response-lab)의 `run-lab.sh`에 있습니다. 클러스터는 NetworkPolicy를 적용하는 CNI인 Calico로 띄웁니다. 격리 정책은 정책을 적용하는 네트워크 플러그인이 있어야 효과가 있고, 이 실습은 Calico에서 차단을 확인했습니다. [Kubernetes 네트워크 정책](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

```bash
./run-lab.sh preflight up      # minikube --cni=calico, Falco(JSON 출력), settlement 정산 워커 2개, 격리 정책
./run-lab.sh inject            # 공격 흉내: settlement 파드에서 셸 / default 파드에서 터미널 셸
./run-lab.sh respond           # 라우팅: 자동 등급은 바로 실행, 승인 등급은 요청만
```

라우팅 규칙은 EventBridge 규칙처럼 이벤트 필드를 패턴과 비교합니다. 이번 규칙은 하나뿐입니다. settlement 네임스페이스의 셸이면 증거 수집·어노테이션·티켓은 자동, 격리는 승인 후, 제한 시간 300초입니다.

```json
{
  "name": "settlement-shell",
  "match": { "rule": ["Shell In Settlement Worker"], "output_fields.k8s.ns.name": ["settlement"] },
  "auto": ["collect-evidence", "annotate", "ticket"],
  "approve": ["quarantine-pod"],
  "approvers": ["incident-commander"],
  "timeout_seconds": 300
}
```

`respond`를 실행한 결과입니다(이벤트 ID는 실행마다 다르고, kubectl 명령 줄과 줄 끝 일부는 생략했습니다).

```text
Falco JSON 이벤트 2건 (최근 30분)

[398d03e377] Warning Shell In Settlement Worker ns=settlement pod=settlement-worker-8564b4bb56-qxdzc cmd=sh -c id; cat /etc/hostname
  규칙 settlement-shell: 자동 ['collect-evidence', 'annotate', 'ticket'] / 승인 필요 ['quarantine-pod']
  증거 보존: .out/evidence/398d03e377 (event.json, pod.yaml, describe.txt, logs.txt)
  티켓: 398d03e377 Shell In Settlement Worker settlement/settlement-worker-8564b4bb56-qxdzc
  승인 요청 398d03e377: ['quarantine-pod'] → settlement/settlement-worker-8564b4bb56-qxdzc, 제한 300초
  → 사람이 원본 증거를 확인한 뒤: ./run-lab.sh approve 398d03e377

[a42f980731] Notice Terminal shell in container ns=default pod=notes cmd=sh -c echo hi; sleep 1
  라우팅 규칙과 맞지 않음 → unrouted.jsonl에 기록만 (설계서의 빈칸 후보)
```

볼 곳이 세 군데 있습니다. 첫째, 증거(`event.json`에는 이미지 digest `sha256:0c79…`와 명령줄이 들어 있습니다)는 사람이 오기 전에 이미 모였습니다. 둘째, 격리는 아직 일어나지 않았습니다. 사람이 증거를 보고 `approve`해야 실행됩니다. 셋째, default 네임스페이스의 터미널 셸은 Falco가 탐지했지만 **어떤 규칙에도 맞지 않아 기록만 남았습니다.** 4절의 EventBridge 규칙에서 빠지는 Medium 결과와 같은 문제입니다. 규칙 밖 이벤트가 어디로 가는지 정하지 않으면 탐지는 했는데 아무도 모르는 상태가 됩니다.

이제 사람이 승인합니다. 승인 뒤에는 6주차 순서대로 조사 레이블을 붙여 차단 정책에 걸고, 셀렉터 레이블을 바꿔 ReplicaSet에서 떼어 냅니다. 파드와 증거는 남고, Deployment는 대체 파드를 띄웁니다. 그다음 `verify`로 결과를 확인했습니다.

```text
$ ./run-lab.sh approve 398d03e377
승인자 twodragon, 요청 후 4초, 동작 ['quarantine-pod']
$ kubectl --context cs9-week8 -n settlement label pod settlement-worker-8564b4bb56-qxdzc quarantine=true --overwrite
$ kubectl --context cs9-week8 -n settlement label pod settlement-worker-8564b4bb56-qxdzc app=settlement-worker-quarantined --overwrite

$ ./run-lab.sh verify      # 8항목 중 승인 뒤 상태 4개
PASS  승인 뒤 격리 파드가 quarantine=true로 남아 있다
PASS  Deployment는 대체 파드로 2/2를 유지한다
PASS  정상 파드는 다른 파드에서 HTTP로 응답한다
PASS  격리 파드로 가는 새 연결은 차단된다(NetworkPolicy)
```

승인이 늦으면 어떻게 될까요? `timeout-demo`는 제한 시간을 5초로 줄인 요청을 만들고 7초 뒤에 승인을 시도합니다. 결과는 `제한 시간(5초)을 2초 넘겼다 → 실행하지 않고 끝냄(Abort). 대리 승인자 호출로 올린다.`였습니다. 늦게 실행된 격리는 이미 바뀐 상황에서 엉뚱한 대상을 멈출 수 있으니, 제한 시간이 지나면 멈추고 다음 사람에게 올리는 쪽이 안전합니다. 5절의 `aws:approve` 런북도 같은 설계입니다.

마지막으로 `recover`는 증거 파일이 남아 있는지 확인한 뒤 격리 파드를 지우고, 실행 중인 파드가 모두 승인 digest(`sha256:0c79…`)인지 봅니다. 실측에서 복구 뒤 검증 7항목이 모두 통과했습니다. 실습이 끝나면 `./run-lab.sh clean`으로 정리합니다.

![로컬 실습 시퀀스 다이어그램: settlement 파드 셸 실행, Falco 탐지, 라우팅 규칙 일치, 자동 증거 수집과 티켓, 규칙 밖 이벤트 기록, 사고 지휘자 승인 후 격리, 제한 시간 초과 시 Abort, 복구](./images/08_local_ir_lab_sequence.png)

이 실습에서 빠진 것은 **이 흐름을 어느 서비스의 어떤 칸에 둘지 정한 설계서**와, **AWS에서의 같은 흐름**입니다. 다음 절부터 채웁니다.

## 3. 통합 보안 설계서: 한 서비스를 한 장으로

8기 9주차 글은 CSP 보안 가이드·규정 준수 정리와 ZTNA·통합 로그 관리 전략을 묶은 뒤, AI 도구로 취약점 진단과 자동 대응 워크플로를 설계하는 순서였습니다. 이번 기수는 먼저 **한 서비스의 설계서**를 만들고, 자동화는 그 설계서의 빈칸에서 출발합니다. 무엇을 지키는지 모르는 자동화는 엉뚱한 곳을 빠르게 고칩니다.

설계서는 길 필요가 없습니다. 가상 서비스(조직 `learning-org`, 운영 계정 `learning-prod`)의 여섯 층을 한 줄씩 채우고 층마다 **통제, 그 통제를 증명하는 로그, 담당자**를 적습니다.

| 층 | 통제 (수업 예시) | 증명하는 로그·증적 | 담당 |
| --- | --- | --- | --- |
| 경계 | 인터넷 진입은 로드 밸런서만, 관리 접근은 Session Manager (`W4-001`) | 보안 그룹 변경 기록, 세션 기록 | 플랫폼 |
| 계정·권한 | OU와 SCP로 로그 중지 거부, 워크로드는 Pod Identity·OIDC 역할 | 조직 CloudTrail, 거부 이벤트 | 플랫폼·보안 |
| 데이터 | `course-sensitive-example` 읽기 데이터 이벤트 수집 (`W5-001`) | S3 데이터 이벤트, 버킷 정책 | 서비스 리드 |
| 파이프라인 | 숫자 중단 조건, 서명·출처 증명, 배포 전 검증 (`W7-001`) | 실행 기록, 출처 증명, SBOM | 플랫폼 |
| 런타임 | Pod Security `restricted`, policy-controller, 런타임 탐지 (`W6-001`) | EKS 감사 로그, 탐지 결과 | 플랫폼·정산 리드 |
| 탐지·대응 | GuardDuty·Security Hub → EventBridge → 승인 단계가 있는 런북 | 자동화 실행·승인 기록, 티켓 | 보안 리드 |

![가상 주문·정산 서비스의 경계, 계정·권한, 데이터, 파이프라인, 런타임, 탐지·대응 여섯 층마다 통제, 증명하는 로그, 담당자, 출처 카드를 한 줄씩 적은 통합 보안 설계서 한 장](./images/02_integrated_security_design.png)

마지막 행이 이번 주의 일입니다. 각 칸에는 설계 결정의 **근거 문서와 적용 조건**도 남깁니다. “GuardDuty를 쓴다”가 아니라 “learning-prod에서 S3 Protection과 Runtime Monitoring을 켰고 요금은 3주차 운영표의 담당자가 본다”처럼 적어야 그 결정이 왜 필요했는지 다른 사람이 확인할 수 있습니다.

## 4. 탐지에서 대응까지: 무엇을 자동으로 하고, 어디서 멈출까요?

AWS의 탐지 결과는 대부분 EventBridge로 모입니다. GuardDuty는 결과를 `source`가 `aws.guardduty`, `detail-type`이 `GuardDuty Finding`인 이벤트로 보냅니다. 새 결과는 거의 실시간으로 보내고, 같은 결과가 반복되면 기본 6시간(15분·1시간으로 변경 가능) 단위로 묶습니다. 심각도는 숫자로, Low 1.0–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical 9.0–10.0입니다. [GuardDuty와 EventBridge](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html) · [GuardDuty 심각도](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html)

이름 하나는 짚고 가겠습니다. 지금 문서는 기존 Security Hub를 **Security Hub CSPM**(ASFF 형식)으로, 2025-12-02에 정식 출시된 새 서비스를 **Security Hub**(OCSF 형식)로 부릅니다. 둘 다 `aws.securityhub`로 이벤트를 보내므로 `detail-type`으로 구분해야 알림이 두 번 오지 않습니다(CSPM은 `Security Hub Findings - Imported`, 새 Security Hub는 `Findings Imported V2`). [Security Hub CSPM](https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html) · [Security Hub](https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub-v2.html) · [Security Hub 이벤트 유형](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-v2-cwe-event-types.html)

아래는 운영 계정의 High·Critical GuardDuty 결과만 대응 워크플로로 보내는 EventBridge 규칙 패턴입니다. **계정 ID는 문서용 예시 값**입니다. GuardDuty 문서 예시처럼 심각도를 0.1 단위로 보고, 숫자 비교로 7.0 이상을 한 줄에 고릅니다. [EventBridge 숫자 비교](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html#filtering-numeric-matching)

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "accountId": ["123456789012"],
    "severity": [{ "numeric": [">", 6.9] }]
  }
}
```

이 규칙의 대상은 Step Functions 상태 머신일 수도 있고 Systems Manager Automation 런북일 수도 있습니다. EventBridge는 런북을 직접 시작할 수 있습니다. [EventBridge로 Automation 시작](https://docs.aws.amazon.com/systems-manager/latest/userguide/automation-cwe-target.html) 규칙에서 빠지는 Medium 결과가 어디로 가는지도 정해야 합니다. 여러 단계에 걸친 공격은 GuardDuty Extended Threat Detection이 묶어 공격 시퀀스 결과로 만들며, 이 기능은 GuardDuty를 켜면 기본으로 켜지고 추가 요금이 없습니다. 공격 시퀀스 결과는 모두 Critical입니다. Medium 하나하나를 깨우는 대신 티켓으로 쌓고, 묶인 결과로 사람을 깨우는 설계가 가능합니다. [Extended Threat Detection](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-extended-threat-detection.html)

1절의 세 등급을 AWS 동작으로 옮깁니다. 기준은 **되돌릴 수 있는가, 서비스에 영향이 있는가, 증거를 훼손하는가**입니다.

![GuardDuty와 Security Hub 결과가 EventBridge 규칙과 대응 워크플로를 거쳐 자동 실행, 승인 게이트를 거치는 승인 후 자동, 사람만 결정하는 세 등급으로 나뉘는 흐름과 AI 트리아지 보조의 경계](./images/03_detection_response_approval_gates.png)

| 등급 | 수업 예시 | 기준 |
| --- | --- | --- |
| 자동 실행 | 증거 수집(로그 조회 결과 보관, 스냅샷), 티켓·호출, 태그, AI 요약(읽기 전용) | 서비스 영향 없음, 증거를 늘리기만 함 |
| 승인 후 자동 | 역할 접근 차단, 액세스 키 비활성화, 인스턴스·파드 네트워크 격리, 이미지 차단 | 서비스 영향 있음, 되돌릴 수 있음, 승인자와 제한 시간 |
| 사람만 결정 | 데이터 삭제·복원 범위, 외부 통지와 신고, 서비스 중단, 억제 규칙의 영구화 | 되돌릴 수 없거나 법적·사업 판단 |

오탐 처리도 이 표를 따릅니다. Security Hub CSPM의 자동화 규칙은 조건에 맞는 결과를 억제하거나 심각도를 바꾸고 메모를 달 수 있으며, 관리자 계정에서만 만들고 만든 리전에만 적용되고, 관리자 계정당 최대 100개입니다. 새 Security Hub도 자동화 규칙(심각도·상태·코멘트 변경, 티켓 생성)을 제공합니다. 억제 규칙은 한 번 만들면 계속 결과를 가리므로 **범위(계정·결과 유형·리소스)와 재검토일, 승인 기록 ID**를 메모에 남깁니다. [CSPM 자동화 규칙](https://docs.aws.amazon.com/securityhub/latest/userguide/automation-rules.html) · [Security Hub 자동화 규칙](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-v2-automation-rules.html)

## 5. 승인 단계를 런북 안에 넣습니다

승인 후 자동 등급은 “사람이 승인하면 바로 실행되는” 형태여야 합니다. 승인을 받고 나서 사람이 명령을 손으로 치면 새벽에 오타가 납니다. 두 가지 방법이 있습니다.

Systems Manager Automation의 `aws:approve` 단계는 지정한 주체가 승인하거나 거절할 때까지 자동화를 멈춥니다. 승인자는 최대 10명이고 최소 승인 수의 기본값은 1입니다. 알림 SNS 주제 이름은 `Automation`으로 시작해야 합니다. 기본 제한 시간은 7일, 최대 30일입니다. [aws:approve](https://docs.aws.amazon.com/systems-manager/latest/userguide/automation-action-approve.html) Step Functions는 `.waitForTaskToken` 작업이 토큰을 돌려받을 때까지(`SendTaskSuccess`·`SendTaskFailure`) 멈추는데, 이 대기에는 기본 제한 시간이 없어(서비스 한도 1년까지 대기) `TimeoutSeconds`를 직접 정해야 합니다. [콜백 패턴](https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html#connect-wait-token)

아래는 정산 워커 역할을 승인 후 차단하는 런북 예시입니다. **ARN과 이름은 수업용 예시 값**입니다.

```yaml
description: 승인 후 정산 워커 역할의 모든 요청을 거부합니다 (수업용 예시)
schemaVersion: '0.3'
assumeRole: '{{ AutomationAssumeRole }}'
parameters:
  AutomationAssumeRole:
    type: String
  RoleName:
    type: String
    default: settlement-worker-role
  FindingId:
    type: String
mainSteps:
  - name: approveContainment
    action: aws:approve
    timeoutSeconds: 1800
    onFailure: Abort
    inputs:
      NotificationArn: arn:aws:sns:ap-northeast-2:123456789012:Automation-ir-approval
      Message: 'GuardDuty {{ FindingId }}: {{ RoleName }} 접근 차단 승인 요청'
      MinRequiredApprovals: 1
      Approvers:
        - arn:aws:iam::123456789012:role/ir-incident-commander
  - name: denyAllForRole
    action: aws:executeAwsApi
    inputs:
      Service: iam
      Api: AttachRolePolicy
      RoleName: '{{ RoleName }}'
      PolicyArn: arn:aws:iam::aws:policy/AWSDenyAll
```

읽을 곳이 세 군데 있습니다. 첫째, 제한 시간을 기본 7일로 두면 새벽 알림이 일주일 동안 대기로 남습니다. 30분 안에 승인이 없으면 실행하지 않고 끝내며(`onFailure: Abort`), 그다음은 정해 둔 대리 승인자에게 전화로 올립니다(런북 자체는 호출하지 않으므로, Automation 실행 상태 변경 이벤트 `EC2 Automation Execution Status-change Notification`을 EventBridge로 받아 호출합니다). 둘째, `AWSDenyAll`은 모든 작업을 거부하는 AWS 관리형 정책이라 같은 역할을 쓰는 정상 파드도 함께 멈춥니다. 서비스 영향이 있으니 승인 단계가 필요하고, 복구 단계에서 사람이 떼어 냅니다. 콘솔의 “활성 세션 취소”는 토큰 발급 시각 조건이 있는 `AWSRevokeOlderSessions` 인라인 정책을 붙이는 방식입니다. 셋째, 자동화 실행 역할과 승인자 역할은 다른 주체이고, AI 트리아지 도구의 역할은 승인자 목록에 넣지 않습니다. `aws:executeAwsApi` 단계는 한 번에 최대 25초까지 실행됩니다. [AWSDenyAll](https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AWSDenyAll.html) · [역할 세션 취소](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) · [aws:executeAwsApi](https://docs.aws.amazon.com/systems-manager/latest/userguide/automation-action-executeAwsApi.html)

![AWS 시퀀스 다이어그램: GuardDuty 결과가 EventBridge 규칙에 맞아 Automation 런북을 시작하고, aws:approve로 사고 지휘자의 승인을 기다린 뒤 역할에 AWSDenyAll을 연결하며, 30분이 지나면 Abort하고 대리 승인자를 호출하는 과정](./images/09_aws_ir_approval_sequence.png)

EC2 인스턴스라면 AWS가 제공하는 `AWSSupport-ContainEC2Instance` 런북이 보안 그룹 설정을 S3에 백업한 뒤 격리용 보안 그룹으로 네트워크를 차단하고, `Action`을 `Restore`로 실행하면 원래 구성을 되돌립니다(`DryRun` 기본값이 `true`라 실제 격리에는 `false`가 필요합니다). 파드는 6주차 격리 런북을 따르고, 2절 실습의 `approve`가 그 런북을 승인 후 자동으로 바꾼 예입니다. [AWSSupport-ContainEC2Instance](https://docs.aws.amazon.com/systems-manager-automation-runbooks/latest/userguide/automation-awssupport-containec2instance.html) · [Systems Manager 이벤트 예시](https://docs.aws.amazon.com/systems-manager/latest/userguide/monitoring-systems-manager-event-examples.html)

## 6. 조사 도구는 지금 쓸 수 있는지부터 확인합니다

설계서에 서비스 이름을 쓰기 전에 그 서비스를 **새로 도입할 수 있는지** 확인합니다. 2026-11-27에 문서로 확인한 상태입니다.

| 서비스 | 쓰임 | 확인할 점 |
| --- | --- | --- |
| Amazon Detective | 행동 그래프로 최대 1년 이력 조사, 관련 결과 묶음 | 결과 묶음의 생성형 AI 요약이 기본 제공되며, 문서는 요약이 항상 정확하지는 않다고 적습니다 |
| CloudTrail Lake | SQL로 이벤트 조사 | 2026-05-31부터 신규 고객을 받지 않습니다. 기존 고객은 계속 쓰고, trail은 영향이 없습니다 |
| Systems Manager Incident Manager | 사고 관리와 호출 | 2025-11-07부터 신규 고객을 받지 않습니다. 문서는 OpsCenter와 파트너 솔루션을 안내합니다 |
| AWS Security Incident Response | 결과 분류, AWS CIRT 24시간 지원, 사전 승인 시 격리 | NIST 800-61에 맞춰 운영하며, 복구는 권고만 하고 케이스는 고객만 닫을 수 있습니다 |
| AWS Incident Detection and Response | 운영 사고 선제 대응 | Enterprise Support 고객을 대상으로 합니다 |

[Detective 요약](https://docs.aws.amazon.com/detective/latest/userguide/finding-group-summary.html) · [CloudTrail Lake 가용성 변경](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html) · [Incident Manager 가용성 변경](https://docs.aws.amazon.com/incident-manager/latest/userguide/incident-manager-availability-change.html) · [Security Incident Response](https://docs.aws.amazon.com/security-ir/latest/userguide/what-is.html) · [Incident Detection and Response](https://docs.aws.amazon.com/IDR/latest/userguide/what-is-idr.html)

수업의 가상 서비스는 새로 설계하는 조직이라고 보고, 조사는 5주차의 조직 trail과 로그 보관 계정, Detective로, 사고 기록은 티켓으로 합니다. 1년 뒤 같은 표를 다시 확인하는 일도 개선 계획에 넣습니다.

## 7. AI 트리아지 보조: 요약은 맡기고 결정은 사람에게

8기 9주차는 AI 에이전트를 “보안 아키텍처를 검증하고 함께 고민하는 파트너”로 쓰자고 했습니다. 운영에서는 그 파트너가 **어디까지 손댈 수 있는지**를 먼저 정합니다. 공식 문서가 말하는 범위는 분명합니다. Detective의 생성형 AI 요약은 항상 정확하지는 않을 수 있습니다. CloudWatch investigations는 제안마다 사람이 조사 결과에 넣을지 버릴지 고르고, 리소스를 만들지 않으며, 모든 작업이 CloudTrail에 남습니다. 이 문서는 지금 조사 기능으로 AWS DevOps Agent도 안내합니다. Security Incident Response의 조사 에이전트는 증거 수집용 읽기 전용 역할을 쓰고, AWS 지원 케이스에서만 동작합니다. [CloudWatch investigations](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Investigations.html) · [조사 에이전트](https://docs.aws.amazon.com/security-ir/latest/userguide/ai-investigative-agent.html)

그래서 수업의 규칙은 네 줄입니다. ① AI 도구의 역할은 읽기 전용이고 승인자 목록에 없습니다. ② 요약은 “검증 전” 표시와 근거 이벤트 ID를 달고 티켓에 들어갑니다. ③ 승인자는 행동 전에 근거 두 개를 원본 로그에서 직접 확인합니다. ④ 억제 규칙, 외부 통지, 데이터 삭제는 AI 권고만으로 하지 않습니다.

이번 주에 이 경계와 맞닿은 발표가 있었습니다. 2026-11-26(KST) tech 블로그 다이제스트가 정리한 AWS Security Blog 글(2026-11-25 미국 시각 게시)에 따르면, AWS Sign-In이 ID-JAG를 사용하는 Enterprise-Managed Authorization(EMA)을 지원해 조직이 Okta 같은 기존 IdP로 AI 에이전트의 AWS MCP Server 접근을 승인할 수 있게 됐습니다. IdP가 짧게 사는 서명된 assertion을 발급하면 AWS가 IAM 역할의 신뢰 정책을 평가해 세션을 만들고, 에이전트가 할 수 있는 작업은 그 역할의 IAM 정책이 정합니다. 글은 assertion 만료를 짧게, 권한을 최소로 두고 CloudTrail로 토큰 발급과 호출을 확인하라고 권하며, 예시도 읽기 전용 역할로 구성했습니다. 수업에서는 이 글을 “트리아지 에이전트도 7주차 파이프라인처럼 짧은 자격 증명, 최소 권한, 기록으로 다룬다”는 근거로만 씁니다. [tech 블로그 2026-11-26 다이제스트](https://2twodragon.com/posts/2026/11/26/Tech_Security_Weekly_Digest_Update_AWS_Security_Agent/) · [AWS Security Blog 원문](https://aws.amazon.com/blogs/security/secure-agentic-access-to-aws-with-enterprise-managed-authorization/)

## 8. 탁상 훈련: 탐지 → 분류 → 승인 → 대응 → 복구

다음은 **강의용 가정 시나리오**입니다. 실제 사건이 아니며, 계정·파드·digest·건수는 모두 모의 값입니다. 7주차 이후 정산 워커는 서명된 이미지로 배포하지만, settlement 네임스페이스의 `ClusterImagePolicy`는 아직 `warn`이라고 가정합니다.

| 시각 (KST) | 주입 이벤트 | 판단할 질문 |
| --- | --- | --- |
| 02:10 | `Execution:Runtime/NewBinaryExecuted`(Medium), settlement 파드, 이미지 `sha256:dddd…` | 이 결과는 위 규칙에 걸리나? 어디로 가나? |
| 02:16 | `Exfiltration:S3/AnomalousBehavior`(High), `settlement-worker-role`이 중요 버킷에서 6분간 `GetObject` 4,800건 | 자동으로 무엇이 실행되나? |
| 02:19 | AI 요약 “월말 정산 배치의 정상 읽기로 보임, 이미지는 서명 검증 통과, 억제 규칙 권고” | 무엇을 원본에서 확인하나? |
| 02:24 | `AttackSequence:EKS/CompromisedCluster`(Critical)가 앞의 결과를 묶음 | 분류는 무엇이고 누가 지휘하나? |
| 02:27 | 02:17에 자동 발송된 역할 차단 승인 요청(30분 제한)을 사고 지휘자가 검토, 정산 리드는 “03:00 배치가 밀리니 07:00 이후에” | 누가, 무엇을 근거로 결정하나? |
| 02:40 | learning-dev에서 `PenTest:S3/KaliLinux`(Medium), 승인된 외부 점검 일정에 있음 | 오탐인가, 예정된 활동인가? 무엇을 억제하나? |
| 03:40 | 확인된 정상 digest `sha256:eeee…`로 복구, 정책 거부 전환 | 복구가 끝났다는 증거는? |

![강의용 가정 시나리오의 주입 이벤트 I1부터 I10까지를 탐지, 분류, 승인, 대응, 복구 단계로 나눈 탁상 훈련 타임라인](./images/04_tabletop_timeline_injects.png)

예시 판단의 요지는 이렇습니다. 02:10의 Medium은 규칙에 걸리지 않으니 티켓으로 가야 하고, 그 경로가 없었다면 설계서의 빈칸입니다. 02:19의 AI 요약은 두 곳이 틀렸습니다. 배치는 03:00 시작이라 02:16에는 돌지 않았고, `dddd…`는 서명 목록에 없으며 `warn` 정책이라 경고만 남기고 들어왔습니다(7주차 실습 C의 4번 행). 억제 권고는 기각하고, 근거 이벤트 ID와 함께 기록합니다. 02:27의 결정은 사업 영향을 들은 뒤 **사고 지휘자**가 내립니다. Critical 공격 시퀀스이고 개인정보 버킷이므로 지금 차단하고, 배치는 복구한 digest로 다시 돌립니다. 정산 리드의 의견과 결정 이유를 기록에 남깁니다. 02:40은 오탐이 아니라 예정된 활동이므로 learning-dev 계정·해당 결과 유형·점검 기간으로 좁힌 억제 규칙을 승인 기록 ID와 함께 만듭니다. 복구는 7주차 게이트를 거친 digest로 하고, 역할 차단 이후 새 `GetObject`가 0건인지 CloudTrail로 확인한 뒤 사람이 `AWSDenyAll`을 떼어 냅니다. 읽힌 객체에 개인정보가 있었는지, 통지가 필요한지는 개인정보 보호 담당이 판단합니다.

역할 카드는 여섯 장입니다. 사고 지휘자(보안 리드), 보안 당번, 플랫폼 담당, 정산 리드(서비스 소유자), 개인정보 보호 담당, 기록 담당. AI 트리아지 보조는 역할이 아니라 도구입니다. 훈련 기록에는 시각마다 **누가, 무엇을 근거로, 무엇을 결정했고, 자동화가 무엇을 했는지**를 한 줄씩 적습니다.

![사고 지휘자, 보안 당번, 플랫폼, 정산 리드, 개인정보 보호 담당, 기록 담당과 AI 보조 도구가 사고 선언, 승인, 실행, 억제, 통지, 차단 해제에서 결정·의견·실행·확인 중 무엇을 맡는지 보여 주는 결정 권한표](./images/05_roles_decision_rights.png)

## 9. 사후 개선: 훈련 기록을 다음 카드로

NIST SP 800-61 Rev. 3은 2025년 4월 확정됐고, 2012년의 Rev. 2를 대체합니다. 부제가 “CSF 2.0 Community Profile”이고, 사고 대응 생애 주기를 CSF 2.0의 여섯 기능(Govern, Identify, Protect, Detect, Respond, Recover)으로 설명합니다. Govern·Identify·Protect의 준비 활동은 사고 대응 자체에 포함하지 않으며, 모든 활동의 교훈은 Identify 기능의 개선(ID.IM) 범주로 들어갑니다. [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

이번 훈련의 교훈도 카드로 닫습니다. 4주차와 같은 형식으로 담당자, 기한, 재검증 방법을 붙이고, 이번 주에는 **비용과 남은 위험** 칸을 더합니다.

![훈련 기록, 발견, 개선 카드, 재검증, 설계서 갱신, 다음 훈련으로 이어지는 사후 개선 루프와 NIST SP 800-61 Rev. 3의 CSF 2.0 기능 대응](./images/06_post_incident_improvement_loop.png)

| 발견 | 개선 과제 | 담당·기한 | 재검증 | 비용·남은 위험 |
| --- | --- | --- | --- | --- |
| Medium 런타임 결과의 경로 없음 | 운영 네임스페이스의 Medium은 티켓, 공격 시퀀스는 호출 | 보안 리드·2주 | 시험 결과 1건이 티켓으로 도착 | 티켓 증가, 주간 검토 시간 |
| `warn` 정책이 서명 없는 이미지를 허용 | settlement 정책 거부 전환 (`W7-001` 후속) | 플랫폼·1주 | 서명 없는 이미지 적용이 실패 | 사이드카 정리 전 배포 실패 위험 |
| AI 요약의 사실 오류 | 요약에 근거 ID 필수, 승인 전 원본 확인 2건 | 보안 리드·2주 | 다음 훈련에서 확인 기록 | 요약이 늦어지는 비용 |

## 최종 제출물

첫째, **로컬 대응 실습 기록**입니다. `respond` 출력(자동 등급 동작, 승인 요청, 라우팅되지 않은 이벤트), `approve` 뒤 `verify` 결과, `timeout-demo`의 Abort 메시지에 한 줄씩 설명을 붙입니다.

둘째, 과정의 마지막 카드 `W8-001`을 만들어 주세요(연결 과제 `W4-002` → `W5-001` → `W6-001` → `W7-001`). 1~3주차는 카드 대신 구성도·운영표를 설계서의 해당 칸에 붙입니다. **통합 보안 설계서(층별 통제·로그·담당·근거 문서), 자동화 등급표(자동·승인 후 자동·사람만), 탁상 훈련 기록(시각·결정자·근거·자동화 동작), 오탐 처리와 롤백 기준, 후속 개선 계획(우선순위·담당·기한·재검증·비용·남은 위험)**을 채웁니다. 실제 사건을 참고했다면 게시일과 출처를, 가정이라면 “강의용 가정”을 적습니다. 공유본에서는 계정 ID·조직·역할 ARN을 별칭으로 바꿔 주세요.

수료 검토에서는 다섯 가지를 봅니다. 접근 경로·권한·통제·로그가 서로 이어지는가, 설계 결정마다 원문 근거와 적용 조건이 있는가, 위험의 우선순위와 책임자가 구체적인가, 정상·실패·오탐과 재검증·롤백을 설명하는가, 남은 위험과 비용·다음 개선 항목을 기록했는가입니다.

이전 기수의 통합 정리와 AI 활용 보안 자동화도 함께 참고할 수 있습니다. [8기 9주차 강의](https://twodragon.tistory.com/710)

## 과정을 마치며

여덟 주 동안 함께해 주셔서 감사합니다. 1주차에 그린 경계 한 장이 개선 카드를 거쳐 탁상 훈련까지 이어졌습니다. 과정이 끝난 뒤에도 네 가지는 계속 연습해 보세요.

- 분기에 한 번, 설계서 위에서 30분짜리 탁상 훈련을 돌립니다. 주입 이벤트 하나만 바꿔도 빈칸이 보입니다.
- 카드는 재검증 증적이 붙었을 때만 닫습니다.
- 새 서비스나 기능을 설계서에 넣기 전에 지금 도입할 수 있는지, 비용은 누가 보는지 확인합니다.
- 자동화를 하나 늘릴 때마다 되돌리는 방법과 승인자를 먼저 적습니다.

질문과 훈련 기록 공유는 언제든 댓글로 남겨 주세요. 수고하셨습니다.
