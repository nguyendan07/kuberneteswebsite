---
title: Kết thúc Pod
content_type: concept
weight: 45
---

<!-- overview -->

Vì Pod đại diện cho các tiến trình chạy trên node trong cluster, điều quan trọng là
cho phép các tiến trình đó kết thúc êm (graceful) khi không còn cần đến nữa, thay vì
bị dừng đột ngột bằng tín hiệu `KILL` và không có cơ hội dọn dẹp.

Mục tiêu thiết kế là để bạn có thể yêu cầu xóa và biết khi nào các tiến trình kết thúc,
đồng thời vẫn đảm bảo các thao tác xóa cuối cùng sẽ hoàn tất.
Khi bạn yêu cầu xóa một Pod, cluster ghi nhận và theo dõi grace period dự kiến
trước khi Pod được phép bị buộc dừng (kill). Khi cơ chế theo dõi việc buộc dừng này
đã sẵn sàng, {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} sẽ cố gắng
tắt Pod một cách êm.

<!-- body -->

Thông thường, với cách kết thúc êm của Pod này, kubelet gửi yêu cầu tới container runtime
để cố gắng dừng các container trong Pod bằng cách trước tiên gửi tín hiệu TERM (còn gọi là SIGTERM),
kèm một grace period timeout, tới tiến trình chính của mỗi container.
Container runtime xử lý các yêu cầu dừng container một cách bất đồng bộ.
Không có gì đảm bảo về thứ tự xử lý của các yêu cầu này.
Nhiều container runtime tuân theo giá trị `STOPSIGNAL` được định nghĩa trong container image và,
nếu khác, sẽ gửi STOPSIGNAL được cấu hình trong container image thay cho TERM.
Khi grace period hết hạn, tín hiệu KILL được gửi tới mọi tiến trình còn lại,
và Pod sau đó bị xóa khỏi
{{< glossary_tooltip text="API Server" term_id="kube-apiserver" >}}. Nếu kubelet hoặc
dịch vụ quản lý của container runtime được khởi động lại trong lúc chờ các tiến trình kết thúc,
cluster sẽ thử lại từ đầu, bao gồm toàn bộ grace period ban đầu.

## Stop Signals {#pod-termination-stop-signals}

Tín hiệu dừng dùng để kill container có thể được định nghĩa trong container image bằng chỉ thị `STOPSIGNAL`.
Nếu image không định nghĩa tín hiệu dừng nào, tín hiệu mặc định của container runtime
(SIGTERM đối với cả containerd và CRI-O) sẽ được dùng để kill container.

### Định nghĩa stop signal tùy chỉnh

{{< feature-state feature_gate_name="ContainerStopSignals" >}}

Nếu feature gate `ContainerStopSignals` được bật, bạn có thể cấu hình một tín hiệu dừng tùy chỉnh
cho các container từ phần Lifecycle của container. Trường `spec.os.name` của Pod
bắt buộc phải có để có thể định nghĩa tín hiệu dừng trong lifecycle của container.
Danh sách các tín hiệu hợp lệ phụ thuộc vào hệ điều hành mà Pod được lập lịch tới.
Đối với Pod được lập lịch tới các node Windows, chỉ hỗ trợ SIGTERM và SIGKILL là tín hiệu hợp lệ.

Dưới đây là ví dụ về một Pod spec định nghĩa stop signal tùy chỉnh:

```yaml
spec:
  os:
    name: linux
  containers:
    - name: my-container
      image: container-image:latest
      lifecycle:
        stopSignal: SIGUSR1
```

Nếu stop signal được định nghĩa trong lifecycle, nó sẽ ghi đè tín hiệu được định nghĩa trong container image.
Nếu container spec không định nghĩa stop signal nào, container sẽ quay về hành vi mặc định.

## Quy trình kết thúc Pod {#pod-termination-flow}

Quy trình kết thúc Pod, minh họa bằng một ví dụ:

1. Bạn dùng công cụ `kubectl` để xóa thủ công một Pod cụ thể, với grace period mặc định
   (30 giây).

