---
title: "PodGroup API"
weight: 90
no_list: true
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

PodGroup là một đối tượng runtime đại diện cho một nhóm Pod được lập lịch cùng nhau như một đơn vị duy nhất.
Trong khi [Workload API](/docs/concepts/workloads/workload-api/) định nghĩa các template chính sách
lập lịch, PodGroup là phần runtime tương ứng, mang cả chính sách lẫn trạng thái lập lịch
của một instance cụ thể của nhóm đó.

<!-- body -->

## PodGroup là gì? {#what-is-a-podgroup}

Tài nguyên PodGroup API thuộc
{{< glossary_tooltip text="API group" term_id="api-group" >}} `scheduling.k8s.io/v1beta1`
và cluster của bạn phải bật API group đó, cùng với
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `GenericWorkload`,
trước khi bạn có thể dùng API này.

PodGroup là một đơn vị lập lịch độc lập. Nó định nghĩa nhóm Pod cần được lập lịch cùng nhau, mang
chính sách lập lịch chi phối việc đặt Pod, và ghi lại trạng thái runtime của
quyết định lập lịch đó.

## Cấu trúc API

PodGroup gồm một `spec` định nghĩa hành vi lập lịch mong muốn và
một `status` phản ánh trạng thái lập lịch hiện tại.

### Chính sách lập lịch

Mỗi PodGroup mang một [chính sách lập lịch](/docs/concepts/workloads/workload-api/policies/)
(`basic` hoặc `gang`) trong `spec.schedulingPolicy`. Khi một workload controller tạo
PodGroup, chính sách này được sao chép từ PodGroupTemplate của Workload tại thời điểm tạo.
Với PodGroup độc lập, bạn đặt chính sách trực tiếp.

```yaml
spec:
  schedulingPolicy:
    gang:
      minCount: 4
```

### Tham chiếu template

Trường tùy chọn `spec.podGroupTemplateRef` liên kết PodGroup trở lại PodGroupTemplate
trong Workload mà nó được tạo ra từ đó. Điều này hữu ích cho khả năng quan sát và công cụ.

```yaml
spec:
  podGroupTemplateRef:
    workload:
      workloadName: training-policy
      podGroupTemplateName: worker
```

### Priority và disruption mode

Mỗi PodGroup cũng có thể định nghĩa `spec.priority`, `spec.preemptionPolicy` và
`spec.disruptionMode` riêng. Priority và preemption policy được đặt thông qua trường
`spec.priorityClassName`, trỏ tới một tài nguyên `PriorityClass`.
Xem
[Disruption và Priority của Pod Group](/docs/concepts/workloads/workload-api/disruption-and-priority/)
để biết mô tả chi tiết về các trường này.

Khi một workload controller tạo PodGroup, các trường này được sao chép từ
PodGroupTemplate của Workload tại thời điểm tạo. Với PodGroup độc lập,
bạn đặt các trường trực tiếp.

```yaml
spec:
  disruptionMode:
    all: {}
  priorityClassName: high-priority
```

### Yêu cầu device DRA cho một PodGroup

{{< feature-state feature_gate_name="DRAWorkloadResourceClaims" >}}

Các {{< glossary_tooltip text="device" term_id="device" >}} có sẵn thông qua
{{< glossary_tooltip text="Dynamic Resource Allocation (DRA)" term_id="dra" >}}
có thể được PodGroup yêu cầu thông qua trường `spec.resourceClaims`:

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: training-group
  namespace: some-ns
spec:
  ...
  resourceClaims:
  - name: pg-claim
    resourceClaimName: my-pg-claim
  - name: pg-claim-template
    resourceClaimTemplateName: my-pg-template
```

Các {{< glossary_tooltip text="ResourceClaim" term_id="resourceclaim" >}}
gắn với PodGroup có thể được chia sẻ cho mọi Pod thuộc nhóm. Chỉ cần một tham chiếu tới PodGroup
trong `status.reservedFor` của ResourceClaim thay vì từng Pod riêng lẻ, số lượng Pod bất kỳ trong cùng một PodGroup đều có thể
chia sẻ một ResourceClaim. ResourceClaim cũng có thể được tạo từ
{{< glossary_tooltip text="ResourceClaimTemplate" term_id="resourceclaimtemplate" >}}
cho từng PodGroup, cho phép các Pod trong mỗi PodGroup chia sẻ các device được cấp phát cho
từng ResourceClaim được tạo ra.

Để biết thêm chi tiết và một ví dụ đầy đủ hơn, xem
[tài liệu DRA](/docs/concepts/resource-management/dynamic-resource-allocation/dra-api/#workload-resource-claims).

### Trạng thái {#status}

Scheduler cập nhật `status.conditions` để báo cáo nhóm đã được lập lịch
thành công hay chưa. Condition chính là `PodGroupInitiallyScheduled`, có giá trị `True`
khi mọi Pod cần thiết đã được đặt và `False` khi lập lịch thất bại.

{{< note >}}
Condition `PodGroupInitiallyScheduled` chỉ phản ánh quyết định lập lịch ban đầu.
Scheduler không cập nhật nó nếu sau đó các Pod bị lỗi hoặc bị evict. Xem
[Hạn chế](/docs/concepts/workloads/podgroup-api/lifecycle/#limitations)
để biết chi tiết.
{{< /note >}}

Xem trang [vòng đời PodGroup](/docs/concepts/workloads/podgroup-api/lifecycle/#podgroup-status)
để biết danh sách đầy đủ các condition và lý do.

## Tạo một PodGroup

Tài nguyên PodGroup API thuộc
{{< glossary_tooltip text="API group" term_id="api-group" >}} `scheduling.k8s.io/v1beta1`.
(và cluster của bạn phải bật API group đó, cùng với
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `GenericWorkload`,
trước khi bạn có thể dùng API này).

Manifest sau tạo một PodGroup với chính sách gang scheduling yêu cầu
ít nhất 4 Pod có thể được lập lịch đồng thời:

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: training-worker-0
  namespace: default
spec:
  schedulingPolicy:
    gang:
      minCount: 4
```

