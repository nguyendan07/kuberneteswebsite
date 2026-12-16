---
title: Hostname của Pod
content_type: concept
weight: 85
---

<!-- overview -->

Trang này giải thích cách đặt hostname cho Pod,
các tác dụng phụ có thể xảy ra sau khi cấu hình, và cơ chế hoạt động bên dưới.

<!-- body -->

## Hostname mặc định của Pod

Khi một Pod được tạo, hostname của nó (khi quan sát từ bên trong Pod)
được lấy từ giá trị metadata.name của Pod.
Cả hostname lẫn tên miền đầy đủ (FQDN) tương ứng
đều được đặt bằng giá trị metadata.name (theo góc nhìn từ bên trong Pod)

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: busybox-1
spec:
  containers:
  - image: busybox:1.28
    command:
      - sleep
      - "3600"
    name: busybox
```
Pod được tạo từ manifest này sẽ có hostname và tên miền đầy đủ (FQDN) là `busybox-1`.

## Hostname với các trường hostname và subdomain của Pod
Spec của Pod có một trường `hostname` tùy chọn.
Khi được đặt, giá trị này được ưu tiên hơn `metadata.name` của Pod để làm
hostname (khi quan sát từ bên trong Pod).
Ví dụ, một Pod có spec.hostname đặt là `my-host` sẽ có hostname là `my-host`.

Spec của Pod còn có một trường `subdomain` tùy chọn,
cho biết Pod thuộc về một subdomain trong namespace của nó.
Nếu một Pod có `spec.hostname` là "foo" và spec.subdomain là "bar"
trong namespace `my-namespace`, thì hostname của nó là `foo` và
tên miền đầy đủ (FQDN) là
`foo.bar.my-namespace.svc.cluster-domain.example` (khi quan sát từ bên trong Pod).

Khi cả hostname và subdomain đều được đặt, máy chủ DNS của cluster sẽ
tạo các bản ghi A và/hoặc AAAA dựa trên các trường này.
Tham khảo: [Các trường hostname và subdomain của Pod](/docs/concepts/services-networking/dns-pod-service/#pod-hostname-and-subdomain-field).

## Hostname với trường setHostnameAsFQDN của Pod

{{< feature-state for_k8s_version="v1.22" state="stable" >}}

Khi một Pod được cấu hình để có tên miền đầy đủ (FQDN), hostname của nó
là hostname dạng ngắn. Ví dụ, nếu bạn có một Pod với tên miền đầy đủ
`busybox-1.busybox-subdomain.my-namespace.svc.cluster-domain.example`,
thì theo mặc định lệnh `hostname` bên trong Pod đó trả về `busybox-1` còn
lệnh `hostname --fqdn` trả về FQDN.

Khi cả `setHostnameAsFQDN: true` và trường subdomain đều được đặt trong spec của Pod,
kubelet ghi FQDN của Pod
vào hostname trong namespace của Pod đó. Trong trường hợp này, cả `hostname` và `hostname --fqdn`
đều trả về FQDN của Pod.

FQDN của Pod được tạo theo cách giống như đã định nghĩa ở trên.
Nó gồm trường `spec.hostname` của Pod (nếu được chỉ định) hoặc `metadata.name`,
`spec.subdomain`, tên `namespace`, và hậu tố domain của cluster.

{{< note title="Lưu ý" >}}
Trên Linux, trường hostname của kernel (trường `nodename` của `struct utsname`) bị giới hạn ở 64 ký tự.

Nếu một Pod bật tính năng này và FQDN của nó dài hơn 64 ký tự, Pod sẽ không khởi động được.
Pod sẽ ở lại trạng thái `Pending` (hiển thị là `ContainerCreating` trong `kubectl`) và sinh ra
các event lỗi, chẳng hạn "Failed to construct FQDN from Pod hostname and cluster domain".

Điều này có nghĩa là khi dùng trường này,
bạn phải bảo đảm tổng độ dài của `metadata.name` (hoặc `spec.hostname`) của Pod
và `spec.subdomain` tạo ra một FQDN không vượt quá 64 ký tự.
{{< /note >}}

## Hostname với hostnameOverride của Pod
{{< feature-state feature_gate_name="HostnameOverride" >}}

Đặt giá trị cho `hostnameOverride` trong spec của Pod khiến kubelet
vô điều kiện đặt cả hostname lẫn tên miền đầy đủ (FQDN) của Pod
bằng giá trị `hostnameOverride`.

Trường `hostnameOverride` bị giới hạn độ dài 64 ký tự
và phải tuân theo chuẩn tên DNS subdomain được định nghĩa trong [RFC 1123](https://datatracker.ietf.org/doc/html/rfc1123).

Ví dụ:
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: busybox-2-busybox-example-domain
spec:
  hostnameOverride: busybox-2.busybox.example.domain
  containers:
  - image: busybox:1.28
    command:
      - sleep
      - "3600"
    name: busybox
```
{{< note title="Lưu ý" >}}
Điều này chỉ ảnh hưởng đến hostname bên trong Pod; nó không ảnh hưởng đến các bản ghi A hoặc AAAA của Pod trên máy chủ DNS của cluster.
{{< /note >}}

Nếu `hostnameOverride` được đặt cùng với các trường `hostname` và `subdomain`:
* Hostname bên trong Pod bị ghi đè thành giá trị `hostnameOverride`.
  
* Các bản ghi A và/hoặc AAAA của Pod trên máy chủ DNS của cluster vẫn được tạo dựa trên các trường `hostname` và `subdomain`.

Lưu ý: Nếu `hostnameOverride` được đặt, bạn không thể đồng thời đặt các trường `hostNetwork` và `setHostnameAsFQDN`.
API server sẽ từ chối rõ ràng mọi yêu cầu tạo có kết hợp này.

Để biết chi tiết về hành vi khi `hostnameOverride` được đặt cùng với
các trường khác (hostname, subdomain, setHostnameAsFQDN, hostNetwork),
xem bảng trong phần [chi tiết thiết kế của KEP-4762](https://github.com/kubernetes/enhancements/blob/master/keps/sig-network/4762-allow-arbitrary-fqdn-as-pod-hostname/README.md#design-details ).
