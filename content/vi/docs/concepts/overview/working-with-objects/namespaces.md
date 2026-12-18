---
title: Namespace
api_metadata:
- apiVersion: "v1"
  kind: "Namespace"
content_type: concept
weight: 45
---

<!-- overview -->

Trong Kubernetes, _namespace_ cung cấp một cơ chế để cô lập các nhóm tài nguyên trong cùng một cluster. Tên của các tài nguyên cần phải duy nhất trong một namespace, nhưng không cần duy nhất giữa các namespace khác nhau. Phạm vi dựa trên namespace chỉ áp dụng cho các {{< glossary_tooltip text="đối tượng" term_id="object" >}} có phạm vi namespace _(ví dụ: Deployment, Service, v.v.)_ và không áp dụng cho các đối tượng ở phạm vi toàn cluster _(ví dụ: StorageClass, Node, PersistentVolume, v.v.)_.

<!-- body -->

## Khi nào nên sử dụng nhiều Namespace {#when-to-use-multiple-namespaces}

Namespace được thiết kế để sử dụng trong các môi trường có nhiều người dùng phân bổ trên nhiều
nhóm hoặc dự án. Đối với các cluster chỉ có từ vài đến vài chục người dùng, bạn không cần
tạo hoặc bận tâm đến namespace. Hãy bắt đầu sử dụng namespace khi bạn
cần các tính năng mà chúng cung cấp.

Namespace cung cấp phạm vi cho tên. Tên của các tài nguyên cần phải duy nhất trong một namespace,
nhưng không cần duy nhất giữa các namespace khác nhau. Các namespace không thể lồng vào nhau và mỗi tài nguyên Kubernetes
chỉ có thể thuộc về một namespace duy nhất.

Namespace là một cách để phân chia tài nguyên cluster giữa nhiều người dùng (thông qua [resource quota](/docs/concepts/policy/resource-quotas/)).

Không cần thiết phải dùng nhiều namespace chỉ để tách biệt các tài nguyên hơi khác nhau,
chẳng hạn các phiên bản khác nhau của cùng một phần mềm: hãy sử dụng
{{< glossary_tooltip text="label" term_id="label" >}} để phân biệt
các tài nguyên trong cùng một namespace.

{{< note >}}
Đối với một cluster production, hãy cân nhắc _không_ sử dụng namespace `default`. Thay vào đó, hãy tạo các namespace khác và sử dụng chúng.
{{< /note >}}

## Các namespace khởi tạo ban đầu {#initial-namespaces}

Kubernetes bắt đầu với bốn namespace khởi tạo ban đầu:

`default`
: Kubernetes tích hợp sẵn namespace này để bạn có thể bắt đầu sử dụng cluster mới mà không cần tạo namespace trước.

