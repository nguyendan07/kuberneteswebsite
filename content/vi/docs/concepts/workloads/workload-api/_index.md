---
title: "Workload API"
weight: 80
simple_list: true
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

Tài nguyên API `Workload` định nghĩa các yêu cầu lập lịch và cấu trúc của một ứng dụng nhiều Pod.
Trong khi các workload controller như [Job](/docs/concepts/workloads/controllers/job/)
quản lý trạng thái runtime của ứng dụng, `Workload` chỉ định cách các nhóm `Pod`
cần được lập lịch. Job controller là controller tích hợp sẵn duy nhất tạo các đối tượng
[PodGroup](/docs/concepts/workloads/podgroup-api/) từ `PodGroupTemplates` của `Workload`
tại runtime.

<!-- body -->

## Workload là gì?

Tài nguyên API Workload thuộc
{{< glossary_tooltip text="nhóm API" term_id="api-group" >}} `scheduling.k8s.io/v1beta1`
và cluster của bạn phải bật nhóm API đó, cũng như
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `GenericWorkload`,
trước khi bạn có thể sử dụng API này.

`Workload` là một template chính sách tĩnh, tồn tại lâu dài. Nó định nghĩa những chính sách lập lịch
nào sẽ được áp dụng cho các nhóm Pod, nhưng bản thân không theo dõi trạng thái runtime.
Trạng thái lập lịch tại runtime được duy trì bởi các đối tượng [PodGroup](/docs/concepts/workloads/podgroup-api/),
do các controller tạo ra từ `PodGroupTemplates` của `Workload`.

## Cấu trúc API

Một `Workload` gồm hai trường: danh sách `PodGroupTemplates` và một tham chiếu controller tùy chọn.
Toàn bộ spec của `Workload` là bất biến sau khi tạo: bạn không thể sửa các
template hiện có, thêm template mới, hay xóa template khỏi `podGroupTemplates`.

### PodGroupTemplates

Danh sách `spec.podGroupTemplates` định nghĩa các thành phần riêng biệt của workload của bạn.
Ví dụ, một job machine learning có thể có một template `driver` và một template `worker`.

Mỗi mục trong `podGroupTemplates` phải có:
1. Một `name` duy nhất, được dùng để tham chiếu template trong `spec.podGroupTemplateRef` của `PodGroup`.
2. Một [chính sách lập lịch](/docs/concepts/workloads/workload-api/policies/) (`basic` hoặc `gang`).

Mỗi mục cũng có thể có các trường
[priority và disruption mode](/docs/concepts/workloads/workload-api/disruption-and-priority/).

