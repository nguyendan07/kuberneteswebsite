---
title: Downward API
content_type: concept
weight: 170
description: >
  Có hai cách để đưa các trường của Pod và container vào một container đang chạy:
  biến môi trường, và các tệp được điền bởi một loại volume đặc biệt.
  Hai cách này cùng nhau được gọi là downward API.
---

<!-- overview -->

Đôi khi một container cần có thông tin về chính nó mà không bị gắn kết quá chặt
với Kubernetes. _Downward API_ cho phép container sử dụng
thông tin về chính nó hoặc về cluster mà không cần dùng client của Kubernetes
hay API server.

Một ví dụ là một ứng dụng có sẵn vốn giả định một biến
môi trường nổi tiếng cụ thể chứa một định danh duy nhất. Một khả năng là bọc
ứng dụng lại, nhưng cách đó tẻ nhạt và dễ sai sót, đồng thời đi ngược mục tiêu giảm
sự gắn kết. Một lựa chọn tốt hơn là dùng tên của Pod làm định danh, và
đưa tên Pod vào biến môi trường nổi tiếng đó.

Trong Kubernetes, có hai cách để đưa các trường của Pod và container vào một container đang chạy:

* dưới dạng [biến môi trường](/docs/tasks/inject-data-application/environment-variable-expose-pod-information/)
* dưới dạng [tệp trong volume `downwardAPI`](/docs/tasks/inject-data-application/downward-api-volume-expose-pod-information/)

Hai cách này cùng nhau được gọi là
_downward API_.

<!-- body -->

## Các trường khả dụng

Chỉ một số trường của Kubernetes API khả dụng qua downward API. Phần
này liệt kê những trường bạn có thể cung cấp.

Bạn có thể truyền thông tin từ các trường cấp Pod khả dụng bằng `fieldRef`.
Ở cấp API, `spec` của Pod luôn định nghĩa ít nhất một
[Container](/docs/reference/kubernetes-api/workload-resources/pod-v1/#Container).
Bạn có thể truyền thông tin từ các trường cấp Container khả dụng bằng
`resourceFieldRef`.

### Thông tin khả dụng qua `fieldRef` {#downwardapi-fieldRef}

Với một số trường cấp Pod, bạn có thể cung cấp chúng cho container dưới dạng
biến môi trường hoặc dùng volume `downwardAPI`. Các trường khả dụng
qua cả hai cơ chế là:

`metadata.name`
: tên của Pod

`metadata.namespace`
: {{< glossary_tooltip text="namespace" term_id="namespace" >}} của Pod

`metadata.uid`
: ID duy nhất của Pod

`metadata.annotations['<KEY>']`
: giá trị của {{< glossary_tooltip text="annotation" term_id="annotation" >}} của Pod có tên `<KEY>` (ví dụ, `metadata.annotations['myannotation']`)

`metadata.labels['<KEY>']`
: giá trị văn bản của {{< glossary_tooltip text="label" term_id="label" >}} của Pod có tên `<KEY>` (ví dụ, `metadata.labels['mylabel']`)

Thông tin sau khả dụng qua biến môi trường
**nhưng không khả dụng dưới dạng fieldRef của volume downwardAPI**:

`spec.serviceAccountName`
: tên của {{< glossary_tooltip text="service account" term_id="service-account" >}} của Pod

`spec.nodeName`
: tên của {{< glossary_tooltip term_id="node" text="node">}} nơi Pod đang thực thi

`status.hostIP`
: địa chỉ IP chính của node mà Pod được gán vào

`status.hostIPs`
: các địa chỉ IP là phiên bản dual-stack của `status.hostIP`, địa chỉ đầu tiên luôn giống `status.hostIP`.

`status.podIP`
: địa chỉ IP chính của Pod (thường là địa chỉ IPv4 của nó)

`status.podIPs`
: các địa chỉ IP là phiên bản dual-stack của `status.podIP`, địa chỉ đầu tiên luôn giống `status.podIP`

Thông tin sau khả dụng qua `fieldRef` của volume `downwardAPI`,
**nhưng không khả dụng dưới dạng biến môi trường**:

`metadata.labels`
: tất cả label của Pod, định dạng là `label-key="escaped-label-value"` với mỗi dòng một label

`metadata.annotations`
: tất cả annotation của Pod, định dạng là `annotation-key="escaped-annotation-value"` với mỗi dòng một annotation  

Bên trong volume, bạn có thể tìm thấy dữ liệu được đưa vào dưới dạng các tệp chỉ đọc ở
định dạng văn bản thuần.

### Thông tin khả dụng qua `resourceFieldRef` {#downwardapi-resourceFieldRef}

Các trường cấp container này cho phép bạn cung cấp thông tin về
[yêu cầu và giới hạn](/docs/concepts/configuration/manage-resources-containers/#requests-and-limits)
đối với các tài nguyên như CPU và bộ nhớ.

{{< note title="Lưu ý" >}}
{{< feature-state feature_gate_name="InPlacePodVerticalScaling" >}}
Tài nguyên CPU và bộ nhớ của container có thể được resize trong khi container đang chạy.
Nếu điều này xảy ra, volume downward API sẽ được cập nhật,
nhưng biến môi trường sẽ không được cập nhật trừ khi container khởi động lại.
Xem [Thay đổi tài nguyên CPU và bộ nhớ được gán cho container](/docs/tasks/configure-pod-container/resize-container-resources/)
để biết thêm chi tiết.
{{< /note >}}


`resource: limits.cpu`
: Giới hạn CPU của container

`resource: requests.cpu`
: Yêu cầu CPU của container

`resource: limits.memory`
: Giới hạn bộ nhớ của container

`resource: requests.memory`
: Yêu cầu bộ nhớ của container

`resource: limits.hugepages-*`
: Giới hạn hugepages của container

`resource: requests.hugepages-*`
: Yêu cầu hugepages của container

`resource: limits.ephemeral-storage`
: Giới hạn ephemeral-storage của container

`resource: requests.ephemeral-storage`
: Yêu cầu ephemeral-storage của container

#### Thông tin dự phòng cho giới hạn tài nguyên

Nếu giới hạn CPU và bộ nhớ không được chỉ định cho một container, và bạn dùng
downward API để thử đưa thông tin đó vào, thì
kubelet mặc định đưa vào giá trị allocatable tối đa của CPU và bộ nhớ
dựa trên phép tính [node allocatable](/docs/tasks/administer-cluster/reserve-compute-resources/#node-allocatable).

## {{% heading "whatsnext" %}}

Bạn có thể thử dùng downward API để đưa thông tin cấp container hoặc cấp Pod vào:
* dưới dạng [biến môi trường](/docs/tasks/inject-data-application/environment-variable-expose-pod-information/)
* dưới dạng [tệp trong volume `downwardAPI`](/docs/tasks/inject-data-application/downward-api-volume-expose-pod-information/)
