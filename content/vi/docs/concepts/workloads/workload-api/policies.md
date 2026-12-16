---
title: Chính sách lập lịch của PodGroup
content_type: concept
weight: 10
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

Mọi [PodGroup](/docs/concepts/workloads/podgroup-api/) phải khai báo một chính sách lập lịch
trong trường `spec.schedulingPolicy` của nó. Chính sách này quy định cách scheduler đối xử với
tập hợp các Pod trong nhóm.

<!-- body -->

## Các loại chính sách

Trường `schedulingPolicy` hỗ trợ hai loại chính sách: `basic` và `gang`.
Bạn phải chỉ định đúng một loại.

### Chính sách basic

Chính sách `basic` chỉ thị cho scheduler đánh giá mọi Pod theo kiểu best-effort.
Không giống chính sách `gang`, một PodGroup dùng chính sách `basic` được coi là khả thi
bất kể hiện có bao nhiêu Pod của nó có thể được lập lịch.

Lý do chính để dùng chính sách `basic` là tổ chức các Pod thành một nhóm nhằm quan sát và quản lý tốt hơn,
đồng thời vẫn đánh giá chúng cùng nhau trong một
[chu kỳ lập lịch PodGroup](/docs/concepts/scheduling-eviction/podgroup-scheduling/#podgroup-scheduling-cycle) nguyên tử duy nhất.

Chính sách này phù hợp với các nhóm không cần khởi động đồng thời nhưng về mặt logic
thuộc về nhau, hoặc để mở đường cho các ràng buộc cấp nhóm không đòi hỏi vị trí
"tất cả hoặc không gì cả".

```yaml
schedulingPolicy:
  basic: {}
```

### Chính sách gang

Chính sách `gang` áp đặt lập lịch "tất cả hoặc không gì cả". Điều này thiết yếu đối với các
workload gắn kết chặt chẽ, nơi việc khởi động một phần dẫn đến deadlock hoặc lãng phí tài nguyên.

Chính sách này có thể dùng cho [Job](/docs/concepts/workloads/controllers/job/)
hoặc bất kỳ tiến trình batch nào khác mà mọi worker phải chạy đồng thời để tiến triển.

Chính sách `gang` yêu cầu trường `minCount`, là số lượng Pod tối thiểu phải
có thể được lập lịch đồng thời để nhóm khả thi:

```yaml
schedulingPolicy:
  gang:
    # The number of Pods that must be schedulable simultaneously
    # for the group to be admitted.
    minCount: 4
```

## Đặt chính sách qua PodGroupTemplates

Khi dùng [Workload API](/docs/concepts/workloads/workload-api/), bạn định nghĩa các chính sách
lập lịch bên trong `PodGroupTemplates`. Workload controller sao chép chính sách từ
template vào từng PodGroup mà nó tạo, giúp PodGroup tự đầy đủ. Các thay đổi đối với
template của Workload chỉ ảnh hưởng đến các PodGroup được tạo mới, không ảnh hưởng đến những PodGroup hiện có.

Đối với các PodGroup độc lập (được tạo mà không có Workload), bạn đặt `spec.schedulingPolicy`
trực tiếp trên chính PodGroup.

## Chính sách trong CompositePodGroup

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Khi feature gate [`CompositePodGroup`](/docs/reference/command-line-tools-reference/feature-gates/#CompositePodGroup)
và {{< glossary_tooltip text="nhóm API" term_id="api-group" >}} `scheduling.k8s.io/v1alpha3`
được bật, `CompositePodGroupTemplates` trong một Workload và các đối tượng `CompositePodGroup` cũng
khai báo một chính sách lập lịch.

Trong khi chính sách lập lịch trong `PodGroup` điều chỉnh một tập hợp các Pod riêng lẻ, chính sách lập lịch của
`CompositePodGroup` điều chỉnh các **nhóm con** trực tiếp của nó (có thể là cả đối tượng
`CompositePodGroup` lẫn `PodGroup`).

### Các loại chính sách cho CompositePodGroup

Tương tự `PodGroups`, trường `spec.schedulingPolicy` của một `CompositePodGroup` hỗ trợ hai
loại:

- **`basic`**: Các nhóm con trong `CompositePodGroup` được đánh giá và chấp nhận một cách độc lập.
- **`gang`**: Áp đặt lập lịch "tất cả hoặc không gì cả" nhiều cấp trên các nhóm con.
  `CompositePodGroup` chỉ có thể lập lịch nếu có ít nhất `minGroupCount` nhóm con có thể được lập lịch
  đồng thời.

```yaml
schedulingPolicy:
  gang:
    # The minimum number of child groups that must be schedulable
    # simultaneously for this composite group to be admitted.
    minGroupCount: 2
```

### Đặt chính sách composite qua template

Khi dùng [Workload API](/docs/concepts/workloads/workload-api/), các chính sách lập lịch cho
`CompositePodGroups` được định nghĩa bên trong `CompositePodGroupTemplates`. Các workload controller sao chép
`schedulingPolicy` được chỉ định trong template vào từng `CompositePodGroup` được tạo tại runtime.
Không giống các `PodGroupTemplates` lá nơi `minCount` có thể được cập nhật, `minGroupCount` trong một
`CompositePodGroupTemplate` là bất biến.

## {{% heading "whatsnext" %}}

* Xem [PodGroup API](/docs/concepts/workloads/podgroup-api/) để biết các chính sách được mang theo thế nào tại runtime.
* Tìm hiểu về [Workload API](/docs/concepts/workloads/workload-api/) định nghĩa PodGroupTemplates.
* Đọc về [lập lịch PodGroup](/docs/concepts/scheduling-eviction/podgroup-scheduling/).
* Đọc về thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
* Tìm hiểu về [các scheduling building block và thư viện workloadbuilder](/docs/concepts/workloads/workload-api/workloadbuilder/) mà các controller dùng để biên dịch các chính sách này.
