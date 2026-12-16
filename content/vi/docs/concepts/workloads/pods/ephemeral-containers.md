---
title: Ephemeral Container
content_type: concept
weight: 60
---

<!-- overview -->

{{< feature-state state="stable" for_k8s_version="v1.25" >}}

Trang này cung cấp tổng quan về ephemeral container: một loại container đặc biệt
chạy tạm thời trong một {{< glossary_tooltip term_id="pod" >}} đang tồn tại để
thực hiện các hành động do người dùng khởi tạo, chẳng hạn như khắc phục sự cố. Bạn dùng
ephemeral container để kiểm tra các dịch vụ, chứ không phải để xây dựng ứng dụng.

<!-- body -->

## Tìm hiểu về ephemeral container

{{< glossary_tooltip text="Pod" term_id="pod" >}} là khối xây dựng cơ bản
của các ứng dụng Kubernetes. Vì Pod được thiết kế để dùng một lần và có thể
thay thế, bạn không thể thêm container vào Pod sau khi nó đã được tạo.
Thay vào đó, bạn thường xóa và thay thế Pod theo cách có kiểm soát bằng
{{< glossary_tooltip text="Deployment" term_id="deployment" >}}.

Tuy vậy, đôi khi cần kiểm tra trạng thái của một Pod đang tồn tại, ví dụ để
khắc phục một lỗi khó tái hiện. Trong những trường hợp này, bạn có thể chạy
một ephemeral container trong Pod đang tồn tại để kiểm tra trạng thái của nó và chạy
các lệnh tùy ý.

### Ephemeral container là gì?

Ephemeral container khác với các container khác ở chỗ chúng không có bảo đảm
về tài nguyên hay việc thực thi, và sẽ không bao giờ được tự động khởi động lại, nên
chúng không phù hợp để xây dựng ứng dụng. Ephemeral container được
mô tả bằng cùng `ContainerSpec` như container thông thường, nhưng nhiều trường
không tương thích và bị cấm đối với ephemeral container.

- Ephemeral container không được có cổng, nên các trường như `ports`,
  `livenessProbe`, `readinessProbe` bị cấm.
- Việc cấp phát tài nguyên của Pod là bất biến, nên việc đặt `resources` bị cấm.
- Để xem danh sách đầy đủ các trường được phép, xem [tài liệu tham chiếu
  EphemeralContainer](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#ephemeralcontainer-v1-core).

Ephemeral container được tạo bằng một handler `ephemeralcontainers` đặc biệt
trong API, thay vì thêm trực tiếp vào `pod.spec`, nên không thể
thêm ephemeral container bằng `kubectl edit`.

Giống như container thông thường, bạn không thể thay đổi hoặc xóa một ephemeral container
sau khi đã thêm nó vào Pod.

{{< note title="Lưu ý" >}}
Ephemeral container không được hỗ trợ bởi [static Pod](/docs/tasks/configure-pod-container/static-pod/).
{{< /note >}}

## Các trường hợp sử dụng ephemeral container

Ephemeral container hữu ích cho việc khắc phục sự cố tương tác khi `kubectl
exec` không đủ, vì container đã bị crash hoặc image của container
không có công cụ gỡ lỗi.

Đặc biệt, [distroless image](https://github.com/GoogleContainerTools/distroless)
cho phép bạn triển khai các container image tối giản, giúp giảm bề mặt tấn công
và nguy cơ dính lỗi cũng như lỗ hổng bảo mật. Vì distroless image không có
shell hay công cụ gỡ lỗi nào, rất khó khắc phục sự cố distroless
image chỉ bằng `kubectl exec`.

Khi dùng ephemeral container, nên bật [chia sẻ process
namespace](/docs/tasks/configure-pod-container/share-process-namespace/) để
bạn có thể xem các tiến trình trong những container khác.

## Kiểm soát truy cập {#access-control}

Việc thêm ephemeral container vào một Pod đang chạy dùng subresource
`ephemeralcontainers` của Pod, thay vì ghi qua `pod.spec`.
Đây là một lựa chọn thiết kế có chủ đích. Một số admission plugin và chính sách bảo mật không nhận ra ephemeral container, và việc coi
việc tạo ephemeral container là một bề mặt API riêng cho phép quản trị viên
cluster đưa ra quyết định rõ ràng về việc ai được thêm container vào
các Pod đang chạy.

Vì lý do tương tự, subresource `pods/ephemeralcontainers` **không** được
đưa vào các
[ClusterRole dành cho người dùng](/docs/reference/access-authn-authz/rbac/#user-facing-roles) `admin` và `edit` mặc định.
Để cho phép người dùng thêm ephemeral container (ví dụ, bằng cách chạy
[`kubectl debug`](/docs/reference/kubectl/generated/kubectl_debug/)),
quản trị viên cluster phải cấp tường minh verb `patch` (và thường là `update`)
trên `pods/ephemeralcontainers`. Xem
[Gỡ lỗi Pod đang chạy: Quyền cho ephemeral container](/docs/tasks/debug/debug-application/debug-running-pod/#ephemeral-container-permissions)
để biết các cách tiếp cận được khuyến nghị.

## {{% heading "whatsnext" %}}

* Tìm hiểu cách [gỡ lỗi Pod bằng ephemeral container](/docs/tasks/debug/debug-application/debug-running-pod/#ephemeral-container).
