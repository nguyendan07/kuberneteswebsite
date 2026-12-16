---
title: Sidecar Container
content_type: concept
weight: 50
---

<!-- overview -->
{{< feature-state feature_gate_name="SidecarContainers" >}}

Sidecar container là các container phụ chạy cùng với container ứng dụng chính
trong cùng một {{< glossary_tooltip text="Pod" term_id="pod" >}}.
Các container này được dùng để tăng cường hoặc mở rộng chức năng của _app
container_ chính bằng cách cung cấp các dịch vụ hoặc chức năng bổ sung như ghi log, giám sát,
bảo mật hoặc đồng bộ dữ liệu, mà không can thiệp trực tiếp vào mã nguồn ứng dụng chính.

Thông thường, bạn chỉ có một app container trong một Pod. Ví dụ, nếu bạn có một ứng dụng
web cần một webserver cục bộ, thì webserver cục bộ là sidecar còn
ứng dụng web chính là app container.

<!-- body -->

## Sidecar container trong Kubernetes {#pod-sidecar-containers}

Kubernetes triển khai sidecar container như một trường hợp đặc biệt của
[init container](/docs/concepts/workloads/pods/init-containers/); sidecar container tiếp tục
chạy sau khi Pod khởi động. Tài liệu này dùng thuật ngữ _regular init container_ để chỉ rõ
những container chỉ chạy trong lúc Pod khởi động.

Với điều kiện cluster của bạn đã bật
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `SidecarContainers`
(tính năng này được bật mặc định từ Kubernetes v1.29), bạn có thể chỉ định `restartPolicy`
cho các container được liệt kê trong trường `initContainers` của Pod.
Các container _sidecar_ có thể khởi động lại này độc lập với các init container khác và với
(các) container ứng dụng chính trong cùng Pod.
Chúng có thể được khởi động, dừng hoặc khởi động lại mà không ảnh hưởng đến container ứng dụng chính
và các init container khác.

Bạn cũng có thể chạy một Pod với nhiều container không được đánh dấu là init hay sidecar
container. Cách này phù hợp nếu các container trong Pod đều cần thiết để
Pod hoạt động nói chung, nhưng bạn không cần kiểm soát container nào khởi động hay dừng trước.
Bạn cũng có thể làm vậy nếu cần hỗ trợ các phiên bản Kubernetes cũ hơn không
hỗ trợ trường `restartPolicy` ở cấp container.

### Ứng dụng ví dụ {#sidecar-example}

Dưới đây là ví dụ về một Deployment với hai container, trong đó có một sidecar:

{{< note title="Lưu ý" >}}
Trong ví dụ này, sidecar container được cố ý định nghĩa trong `initContainers`
với `restartPolicy: Always`. Kubernetes coi các container như vậy là sidecar và chúng tiếp tục
chạy trong suốt vòng đời của Pod.
{{< /note >}}

{{% code_sample language="yaml" file="application/deployment-sidecar.yaml" %}}

## Sidecar container và vòng đời của Pod {#sidecar-containers-and-pod-lifecycle}

Nếu một init container được tạo với `restartPolicy` đặt là `Always`, nó sẽ
khởi động và tiếp tục chạy trong toàn bộ vòng đời của Pod. Điều này hữu ích để
chạy các dịch vụ hỗ trợ tách biệt khỏi các container ứng dụng chính.

Nếu một `readinessProbe` được chỉ định cho init container này, kết quả của nó sẽ được dùng
để xác định trạng thái `ready` của Pod.

Vì các container này được định nghĩa là init container, chúng được hưởng cùng các
đảm bảo về thứ tự và tính tuần tự như regular init container, cho phép bạn trộn
sidecar container với regular init container cho các luồng khởi tạo Pod phức tạp.

So với regular init container, các sidecar được định nghĩa trong `initContainers` tiếp tục
chạy sau khi đã khởi động. Điều này quan trọng khi có nhiều hơn một mục trong
`.spec.initContainers` của một Pod. Sau khi một init container kiểu sidecar đang chạy (kubelet
đã đặt status `started` của init container đó thành true), kubelet mới khởi động
init container tiếp theo trong danh sách có thứ tự `.spec.initContainers`.
Status đó trở thành true hoặc vì có một tiến trình đang chạy trong
container và không có startup probe nào được định nghĩa, hoặc do `startupProbe` của nó thành công.