Bạn có thể kiểm tra các PodGroup trong cluster của mình:

```shell
kubectl get podgroups
```

Để xem đầy đủ trạng thái, bao gồm các condition lập lịch:

```shell
kubectl describe podgroup training-worker-0
```

## Các thành phần phối hợp với nhau như thế nào

Mối quan hệ giữa controller, Workload, PodGroup và Pod theo mô hình sau:

1. Workload controller tạo một Workload định nghĩa các PodGroupTemplate cùng chính sách lập lịch.
2. Với mỗi instance runtime, controller tạo một PodGroup từ một trong các PodGroupTemplate của Workload.
3. Controller tạo các Pod tham chiếu tới PodGroup
   thông qua trường `spec.schedulingGroup.podGroupName`.

Controller [Job](/docs/concepts/workloads/controllers/job/) hiện là workload controller
tích hợp sẵn duy nhất tuân theo mô hình này.
Các controller tùy chỉnh có thể triển khai cùng luồng này cho các loại workload của riêng chúng.

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: Workload
metadata:
  name: training-policy
spec:
  podGroupTemplates:
  - name: worker
    schedulingPolicy:
      gang:
        minCount: 4
---
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: training-worker-0
spec:
  podGroupTemplateRef:
    workload:
      workloadName: training-policy
      podGroupTemplateName: worker
  schedulingPolicy:
    gang:
      minCount: 4
---
apiVersion: v1
kind: Pod
metadata:
  name: worker-0
spec:
  schedulingGroup:
    podGroupName: training-worker-0
  containers:
  - name: ml-worker
    image: training:v1
```

Workload đóng vai trò là định nghĩa chính sách tồn tại lâu dài, còn PodGroup xử lý
trạng thái runtime tạm thời của từng instance. Sự tách biệt này có nghĩa là các cập nhật trạng thái của
từng PodGroup không tranh chấp trên đối tượng Workload dùng chung.

## Parent group

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Khi feature gate [`CompositePodGroup`](/docs/reference/command-line-tools-reference/feature-gates/#CompositePodGroup)
được bật, một `PodGroup` có thể đóng vai trò là nút lá trong một cây phân cấp group nhiều cấp
gồm các `PodGroup` và `CompositePodGroup`. Một `PodGroup` có thể chỉ định parent group của nó bằng trường
`spec.parentCompositePodGroupName`. Việc tổ chức một workload thành cây phân cấp các group có thể
được dùng để diễn đạt các yêu cầu gang scheduling nhiều cấp, các ràng buộc topology nhiều cấp và
disruption fate-sharing giữa các phần của workload.

Để biết thêm chi tiết về cấu trúc group phân cấp và gang scheduling nhiều cấp, xem phần tổng quan
[CompositePodGroup API](/docs/concepts/workloads/compositepodgroup-api/).

{{< note >}}
Một `PodGroup` chỉ định `spec.parentCompositePodGroupName` cũng phải chỉ định `spec.workloadRef`,
liên kết `PodGroup` trở lại template của nó trong `Workload`. Các đối tượng `PodGroup` độc lập
(được tạo mà không có `spec.workloadRef`) không được phép chỉ định `CompositePodGroup` cha.
{{< /note >}}

## {{% heading "whatsnext" %}}

* Tìm hiểu chi tiết về [vòng đời PodGroup](/docs/concepts/workloads/podgroup-api/lifecycle/).
* Đọc về [Workload API](/docs/concepts/workloads/workload-api/) cung cấp các PodGroupTemplate.
* Xem cách Pod tham chiếu tới PodGroup của chúng qua trường [scheduling group](/docs/concepts/workloads/pods/scheduling-group/).
* Tìm hiểu thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
