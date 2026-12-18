---
title: Áp dụng Sidecar Container
content_type: tutorial
weight: 40
min-kubernetes-server-version: 1.29
---

<!-- overview -->

Phần này dành cho những người đang áp dụng tính năng
[sidecar container](/docs/concepts/workloads/pods/sidecar-containers/) tích hợp sẵn mới cho các workload của họ.

Sidecar container không phải là một khái niệm mới, như đã được đề cập trong
[bài viết blog này](/blog/2015/06/the-distributed-system-toolkit-patterns/).
Kubernetes cho phép chạy nhiều container trong một Pod để triển khai khái niệm này.
Tuy nhiên, việc chạy sidecar container như một container thông thường
có rất nhiều hạn chế mà giờ đây đã được khắc phục nhờ hỗ trợ sidecar container tích hợp sẵn mới.

{{< feature-state feature_gate_name="SidecarContainers" >}}

## {{% heading "objectives" %}}

- Hiểu nhu cầu sử dụng sidecar container
- Có khả năng khắc phục sự cố với sidecar container
- Hiểu các lựa chọn để "tiêm" (inject) sidecar container một cách phổ quát vào bất kỳ workload nào

## {{% heading "prerequisites" %}}

{{< include "task-tutorial-prereqs.md" >}} {{< version-check >}}

<!-- lessoncontent -->

## Tổng quan về sidecar container

Sidecar container là các container phụ chạy song song với container ứng dụng
chính trong cùng một {{< glossary_tooltip text="Pod" term_id="pod" >}}.
Các container này được dùng để nâng cao hoặc mở rộng chức năng của _container ứng dụng_
chính bằng cách cung cấp thêm các dịch vụ hoặc tính năng như ghi log, giám sát,
bảo mật, hoặc đồng bộ dữ liệu, mà không làm thay đổi trực tiếp mã nguồn ứng dụng chính.
Bạn có thể đọc thêm tại trang khái niệm [Sidecar container](/docs/concepts/workloads/pods/sidecar-containers/).