Khi Pod [chấm dứt](/docs/concepts/workloads/pods/pod-termination/#termination-with-sidecars),
kubelet hoãn việc chấm dứt các sidecar container cho đến khi container ứng dụng chính đã dừng hoàn toàn.
Sau đó các sidecar container được tắt theo thứ tự ngược lại với thứ tự chúng xuất hiện trong spec của Pod.
Cách làm này bảo đảm các sidecar vẫn hoạt động, hỗ trợ các container khác trong Pod,
cho đến khi dịch vụ của chúng không còn cần thiết.

### Job với sidecar container

Nếu bạn định nghĩa một Job dùng sidecar theo kiểu init container của Kubernetes,
sidecar container trong mỗi Pod không ngăn Job hoàn thành sau khi
container chính đã kết thúc.

Dưới đây là ví dụ về một Job với hai container, trong đó có một sidecar:

{{% code_sample language="yaml" file="application/job/job-sidecar.yaml" %}}

## Khác biệt so với application container

Sidecar container chạy cạnh các _app container_ trong cùng Pod. Tuy nhiên, chúng không
thực thi logic ứng dụng chính; thay vào đó, chúng cung cấp chức năng hỗ trợ cho
ứng dụng chính.

Sidecar container có vòng đời độc lập riêng. Chúng có thể được khởi động, dừng
và khởi động lại độc lập với các app container. Điều này có nghĩa là bạn có thể cập nhật, scale hoặc
bảo trì sidecar container mà không ảnh hưởng đến ứng dụng chính.

Sidecar container dùng chung namespace mạng và lưu trữ với container
chính. Việc đặt cùng chỗ này cho phép chúng tương tác chặt chẽ và chia sẻ tài nguyên.

Từ góc nhìn của Kubernetes, việc tắt êm (graceful termination) của sidecar container ít quan trọng hơn.
Khi các container khác dùng hết toàn bộ thời gian graceful termination được cấp, các sidecar container
sẽ nhận tín hiệu `SIGTERM`, sau đó là tín hiệu `SIGKILL`, trước khi kịp tắt êm. 
Vì vậy, các exit code khác `0` (`0` biểu thị thoát thành công) của sidecar container là bình thường
khi Pod chấm dứt và nhìn chung nên được các công cụ bên ngoài bỏ qua.

## Khác biệt so với init container

Sidecar container làm việc cùng container chính, mở rộng chức năng của nó và
cung cấp các dịch vụ bổ sung.

Sidecar container chạy đồng thời với container ứng dụng chính. Chúng hoạt động
trong suốt vòng đời của Pod và có thể được khởi động, dừng độc lập với
container chính. Khác với [init container](/docs/concepts/workloads/pods/init-containers/),
sidecar container hỗ trợ [probe](/docs/concepts/workloads/pods/probes/#types-of-probe) để kiểm soát vòng đời của chúng.

Sidecar container có thể tương tác trực tiếp với các container ứng dụng chính, vì
giống init container, chúng luôn dùng chung mạng, và có thể tùy chọn dùng chung
volume (filesystem).

Init container dừng trước khi các container chính khởi động, nên init container không thể
trao đổi thông điệp với app container trong Pod. Mọi việc truyền dữ liệu đều một chiều
(ví dụ, một init container có thể đặt thông tin vào một volume `emptyDir`).

Thay đổi image của một sidecar container sẽ không khiến Pod khởi động lại, nhưng sẽ
kích hoạt việc khởi động lại container.

## Yêu cầu và giới hạn tài nguyên {#resource-sharing-within-containers}

Scheduler đặt Pod lên một node dựa trên lượng mỗi loại tài nguyên mà Pod
yêu cầu xét như một tổng thể, nên các yêu cầu bạn đặt trên sidecar container có thể ảnh hưởng đến
việc Pod có thể được lập lịch hay không và ở đâu.

Sidecar container tiếp tục chạy cạnh các app container, nên Kubernetes cộng
yêu cầu của chúng vào yêu cầu của các app container.
Khi một init container khởi động, các sidecar container được liệt kê trước nó trong trường
`initContainers` đã đang chạy, nên Kubernetes tính yêu cầu của chúng
cùng với yêu cầu của init container đó.
Do đó, thứ tự của sidecar container và init container trong trường
`initContainers` có thể làm thay đổi yêu cầu của Pod.

Xem [Yêu cầu và giới hạn hiệu dụng của Pod](/docs/concepts/resource-management/effective-pod-requests-limits/)
để biết cách Kubernetes tính yêu cầu và giới hạn của một Pod, kèm ví dụ.

## {{% heading "whatsnext" %}}

* Tìm hiểu cách [áp dụng Sidecar Container](/docs/tutorials/configuration/pod-sidecar-containers/)
* Đọc một bài blog về [native sidecar container](/blog/2023/08/25/native-sidecar-containers/).
* Đọc về [tạo một Pod có init container](/docs/tasks/configure-pod-container/configure-pod-initialization/#create-a-pod-that-has-an-init-container).
* Tìm hiểu về [các loại probe](/docs/concepts/workloads/pods/probes/#types-of-probe): liveness, readiness, startup probe.
* Tìm hiểu về [pod overhead](/docs/concepts/scheduling-eviction/pod-overhead/).
