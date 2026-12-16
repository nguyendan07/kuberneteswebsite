---
title: Pod
api_metadata:
- apiVersion: "v1"
  kind: "Pod"
content_type: concept
weight: 10
no_list: true
---

<!-- overview -->

_Pod_ là những đơn vị tính toán nhỏ nhất có thể triển khai mà bạn có thể tạo và quản lý trong Kubernetes.

Một _Pod_ (theo nghĩa một đàn cá voi hoặc một vỏ đậu) là một nhóm gồm một hoặc nhiều
{{< glossary_tooltip text="container" term_id="container" >}}, có chung tài nguyên lưu trữ và mạng, cùng một đặc tả về cách chạy các container. Nội dung của Pod luôn được đặt cùng vị trí và
được lập lịch cùng nhau, và chạy trong một ngữ cảnh dùng chung. Một Pod mô hình hóa một
"máy chủ logic" dành riêng cho ứng dụng: nó chứa một hoặc nhiều container ứng dụng
có mức độ gắn kết tương đối chặt chẽ.
Trong bối cảnh không dùng cloud, các ứng dụng chạy trên cùng một máy vật lý hoặc máy ảo tương tự như các ứng dụng cloud chạy trên cùng một máy chủ logic.

Ngoài các container ứng dụng, một Pod có thể chứa
{{< glossary_tooltip text="init container" term_id="init-container" >}} chạy
trong lúc Pod khởi động. Bạn cũng có thể chèn thêm
{{< glossary_tooltip text="ephemeral container" term_id="ephemeral-container" >}}
để gỡ lỗi một Pod đang chạy.

<!-- body -->

## Pod là gì?

{{< note >}}
Bạn cần cài đặt một [container runtime](/docs/setup/production-environment/container-runtimes/)
vào mỗi node trong cluster để các Pod có thể chạy ở đó.
{{< /note >}}

Ngữ cảnh dùng chung của một Pod là một tập hợp các Linux namespace, cgroup, và
có thể cả các khía cạnh cô lập khác - cùng những thứ cô lập một {{< glossary_tooltip text="container" term_id="container" >}}. Trong ngữ cảnh của một Pod, từng ứng dụng riêng lẻ có thể được áp dụng
thêm các lớp cô lập con.

Một Pod tương tự như một tập hợp các container dùng chung namespace và dùng chung các volume hệ thống tệp.

Pod trong một cluster Kubernetes được dùng theo hai cách chính:

* **Pod chạy một container duy nhất**. Mô hình "một container cho mỗi Pod" là
  trường hợp sử dụng phổ biến nhất của Kubernetes; trong trường hợp này, bạn có thể xem một Pod như một
  lớp bao quanh một container duy nhất; Kubernetes quản lý các Pod thay vì quản lý
  trực tiếp các container.
