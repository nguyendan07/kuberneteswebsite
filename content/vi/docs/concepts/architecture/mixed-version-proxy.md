---
reviewers:
- jpbetz
title: Proxy Đa Phiên Bản (Mixed Version Proxy)
content_type: concept
weight: 220
---

<!-- overview -->

{{< feature-state feature_gate_name="UnknownVersionInteroperabilityProxy" >}}

Kubernetes {{< skew currentVersion >}} bao gồm một tính năng beta cho phép một
{{< glossary_tooltip text="API Server" term_id="kube-apiserver" >}}
proxy các yêu cầu tài nguyên tới các API server _ngang hàng (peer)_ khác. Nó cũng giúp các client có được
góc nhìn toàn diện về các tài nguyên được phục vụ trên toàn bộ cluster thông qua cơ chế khám phá (discovery).
Điều này hữu ích khi có nhiều
API server chạy các phiên bản Kubernetes khác nhau trong cùng một cluster
(ví dụ, trong quá trình rollout kéo dài sang một bản phát hành Kubernetes mới).

Điều này cho phép quản trị viên cluster cấu hình các cluster có độ sẵn sàng cao (highly available) có thể được nâng cấp
an toàn hơn, bằng cách:

1. đảm bảo các controller dựa vào discovery để hiển thị danh sách đầy đủ các tài nguyên
   cho các tác vụ quan trọng luôn nhận được góc nhìn hoàn chỉnh về mọi tài nguyên. Chúng tôi gọi cơ chế discovery toàn cluster này là
   _Peer-aggregated discovery_.
1. chuyển hướng các yêu cầu tài nguyên (được gửi trong quá trình nâng cấp) tới đúng kube-apiserver.
   Việc proxy này ngăn người dùng gặp phải các lỗi 404 Not Found không mong muốn phát sinh
   từ quá trình nâng cấp. Cơ chế này được gọi là _Mixed Version Proxy_.

## Bật Peer-aggregated Discovery và Mixed Version Proxy {#enabling-peer-aggregated-discovery-and-mixed-version-proxy}

