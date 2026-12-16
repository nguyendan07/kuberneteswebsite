---
title: Tự động dọn dẹp các Job đã kết thúc
content_type: concept
weight: 70
description: >-
  Cơ chế time-to-live để dọn dẹp các Job cũ đã chạy xong.
---

<!-- overview -->

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

Khi Job của bạn đã kết thúc, nên giữ Job đó trong API (và không xóa ngay)
để bạn có thể biết Job thành công hay thất bại.

{{<glossary_tooltip text="controller" term_id="controller">}} TTL-after-finished của Kubernetes cung cấp
cơ chế TTL (time to live) để giới hạn vòng đời của các đối tượng Job
đã chạy xong.

<!-- body -->

## Dọn dẹp các Job đã kết thúc {#cleanup-for-finished-jobs}

Controller TTL-after-finished chỉ hỗ trợ Job. Bạn có thể dùng cơ chế này để tự động dọn
dẹp các Job đã kết thúc (hoặc `Complete` hoặc `Failed`) bằng cách chỉ định trường
`.spec.ttlSecondsAfterFinished` của Job, như trong
[ví dụ](/docs/concepts/workloads/controllers/job/#clean-up-finished-jobs-automatically) này.

Controller TTL-after-finished giả định rằng một Job đủ điều kiện để dọn dẹp
sau TTL giây kể từ khi Job kết thúc. Bộ đếm thời gian bắt đầu khi
status condition của Job thay đổi để cho thấy Job đã `Complete` hoặc `Failed`; khi TTL
hết hạn, Job đó đủ điều kiện để bị xóa
[theo dây chuyền (cascading)](/docs/concepts/architecture/garbage-collection/#cascading-deletion). Khi
controller TTL-after-finished dọn dẹp một Job, nó sẽ xóa theo kiểu cascading, nghĩa là nó sẽ xóa
cả các đối tượng phụ thuộc của Job cùng với Job.

Kubernetes tuân thủ các đảm bảo về vòng đời đối tượng trên Job, chẳng hạn chờ
[finalizer](/docs/concepts/overview/working-with-objects/finalizers/).

Bạn có thể đặt TTL giây bất kỳ lúc nào. Dưới đây là một số ví dụ về cách đặt
trường `.spec.ttlSecondsAfterFinished` của Job:

* Chỉ định trường này trong manifest của Job, để Job có thể được dọn dẹp
  tự động một thời gian sau khi kết thúc.
* Đặt thủ công trường này cho các Job hiện có đã kết thúc, để chúng đủ điều kiện
  được dọn dẹp.
* Dùng một
  [mutating admission webhook](/docs/reference/access-authn-authz/admission-controllers/#mutatingadmissionwebhook)
  để đặt trường này một cách động tại thời điểm tạo Job. Quản trị viên cluster có thể
  dùng cách này để áp dụng chính sách TTL cho các Job đã kết thúc.
* Dùng một
  [mutating admission webhook](/docs/reference/access-authn-authz/admission-controllers/#mutatingadmissionwebhook)
  để đặt trường này một cách động sau khi Job đã kết thúc, và chọn
  các giá trị TTL khác nhau dựa trên trạng thái, label của Job. Trong trường hợp này, webhook cần
  phát hiện các thay đổi đối với `.status` của Job và chỉ đặt TTL khi Job
  được đánh dấu là đã hoàn thành.
* Tự viết controller để quản lý TTL dọn dẹp cho các Job khớp với một
  {{< glossary_tooltip term_id="selector" text="selector" >}} cụ thể.

## Lưu ý {#caveats}

### Cập nhật TTL cho các Job đã kết thúc {#updating-ttl-for-finished-jobs}

Bạn có thể sửa khoảng TTL, ví dụ trường `.spec.ttlSecondsAfterFinished` của Job,
sau khi Job được tạo hoặc đã kết thúc. Nếu bạn kéo dài khoảng TTL sau khi
khoảng `ttlSecondsAfterFinished` hiện có đã hết hạn, Kubernetes không đảm bảo
sẽ giữ lại Job đó, ngay cả khi bản cập nhật kéo dài TTL trả về một phản hồi API
thành công.

### Lệch đồng hồ {#time-skew}

Vì controller TTL-after-finished dùng các dấu thời gian lưu trong các Job của Kubernetes để
xác định TTL đã hết hạn hay chưa, tính năng này nhạy với độ lệch
thời gian (time skew) trong cluster, có thể khiến control plane dọn dẹp các đối tượng Job
vào sai thời điểm.

Đồng hồ không phải lúc nào cũng chính xác, nhưng chênh lệch nên
rất nhỏ. Hãy lưu ý rủi ro này khi đặt TTL khác 0.

## {{% heading "whatsnext" %}}

* Đọc [Tự động dọn dẹp Job](/docs/concepts/workloads/controllers/job/#clean-up-finished-jobs-automatically)

* Tham khảo [Kubernetes Enhancement Proposal](https://github.com/kubernetes/enhancements/blob/master/keps/sig-apps/592-ttl-after-finish/README.md)
  (KEP) về việc bổ sung cơ chế này.