* **Pod chạy nhiều container cần phối hợp với nhau**. Một Pod có thể
  đóng gói một ứng dụng gồm
  [nhiều container đặt cùng vị trí](#how-pods-manage-multiple-containers) gắn kết
  chặt chẽ và cần chia sẻ tài nguyên. Các container đặt cùng vị trí này
  tạo thành một đơn vị thống nhất duy nhất.

  Việc gom nhiều container đặt cùng vị trí và được quản lý cùng nhau vào một Pod là
  một trường hợp sử dụng tương đối nâng cao. Bạn chỉ nên dùng mô hình này trong những
  tình huống cụ thể mà các container của bạn gắn kết chặt chẽ với nhau.

  Bạn không cần chạy nhiều container để có replication (nhằm tăng khả năng chịu lỗi
  hoặc dung lượng); nếu cần nhiều bản sao, hãy xem
  [Quản lý Workload](/docs/concepts/workloads/controllers/).

## Sử dụng Pod

Sau đây là ví dụ về một Pod gồm một container chạy image `nginx:1.14.2`.

{{% code_sample file="pods/simple-pod.yaml" %}}

Để tạo Pod ở trên, hãy chạy lệnh sau:
```shell
kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
```

Pod thường không được tạo trực tiếp mà được tạo bằng các workload resource.
Xem [Làm việc với Pod](#working-with-pods) để biết thêm thông tin về cách Pod được dùng
cùng các workload resource.

### Workload resource để quản lý Pod

Thông thường bạn không cần tạo Pod trực tiếp, kể cả các Pod đơn lẻ. Thay vào đó, hãy tạo chúng bằng các workload resource như {{< glossary_tooltip text="Deployment"
term_id="deployment" >}} hoặc {{< glossary_tooltip text="Job" term_id="job" >}}.
Nếu Pod của bạn cần theo dõi trạng thái, hãy cân nhắc dùng resource
{{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}}.


Mỗi Pod được thiết kế để chạy một instance duy nhất của một ứng dụng nhất định. Nếu bạn muốn
scale ứng dụng theo chiều ngang (cung cấp thêm tài nguyên tổng thể bằng cách chạy
nhiều instance hơn), bạn nên dùng nhiều Pod, mỗi Pod cho một instance. Trong
Kubernetes, việc này thường được gọi là _replication_.
Các Pod được nhân bản thường được tạo và quản lý theo nhóm bởi một workload resource
và {{< glossary_tooltip text="controller" term_id="controller" >}} của nó.

Xem [Pod và controller](#pods-and-controllers) để biết thêm thông tin về cách
Kubernetes dùng các workload resource và controller của chúng để triển khai việc scale
ứng dụng và tự phục hồi.

Pod cung cấp sẵn hai loại tài nguyên dùng chung cho các container thành phần:
[mạng](#pod-networking) và [lưu trữ](#pod-storage).


## Làm việc với Pod {#working-with-pods}

Bạn hiếm khi tạo từng Pod riêng lẻ trực tiếp trong Kubernetes, kể cả các Pod đơn lẻ. Lý do
là Pod được thiết kế như những thực thể tương đối tạm thời, dùng một lần. Khi
một Pod được tạo (trực tiếp bởi bạn, hoặc gián tiếp bởi một
{{< glossary_tooltip text="controller" term_id="controller" >}}), Pod mới được
lập lịch để chạy trên một {{< glossary_tooltip term_id="node" >}} trong cluster của bạn.
Pod ở lại trên node đó cho đến khi Pod chạy xong, đối tượng Pod bị xóa,
Pod bị *evict* do thiếu tài nguyên, hoặc node gặp sự cố.

{{< note >}}
Không nên nhầm lẫn việc khởi động lại một container trong Pod với việc khởi động lại một Pod. Pod
không phải là một tiến trình, mà là một môi trường để chạy các container. Một Pod tồn tại cho đến khi
nó bị xóa.
{{< /note >}}

Tên của một Pod phải là một giá trị
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names)
hợp lệ, nhưng điều này có thể cho kết quả không mong muốn đối với hostname của Pod. Để đạt khả năng tương thích tốt nhất,
tên nên tuân theo các quy tắc chặt chẽ hơn của một
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names).

### Hệ điều hành của Pod

{{< feature-state state="stable" for_k8s_version="v1.25" >}}

Bạn nên đặt trường `.spec.os.name` thành `windows` hoặc `linux` để cho biết
hệ điều hành mà các container trong Pod đó yêu cầu. Hiện tại Kubernetes chỉ hỗ trợ hai hệ điều hành
này. Trong tương lai, danh sách này có thể được mở rộng.

kubelet từ chối chạy một Pod nếu giá trị của `.spec.os.name` không khớp với
hệ điều hành của node. Tuy nhiên, trong Kubernetes
v{{< skew currentVersion >}}, giá trị của `.spec.os.name` không ảnh hưởng đến
cách {{< glossary_tooltip text="kube-scheduler" term_id="kube-scheduler" >}}
chọn node để chạy Pod. Trong bất kỳ cluster nào có nhiều hơn một hệ điều hành trên các node
chạy workload, bạn nên đặt
label [kubernetes.io/os](/docs/reference/labels-annotations-taints/#kubernetes-io-os)
đúng cho từng node, và định nghĩa Pod với `nodeSelector` dựa trên label
hệ điều hành. Nếu bạn không chỉ định `nodeSelector` dựa trên hệ điều hành, kube-scheduler có thể gán Pod
cho một node có hệ điều hành không phù hợp với các container của nó.
[Pod security standards](/docs/concepts/security/pod-security-standards/) cũng dùng trường `.spec.os.name` để tránh áp dụng các chính sách không liên quan đến hệ điều hành.

### Pod và controller {#pods-and-controllers}

Bạn có thể dùng các workload resource để tạo và quản lý nhiều Pod thay cho bạn. Một controller
của resource đó xử lý replication, rollout và tự phục hồi tự động khi
Pod gặp sự cố. Ví dụ, nếu một Node gặp sự cố, controller nhận thấy các Pod trên
Node đó đã ngừng hoạt động và tạo một Pod thay thế. Scheduler đặt
Pod thay thế lên một Node khỏe mạnh.

Sau đây là một số ví dụ về workload resource quản lý một hoặc nhiều Pod:

* {{< glossary_tooltip text="Deployment" term_id="deployment" >}}
* {{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}}
* {{< glossary_tooltip text="DaemonSet" term_id="daemonset" >}}

### Chỉ định một nhóm lập lịch

{{< feature-state feature_gate_name="GenericWorkload" >}}

Theo mặc định, Kubernetes lập lịch từng Pod một cách riêng lẻ. Tuy nhiên, một số ứng dụng gắn kết chặt chẽ
cần một nhóm Pod được lập lịch đồng thời để hoạt động đúng.

Bạn có thể liên kết một Pod với một [PodGroup](/docs/concepts/workloads/podgroup-api/) bằng trường
[scheduling group](/docs/concepts/workloads/pods/scheduling-group/)
(`spec.schedulingGroup`). Trường này cho `kube-scheduler` biết rằng `Pod` thuộc về một
nhóm cụ thể, giúp nó đưa ra các quyết định bố trí phối hợp ở cấp nhóm cho toàn bộ nhóm cùng lúc.

### Pod template {#pod-templates}

Các controller của {{< glossary_tooltip text="workload" term_id="workload" >}} resource tạo Pod
từ một _pod template_ và quản lý các Pod đó thay cho bạn.

PodTemplate là các đặc tả để tạo Pod, và được đưa vào các workload resource như
[Deployment](/docs/concepts/workloads/controllers/deployment/),
[Job](/docs/concepts/workloads/controllers/job/) và
[DaemonSet](/docs/concepts/workloads/controllers/daemonset/).

Mỗi controller của một workload resource dùng `PodTemplate` bên trong đối tượng
workload để tạo các Pod thực tế. `PodTemplate` là một phần của trạng thái mong muốn của bất kỳ
workload resource nào bạn dùng để chạy ứng dụng của mình.

Khi bạn tạo một Pod, bạn có thể đưa các
[biến môi trường](/docs/tasks/inject-data-application/define-environment-variable-container/)
vào pod template cho các container chạy trong Pod.

Mẫu dưới đây là manifest của một Job đơn giản với một `template` khởi chạy một
container. Container trong Pod đó in ra một thông điệp rồi tạm dừng.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: hello
spec:
  template:
    # This is the pod template
    spec:
      containers:
      - name: hello
        image: busybox:1.28
        command: ['sh', '-c', 'echo "Hello, Kubernetes!" && sleep 3600']
      restartPolicy: OnFailure
    # The pod template ends here
```

Việc sửa pod template hoặc chuyển sang một pod template mới không ảnh hưởng trực tiếp
đến các Pod đã tồn tại. Nếu bạn thay đổi pod template của một workload
resource, resource đó cần tạo các Pod thay thế dùng template đã cập nhật.

Ví dụ, StatefulSet controller đảm bảo các Pod đang chạy khớp với pod
template hiện tại của từng đối tượng StatefulSet. Nếu bạn sửa StatefulSet để thay đổi pod
template của nó, StatefulSet bắt đầu tạo các Pod mới dựa trên template đã cập nhật.
Cuối cùng, tất cả Pod cũ được thay bằng Pod mới, và quá trình cập nhật hoàn tất.

Mỗi workload resource triển khai các quy tắc riêng để xử lý các thay đổi đối với Pod template.
Nếu bạn muốn đọc thêm cụ thể về StatefulSet, hãy đọc
[Chiến lược cập nhật](/docs/tutorials/stateful-application/basic-stateful-set/#updating-statefulsets) trong hướng dẫn StatefulSet Basics.

Trên các Node, {{< glossary_tooltip term_id="kubelet" text="kubelet" >}} không
trực tiếp quan sát hay quản lý bất kỳ chi tiết nào về pod template và các bản cập nhật; những
chi tiết đó được trừu tượng hóa đi. Sự trừu tượng hóa và tách bạch các mối quan tâm này giúp đơn giản hóa
ngữ nghĩa của hệ thống, và giúp có thể mở rộng hành vi của cluster mà không
phải thay đổi mã hiện có.

## Cập nhật và thay thế Pod

Như đã đề cập ở phần trước, khi Pod template của một workload
resource bị thay đổi, controller tạo các Pod mới dựa trên template đã cập nhật
thay vì cập nhật hoặc patch các Pod hiện có.

Kubernetes không ngăn bạn quản lý Pod trực tiếp. Bạn có thể
cập nhật một số trường của một Pod đang chạy ngay tại chỗ. Tuy nhiên, các thao tác cập nhật Pod
như
[`patch`](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#patch-pod-v1-core), và
[`replace`](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#replace-pod-v1-core)
có một số hạn chế:

- Hầu hết metadata của một Pod là bất biến. Ví dụ, bạn không thể
  thay đổi các trường `namespace`, `name`, `uid` hoặc `creationTimestamp`.

- Nếu `metadata.deletionTimestamp` đã được đặt, không thể thêm mục mới nào vào danh sách
  `metadata.finalizers`.
- Các bản cập nhật Pod không được thay đổi các trường nào khác ngoài `spec.containers[*].image`,
  `spec.initContainers[*].image`, `spec.activeDeadlineSeconds`, `spec.terminationGracePeriodSeconds`,
  `spec.tolerations` hoặc `spec.schedulingGates`. Với `spec.tolerations`, bạn chỉ có thể thêm các mục mới.
- Khi cập nhật trường `spec.activeDeadlineSeconds`, cho phép hai loại cập nhật:

  1. đặt trường chưa được gán thành một số dương;
  1. cập nhật trường từ một số dương xuống một số nhỏ hơn,
     không âm.

### Subresource của Pod

Các quy tắc cập nhật ở trên áp dụng cho các bản cập nhật Pod thông thường, nhưng các trường khác của Pod có thể được cập nhật thông qua các _subresource_.

- **Resize:** subresource `resize` cho phép cập nhật tài nguyên của container (`spec.containers[*].resources`).
  Xem [Thay đổi tài nguyên của container](/docs/tasks/configure-pod-container/resize-container-resources/) để biết thêm chi tiết.
- **Ephemeral Containers:** subresource `ephemeralContainers` cho phép thêm
  {{< glossary_tooltip text="ephemeral container" term_id="ephemeral-container" >}}
  vào một Pod.
  Xem [Ephemeral Containers](/docs/concepts/workloads/pods/ephemeral-containers/) để biết thêm chi tiết.
- **Status:** subresource `status` cho phép cập nhật trạng thái của Pod.
  Subresource này thường chỉ được kubelet và các controller hệ thống khác sử dụng.
- **Binding:** subresource `binding` cho phép đặt `spec.nodeName` của Pod thông qua một yêu cầu `Binding`.
  Subresource này thường chỉ được {{< glossary_tooltip text="scheduler" term_id="kube-scheduler" >}} sử dụng.

### Generation của Pod {#pod-generation}

- Trường `metadata.generation` là duy nhất. Hệ thống sẽ tự động đặt giá trị này
  sao cho các Pod mới có `metadata.generation` bằng 1, và mỗi lần cập nhật
  các trường có thể thay đổi trong spec của Pod sẽ tăng `metadata.generation` lên 1.

{{< feature-state feature_gate_name="PodObservedGenerationTracking" >}}

- `observedGeneration` là một trường được ghi nhận trong phần `status` của đối tượng
  Pod. Kubelet sẽ đặt `status.observedGeneration`
  để theo dõi trạng thái Pod so với trạng thái Pod hiện tại. `status.observedGeneration` của Pod sẽ phản ánh
  `metadata.generation` của Pod tại thời điểm trạng thái Pod được báo cáo.

{{< note >}}
Trường `status.observedGeneration` do kubelet quản lý và các controller bên ngoài **không** nên sửa trường này.
{{< /note >}}

Các trường status khác nhau có thể gắn với `metadata.generation` của vòng đồng bộ hiện tại, hoặc với
`metadata.generation` của vòng đồng bộ trước đó. Điểm khác biệt chính là một thay đổi trong `spec` được phản ánh
trực tiếp vào `status` hay là kết quả gián tiếp của một tiến trình đang chạy.

#### Cập nhật status trực tiếp

Với các trường status mà spec được cấp phát được phản ánh trực tiếp, `observedGeneration` sẽ
gắn với `metadata.generation` hiện tại (Generation N).

Hành vi này áp dụng cho:

- **Resize Status**: Trạng thái của một thao tác thay đổi tài nguyên.
- **Allocated Resources**: Các tài nguyên được cấp phát cho Pod sau khi thay đổi.
- **Ephemeral Containers**: Khi một ephemeral container mới được thêm vào và đang ở trạng thái `Waiting`.

#### Cập nhật status gián tiếp

Với các trường status là kết quả gián tiếp của việc chạy spec, `observedGeneration` sẽ gắn
với `metadata.generation` của vòng đồng bộ trước đó (Generation N-1).

Hành vi này áp dụng cho:

- **Container Image**: `ContainerStatus.ImageID` phản ánh image từ generation trước cho đến khi image mới
  được kéo về và container được cập nhật.
- **Actual Resources**: Trong lúc một thao tác thay đổi tài nguyên đang diễn ra, các tài nguyên thực tế đang dùng vẫn thuộc về yêu cầu
  của generation trước.
- **Container state**: Trong lúc một thao tác thay đổi tài nguyên đang diễn ra, với chính sách khởi động lại yêu cầu restart, trạng thái phản ánh yêu cầu
  của generation trước.
- **activeDeadlineSeconds** & **terminationGracePeriodSeconds** & **deletionTimestamp**: Tác động của các trường này lên
  status của Pod là kết quả của đặc tả đã được quan sát trước đó.

## Chia sẻ tài nguyên và giao tiếp

Pod cho phép chia sẻ dữ liệu và giao tiếp giữa các container thành phần của chúng.

### Lưu trữ trong Pod {#pod-storage}

Một Pod có thể chỉ định một tập các
{{< glossary_tooltip text="volume" term_id="volume" >}} lưu trữ dùng chung. Mọi container
trong Pod đều có thể truy cập các volume dùng chung đó, cho phép các container
chia sẻ dữ liệu. Volume cũng cho phép dữ liệu bền vững trong một Pod tồn tại qua
việc một trong các container bên trong cần khởi động lại. Xem
[Lưu trữ](/docs/concepts/storage/) để biết thêm thông tin về cách
Kubernetes triển khai lưu trữ dùng chung và cung cấp nó cho Pod.

### Mạng của Pod {#pod-networking}

Mỗi Pod được gán một địa chỉ IP duy nhất cho mỗi họ địa chỉ. Mọi
container trong một Pod dùng chung network namespace, bao gồm địa chỉ IP và
các cổng mạng. Bên trong một Pod (và **chỉ** khi đó), các container thuộc Pod
có thể giao tiếp với nhau qua `localhost`. Khi các container trong một Pod giao tiếp
với các thực thể *bên ngoài Pod*,
chúng phải phối hợp cách dùng các tài nguyên mạng dùng chung (chẳng hạn cổng).
Trong một Pod, các container dùng chung một địa chỉ IP và không gian cổng, và
có thể tìm thấy nhau qua `localhost`. Các container trong một Pod cũng có thể giao tiếp
với nhau bằng các cơ chế giao tiếp liên tiến trình chuẩn như semaphore SystemV
hoặc bộ nhớ dùng chung POSIX.  Các container ở các Pod khác nhau có địa chỉ IP khác nhau
và không thể giao tiếp bằng IPC ở cấp hệ điều hành nếu không có cấu hình đặc biệt.
Các container muốn tương tác với một container chạy trong Pod khác có thể
dùng mạng IP để giao tiếp.

Các container trong Pod thấy hostname của hệ thống giống với `name`
đã cấu hình cho Pod. Có thêm thông tin về việc này trong phần
[mạng](/docs/concepts/cluster-administration/networking/).

## Cài đặt bảo mật của Pod {#pod-security}

Để đặt các ràng buộc bảo mật cho Pod và container, bạn dùng trường
`securityContext` trong đặc tả Pod. Trường này cho phép bạn kiểm soát chi tiết
những gì một Pod hoặc từng container riêng lẻ có thể làm. Xem [Cấu hình Pod nâng cao](/docs/concepts/workloads/pods/advanced-pod-config/) để biết thêm chi tiết.

Với cấu hình bảo mật cơ bản, bạn nên đáp ứng Pod security standard mức Baseline và chạy container dưới người dùng không phải root. Bạn có thể đặt các security context đơn giản:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: security-context-demo
spec:
  securityContext:
    runAsUser: 1000
    runAsGroup: 3000
    fsGroup: 2000
  containers:
  - name: sec-ctx-demo
    image: busybox
    command: ["sh", "-c", "sleep 1h"]
```

Để biết cấu hình security context nâng cao, bao gồm capability, seccomp profile và các tùy chọn bảo mật chi tiết, xem phần [các khái niệm về bảo mật](/docs/concepts/security/).

* Để tìm hiểu về các ràng buộc bảo mật ở cấp kernel mà bạn có thể dùng,
  xem [Các ràng buộc bảo mật của Linux kernel cho Pod và container](/docs/concepts/security/linux-kernel-security-constraints).
* Để tìm hiểu thêm về security context của Pod, xem
  [Cấu hình Security Context cho Pod hoặc Container](/docs/tasks/configure-pod-container/security-context/).

## Yêu cầu và giới hạn tài nguyên

Khi chỉ định một Pod, bạn có thể tùy chọn chỉ định mỗi container cần bao nhiêu mỗi loại tài nguyên.
Các tài nguyên thường được chỉ định nhất là CPU và bộ nhớ (RAM).

Khi bạn chỉ định _yêu cầu_ tài nguyên cho các container trong một Pod,
kube-scheduler dùng thông tin này để quyết định đặt Pod lên node nào.
Khi bạn chỉ định _giới hạn_ tài nguyên cho một container, kubelet thực thi
các giới hạn đó để container đang chạy không được dùng nhiều tài nguyên
hơn giới hạn bạn đã đặt.

Giới hạn CPU được thực thi bằng cách CPU throttling. Khi một container tiến gần
giới hạn CPU, kernel hạn chế quyền truy cập CPU của nó. Giới hạn bộ nhớ được kernel thực thi
bằng cách kill do hết bộ nhớ (out-of-memory, OOM) khi một container vượt quá giới hạn.

{{< note >}}
Việc đặt giới hạn CPU đi kèm một sự đánh đổi. Giới hạn CPU giúp ngăn chặn các vấn đề
noisy neighbor, khi một workload đơn lẻ chiếm hết tài nguyên của các workload khác trên cùng node. Điều này
đặc biệt quan trọng trong các môi trường multi-tenant. Tuy nhiên, giới hạn CPU có thể gây ra
throttling ngay cả khi node còn dư công suất CPU, có thể làm giảm hiệu năng của các workload
nhạy cảm với độ trễ. Việc có nên đặt giới hạn CPU hay không phụ thuộc vào
môi trường, đặc điểm workload và yêu cầu cô lập của bạn.
{{< /note >}}

Để biết chi tiết về đơn vị tài nguyên, hành vi thực thi và các ví dụ cấu hình,
xem [Quản lý tài nguyên cho Pod và Container](/docs/concepts/configuration/manage-resources-containers/).

## Static Pod

_Static Pod_ được quản lý trực tiếp bởi daemon kubelet trên một node cụ thể,
mà không có {{< glossary_tooltip text="API server" term_id="kube-apiserver" >}}
quan sát chúng.
Trong khi hầu hết Pod được quản lý bởi control plane (ví dụ, một
{{< glossary_tooltip text="Deployment" term_id="deployment" >}}), thì với static
Pod, kubelet trực tiếp giám sát từng static Pod (và khởi động lại nếu nó gặp sự cố).

Static Pod luôn được gắn với một {{< glossary_tooltip term_id="kubelet" >}} trên một node cụ thể.
Công dụng chính của static Pod là chạy một control plane tự lưu trữ (self-hosted): nói cách khác,
dùng kubelet để giám sát từng [thành phần control plane](/docs/concepts/architecture/#control-plane-components).

Để biết chi tiết, xem [Static Pod](/docs/concepts/workloads/pods/static-pods/).

## Pod có nhiều container {#how-pods-manage-multiple-containers}

Pod được thiết kế để hỗ trợ nhiều tiến trình phối hợp với nhau (dưới dạng container) tạo thành
một đơn vị dịch vụ thống nhất. Các container trong một Pod được tự động đặt cùng vị trí và
lập lịch cùng nhau trên cùng một máy vật lý hoặc máy ảo trong cluster. Các container
có thể chia sẻ tài nguyên và phụ thuộc, giao tiếp với nhau, và phối hợp
về thời điểm và cách chúng kết thúc.

<!--intentionally repeats some text from earlier in the page, with more detail -->
Pod trong một cluster Kubernetes được dùng theo hai cách chính:

* **Pod chạy một container duy nhất**. Mô hình "một container cho mỗi Pod" là
  trường hợp sử dụng phổ biến nhất của Kubernetes; trong trường hợp này, bạn có thể xem một Pod như một
  lớp bao quanh một container duy nhất; Kubernetes quản lý các Pod thay vì quản lý
  trực tiếp các container.
* **Pod chạy nhiều container cần phối hợp với nhau**. Một Pod có thể
  đóng gói một ứng dụng gồm
  nhiều container đặt cùng vị trí gắn kết
  chặt chẽ và cần chia sẻ tài nguyên. Các container đặt cùng vị trí này
  tạo thành một đơn vị dịch vụ thống nhất duy nhất, ví dụ một container phục vụ công khai dữ liệu
  lưu trong một volume dùng chung, trong khi một
  {{< glossary_tooltip text="sidecar container" term_id="sidecar-container" >}} riêng
  làm mới hoặc cập nhật các tệp đó.
  Pod bao bọc các container này, tài nguyên lưu trữ và một danh tính mạng
  tạm thời lại với nhau thành một đơn vị duy nhất.

Ví dụ, bạn có thể có một container đóng vai trò web server cho các tệp trong một volume dùng chung, và một
[sidecar container](/docs/concepts/workloads/pods/sidecar-containers/)
riêng cập nhật các tệp đó từ một nguồn từ xa, như trong sơ đồ sau:

{{< figure src="/images/docs/pod.svg" alt="Sơ đồ tạo Pod" class="diagram-medium" >}}

Một số Pod có {{< glossary_tooltip text="init container" term_id="init-container" >}}
cùng với {{< glossary_tooltip text="app container" term_id="app-container" >}}.
Theo mặc định, init container chạy và hoàn thành trước khi các app container được khởi động.

Bạn cũng có thể có các [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/)
cung cấp các dịch vụ phụ trợ cho Pod ứng dụng chính (ví dụ: một service mesh).

{{< feature-state feature_gate_name="SidecarContainers" >}}

Được bật theo mặc định, [feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `SidecarContainers`
cho phép bạn chỉ định `restartPolicy: Always` cho các init container.
Việc đặt chính sách khởi động lại `Always` đảm bảo các container mà bạn đặt chính sách này
được coi là _sidecar_ và được giữ chạy trong suốt vòng đời của Pod.
Các container mà bạn định nghĩa tường minh là sidecar container
khởi động trước Pod ứng dụng chính và tiếp tục chạy cho đến khi Pod
bị tắt.


## Container probe

Một _probe_ là một chẩn đoán được kubelet thực hiện định kỳ trên một container.
Để thực hiện chẩn đoán, kubelet có thể gọi các hành động khác nhau:

- `ExecAction` (thực hiện với sự trợ giúp của container runtime)
- `TCPSocketAction` (được kubelet kiểm tra trực tiếp)
- `HTTPGetAction` (được kubelet kiểm tra trực tiếp)

Bạn có thể đọc thêm về [probe](/docs/concepts/workloads/pods/pod-lifecycle/#container-probes)
trong tài liệu Vòng đời của Pod.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [vòng đời của một Pod](/docs/concepts/workloads/pods/pod-lifecycle/).
* Đọc về [PodDisruptionBudget](/docs/concepts/workloads/pods/disruptions/)
  và cách bạn có thể dùng nó để quản lý tính sẵn sàng của ứng dụng trong lúc xảy ra disruption.
* Pod là một resource cấp cao nhất trong Kubernetes REST API.
  Định nghĩa đối tượng {{< api-reference page="core/pod-v1" >}}
  mô tả chi tiết đối tượng này.
* [The Distributed System Toolkit: Patterns for Composite Containers](/blog/2015/06/the-distributed-system-toolkit-patterns/) giải thích các cách bố trí phổ biến cho Pod có nhiều hơn một container.
* Đọc về [Pod topology spread constraints](/docs/concepts/scheduling-eviction/topology-spread-constraints/)
* Đọc [Cấu hình Pod nâng cao](/docs/concepts/workloads/pods/advanced-pod-config/) để tìm hiểu chi tiết chủ đề này.
  Trang đó bao gồm các khía cạnh cấu hình Pod ngoài những điều cơ bản, gồm:
  * PriorityClass
  * RuntimeClass
  * các cách nâng cao để cấu hình _lập lịch_: cách Kubernetes quyết định Pod nên chạy trên node nào.

Để hiểu bối cảnh vì sao Kubernetes bao bọc một Pod API chung trong các resource khác
(chẳng hạn {{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}} hoặc
{{< glossary_tooltip text="Deployment" term_id="deployment" >}}),
bạn có thể đọc về các hệ thống đi trước, gồm:

* [Aurora](https://aurora.apache.org/documentation/latest/reference/configuration/#job-schema)
* [Borg](https://research.google/pubs/large-scale-cluster-management-at-google-with-borg/)
* [Marathon](https://github.com/d2iq-archive/marathon)
* [Omega](https://research.google/pubs/pub41684/)
* [Tupperware](https://engineering.fb.com/data-center-engineering/tupperware/).
