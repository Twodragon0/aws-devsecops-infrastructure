안녕하세요, **Twodragon**입니다. 😃

이번 2주차에는 **AWS 자원을 어디에 배치하고, 누가 접근하며, 데이터를 어떻게 보호하고, 이상 징후를 어떻게 발견할지**를 하나의 아키텍처로 연결해 보겠습니다.

올해는 여기에 한 가지 질문을 더해보려 합니다. **“클라우드 콘솔에서 클릭하는 인스턴스의 실제 기반은 무엇일까요?”** 데이터센터와 CPU·GPU를 잠깐 살펴보면 가용성, 성능, 비용을 함께 보는 인프라·DevOps 관점이 선명해집니다.

## 📌 2주차 목차

1. **인프라의 물리적 기반:** 데이터센터·리전·가용 영역
2. **컴퓨팅 자원 선택:** CPU·GPU와 운영·비용
3. **네트워크 보안:** VPC·서브넷·보안 그룹
4. **접근 제어:** IAM 역할·EC2·Session Manager
5. **데이터 보호와 탐지:** S3·GuardDuty
6. **FinOps:** 네트워크·컴퓨팅·로그 비용 확인
7. **이전 기수 2주차 요약과 실습 체크리스트:** 설계부터 검증·자원 정리까지

> 이번 글의 중심은 **AWS 보안 아키텍처(VPC·IAM·S3·GuardDuty)**입니다. 데이터센터·CPU·GPU는 올해 더하는 인프라·DevOps 연결 주제입니다.

### ⏱️ 온라인 강의 학습 흐름

| 순서 | 집중할 내용 | 화면에서 확인할 결과 |
| :--- | :--- | :--- |
| ① 인프라와 컴퓨팅 | AZ 장애 도메인, CPU·GPU 선택 | 다중 AZ 배치와 인스턴스 선택 이유 |
| ② AWS 네트워크 | VPC·서브넷·라우팅·SG/NACL | 허용할 통신 경로를 표시한 구성도 |
| ③ 접근과 데이터 | IAM 역할·SSM·S3 | 최소 권한·접속 기록·비공개 버킷 |
| ④ 탐지와 비용 | GuardDuty·EventBridge·FinOps | 샘플 Finding 알림과 비용 점검표 |

각 블록은 **20분 집중 설명과 5분 휴식**을 기준으로 구성했습니다. 실제 실습 시간은 환경 준비와 질문에 맞춰 조정할 수 있습니다.

---

## 1. 클라우드 아래의 데이터센터: 장애 도메인을 먼저 보자 🏢

클라우드도 결국 전력, 냉각, 네트워크, 서버가 필요한 물리적 인프라 위에서 동작합니다. AWS에서 **리전(Region)**은 지리적으로 분리된 영역이고, 리전 안의 **가용 영역(AZ)**은 서로 격리된 위치입니다. 하나의 AZ는 전력과 네트워크가 이중화된 **하나 이상의 데이터센터**로 구성됩니다. 따라서 *AZ = 데이터센터 한 동*으로 외우면 설계 판단이 틀어질 수 있습니다. [AWS 리전·AZ 공식 설명](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions-availability-zones.html)

