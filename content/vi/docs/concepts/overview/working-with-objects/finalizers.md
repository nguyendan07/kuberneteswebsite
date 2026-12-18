---
title: Finalizer
content_type: concept
weight: 80
---

<!-- overview -->

{{<glossary_definition term_id="finalizer" length="long">}}

Bạn có thể sử dụng finalizer để kiểm soát quá trình {{<glossary_tooltip text="garbage collection" term_id="garbage-collection">}}
của các {{< glossary_tooltip text="đối tượng" term_id="object" >}} bằng cách thông báo cho các {{<glossary_tooltip text="controller" term_id="controller">}}
thực hiện những tác vụ dọn dẹp cụ thể trước khi xóa tài nguyên đích.

Finalizer thường không chỉ định mã cần thực thi. Thay vào đó, chúng
thường là danh sách các khóa trên một tài nguyên cụ thể tương tự như annotation.
Kubernetes tự động chỉ định một số finalizer, nhưng bạn cũng có thể tự chỉ định
finalizer của riêng mình.

## Cách hoạt động của finalizer {#how-finalizers-work}

Khi bạn tạo một tài nguyên bằng tệp manifest, bạn có thể chỉ định các finalizer trong
trường `metadata.finalizers`. Khi bạn thực hiện xóa tài nguyên đó,
API server xử lý yêu cầu xóa sẽ nhận thấy các giá trị trong trường `finalizers`
và thực hiện các bước sau:

  * Chỉnh sửa đối tượng để thêm trường `metadata.deletionTimestamp` với
    thời điểm bạn bắt đầu xóa.
  * Ngăn không cho đối tượng bị gỡ bỏ cho đến khi tất cả các mục được xóa khỏi trường `metadata.finalizers` của nó.
  * Trả về mã trạng thái `202` (HTTP "Accepted").

Controller quản lý finalizer đó nhận thấy bản cập nhật trên đối tượng thiết lập
`metadata.deletionTimestamp`, cho biết yêu cầu xóa đối tượng đã được gửi.
Sau đó, controller cố gắng đáp ứng các điều kiện của những finalizer
được chỉ định cho tài nguyên đó. Mỗi khi điều kiện của một finalizer được thỏa mãn,
controller sẽ gỡ bỏ khóa đó khỏi trường `finalizers` của tài nguyên. Khi trường
`finalizers` trở nên rỗng, đối tượng có thiết lập `deletionTimestamp`
sẽ tự động bị xóa. Bạn cũng có thể dùng finalizer để ngăn việc xóa các tài nguyên không được quản lý.

Một ví dụ phổ biến về finalizer là `kubernetes.io/pv-protection`, giúp ngăn
việc xóa nhầm các đối tượng `PersistentVolume`. Khi một đối tượng `PersistentVolume`
đang được một Pod sử dụng, Kubernetes sẽ thêm finalizer `pv-protection`. Nếu bạn
cố gắng xóa `PersistentVolume`, nó sẽ chuyển sang trạng thái `Terminating`, nhưng
controller không thể xóa nó vì finalizer vẫn còn tồn tại. Khi Pod ngừng
sử dụng `PersistentVolume`, Kubernetes xóa bỏ finalizer `pv-protection`,
và controller sẽ xóa volume đó.

{{<note>}}
* Khi bạn `DELETE` một đối tượng, Kubernetes sẽ thêm dấu thời gian xóa cho đối tượng đó và sau đó
ngay lập tức bắt đầu hạn chế các thay đổi đối với trường `.metadata.finalizers` của đối tượng
hiện đang chờ xóa. Bạn có thể gỡ bỏ các finalizer hiện có (xóa một mục khỏi danh sách `finalizers`)
nhưng không thể thêm finalizer mới. Bạn cũng không thể chỉnh sửa `deletionTimestamp` của một
đối tượng sau khi nó đã được thiết lập.

* Sau khi yêu cầu xóa đã được gửi, bạn không thể khôi phục lại đối tượng này. Cách duy nhất là xóa nó đi và tạo một đối tượng mới tương tự.
{{</note>}}

{{<note>}}
Tên finalizer tùy chỉnh **bắt buộc** phải là tên finalizer đủ điều kiện công khai (publicly qualified), chẳng hạn `example.com/finalizer-name`.
Kubernetes bắt buộc định dạng này; API server sẽ từ chối các thao tác ghi lên đối tượng nếu thay đổi không sử dụng tên finalizer đủ điều kiện cho bất kỳ finalizer tùy chỉnh nào.
{{</note>}}

## Owner reference, label và finalizer {#owners-labels-finalizers}

Giống như {{<glossary_tooltip text="label" term_id="label">}},
[owner reference](/docs/concepts/overview/working-with-objects/owners-dependents/)
mô tả mối quan hệ giữa các đối tượng trong Kubernetes, nhưng được dùng cho một
mục đích khác. Khi một
{{<glossary_tooltip text="controller" term_id="controller">}} quản lý các đối tượng
như Pod, nó sử dụng label để theo dõi thay đổi của các nhóm đối tượng liên quan. Ví dụ,
khi một {{<glossary_tooltip text="Job" term_id="job">}} tạo ra một hoặc
nhiều Pod, Job controller sẽ gắn label cho các Pod đó và theo dõi thay đổi của
bất kỳ Pod nào trong cluster có cùng label.

Job controller cũng thêm *owner reference* vào các Pod đó, trỏ về
Job đã tạo ra chúng. Nếu bạn xóa Job trong khi các Pod này đang chạy,
Kubernetes sử dụng owner reference (chứ không phải label) để xác định các Pod nào trong
cluster cần được dọn dẹp.

Kubernetes cũng xử lý các finalizer khi phát hiện owner reference trên một
tài nguyên đang được nhắm tới để xóa.

Trong một số tình huống, finalizer có thể chặn việc xóa các đối tượng phụ thuộc,
khiến đối tượng chủ sở hữu đích tồn tại
lâu hơn dự kiến mà chưa bị xóa hoàn toàn. Trong những tình huống này, bạn
nên kiểm tra các finalizer và owner reference trên đối tượng chủ sở hữu đích và các đối tượng
phụ thuộc để gỡ lỗi nguyên nhân.

{{<note>}}
Trong trường hợp đối tượng bị kẹt ở trạng thái đang xóa, hãy tránh việc tự tay
gỡ bỏ finalizer để cho phép quá trình xóa tiếp tục. Finalizer thường được thêm
vào tài nguyên vì một lý do nhất định, vì vậy việc buộc gỡ bỏ chúng có thể dẫn đến sự cố trong
cluster của bạn. Việc này chỉ nên thực hiện khi bạn đã hiểu rõ mục đích của finalizer
và đã hoàn thành mục đích đó theo cách khác (ví dụ, tự tay dọn dẹp
một số đối tượng phụ thuộc).
{{</note>}}

## {{% heading "whatsnext" %}}

* Đọc [Sử dụng Finalizer để kiểm soát việc xóa](/blog/2021/05/14/using-finalizers-to-control-deletion/)
  trên blog Kubernetes.
