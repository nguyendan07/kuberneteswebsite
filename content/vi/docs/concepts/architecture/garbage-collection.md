---
title: Garbage Collection
content_type: concept
weight: 70
---

<!-- overview -->
{{<glossary_definition term_id="garbage-collection" length="short">}} Điều này
cho phép dọn dẹp các tài nguyên như sau:

* [Các pod đã kết thúc](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection)
* [Các Job đã hoàn thành](/docs/concepts/workloads/controllers/ttlafterfinished/)
* [Các đối tượng không có owner reference](#owners-dependents)
* [Các container và container image không còn sử dụng](#containers-images)
* [Các PersistentVolume được cấp phát động có chính sách thu hồi (reclaim policy) của StorageClass là Delete](/docs/concepts/storage/persistent-volumes/#delete)
* [Các CertificateSigningRequest (CSR) cũ hoặc hết hạn](/docs/reference/access-authn-authz/certificate-signing-requests/#request-signing-process)
* Các {{<glossary_tooltip text="Node" term_id="node">}} bị xóa trong các kịch bản sau:
  * Trên đám mây khi cluster sử dụng [cloud controller manager](/docs/concepts/architecture/cloud-controller/)
  * Tại chỗ (on-premises) khi cluster sử dụng một addon tương tự cloud controller
    manager
* [Các đối tượng Node Lease](/docs/concepts/architecture/nodes/#node-heartbeats)

## Chủ sở hữu và đối tượng phụ thuộc {#owners-dependents}

Nhiều đối tượng trong Kubernetes liên kết với nhau thông qua [*owner reference*](/docs/concepts/overview/working-with-objects/owners-dependents/).
Owner reference cho control plane biết những đối tượng nào phụ thuộc vào đối tượng khác.
Kubernetes sử dụng owner reference để cho control plane và các API client khác
cơ hội dọn dẹp các tài nguyên liên quan trước khi xóa một
đối tượng. Trong hầu hết các trường hợp, Kubernetes tự động quản lý các owner reference.

Quyền sở hữu khác với cơ chế [label và selector](/docs/concepts/overview/working-with-objects/labels/)
mà một số tài nguyên cũng sử dụng. Ví dụ, hãy xét một
{{<glossary_tooltip text="Service" term_id="service">}} tạo ra các đối tượng
`EndpointSlice`. Service sử dụng *label* để cho phép control plane
xác định những đối tượng `EndpointSlice` nào được dùng cho Service đó. Ngoài
label, mỗi `EndpointSlice` được quản lý thay mặt cho một Service đều có
một owner reference. Owner reference giúp các thành phần khác nhau của Kubernetes tránh
can thiệp vào các đối tượng mà chúng không điều khiển.

{{< note >}}
Owner reference xuyên namespace bị cấm theo thiết kế.
Các đối tượng phụ thuộc thuộc phạm vi namespace (namespaced) có thể chỉ định chủ sở hữu phạm vi cluster hoặc phạm vi namespace.
Một chủ sở hữu phạm vi namespace **phải** tồn tại trong cùng namespace với đối tượng phụ thuộc.
Nếu không, owner reference sẽ bị coi là vắng mặt và đối tượng phụ thuộc
có thể bị xóa sau khi tất cả chủ sở hữu được xác nhận là không còn tồn tại.

Các đối tượng phụ thuộc thuộc phạm vi cluster chỉ có thể chỉ định chủ sở hữu thuộc phạm vi cluster.
Từ v1.20 trở đi, nếu một đối tượng phụ thuộc phạm vi cluster chỉ định một loại (kind) thuộc phạm vi namespace làm chủ sở hữu,
nó sẽ bị coi là có owner reference không thể phân giải và không thể được thu gom rác (garbage collected).

Từ v1.20 trở đi, nếu garbage collector phát hiện một `ownerReference` xuyên namespace không hợp lệ,
hoặc một đối tượng phụ thuộc phạm vi cluster có `ownerReference` tham chiếu tới một loại thuộc phạm vi namespace, một Event cảnh báo
với lý do `OwnerRefInvalidNamespace` và `involvedObject` là đối tượng phụ thuộc không hợp lệ sẽ được báo cáo.
Bạn có thể kiểm tra loại Event đó bằng cách chạy
`kubectl get events -A --field-selector=reason=OwnerRefInvalidNamespace`.
{{< /note >}}

## Xóa theo dây chuyền (Cascading deletion) {#cascading-deletion}

Kubernetes kiểm tra và xóa các đối tượng không còn owner
reference, giống như các pod bị bỏ lại khi bạn xóa một ReplicaSet. Khi bạn
xóa một đối tượng, bạn có thể kiểm soát xem Kubernetes có tự động xóa các đối tượng phụ thuộc
của nó hay không, trong một quy trình gọi là *xóa theo dây chuyền (cascading deletion)*. Có
hai loại xóa cascading, như sau:

* Xóa cascading tiền cảnh (Foreground cascading deletion)
* Xóa cascading hậu cảnh (Background cascading deletion)

Bạn cũng có thể kiểm soát cách thức và thời điểm garbage collection xóa các tài nguyên có
owner reference bằng {{<glossary_tooltip text="finalizer" term_id="finalizer">}} của Kubernetes.

### Xóa cascading tiền cảnh {#foreground-deletion}

Trong xóa cascading tiền cảnh (foreground), đối tượng chủ sở hữu bạn đang xóa trước tiên đi vào
trạng thái *đang xóa (deletion in progress)*. Ở trạng thái này, những điều sau xảy ra với
đối tượng chủ sở hữu:

* Kubernetes API server đặt trường `metadata.deletionTimestamp` của đối tượng
  thành thời điểm đối tượng được đánh dấu để xóa.
* Kubernetes API server cũng đặt trường `metadata.finalizers` thành
  `foregroundDeletion`.
* Đối tượng vẫn hiển thị thông qua Kubernetes API cho đến khi quá trình xóa
  hoàn tất.

Sau khi đối tượng chủ sở hữu đi vào trạng thái *đang xóa*, controller
sẽ xóa các đối tượng phụ thuộc mà nó biết. Sau khi xóa toàn bộ các đối tượng phụ thuộc mà nó biết,
controller sẽ xóa đối tượng chủ sở hữu. Tại thời điểm này, đối tượng không còn hiển thị trong
Kubernetes API nữa.

Trong quá trình xóa cascading tiền cảnh, những đối tượng phụ thuộc duy nhất chặn việc xóa chủ sở hữu
là những đối tượng có trường `ownerReference.blockOwnerDeletion=true`
và nằm trong bộ nhớ đệm (cache) của garbage collection controller. Bộ nhớ đệm của garbage collection controller
có thể không chứa các đối tượng thuộc loại tài nguyên không thể list / watch thành công,
hoặc các đối tượng được tạo đồng thời với quá trình xóa đối tượng chủ sở hữu.
Xem [Sử dụng xóa cascading tiền cảnh](/docs/tasks/administer-cluster/use-cascading-deletion/#use-foreground-cascading-deletion)
để tìm hiểu thêm.

### Xóa cascading hậu cảnh {#background-deletion}

Trong xóa cascading hậu cảnh (background), Kubernetes API server xóa đối tượng chủ sở hữu
ngay lập tức và garbage collector controller (tùy chỉnh hoặc mặc định)
dọn dẹp các đối tượng phụ thuộc ở chế độ nền (background).
Nếu có finalizer, nó đảm bảo các đối tượng không bị xóa cho đến khi mọi tác vụ dọn dẹp cần thiết hoàn tất.
Theo mặc định, Kubernetes sử dụng xóa cascading hậu cảnh trừ khi
bạn chủ động dùng xóa tiền cảnh hoặc chọn để các đối tượng phụ thuộc trở thành mồ côi (orphan).

Xem [Sử dụng xóa cascading hậu cảnh](/docs/tasks/administer-cluster/use-cascading-deletion/#use-background-cascading-deletion)
để tìm hiểu thêm.

### Các đối tượng phụ thuộc mồ côi (Orphaned dependents) {#orphaned-dependents}

Khi Kubernetes xóa một đối tượng chủ sở hữu, các đối tượng phụ thuộc bị để lại được gọi là
các đối tượng *mồ côi (orphan)*. Theo mặc định, Kubernetes xóa các đối tượng phụ thuộc. Để tìm hiểu cách
ghi đè hành vi này, xem [Xóa đối tượng chủ sở hữu và giữ lại đối tượng phụ thuộc mồ côi](/docs/tasks/administer-cluster/use-cascading-deletion/#set-orphan-deletion-policy).

## Garbage collection cho các container và image không dùng {#containers-images}

{{<glossary_tooltip text="kubelet" term_id="kubelet">}} thực hiện garbage
collection cho các image không dùng mỗi 5 phút và cho các container không dùng mỗi
phút. Bạn nên tránh dùng các công cụ garbage collection bên ngoài, vì chúng có thể
phá vỡ hành vi của kubelet và xóa nhầm các container cần tồn tại.

Để cấu hình các tùy chọn cho garbage collection của container và image không dùng, hãy tinh chỉnh
kubelet bằng [tệp cấu hình](/docs/tasks/administer-cluster/kubelet-config-file/)
và thay đổi các tham số liên quan đến garbage collection bằng loại tài nguyên
[`KubeletConfiguration`](/docs/reference/config-api/kubelet-config.v1beta1/).

### Vòng đời container image {#container-image-lifecycle}

Kubernetes quản lý vòng đời của tất cả image thông qua *image manager*,
một phần của kubelet, với sự phối hợp của
{{< glossary_tooltip text="cadvisor" term_id="cadvisor" >}}. kubelet
xem xét các ngưỡng sử dụng ổ đĩa sau khi đưa ra quyết định
garbage collection:

* `HighThresholdPercent`
* `LowThresholdPercent`

Mức sử dụng ổ đĩa vượt quá giá trị `HighThresholdPercent` đã cấu hình sẽ kích hoạt garbage
collection, xóa các image theo thứ tự dựa trên lần cuối cùng chúng được sử dụng,
bắt đầu từ image cũ nhất trước. kubelet xóa các image
cho đến khi mức sử dụng ổ đĩa đạt tới giá trị `LowThresholdPercent`.

#### Garbage collection cho các container image không dùng {#image-maximum-age-gc}

Bạn có thể chỉ định thời gian tối đa một image cục bộ có thể ở trạng thái không được sử dụng,
bất kể mức sử dụng ổ đĩa. Đây là một thiết lập kubelet mà bạn cấu hình cho từng node.

Để cấu hình thiết lập này, bạn cần đặt giá trị cho trường `imageMaximumGCAge`
trong tệp cấu hình kubelet.

Giá trị được chỉ định dưới dạng một Kubernetes {{< glossary_tooltip text="duration" term_id="duration" >}}.
Xem [duration](/docs/reference/glossary/?all=true#term-duration) trong bảng thuật ngữ
để biết thêm chi tiết.

Ví dụ, bạn có thể đặt trường cấu hình là `12h45m`,
nghĩa là 12 giờ và 45 phút.

{{< note >}}
Tính năng này không theo dõi việc sử dụng image qua các lần khởi động lại kubelet. Nếu kubelet
được khởi động lại, tuổi image đang theo dõi sẽ bị đặt lại, khiến kubelet phải chờ đủ
khoảng thời gian `imageMaximumGCAge` trước khi các image đủ điều kiện cho garbage collection
dựa trên tuổi image.
{{< /note>}}

### Garbage collection cho container {#container-image-garbage-collection}

kubelet thực hiện garbage collection các container không dùng dựa trên các biến sau
mà bạn có thể định nghĩa:

* `MinAge`: tuổi tối thiểu để kubelet có thể garbage collect một
  container. Tắt bằng cách đặt thành `0`.
* `MaxPerPodContainer`: số lượng tối đa các container đã chết mà mỗi Pod
  có thể có. Tắt bằng cách đặt nhỏ hơn `0`.
* `MaxContainers`: số lượng tối đa các container đã chết mà cluster có thể có.
  Tắt bằng cách đặt nhỏ hơn `0`.

Ngoài các biến này, kubelet còn garbage collect các container không xác định và
đã bị xóa, thường bắt đầu từ container cũ nhất trước.

`MaxPerPodContainer` và `MaxContainers` có thể xung đột với nhau
trong các tình huống mà việc giữ lại số lượng container tối đa trên mỗi Pod
(`MaxPerPodContainer`) vượt quá tổng số container đã chết toàn cục cho phép
(`MaxContainers`). Trong tình huống này, kubelet điều chỉnh
`MaxPerPodContainer` để giải quyết xung đột. Kịch bản xấu nhất là
hạ `MaxPerPodContainer` xuống `1` và evict các container cũ nhất.
Ngoài ra, các container thuộc về các pod đã bị xóa sẽ bị loại bỏ ngay khi
chúng cũ hơn `MinAge`.

{{<note>}}
kubelet chỉ thực hiện garbage collection cho các container do nó quản lý.
{{</note>}}

## Cấu hình garbage collection {#configuring-gc}

Bạn có thể tinh chỉnh việc garbage collection tài nguyên bằng cách cấu hình các tùy chọn riêng của
các controller quản lý những tài nguyên đó. Các trang sau hướng dẫn bạn cách
cấu hình garbage collection:

* [Cấu hình xóa cascading cho các đối tượng Kubernetes](/docs/tasks/administer-cluster/use-cascading-deletion/)
* [Cấu hình dọn dẹp các Job đã hoàn thành](/docs/concepts/workloads/controllers/ttlafterfinished/)
  
## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [quyền sở hữu của các đối tượng Kubernetes](/docs/concepts/overview/working-with-objects/owners-dependents/).
* Tìm hiểu thêm về [finalizer](/docs/concepts/overview/working-with-objects/finalizers/) của Kubernetes.
* Tìm hiểu về [TTL controller](/docs/concepts/workloads/controllers/ttlafterfinished/) dọn dẹp các Job đã hoàn thành.
