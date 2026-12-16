---
title: Vòng đời PodGroup
content_type: concept
weight: 10
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

Một [PodGroup](/docs/concepts/workloads/podgroup-api/) được lập lịch như một đơn vị và được bảo vệ
khỏi việc bị xóa sớm trong khi các Pod của nó vẫn đang chạy.

<!-- body -->

## Quyền sở hữu và vòng đời

Các `PodGroup` thuộc sở hữu của workload controller đã tạo ra chúng (ví dụ, Job)
thông qua `ownerReferences` chuẩn. Khi đối tượng sở hữu bị xóa, các `PodGroup` sẽ được
tự động thu gom rác (garbage collected).

Tên `PodGroup` phải là duy nhất trong một namespace và phải là
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ.

## Thứ tự tạo

Các controller phải tạo đối tượng theo thứ tự sau:

1. `Workload` — template chính sách lập lịch.
2. `PodGroup` — instance runtime.
3. `Pods` — với `spec.schedulingGroup.podGroupName` trỏ tới `PodGroup`.

Nếu một `PodGroup` có `podGroupTemplateRef` trỏ tới một `Workload` không
tồn tại (hoặc đang bị xóa), API server sẽ từ chối yêu cầu tạo `PodGroup`.
`Workload` được tham chiếu phải tồn tại trước khi có thể tạo `PodGroup`.

Nếu một `Pod` tham chiếu tới một `PodGroup` chưa tồn tại, `Pod` đó sẽ ở trạng thái pending.
Scheduler tự động đưa `Pod` vào hàng đợi lập lịch khi `PodGroup` được tạo.

## Bảo vệ khỏi việc xóa

Một `PodGroup` không thể bị xóa hoàn toàn khi vẫn còn bất kỳ Pod nào của nó đang chạy.
Một finalizer chuyên dụng đảm bảo việc xóa bị chặn cho đến khi mọi `Pods` tham chiếu tới
`PodGroup` đã đạt phase kết thúc (`Succeeded` hoặc `Failed`).

## PodGroup do controller quản lý và do người dùng quản lý

Trong hầu hết trường hợp, các workload controller (ví dụ, Job) tạo `PodGroup` một cách tự động
(do controller quản lý). Controller xác định `podGroupName` cho từng Pod
tại thời điểm tạo, tương tự cách `DaemonSet` đặt node affinity cho từng Pod.

Nếu bạn cần kiểm soát nhiều hơn việc đặt tên và vòng đời, bạn có thể tạo trực tiếp các đối tượng `PodGroup` và tự đặt
`spec.schedulingGroup.podGroupName` trong các Pod template của mình
(do người dùng quản lý). Cách này cho bạn toàn quyền kiểm soát việc tạo và đặt tên `PodGroup`.

## Hạn chế {#limitations}

* Mọi Pod trong một `PodGroup` phải dùng cùng `.spec.schedulerName`.
  Nếu phát hiện không khớp, scheduler sẽ từ chối toàn bộ Pod trong nhóm vì không thể lập lịch.
* Mọi Pod trong một `PodGroup` phải dùng cùng `.spec.priority`.
  Nếu phát hiện không khớp, scheduler sẽ từ chối toàn bộ Pod trong nhóm vì không thể lập lịch.
* Mọi Pod trong một `PodGroup` phải dùng cùng `.spec.preemptionPolicy`.
  Nếu phát hiện không khớp, scheduler sẽ từ chối toàn bộ Pod trong nhóm vì không thể lập lịch.
* Trường `spec.schedulingGroup` của một Pod là bất biến.
  Sau khi đã đặt, một Pod không thể chuyển sang PodGroup khác.
* Số lượng `PodGroupTemplates` tối đa trong một `Workload` là 8.
* Scheduler không cập nhật thông tin trạng thái về tình trạng vận hành đang diễn ra của PodGroup
  hay các lần thử lập lịch sau đó, sau khi đã đặt Pod lần đầu. Do vậy, trạng thái PodGroup không được cập nhật
  khi các Pod hiện có bị lỗi, bị evict hoặc kết thúc, hay khi các Pod mới được quan sát thấy không lập lịch được.

## {{% heading "whatsnext" %}}

* Tìm hiểu phần tổng quan và cấu trúc của [PodGroup API](/docs/concepts/workloads/podgroup-api/).
* Tìm hiểu về [Workload API](/docs/concepts/workloads/workload-api/) cung cấp các `PodGroupTemplates`.
* Xem cách Pod tham chiếu tới PodGroup của chúng qua trường [scheduling group](/docs/concepts/workloads/pods/scheduling-group/).
* Tìm hiểu thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
* Đọc [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/) để biết chi tiết về `basic` và `gang`.