[##_Image|kage@dn1yOa/dJMcab7kA1A/AAAAAAAAAAAAAAAAAAAAANT2t7y8HPr4f3-UE6wmMVBq3LnHtVF5W1GJ7qP5W02V/img.png|alignCenter|width="100%"|_##]

> 💡 **실무 포인트:** 중요한 서비스의 인스턴스를 한 AZ에만 두면 그 AZ의 장애가 서비스 장애로 이어질 수 있습니다. 여러 AZ에 워크로드를 나누고, 로드 밸런서와 데이터 계층의 장애 대응 방식까지 함께 설계해야 합니다. 다중 AZ라는 이름만 붙였다고 자동으로 복구되는 것은 아닙니다.

이 물리적 관점은 DevOps 운영에도 이어집니다. 배포 전에는 “어느 AZ에 몇 대가 배치되는가”, 장애 훈련에서는 “한 AZ를 잃어도 요청을 처리하는가”, 비용 검토에서는 “분산에 따른 네트워크·중복 자원 비용이 얼마인가”를 확인합니다.

## 2. CPU와 GPU: 인스턴스 선택도 아키텍처 결정이다 ⚙️

**CPU**는 웹 서버, API, 데이터 처리처럼 다양한 작업을 처리하는 기본 컴퓨팅 자원입니다. **GPU**는 많은 연산을 병렬로 처리하는 데 강점이 있어 AI 학습·추론, 렌더링 등 특정 작업에서 활용합니다. 모든 서비스에 GPU가 필요한 것은 아닙니다. 병목이 CPU, 메모리, 스토리지 I/O, 네트워크 중 어디에 있는지 측정한 뒤 선택해야 합니다. [EC2 GPU 인스턴스 안내](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configure-gpu-instances.html)

AWS EC2의 인스턴스 계열을 보면 **M은 범용, C는 컴퓨팅 최적화, G는 그래픽 집약형, P는 GPU 가속형**입니다. 이름보다 중요한 것은 실제 워크로드의 성능 목표와 운영 조건입니다. [EC2 인스턴스 이름 규칙](https://docs.aws.amazon.com/ec2/latest/instancetypes/instance-type-names.html)

| 운영 질문 | CPU 중심 서비스 | GPU 사용 서비스 |
| :--- | :--- | :--- |
| 무엇을 확인할까? | CPU 사용률·메모리·응답 시간 | GPU 사용률·메모리·드라이버 호환성 |
| 배포 전 점검 | 인스턴스 크기와 오토스케일링 | 드라이버·컨테이너 이미지·지원 AZ와 할당량 |
| 비용 점검 | 유휴 인스턴스와 과대 사양 | 유휴 GPU와 실습 후 종료 여부 |

GPU 인스턴스에서는 드라이버 구성이 필요할 수 있고, 인스턴스 유형의 **리전·AZ 가용성 및 계정 할당량**도 배포 전에 확인해야 합니다. 특히 실습용 인스턴스를 켜둔 채 잊지 않도록 종료 절차와 예산 알림을 함께 정하세요. CPU·GPU 선택은 성능 문제이면서 **재현 가능한 배포와 FinOps의 문제**이기도 합니다.

이번 주에는 인스턴스 선택의 기준을 익힌 뒤, 아래 **FinOps 절에서 사용 시간과 데이터 이동 비용**까지 함께 확인합니다. ISMS-P 기반 보안 감사는 이후 주차에서 더 깊이 다룹니다.

---

## 3. VPC: 어디에 놓고 어떤 경로로 통신할까? 🌐

이제 물리적 기반 위에 **VPC의 논리적 네트워크**를 설계합니다. 이번에는 정의를 외우기보다 실제 요청과 운영 접속의 경로를 따라가 보겠습니다.

[##_Image|kage@bldCnD/dJMcaik6cMC/AAAAAAAAAAAAAAAAAAAAAIlhlLf0Qg-vaavNvP1qu9rSBKm8-0otzqlefwo8jWyC/img.png|alignCenter|width="100%"|_##]

그림의 **ALB 노드와 NAT Gateway는 각 AZ의 퍼블릭 서브넷**, 애플리케이션과 DB는 **프라이빗 서브넷**에 둔 예시입니다. 앱은 두 AZ에 분산하고 DB는 Primary/Standby 복구 구조로 표시했습니다. AWS의 [프라이빗 서브넷·NAT 예시](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html)도 두 AZ의 ALB·NAT·애플리케이션 배치를 설명합니다. 실제 서비스에서는 로드 밸런서 대상 그룹, DB 장애 전환, AZ별 라우팅을 각각 점검합니다.

### 🆕 2026 네트워크 자료로 다시 보기: AZ별 NAT와 Regional NAT

[8기 2주차 글의 AWS Summit Korea 2022 네트워크 이미지](https://twodragon.tistory.com/702)는 VPC·서브넷·보안 경계를 익히는 데 유용합니다. 9기에는 같은 구조를 실제 **아웃바운드 경로와 비용 선택**까지 읽어 보겠습니다. 위 그림은 AZ마다 NAT Gateway를 둔 설계입니다. AWS는 2025년 11월 **Regional NAT Gateway**를 발표했고, [공식 사용 설명서의 두 구성 비교도](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)는 현재 선택지를 더 명확하게 보여줍니다. 아래 AWS 공식 그림에서 두 경로를 비교해 보세요. [출시 설명](https://aws.amazon.com/blogs/networking-and-content-delivery/introducing-amazon-vpc-regional-nat-gateway/)

![AWS 공식 문서의 AZ별 NAT Gateway와 Regional NAT Gateway 비교도](https://docs.aws.amazon.com/images/vpc/latest/userguide/images/rnat.drawio.png)

| 선택지 | 네트워크 구성 | 운영·비용에서 확인할 점 |
| :--- | :--- | :--- |
| **AZ별 NAT** | 각 AZ의 퍼블릭 서브넷에 NAT를 두고 프라이빗 서브넷의 기본 경로를 해당 AZ의 NAT로 지정 | AZ별 장애 경계와 교차 AZ 전송을 관리한다. NAT 개수에 따른 사용 시간·처리량을 확인한다. |
| **Regional NAT** | VPC에 하나의 NAT Gateway ID를 만들고 워크로드가 있는 AZ로 처리 지점을 자동 확장. NAT를 위한 퍼블릭 서브넷이 필요하지 않음 | 구성요소와 라우트 관리가 단순해진다. 새 AZ 확장 직후에는 최대 60분 동안 다른 AZ에서 트래픽을 처리할 수 있어 교차 AZ 경로를 확인한다. |
| **S3 Gateway Endpoint** | 같은 리전 S3 요청은 해당 엔드포인트로 라우팅 가능 | NAT를 거치지 않는 경로를 검토한다. 엔드포인트 추가 사용 요금은 없지만 S3 자체 요금은 별도다. |

**Regional NAT가 항상 저렴한 것은 아닙니다.** 서울 리전의 지원 상태, NAT 사용 시간·처리량·데이터 전송, 프라이빗 NAT 필요 여부를 [AWS VPC 요금표](https://aws.amazon.com/ko/vpc/pricing/)와 콘솔에서 확인하세요. 기존 NAT에서 전환할 때는 연결이 재설정될 수 있어 점검 창이 필요합니다. [AWS 공식 전환 안내](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)

다중 VPC·다중 계정까지 확장하면 인터넷 경계를 중앙에서 관리하는 방식도 있습니다. [2026년 AWS의 VPC Block Public Access 기반 DMZ 구성도](https://aws.amazon.com/blogs/networking-and-content-delivery/enhanced-security-with-dmz-architecture-using-amazon-vpc-block-public-access/)는 심화 자료로 살펴보세요. 이번 2주차 실습에서는 먼저 **ALB → 앱 → DB 인바운드**와 **앱 → NAT/엔드포인트 아웃바운드**를 분리해서 설명하는 데 집중합니다.

1. **서브넷:** 인터넷에서 들어오는 요청을 받는 로드 밸런서와 내부 애플리케이션·DB의 배치를 구분합니다. 서브넷이 퍼블릭인지 여부는 단순한 이름이 아니라 라우팅과 리소스의 공인 IP 설정에 달려 있습니다.
2. **보안 그룹과 NACL:** 보안 그룹은 연결 상태를 추적하는 규칙, NACL은 서브넷 경계의 상태 비추적 규칙입니다. 필요한 통신만 허용하고 경로를 다이어그램으로 확인합니다.
3. **VPC 엔드포인트:** S3나 Systems Manager 등 지원 서비스에 사설 경로로 접근할 수 있습니다. 필요한 엔드포인트 유형과 서비스별 정책, DNS 설정을 함께 검토합니다.

AWS는 **보안 그룹을 주된 네트워크 접근 제어**, NACL을 필요한 경우 서브넷 수준의 보조 통제로 설명합니다. 보안 그룹은 상태를 추적하여 허용된 요청의 응답을 자동으로 허용하지만, NACL은 반환 트래픽 규칙도 확인해야 합니다. [AWS VPC 보안 가이드](https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html)

| 경계 | 허용할 통신 예시 | 확인할 설정 |
| :--- | :--- | :--- |
| 인터넷 → ALB | HTTPS 443 | ALB 보안 그룹·리스너 |
| ALB → 애플리케이션 | 지정된 애플리케이션 포트 | EC2 보안 그룹의 출발지 지정 |
| 애플리케이션 → DB | 지정된 DB 포트 | DB 보안 그룹·프라이빗 배치 |
| 애플리케이션 → AWS 서비스 | 필요한 서비스만 | 엔드포인트 유형·정책·DNS |

반복해서 관리하는 네트워크 허용 목록은 **보안 그룹을 매번 수동 수정하는 대신 Prefix List나 자동화**로 관리할 수 있습니다. 다만 허용 범위를 넓히는 자동화가 되지 않도록 변경 이력과 검증 절차를 함께 둡니다.

> ✅ **설계 질문:** 사용자 → 로드 밸런서 → 애플리케이션 → DB의 각 구간에서 허용할 출발지, 목적지, 포트를 설명할 수 있나요?

## 4. IAM과 EC2: 누가 접속하고 무엇을 할 수 있을까? 🔑

IAM에서는 **사람의 접근 권한**과 **워크로드의 접근 권한**을 분리합니다. 운영자는 MFA가 적용된 계정으로 필요한 역할을 맡고, EC2에는 장기 액세스 키를 파일로 넣기보다 필요한 권한만 부여한 **IAM 역할**을 연결합니다. 명시적 거부가 있으면 허용 정책보다 우선합니다.

정책을 읽을 때는 **주체(Principal)·작업(Action)·자원(Resource)·조건(Condition)**을 함께 확인합니다. 예를 들어 S3 읽기 권한이 필요하다면 모든 버킷에 대한 `s3:*` 대신 필요한 버킷과 작업만 지정합니다. MFA·접속 IP 조건, KMS와 Secrets Manager의 태그 기반 권한 제어는 심화 사례로 살펴볼 수 있습니다.

서버 관리에는 **AWS Systems Manager Session Manager**를 고려할 수 있습니다. 요건이 갖춰지면 인스턴스에 인터넷 공개 SSH 포트를 열지 않고 세션을 시작할 수 있습니다. 단, SSM Agent, 인스턴스 역할, 서비스로 나가는 네트워크 경로가 필요합니다. 시퀀스 그림의 **Agent 아웃바운드 채널은 접속 요청 전에 준비**되는 경로입니다. [AWS Session Manager 안내](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

감사 기록은 두 층으로 구분합니다. **CloudTrail은 세션 시작·종료 같은 API 호출**을 확인하는 데 쓰고, **세션 명령·출력 내용은 CloudWatch Logs 또는 S3 로깅을 별도로 설정**해야 합니다. 포트 포워딩이나 SSH를 통한 세션의 내용은 Session Manager 세션 로그에 남지 않습니다. [AWS Session Manager 로깅 문서](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)

[##_Image|kage@bg9GEL/dJMcadjSh0G/AAAAAAAAAAAAAAAAAAAAAE3jsbEyBSfbOXE7OsG05chXoy2XqzyePg-YapoPNONg/img.png|alignCenter|width="100%"|_##]

> 🛠️ **실습 흐름:** EC2에 최소 권한 역할 연결 → Session Manager 접속 확인 → 보안 그룹의 불필요한 SSH 인바운드 제거 → 세션 로그 설정과 기록 확인.

## 5. S3와 GuardDuty: 데이터 보호에서 탐지까지 📦🛡️

S3 버킷은 **공개 접근 차단**을 기본으로 두고, 실제 접근 주체만 IAM·버킷 정책으로 허용합니다. 저장 데이터의 기본 암호화와 전송 중 TLS를 확인하고, 복구 요구사항에 맞춰 버전 관리와 Object Lock을 검토합니다. **버전 관리는 이전 버전 복구에, Object Lock은 정해진 보존 기간의 변경·삭제 방지에** 쓰입니다. 목적과 보존 기간 없이 둘을 무조건 켜는 방식은 피합니다. [AWS S3 접근 제어 문서](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html)

방어 설정을 마쳤다면 **탐지**도 필요합니다. Amazon GuardDuty는 기본적으로 CloudTrail 관리 이벤트, EC2의 VPC 흐름 로그, Route 53 Resolver DNS 쿼리 로그 등 기반 데이터 소스를 분석해 의심스러운 활동을 찾습니다. GuardDuty가 이러한 데이터를 분석한다는 것과, 조사·보존을 위해 사용자가 로그를 직접 수집하도록 설정했다는 것은 별개입니다. [AWS GuardDuty 데이터 소스 문서](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_data-sources.html)

이번 그림은 S3 데이터 접근 탐지를 명확히 보여주기 위해 **GuardDuty S3 Protection을 활성화한 경우**를 따로 그렸습니다. 이 기능은 S3 객체 수준의 API 데이터 이벤트를 분석하며, 사용자가 CloudTrail의 S3 데이터 이벤트 로깅을 별도로 켜야 동작하는 것은 아닙니다. 활성화 여부와 사용량에 따른 비용을 확인하고, Finding이 나오면 담당자가 실제 사건인지 검토합니다. [AWS GuardDuty S3 Protection](https://docs.aws.amazon.com/guardduty/latest/ug/s3-protection.html)

> **혼동 주의:** S3 API의 이상 접근을 찾는 **S3 Protection**과 업로드 객체의 악성코드를 검사하는 **Malware Protection for S3**는 목적이 다릅니다. 후자는 [AWS Security Blog의 업로드 검사 아키텍처](https://aws.amazon.com/blogs/security/using-amazon-guardduty-malware-protection-to-scan-uploads-to-amazon-s3/)에서 별도 사례로 확인할 수 있습니다.

[##_Image|kage@b5y9wh/dJMcah0EHtz/AAAAAAAAAAAAAAAAAAAAAPrYk6WBX2rGDzKPuY2QoskuRaH-2-jL0DnnvUPLmqnC/img.png|alignCenter|width="100%"|_##]

> 💡 **DevSecOps 연결:** 탐지 결과를 사람이 콘솔에서만 확인하면 대응이 늦어질 수 있습니다. EventBridge 규칙과 Lambda 같은 자동화로 **알림·티켓 생성**까지 연결하고, 격리나 권한 변경 같은 조치는 오탐과 영향 범위를 검토해 별도 승인 조건을 정합니다.

GuardDuty의 **샘플 Finding**은 실제 공격을 만들지 않고도 EventBridge 규칙과 알림 전달을 점검하는 데 쓸 수 있습니다. [AWS 샘플 Finding 안내](https://docs.aws.amazon.com/guardduty/latest/ug/sample_findings.html)

## 6. FinOps: 안전한 아키텍처의 비용도 설명할 수 있을까? 💰

보안 구성은 운영 비용과 함께 설계해야 합니다. 특히 프라이빗 서브넷의 외부 통신 경로, AZ 간 데이터 이동, GPU 인스턴스 사용 시간은 실습 단계부터 살펴볼 만한 지점입니다.

[##_Image|kage@cMGKJH/dJMcajj3iiZ/AAAAAAAAAAAAAAAAAAAAAIhFpRwNDUEb_3HsG-ilDIO-fkPrBUEn1kPiOl20F3QQ/img.png|alignCenter|width="100%"|_##]

| 비용 지점 | 무엇을 확인할까? | 2주차 실습에서 할 일 |
| :--- | :--- | :--- |
| EC2·GPU | 실행 시간, 인스턴스 유형, 유휴 자원 | 실습 종료 후 종료 상태 확인 |
| NAT Gateway | 가동 시간과 처리한 데이터량 | 어떤 트래픽이 NAT를 통과하는지 점검 |
| AZ 간 전송 | 앱·DB·NAT 경로의 교차 AZ 트래픽 | 가용성과 비용의 선택 기록 |
| S3·로그 | 저장량, 요청, 보존 기간 | 로그 목적과 보존 정책 정리 |

AWS 문서에 따르면 NAT Gateway는 **사용 가능 시간과 처리 데이터량**에 따라 과금되며, 교차 AZ 경로가 많은 경우 데이터 전송 비용도 함께 살펴봐야 합니다. S3에 대한 **Gateway VPC Endpoint는 추가 사용 요금 없이** NAT 경로를 대체할 수 있지만, Interface Endpoint는 별도 요금 구조이므로 무조건 저렴하다고 가정하지 않습니다. [NAT Gateway 요금 설명](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html) · [S3 Gateway Endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)

아래 그림은 같은 리전의 S3 요청을 **다른 AZ의 NAT Gateway를 거쳐 보내는 예시**와 **S3 Gateway Endpoint로 보내는 예시**를 비교합니다. 왼쪽에서는 NAT 가동 시간·처리량과 교차 AZ 데이터 전송을 점검해야 합니다. 오른쪽의 Gateway Endpoint는 추가 사용 요금이 없지만, **S3 자체 요금과 실제 트래픽 구성은 여전히 확인**해야 합니다. 정확한 절감액은 리전별 요금과 사용량에 따라 계산하세요. [AWS VPC 요금 예시](https://aws.amazon.com/vpc/pricing/) · [S3 Gateway Endpoint 공식 문서](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)

[##_Image|kage@bDGcyj/dJMcadDOWYd/AAAAAAAAAAAAAAAAAAAAAI_EZVmOexFuhheI7TOyjVR2ZN7FD7pBaLyn2MijIqd4/img.png|alignCenter|width="100%"|_##]

개발자 입장에서는 **관측 → 추천 검토 → 작은 변경 → 성능·비용 재검증** 순서가 실용적입니다. 이는 [FinOps Foundation의 Inform·Optimize·Operate 반복 과정](https://www.finops.org/framework/phases/)을 실습에 맞춰 풀어 쓴 것입니다. Cost Explorer에서 서비스·태그별 사용 추세를 보고, **Cost Optimization Hub와 Compute Optimizer**의 유휴 자원·크기 조정 추천을 검토합니다. AWS의 [비용 최적화 실무 블로그](https://aws.amazon.com/blogs/aws-cloud-financial-management/optimize-your-aws-spend-with-new-cost-savings-features-in-aws-trusted-advisor/)도 추천을 한곳에서 검토하는 흐름을 소개합니다. 추천 절감액은 추정치이므로 변경 후 응답 시간과 실제 청구 추세를 다시 확인해야 합니다. [AWS Cost Optimization Hub](https://docs.aws.amazon.com/cost-management/latest/userguide/cost-optimization-hub.html)

외부 [CloudZero의 VPC 비용 분석](https://www.cloudzero.com/blog/amazon-vpc-pricing/)도 VPC 자체보다 NAT, 데이터 전송, 공인 IPv4, 엔드포인트 같은 **연결 요소가 비용을 만든다**는 점을 강조합니다. 이 글의 예시 단가를 서울 리전 요금처럼 적용하지 말고, 실제 리전의 [AWS 공식 요금표](https://aws.amazon.com/vpc/pricing/)로 다시 계산하세요.

마지막으로 **AWS Budgets에 알림 임계값을 설정**해 봅시다. 예산 알림은 비용을 자동으로 막는 장치가 아니므로 실습 자원 종료 확인과 함께 운영합니다. [AWS Budgets 설정](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)

## 7. 이전 기수 2주차에서 이어받은 내용과 실습 체크리스트 ✅

이번 원고를 준비하며 [8기 2주차](https://twodragon.tistory.com/702)와 [7기 2주차](https://twodragon.tistory.com/672) 강의 글을 다시 살펴보았습니다. 핵심만 압축하면 다음과 같습니다.

| 이전 기수 | 2주차에 강조한 내용 | 9기에서 이어갈 질문 |
| :--- | :--- | :--- |
| 7기 | VPC·IAM·EC2/SSM·S3·GuardDuty를 서비스별로 이해하고 보안 설정 실습 | 실제 요청 경로에서 각 통제가 어디에 걸리는가? |
| 8기 | VPC부터 GuardDuty까지 연결하고 Control Tower·Identity Center로 다중 계정 운영까지 확장 | 설정 결과를 어떻게 검증하고 운영 절차로 연결할까? |

즉, 이전 기수의 서비스 소개를 길게 반복하기보다 **네트워크 구성도 한 장과 접속 시퀀스 한 장으로 설명·검증하는 것**을 이번 9기 학습 목표로 잡겠습니다. 이전 기수 영상 아카이브는 멘티 채널의 주차별 자료실 안내를 참고해 주세요.

### 🛠️ 실습 체크리스트

- [ ] VPC·서브넷·라우팅을 그려서 퍼블릭/프라이빗 통신 경로를 설명한다.
- [ ] EC2에 최소 권한 IAM 역할을 연결하고 Session Manager 접속을 확인한다.
- [ ] S3 버킷의 공개 접근 차단, 암호화, 접근 정책을 확인한다.
- [ ] GuardDuty 탐지 결과의 담당자와 알림 경로를 정하고, 제공되는 샘플 결과로 흐름을 확인한다.
- [ ] NAT·AZ 간 전송·GPU 사용 시간의 비용 발생 지점을 구성도에 표시한다.
- [ ] CPU/GPU 인스턴스의 성능·비용 기준을 기록하고, 실습 자원을 종료한다.

이번 주의 핵심은 **데이터센터의 장애 도메인 → 컴퓨팅 자원 선택 → VPC 배치 → IAM 접근 → S3 보호 → GuardDuty 탐지**를 하나의 운영 흐름으로 보는 것입니다. 보안 설정을 각각 외우는 것보다, 서비스가 실제로 어디서 돌아가고 누가 어떤 경로로 접근하는지 설명할 수 있어야 합니다.

9기 여러분, 이번 주에는 **보안·가용성·비용을 한 장의 아키텍처에서 함께 설명하는 연습**을 해보세요. 다음 주에는 ISMS-P 관점의 심화 점검으로 이어가겠습니다. 질문은 댓글로 남겨주세요! 🙌

---

### 📚 함께 읽기

- [8기 2주차: VPC부터 GuardDuty까지](https://twodragon.tistory.com/702)
- [7기 2주차: AWS 아키텍처와 보안 이론](https://twodragon.tistory.com/672)
- [AWS Architecture Icons: 구성도에 사용한 공식 서비스 아이콘](https://aws.amazon.com/architecture/icons/)
