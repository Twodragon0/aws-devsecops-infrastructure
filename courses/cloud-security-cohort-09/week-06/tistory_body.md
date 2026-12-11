안녕하세요, Twodragon입니다.

지난주 카드 `W5-001`은 정산 버킷의 시험 읽기 한 건을 중앙 보관 위치에서 다시 찾는 일이었습니다. 이번에는 그 버킷을 읽는 주체가 Amazon EKS의 정산 워커 Pod(파드)라고 가정합시다. 새벽에 “정산 워커 컨테이너에서 셸이 실행됐다”는 알림이 왔습니다. 파드를 지우면 알림은 멈추겠지만, 무엇이 실행됐는지, 어떤 이미지였는지, 그 사이 버킷에서 무엇을 읽었는지 알려 줄 증거도 함께 사라질 수 있습니다.

이 알림에 답하려면 먼저 파드가 무엇인지 알아야 합니다. 그래서 앞부분에서는 **컨테이너가 무엇이고 Kubernetes가 왜 필요한지 보고, 내 노트북의 minikube 클러스터에 파드를 직접 띄우고 지워 봅니다.** 뒷부분에서는 그 파드를 빌드·배포·실행 단계에서 어떻게 지키고, 이상 행동을 어떤 순서로 격리·보존·복구하는지 다룹니다.

온라인 수업은 10시부터 12시까지, 20분씩 다섯 번 집중하고 사이에 5분씩 쉽니다. 앞의 두 블록은 기초와 실습, 뒤의 세 블록은 보안입니다. 실습 명령은 모두 이 글을 쓰며 macOS의 minikube v1.39.0(Kubernetes v1.37.0, Docker Desktop 4.98.0)에서 직접 실행했습니다.

![6주차 한눈에 보기: 컨테이너, Kubernetes, minikube, Pod 다루기, 빌드·배포, 실행·대응 여섯 단계와 수업이 끝나면 할 수 있는 네 가지를 정리한 개요도](./images/00_week6_overview.png)

## 지난 다섯 주가 이번 실습에 어떻게 쓰일까요?

