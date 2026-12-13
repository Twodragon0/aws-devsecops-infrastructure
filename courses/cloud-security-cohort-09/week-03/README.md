# 클라우드 시큐리티 9기 3주차 원고

- 원고: `post.md`
- 게시용 이미지: `images/01_*.png`부터 `images/05_*.png`까지 5개 (01–04는 1800×1013, 05는 1800×2100)
- 편집용 원본: `diagrams/00_week3_all_in_one.drawio`와 개별 draw.io 5개, `images/*.svg`
- 이미지 재생성: `python3 courses/cloud-security-cohort-09/week-03/scripts/build_diagrams.py` (`aws-devsecops-infrastructure` 저장소 루트에서 실행)
- 주제: AWS 보안 설정·탐지·감사 근거, Security Hub CSPM·Prowler·Config·Inspector 통합 조사, FinOps 비용 가시성, CloudFormation·Terraform 변경 검토
- 상태: 강의 주제에 맞춘 **초안**. 2026-11-06 서울 리전의 실습 셋업과 ECR Finding을 확인했으며, 강의 일정은 미확인

실습 조회 결과는 `ecr_inspector_lab_result.md`와
`s3_access_analyzer_investigation_card.md`에 기록했습니다.
2026-11-07 강의 후 Inspector의 **ECR 스캔 유형을 비활성화할 예정**입니다.
강의 전에는 Inspector와 테스트 이미지의 현재 상태를 유지합니다.

## 오프라인 실습

- [설정 변경과 객체 접근 증거 구분하기](offline-evidence-drill/README.md) — 합성 로그에서 수집 범위와 확인 가능한 사실 기록

## AWS 강의 실습 셋업

`scripts/setup-aws-lab.sh`는 기본적으로 읽기 전용 점검을 합니다. AWS CLI 프로필과
리전, 예상 계정 ID를 명시해야 다른 계정에 적용하는 실수를 막을 수 있습니다.

```bash
bash courses/cloud-security-cohort-09/week-03/scripts/setup-aws-lab.sh \
  --profile '프로필명' --region ap-northeast-2 --expect-account '12자리계정ID'

# 상태와 비용 범위를 확인한 뒤에만 실행
bash courses/cloud-security-cohort-09/week-03/scripts/setup-aws-lab.sh \
  --profile '프로필명' --region ap-northeast-2 --expect-account '12자리계정ID' --apply
```

적용 모드는 `week3-cloud-security/test` ECR 저장소를 만들고 해당 저장소에만
`SCAN_ON_PUSH` Inspector 강화 스캔 규칙을 설정합니다. Inspector의 ECR 유형만
활성화하며, 동일 계정·리전의 활성 `ACCOUNT` 외부 접근 분석기가 있으면 재사용합니다.
이미지 업로드는 별도 작업입니다. 빈 저장소에는 취약점 Finding이 생기지 않습니다.

ECR 강화 스캔 설정은 **리전의 레지스트리 전체 설정**입니다. 스크립트는 기존 강화
스캔 규칙이나 기본 자동 스캔 사용 저장소가 있으면 변경을 멈춥니다. ECR 이미지
저장과 Inspector 이미지 스캔은 사용량에 따라 과금될 수 있습니다. 실습 후에는
이미지, 스캔 설정, Inspector 활성화 범위를 다시 확인하세요.

## 티스토리 게시 전 확인

1. 원고의 제목은 글 제목 칸에 입력하고 작성자·카테고리·태그는 티스토리 설정에 입력한다.
2. 본문에는 인사말부터 마지막 문단까지 붙여넣는다. 표와 체크리스트의 미리보기를 확인한다.
3. 본문 이미지 다섯 곳에 대응 PNG를 티스토리 편집기에서 업로드하고 `./images/*.png` 상대 경로를 실제 이미지 URL로 교체한다. 상대 경로를 남긴 채 발행하면 이미지가 보이지 않는다.
4. 실습 계정의 리전, 활성화된 서비스, 비용·로그 보존 정책을 확인하고 `예:`로 표시된 운영표의 예시는 실제 결과로 교체한다.
5. AWS 보안·요금 기능은 변경될 수 있으므로 발행 직전에 본문에 링크한 공식 문서와 사용 리전의 요금표를 확인한다.
6. CloudFormation·Terraform 코드 블록은 검토용 예시다. 실제 배포 전에 계정 정책·백엔드·상태 파일 보호·예상 비용을 별도로 확인한다.

이전 기수 3주차 글은 주제 참고 자료다. 9기에서 실제로 진행한 실습이나 결과로 서술하지 않았다.