1. Pod trong API server được cập nhật với thời điểm mà sau đó Pod bị coi là "chết"
   cùng với grace period.
   Nếu bạn dùng `kubectl describe` để kiểm tra Pod đang xóa, Pod đó hiển thị là "Terminating".
   Trên node nơi Pod đang chạy: ngay khi kubelet thấy Pod đã được đánh dấu
   là đang kết thúc (một khoảng thời gian tắt êm đã được thiết lập), kubelet bắt đầu quy trình
   tắt Pod cục bộ.

   1. Nếu một trong các container của Pod đã định nghĩa `preStop`
      [hook](/docs/concepts/containers/container-lifecycle-hooks) và `terminationGracePeriodSeconds`
      trong Pod spec không được đặt là 0, kubelet chạy hook đó bên trong container.
      Giá trị mặc định của `terminationGracePeriodSeconds` là 30 giây.

      Nếu hook `preStop` vẫn đang chạy sau khi grace period hết hạn, kubelet yêu cầu
      gia hạn thêm một lần, ngắn, 2 giây.

   {{% note %}}
   Nếu hook `preStop` cần nhiều thời gian hơn để hoàn tất so với grace period mặc định cho phép,
   bạn phải điều chỉnh `terminationGracePeriodSeconds` cho phù hợp.
   {{% /note %}}

   1. kubelet kích hoạt container runtime gửi tín hiệu TERM tới tiến trình 1 bên trong mỗi
      container.

      Có [thứ tự đặc biệt](#termination-with-sidecars) nếu Pod có định nghĩa
      {{< glossary_tooltip text="sidecar container" term_id="sidecar-container" >}}.
      Nếu không, các container trong Pod nhận tín hiệu TERM vào những thời điểm khác nhau và theo
      thứ tự tùy ý. Nếu thứ tự tắt quan trọng, hãy cân nhắc dùng hook `preStop`
      để đồng bộ hóa (hoặc chuyển sang dùng sidecar container).

1. Cùng lúc kubelet bắt đầu tắt êm Pod, control plane
   đánh giá xem có nên loại bỏ Pod đang tắt đó khỏi các đối tượng EndpointSlice hay không,
   trong đó các đối tượng này đại diện cho một {{< glossary_tooltip term_id="service" text="Service" >}}
   có cấu hình {{< glossary_tooltip text="selector" term_id="selector" >}}.
   {{< glossary_tooltip text="ReplicaSet" term_id="replica-set" >}} và các workload resource khác
   không còn coi Pod đang tắt là một bản sao hợp lệ, đang phục vụ.

   Các Pod tắt chậm không nên tiếp tục phục vụ lưu lượng thông thường và nên bắt đầu
   kết thúc và hoàn tất việc xử lý các kết nối đang mở. Một số ứng dụng cần làm nhiều hơn
   việc hoàn tất các kết nối đang mở và cần kết thúc êm hơn, ví dụ như
   xả (drain) và hoàn tất các phiên làm việc.

   Mọi endpoint đại diện cho các Pod đang kết thúc không bị loại bỏ ngay khỏi
   EndpointSlice, và một trạng thái cho biết [trạng thái terminating](/docs/concepts/services-networking/endpoint-slices/#conditions)
   được cung cấp qua EndpointSlice API.
   Các endpoint đang terminating luôn có trạng thái `ready` là `false` (để tương thích ngược
   với các phiên bản trước 1.26), nên load balancer sẽ không dùng nó cho lưu lượng thông thường.

   Nếu cần drain lưu lượng trên Pod đang terminating, có thể kiểm tra mức sẵn sàng thực tế
   thông qua condition `serving`. Bạn có thể xem thêm chi tiết về cách triển khai drain kết nối trong
   hướng dẫn [Pods And Endpoints Termination Flow](/docs/tutorials/services/pods-and-endpoint-termination-flow/)

   <a id="pod-termination-beyond-grace-period" />

1. kubelet đảm bảo Pod được tắt và kết thúc

   1. Khi grace period hết hạn, nếu vẫn còn bất kỳ container nào đang chạy trong Pod,
      kubelet kích hoạt việc buộc tắt.
      Container runtime gửi `SIGKILL` tới mọi tiến trình còn đang chạy trong bất kỳ container nào của Pod.
      kubelet cũng dọn dẹp container `pause` ẩn nếu container runtime đó có dùng.
   1. kubelet chuyển Pod sang một phase cuối (`Failed` hoặc `Succeeded` tùy thuộc vào
      trạng thái kết thúc của các container).
   1. kubelet kích hoạt việc buộc xóa đối tượng Pod khỏi API server, bằng cách đặt grace period
      là 0 (xóa ngay lập tức).
   1. API server xóa đối tượng API của Pod, và từ đó không client nào còn thấy nó nữa.

## Buộc kết thúc Pod {#pod-termination-forced}

{{< caution >}}
Việc buộc xóa có thể gây gián đoạn đối với một số workload và các Pod của chúng.
{{< /caution >}}

Theo mặc định, mọi thao tác xóa đều êm trong vòng 30 giây. Lệnh `kubectl delete` hỗ trợ
tùy chọn `--grace-period=<seconds>` cho phép bạn ghi đè giá trị mặc định và chỉ định
giá trị riêng.

Đặt grace period là `0` sẽ buộc xóa Pod khỏi API server ngay lập tức.
Nếu Pod vẫn đang chạy trên một node, việc buộc xóa đó kích hoạt kubelet
bắt đầu dọn dẹp ngay.

Khi dùng kubectl, bạn phải chỉ định thêm cờ `--force` cùng với `--grace-period=0`
để thực hiện việc buộc xóa.

Khi thực hiện buộc xóa, API server không chờ xác nhận
từ kubelet rằng Pod đã kết thúc trên node mà nó đang chạy. API server
xóa Pod trong API ngay lập tức để có thể tạo một Pod mới với cùng
tên. Trên node, các Pod được đặt để kết thúc ngay lập tức vẫn sẽ được cho
một grace period ngắn trước khi bị buộc dừng.

{{< caution >}}
Xóa ngay lập tức không chờ xác nhận rằng resource đang chạy đã kết thúc.
Resource đó có thể tiếp tục chạy trên cluster vô thời hạn.
{{< /caution >}}

Nếu bạn cần buộc xóa các Pod thuộc một StatefulSet, hãy tham khảo tài liệu tác vụ
[xóa Pod khỏi StatefulSet](/docs/tasks/run-application/force-delete-stateful-set-pod/).

## Tắt Pod và sidecar container {#termination-with-sidecars}

Nếu Pod của bạn có một hoặc nhiều
[sidecar container](/docs/concepts/workloads/pods/sidecar-containers/)
(init container có restart policy `Always`), kubelet sẽ trì hoãn việc gửi
tín hiệu TERM tới các sidecar container này cho đến khi container chính cuối cùng đã kết thúc hoàn toàn.
Các sidecar container sẽ được kết thúc theo thứ tự ngược với thứ tự chúng được định nghĩa trong Pod spec.
Điều này đảm bảo các sidecar container tiếp tục phục vụ các container khác trong Pod cho đến khi
không còn cần đến nữa.

Điều này có nghĩa là việc một container chính kết thúc chậm cũng sẽ làm chậm việc kết thúc các sidecar container.
Nếu grace period hết hạn trước khi quá trình kết thúc hoàn tất, Pod có thể rơi vào [buộc kết thúc](#pod-termination-beyond-grace-period).
Trong trường hợp này, mọi container còn lại trong Pod sẽ được kết thúc đồng thời với một grace period ngắn.

Tương tự, nếu Pod có hook `preStop` chạy vượt quá termination grace period, việc kết thúc khẩn cấp có thể xảy ra.
Nói chung, nếu bạn đã dùng hook `preStop` để kiểm soát thứ tự kết thúc mà không dùng sidecar container, bây giờ bạn có thể
gỡ chúng đi và để kubelet tự động quản lý việc kết thúc sidecar.

## Garbage collection của Pod {#pod-garbage-collection}

Đối với các Pod bị lỗi (failed), đối tượng API vẫn tồn tại trong API của cluster cho đến khi con người hoặc
tiến trình {{< glossary_tooltip term_id="controller" text="controller" >}}
xóa chúng một cách tường minh.

Pod garbage collector (PodGC), là một controller trong control plane, dọn dẹp các
Pod đã kết thúc (có phase là `Succeeded` hoặc `Failed`), khi số lượng Pod vượt quá
ngưỡng được cấu hình (xác định bởi `terminated-pod-gc-threshold` trong kube-controller-manager).
Điều này tránh rò rỉ resource khi các Pod được tạo ra và kết thúc theo thời gian.

Ngoài ra, PodGC dọn dẹp mọi Pod thỏa mãn bất kỳ điều kiện nào sau đây:

1. là Pod mồ côi (orphan) - được gắn với một node không còn tồn tại,
1. là các Pod đang terminating chưa được lập lịch,
1. là các Pod đang terminating, được gắn với một node chưa sẵn sàng (non-ready) bị taint bởi
   [`node.kubernetes.io/out-of-service`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-out-of-service).

Cùng với việc dọn dẹp Pod, PodGC cũng sẽ đánh dấu chúng là failed nếu chúng đang ở một phase
chưa kết thúc. Ngoài ra, PodGC thêm một Pod disruption condition khi dọn dẹp một Pod mồ côi.
Xem [Pod disruption conditions](/docs/concepts/workloads/pods/disruptions#pod-disruption-conditions)
để biết thêm chi tiết.

## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [vòng đời của Pod](/docs/concepts/workloads/pods/pod-lifecycle/).
* Tìm hiểu thêm về [container lifecycle hook](/docs/concepts/containers/container-lifecycle-hooks/),
  bao gồm hook `preStop` được dùng trong quá trình kết thúc.
* Tìm hiểu thêm về [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/).
* Làm theo hướng dẫn [Pods And Endpoints Termination Flow](/docs/tutorials/services/pods-and-endpoint-termination-flow/)
  để biết cách drain kết nối trong quá trình kết thúc.
* Tìm hiểu cách [drain node một cách an toàn](/docs/tasks/administer-cluster/safely-drain-node/).
* Tìm hiểu cách [buộc xóa Pod khỏi một StatefulSet](/docs/tasks/run-application/force-delete-stateful-set-pod/).