| 가져올 자료 | 이번에 할 일 |
| --- | --- |
| [1주차 네트워크와 신뢰 경계](https://twodragon.tistory.com/712) | 인터넷 진입점, 파드 사이 통신, 파드에서 AWS API로 나가는 경로를 구분해 그립니다. |
| [2주차 AWS 아키텍처](https://twodragon.tistory.com/713) | EKS 클러스터가 놓인 VPC·서브넷과 노드 보안 그룹을 표시합니다. 호스트까지 의심될 때 격리 수단이 됩니다. |
| [3주차 보안·FinOps 운영표](https://twodragon.tistory.com/714) | 이미지 스캔과 런타임 탐지의 비용 항목, 그 검토 담당자를 찾습니다. |
| [4주차 개선 과제와 증적](https://twodragon.tistory.com/715) | 이미지 취약점 발견을 담당자·기한·재검증이 있는 개선 과제로 바꿉니다. |
| [5주차 계정·로그 기준](https://twodragon.tistory.com/716) | 정산 버킷의 `GetObject` 기록으로 파드 역할이 실제로 무엇을 읽었는지 확인합니다. |

![1주차 네트워크 신뢰 경계, 2주차 AWS 아키텍처, 3주차 보안·FinOps 운영표, 4주차 개선 과제, 5주차 계정·로그 기준이 6주차 Kubernetes 기초와 런타임 실습에서 각각 어떻게 쓰이는지 보여 주는 흐름도](./images/01_week1_to_6_progression.png)

## 1. 컨테이너란 무엇일까요?

컨테이너는 **격리된 프로세스**입니다. 운영체제를 부팅하지 않고 호스트의 리눅스 커널을 함께 쓰면서 두 가지 커널 기능으로 울타리를 칩니다. 네임스페이스는 프로세스가 **무엇을 볼 수 있는지**(프로세스 목록, 네트워크, 마운트, 호스트 이름)를 나누고, cgroup은 **얼마나 쓸 수 있는지**(CPU, 메모리)를 제한합니다. Docker로 컨테이너를 실행하면 이 묶음이 만들어집니다. [Docker 엔진 보안](https://docs.docker.com/engine/security/) · [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html)

컨테이너가 시작할 때 쓰는 파일 묶음이 이미지입니다. 이미지는 바뀌지 않는 패키지이고 변경분이 층(layer)으로 쌓여 있어서, 같은 이미지로 띄운 컨테이너는 모두 같은 파일에서 출발합니다. 이미지는 레지스트리(Docker Hub, Amazon ECR 등)에 저장하고 `docker.io/nginxinc/nginx-unprivileged:1.29-alpine`처럼 레지스트리·저장소·태그로 부릅니다. 형식은 OCI 표준이라 Docker로 빌드한 이미지를 Kubernetes 노드의 containerd가 그대로 실행합니다. [Docker: 컨테이너·이미지·레지스트리](https://docs.docker.com/learn/content/what-is-a-container/) · [OCI](https://opencontainers.org/)

가상 머신은 VM마다 자기 커널을 부팅하지만 컨테이너는 모두 호스트 커널을 함께 쓰므로, 커널이 뚫리면 함께 위험해집니다. 이 점이 보안 파트의 출발점입니다. root로 돌거나, 커널 기능(capability)을 넓게 쥐거나, 호스트 경로를 마운트하면 울타리가 얇아집니다. macOS·Windows의 Docker Desktop은 내부의 작은 리눅스 VM 위에서 컨테이너를 실행합니다.

![가상 머신(게스트 OS와 커널, 하이퍼바이저)과 컨테이너(호스트 커널 공유, 컨테이너 런타임)를 비교하고, 읽기 전용 층으로 된 이미지가 레지스트리를 거쳐 컨테이너로 실행되는 흐름과 네임스페이스·cgroup을 정리한 그림](./images/07_container_vs_vm_image.png)

## 2. 왜 Kubernetes가 필요할까요?

서버 여러 대에 컨테이너 수십 개를 운영하면 `docker run`만으로는 답하기 어려운 일이 생깁니다. 어디에 띄울지(스케줄링), 죽으면 누가 다시 띄울지(자가 복구), 몇 개로 늘릴지(확장), 중단 없이 새 버전으로 바꿀지(롤링 업데이트), 바뀌는 주소를 어떻게 찾을지(서비스 디스커버리). Kubernetes는 이 일을 맡는 오케스트레이터입니다. [Kubernetes 개요](https://kubernetes.io/docs/concepts/overview/)

클러스터는 두 부분입니다. 요청을 받아 상태를 저장하고 파드를 배정·관리하는 **컨트롤 플레인**과, 컨테이너를 실제로 돌리는 **노드**(kubelet, kube-proxy, containerd 같은 컨테이너 런타임)이며 구성 요소별 역할은 그림 08에 정리했습니다. [Kubernetes 구성 요소](https://kubernetes.io/docs/concepts/overview/components/) · [CRI](https://kubernetes.io/docs/concepts/architecture/cri/)

![kubectl이 kube-apiserver에 YAML을 제출하고, etcd·kube-scheduler·kube-controller-manager·cloud-controller-manager로 이뤄진 컨트롤 플레인과 kubelet·kube-proxy·containerd·Pod로 이뤄진 노드를 보여 주는 Kubernetes 구조도와 minikube 실측 메모](./images/08_kubernetes_architecture.png)

쓰는 방식은 **선언형**입니다. “컨테이너 2개를 띄워라”라고 명령하는 대신 “이 이미지로 만든 파드가 2개 있는 상태”를 YAML로 적어 `kubectl apply`로 API 서버에 제출하면, 컨트롤러가 현재 상태를 그 선언에 맞춥니다. `kubectl`은 이 API 서버와 대화하는 명령줄 도구입니다. 수업 사례의 Amazon EKS는 **컨트롤 플레인을 AWS가 운영**하는 관리형 서비스라서, 우리는 노드·파드·권한에 집중합니다. [kubectl](https://kubernetes.io/docs/reference/kubectl/) · [Amazon EKS란](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)

## 3. minikube로 내 노트북에 클러스터 만들기

minikube는 로컬 학습용 Kubernetes입니다. 공식 문서 기준 CPU 2개, 여유 메모리 2GB, 디스크 20GB와 Docker 같은 컨테이너·VM 관리자가 필요합니다. Docker 드라이버를 쓰면 Docker 컨테이너 하나가 노드가 되어 컨트롤 플레인과 노드 구성 요소를 모두 담습니다. [minikube 시작하기](https://minikube.sigs.k8s.io/docs/start/) · [Docker 드라이버](https://minikube.sigs.k8s.io/docs/drivers/docker/)

macOS는 Homebrew로 설치하고, Windows·Linux는 [minikube 시작하기](https://minikube.sigs.k8s.io/docs/start/)에서 운영체제를 고르면 설치 명령이 나옵니다. kubectl은 [kubectl 설치](https://kubernetes.io/docs/tasks/tools/)를 따르거나 `minikube kubectl --`로 대신 씁니다. [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/)을 먼저 실행해 두세요.

```bash
brew install minikube kubectl
minikube start -p cs9-week6 --driver=docker
kubectl get nodes -o wide
kubectl get pods -n kube-system
minikube status -p cs9-week6
```

`-p cs9-week6`은 수업 전용 프로필입니다. 쓰던 클러스터와 섞이지 않고 끝나면 이것만 지울 수 있습니다. 노드 이미지가 이미 있는 제 맥에서 약 36초 걸렸고 2 CPU, 메모리 4000MB가 배정됐습니다(메모리는 Docker Desktop 할당량을 기준으로 자동 계산한 값이라 환경마다 다릅니다. 바꾸려면 `--cpus`, `--memory`). 시작하면 kubectl 컨텍스트가 `cs9-week6`로 바뀝니다.

```text
$ kubectl get nodes -o wide     # 열 일부 생략
NAME        STATUS   ROLES           AGE   VERSION   CONTAINER-RUNTIME
cs9-week6   Ready    control-plane   27s   v1.37.0   containerd://2.3.4
```

노드 한 대가 컨트롤 플레인과 워커를 겸하고, 런타임 열의 `containerd://2.3.4`가 2절의 컨테이너 런타임입니다. `kubectl get pods -n kube-system`에는 2절의 컨트롤 플레인 구성 요소와 노드의 kube-proxy가 `kube-system`의 파드로 보입니다(전체 출력은 강의안). kubelet은 파드가 아니라 노드의 서비스로 돌기 때문에 이 목록에 없고, 클라우드가 없으니 `cloud-controller-manager`도 없습니다.

`minikube dashboard -p cs9-week6`(선택)은 브라우저로 클러스터를 보여 줍니다. 실습을 마치면 `minikube stop -p cs9-week6`으로 멈추고, 다시 쓰지 않으면 `minikube delete -p cs9-week6`으로 지웁니다. Docker Desktop을 설치할 수 없다면 브라우저의 [Killercoda Kubernetes 플레이그라운드](https://killercoda.com/playgrounds/scenario/kubernetes)에서 4절의 kubectl 명령을 그대로 따라 할 수 있습니다. [minikube 대시보드](https://minikube.sigs.k8s.io/docs/handbook/dashboard/)

**수업 전날까지** 위 설치와 `minikube start -p cs9-week6 --driver=docker`를 한 번 실행하고, `kubectl get nodes`에서 Ready를 확인한 뒤 `minikube stop -p cs9-week6`으로 멈춰 두세요. 첫 실행은 노드 이미지를 내려받느라 오래 걸립니다.

## 4. 파드 다루기: 띄우고, 들여다보고, 지우기

파드는 Kubernetes에서 만들고 관리할 수 있는 **가장 작은 배포 단위**입니다. 컨테이너 하나 이상을 묶고, 묶인 컨테이너는 네트워크(같은 IP)와 저장소를 공유합니다. 파드는 일회용입니다. 지워지거나 노드가 사라지면 같은 파드로 되살아나지 않으므로, 실제 서비스에서는 Deployment가 ReplicaSet을 통해 파드를 관리하게 합니다. [Pods](https://kubernetes.io/docs/concepts/workloads/pods/)

먼저 다음을 `hello-pod.yaml`로 저장해 파드 하나를 직접 띄웁니다. root가 아닌 사용자(uid 101)로 8080 포트를 여는 nginx 이미지입니다. `securityContext`는 뒷부분 보안 파트의 예고편이고, `resources`의 `requests`는 스케줄러가 노드를 고를 때 쓰는 예약량, `limits`는 cgroup으로 걸리는 상한입니다. [컨테이너 자원 관리](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hello-pod
  labels:
    app: hello
spec:
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: web
      image: nginxinc/nginx-unprivileged:1.29-alpine
      ports:
        - containerPort: 8080
      resources:
        requests:
          cpu: 50m
          memory: 64Mi
        limits:
          cpu: 200m
          memory: 128Mi
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: ["ALL"]
```

```bash
kubectl apply -f hello-pod.yaml
kubectl get pods -o wide
kubectl describe pod hello-pod
kubectl logs hello-pod
kubectl exec -it hello-pod -- sh      # 안에서 id, ps, hostname 후 exit
kubectl port-forward pod/hello-pod 18080:8080   # Ctrl+C로 종료, 다른 터미널: curl -I http://127.0.0.1:18080
kubectl delete pod hello-pod
```

`get pods -o wide`는 파드의 IP와 노드를 보여 줍니다(실행 결과 `hello-pod 1/1 Running 10.244.0.3 cs9-week6`). `describe` 맨 아래 Events에는 스케줄링, 이미지 내려받기, 컨테이너 시작이 차례로 남습니다. 문제가 생기면 가장 먼저 볼 곳입니다. `exec`로 들어가 `id`를 치면 `uid=101(nginx)`, `ps`를 치면 1번 프로세스가 nginx, `hostname`은 파드 이름입니다. 1절의 네임스페이스가 눈에 보이는 순간입니다. `port-forward`는 내 노트북의 18080 포트를 파드의 8080으로 넘기며, 켠 채 다른 터미널에서 `curl -I http://127.0.0.1:18080`을 보내면 `HTTP/1.1 200 OK`가 옵니다. `delete`하면 파드는 그냥 사라지고 아무도 다시 만들지 않습니다. [실행 중인 파드 디버깅](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/)

이번에는 다음을 `hello-deploy.yaml`로 저장해 Deployment로 같은 컨테이너를 2개 띄웁니다. `selector.matchLabels`와 `template.metadata.labels`가 같은 레이블 `app: hello-web`을 가리키는 점을 보세요.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: hello-web
  template:
    metadata:
      labels:
        app: hello-web
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: web
          image: nginxinc/nginx-unprivileged:1.29-alpine
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              cpu: 200m
              memory: 128Mi
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: ["ALL"]
```

```bash
kubectl apply -f hello-deploy.yaml
kubectl get pods --show-labels
kubectl delete pod <pod 이름 하나>
kubectl get pods -l app=hello-web
kubectl label pod <대체된 pod> app=hello-web-debug --overwrite
kubectl get pods -L app
```

Deployment는 ReplicaSet을 만들고, ReplicaSet은 **레이블 셀렉터로 파드를 세어** 개수를 맞춥니다. 그래서 파드 하나를 지우면 대체 파드가 생기고, 파드의 레이블을 바꾸면 그 파드는 산 채로 셈에서 빠지고 대체 파드가 생깁니다. 실제로 해 본 결과입니다. [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [레이블과 셀렉터](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)

```text
$ kubectl delete pod hello-web-df5b5955b-km4g9
$ kubectl get pods -l app=hello-web
NAME                        READY   STATUS    RESTARTS   AGE
hello-web-df5b5955b-fk94d   1/1     Running   0          1s
hello-web-df5b5955b-n6p6h   1/1     Running   0          5s

$ kubectl label pod hello-web-df5b5955b-fk94d app=hello-web-debug --overwrite
$ kubectl get pods -L app
NAME                        READY   STATUS    RESTARTS   AGE   APP
hello-web-df5b5955b-fk94d   1/1     Running   0          13s   hello-web-debug
hello-web-df5b5955b-md67f   1/1     Running   0          4s    hello-web
hello-web-df5b5955b-n6p6h   1/1     Running   0          17s   hello-web
```

지운 `km4g9` 자리에 1초 된 `fk94d`가 생겼고, 레이블을 바꾼 `fk94d`는 그대로 돌면서 새 `md67f`가 생겼습니다. 이 두 번째 동작을 기억해 두세요. 10절에서 의심스러운 파드를 **지우지 않고 서비스에서 떼어 내는** 격리 단계가 이 원리입니다.

![Deployment가 만든 ReplicaSet이 app=hello-web 레이블로 Pod 수를 맞추는 모습: Pod 삭제 뒤 대체 Pod 생성, 레이블 변경 뒤 분리된 Pod가 남고 새 Pod가 생기는 실측 결과, Pod 단계와 ImagePullBackOff·CrashLoopBackOff 읽는 법](./images/09_pod_deployment_labels.png)

파드의 단계(phase)는 `Pending`, `Running`, `Succeeded`, `Failed`, `Unknown`이고, `kubectl get pods`의 STATUS 열은 이 단계와 다릅니다. 자주 만나는 오류 두 가지를 일부러 만들어 봅니다.

```bash
kubectl run bad-image --image=nginxinc/nginx-unprivileged:no-such-tag
kubectl run crash --image=busybox:1.37 -- sh -c 'echo starting; exit 1'
```

STATUS가 `ImagePullBackOff`인 `bad-image`는 단계가 `Pending`, `CrashLoopBackOff`인 `crash`는 단계가 `Running`이며, 원인은 `describe`의 Events와 `kubectl logs`에서 찾습니다(판독 예시는 강의안). [파드 수명 주기](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [파드 디버깅](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

## 5. 이제 이 파드를 어떻게 지킬까요?

같은 클러스터의 `default` 네임스페이스에 가장 엄격한 파드 보안 기준을 걸면 어떻게 되는지 서버 측 시험 실행으로 물어봤습니다.

```text
$ kubectl label --dry-run=server --overwrite ns default pod-security.kubernetes.io/enforce=restricted
Warning: existing pods in namespace "default" violate the new PodSecurity enforce level "restricted:latest"
Warning: bad-image (and 1 other pod): allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
namespace/default labeled (server dry run)
```

`securityContext`를 적은 `hello-web` 파드는 통과했고, 설정 없이 `kubectl run`으로 띄운 오류 실습 파드 두 개만 걸렸습니다. 앞에서 쓴 몇 줄이 보안 기준이었던 셈입니다. 확인이 끝나면 `kubectl delete deployment hello-web`, `kubectl delete pod -l app=hello-web-debug`, `kubectl delete pod bad-image crash`로 정리하고 클러스터를 멈춥니다. 여기서부터는 정산 워커 시나리오로 돌아가 이 파드를 **빌드할 때, 클러스터에 들어올 때, 실행 중일 때** 무엇으로 지키는지 봅니다.

## 6. 빌드: 실행될 이미지를 빌드 단계에서 정합니다

빌드 단계의 목표는 “클러스터에서 도는 이미지가 무엇인지 한 줄로 말할 수 있는 상태”입니다. 필요한 패키지만 담은 작은 베이스 이미지는 스캔 결과와 공격 표면을 함께 줄입니다. Dockerfile에서 비root `USER`를 지정하고, 매니페스트에서도 `runAsNonRoot`로 다시 확인합니다.

![빌드(작은 베이스 이미지, 비root, digest 고정, 스캔·SBOM·서명), 배포(Pod Security Admission 레이블, enforce, 서명 검증 선택), 실행(Falco·GuardDuty 탐지, 감사 로그·CloudTrail, 격리 런북, 복구) 단계별 통제와 증거를 정리한 점검표](./images/02_build_deploy_run_checklist.png)

태그는 다른 이미지로 옮겨 갈 수 있지만 digest는 이미지 내용의 해시라 바뀌지 않습니다. 매니페스트에 `@sha256:` digest를 적으면 “승인한 이미지”와 “실행 중인 이미지”를 같은 값으로 대조할 수 있고, ECR 저장소의 태그 변경 불가(immutable) 설정은 같은 태그로 다른 이미지를 덮어쓰는 푸시를 거부합니다. 정산 워커는 `hello-web`과 같은 `securityContext`에 다음을 더합니다(값은 수업용 예시). [Kubernetes 이미지 이름과 digest](https://kubernetes.io/docs/concepts/containers/images/) · [ECR 태그 변경 불가 설정](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)

```yaml
      serviceAccountName: settlement-worker
      containers:
        - name: worker
          image: 123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/settlement-worker@sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
          securityContext:
            readOnlyRootFilesystem: true
```

전체 매니페스트와 적용 순서는 강의안에 있습니다. 취약점은 Amazon Inspector와 연동한 ECR 향상된 스캔으로 찾고, Inspector가 내보내는 SBOM(소프트웨어 구성 목록)으로 “우리 이미지에 그 패키지가 있는가”를 답합니다. cosign 서명은 배포 단계에서 검증해야 통제가 됩니다. [ECR 향상된 스캔](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-enhanced.html) · [Inspector SBOM 내보내기](https://docs.aws.amazon.com/inspector/latest/user/sbom-export.html) · [cosign 컨테이너 서명](https://docs.sigstore.dev/cosign/signing/signing_with_containers/)

## 7. 배포: 클러스터 입구에서 기준을 강제합니다

Pod Security Standards는 파드 설정 수준을 `privileged`, `baseline`, `restricted` 세 단계로 정의합니다. `baseline`은 호스트 네임스페이스 공유, 특권 컨테이너, hostPath 볼륨 같은 알려진 권한 상승 경로를 막고, `restricted`는 여기에 `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, 모든 capability 제거(`NET_BIND_SERVICE`만 추가 허용), seccomp `RuntimeDefault` 또는 `Localhost`를 더 요구합니다. 5절의 경고 문구가 바로 이 항목들입니다. `readOnlyRootFilesystem`은 어느 단계에서도 필수는 아닌 권장 설정입니다. [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)

이 기준은 내장 Pod Security Admission이 네임스페이스 레이블을 읽어 적용합니다. `enforce`는 위반 파드를 거부하고, `audit`은 감사 로그에 주석만, `warn`은 사용자에게 경고만 남깁니다. `audit`과 `warn`은 Deployment 같은 워크로드 리소스에도 적용되지만 `enforce`는 실제로 만들어지는 파드에만 적용되므로, 위반한 Deployment는 만들어지고 파드 생성만 거부됩니다. “배포는 성공했는데 파드가 없다”면 ReplicaSet의 Events부터 봅니다. PSA는 v1.25부터 안정 기능이고 예전 PodSecurityPolicy는 v1.25에서 제거됐습니다. [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · [PodSecurityPolicy 제거 안내](https://kubernetes.io/docs/concepts/security/pod-security-policy/)

![Deployment 적용부터 warn·audit 검사, 파드 생성, enforce 판정, 선택적 서명 검증까지의 흐름과 모드별 결과, orders와 settlement 네임스페이스의 판정 차이를 보여 주는 배포 판정도](./images/03_admission_decision_flow.png)

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: settlement
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
```

운영 중인 네임스페이스에는 바로 `enforce`를 걸지 말고, 5절처럼 `--dry-run=server`와 `warn`·`audit`으로 위반 워크로드를 먼저 찾습니다. PSA는 이미지 서명을 보지 않으므로, 서명 검증은 Sigstore policy-controller 같은 별도 엔진의 몫입니다(policy-controller 0.13.1은 cosign v3 기본 번들 서명을 아직 검증하지 못해 7주차에 결정). [Sigstore policy-controller](https://docs.sigstore.dev/policy-controller/overview/)

## 8. 실행: 탐지 도구가 보는 것과 보지 못하는 것

빌드와 배포 통제를 통과한 파드도 실행 중에 바뀔 수 있습니다. 알림 하나를 받으면 “이 도구가 무엇을 근거로 알림을 만들었나”부터 확인합니다.

| 출처 | 보는 것 | 이번 시나리오에서 답하는 질문 |
| --- | --- | --- |
| Falco | 커널 시스템 호출과 플러그인 이벤트(Kubernetes 감사 로그, CloudTrail 등)를 우리가 정한 규칙으로 평가 | 컨테이너 안에서 어떤 프로세스가 어떤 명령으로 실행됐나 |
| GuardDuty Runtime Monitoring | 보안 에이전트가 수집한 파일 접근, 프로세스 실행, 명령줄 인수, 네트워크 연결 | AWS가 의심스럽다고 판단한 런타임 행동이 있었나 |
| GuardDuty EKS Protection | EKS 감사 로그(Kubernetes API 호출) | 누가 어떤 API로 파드에 접근했나 |
| CloudTrail (5주차) | 파드 역할 세션의 AWS API 호출, 선택한 S3 데이터 이벤트 | 그 파드의 자격 증명으로 버킷에서 무엇을 읽었나 |

![Kubernetes API(EKS 감사 로그), 컨테이너 런타임(Falco 시스템 호출, GuardDuty Runtime Monitoring 에이전트), AWS API(CloudTrail, S3 데이터 이벤트) 세 층에서 각 탐지 출처가 보는 것과 모의 이벤트 E1~E5를 연결한 그림](./images/04_runtime_detection_sources.png)

Falco는 CNCF 졸업 프로젝트이고 탐지해 알림을 보내는 도구입니다. 컨테이너는 호스트 커널을 공유하는 프로세스이므로 커널의 시스템 호출을 보면 컨테이너 안의 행동이 보입니다. 기본 규칙 `Terminal shell in container`는 터미널이 연결된 셸이 컨테이너에서 실행되면 알림을 내는데, 4절의 `kubectl exec -it ... -- sh`가 정확히 이 행동입니다. [Falco 소개](https://falco.org/docs/) · [Falco 기본 규칙](https://falco.org/docs/reference/rules/default-rules/)

GuardDuty Runtime Monitoring은 Fargate의 EKS 파드를 지원하지 않고, 예전 EKS Runtime Monitoring 설정은 자동 이전되지 않습니다. 대표 발견 유형은 `Execution:Runtime/NewBinaryExecuted`, `Execution:Runtime/ReverseShell`입니다. 두 도구 모두 기본으로 파드를 멈추거나 지우지 않으므로 다음 행동은 런북이 정합니다. [GuardDuty Runtime Monitoring](https://docs.aws.amazon.com/guardduty/latest/ug/runtime-monitoring.html) · [EKS Runtime Monitoring 통합 안내](https://docs.aws.amazon.com/guardduty/latest/ug/eks-runtime-monitoring-guardduty.html) · [Runtime Monitoring 발견 유형](https://docs.aws.amazon.com/guardduty/latest/ug/findings-runtime-monitoring.html) · [GuardDuty EKS Protection](https://docs.aws.amazon.com/guardduty/latest/ug/kubernetes-protection.html)

## 9. 미니 실습 | 어느 서비스의 카드를 닫을 수 있을까요?

두 서비스의 **가상 점검 기록**입니다. 기준은 ‘단계마다 통제 하나와 동작 증거’입니다.

| 단계 | 증적 | 주문 API (`orders`) | 정산 워커 (`settlement`) |
| --- | --- | --- | --- |
| 빌드 | 매니페스트의 이미지 참조 | digest 고정, 릴리스 기록과 일치 | `:latest` 태그 |
| 빌드 | 취약점 스캔 | 저장소가 지속 스캔 필터에 포함 | 스캔 필터 누락, 결과 없음 |
| 배포 | 네임스페이스 레이블 | `enforce: restricted` | `warn: restricted`만 있음 |
| 실행 | 런타임 탐지 | 시험 셸 실행 알림 수신 확인 | 시험 셸 실행 알림 수신 확인 |
| 실행 | 격리 런북 시험 | 격리 레이블과 차단 정책 시험 완료 | 미시험 |

**주문 API만 충족합니다.** 정산 워커는 알림은 도착했지만 `:latest`로는 실행 이미지를 특정하지 못하고, `warn`만으로는 위반 파드도 실행됩니다. 탐지가 빌드·배포의 빈칸을 메우지는 않습니다.

## 10. 알림 후 처음 15분: 지우기 전에 격리하고 보존합니다

정산 워커 파드에서 `Terminal shell in container` 알림이 왔다고 해 봅시다. 4절에서 손에 익힌 `kubectl delete pod`는 첫 행동이 아닙니다. AWS EKS 모범 사례 가이드는 조사를 택했다면 파드와 노드를 격리하고, 휘발성 증거를 수집하고, 수정본을 배포한 뒤에 취약한 파드를 지우라고 합니다. [EKS 사고 대응과 포렌식](https://docs.aws.amazon.com/eks/latest/best-practices/incident-response-and-forensics.html)

![알림 확인, 격리, 증거 보존, 복구, 자격 증명 교체, 재점검 여섯 단계와 NetworkPolicy·VPC CNI 격리의 한계를 정리한 런타임 탐지·격리·복구 흐름도](./images/05_detect_isolate_preserve_recover.png)

1. 0–5분, **보안 당번**은 알림의 파드·노드·digest·프로세스를 적고, 같은 시각 EKS 감사 로그의 `exec` 요청과 디버깅 티켓을 대조합니다(컨트롤 플레인 로깅 필요). [EKS 컨트롤 플레인 로그](https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html)
2. 5–10분, **플랫폼 담당자**는 먼저 노드를 `cordon`해 새 파드가 그 노드에 오지 않게 합니다. 그다음 조사용 레이블을 고르는 기본 차단 NetworkPolicy를 만들고 파드에 그 레이블을 붙입니다. 마지막으로 4절처럼 셀렉터 레이블을 바꾸면 파드는 증거와 함께 남고 대체 파드가 다른 노드에 생깁니다. Amazon VPC CNI는 같은 노드의 같은 워크로드 파드끼리 규칙을 공유하므로 cordon이 먼저입니다. 다른 허용 정책과 이미 맺어진 연결은 남을 수 있고(Calico 시험에서 2분 넘게 유지), 호스트까지 의심되면 노드 보안 그룹으로 격리합니다. [기본 차단 NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/#default-deny-all-ingress-and-all-egress-traffic) · [ReplicaSet에서 파드 분리](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/#isolating-pods-from-a-replicaset) · [EKS 네트워크 정책](https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy.html)
3. 10–15분, **보안 당번과 서비스 담당자**는 파드 정의·Events·로그(4절의 `describe`와 `logs`), 노드 런타임 상태, 필요하면 메모리와 EBS 스냅샷을 확보하고, 5주차 수집 경로로 파드 역할의 CloudTrail 기록을 조회합니다.

![셸 실행 알림을 받은 보안 당번, 플랫폼 담당자, 보안·서비스 담당이 0–5분, 5–10분, 10–15분에 할 일과 승인된 디버깅·미승인 알림일 때의 다음 행동을 정리한 런북](./images/06_first_15_minutes_runbook.png)

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: quarantine-deny-all
  namespace: settlement
spec:
  podSelector:
    matchLabels:
      quarantine: "true"
  policyTypes:
    - Ingress
    - Egress
```

복구는 15분 뒤입니다. 고친 이미지를 새 digest로 배포하거나 확인된 이전 digest로 되돌린 뒤 조사가 끝난 파드를 정리합니다. 자격 증명도 복구 범위입니다. IAM의 “활성 세션 취소”는 그 역할의 모든 기존 세션을 무효화하지만 취소 뒤 새로 받은 세션은 막지 못하므로, EKS Pod Identity라면 `aws:PrincipalTag/kubernetes-pod-name`이 조사 파드 이름일 때 모두 거부하는 정책을 함께 붙이고, 파드가 읽을 수 있었던 Kubernetes Secret도 교체합니다. [EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [Pod Identity 세션 태그](https://docs.aws.amazon.com/eks/latest/userguide/pod-id-abac.html) · [IAM 역할 세션 취소](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)

최근 보도도 같은 질문을 던집니다. BleepingComputer(2026-11-21)에 따르면 Rackspace는 유출된 자격 증명으로 Rackspace Spot 일부에 무단 접근이 있었고 고객 클러스터의 Kubernetes Secret이 읽혔을 수 있다며 자격 증명 교체를 권고했는데, 원인과 범위는 공식 발표로 확인해야 하므로 여기서는 “파드를 새로 띄운 뒤에도 노출된 Secret이 남아 있다면?”이라는 질문으로만 씁니다. [tech 블로그 2026-11-22 다이제스트](https://2twodragon.com/posts/2026/11/22/Tech_Security_Weekly_Digest_AI_Kubernetes_Data_AWS/) · [BleepingComputer 원문](https://www.bleepingcomputer.com/news/security/rackspace-spot-breach-let-hackers-access-customer-kubernetes-secrets/)

## 이번 주 제출물

첫째, **minikube 실습 기록**입니다. `kubectl get nodes`, `kubectl get pods -o wide`, 대체 파드가 생긴 화면, 레이블을 바꾼 파드가 남은 `kubectl get pods -L app` 화면에 한 줄씩 설명을 붙입니다(Killercoda였다면 표시).

둘째, 5주차 카드에서 이어지는 카드 한 장입니다(수업 예시 `W6-001`, 연결 과제 `W5-001`). **대상 워크로드, 단계별 통제와 증거, 탐지 출처, 격리와 보존할 증거, 복구 digest와 교체할 자격 증명, 담당자와 재점검 기한**을 채우고, 공유본에서는 계정 ID·클러스터·이미지 경로를 별칭으로 바꿉니다. 동료가 흐름도만 보고 “파드를 지우기 전에 무엇을 막고 무엇을 남기는지” 같은 순서로 설명할 수 있다면 목표를 달성한 것입니다.

이전 기수의 Docker·Kubernetes 기본 개념과 보안 체크리스트도 참고할 수 있습니다. [8기 7주차 강의](https://twodragon.tistory.com/708)

다음 시간에는 빌드 단계에서 기록한 “승인된 digest”를 파이프라인 안으로 옮깁니다. DevSecOps 파이프라인과 공급망 무결성을 주제로 검사·서명·검증 지점, 실패하면 배포를 멈추는 조건, 예외 승인과 롤백 기준을 다루겠습니다.