`kube-node-lease`
: Namespace này chứa các đối tượng [Lease](/docs/concepts/architecture/leases/) gắn với từng node. Node lease cho phép kubelet gửi [heartbeat](/docs/concepts/architecture/nodes/#node-heartbeats) để control plane có thể phát hiện lỗi node.

`kube-public`
: Namespace này có thể được đọc bởi *tất cả* client (bao gồm cả những client chưa xác thực). Namespace này chủ yếu được dành riêng cho việc sử dụng của cluster, trong trường hợp một số tài nguyên cần hiển thị và đọc công khai trên toàn bộ cluster. Tính công khai của namespace này chỉ là một quy ước, không phải yêu cầu bắt buộc.

`kube-system`
: Namespace dành cho các đối tượng được tạo bởi hệ thống Kubernetes.

## Làm việc với Namespace {#working-with-namespaces}

Việc tạo và xóa namespace được mô tả trong
[Hướng dẫn quản trị cho namespace](/docs/tasks/administer-cluster/namespaces).

{{< note >}}
Tránh tạo các namespace có tiền tố `kube-`, vì tiền tố này được dành riêng cho các namespace hệ thống của Kubernetes.
{{< /note >}}

### Xem các namespace {#viewing-namespaces}

Bạn có thể liệt kê các namespace hiện có trong cluster bằng lệnh:

```shell
kubectl get namespace
```
```
NAME              STATUS   AGE
default           Active   1d
kube-node-lease   Active   1d
kube-public       Active   1d
kube-system       Active   1d
```


### Thiết lập namespace cho một yêu cầu {#setting-the-namespace-for-a-request}

Để thiết lập namespace cho yêu cầu hiện tại, hãy dùng cờ `--namespace`.

Ví dụ:

```shell
kubectl run nginx --image=nginx --namespace=<insert-namespace-name-here>
kubectl get pods --namespace=<insert-namespace-name-here>
```

### Thiết lập tùy chọn namespace mặc định {#setting-the-namespace-preference}

Bạn có thể lưu cố định namespace cho tất cả các lệnh kubectl tiếp theo trong
context đó.

```shell
kubectl config set-context --current --namespace=<insert-namespace-name-here>
# Kiểm tra lại
kubectl config view --minify | grep namespace:
```

## Namespace và DNS {#namespaces-and-dns}

Khi bạn tạo một [Service](/docs/concepts/services-networking/service/),
nó sẽ tạo một [bản ghi DNS](/docs/concepts/services-networking/dns-pod-service/) tương ứng.
Bản ghi này có dạng `<service-name>.<namespace-name>.svc.cluster.local`, có nghĩa là
nếu một container chỉ sử dụng `<service-name>`, nó sẽ phân giải tới service
cục bộ trong cùng namespace đó. Điều này hữu ích khi dùng cùng một cấu hình trên
nhiều namespace như Development, Staging và Production. Nếu muốn truy cập
xuyên qua các namespace khác nhau, bạn cần sử dụng tên miền đầy đủ (FQDN).

Do đó, tất cả tên namespace phải là các
[nhãn DNS RFC 1123](/docs/concepts/overview/working-with-objects/names/#dns-label-names) hợp lệ.

{{< warning >}}
Bằng cách tạo các namespace trùng tên với [các tên miền cấp cao công cộng (public top-level
domains)](https://data.iana.org/TLD/tlds-alpha-by-domain.txt), các Service trong những
namespace này có thể có tên DNS ngắn trùng lặp với các bản ghi DNS công cộng.
Các workload từ bất kỳ namespace nào thực hiện tra cứu DNS mà không có [dấu chấm ở cuối (trailing dot)](https://datatracker.ietf.org/doc/html/rfc1034#page-8) sẽ
bị chuyển hướng tới các service đó, được ưu tiên hơn DNS công cộng.

Để giảm thiểu rủi ro này, hãy giới hạn quyền tạo namespace cho những người dùng đáng tin cậy. Nếu
cần thiết, bạn có thể cấu hình thêm các biện pháp kiểm soát bảo mật của bên thứ ba, chẳng hạn
[admission
webhook](/docs/reference/access-authn-authz/extensible-admission-controllers/),
để chặn việc tạo bất kỳ namespace nào trùng tên với [các TLD công cộng](https://data.iana.org/TLD/tlds-alpha-by-domain.txt).
{{< /warning >}}

## Không phải mọi đối tượng đều nằm trong một namespace {#not-all-objects-are-in-a-namespace}

Hầu hết các tài nguyên Kubernetes (ví dụ: Pod, Service, Deployment và các tài nguyên khác) đều nằm trong một namespace nào đó. Tuy nhiên bản thân tài nguyên namespace không nằm trong một namespace nào. Và các tài nguyên cấp thấp, chẳng hạn
[Node](/docs/concepts/architecture/nodes/) và
[PersistentVolume](/docs/concepts/storage/persistent-volumes/), không nằm trong bất kỳ namespace nào.

Để xem những tài nguyên Kubernetes nào nằm trong và không nằm trong một namespace:

```shell
# Nằm trong một namespace
kubectl api-resources --namespaced=true

# Không nằm trong một namespace
kubectl api-resources --namespaced=false
```

## Gắn label tự động {#automatic-labelling}

{{< feature-state for_k8s_version="1.22" state="stable" >}}

Control plane của Kubernetes thiết lập một {{< glossary_tooltip text="label" term_id="label" >}} bất biến
`kubernetes.io/metadata.name` trên tất cả các namespace.
Giá trị của label là tên của namespace đó.


## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [tạo một namespace mới](/docs/tasks/administer-cluster/namespaces/#creating-a-new-namespace).
* Tìm hiểu thêm về [xóa một namespace](/docs/tasks/administer-cluster/namespaces/#deleting-a-namespace).