{{< note >}}
Trong v1.36, các trường [priority và disruption mode](/docs/concepts/workloads/workload-api/disruption-and-priority/)
được bật bởi feature gate
[`WorkloadAwarePreemption`](/docs/reference/command-line-tools-reference/feature-gates/#WorkloadAwarePreemption).
Gate này đã được gộp vào
[`GenericWorkload`](/docs/reference/command-line-tools-reference/feature-gates/#GenericWorkload) trong v1.37.
{{< /note >}}

Số lượng PodGroupTemplates tối đa trong một Workload là 8.

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: Workload
metadata:
  name: training-job-workload
  namespace: some-ns
spec:
  controllerRef:
    apiGroup: batch
    kind: Job
    name: training-job
  podGroupTemplates:
  - name: workers
    schedulingPolicy:
      gang:
        # The gang is schedulable only if 4 pods can run at once
        minCount: 4
    priorityClassName: high-priority
    disruptionMode:
      all: {}
```

Khi một workload controller tạo `PodGroup` từ một trong các template này, nó sao chép
`schedulingPolicy` vào spec riêng của `PodGroup`. Các thay đổi đối với `Workload` chỉ ảnh hưởng đến
các `PodGroup` được tạo mới, không ảnh hưởng đến những `PodGroup` hiện có.

### Tham chiếu tới đối tượng điều khiển workload

Trường `controllerRef` liên kết Workload trở lại với đối tượng cấp cao cụ thể định nghĩa ứng dụng,
chẳng hạn một [Job](/docs/concepts/workloads/controllers/job/) hoặc một CRD tùy chỉnh. Điều này hữu ích cho khả năng quan sát và công cụ.
Dữ liệu này không được dùng để lập lịch hay quản lý Workload.

### CompositePodGroupTemplates

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Khi feature gate [`CompositePodGroup`](/docs/reference/command-line-tools-reference/feature-gates/#CompositePodGroup)
và {{< glossary_tooltip text="nhóm API" term_id="api-group" >}} `scheduling.k8s.io/v1alpha3`
được bật, bạn có thể dùng `CompositePodGroupTemplates` để định nghĩa các yêu cầu lập lịch phân cấp, nhiều cấp
trong một `Workload`. Các yêu cầu này có thể bao gồm việc áp đặt các ràng buộc topology lồng nhau
trên nhiều lớp hạ tầng cluster (lập lịch nhận biết topology nhiều cấp),
lập lịch "tất cả hoặc không gì cả" trên các nhóm con (gang scheduling nhiều cấp), hoặc các chính sách
disruption cấp nhóm.

`CompositePodGroupTemplates` có thể được định nghĩa bằng trường `spec.compositePodGroupTemplates` trong
API `Workload`. Tại runtime, các workload controller tạo các đối tượng [CompositePodGroup](/docs/concepts/workloads/compositepodgroup-api/)
và [PodGroup](/docs/concepts/workloads/podgroup-api/) từ các template này để duy trì trạng thái
lập lịch runtime của cây phân cấp. Trong khi các đối tượng `PodGroup` quản lý các nhóm Pod ở lá,
các đối tượng `CompositePodGroup` đại diện cho các nhóm không phải lá, áp dụng các chính sách lập lịch trên các nhóm con.

{{< note >}}
Trong một đặc tả `Workload`, các trường `spec.compositePodGroupTemplates` và `spec.podGroupTemplates`
tạo thành một union: một `Workload` phải định nghĩa `spec.podGroupTemplates` (cho các
workload phẳng) hoặc `spec.compositePodGroupTemplates` (cho các workload phân cấp), nhưng không thể
chỉ định cả hai.
{{< /note >}}

#### Cấu trúc và ràng buộc

Trường `spec.compositePodGroupTemplates` định nghĩa các template không phải lá trong một cây phân cấp
group-template. Mỗi mục đại diện cho một template của `CompositePodGroup` và có thể chứa:

- **Template con**: các `CompositePodGroupTemplates` lồng nhau (cho các nhóm trung gian
  không phải lá) hoặc `PodGroupTemplates` (cho các nhóm lá chứa Pod).
- **Chính sách lập lịch**: chỉ định cách các nhóm con trong composite group này được
  lập lịch:
  - `basic`: các nhóm con được chấp nhận và lập lịch một cách độc lập.
  - `gang`: áp đặt lập lịch "tất cả hoặc không gì cả" nhiều cấp trên các nhóm con.
    Yêu cầu `minGroupCount`, là số lượng tối thiểu các nhóm con
    phải có thể lập lịch đồng thời để composite group khả thi.
- **Ràng buộc lập lịch**: các
  [ràng buộc topology](/docs/concepts/workloads/workload-api/topology-aware-scheduling/)
  tùy chọn cho lập lịch nhận biết topology nhiều cấp.
- **Priority, preemption policy và disruption mode**: các trường tùy chọn `priorityClassName`,
  `disruptionMode` (`Single` hoặc `All`) và `preemptionPolicy` cho
  [workload-aware preemption](/docs/concepts/workloads/workload-api/disruption-and-priority/).

Để đảm bảo cluster ổn định và control plane hoạt động hiệu quả, cây phân cấp group-template
áp đặt các giới hạn sau:

- **Độ sâu lồng tối đa**: cây phân cấp group-template hỗ trợ độ sâu tối đa
  4 tầng.
- **Giới hạn danh sách**: mọi danh sách `compositePodGroupTemplates` và `podGroupTemplates` đều bị
  giới hạn nghiêm ngặt tối đa 8 mục.

{{< note >}}
Hiện tại, bạn không thể thêm mới hoặc xóa các `CompositePodGroupTemplates` hiện có. Bạn chỉ có thể thay đổi
giá trị `minCount` trong chính sách gang scheduling được định nghĩa ở các `PodGroupTemplates` lá.
{{< /note >}}

#### Ví dụ

Ví dụ sau định nghĩa một `Workload` phân cấp với một template `CompositePodGroup`
áp đặt gang scheduling trên hai template `PodGroup` con (`minGroupCount: 2`),
mỗi template chỉ định chính sách gang scheduling riêng của nó:

```yaml
apiVersion: scheduling.k8s.io/v1alpha3
kind: Workload
metadata:
  name: gang-of-gangs-workload
  namespace: default
spec:
  compositePodGroupTemplates:
  - name: root
    schedulingPolicy:
      gang:
        # Requires both child PodGroups to be schedulable together
        minGroupCount: 2
    podGroupTemplates:
    - name: workers-a
      schedulingPolicy:
        gang:
          # Requires 4 Pods in this group to be schedulable
          minCount: 4
    - name: workers-b
      schedulingPolicy:
        gang:
          # Requires 4 Pods in this group to be schedulable
          minCount: 4
```

## Gang scheduling với Job

{{< feature-state feature_gate_name="WorkloadWithJob" >}}

Khi feature gate
[`WorkloadWithJob`](/docs/reference/command-line-tools-reference/feature-gates/)
được bật, controller của
[Job](/docs/concepts/workloads/controllers/job/) biên dịch cấu hình
`.spec.scheduling` của Job thành các đối tượng `Workload` và `PodGroup` trước khi nó
tạo bất kỳ Pod nào. Bạn chọn dùng gang scheduling bằng cách đặt
`.spec.scheduling.schedulingPolicy.gang` trên Job; nếu bỏ qua `gang.minCount`
thì nó mặc định bằng `.spec.parallelism` của Job, nên tất cả Pod phải có thể được lập lịch cùng nhau
trước khi bất kỳ Pod nào trong số đó được bind vào node.

Khi bỏ qua `.spec.scheduling`, Job mặc định dùng chính sách `basic`, giữ nguyên
cách lập lịch từng Pod một tiêu chuẩn. Dù theo cách nào, Job controller cũng tạo
`Workload` và `PodGroup` cho bạn, nên bạn không cần tự tạo chúng.
Các workload controller khác (chẳng hạn JobSet) có thể quản lý các đối tượng `Workload` và
`PodGroup` của riêng chúng một cách độc lập.

Để xem đầy đủ các trường lập lịch và ví dụ, hãy xem
[Tích hợp với Workload API](/docs/concepts/workloads/controllers/job/#integrate-with-workload-apis).

## {{% heading "whatsnext" %}}

* Tìm hiểu về [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/).
* Xem cách PodGroup được tạo từ Workload trong phần tổng quan [PodGroup API](/docs/concepts/workloads/podgroup-api/).
* Đọc về cách Pod tham chiếu PodGroup của nó qua trường [scheduling group](/docs/concepts/workloads/pods/scheduling-group/).
* Tìm hiểu về [lập lịch workload nhận biết topology](/docs/concepts/workloads/workload-api/topology-aware-scheduling/).
* Tìm hiểu thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
