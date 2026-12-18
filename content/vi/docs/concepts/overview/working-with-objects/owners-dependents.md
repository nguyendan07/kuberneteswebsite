---
title: Chủ sở hữu và Đối tượng phụ thuộc
content_type: concept
weight: 90
---

<!-- overview -->

Trong Kubernetes, một số {{< glossary_tooltip text="đối tượng" term_id="object" >}} là
*chủ sở hữu (owner)* của các đối tượng khác. Ví dụ, một
{{<glossary_tooltip text="ReplicaSet" term_id="replica-set">}} là chủ sở hữu
của một tập hợp các Pod. Những đối tượng thuộc quyền sở hữu này là *đối tượng phụ thuộc (dependent)* của chủ sở hữu chúng.

Quyền sở hữu khác với cơ chế [label và selector](/docs/concepts/overview/working-with-objects/labels/)
mà một số tài nguyên cũng sử dụng. Ví dụ, xét một Service
tạo ra các đối tượng `EndpointSlice`. Service sử dụng {{<glossary_tooltip text="label" term_id="label">}} để cho phép control plane
xác định các đối tượng `EndpointSlice` nào được dùng cho Service đó. Ngoài
label, mỗi `EndpointSlice` được quản lý thay mặt cho một Service đều có
một owner reference. Owner reference giúp các thành phần khác nhau của Kubernetes tránh
can thiệp vào những đối tượng mà chúng không kiểm soát.

## Owner reference trong đặc tả đối tượng {#owner-references-in-object-specifications}

Các đối tượng phụ thuộc có trường `metadata.ownerReferences` tham chiếu tới
đối tượng chủ sở hữu của chúng. Một owner reference hợp lệ bao gồm tên đối tượng và một {{<glossary_tooltip text="UID" term_id="uid">}}
trong cùng {{<glossary_tooltip text="namespace" term_id="namespace">}} với đối tượng phụ thuộc. Kubernetes tự động thiết lập giá trị
của trường này cho các đối tượng phụ thuộc vào những đối tượng khác như
ReplicaSet, DaemonSet, Deployment, Job và CronJob, cũng như ReplicationController.
Bạn cũng có thể cấu hình các mối quan hệ này theo cách thủ công bằng cách thay đổi giá trị của
trường này. Tuy nhiên, bạn thường không cần làm vậy và có thể để Kubernetes
tự động quản lý các mối quan hệ.

Các đối tượng phụ thuộc cũng có trường `ownerReferences.blockOwnerDeletion` nhận
giá trị boolean và kiểm soát việc liệu các đối tượng phụ thuộc cụ thể có thể chặn garbage
collection xóa đối tượng chủ sở hữu của chúng hay không. Kubernetes tự động đặt trường này
thành `true` nếu một {{<glossary_tooltip text="controller" term_id="controller">}}
(ví dụ, Deployment controller) thiết lập giá trị của trường
`metadata.ownerReferences`. Bạn cũng có thể thiết lập giá trị của trường
`blockOwnerDeletion` theo cách thủ công để kiểm soát đối tượng phụ thuộc nào chặn garbage
collection.

Một admission controller của Kubernetes kiểm soát quyền truy cập của người dùng khi thay đổi trường này đối với
các tài nguyên phụ thuộc, dựa trên quyền xóa (delete) của chủ sở hữu. Cơ chế kiểm soát này
ngăn người dùng không có thẩm quyền trì hoãn việc xóa đối tượng chủ sở hữu.

{{< note >}}
Owner reference xuyên namespace bị cấm theo thiết kế.
Các đối tượng phụ thuộc có phạm vi namespace có thể chỉ định chủ sở hữu ở phạm vi cluster hoặc phạm vi namespace.
Một chủ sở hữu có phạm vi namespace **bắt buộc** phải tồn tại trong cùng namespace với đối tượng phụ thuộc.
Nếu không, owner reference sẽ bị coi là vắng mặt, và đối tượng phụ thuộc
sẽ thuộc diện bị xóa một khi tất cả chủ sở hữu được xác nhận là không tồn tại.

Các đối tượng phụ thuộc ở phạm vi cluster chỉ có thể chỉ định chủ sở hữu ở phạm vi cluster.
Từ v1.20 trở đi, nếu một đối tượng phụ thuộc ở phạm vi cluster chỉ định một loại tài nguyên có phạm vi namespace làm chủ sở hữu,
nó sẽ bị coi là có owner reference không thể phân giải và không thể được thu gom rác (garbage collected).

Từ v1.20 trở đi, nếu garbage collector phát hiện một `ownerReference` xuyên namespace không hợp lệ,
hoặc một đối tượng phụ thuộc ở phạm vi cluster có `ownerReference` tham chiếu tới một loại tài nguyên có phạm vi namespace, một Event cảnh báo
với lý do `OwnerRefInvalidNamespace` và `involvedObject` là đối tượng phụ thuộc không hợp lệ sẽ được báo cáo.
Bạn có thể kiểm tra loại Event đó bằng cách chạy
`kubectl get events -A --field-selector=reason=OwnerRefInvalidNamespace`.
{{< /note >}}

## Quyền sở hữu và finalizer {#ownership-and-finalizers}

Khi bạn yêu cầu Kubernetes xóa một tài nguyên, API server cho phép
controller quản lý xử lý bất kỳ [quy tắc finalizer](/docs/concepts/overview/working-with-objects/finalizers/) nào
cho tài nguyên đó. {{<glossary_tooltip text="Finalizer" term_id="finalizer">}}
ngăn việc xóa nhầm các tài nguyên mà cluster của bạn có thể vẫn cần để hoạt động
đúng đắn. Ví dụ, nếu bạn cố gắng xóa một [PersistentVolume](/docs/concepts/storage/persistent-volumes/) vẫn đang
được một Pod sử dụng, việc xóa sẽ không xảy ra ngay lập tức vì
`PersistentVolume` có gắn finalizer `kubernetes.io/pv-protection`.
Thay vào đó, [volume](/docs/concepts/storage/volumes/) vẫn ở trạng thái `Terminating` cho đến khi Kubernetes xóa bỏ
finalizer đó, điều chỉ xảy ra sau khi `PersistentVolume` không còn được
gắn kết (bound) với bất kỳ Pod nào nữa.

Kubernetes cũng thêm finalizer vào một tài nguyên chủ sở hữu khi bạn sử dụng
[xóa theo dây chuyền (cascading) kiểu foreground hoặc orphan](/docs/concepts/architecture/garbage-collection/#cascading-deletion).
Trong kiểu xóa foreground, nó thêm finalizer `foreground` để
controller phải xóa các tài nguyên phụ thuộc có
`ownerReferences.blockOwnerDeletion=true` trước khi xóa chủ sở hữu. Nếu bạn
chỉ định chính sách xóa orphan, Kubernetes thêm finalizer `orphan` để
controller bỏ qua các tài nguyên phụ thuộc sau khi xóa đối tượng
chủ sở hữu.

## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [finalizer trong Kubernetes](/docs/concepts/overview/working-with-objects/finalizers/).
* Tìm hiểu về [garbage collection](/docs/concepts/architecture/garbage-collection).
* Đọc tài liệu tham chiếu API cho [metadata của đối tượng](/docs/reference/kubernetes-api/common-definitions/object-meta/#System).
