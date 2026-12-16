---
title: Scheduling Group
content_type: concept
weight: 90
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

Bạn có thể liên kết một `Pod` với một [PodGroup](/docs/concepts/workloads/podgroup-api/) để cho biết
`Pod` đó thuộc về một nhóm các `Pod` được lập lịch cùng nhau. Điều này cho phép scheduler
áp dụng các chính sách cấp nhóm như gang scheduling thay vì xử lý từng `Pod` một cách độc lập.

<!-- body -->

## Chỉ định một scheduling group

Khi feature gate [`GenericWorkload`](/docs/reference/command-line-tools-reference/feature-gates/#GenericWorkload)
được bật,
bạn có thể đặt trường `spec.schedulingGroup` trong manifest `Pod` của mình. Trường này thiết lập liên kết tới một đối tượng `PodGroup` cụ thể, theo tên, trong cùng namespace.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: worker-0
  namespace: some-ns
spec:
  schedulingGroup:
    podGroupName: training-worker-0
  containers:
  - name: ml-worker
    image: training:v1
```

Trường `schedulingGroup` là bất biến. Sau khi đã đặt, một `Pod` không thể được chuyển sang
`PodGroup` khác.

## Hành vi

Khi bạn đặt `spec.schedulingGroup`, scheduler tra cứu
[PodGroup](/docs/concepts/workloads/podgroup-api/) được tham chiếu và áp dụng
[chính sách lập lịch](/docs/concepts/workloads/workload-api/policies/) được định nghĩa trong đó:

* Nếu `PodGroup` dùng chính sách `basic`, mỗi `Pod` được lập lịch độc lập theo
  hành vi tiêu chuẩn của Kubernetes. Việc nhóm này được dùng như một label cấp nhóm.
* Nếu `PodGroup` dùng chính sách `gang`, `Pod` đi vào vòng đời lập lịch "tất cả hoặc không gì cả".
  Scheduler cố đặt ít nhất `minCount` `Pod` trong nhóm
  cùng lúc; không Pod nào được bind vào node trừ khi đạt mức tối thiểu đó.

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Khi feature gate [`CompositePodGroup`](/docs/reference/command-line-tools-reference/feature-gates/#CompositePodGroup)
được bật, một `PodGroup` cũng có thể chỉ định một `CompositePodGroup` cha. Trong một
workload phân cấp, việc lập lịch được điều chỉnh bởi các chính sách được định nghĩa trên toàn bộ cây nhóm (chẳng hạn
gang scheduling nhiều cấp hoặc các ràng buộc topology).

## Tham chiếu nhóm bị thiếu

Nếu một `Pod` tham chiếu tới một `PodGroup` chưa tồn tại, `Pod` đó vẫn ở trạng thái pending.
Tương tự, nếu `PodGroup` được tham chiếu chỉ định một `CompositePodGroup` cha (qua
`spec.parentCompositePodGroupName`) chưa được tạo, việc lập lịch không bắt đầu và
`Pod` vẫn pending cho tới khi toàn bộ cây phân cấp nhóm tồn tại trong cluster.

Scheduler tự động xem xét lại `Pod` khi tất cả resource `PodGroup` và
`CompositePodGroup` cần thiết đã tồn tại.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [PodGroup API](/docs/concepts/workloads/podgroup-api/) và vòng đời của nó.
* Đọc về [CompositePodGroup API](/docs/concepts/workloads/compositepodgroup-api/).
* Đọc về [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/).
* Tìm hiểu thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
