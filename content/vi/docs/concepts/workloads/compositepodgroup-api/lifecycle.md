---
title: Vòng đời CompositePodGroup
content_type: concept
weight: 10
---

<!-- overview -->
{{< feature-state feature_gate_name="CompositePodGroup" >}}

Một [CompositePodGroup](/docs/concepts/workloads/compositepodgroup-api/) đại diện cho một nút không phải lá
trong cây phân cấp `PodGroup` nhiều cấp. Khác với các tài nguyên `PodGroup`, các tài nguyên `CompositePodGroup`
không trực tiếp chứa Pod. Thay vào đó, chúng duy trì một cây phân cấp các đối tượng `CompositePodGroup` và
`PodGroup` con cháu, đồng thời mang các chính sách lập lịch áp dụng cho các nhóm con của chúng.

<!-- body -->

## Quyền sở hữu và garbage collection

Một đối tượng `CompositePodGroup`, cùng với các tài nguyên `CompositePodGroup` và `PodGroup`
con cháu của nó, thuộc sở hữu của workload controller đã tạo ra nó thông qua `ownerReferences` của Kubernetes.
Khi đối tượng workload sở hữu bị xóa, cascading garbage collection sẽ tự động xóa
cây group liên quan.

Tên `CompositePodGroup` phải là duy nhất trong một namespace và phải là
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ.

## Thứ tự tạo

Để đảm bảo phân giải cây phân cấp và lập lịch đúng, các workload controller tạo tài nguyên theo
thứ tự từ trên xuống:

1. **`Workload`**: Định nghĩa các template tĩnh (`CompositePodGroupTemplates` và `PodGroupTemplates`).
2. **`CompositePodGroup` gốc**: Được tạo với `spec.workloadRef` trỏ tới template gốc trong
   `Workload`.
3. **Các `CompositePodGroups` và `PodGroups` con cháu**: Được tạo từ trên xuống. Mỗi nhóm con chỉ định
   nhóm cha của nó bằng `spec.parentCompositePodGroupName` và template của nó bằng `spec.workloadRef`.
4. **`Pods`**: Được tạo với `spec.schedulingGroup.podGroupName` trỏ tới `PodGroup` lá của chúng.

Nếu một group tham chiếu tới `CompositePodGroup` cha không tồn tại, hoặc nếu một Pod tham chiếu tới
một `PodGroup` chưa được tạo, scheduler sẽ tạm hoãn việc lập lịch cho đến khi mọi tài nguyên cha
trong cây phân cấp đều tồn tại.

## Hạn chế và quy tắc xác thực

- **Tên scheduler nhất quán**: Mọi Pod trong toàn bộ cây phân cấp `CompositePodGroup` phải dùng
  cùng `spec.schedulerName`. Nếu phát hiện không khớp, scheduler sẽ từ chối cây phân cấp vì
  không thể lập lịch.
- **Priority nhất quán**: Mọi Pod trong toàn bộ cây phân cấp `CompositePodGroup` phải chỉ định
  cùng giá trị `spec.priority`, và giá trị này phải bằng priority do group gốc chỉ định. Nếu
  phát hiện không khớp, scheduler sẽ từ chối cây phân cấp vì không thể lập lịch.
- **Preemption policy nhất quán**: Mọi Pod trong toàn bộ cây phân cấp `CompositePodGroup` phải dùng
  cùng `spec.preemptionPolicy`. Ngoài ra, khi feature gate
  [PodGroupPreemptionPolicy](/docs/reference/command-line-tools-reference/feature-gates/#PodGroupPreemptionPolicy/)
  được bật, preemption policy của group gốc phải bằng preemption policy do các Pod chỉ định.
  Nếu phát hiện không khớp, scheduler sẽ từ chối cây phân cấp vì không thể lập lịch.
- **Độ sâu lồng nhau tối đa**: Cây phân cấp group-template hỗ trợ độ sâu tối đa 4 cấp.
- **Giới hạn số mục trong danh sách**: Số lượng `CompositePodGroupTemplates` và
  `PodGroupTemplates` con tối đa ở mỗi cấp của một `Workload` là 8.
- **Số group gang bất biến**: Trường `spec.schedulingPolicy.gang.minGroupCount` của một
  `CompositePodGroup` là bất biến sau khi tạo.
- **Tham chiếu phân cấp bất biến**: `spec.parentCompositePodGroupName` trên các group và
  `spec.schedulingGroup` trên các Pod là bất biến sau khi đã đặt.

## {{% heading "whatsnext" %}}

* Đọc phần tổng quan [CompositePodGroup API](/docs/concepts/workloads/compositepodgroup-api/).
* Tìm hiểu về [Workload API](/docs/concepts/workloads/workload-api/) và các định nghĩa template.
* Xem cách các group lá được cấu trúc trong [PodGroup API](/docs/concepts/workloads/podgroup-api/).
* Đọc về [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/).
* Tìm hiểu về [workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).
