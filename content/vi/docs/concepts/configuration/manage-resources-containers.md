---
title: Quản lý tài nguyên cho Containers
content_type: concept
weight: 40
feature:
  title: Tự động đóng gói
  description: >
    Tự động đặt các container dựa trên yêu cầu tài nguyên của chúng và các ràng buộc khác,
    trong khi không ảnh hưởng đến tính khả dụng. Kết hợp các khối công việc quan trọng và
    best-effort để tăng hiệu suất sử dụng và tiết kiệm thêm tài nguyên.
---

<!-- overview -->

Khi bạn chỉ định một {{< glossary_tooltip term_id="pod" >}}, bạn có thể tùy chọn chỉ định lượng mỗi loại tài nguyên mà một 
{{< glossary_tooltip text="container" term_id="container" >}} cần. Các tài nguyên phổ biến nhất để chỉ định là CPU và bộ nhớ 
(RAM); ngoài ra còn có các tài nguyên khác.

Khi bạn chỉ định _yêu cầu_ (request) tài nguyên cho các container trong một Pod,
{{< glossary_tooltip text="kube-scheduler" term_id="kube-scheduler" >}} sử dụng thông tin này để quyết định đặt Pod lên node nào. 
Khi bạn chỉ định _giới hạn_ (limit) tài nguyên cho một container, {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} thực thi các 
giới hạn đó để container đang chạy không được phép sử dụng nhiều tài nguyên đó hơn 
giới hạn mà bạn đã đặt. kubelet cũng dành riêng ít nhất lượng tài nguyên hệ thống bằng 
lượng _yêu cầu_ đó để container đó sử dụng.

<!-- body -->

## Yêu cầu và giới hạn tài nguyên {#requests-and-limits}

Nếu node nơi Pod đang chạy còn đủ một loại tài nguyên, thì một container có thể (và được phép)
sử dụng nhiều tài nguyên hơn mức `request` mà nó chỉ định cho tài nguyên đó.

Ví dụ, nếu bạn đặt `memory` request là 256 MiB cho một container, và container đó nằm trong
một Pod được lập lịch lên một Node có 8GiB bộ nhớ và không có Pod nào khác, thì container có thể thử sử dụng
nhiều RAM hơn.

Giới hạn thì lại là một câu chuyện khác. Cả giới hạn `cpu` và `memory` đều được kubelet (và
{{< glossary_tooltip text="container runtime" term_id="container-runtime" >}}) áp dụng,
và cuối cùng được kernel thực thi. Trên các node Linux, kernel Linux
thực thi các giới hạn bằng
{{< glossary_tooltip text="cgroups" term_id="cgroup" >}}.
Cách thực thi giới hạn `cpu` và `memory` hơi khác nhau.

Giới hạn `cpu` được thực thi bằng cách điều tiết CPU (CPU throttling). Khi một container tiến gần đến
giới hạn `cpu` của nó, kernel sẽ hạn chế quyền truy cập CPU tương ứng với
giới hạn của container. Do đó, giới hạn `cpu` là một giới hạn cứng do kernel thực thi.
Các container không thể sử dụng nhiều CPU hơn mức được chỉ định trong giới hạn `cpu` của chúng.

Giới hạn `memory` được kernel thực thi bằng cách kill do hết bộ nhớ (out of memory, OOM). Khi
một container sử dụng nhiều hơn giới hạn `memory` của nó, kernel có thể chấm dứt container đó. Tuy nhiên,
việc chấm dứt chỉ xảy ra khi kernel phát hiện áp lực bộ nhớ. Do đó, một
container cấp phát bộ nhớ quá mức có thể không bị kill ngay lập tức. Điều này có nghĩa là
giới hạn `memory` được thực thi theo kiểu phản ứng (reactive). Một container có thể sử dụng nhiều bộ nhớ hơn
giới hạn `memory` của nó, nhưng nếu làm vậy, nó có thể bị kill.

