---
title: Vòng đời của Pod
content_type: concept
weight: 30
math: true
---

<!-- overview -->

Trang này mô tả vòng đời của một Pod. Pod tuân theo một vòng đời xác định, bắt đầu
ở [phase](#pod-phase) `Pending`, chuyển qua `Running` nếu ít nhất một
container chính của nó khởi động thành công, rồi đi qua phase `Succeeded` hoặc
`Failed` tùy thuộc vào việc có container nào trong Pod kết thúc với lỗi hay không.

Trong khi Pod chạy, kubelet quản lý các container và chuyển đổi spec của Pod
cho container runtime. kubelet cũng quản lý việc thực thi
[probe](#container-probes) để theo dõi tình trạng sức khỏe của ứng dụng của bạn.

Giống như từng container ứng dụng riêng lẻ, Pod được coi là các thực thể tương đối
tạm thời (thay vì bền vững). Pod được tạo ra, được gán một
ID duy nhất ([UID](/docs/concepts/overview/working-with-objects/names/#uids)), và được lập lịch
để chạy trên các node, nơi chúng tồn tại cho đến khi kết thúc (theo restart policy) hoặc
bị xóa.
Nếu một {{< glossary_tooltip term_id="node" >}} chết, các Pod đang chạy trên (hoặc được lập lịch
để chạy trên) node đó sẽ được [đánh dấu để xóa](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection). Control plane
đánh dấu các Pod để loại bỏ sau một khoảng thời gian timeout.

<!-- body -->

## Thời gian tồn tại của Pod

Trong khi Pod đang chạy, kubelet có thể khởi động lại các container để xử lý
một số loại lỗi. Trong một Pod, Kubernetes theo dõi các
[trạng thái](#container-states) khác nhau của container và xác định hành động cần thực hiện để đưa Pod
trở lại tình trạng khỏe mạnh. Việc này được thực hiện trong một [vòng lặp
polling](/docs/reference/node/kubelet-sync-loop/) định kỳ đối chiếu
trạng thái mong muốn (một Pod spec) với trạng thái thực tế của các container đang chạy.

Trong Kubernetes API, Pod có cả đặc tả (specification) lẫn trạng thái thực tế (status). Phần
status của một đối tượng Pod gồm một tập các [Pod condition](#pod-conditions).
Bạn cũng có thể chèn [thông tin readiness tùy chỉnh](#pod-readiness-gate) vào
dữ liệu condition của Pod, nếu điều đó hữu ích cho ứng dụng của bạn.

Pod chỉ được [lập lịch](/docs/concepts/scheduling-eviction/) một lần trong suốt thời gian tồn tại của nó;
việc gán một Pod cho một node cụ thể được gọi là _binding_, còn quá trình chọn
node nào để dùng được gọi là _lập lịch_ (_scheduling_).
Khi một Pod đã được lập lịch và được bind vào một node, Kubernetes cố gắng
chạy Pod đó trên node. Pod chạy trên node đó cho đến khi nó dừng, hoặc cho đến khi Pod
bị [kết thúc](#pod-termination); nếu Kubernetes không thể khởi động Pod trên node
đã chọn (ví dụ, nếu node bị sập trước khi Pod khởi động), thì Pod cụ thể đó
sẽ không bao giờ khởi động.

Bạn có thể dùng [Pod Scheduling Readiness](/docs/concepts/scheduling-eviction/pod-scheduling-readiness/)
để trì hoãn việc lập lịch cho một Pod cho đến khi tất cả _scheduling gate_ của nó được gỡ bỏ. Ví dụ,
bạn có thể muốn định nghĩa một tập Pod nhưng chỉ kích hoạt việc lập lịch khi tất cả các Pod
đã được tạo.

### Pod và khôi phục sau lỗi {#pod-fault-recovery}

Nếu một trong các container trong Pod bị lỗi, Kubernetes có thể thử khởi động lại
container cụ thể đó.
Đọc [Cách Pod xử lý sự cố với container](#container-restarts) để tìm hiểu thêm.

Tuy nhiên, Pod có thể gặp lỗi theo cách mà cluster không thể phục hồi, và trong trường hợp đó
Kubernetes không cố gắng chữa lành Pod thêm nữa; thay vào đó, Kubernetes xóa
Pod và dựa vào các thành phần khác để cung cấp khả năng tự chữa lành.

Nếu một Pod được lập lịch tới một {{< glossary_tooltip text="node" term_id="node" >}} và
node đó sau đó bị lỗi, Pod được coi là không khỏe mạnh và Kubernetes cuối cùng sẽ xóa Pod.
Pod sẽ không tồn tại qua một {{< glossary_tooltip text="eviction" term_id="eviction" >}} do
thiếu tài nguyên hoặc do bảo trì Node.

Kubernetes dùng một lớp trừu tượng cấp cao hơn, gọi là
{{< glossary_tooltip term_id="controller" text="controller" >}}, đảm nhiệm công việc
quản lý các instance Pod tương đối dùng một lần này.

Một Pod nhất định (được xác định bởi UID) không bao giờ bị "lập lịch lại" sang một node khác; thay vào đó,
Pod đó có thể được thay thế bằng một Pod mới, gần như giống hệt. Nếu bạn tạo một Pod thay thế, nó có thể
có cùng tên (như trong `.metadata.name`) với Pod cũ, nhưng Pod thay thế
sẽ có `.metadata.uid` khác với Pod cũ.

Kubernetes không đảm bảo rằng Pod thay thế cho một Pod hiện có sẽ được lập lịch tới
cùng node với Pod cũ đang được thay thế.

### Các thời gian tồn tại gắn liền {#associated-lifetimes}

Khi nói một thứ nào đó có cùng thời gian tồn tại với Pod, chẳng hạn một
{{< glossary_tooltip term_id="volume" text="volume" >}},
điều đó có nghĩa là thứ đó tồn tại chừng nào Pod cụ thể đó (với đúng UID đó)
còn tồn tại. Nếu Pod đó bị xóa vì bất kỳ lý do gì, và ngay cả khi một Pod thay thế giống hệt
được tạo ra, thứ liên quan (một volume, trong ví dụ này) cũng bị hủy và
được tạo lại từ đầu.

{{< figure src="/images/docs/pod.svg" title="Hình 1." class="diagram-medium" caption="Một Pod nhiều container gồm một [sidecar](/docs/concepts/workloads/pods/sidecar-containers/) kéo tệp (file puller) và một web server. Pod dùng một [volume `emptyDir` tạm thời](/docs/reference/storage/volume-types/#emptydir) để chia sẻ bộ nhớ lưu trữ giữa các container." >}}

## Pod phase {#pod-phase}

Trường `status` của Pod là một đối tượng
[PodStatus](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#podstatus-v1-core),
có trường `phase`.

Phase của Pod là một bản tóm tắt đơn giản, ở mức cao, về việc Pod đang ở đâu trong
vòng đời của nó. Phase không nhằm trở thành bản tổng hợp toàn diện các quan sát
về trạng thái của container hoặc Pod, cũng không nhằm trở thành một máy trạng thái toàn diện.

Số lượng và ý nghĩa của các giá trị phase của Pod được kiểm soát chặt chẽ.
Ngoài những gì được ghi tài liệu ở đây, không nên giả định gì về các Pod
có một giá trị `phase` nhất định.

Dưới đây là các giá trị có thể có của `phase`:

Giá trị     | Mô tả
:-----------|:-----------
`Pending`   | Pod đã được cluster Kubernetes chấp nhận, nhưng một hoặc nhiều container chưa được thiết lập và sẵn sàng để chạy. Điều này bao gồm thời gian Pod chờ được lập lịch cũng như thời gian tải container image qua mạng.
`Running`   | Pod đã được bind vào một node, và tất cả container đã được tạo. Ít nhất một container vẫn đang chạy, hoặc đang trong quá trình khởi động hoặc khởi động lại.
`Succeeded` | Tất cả container trong Pod đã kết thúc thành công, và sẽ không được khởi động lại.
`Failed`    | Tất cả container trong Pod đã kết thúc, và ít nhất một container đã kết thúc với lỗi. Nghĩa là, container đã thoát với trạng thái khác 0 hoặc bị hệ thống chấm dứt, và không được đặt để tự động khởi động lại.
`Unknown`   | Vì một lý do nào đó không thể lấy được trạng thái của Pod. Phase này thường xảy ra do lỗi giao tiếp với node nơi Pod lẽ ra đang chạy.

{{< note title="Lưu ý" >}}

Khi một Pod liên tục không khởi động được, `CrashLoopBackOff` có thể xuất hiện trong trường `Status` của một số lệnh kubectl.
Tương tự, khi một Pod đang bị xóa, `Terminating` có thể xuất hiện trong trường `Status` của một số lệnh kubectl.

Hãy chú ý không nhầm lẫn _Status_, một trường hiển thị của kubectl nhằm giúp người dùng dễ hình dung, với `phase` của Pod.
Pod phase là một phần tường minh của mô hình dữ liệu Kubernetes và của
[Pod API](/docs/reference/kubernetes-api/workload-resources/pod-v1/). 

```
  NAMESPACE               NAME               READY   STATUS             RESTARTS   AGE
  alessandras-namespace   alessandras-pod    0/1     CrashLoopBackOff   200        2d9h
```

Một Pod được cấp một khoảng thời gian để kết thúc êm, mặc định là 30 giây.
Bạn có thể dùng cờ `--force` để [buộc kết thúc một Pod](/docs/concepts/workloads/pods/pod-termination/#pod-termination-forced).
{{< /note >}}

Kể từ Kubernetes 1.27, kubelet chuyển các Pod bị xóa sang một phase cuối
(`Failed` hoặc `Succeeded` tùy thuộc vào trạng thái thoát của các container trong Pod)
trước khi xóa chúng khỏi API server, với hai ngoại lệ:

* [static Pod](/docs/tasks/configure-pod-container/static-pod/) (được
quản lý trực tiếp bởi kubelet và được biểu diễn bởi {{< glossary_tooltip
text="mirror Pod" term_id="mirror-pod" >}}) 
*  [Pod bị buộc xóa](/docs/concepts/workloads/pods/pod-termination/#pod-termination-forced)
mà không có finalizer

Nếu một node chết hoặc bị ngắt kết nối khỏi phần còn lại của cluster, Kubernetes
áp dụng một chính sách đặt `phase` của tất cả Pod trên node bị mất thành Failed.

## Trạng thái của container {#container-states}

Bên cạnh [phase](#pod-phase) của toàn bộ Pod, Kubernetes theo dõi trạng thái của
từng container bên trong một Pod. Bạn có thể dùng
[container lifecycle hook](/docs/concepts/containers/container-lifecycle-hooks/) để
kích hoạt các sự kiện chạy tại những thời điểm nhất định trong vòng đời của container.

Khi {{< glossary_tooltip text="scheduler" term_id="kube-scheduler" >}}
gán một Pod cho một Node, kubelet bắt đầu tạo các container cho Pod đó
bằng một {{< glossary_tooltip text="container runtime" term_id="container-runtime" >}}.
Có ba trạng thái container có thể có: `Waiting`, `Running` và `Terminated`.

Để kiểm tra trạng thái các container của một Pod, bạn có thể dùng
`kubectl describe pod <name-of-pod>`. Kết quả hiển thị trạng thái của từng container
trong Pod đó.

Mỗi trạng thái có một ý nghĩa cụ thể:

### `Waiting` {#container-state-waiting}

Nếu một container không ở trạng thái `Running` hoặc `Terminated`, thì nó ở trạng thái `Waiting`.
Container ở trạng thái `Waiting` vẫn đang thực hiện các thao tác cần thiết để
hoàn tất việc khởi động: ví dụ, kéo container image từ một container
image registry, hoặc áp dụng dữ liệu {{< glossary_tooltip text="Secret" term_id="secret" >}}.
Khi bạn dùng `kubectl` để truy vấn một Pod có container đang `Waiting`, bạn cũng thấy
một trường Reason tóm tắt lý do container ở trạng thái đó.

### `Running` {#container-state-running}

Trạng thái `Running` cho biết container đang thực thi mà không gặp vấn đề. Nếu
có hook `postStart` được cấu hình, nó đã được thực thi và hoàn tất. Khi bạn dùng
`kubectl` để truy vấn một Pod có container đang `Running`, bạn cũng thấy thông tin
về thời điểm container chuyển vào trạng thái `Running`.

### `Terminated` {#container-state-terminated}

Container ở trạng thái `Terminated` đã bắt đầu thực thi và sau đó hoặc chạy đến
khi hoàn thành hoặc bị lỗi vì một lý do nào đó. Khi bạn dùng `kubectl` để truy vấn một Pod có
container đang `Terminated`, bạn thấy lý do, mã thoát (exit code), cùng thời điểm bắt đầu và
kết thúc của khoảng thời gian thực thi của container đó.

Nếu container có cấu hình hook `preStop`, hook này chạy trước khi container chuyển vào
trạng thái `Terminated`.

## Cách Pod xử lý sự cố với container {#container-restarts}

Kubernetes quản lý lỗi của container trong Pod bằng một [`restartPolicy`](#restart-policy) được định nghĩa
trong `spec` của Pod. Chính sách này xác định cách Kubernetes phản ứng khi container thoát do lỗi
hoặc các lý do khác, diễn ra theo trình tự sau:

1. **Crash ban đầu**: Kubernetes thử khởi động lại ngay lập tức dựa trên `restartPolicy` của Pod.
1. **Crash lặp lại**: Sau crash ban đầu, Kubernetes áp dụng một độ trễ backoff
   lũy thừa (exponential) cho các lần khởi động lại tiếp theo, được mô tả trong [`restartPolicy`](#restart-policy).
   Điều này ngăn các nỗ lực khởi động lại liên tục, dồn dập làm quá tải hệ thống.
1. **Trạng thái CrashLoopBackOff**: Cho biết cơ chế độ trễ backoff hiện đang
   có hiệu lực với một container đang ở trong vòng lặp crash, liên tục lỗi và khởi động lại.
1. **Reset backoff**: Nếu một container chạy thành công trong một khoảng thời gian nhất định
   (ví dụ, 10 phút), Kubernetes đặt lại độ trễ backoff, coi mọi crash mới
   là crash đầu tiên.

Trên thực tế, `CrashLoopBackOff` là một condition hoặc sự kiện có thể thấy trong kết quả
của lệnh `kubectl`, khi mô tả hoặc liệt kê Pod, lúc một container trong Pod
không khởi động đúng cách và sau đó liên tục thử rồi lỗi theo một vòng lặp.

Nói cách khác, khi một container đi vào vòng lặp crash, Kubernetes áp dụng
độ trễ backoff lũy thừa đã nêu trong [Container restart policy](#restart-policy).
Cơ chế này ngăn một container lỗi làm quá tải hệ thống bằng các lần thử khởi động
thất bại liên tục.

`CrashLoopBackOff` có thể do các vấn đề như sau:

* Lỗi ứng dụng khiến container thoát.
* Lỗi cấu hình, chẳng hạn biến môi trường không đúng hoặc thiếu
  tệp cấu hình.
* Hạn chế tài nguyên, khi container có thể không có đủ bộ nhớ hoặc CPU
  để khởi động đúng cách.
* Health check thất bại nếu ứng dụng không bắt đầu phục vụ trong
  thời gian mong đợi.
* Liveness probe hoặc startup probe của container trả về kết quả `Failure`
  như đã đề cập trong [phần probe](#container-probes).

Để điều tra nguyên nhân gốc của sự cố `CrashLoopBackOff`, người dùng có thể:

1. **Kiểm tra log**: Dùng `kubectl logs <name-of-pod>` để kiểm tra log của container.
   Đây thường là cách trực tiếp nhất để chẩn đoán vấn đề gây ra các lần crash.
1. **Xem các sự kiện**: Dùng `kubectl describe pod <name-of-pod>` để xem các sự kiện
   của Pod, có thể đưa ra gợi ý về các vấn đề cấu hình hoặc tài nguyên.
1. **Rà soát cấu hình**: Đảm bảo cấu hình Pod, bao gồm
   biến môi trường và các volume được mount, là đúng và mọi
   resource bên ngoài cần thiết đều khả dụng.
1. **Kiểm tra giới hạn tài nguyên**: Đảm bảo container được cấp đủ CPU
   và bộ nhớ. Đôi khi, tăng tài nguyên trong định nghĩa Pod
   có thể giải quyết vấn đề.
1. **Debug ứng dụng**: Có thể tồn tại lỗi hoặc cấu hình sai trong
   mã ứng dụng. Chạy container image này cục bộ hoặc trong môi trường
   phát triển có thể giúp chẩn đoán các vấn đề riêng của ứng dụng.

### Khởi động lại container {#restart-policy}

Khi một container trong Pod của bạn dừng, hoặc gặp lỗi, Kubernetes có thể khởi động lại nó.
Việc khởi động lại không phải lúc nào cũng phù hợp; ví dụ,
{{< glossary_tooltip text="init container" term_id="init-container" >}} chỉ chạy một lần (nếu thành công),
trong quá trình khởi động Pod.
Bạn có thể cấu hình việc khởi động lại dưới dạng một chính sách áp dụng cho mọi Pod, hoặc dùng cấu hình ở cấp container (ví dụ: khi bạn định nghĩa một
{{< glossary_tooltip text="sidecar container" term_id="sidecar-container" >}}) hoặc định nghĩa ghi đè ở cấp container.

#### Khởi động lại container và khả năng chống chịu {#container-restart-resilience}

Dự án Kubernetes khuyến nghị tuân theo các nguyên tắc cloud-native, bao gồm thiết kế
có khả năng chống chịu, tính đến các lần khởi động lại không báo trước hoặc tùy ý. Bạn có thể đạt được điều này
bằng cách để Pod lỗi và dựa vào cơ chế
[thay thế](/docs/concepts/workloads/controllers/) tự động, hoặc bạn có thể thiết kế để chống chịu ở cấp container.
Cả hai cách đều giúp đảm bảo workload tổng thể của bạn vẫn khả dụng bất chấp
lỗi cục bộ.

#### Restart policy của container ở cấp Pod

`spec` của một Pod có trường `restartPolicy` với các giá trị có thể là Always, OnFailure
và Never. Giá trị mặc định là Always.

`restartPolicy` của Pod áp dụng cho các {{< glossary_tooltip text="app container" term_id="app-container" >}}
trong Pod và cho các [init container](/docs/concepts/workloads/pods/init-containers/) thông thường.
[Sidecar container](/docs/concepts/workloads/pods/sidecar-containers/)
bỏ qua trường `restartPolicy` ở cấp Pod: trong Kubernetes, sidecar được định nghĩa là một
mục bên trong `initContainers` có `restartPolicy` ở cấp container được đặt là `Always`.
Đối với init container thoát với lỗi, kubelet khởi động lại init container nếu
`restartPolicy` ở cấp Pod là `OnFailure` hoặc `Always`:

* `Always`: Tự động khởi động lại container sau bất kỳ lần kết thúc nào.
* `OnFailure`: Chỉ khởi động lại container nếu nó thoát với lỗi (trạng thái thoát khác 0).
* `Never`: Không tự động khởi động lại container đã kết thúc.

##### So sánh hành vi khởi động lại

Bảng sau cho thấy cách các container hoạt động dưới các restart policy và exit code khác nhau:

| Exit Code | `restartPolicy: Always` | `restartPolicy: OnFailure` | `restartPolicy: Never` | Sidecar Container |
|-----------|-------------------------|---------------------------|------------------------|-------------------|
| 0 (Thành công) | Khởi động lại | Không khởi động lại | Không khởi động lại | Luôn khởi động lại |
| Khác 0 (Lỗi) | Khởi động lại | Khởi động lại | Không khởi động lại | Luôn khởi động lại |

{{< note title="Lưu ý" >}}
Hành vi khởi động lại đặc biệt quan trọng khi chọn giữa Deployment và Job:
- **Deployment** thường dùng `restartPolicy: Always` (giá trị duy nhất được cho phép) để giữ ứng dụng chạy liên tục
- **Job** thường dùng `restartPolicy: OnFailure` hoặc `restartPolicy: Never` để xử lý phù hợp các tác vụ xử lý theo lô (batch)
- **Sidecar container** là các init container luôn khởi động lại bất kể `restartPolicy` của Pod vì chúng có `restartPolicy: Always` riêng ở cấp container
{{< /note >}}

##### Các kịch bản ví dụ

Dưới đây là các ví dụ cụ thể minh họa những hành vi khởi động lại khác nhau:

**Ví dụ 1: Web server với `restartPolicy: Always` (điển hình cho Deployment)**
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-server
spec:
  restartPolicy: Always  # Container restarts regardless of exit code
  containers:
  - name: nginx
    image: nginx:1.14.2
    # If this container crashes or exits for any reason, it will be restarted
```

**Ví dụ 2: Batch job với `restartPolicy: OnFailure`**
```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: data-processor
spec:
  template:
    spec:
      restartPolicy: OnFailure  # Only restart on non-zero exit codes
      containers:
      - name: processor
        image: busybox:1.28
        command: ['sh', '-c', 'echo "Processing data..."; exit 0']
        # Exit code 0: Job completes successfully, no restart
        # Exit code 1+: Container restarts to retry the task
```

**Ví dụ 3: Tác vụ chạy một lần với `restartPolicy: Never`**
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: migration-task
spec:
  restartPolicy: Never  # Never restart, regardless of exit code
  containers:
  - name: migrate
    image: busybox:1.28
    command: ['sh', '-c', 'echo "Running migration..."; exit 1']
    # Even with exit code 1 (failure), the container will not restart
    # The Pod will remain in Failed state
```

##### Sidecar container và restart policy

[Sidecar container](/docs/concepts/workloads/pods/sidecar-containers/) có hành vi khởi động lại đặc biệt khác với các app container thông thường:

- **Sidecar container bỏ qua `restartPolicy` ở cấp Pod**: Chúng dùng trường `restartPolicy` riêng ở cấp container, luôn được đặt là `Always`
- **Vòng đời độc lập**: Sidecar container có thể khởi động lại độc lập với container ứng dụng chính
- **Hoạt động liên tục**: Sidecar container tiếp tục chạy trong suốt thời gian tồn tại của Pod để cung cấp các dịch vụ hỗ trợ

**Ví dụ: Pod có sidecar container**
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: app-with-sidecar
spec:
  restartPolicy: OnFailure  # Applies to main container only
  initContainers:
  - name: logging-sidecar    # This is a sidecar container
    image: fluent/fluent-bit:1.8
    restartPolicy: Always    # Sidecar always restarts regardless of exit code
    # Provides logging services throughout Pod lifetime
  containers:
  - name: main-app          # This follows Pod-level restartPolicy
    image: nginx:1.14.2
    # Will only restart on failure (non-zero exit) due to Pod's OnFailure policy
```

{{< note title="Lưu ý" >}}
Trong khi container ứng dụng chính tuân theo `restartPolicy: OnFailure` của Pod, sidecar container sẽ khởi động lại bất kể exit code của nó vì sidecar container luôn có `restartPolicy: Always` ở cấp container.
{{< /note >}}

Khi kubelet xử lý việc khởi động lại container theo restart
policy đã cấu hình, điều đó chỉ áp dụng cho các lần khởi động lại tạo container thay thế bên trong
cùng một Pod và chạy trên cùng một node. Sau khi các container trong Pod thoát, kubelet
khởi động lại chúng với độ trễ backoff lũy thừa (10s, 20s, 40s, …), được giới hạn ở
300 giây (5 phút). Khi một container đã thực thi được 10 phút mà không có
vấn đề gì, kubelet đặt lại bộ đếm thời gian backoff khởi động lại của container đó.
[Sidecar container và vòng đời của Pod](/docs/concepts/workloads/pods/sidecar-containers/#sidecar-containers-and-pod-lifecycle)
giải thích hành vi của `init containers` khi bạn chỉ định trường `restartPolicy` trên nó.

#### Restart policy và rule cho từng container riêng lẻ {#container-restart-rules}

{{< feature-state feature_gate_name="ContainerRestartRules" >}}

Nếu cluster của bạn bật feature gate `ContainerRestartRules`, bạn có thể chỉ định
`restartPolicy` và `restartPolicyRules` trên _từng container riêng lẻ_ để ghi đè restart policy
của Pod. Restart policy và rule của container áp dụng cho các {{< glossary_tooltip text="app container" term_id="app-container" >}}
trong Pod và cho các [init container](/docs/concepts/workloads/pods/init-containers/) thông thường.

Một [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/) kiểu Kubernetes-native
có `restartPolicy` ở cấp container được đặt là `Always`.

Việc khởi động lại container sẽ theo cùng cơ chế backoff lũy thừa như restart policy của Pod đã mô tả ở trên. 
Các restart policy của container được hỗ trợ:

* `Always`: Tự động khởi động lại container sau bất kỳ lần kết thúc nào.
* `OnFailure`: Chỉ khởi động lại container nếu nó thoát với lỗi (trạng thái thoát khác 0).
* `Never`: Không tự động khởi động lại container đã kết thúc.

Ngoài ra, _từng container riêng lẻ_ có thể chỉ định `restartPolicyRules`. Nếu trường `restartPolicyRules`
được chỉ định, thì `restartPolicy` của container cũng **phải** được chỉ định. `restartPolicyRules`
định nghĩa một danh sách các rule áp dụng khi container thoát. Mỗi rule gồm một condition
và một action. Condition được hỗ trợ là `exitCodes`, so sánh exit code của container
với một danh sách giá trị cho trước. Action được hỗ trợ là `Restart`, nghĩa là container sẽ được
khởi động lại. Các rule được đánh giá theo thứ tự. Ở lần khớp đầu tiên, action sẽ được áp dụng.
Nếu không có condition nào của các rule khớp, Kubernetes quay về `restartPolicy` đã cấu hình của container.

Ví dụ, một Pod có restart policy OnFailure với một container `try-once`. Điều này cho phép
Pod chỉ khởi động lại một số container nhất định:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: on-failure-pod
spec:
  restartPolicy: OnFailure
  containers:
  - name: try-once-container    # This container will run only once because the restartPolicy is Never.
    image: registry.k8s.io/busybox:1.27.2
    command: ['sh', '-c', 'echo "Only running once" && sleep 10 && exit 1']
    restartPolicy: Never     
  - name: on-failure-container  # This container will be restarted on failure.
    image: registry.k8s.io/busybox:1.27.2
    command: ['sh', '-c', 'echo "Keep restarting" && sleep 1800 && exit 1']
```

Một Pod có restart policy `Always` với một init container chỉ thực thi một lần. Nếu init
container lỗi, Pod lỗi. Điều này cho phép Pod lỗi nếu việc khởi tạo thất bại,
nhưng vẫn tiếp tục chạy khi việc khởi tạo thành công:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: fail-pod-if-init-fails
spec:
  restartPolicy: Always
  initContainers:
  - name: init-once      # This init container will only try once. If it fails, the pod will fail.
    image: registry.k8s.io/busybox:1.27.2
    command: ['sh', '-c', 'echo "Failing initialization" && sleep 10 && exit 1']
    restartPolicy: Never
  containers:
  - name: main-container # This container will always be restarted once initialization succeeds.
    image: registry.k8s.io/busybox:1.27.2
    command: ['sh', '-c', 'sleep 1800 && exit 0']
```

Một Pod có restart policy Never với một container bỏ qua và khởi động lại ở một số exit code cụ thể.
Điều này hữu ích để phân biệt giữa lỗi có thể khởi động lại và lỗi không thể khởi động lại:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: restart-on-exit-codes
spec:
  restartPolicy: Never
  containers:
  - name: restart-on-exit-codes
    image: registry.k8s.io/busybox:1.27.2
    command: ['sh', '-c', 'sleep 60 && exit 0']
    restartPolicy: Never     # Container restart policy must be specified if rules are specified
    restartPolicyRules:      # Only restart the container if it exits with code 42
    - action: Restart
      exitCodes:
        operator: In
        values: [42]
```

Restart rule có thể được dùng cho nhiều kịch bản quản lý vòng đời nâng cao hơn. Lưu ý rằng restart rule
chịu cùng những điểm không nhất quán như restart policy thông thường. Việc kubelet khởi động lại, garbage collection của container
runtime, sự cố kết nối chập chờn với control plane có thể gây mất trạng thái
và các container có thể bị chạy lại ngay cả khi bạn mong đợi container không được khởi động lại.

#### Khởi động lại tất cả container {#restart-all-containers}

{{< feature-state feature_gate_name="RestartAllContainersOnContainerExits" >}}

Nếu cluster của bạn bật feature gate `RestartAllContainersOnContainerExits`, bạn có thể chỉ định
`RestartAllContainers` làm một action trong `restartPolicyRules` ở cấp container. Khi exit của một container
khớp với một rule có action này, toàn bộ Pod bị chấm dứt và khởi động lại tại chỗ (in-place).

Việc khởi động lại "in-place" này cung cấp một cách hiệu quả hơn để đặt lại trạng thái của Pod so với việc xóa
hoàn toàn rồi tạo lại. Điều này đặc biệt có giá trị với các workload mà việc lập lịch lại tốn kém, chẳng hạn
batch job hoặc tác vụ huấn luyện AI/ML.

##### Cách khởi động lại Pod in-place hoạt động

Khi một action `RestartAllContainers` được kích hoạt, kubelet thực hiện các bước sau:

1. **Chấm dứt nhanh**: Tất cả container đang chạy trong Pod bị chấm dứt.
   `terminationGracePeriodSeconds` đã cấu hình không được tôn trọng, và mọi hook `preStop` đã cấu hình
   không được thực thi. Điều này đảm bảo tắt nhanh.
1. **Bảo toàn resource của Pod**: Các resource thiết yếu của Pod được bảo toàn:

   * UID, địa chỉ IP và network namespace của Pod
   * Pod sandbox và mọi thiết bị được gắn kèm
   * Tất cả volume, bao gồm `emptyDir` và các volume được mount

1. **Cập nhật trạng thái Pod**: Status của Pod được cập nhật với condition `PodRestartInPlace` đặt là `True`.
   Điều này giúp quá trình khởi động lại có thể quan sát được.
1. **Trình tự khởi động lại đầy đủ**: Khi tất cả container đã chấm dứt, condition `PodRestartInPlace`
   được đặt là `False`, và Pod bắt đầu quy trình khởi động tiêu chuẩn:

   * **Các init container được chạy lại** theo thứ tự.
   * Các sidecar container và container thông thường được khởi động.

Một khía cạnh then chốt của tính năng này là **tất cả** container đều được khởi động lại, bao gồm cả những container
trước đó đã hoàn thành thành công hoặc bị lỗi. Action `RestartAllContainers` ghi đè
mọi `restartPolicy` đã cấu hình ở cấp container hoặc cấp Pod.

Cơ chế này hữu ích trong các tình huống cần một trạng thái sạch cho tất cả container, chẳng hạn:

- Khi một container `init` thiết lập một môi trường có thể bị hỏng, tính năng này đảm bảo
  quy trình thiết lập được thực thi lại.
- Một sidecar container có thể theo dõi tình trạng của ứng dụng chính và kích hoạt khởi động lại toàn bộ Pod
  nếu ứng dụng rơi vào trạng thái không thể phục hồi.

Hãy xem xét một workload mà một watcher sidecar chịu trách nhiệm khởi động lại ứng dụng chính
từ một trạng thái tốt đã biết nếu nó gặp lỗi. Watcher có thể thoát với một exit code cụ thể
để kích hoạt khởi động lại in-place toàn bộ Pod worker.

{{% code_sample file="pods/restart-policy/restart-all-containers.yaml" %}}

Trong ví dụ này:

- `restartPolicy` tổng thể của Pod là `Never`.
- `watcher-sidecar` chạy một lệnh rồi thoát với mã `88`.
- Exit code khớp với rule, kích hoạt action `RestartAllContainers`.
- Toàn bộ Pod, bao gồm init container `setup-environment` và container `main-application`,
  sau đó được khởi động lại in-place. Pod giữ nguyên UID, sandbox, IP và các volume.

### Giảm độ trễ khởi động lại container

{{< feature-state
feature_gate_name="ReduceDefaultCrashLoopBackOffDecay" >}}

Khi bật feature gate alpha `ReduceDefaultCrashLoopBackOffDecay`,
các lần thử khởi động lại container trên toàn cluster sẽ được giảm để bắt đầu từ 1s
(thay vì 10s) và tăng lũy thừa gấp 2 lần mỗi lần khởi động lại cho đến khi đạt độ trễ
tối đa 60s (thay vì 300s, tức 5 phút).

Nếu bạn dùng tính năng này cùng với tính năng alpha
`KubeletCrashLoopBackOffMax` (mô tả bên dưới), từng node có thể có
độ trễ tối đa khác nhau.

### Độ trễ khởi động lại container có thể cấu hình

{{< feature-state feature_gate_name="KubeletCrashLoopBackOffMax" >}}

Khi bật feature gate `KubeletCrashLoopBackOffMax`, bạn có thể
cấu hình lại độ trễ tối đa giữa các lần thử khởi động container so với mặc định
300s (5 phút). Cấu hình này được đặt cho từng node bằng cấu hình kubelet. Trong
[cấu hình kubelet](/docs/tasks/administer-cluster/kubelet-config-file/) của bạn,
dưới `crashLoopBackOff` hãy đặt trường `maxContainerRestartPeriod` trong khoảng `"1s"` đến
`"300s"`. Như mô tả ở trên trong [Container restart policy](#restart-policy),
độ trễ trên node đó vẫn bắt đầu từ 10s và tăng lũy thừa gấp 2 lần
mỗi lần khởi động lại, nhưng giờ sẽ bị giới hạn ở mức tối đa bạn đã cấu hình. Nếu
`maxContainerRestartPeriod` bạn cấu hình nhỏ hơn giá trị khởi đầu mặc định
10s, độ trễ ban đầu sẽ được đặt bằng giá trị tối đa đã cấu hình.

Xem các ví dụ cấu hình kubelet sau:

```yaml
# container restart delays will start at 10s, increasing
# 2x each time they are restarted, to a maximum of 100s
kind: KubeletConfiguration
crashLoopBackOff:
    maxContainerRestartPeriod: "100s"
```

```yaml
# delays between container restarts will always be 2s
kind: KubeletConfiguration
crashLoopBackOff:
    maxContainerRestartPeriod: "2s"
```

Nếu bạn dùng tính năng này cùng với tính năng alpha
`ReduceDefaultCrashLoopBackOffDecay` (mô tả ở trên), giá trị mặc định của cluster
cho backoff ban đầu và backoff tối đa sẽ không còn là 10s và 300s, mà là 1s
và 60s. Cấu hình theo từng node được ưu tiên hơn các giá trị mặc định do
`ReduceDefaultCrashLoopBackOffDecay` đặt, ngay cả khi điều này khiến một node có
backoff tối đa dài hơn các node khác trong cluster.

## Pod condition {#pod-conditions}

Một Pod có PodStatus, trong đó có một mảng
[PodCondition](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#podcondition-v1-core)
mà Pod đã hoặc chưa đi qua. kubelet quản lý các
PodCondition sau:

* `PodScheduled`: Pod đã được lập lịch tới một node.
* `PodReadyToStartContainers`: Pod sandbox đã được tạo thành công,
  mạng đã được cấu hình, các storage volume đã được mount, và mọi tài nguyên động (nếu được yêu cầu) đã được cấp phát.
* `ContainersReady`: tất cả container trong Pod đều đã sẵn sàng.
* `Initialized`: tất cả [init container](/docs/concepts/workloads/pods/init-containers/)
  đã hoàn thành thành công.
* `Ready`: Pod có thể phục vụ các yêu cầu và nên được thêm vào các nhóm
  cân bằng tải của tất cả Service khớp.
* `DisruptionTarget`: Pod sắp bị chấm dứt do một disruption (chẳng hạn preemption, eviction hoặc garbage-collection).
* `PodResizePending`: đã yêu cầu resize Pod nhưng không thể áp dụng. Xem [Trạng thái resize của Pod](/docs/tasks/configure-pod-container/resize-container-resources#pod-resize-status).
* `PodResizeInProgress`: Pod đang trong quá trình resize. Xem
  [Trạng thái resize của Pod](/docs/tasks/configure-pod-container/resize-container-resources#pod-resize-status).

Tên trường           | Mô tả
:--------------------|:-----------
`type`               | Tên của Pod condition này.
`status`             | Cho biết condition đó có áp dụng hay không, với các giá trị có thể là "`True`", "`False`" hoặc "`Unknown`".
`lastProbeTime`      | Mốc thời gian của lần cuối Pod condition được probe.
`lastTransitionTime` | Mốc thời gian của lần cuối Pod chuyển từ trạng thái này sang trạng thái khác.
`reason`             | Văn bản UpperCamelCase, đọc được bằng máy, cho biết lý do của lần chuyển trạng thái gần nhất của condition.
`message`            | Thông điệp đọc được bằng mắt thường, cho biết chi tiết về lần chuyển trạng thái gần nhất.

### Pod readiness {#pod-readiness-gate}

{{< feature-state for_k8s_version="v1.14" state="stable" >}}

Ứng dụng của bạn có thể chèn thêm phản hồi hoặc tín hiệu bổ sung vào PodStatus:
_Pod readiness_. Để dùng tính năng này, hãy đặt `readinessGates` trong `spec` của Pod để
chỉ định một danh sách các condition bổ sung mà kubelet đánh giá cho Pod readiness.

Readiness gate được xác định bởi trạng thái hiện tại của các trường `status.condition`
của Pod. Nếu Kubernetes không tìm thấy condition như vậy trong trường
`status.conditions` của một Pod, trạng thái của condition đó
được mặc định là "`False`".

Dưới đây là một ví dụ:

```yaml
kind: Pod
...
spec:
  readinessGates:
    - conditionType: "www.example.com/feature-1"
status:
  conditions:
    - type: Ready                              # a built-in PodCondition
      status: "False"
      lastProbeTime: null
      lastTransitionTime: 2018-01-01T00:00:00Z
    - type: "www.example.com/feature-1"        # an extra PodCondition
      status: "False"
      lastProbeTime: null
      lastTransitionTime: 2018-01-01T00:00:00Z
  containerStatuses:
    - containerID: docker://abcd...
      ready: true
...
```

Các Pod condition bạn thêm phải có tên đáp ứng
[định dạng label key](/docs/concepts/overview/working-with-objects/labels/#syntax-and-character-set) của Kubernetes.

### Trạng thái cho Pod readiness {#pod-readiness-status}

Lệnh `kubectl patch` không hỗ trợ patch status của đối tượng.
Để đặt các `status.conditions` này cho Pod, các ứng dụng và
{{< glossary_tooltip term_id="operator-pattern" text="operator">}} nên dùng
hành động `PATCH`.
Bạn có thể dùng một [thư viện client Kubernetes](/docs/reference/using-api/client-libraries/) để
viết mã đặt các Pod condition tùy chỉnh cho Pod readiness.

Đối với một Pod dùng các condition tùy chỉnh, Pod đó được đánh giá là sẵn sàng **chỉ**
khi cả hai phát biểu sau đều đúng:

* Tất cả container trong Pod đều đã sẵn sàng.
* Tất cả condition được chỉ định trong `readinessGates` đều là `True`.

Khi các container của Pod đã Ready nhưng ít nhất một condition tùy chỉnh bị thiếu hoặc
là `False`, kubelet đặt [condition](#pod-conditions) của Pod là `ContainersReady`.

### Pod readiness để khởi động container {#pod-ready-to-start-containers}

{{< feature-state for_k8s_version="v1.37" state="stable" >}}

{{< note title="Lưu ý" >}}
Trong giai đoạn phát triển ban đầu, condition này có tên là `PodHasNetwork`.
{{< /note >}}

Sau khi một Pod được lập lịch lên một node, nó cần được kubelet chấp nhận (admit) và
có mọi storage volume cần thiết được mount. Khi các giai đoạn này hoàn tất,
kubelet phối hợp với
một container runtime (dùng {{< glossary_tooltip term_id="cri" >}}) để thiết lập một
runtime sandbox và cấu hình mạng cho Pod. Nếu Pod dùng
[Dynamic Resource Allocation](/docs/concepts/resource-management/dynamic-resource-allocation/),
các resource đó cũng được cấp phát trong giai đoạn này.
Condition `PodReadyToStartContainers` được thêm vào trường `status.conditions` của Pod.

Condition được kubelet đặt là `False` khi nó phát hiện một
Pod không có runtime sandbox với mạng đã được cấu hình. Điều này xảy ra trong
các tình huống sau:

- Sớm trong vòng đời của Pod, khi kubelet chưa bắt đầu thiết lập sandbox cho
  Pod bằng container runtime.
- Muộn hơn trong vòng đời của Pod, khi Pod sandbox đã bị hủy do một trong hai nguyên nhân:
  - node khởi động lại, mà Pod không bị evict
  - đối với các container runtime dùng máy ảo để cô lập, máy ảo của Pod
    sandbox khởi động lại, sau đó đòi hỏi phải tạo một sandbox mới và
    cấu hình mạng container mới.

Sau khi việc tạo sandbox, cấu hình mạng, mount volume và (nếu được yêu cầu) cấp phát
tài nguyên động hoàn tất, kubelet đặt condition `PodReadyToStartContainers` là `True`.
Việc kéo image và tạo container diễn ra sau thời điểm này.

Đối với một Pod có init container, kubelet đặt condition `Initialized` là
`True` sau khi các init container đã hoàn thành thành công (việc này xảy ra
sau khi runtime plugin tạo sandbox và cấu hình mạng thành công). Đối với một Pod không có init container,
kubelet đặt condition `Initialized` là `True` trước khi việc tạo sandbox và cấu hình mạng bắt đầu.

## Resize Pod {#pod-resize}

{{< feature-state feature_gate_name="InPlacePodVerticalScaling" >}}
{{< feature-state feature_gate_name="InPlacePodLevelResourcesVerticalScaling" >}}

Kubernetes hỗ trợ thay đổi tài nguyên CPU và bộ nhớ được cấp cho Pod
sau khi chúng được tạo. (Với các tài nguyên hạ tầng khác, bạn cần
dùng các kỹ thuật khác riêng cho những tài nguyên đó.) Có hai cách tiếp cận
chính để resize CPU và bộ nhớ:

### Resize Pod in-place {#pod-resize-inplace}

Bạn có thể resize tài nguyên CPU và bộ nhớ ở cấp container của một Pod mà không cần tạo lại Pod.
Điều này còn được gọi là _in-place Pod vertical scaling_. Nó cho phép bạn điều chỉnh việc
phân bổ tài nguyên cho các container đang chạy mà có khả năng tránh gián đoạn ứng dụng.

Nếu bạn đã chỉ định tài nguyên ở cấp Pod, bạn cũng có thể resize chúng in-place.
Để biết thêm chi tiết, xem [Resize CPU and Memory Resources assigned to Pods](/docs/tasks/configure-pod-container/resize-pod-resources/).

Để thực hiện resize in-place, bạn cập nhật trạng thái mong muốn của Pod bằng subresource
`/resize`. Sau đó kubelet cố gắng áp dụng các giá trị tài nguyên mới cho các container
đang chạy. Các Pod {{< glossary_tooltip text="condition" term_id="condition" >}}
`PodResizePending` và `PodResizeInProgress` (được mô tả trong [Pod condition](#pod-conditions))
cho biết trạng thái của thao tác resize. Để biết thêm chi tiết về trạng thái resize, xem
[Container Resize Status](/docs/tasks/configure-pod-container/resize-container-resources/#container-resize-status).

Các lưu ý chính cho resize in-place:
- Chỉ có thể resize in-place tài nguyên CPU và bộ nhớ.
- [Lớp Quality of Service (QoS)](/docs/concepts/workloads/pods/pod-qos/) của Pod
  được xác định khi tạo và không thể thay đổi bằng việc resize.
- Bạn có thể cấu hình việc resize có yêu cầu khởi động lại container hay không bằng
  `resizePolicy` trong container specification.

Để biết hướng dẫn chi tiết về cách thực hiện resize in-place, xem
[Resize CPU and Memory Resources assigned to Containers](/docs/tasks/configure-pod-container/resize-container-resources/).

### Resize bằng cách khởi chạy các Pod thay thế

Cách tiếp cận cloud native hơn để thay đổi tài nguyên của Pod là thông qua
workload resource quản lý nó (chẳng hạn Deployment hoặc StatefulSet).
Khi bạn cập nhật đặc tả tài nguyên trong Pod template,
controller của workload tạo các Pod mới với tài nguyên đã cập nhật và chấm dứt
các Pod cũ theo chiến lược cập nhật của nó.

Cách tiếp cận này:
- Hoạt động với mọi phiên bản Kubernetes.
- Có thể thay đổi bất kỳ Pod specification nào, không chỉ tài nguyên.
- Dẫn đến việc thay thế Pod, nên bạn cần thiết kế workload của mình để xử lý
  [các disruption có kế hoạch](/docs/concepts/workloads/pods/disruptions/). Hãy cân nhắc dùng
  [PodDisruptionBudget](/docs/tasks/run-application/configure-pdb/) để kiểm soát tính khả dụng.
- Yêu cầu các Pod của bạn được quản lý bởi một workload resource.

Bạn cũng có thể dùng
[VerticalPodAutoscaler](/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/)
để tự động quản lý các khuyến nghị và cập nhật tài nguyên của Pod.

## Container probe {#container-probes}

Kubernetes cho phép bạn định nghĩa các _probe_ để liên tục giám sát tình trạng sức khỏe
của các container trong một Pod. Probe là một phép chẩn đoán được thực hiện định kỳ
bởi {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} trên một container.
Để thực hiện chẩn đoán, kubelet hoặc thực thi mã bên trong
container hoặc thực hiện một yêu cầu mạng.

Dựa trên kết quả probe, Kubernetes có thể khởi động lại các container không khỏe mạnh
hoặc ngừng gửi lưu lượng tới các container chưa sẵn sàng.

kubelet có thể tùy chọn thực hiện và phản ứng với ba loại probe trên các container
đang chạy, mỗi loại phục vụ một mục đích khác nhau. Về các cơ chế probe (`exec`,
`grpc`, `httpGet`, `tcpSocket`), các trường cấu hình và hướng dẫn sử dụng
chi tiết, xem [Liveness, Readiness, and Startup Probes](/docs/concepts/workloads/pods/probes/).

### Startup probe

Startup probe kiểm tra xem ứng dụng bên trong một container đã khởi động hay chưa.
Nếu có cấu hình startup probe, Kubernetes không thực thi liveness hoặc
readiness probe cho đến khi startup probe thành công, giúp ứng dụng
có thời gian hoàn tất việc khởi tạo.

Loại probe này chỉ được thực thi khi khởi động, không giống liveness và readiness
probe được chạy định kỳ.

Nếu startup probe thất bại, kubelet kill container, và container
chịu sự điều chỉnh của [restart policy](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) của nó.

### Liveness probe

Liveness probe xác định khi nào cần khởi động lại một container.
Ví dụ, liveness probe có thể phát hiện deadlock, khi một ứng dụng đang
chạy nhưng không thể tiến triển. Khởi động lại một container ở trạng thái như vậy
có thể giúp ứng dụng khả dụng hơn bất chấp các lỗi.

Nếu một container thất bại liveness probe nhiều lần hơn ngưỡng dung sai đã cấu hình,
kubelet khởi động lại container đó.
Liveness probe không chờ readiness probe thành công. Nếu bạn muốn
chờ trước khi thực thi liveness probe, bạn có thể định nghĩa
`initialDelaySeconds` hoặc dùng startup probe.

### Readiness probe

Readiness probe xác định khi nào một container sẵn sàng nhận lưu lượng.
Điều này hữu ích khi chờ một ứng dụng thực hiện các tác vụ khởi tạo tốn thời gian,
chẳng hạn thiết lập kết nối mạng, tải tệp và làm nóng
cache.
Readiness probe cũng có thể hữu ích về sau trong vòng đời của container,
ví dụ, khi phục hồi sau các lỗi tạm thời hoặc quá tải.

Nếu readiness probe trả về trạng thái thất bại, controller
{{< glossary_tooltip text="EndpointSlice" term_id="endpoint-slice" >}}
loại bỏ địa chỉ IP của Pod khỏi EndpointSlice của tất cả Service
khớp với Pod.

Readiness probe chạy trên container trong suốt vòng đời của nó.

## Kết thúc Pod {#pod-termination}

Vì Pod đại diện cho các tiến trình chạy trên node trong cluster, điều quan trọng là
cho phép các tiến trình đó kết thúc êm khi không còn cần đến nữa (thay vì
bị dừng đột ngột bằng tín hiệu `KILL` và không có cơ hội dọn dẹp).

Mục tiêu thiết kế là để bạn có thể yêu cầu xóa và biết khi nào các tiến trình
kết thúc, đồng thời vẫn đảm bảo các thao tác xóa cuối cùng sẽ hoàn tất.
Khi bạn yêu cầu xóa một Pod, cluster ghi nhận và theo dõi grace period dự kiến
trước khi Pod được phép bị buộc dừng (kill). Khi cơ chế theo dõi việc buộc dừng này
đã sẵn sàng, {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} sẽ cố gắng tắt
Pod một cách êm.

Thông thường, với cách kết thúc êm của Pod này, kubelet gửi yêu cầu tới container runtime
để cố gắng dừng các container trong Pod bằng cách trước tiên gửi tín hiệu TERM (còn gọi là SIGTERM),
kèm một grace period timeout, tới tiến trình chính của mỗi container.
Khi grace period hết hạn, tín hiệu KILL được gửi tới mọi tiến trình còn lại,
và Pod sau đó bị xóa khỏi
{{< glossary_tooltip text="API Server" term_id="kube-apiserver" >}}.

Để biết đầy đủ quy trình kết thúc — bao gồm stop signal tùy chỉnh, quy trình kết thúc
từng bước, buộc xóa, cách các sidecar container được tắt, và garbage
collection của các Pod đã kết thúc — xem [Kết thúc Pod](/docs/concepts/workloads/pods/pod-termination/).

## Hành vi của Pod khi kubelet khởi động lại {#kubelet-restarts}

Nếu bạn khởi động lại kubelet, các Pod (và container của chúng) tiếp tục chạy
ngay cả trong lúc khởi động lại.
Khi có các Pod đang chạy trên một node, việc dừng hoặc khởi động lại kubelet
trên node đó **không** khiến kubelet dừng tất cả Pod cục bộ
trước khi chính kubelet dừng.
Để dừng các Pod trên một node, bạn có thể dùng `kubectl drain`.

### Phát hiện việc kubelet khởi động lại

{{< feature-state feature_gate_name="ChangeContainerStatusOnKubeletRestart" >}}

Khi kubelet khởi động, nó kiểm tra xem đã có Node nào có các Pod được bind hay chưa.
Nếu [condition `Ready`](/docs/reference/node/node-status/#condition) của Node không đổi,
nói cách khác condition chưa chuyển từ true sang false, Kubernetes nhận biết đây là một _lần khởi động lại kubelet_.
(Có thể khởi động lại kubelet theo những cách khác, ví dụ để sửa một lỗi của node,
nhưng trong những trường hợp này, Kubernetes chọn phương án an toàn và coi như bạn
đã dừng kubelet rồi sau đó khởi động lại.)

Khi kubelet khởi động lại, trạng thái container được quản lý khác nhau tùy theo thiết lập feature gate:

* Theo mặc định, kubelet không thay đổi trạng thái container sau khi khởi động lại.
  Các container đã được đặt ở trạng thái `ready: true` vẫn giữ trạng thái ready.

  Nếu bạn dừng kubelet đủ lâu để nó thất bại một loạt các lần kiểm tra
  [node heartbeat](/docs/concepts/architecture/leases/#node-heart-beats),
  rồi bạn chờ trước khi khởi động lại kubelet, Kubernetes có thể bắt đầu evict các Pod khỏi Node đó.
  Tuy nhiên, dù việc evict Pod bắt đầu diễn ra, Kubernetes không đánh dấu
  từng container riêng lẻ trong các Pod đó là `ready: false`. Việc evict ở cấp Pod
  diễn ra sau khi control plane taint node với `node.kubernetes.io/not-ready` (do các heartbeat thất bại).

* Trong Kubernetes {{< skew currentVersion >}}, bạn có thể chọn dùng hành vi cũ (legacy) trong đó kubelet luôn sửa
  giá trị `ready` của các container thành false sau khi kubelet khởi động lại.

  Hành vi legacy này từng là mặc định trong thời gian dài, nhưng gây ra vấn đề cho những người dùng Kubernetes,
  đặc biệt trong các triển khai quy mô lớn. Mặc dù feature gate cho phép tạm thời quay lại hành vi
  legacy này, dự án Kubernetes khuyến nghị bạn nên gửi báo cáo lỗi nếu gặp vấn đề.
  [Feature gate](/docs/reference/command-line-tools-reference/feature-gates/#ChangeContainerStatusOnKubeletRestart)
  `ChangeContainerStatusOnKubeletRestart` sẽ bị gỡ bỏ trong tương lai.

## {{% heading "whatsnext" %}}

* Thực hành
  [gắn handler vào các sự kiện vòng đời của container](/docs/tasks/configure-pod-container/attach-handler-lifecycle-event/).

* Thực hành
  [cấu hình Liveness, Readiness và Startup Probe](/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).

* Tìm hiểu thêm về [container lifecycle hook](/docs/concepts/containers/container-lifecycle-hooks/).

* Tìm hiểu thêm về [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/).

* Để biết thông tin chi tiết về status của Pod và container trong API, xem
  tài liệu tham chiếu API về
  [`status`](/docs/reference/kubernetes-api/workload-resources/pod-v1/#PodStatus) của Pod.