Đảm bảo rằng [feature gate](/docs/reference/command-line-tools-reference/feature-gates/#UnknownVersionInteroperabilityProxy) `UnknownVersionInteroperabilityProxy`
được bật khi bạn khởi chạy {{< glossary_tooltip text="API Server" term_id="kube-apiserver" >}}:

```shell
kube-apiserver \
--feature-gates=UnknownVersionInteroperabilityProxy=true \
# các tham số dòng lệnh bắt buộc cho tính năng này
--peer-ca-file=<path to kube-apiserver CA cert>
--proxy-client-cert-file=<path to aggregator proxy cert>,
--proxy-client-key-file=<path to aggregator proxy key>,
--requestheader-client-ca-file=<path to aggregator CA cert>,
# requestheader-allowed-names có thể để trống để cho phép mọi Common Name
--requestheader-allowed-names=<valid Common Names to verify proxy client cert against>,

# các cờ tùy chọn cho tính năng này
--peer-advertise-ip=`IP of this kube-apiserver that should be used by peers to proxy requests`
--peer-advertise-port=`port of this kube-apiserver that should be used by peers to proxy requests`

# …và các cờ khác như thường lệ
```

### Vận chuyển proxy và xác thực giữa các API server {#transport-and-authn}

* kube-apiserver nguồn tái sử dụng các
  [cờ xác thực client APIserver hiện có](/docs/tasks/extend-kubernetes/configure-aggregation-layer/#kubernetes-apiserver-client-authentication)
  `--proxy-client-cert-file` và `--proxy-client-key-file` để trình bày danh tính của nó, vốn sẽ
  được xác minh bởi peer (kube-apiserver đích). API server đích
  xác minh kết nối ngang hàng đó dựa trên cấu hình bạn chỉ định bằng
  tham số dòng lệnh `--requestheader-client-ca-file`.

* Để xác thực chứng chỉ máy chủ (serving cert) của máy chủ đích, bạn phải cấu hình một gói
  chứng chỉ CA (certificate authority bundle) bằng cách chỉ định tham số dòng lệnh `--peer-ca-file` cho API server **nguồn**.

### Cấu hình kết nối tới peer API server {#configuration-for-peer-api-server-connectivity}

Để thiết lập địa chỉ mạng của một kube-apiserver mà các peer sẽ dùng để proxy yêu cầu, hãy sử dụng các
tham số dòng lệnh `--peer-advertise-ip` và `--peer-advertise-port` cho kube-apiserver hoặc chỉ định
các trường này trong tệp cấu hình API server.
Nếu các cờ này không được chỉ định, các peer sẽ dùng giá trị từ tham số dòng lệnh `--advertise-address` hoặc
`--bind-address` của kube-apiserver.
Nếu cả các cờ đó cũng không được thiết lập, giao diện mạng mặc định của máy chủ sẽ được sử dụng.

## Peer-aggregated discovery {#peer-aggregated-discovery}

Khi bạn bật tính năng này, các yêu cầu discovery mặc định sẽ tự động được bật để phục vụ
một tài liệu discovery toàn diện (liệt kê tất cả tài nguyên được phục vụ bởi bất kỳ apiserver nào trong cluster).

Nếu bạn muốn yêu cầu
một tài liệu discovery không tổng hợp từ peer (non peer-aggregated), bạn có thể chỉ rõ điều đó bằng cách thêm header `Accept` sau vào yêu cầu discovery:

```
application/json;g=apidiscovery.k8s.io;v=v2;as=APIGroupDiscoveryList;profile=nopeer
```

{{< note >}}
Peer-aggregated discovery chỉ được hỗ trợ
cho các yêu cầu [Aggregated Discovery](/docs/concepts/overview/kubernetes-api/#aggregated-discovery)
tới điểm cuối `/apis` và không hỗ trợ cho các yêu cầu [Unaggregated (Legacy) Discovery](/docs/concepts/overview/kubernetes-api/#unaggregated-discovery).
{{< /note >}}

## Cơ chế Mixed version proxying {#mixed-version-proxying}

Khi bạn bật mixed version proxying, [aggregation layer](/docs/concepts/extend-kubernetes/api-extension/apiserver-aggregation/)
tải một bộ lọc đặc biệt thực hiện các việc sau:

* Khi một yêu cầu tài nguyên đi tới một API server không thể phục vụ API đó
  (do nó đang ở phiên bản cũ hơn thời điểm API được giới thiệu hoặc API bị tắt trên API server đó),
  API server sẽ thử gửi yêu cầu tới một peer API server có thể phục vụ API được yêu cầu.
  Nó thực hiện điều này bằng cách xác định các nhóm API / phiên bản / tài nguyên mà server cục bộ không nhận biết,
  và thử proxy các yêu cầu đó tới một peer API server có khả năng xử lý yêu cầu.
* Nếu peer API server không phản hồi, API server _nguồn_ sẽ trả về lỗi 503 ("Service Unavailable").

### Cách hoạt động bên trong {#how-it-works-under-the-hood}

Khi một API Server nhận được một yêu cầu tài nguyên, trước tiên nó kiểm tra xem những API server nào có thể
phục vụ tài nguyên được yêu cầu. Việc kiểm tra này diễn ra bằng cách sử dụng tài liệu discovery không tổng hợp từ peer (non peer-aggregated discovery document).

* Nếu tài nguyên được liệt kê trong tài liệu discovery không tổng hợp từ peer lấy từ API server đã nhận yêu cầu (ví dụ: `GET /api/v1/pods/some-pod`), yêu cầu sẽ được xử lý cục bộ.

* Nếu tài nguyên trong một yêu cầu (ví dụ: `GET /apis/resource.k8s.io/v1beta1/resourceclaims`) không được tìm thấy trong tài liệu discovery không tổng hợp từ peer lấy từ API server đang cố xử lý yêu cầu (_handling API server_), nhiều khả năng vì API `resource.k8s.io/v1beta1` được giới thiệu trong một phiên bản Kubernetes mới hơn và _handling API server_ đang chạy phiên bản cũ hơn không hỗ trợ nó, thì _handling API server_ sẽ tìm các peer API server có phục vụ nhóm API / phiên bản / tài nguyên liên quan (`resource.k8s.io/v1beta1/resourceclaims` trong trường hợp này) bằng cách kiểm tra các tài liệu discovery không tổng hợp từ peer của tất cả các peer API server. Sau đó, _handling API server_ sẽ proxy yêu cầu tới một trong các peer kube-apiserver phù hợp có nhận biết tài nguyên được yêu cầu.

* Nếu không có peer nào được biết cho nhóm API / phiên bản / tài nguyên đó, handling API server
  chuyển yêu cầu qua chuỗi xử lý (handler chain) của chính nó và cuối cùng sẽ trả về phản hồi 404 ("Not Found").

* Nếu handling API server đã xác định và chọn được một peer API server, nhưng peer đó không
  phản hồi (vì các lý do như sự cố kết nối mạng, hoặc data race giữa thời điểm nhận yêu cầu
  và thời điểm controller đăng ký thông tin của peer vào control plane), thì handling
  API server sẽ trả về lỗi 503 ("Service Unavailable").