{{< note >}}
Có một tính năng `MemoryQoS` bổ sung việc điều tiết bộ nhớ và tùy chọn dự trữ bộ nhớ
theo tầng trên các node Linux dùng cgroup v2. Để biết chi tiết, xem
[Memory QoS với cgroup v2](/docs/concepts/workloads/pods/pod-qos/#memory-qos-with-cgroup-v2).
{{< /note >}}

{{< note >}}
Nếu bạn chỉ định giới hạn cho một tài nguyên nhưng không chỉ định request nào, và không có cơ chế
nào tại thời điểm admission áp dụng request mặc định cho tài nguyên đó, thì Kubernetes sao chép giới hạn
mà bạn đã chỉ định và dùng nó làm giá trị được yêu cầu cho tài nguyên đó.
{{< /note >}}

## Các loại tài nguyên

Một _loại tài nguyên_ (resource type) có một đơn vị cơ sở và có thể được yêu cầu, bị giới hạn, hoặc cả hai.
Kubernetes có các loại tài nguyên tích hợp sau:

| Loại tài nguyên | Mô tả | Đơn vị cơ sở |
|---|---|---|
| `cpu` | Xử lý tính toán | cpu (core) |
| `memory` | RAM | Byte |
| `ephemeral-storage` | [Local ephemeral storage](/docs/concepts/storage/ephemeral-storage/) | Byte |
| `hugepages-<size>` | [Huge pages](#huge-pages) (chỉ Linux) | Byte |

Các cluster cũng có thể cung cấp
[extended resource](/docs/concepts/configuration/manage-resources-containers/#extended-resources)
(các tài nguyên có tên tùy chỉnh, thường được các device plugin cung cấp).

### Huge pages {#huge-pages}

Với các workload Linux, bạn có thể chỉ định tài nguyên _huge page_.
Huge pages là một tính năng riêng của Linux, trong đó kernel của node cấp phát các khối bộ nhớ
lớn hơn nhiều so với kích thước page mặc định.

Ví dụ, trên một hệ thống có kích thước page mặc định là 4KiB, bạn có thể chỉ định giới hạn
`hugepages-2Mi: 80Mi`. Nếu container cố cấp phát hơn 40 huge page 2MiB (tổng cộng
80 MiB), việc cấp phát đó sẽ thất bại.

{{< note >}}
Bạn không thể overcommit các tài nguyên `hugepages-*`.
Điều này khác với các tài nguyên `memory` và `cpu`.
{{< /note >}}

CPU và bộ nhớ được gọi chung là *tài nguyên tính toán* (compute resources), hay *tài nguyên*. Tài nguyên
tính toán là các đại lượng đo lường được, có thể được yêu cầu, cấp phát và
tiêu thụ. Chúng khác với
[API resource](/docs/concepts/overview/kubernetes-api/). API resource, chẳng hạn Pod và
[Service](/docs/concepts/services-networking/service/), là các đối tượng có thể được đọc và sửa đổi
thông qua Kubernetes API server.

## Yêu cầu và giới hạn tài nguyên của Pod và container

Với mỗi container, bạn có thể chỉ định giới hạn và yêu cầu tài nguyên,
bao gồm các mục sau:

* `spec.containers[].resources.limits.cpu`
* `spec.containers[].resources.limits.memory`
* `spec.containers[].resources.limits.ephemeral-storage`
* `spec.containers[].resources.limits.hugepages-<size>`
* `spec.containers[].resources.requests.cpu`
* `spec.containers[].resources.requests.memory`
* `spec.containers[].resources.requests.ephemeral-storage`
* `spec.containers[].resources.requests.hugepages-<size>`

Mặc dù bạn chỉ có thể chỉ định yêu cầu và giới hạn cho từng container riêng lẻ,
việc xem xét tổng thể yêu cầu và giới hạn tài nguyên của
một Pod cũng hữu ích.
Với một tài nguyên cụ thể, *request/limit hiệu lực* (effective request/limit) của Pod tổng hợp tài nguyên đó trên
các container của nó. Vì các init container chạy trước các container khác, đây không phải là một phép
cộng đơn thuần; xem
[Chia sẻ tài nguyên trong các container](/docs/concepts/workloads/pods/init-containers/#resource-sharing-within-containers)
để biết cách tính. Mọi [Pod overhead](/docs/concepts/scheduling-eviction/pod-overhead/) được cộng thêm
vào, và [tài nguyên cấp Pod](#pod-level-resource-specification), nếu bạn đặt, sẽ thay thế
giá trị tổng hợp cho các tài nguyên mà chúng nêu tên.

### Giới hạn không được chỉ định và giới hạn bằng không {#unspecified-and-zero-limits}

Khi giới hạn của một container không được chỉ định hoặc được đặt là `0`, hành vi phụ thuộc vào
loại tài nguyên:

* Với `cpu` và `memory`, kubelet coi giới hạn `0` giống như không chỉ định giới hạn
  nào cả.
  Nếu Pod đặt giới hạn cấp Pod cho tài nguyên đó, kubelet cấp cho container
  giới hạn cấp Pod. Nếu không, không có gì giới hạn container đó.
* Với `hugepages-<size>`, không chỉ định giới hạn có nghĩa giống như giới hạn `0`, và
  container không thể cấp phát huge page của kích thước đó — trừ khi Pod chỉ định giới hạn
  `hugepages-<size>` [cấp Pod](#pod-level-resource-specification), mà container
  sẽ kế thừa. Bạn không thể overcommit huge page, nên một container cần chúng phải có
  giới hạn, của chính nó hoặc của Pod.

kubelet cũng đặt các giới hạn cgroup cho toàn bộ Pod. Nếu bạn không chỉ định
giới hạn cấp Pod, nó suy ra chúng từ giới hạn của các container:

* Với `cpu` và `memory`, giá trị tổng hợp các giới hạn của container chỉ được áp dụng nếu mọi init
  container và mọi container thông thường đều chỉ định giới hạn cho tài nguyên đó. Nếu bất kỳ container nào
  để giới hạn không được chỉ định hoặc đặt là `0`, container đó có thể sử dụng bao nhiêu tùy ý node
  cho phép, nên toàn bộ Pod cũng không bị giới hạn đối với tài nguyên đó.
* Với `hugepages-<size>`, Pod nhận lượng tổng hợp cho kích thước page đó. Huge page
  không thể bị overcommit, nên request và limit của mọi container bằng nhau và không có
  trường hợp chỉ định một phần.

## Đặc tả tài nguyên cấp Pod {#pod-level-resource-specification}

{{< feature-state feature_gate_name="PodLevelResources" >}}

Bạn có thể chỉ định yêu cầu và giới hạn tài nguyên ở cấp Pod.
Ở cấp Pod, Kubernetes {{< skew currentVersion >}}
chỉ hỗ trợ yêu cầu hoặc giới hạn tài nguyên cho một số loại tài nguyên cụ thể: `cpu` và /
hoặc `memory` và / hoặc `hugepages`. Với tính năng này, Kubernetes cho phép bạn khai báo một ngân sách
tài nguyên tổng thể cho Pod, điều này đặc biệt hữu ích khi xử lý số lượng lớn
container mà việc đánh giá chính xác nhu cầu tài nguyên của từng container có thể khó khăn.
Ngoài ra, nó cho phép các container trong một Pod chia sẻ tài nguyên nhàn rỗi với
nhau, cải thiện hiệu suất sử dụng tài nguyên.

Với một Pod, bạn có thể chỉ định giới hạn và yêu cầu tài nguyên cho CPU và bộ nhớ bằng cách bao gồm các mục sau:
* `spec.resources.limits.cpu`
* `spec.resources.limits.memory`
* `spec.resources.limits.hugepages-<size>`
* `spec.resources.requests.cpu`
* `spec.resources.requests.memory`
* `spec.resources.requests.hugepages-<size>`

## Đơn vị tài nguyên trong Kubernetes

### Đơn vị tài nguyên CPU {#meaning-of-cpu}

Giới hạn và yêu cầu cho tài nguyên CPU được đo bằng đơn vị *cpu*.
Trong Kubernetes, 1 đơn vị CPU tương đương **1 core CPU vật lý**,
hoặc **1 core ảo**, tùy node là một máy chủ vật lý
hay một máy ảo chạy bên trong máy vật lý.

Cho phép yêu cầu theo phân số. Khi bạn định nghĩa một container với
`spec.containers[].resources.requests.cpu` đặt là `0.5`, bạn đang yêu cầu lượng
thời gian CPU bằng một nửa so với khi bạn yêu cầu `1.0` CPU.
Với đơn vị tài nguyên CPU, biểu thức [quantity](/docs/reference/kubernetes-api/common-definitions/quantity/) `0.1` tương đương với
biểu thức `100m`, có thể đọc là "một trăm millicpu". Một số người nói
"một trăm millicore", và điều này được hiểu là có cùng nghĩa.

Tài nguyên CPU luôn được chỉ định là một lượng tuyệt đối, không bao giờ là lượng tương đối. Ví dụ,
`500m` CPU biểu thị gần như cùng một sức mạnh tính toán dù container đó
chạy trên máy một core, hai core hay 48 core.

{{< note >}}
Kubernetes không cho phép bạn chỉ định tài nguyên CPU với độ chính xác nhỏ hơn
`1m` hay `0.001` CPU. Để tránh vô tình dùng một giá trị CPU không hợp lệ, nên chỉ định đơn vị CPU bằng dạng milliCPU 
thay vì dạng thập phân khi dùng ít hơn 1 đơn vị CPU. 

Ví dụ, bạn có một Pod dùng `5m` hay `0.005` CPU và muốn giảm
tài nguyên CPU của nó. Với dạng thập phân, khó nhận ra `0.0005` CPU
là giá trị không hợp lệ, trong khi với dạng milliCPU, dễ nhận ra
`0.5m` là giá trị không hợp lệ.
{{< /note >}}

### Đơn vị tài nguyên bộ nhớ {#meaning-of-memory}

Giới hạn và yêu cầu cho `memory` được đo bằng byte. Bạn có thể biểu diễn bộ nhớ bằng
một số nguyên thuần hoặc một số dấu chấm tĩnh dùng một trong các hậu tố
[quantity](/docs/reference/kubernetes-api/common-definitions/quantity/) sau:
E, P, T, G, M, k. Bạn cũng có thể dùng các hậu tố lũy thừa của hai tương đương: Ei, Pi, Ti, Gi,
Mi, Ki. Kubernetes API cũng cho phép hậu tố m (cho millibyte: 1/1000 byte),
nhưng việc chỉ định như vậy không hữu ích: bạn luôn phải gán số byte nguyên, hoặc đôi khi là các khối lớn hơn như bội số của 1 gibibyte.

Dưới đây là một số ví dụ về lượng bộ nhớ biểu diễn xấp xỉ cùng một giá trị:

```shell
128974848, 129e6, 129M,  128974848000m, 123Mi
```

Hãy chú ý chữ hoa chữ thường của các hậu tố. "M" nghĩa là megabyte, còn "m" nghĩa là millibyte. Nếu bạn yêu cầu `400m` bộ nhớ, đó là yêu cầu 0.4 byte. Người gõ như vậy có lẽ muốn yêu cầu 400 mebibyte (`400Mi`)
hoặc 400 megabyte (`400M`).

## Ví dụ về tài nguyên của container {#example-1}

Pod sau có hai container. Cả hai container đều được định nghĩa với yêu cầu
0.25 CPU
và 64MiB (2<sup>26</sup> byte) bộ nhớ. Mỗi container có giới hạn 0.5
CPU và 128MiB bộ nhớ. Bạn có thể nói Pod có yêu cầu 0.5 CPU và 128
MiB bộ nhớ, và giới hạn 1 CPU và 256MiB bộ nhớ.

```yaml
---
apiVersion: v1
kind: Pod
metadata:
  name: frontend
spec:
  containers:
  - name: app
    image: images.my-company.example/app:v4
    resources:
      requests:
        memory: "64Mi"
        cpu: "250m"
      limits:
        memory: "128Mi"
        cpu: "500m"
  - name: log-aggregator
    image: images.my-company.example/log-aggregator:v6
    resources:
      requests:
        memory: "64Mi"
        cpu: "250m"
      limits:
        memory: "128Mi"
        cpu: "500m"
```

## Ví dụ về tài nguyên của Pod {#example-2}

{{< feature-state feature_gate_name="PodLevelResources" >}}

Pod sau có yêu cầu tường minh 1 CPU và 100 MiB bộ nhớ, và giới hạn
tường minh 1 CPU và 200 MiB bộ nhớ. Container `pod-resources-demo-ctr-1`
có yêu cầu và giới hạn được đặt tường minh. Tuy nhiên, container
`pod-resources-demo-ctr-2` sẽ chỉ chia sẻ các tài nguyên khả dụng
trong phạm vi tài nguyên của Pod, vì nó không có yêu cầu và giới hạn
được đặt tường minh.

{{% code_sample file="pods/resource/pod-level-resources.yaml" %}}

## Cách các Pod có yêu cầu tài nguyên được lập lịch

Khi bạn tạo một Pod, scheduler của Kubernetes chọn một node để Pod
chạy trên đó. Mỗi node có dung lượng tối đa cho từng loại tài nguyên: lượng
CPU và bộ nhớ mà nó có thể cung cấp cho các Pod. Scheduler đảm bảo rằng,
với mỗi loại tài nguyên, tổng yêu cầu tài nguyên của các container
đã được lập lịch nhỏ hơn dung lượng của node.
Lưu ý rằng dù mức sử dụng tài nguyên bộ nhớ
hoặc CPU thực tế trên các node rất thấp, scheduler vẫn từ chối đặt
một Pod lên node nếu việc kiểm tra dung lượng không đạt. Điều này bảo vệ khỏi tình trạng
thiếu tài nguyên trên node khi mức sử dụng tài nguyên tăng lên sau đó, ví dụ, trong
giờ cao điểm hằng ngày của tốc độ request.

## Cách Kubernetes áp dụng yêu cầu và giới hạn tài nguyên {#how-pods-with-resource-limits-are-run}

Khi kubelet khởi động một container như một phần của Pod, kubelet truyền các
yêu cầu và giới hạn bộ nhớ và CPU của container đó cho container runtime.

Trên Linux, container runtime thường cấu hình
{{< glossary_tooltip text="cgroups" term_id="cgroup" >}} của kernel để áp dụng và thực thi các
giới hạn mà bạn đã định nghĩa.

- Giới hạn CPU định nghĩa một mức trần cứng về lượng thời gian CPU mà container có thể sử dụng.
  Trong mỗi khoảng lập lịch (time slice), kernel Linux kiểm tra xem giới hạn này
  có bị vượt quá không; nếu có, kernel chờ trước khi cho phép cgroup đó tiếp tục thực thi.
- Yêu cầu CPU thường định nghĩa một trọng số. Nếu nhiều container (cgroup) khác nhau
  muốn chạy trên một hệ thống bị tranh chấp, các workload có yêu cầu CPU lớn hơn được cấp
  nhiều thời gian CPU hơn các workload có yêu cầu nhỏ.
- Yêu cầu bộ nhớ chủ yếu được dùng khi lập lịch Pod (của Kubernetes). Trên node dùng
  cgroups v2, container runtime có thể dùng yêu cầu bộ nhớ như một gợi ý để đặt
  `memory.min` và `memory.low`.
- Giới hạn bộ nhớ định nghĩa mức giới hạn bộ nhớ cho cgroup đó. Nếu container cố
  cấp phát nhiều bộ nhớ hơn giới hạn này, hệ thống con out-of-memory của kernel Linux được kích hoạt
  và thường can thiệp bằng cách dừng một trong các tiến trình trong container đã cố
  cấp phát bộ nhớ. Nếu tiến trình đó là PID 1 của container, và container được đánh dấu
  là có thể khởi động lại, Kubernetes sẽ khởi động lại container.
- Giới hạn bộ nhớ của Pod hoặc container cũng có thể áp dụng cho các page trong các volume
  dựa trên bộ nhớ, chẳng hạn `emptyDir`. kubelet theo dõi các volume emptyDir `tmpfs` như mức sử dụng
  bộ nhớ của container, thay vì như [ephemeral storage](/docs/concepts/storage/ephemeral-storage/) cục bộ.
  Khi dùng `emptyDir` dựa trên bộ nhớ,
  hãy nhớ kiểm tra các lưu ý [bên dưới](#memory-backed-emptydir).

Nếu một container vượt quá yêu cầu bộ nhớ của nó và node chạy nó nói chung bị thiếu
bộ nhớ, nhiều khả năng Pod mà container thuộc về sẽ bị
{{< glossary_tooltip text="đuổi (evict)" term_id="eviction" >}}.

Một container có thể được hoặc không được phép vượt quá giới hạn CPU của nó trong thời gian dài.
Tuy nhiên, các container runtime không chấm dứt Pod hay container vì sử dụng CPU quá mức.

Để xác định một container không thể được lập lịch hay đang bị kill do giới hạn tài nguyên,
xem phần [Khắc phục sự cố](#troubleshooting).

### Thay đổi kích thước tài nguyên của container

Sau khi tạo một Pod, bạn có thể cần điều chỉnh tài nguyên CPU hoặc bộ nhớ của nó dựa trên
các mẫu sử dụng thực tế. Kubernetes cung cấp hai cách để thay đổi kích thước tài nguyên của Pod:

#### Thay đổi kích thước tại chỗ {#pod-resize-inplace}
{{< feature-state feature_gate_name="InPlacePodVerticalScaling" >}}

Bạn có thể sửa `requests` và `limits` CPU và bộ nhớ của các container
trong một Pod đang chạy mà không cần tạo lại nó. Việc này được gọi là _in-place Pod vertical scaling_
hay _in-place Pod resize_. Để thực hiện thay đổi kích thước tại chỗ, hãy cập nhật đặc tả tài nguyên
của container bằng subresource `/resize` của Pod. Bạn có thể kiểm soát việc có cần khởi động lại
container hay không bằng cách đặt trường `resizePolicy` trong đặc tả container.

{{< note >}}
Thay đổi kích thước tại chỗ hiện áp dụng cho các tài nguyên cấp container. Để thay đổi kích thước
tài nguyên cấp Pod, xem [Thay đổi kích thước tài nguyên CPU và bộ nhớ của Pod](/docs/tasks/configure-pod-container/resize-pod-resources/).
{{< /note >}}

{{< note >}}
{{< feature-state feature_gate_name="InPlacePodVerticalScalingSchedulerPreemption" >}}

Khi feature gate `InPlacePodVerticalScalingSchedulerPreemption` được bật,
các yêu cầu thay đổi kích thước tại chỗ bị trì hoãn có thể khiến `kube-scheduler` preempt
các Pod có độ ưu tiên thấp hơn trên node được gán để nhường chỗ cho việc thay đổi kích thước.
Để biết thêm chi tiết, xem
[Preemption cho việc thay đổi kích thước Pod tại chỗ](/docs/concepts/scheduling-eviction/pod-priority-preemption/#preemption-for-in-place-pod-resize).
{{< /note >}}

#### Thay đổi kích thước bằng cách khởi chạy các Pod thay thế

Cách tiếp cận cloud native để thay đổi tài nguyên của một Pod là cập nhật Pod template
trong đối tượng workload (chẳng hạn Deployment hoặc StatefulSet) và để controller
của workload thay thế các Pod bằng các Pod mới có tài nguyên đã cập nhật. Cách này
hoạt động với mọi phiên bản Kubernetes và có thể thay đổi bất kỳ đặc tả Pod nào.

Để biết thêm chi tiết về việc thay đổi kích thước Pod, xem [Thay đổi kích thước Pod](/docs/concepts/workloads/pods/pod-lifecycle/#pod-resize).
Để xem hướng dẫn chi tiết về thay đổi kích thước tại chỗ, xem
[Thay đổi kích thước tài nguyên CPU và bộ nhớ được gán cho Container](/docs/tasks/configure-pod-container/resize-container-resources/).
Bạn cũng có thể dùng [Vertical Pod Autoscaler](/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/)
để tự động quản lý các đề xuất tài nguyên cho Pod.

### Giám sát mức sử dụng tài nguyên tính toán và bộ nhớ

kubelet báo cáo mức sử dụng tài nguyên của một Pod như một phần của
[`status`](/docs/concepts/overview/working-with-objects/#object-spec-and-status) của Pod.

Nếu các [công cụ giám sát](/docs/tasks/debug/debug-cluster/resource-usage-monitoring/) tùy chọn
có sẵn trong cluster của bạn, thì mức sử dụng tài nguyên của Pod có thể được lấy hoặc
trực tiếp từ [Metrics API](/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/#metrics-api)
hoặc từ các công cụ giám sát của bạn.

### Những lưu ý đối với volume `emptyDir` dựa trên bộ nhớ {#memory-backed-emptydir}

{{< note >}}
{{< feature-state feature_gate_name="InPlacePodVerticalScalingMemoryBackedVolumes" >}}

Khi feature gate `InPlacePodVerticalScalingMemoryBackedVolumes` được bật, bạn có thể điều chỉnh động `sizeLimit` của một volume `emptyDir` dựa trên bộ nhớ (`medium: Memory`) trên một Pod đang chạy mà không cần tạo lại Pod hay khởi động lại container. Để xem hướng dẫn từng bước, xem [Thay đổi kích thước tài nguyên CPU và bộ nhớ được gán cho Container](/docs/tasks/configure-pod-container/resize-container-resources/#resizing-memory-backed-emptydir-volumes).
{{< /note >}}

{{< caution >}}
Nếu bạn không chỉ định `sizeLimit` cho một volume `emptyDir`, volume đó có thể
tiêu thụ tới giới hạn bộ nhớ của Pod đó (`Pod.spec.containers[].resources.limits.memory`).
Nếu bạn không đặt giới hạn bộ nhớ, Pod không có cận trên nào cho mức tiêu thụ bộ nhớ,
và có thể tiêu thụ toàn bộ bộ nhớ khả dụng trên node. Kubernetes lập lịch các Pod dựa trên
yêu cầu tài nguyên (`Pod.spec.containers[].resources.requests`) và sẽ không
xét mức sử dụng bộ nhớ vượt quá yêu cầu khi quyết định liệu một Pod khác có vừa
trên một node nhất định hay không. Điều này có thể dẫn đến từ chối dịch vụ và khiến hệ điều hành xử lý
hết bộ nhớ (OOM). Có thể tạo bất kỳ số lượng `emptyDir` nào
có khả năng tiêu thụ toàn bộ bộ nhớ khả dụng trên node, khiến OOM
dễ xảy ra hơn.
{{< /caution >}}

Xét từ góc độ quản lý bộ nhớ, có một số điểm tương đồng giữa
việc một tiến trình dùng bộ nhớ làm vùng làm việc và việc dùng `emptyDir`
dựa trên bộ nhớ. Nhưng khi dùng bộ nhớ làm volume, như `emptyDir` dựa trên bộ nhớ,
có những điểm bổ sung dưới đây mà bạn cần cẩn thận:

* Các tệp lưu trên volume dựa trên bộ nhớ gần như hoàn toàn do
  ứng dụng của người dùng quản lý. Không giống khi dùng làm vùng làm việc cho một tiến trình, bạn không thể
  dựa vào những thứ như garbage collection ở cấp ngôn ngữ.
* Mục đích của việc ghi tệp vào một volume là để lưu dữ liệu hoặc truyền nó giữa các
  ứng dụng. Cả Kubernetes lẫn hệ điều hành đều có thể không tự động xóa tệp
  khỏi một volume, nên bộ nhớ mà các tệp đó sử dụng không thể được thu hồi khi
  hệ thống hoặc Pod chịu áp lực bộ nhớ.
* `emptyDir` dựa trên bộ nhớ hữu ích nhờ hiệu năng của nó, nhưng bộ nhớ
  nhìn chung nhỏ hơn nhiều về dung lượng và đắt hơn nhiều so với các phương tiện lưu trữ khác,
  chẳng hạn ổ đĩa hoặc SSD. Dùng lượng lớn bộ nhớ cho các volume `emptyDir`
  có thể ảnh hưởng đến hoạt động bình thường của Pod hoặc của toàn bộ node,
  nên cần được dùng cẩn thận.

Nếu bạn đang quản trị một cluster hoặc namespace, bạn cũng có thể đặt
[ResourceQuota](/docs/concepts/policy/resource-quotas/) để giới hạn việc sử dụng bộ nhớ;
bạn cũng có thể muốn định nghĩa một [LimitRange](/docs/concepts/policy/limit-range/)
để thực thi thêm.
Nếu mọi container trong một Pod chỉ định giới hạn bộ nhớ, hoặc chính Pod chỉ định một giới hạn, thì
kích thước tối đa của volume `emptyDir` dựa trên bộ nhớ là giới hạn bộ nhớ của Pod. Nếu không,
volume có thể tăng tới mức bộ nhớ allocatable của node.

Như một giải pháp thay thế, quản trị viên cluster có thể thực thi giới hạn kích thước cho
các volume `emptyDir` trong các Pod mới bằng một cơ chế chính sách như
[ValidatingAdmissionPolicy](/docs/reference/access-authn-authz/validating-admission-policy).

## Local ephemeral storage {#local-ephemeral-storage}

Để biết các khái niệm chung về local ephemeral storage và gợi ý về việc
cấu hình yêu cầu và/hoặc giới hạn của ephemeral storage cho một container,
vui lòng xem trang [local ephemeral storage](/docs/concepts/storage/ephemeral-storage/).

### Giám sát tài nguyên cho local ephemeral storage

kubelet có thể đo lượng local ephemeral storage đang được sử dụng. Nó 
thực hiện việc này miễn là bạn đã bật tính năng cô lập dung lượng local ephemeral storage.

Kubernetes theo dõi lượng ephemeral storage mà một Pod sử dụng từ các nguồn sau:
* Việc ghi vào lớp có thể ghi (rootfs) của container, các image container, hoặc cả hai.
* Việc ghi vào các volume `emptyDir` cục bộ.
* Log của chính Pod (thường được lưu dưới `/var/log/pods`).
* Các tệp hệ thống do Kubernetes quản lý được ánh xạ vào Pod, chẳng hạn `/etc/hosts`.

## Extended resources {#extended-resources}

Extended resources là các tên tài nguyên đầy đủ (fully-qualified) nằm ngoài miền
`kubernetes.io`. Chúng cho phép các operator của cluster công bố và người dùng
sử dụng các tài nguyên không phải tích hợp sẵn của Kubernetes.

Cần hai bước để sử dụng Extended Resources. Thứ nhất, operator của cluster
phải công bố một Extended Resource. Thứ hai, người dùng phải yêu cầu
Extended Resource đó trong các Pod.

### Quản lý extended resources

#### Extended resources cấp node

Extended resources cấp node gắn với các node.

##### Tài nguyên do device plugin quản lý
Xem [Device
Plugin](/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/)
để biết cách công bố các tài nguyên do device plugin quản lý trên từng node.

##### Các tài nguyên khác

Để công bố một extended resource cấp node mới, operator của cluster có thể
gửi một yêu cầu HTTP `PATCH` tới API server để chỉ định lượng khả dụng
trong `status.capacity` của một node trong cluster. Sau thao tác
này, `status.capacity` của node sẽ bao gồm một tài nguyên mới. Trường
`status.allocatable` được kubelet tự động cập nhật với tài nguyên mới một cách
bất đồng bộ.

Vì scheduler dùng giá trị `status.allocatable` của node khi
đánh giá mức độ phù hợp của Pod, scheduler chỉ tính đến giá trị mới sau
lần cập nhật bất đồng bộ đó. Có thể có một khoảng trễ ngắn giữa việc patch
dung lượng node với một tài nguyên mới và thời điểm Pod đầu tiên yêu cầu
tài nguyên đó có thể được lập lịch lên node đó.

**Ví dụ:**

Dưới đây là một ví dụ về cách dùng `curl` để tạo một yêu cầu HTTP
công bố năm tài nguyên "example.com/foo" trên node `k8s-node-1` có master
là `k8s-master`.

```shell
curl --header "Content-Type: application/json-patch+json" \
--request PATCH \
--data '[{"op": "add", "path": "/status/capacity/example.com~1foo", "value": "5"}]' \
http://k8s-master:8080/api/v1/nodes/k8s-node-1/status
```

{{< note >}}
Trong yêu cầu trên, `~1` là cách mã hóa ký tự `/`
trong đường dẫn patch. Giá trị đường dẫn thao tác trong JSON-Patch được diễn giải như một
JSON-Pointer. Để biết thêm chi tiết, xem
[IETF RFC 6901, mục 3](https://datatracker.ietf.org/doc/html/rfc6901#section-3).
{{< /note >}}

#### Extended resources cấp cluster

Extended resources cấp cluster không gắn với các node. Chúng thường được quản lý
bởi các scheduler extender, xử lý việc tiêu thụ tài nguyên và hạn ngạch tài nguyên.

Bạn có thể chỉ định các extended resource do scheduler extender xử lý
trong [cấu hình scheduler](/docs/reference/config-api/kube-scheduler-config.v1/)

**Ví dụ:**

Cấu hình sau cho một scheduler policy cho biết extended resource
cấp cluster "example.com/foo" do scheduler
extender xử lý.

- Scheduler chỉ gửi một Pod tới scheduler extender nếu Pod yêu cầu
     "example.com/foo".
- Trường `ignoredByScheduler` chỉ định rằng scheduler không kiểm tra
     tài nguyên "example.com/foo" trong predicate `PodFitsResources` của nó.

```json
{
  "kind": "Policy",
  "apiVersion": "v1",
  "extenders": [
    {
      "urlPrefix":"<extender-endpoint>",
      "bindVerb": "bind",
      "managedResources": [
        {
          "name": "example.com/foo",
          "ignoredByScheduler": true
        }
      ]
    }
  ]
}
```

#### Cấp phát extended resources bằng DRA {#extended-resources-allocation-by-dra}
Cấp phát extended resources bằng DRA cho phép quản trị viên cluster chỉ định một `extendedResourceName`
trong DeviceClass, khi đó các thiết bị khớp với DeviceClass có thể được yêu cầu từ các yêu cầu extended
resource của một Pod. Đọc thêm về
[Cấp phát Extended Resource bằng DRA](/docs/concepts/resource-management/dynamic-resource-allocation/dra-api/#extended-resource).

### Sử dụng extended resources

Người dùng có thể sử dụng extended resources trong spec của Pod giống như CPU và bộ nhớ.
Scheduler đảm nhận việc kế toán tài nguyên để không có nhiều hơn lượng
khả dụng được cấp phát đồng thời cho các Pod.

API server giới hạn lượng extended resources ở các số nguyên.
Ví dụ về lượng _hợp lệ_ là `3`, `3000m` và `3Ki`. Ví dụ về lượng
_không hợp lệ_ là `0.5` và `1500m` (vì `1500m` sẽ cho kết quả `1.5`).

{{< note >}}
Extended resources thay thế Opaque Integer Resources.
Người dùng có thể dùng bất kỳ tiền tố tên miền nào ngoài `kubernetes.io`, vốn được dành riêng.
{{< /note >}}

Để sử dụng một extended resource trong một Pod, hãy đưa tên tài nguyên vào làm khóa
trong map `spec.containers[].resources.limits` của spec container.

{{< note >}}
Extended resources không thể bị overcommit, nên request và limit
phải bằng nhau nếu cả hai cùng có trong spec của container.
{{< /note >}}

Một Pod chỉ được lập lịch nếu mọi yêu cầu tài nguyên đều được đáp ứng, bao gồm
CPU, bộ nhớ và mọi extended resources. Pod vẫn ở trạng thái `PENDING`
chừng nào yêu cầu tài nguyên còn chưa thể được đáp ứng.

**Ví dụ:**

Pod dưới đây yêu cầu 2 CPU và 1 "example.com/foo" (một extended resource).

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
  - name: my-container
    image: myimage
    resources:
      requests:
        cpu: 2
        example.com/foo: 1
      limits:
        example.com/foo: 1
```

## Giới hạn PID {#pid-limiting}

Giới hạn Process ID (PID) cho phép cấu hình một kubelet
để giới hạn số PID mà một Pod nhất định có thể sử dụng. Xem
[Giới hạn PID](/docs/concepts/policy/pid-limiting/) để biết thông tin.

## Khắc phục sự cố {#troubleshooting}

### Các Pod của tôi ở trạng thái pending với thông báo sự kiện `FailedScheduling`

Nếu scheduler không tìm được node nào mà Pod có thể vừa, Pod vẫn ở trạng thái
chưa được lập lịch cho đến khi tìm được chỗ. Một
[Event](/docs/reference/kubernetes-api/cluster-resources/event-v1/) được tạo ra
mỗi khi scheduler không tìm được chỗ cho Pod. Bạn có thể dùng `kubectl`
để xem các sự kiện của một Pod; ví dụ:

```shell
kubectl describe pod frontend | grep -A 9999999999 Events
```
```
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  23s   default-scheduler  0/42 nodes available: insufficient cpu
```

Trong ví dụ trên, Pod tên "frontend" không thể được lập lịch do
không node nào đủ tài nguyên CPU. Các thông báo lỗi tương tự cũng có thể gợi ý
lỗi do thiếu bộ nhớ (PodExceedsFreeMemory). Nói chung, nếu một Pod
ở trạng thái pending với thông báo kiểu này, có một số việc bạn có thể thử:

- Thêm node vào cluster.
- Chấm dứt các Pod không cần thiết để nhường chỗ cho các Pod đang pending.
- Kiểm tra rằng Pod không lớn hơn tất cả các node. Ví dụ, nếu tất cả
  các node có dung lượng `cpu: 1`, thì một Pod có yêu cầu `cpu: 1.1` sẽ
  không bao giờ được lập lịch.
- Kiểm tra các taint của node. Nếu hầu hết node của bạn bị taint, và Pod mới không
  có toleration cho taint đó, scheduler chỉ xem xét việc đặt Pod lên các
  node còn lại không có taint đó.

Bạn có thể kiểm tra dung lượng node và lượng đã được cấp phát bằng lệnh
`kubectl describe nodes`. Ví dụ:

```shell
kubectl describe nodes e2e-test-node-pool-4lw4
```
```
Name:            e2e-test-node-pool-4lw4
[ ... lines removed for clarity ...]
Capacity:
 cpu:                               2
 memory:                            7679792Ki
 pods:                              110
Allocatable:
 cpu:                               1800m
 memory:                            7474992Ki
 pods:                              110
[ ... lines removed for clarity ...]
Non-terminated Pods:        (5 in total)
  Namespace    Name                                  CPU Requests  CPU Limits  Memory Requests  Memory Limits
  ---------    ----                                  ------------  ----------  ---------------  -------------
  kube-system  fluentd-gcp-v1.38-28bv1               100m (5%)     0 (0%)      200Mi (2%)       200Mi (2%)
  kube-system  coredns-3297075139-61lj3              260m (13%)    0 (0%)      100Mi (1%)       170Mi (2%)
  kube-system  kube-proxy-e2e-test-...               100m (5%)     0 (0%)      0 (0%)           0 (0%)
  kube-system  monitoring-influxdb-grafana-v4-z1m12  200m (10%)    200m (10%)  600Mi (8%)       600Mi (8%)
  kube-system  node-problem-detector-v0.1-fj7m3      20m (1%)      200m (10%)  20Mi (0%)        100Mi (1%)
Allocated resources:
  (Total limits may be over 100 percent, i.e., overcommitted.)
  CPU Requests    CPU Limits    Memory Requests    Memory Limits
  ------------    ----------    ---------------    -------------
  680m (34%)      400m (20%)    920Mi (11%)        1070Mi (13%)
```

Trong đầu ra trên, bạn có thể thấy rằng nếu một Pod yêu cầu nhiều hơn 1.120 CPU
hoặc nhiều hơn 6.23Gi bộ nhớ, Pod đó sẽ không vừa trên node.

Bằng cách xem phần “Pods”, bạn có thể thấy những Pod nào đang chiếm chỗ trên
node.

Lượng tài nguyên khả dụng cho các Pod ít hơn dung lượng node vì
các system daemon dùng một phần tài nguyên khả dụng. Trong Kubernetes API,
mỗi Node có một trường `.status.allocatable`
(xem [NodeStatus](/docs/reference/kubernetes-api/cluster-resources/node-v1/#NodeStatus)
để biết chi tiết).

Trường `.status.allocatable` mô tả lượng tài nguyên khả dụng
cho các Pod trên node đó (ví dụ: 15 CPU ảo và 7538 MiB bộ nhớ).
Để biết thêm thông tin về tài nguyên allocatable của node trong Kubernetes, xem
[Dự trữ tài nguyên tính toán cho các System Daemon](/docs/tasks/administer-cluster/reserve-compute-resources/).

Bạn có thể cấu hình [resource quota](/docs/concepts/policy/resource-quotas/)
để giới hạn tổng lượng tài nguyên mà một namespace có thể tiêu thụ.
Kubernetes thực thi quota cho các đối tượng trong một namespace cụ thể khi có một
ResourceQuota trong namespace đó.
Ví dụ, nếu bạn gán các namespace cụ thể cho các nhóm khác nhau, bạn
có thể thêm ResourceQuota vào các namespace đó. Đặt resource quota giúp
ngăn một nhóm dùng quá nhiều bất kỳ tài nguyên nào đến mức việc dùng quá mức này ảnh hưởng đến các nhóm khác.

Bạn cũng nên cân nhắc quyền truy cập nào bạn cấp cho namespace đó:
quyền ghi **đầy đủ** vào một namespace cho phép người có quyền đó xóa bất kỳ
tài nguyên nào, bao gồm cả ResourceQuota đã được cấu hình.

### Container của tôi bị chấm dứt

Container của bạn có thể bị chấm dứt vì thiếu tài nguyên. Để kiểm tra
xem một container có đang bị kill do chạm giới hạn tài nguyên hay không, hãy gọi
`kubectl describe pod` trên Pod bạn quan tâm:

```shell
kubectl describe pod simmemleak-hra99
```

Đầu ra tương tự như sau:
```
Name:                           simmemleak-hra99
Namespace:                      default
Image(s):                       saadali/simmemleak
Node:                           kubernetes-node-tf0f/10.240.216.66
Labels:                         name=simmemleak
Status:                         Running
Reason:
Message:
IP:                             10.244.2.75
Containers:
  simmemleak:
    Image:  saadali/simmemleak:latest
    Limits:
      cpu:          100m
      memory:       50Mi
    State:          Running
      Started:      Tue, 07 Jul 2019 12:54:41 -0700
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
      Started:      Fri, 07 Jul 2019 12:54:30 -0700
      Finished:     Fri, 07 Jul 2019 12:54:33 -0700
    Ready:          False
    Restart Count:  5
Conditions:
  Type      Status
  Ready     False
Events:
  Type    Reason     Age   From               Message
  ----    ------     ----  ----               -------
  Normal  Scheduled  42s   default-scheduler  Successfully assigned simmemleak-hra99 to kubernetes-node-tf0f
  Normal  Pulled     41s   kubelet            Container image "saadali/simmemleak:latest" already present on machine
  Normal  Created    41s   kubelet            Created container simmemleak
  Normal  Started    40s   kubelet            Started container simmemleak
  Normal  Killing    32s   kubelet            Killing container with id ead3fb35-5cf5-44ed-9ae1-488115be66c6: Need to kill Pod
```

Trong ví dụ trên, `Restart Count:  5` cho biết container `simmemleak`
trong Pod đã bị chấm dứt và khởi động lại năm lần (tính đến nay).
Lý do `OOMKilled` cho thấy container đã cố dùng nhiều bộ nhớ hơn giới hạn của nó.

Bước tiếp theo của bạn có thể là kiểm tra mã ứng dụng xem có rò rỉ bộ nhớ không. Nếu bạn
thấy ứng dụng hoạt động đúng như mong đợi, hãy cân nhắc đặt giới hạn bộ nhớ
(và có thể cả yêu cầu) cao hơn cho container đó.

## {{% heading "whatsnext" %}}

* Thực hành [gán tài nguyên bộ nhớ cho container và Pod](/docs/tasks/configure-pod-container/assign-memory-resource/).
* Thực hành [gán tài nguyên CPU cho container và Pod](/docs/tasks/configure-pod-container/assign-cpu-resource/).
* Đọc cách API reference định nghĩa một [container](/docs/reference/kubernetes-api/workload-resources/pod-v1/#Container)
  và các [yêu cầu tài nguyên](/docs/reference/kubernetes-api/workload-resources/pod-v1/#resources) của nó
* Đọc thêm về [local ephemeral storage](/docs/concepts/storage/ephemeral-storage/)
* Đọc thêm về [tài liệu tham khảo cấu hình kube-scheduler (v1)](/docs/reference/config-api/kube-scheduler-config.v1/)
* Đọc thêm về [các lớp Quality of Service cho Pod](/docs/concepts/workloads/pods/pod-qos/)
* Đọc thêm về [Cấp phát Extended Resource bằng DRA](/docs/concepts/resource-management/dynamic-resource-allocation/dra-api/#extended-resource)
