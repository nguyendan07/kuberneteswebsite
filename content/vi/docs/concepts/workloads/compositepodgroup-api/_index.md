---
title: CompositePodGroup API
weight: 100
no_list: true
---

<!-- overview -->
{{< feature-state feature_gate_name="CompositePodGroup" >}}

`CompositePodGroup` là một đối tượng runtime đại diện cho một nút không phải lá trong cây phân cấp
workload nhiều cấp. Trong khi [Workload API](/docs/concepts/workloads/workload-api/) định nghĩa các
template chính sách lập lịch tĩnh, các đối tượng `CompositePodGroup` và `PodGroup` là phần runtime tương ứng,
mang các chính sách và tham chiếu phân cấp cho một instance workload cụ thể.

<!-- body -->

## CompositePodGroup là gì? {#what-is-a-compositepodgroup}

Tài nguyên `CompositePodGroup` API thuộc
{{< glossary_tooltip text="API group" term_id="api-group" >}} `scheduling.k8s.io/v1alpha3`. Cluster của bạn phải bật API
group đó, cùng với
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `CompositePodGroup`,
trước khi bạn có thể dùng API này.

`CompositePodGroup` đại diện cho một nhóm các nhóm con (có thể là các đối tượng `CompositePodGroup` hoặc
`PodGroup`). Nó mang các chính sách lập lịch, disruption mode, cấu hình priority
và các ràng buộc topology tùy chọn áp dụng chung cho toàn bộ các nhóm con của nó.

## Cấu trúc API

Một `CompositePodGroup` gồm một `spec` định nghĩa hành vi lập lịch mong muốn
cho các nhóm con của nó, và một subresource `status`.

### Chính sách lập lịch

Mỗi `CompositePodGroup` mang một [chính sách lập lịch](/docs/concepts/workloads/workload-api/policies/)
(`basic` hoặc `gang`) trong `spec.schedulingPolicy`. Khi một workload controller tạo một
`CompositePodGroup`, chính sách này được sao chép từ `CompositePodGroupTemplate` của `Workload`
tại thời điểm tạo.

Với chính sách `gang` trên một `CompositePodGroup`, trường `minGroupCount` chỉ định
số lượng nhóm con tối thiểu phải có thể được lập lịch đồng thời:

```yaml
spec:
  schedulingPolicy:
    gang:
      minGroupCount: 2
```

### Tham chiếu parent group

Các tài nguyên `CompositePodGroup` không phải gốc chỉ định parent group của chúng bằng
`spec.parentCompositePodGroupName`. Các đối tượng `CompositePodGroup` gốc để trống trường này.

```yaml
spec:
  parentCompositePodGroupName: root-group-0
```

### Tham chiếu Workload

Trường `spec.workloadRef` liên kết `CompositePodGroup` trở lại
`CompositePodGroupTemplate` trong đối tượng `Workload` mà nó được tạo ra từ đó.

```yaml
spec:
  workloadRef:
    workloadName: hierarchical-workload
    templateName: replica-group
```

### Trạng thái

Schema API `CompositePodGroup` có một subresource `status`. Trong bản alpha,
trường `status` có trong kiểu API, nhưng `kube-scheduler` không cập nhật hay
điền các status condition cho các đối tượng `CompositePodGroup`. Việc theo dõi trạng thái cho các composite
group sẽ được triển khai ở các bản phát hành sau.

## Tạo một CompositePodGroup

Các workload controller tự động tạo các đối tượng `CompositePodGroup` từ các template của
`Workload` tại runtime.

Manifest sau tạo một `CompositePodGroup` gốc với chính sách gang scheduling
yêu cầu ít nhất 2 nhóm con có thể được lập lịch đồng thời:

```yaml
apiVersion: scheduling.k8s.io/v1alpha3
kind: CompositePodGroup
metadata:
  name: root-group-0
  namespace: default
spec:
  workloadRef:
    workloadName: hierarchical-workload
    templateName: root
  schedulingPolicy:
    gang:
      minGroupCount: 2
```

Bạn có thể kiểm tra các tài nguyên `CompositePodGroup` trong cluster của mình:

```shell
kubectl get compositepodgroups
```

Để xem chi tiết của một composite group cụ thể:

```shell
kubectl describe compositepodgroup root-group-0
```

## Các thành phần phối hợp với nhau như thế nào

Mối quan hệ giữa controller, Workload, CompositePodGroup, PodGroup và
Pod theo mô hình sau:

1. Workload controller tạo một `Workload` định nghĩa một cây gồm các
   `CompositePodGroupTemplates` và các `PodGroupTemplates` lá.
2. Với mỗi instance runtime, controller tạo một `CompositePodGroup` gốc,
   các đối tượng `CompositePodGroup` con cháu và các đối tượng `PodGroup` lá theo hướng từ trên xuống.
3. Controller tạo các `Pods` tham chiếu tới `PodGroup` lá của chúng thông qua
   `spec.schedulingGroup.podGroupName`.

Ví dụ sau minh họa một cây manifest hoàn chỉnh cho workload hai cấp:

```yaml
apiVersion: scheduling.k8s.io/v1alpha3
kind: Workload
metadata:
  name: hierarchical-workload
  namespace: default
spec:
  compositePodGroupTemplates:
  - name: root
    schedulingPolicy:
      gang:
        minGroupCount: 2
    podGroupTemplates:
    - name: workers-a
      schedulingPolicy:
        gang:
          minCount: 4
    - name: workers-b
      schedulingPolicy:
        gang:
          minCount: 4
---
apiVersion: scheduling.k8s.io/v1alpha3
kind: CompositePodGroup
metadata:
  name: root-group-0
  namespace: default
spec:
  workloadRef:
    workloadName: hierarchical-workload
    templateName: root
  schedulingPolicy:
    gang:
      minGroupCount: 2
---
apiVersion: scheduling.k8s.io/v1alpha3
kind: PodGroup
metadata:
  name: workers-a-0
  namespace: default
spec:
  parentCompositePodGroupName: root-group-0
  workloadRef:
    workloadName: hierarchical-workload
    templateName: workers-a
  schedulingPolicy:
    gang:
      minCount: 4
---
apiVersion: scheduling.k8s.io/v1alpha3
kind: PodGroup
metadata:
  name: workers-b-0
  namespace: default
spec:
  parentCompositePodGroupName: root-group-0
  workloadRef:
    workloadName: hierarchical-workload
    templateName: workers-b
  schedulingPolicy:
    gang:
      minCount: 4
---
apiVersion: v1
kind: Pod
metadata:
  name: worker-a-0
  namespace: default
spec:
  schedulingGroup:
    podGroupName: workers-a-0
  containers:
  - name: worker
    image: registry.k8s.io/pause:3.9
```

`Workload` đóng vai trò là template chính sách tồn tại lâu dài, còn các tài nguyên `CompositePodGroup` và
`PodGroup` xử lý trạng thái lập lịch runtime của từng instance.

## {{% heading "whatsnext" %}}

* Đọc về [vòng đời CompositePodGroup](/docs/concepts/workloads/compositepodgroup-api/lifecycle/).
* Tìm hiểu về [Workload API](/docs/concepts/workloads/workload-api/) và các định nghĩa template.
* Xem cách các group lá được cấu trúc trong [PodGroup API](/docs/concepts/workloads/podgroup-api/).
* Đọc về [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/).
* Tìm hiểu về [workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).