Khái niệm sidecar container không mới và có nhiều cách triển khai khác nhau cho khái niệm này.
Bên cạnh các sidecar container mà chính bạn, người định nghĩa Pod, muốn chạy, bạn cũng có thể thấy
một số {{< glossary_tooltip text="addon" term_id="addons" >}} chỉnh sửa Pod - trước khi Pod
bắt đầu chạy - để thêm các sidecar container bổ sung. Cơ chế để _tiêm_ (inject) các sidecar
bổ sung đó thường là [mutating webhook](/docs/reference/access-authn-authz/admission-controllers/#mutatingadmissionwebhook).
Ví dụ, một addon service mesh có thể tiêm một sidecar giúp cấu hình mutual TLS và mã hóa
trên đường truyền giữa các Pod khác nhau.

Mặc dù khái niệm sidecar container không mới,
nhưng việc hỗ trợ gốc (native) tính năng này trong Kubernetes lại là điều mới. Và cũng như mọi tính năng mới khác,
việc áp dụng tính năng này có thể đi kèm một số thách thức nhất định.

Hướng dẫn này khám phá những thách thức và giải pháp mà người dùng cuối cũng như
tác giả của các sidecar container có thể gặp phải.

## Lợi ích của sidecar container tích hợp sẵn

Sử dụng hỗ trợ gốc của Kubernetes cho sidecar container mang lại nhiều lợi ích:

1. Bạn có thể cấu hình một sidecar container gốc khởi động trước các
   {{< glossary_tooltip text="init container" term_id="init-container" >}}.
1. Sidecar container tích hợp sẵn có thể được thiết kế để đảm bảo rằng chúng được chấm dứt sau cùng.
   Sidecar container sẽ nhận tín hiệu `SIGTERM` sau khi tất cả các container thông thường
   đã hoàn thành và chấm dứt. Nếu sidecar container không tắt êm (gracefully shut down),
   tín hiệu `SIGKILL` sẽ được dùng để chấm dứt nó.
1. Với Job, khi Pod có `restartPolicy: OnFailure` hoặc `restartPolicy: Never`,
   sidecar container gốc sẽ không chặn quá trình hoàn thành của Pod. Với sidecar container kiểu cũ,
   cần có xử lý đặc biệt cho tình huống này.
1. Ngoài ra, với Job, sidecar container tích hợp sẵn sẽ tiếp tục được khởi động lại khi chúng dừng,
   ngay cả khi các container thông thường không được khởi động lại với `restartPolicy: Never` của Pod.

Xem [sự khác biệt so với init container](/docs/concepts/workloads/pods/sidecar-containers/#differences-from-init-containers)
để tìm hiểu thêm về điều này.

## Áp dụng sidecar container tích hợp sẵn

[Feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `SidecarContainers`
ở trạng thái beta từ phiên bản Kubernetes 1.29 và được bật mặc định.
Một số cluster có thể đã tắt tính năng này hoặc cài đặt phần mềm không tương thích với tính năng này.

Khi điều này xảy ra, Pod có thể bị từ chối hoặc các sidecar container có thể chặn quá trình khởi động Pod,
khiến Pod không thể sử dụng được. Tình trạng này dễ phát hiện vì Pod chỉ đơn giản là bị kẹt ở
bước khởi tạo (initialization). Tuy nhiên, thường không rõ nguyên nhân gây ra vấn đề là gì.

Dưới đây là các lưu ý và bước khắc phục sự cố mà bạn có thể thực hiện khi áp dụng sidecar container cho workload của mình.

### Đảm bảo feature gate đã được bật

Bước đầu tiên, hãy đảm bảo cả API server và các Node đều đang chạy Kubernetes phiên bản v1.29 trở
lên. Tính năng này sẽ bị lỗi trên các cluster có Node chạy phiên bản cũ hơn nơi tính năng chưa được bật.

{{< alert title="Lưu ý" color="info" >}}

Tính năng này có thể được bật trên các node chạy phiên bản 1.28. Hành vi chấm dứt của sidecar
container tích hợp sẵn ở phiên bản 1.28 khác với bản mới hơn, và không nên điều chỉnh
hành vi của sidecar theo phiên bản 1.28. Tuy nhiên, nếu mối quan tâm duy nhất là thứ tự khởi động,
nhận định trên có thể đổi thành các Node chạy phiên bản 1.28 đã bật feature gate.

{{< /alert >}}

Bạn nên đảm bảo rằng feature gate đã được bật cho (các) API server trong control plane
**và** cho tất cả các node.

Một trong những cách để kiểm tra việc bật feature gate là chạy lệnh như sau:

- Đối với API Server:

  ```shell
  kubectl get --raw /metrics | grep kubernetes_feature_enabled | grep SidecarContainers
  ```

- Đối với từng node cụ thể:

  ```shell
  kubectl get --raw /api/v1/nodes/<node-name>/proxy/metrics | grep kubernetes_feature_enabled | grep SidecarContainers
  ```

Nếu bạn thấy kết quả tương tự như sau:

```
kubernetes_feature_enabled{name="SidecarContainers",stage="BETA"} 1
```

điều đó có nghĩa là tính năng đã được bật.

### Kiểm tra công cụ bên thứ ba và mutating webhook

Nếu bạn gặp sự cố khi xác thực tính năng, đó có thể là dấu hiệu cho thấy một trong các
công cụ bên thứ ba hoặc mutating webhook đang gặp lỗi.

Khi feature gate `SidecarContainers` được bật, Pod có thêm một trường mới trong API của nó.
Một số công cụ hoặc mutating webhook có thể đã được biên dịch với phiên bản Kubernetes API cũ hơn.

Nếu các công cụ giữ nguyên các trường không xác định bằng cách sử dụng các chiến lược patch để sửa đổi đối tượng Pod,
điều này sẽ không gây ra vấn đề. Tuy nhiên, có những công cụ sẽ loại bỏ các trường không xác định;
nếu bạn đang dùng các công cụ đó, chúng phải được biên dịch lại với mã nguồn Kubernetes API client phiên bản v1.28 trở lên.

Cách để kiểm tra điều này là dùng lệnh `kubectl describe pod` với Pod đã đi qua
mutating admission. Nếu bất kỳ công cụ nào loại bỏ trường mới (`restartPolicy:Always`),
bạn sẽ không thấy trường đó trong kết quả đầu ra của lệnh.

Nếu bạn gặp phải sự cố như vậy, vui lòng thông báo cho tác giả của công cụ hoặc webhook
sử dụng một trong các chiến lược patch để sửa đổi đối tượng thay vì cập nhật toàn bộ đối tượng.

{{< alert  title="Lưu ý" color="info" >}}

Mutating webhook có thể cập nhật Pod dựa trên một số điều kiện nhất định.
Do đó, sidecar container có thể hoạt động trên một số Pod và thất bại trên các Pod khác.

{{< /alert >}}

### Tự động tiêm sidecar

Nếu bạn đang sử dụng phần mềm tự động tiêm sidecar,
có một vài chiến lược khả thi mà bạn có thể áp dụng để
đảm bảo có thể sử dụng sidecar container gốc.
Tất cả các chiến lược này nhìn chung đều là các lựa chọn giúp bạn quyết định xem
Pod sắp được tiêm sidecar sẽ được lập lịch lên một Node có hỗ trợ tính năng này hay không.

Ví dụ, bạn có thể theo dõi [cuộc thảo luận này trong cộng đồng Istio](https://github.com/istio/istio/issues/48794).
Cuộc thảo luận khám phá các lựa chọn được liệt kê bên dưới.

1. Đánh dấu các Pod sẽ chạy trên các node hỗ trợ sidecar. Bạn có thể sử dụng node label
   và node affinity để đánh dấu các node hỗ trợ sidecar container và các Pod chạy trên những node đó.
1. Kiểm tra tính tương thích của Node khi tiêm. Trong quá trình tiêm sidecar, bạn có thể dùng
   các chiến lược sau để kiểm tra tính tương thích của node:
   - truy vấn phiên bản node và giả định feature gate đã được bật trên phiên bản 1.29+
   - truy vấn metric Prometheus của node và kiểm tra trạng thái bật của tính năng
   - giả định các node đang chạy trong [độ lệch phiên bản được hỗ trợ](/releases/version-skew-policy/#supported-version-skew)
     so với API server
   - có thể có những cách tùy chỉnh khác để phát hiện tính tương thích của node.
1. Phát triển một bộ tiêm sidecar phổ quát (universal sidecar injector). Ý tưởng của bộ tiêm sidecar phổ quát là
   tiêm sidecar container dưới dạng cả container thông thường lẫn sidecar container gốc.
   Sau đó dùng logic lúc chạy (runtime) để quyết định container nào sẽ hoạt động. Bộ tiêm sidecar phổ quát
   gây lãng phí vì sẽ tính yêu cầu tài nguyên hai lần, nhưng có thể xem là một giải pháp
   khả thi cho các trường hợp đặc biệt.
   - Một cách là khi sidecar container gốc khởi động,
     nó phát hiện phiên bản node và thoát ngay lập tức nếu phiên bản đó không hỗ trợ tính năng sidecar.
   - Cân nhắc một thiết kế phát hiện tính năng lúc chạy:
     - Định nghĩa một thư mục `emptyDir` để các container có thể giao tiếp với nhau
     - Tiêm một init container, tạm gọi là `NativeSidecar`, với `restartPolicy=Always`.
     - `NativeSidecar` phải ghi một tệp vào thư mục `emptyDir` để đánh dấu lần chạy đầu tiên và thoát
       ngay lập tức với mã thoát `0`.
     - Khi `NativeSidecar` khởi động lại (khi sidecar gốc được hỗ trợ), nó kiểm tra thấy tệp đó đã
       tồn tại trong `emptyDir` và sửa đổi tệp — cho thấy sidecar container tích hợp sẵn
       được hỗ trợ và đang chạy.
     - Tiêm một container thông thường, tạm gọi là `OldWaySidecar`.
     - Khi `OldWaySidecar` khởi động, nó kiểm tra sự tồn tại của tệp trong `emptyDir`.
     - Nếu tệp cho thấy `NativeSidecar` KHÔNG đang chạy, nó giả định rằng tính năng sidecar
       không được hỗ trợ và hoạt động với vai trò là sidecar.
     - Nếu tệp cho thấy `NativeSidecar` đang chạy, nó sẽ không làm gì cả và ngủ
       vĩnh viễn (trong trường hợp Pod có `restartPolicy=Always`) hoặc thoát ngay với mã thoát `0`
       (trong trường hợp Pod có `restartPolicy!=Always`).

## {{% heading "whatsnext" %}}

- Tìm hiểu thêm về [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/).
