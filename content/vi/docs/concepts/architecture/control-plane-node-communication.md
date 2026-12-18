---
reviewers:
- dchen1107
- liggitt
title: Giao tiếp giữa Node và Control Plane
content_type: concept
weight: 20
aliases:
- master-node-communication
---

<!-- overview -->

Tài liệu này liệt kê các đường giao tiếp giữa {{< glossary_tooltip term_id="kube-apiserver" text="API server" >}}
và {{< glossary_tooltip text="cluster" term_id="cluster" length="all" >}} Kubernetes.
Mục đích là giúp người dùng tùy chỉnh bản cài đặt của họ để tăng cường bảo mật cấu hình mạng
sao cho cluster có thể chạy trên một mạng không tin cậy (hoặc trên các địa chỉ IP công khai hoàn toàn của một cloud
provider).

<!-- body -->

## Từ Node tới Control Plane {#node-to-control-plane}

Kubernetes sử dụng mô hình API "hub-and-spoke". Mọi kết nối API từ các node (hoặc các pod chạy trên chúng)
đều kết thúc tại API server. Không có thành phần nào khác của control plane được thiết kế để mở
dịch vụ từ xa. API server được cấu hình để lắng nghe các kết nối từ xa trên một cổng HTTPS an toàn
(thường là 443) với một hoặc nhiều hình thức
[xác thực (authentication)](/docs/reference/access-authn-authz/authentication/) phía client được bật.
Một hoặc nhiều hình thức [ủy quyền (authorization)](/docs/reference/access-authn-authz/authorization/) nên được
bật, đặc biệt nếu [yêu cầu ẩn danh](/docs/reference/access-authn-authz/authentication/#anonymous-requests)
hoặc [service account token](/docs/reference/access-authn-authz/authentication/#service-account-tokens)
được cho phép.

Các node nên được cấp phát {{< glossary_tooltip text="chứng chỉ" term_id="certificate" >}} gốc công khai của cluster để chúng có thể
kết nối an toàn tới API server cùng với thông tin xác thực client hợp lệ. Một cách tiếp cận tốt là
thông tin xác thực client cung cấp cho kubelet ở dạng chứng chỉ client. Xem
[kubelet TLS bootstrapping](/docs/reference/access-authn-authz/kubelet-tls-bootstrapping/)
để tự động cấp phát chứng chỉ client cho kubelet.

Các {{< glossary_tooltip text="Pod" term_id="pod" >}} muốn kết nối tới API server có thể thực hiện an toàn bằng cách tận dụng service account sao cho
Kubernetes tự động chèn chứng chỉ gốc công khai và một bearer token hợp lệ
vào pod khi nó được khởi tạo.
Service `kubernetes` (trong namespace `default`) được cấu hình với một địa chỉ IP ảo được
chuyển hướng (thông qua `{{< glossary_tooltip text="kube-proxy" term_id="kube-proxy" >}}`) tới điểm cuối HTTPS trên API server.

Các thành phần của control plane cũng giao tiếp với API server qua cổng an toàn này.

Nhờ vậy, chế độ hoạt động mặc định cho các kết nối từ node và pod chạy trên
node tới control plane được bảo mật sẵn và có thể chạy trên các mạng không tin cậy và/hoặc mạng công khai.

## Từ Control plane tới node {#control-plane-to-node}

Có hai đường giao tiếp chính từ control plane (API server) tới các node.
Đường thứ nhất là từ API server tới tiến trình {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} chạy trên mỗi node trong cluster.
Đường thứ hai là từ API server tới bất kỳ node, pod hoặc service nào thông qua chức năng _proxy_
của API server.

### Từ API server tới kubelet {#api-server-to-kubelet}

Các kết nối từ API server tới kubelet được dùng để:

* Lấy log cho các pod.
* Gắn (attach, thường thông qua `kubectl`) vào các pod đang chạy.
* Cung cấp chức năng chuyển tiếp cổng (port-forwarding) của kubelet.

Các kết nối này kết thúc tại điểm cuối HTTPS của kubelet. Theo mặc định, API server không
xác minh chứng chỉ máy chủ (serving certificate) của kubelet, điều này khiến kết nối dễ bị tấn công xen giữa (man-in-the-middle)
và **không an toàn** khi chạy trên các mạng không tin cậy và/hoặc mạng công khai.

Để xác minh kết nối này, hãy dùng cờ `--kubelet-certificate-authority` để cung cấp cho API
server một gói chứng chỉ gốc dùng để xác minh chứng chỉ máy chủ của kubelet.

Nếu không thể làm vậy, hãy dùng [đường hầm SSH](#ssh-tunnels) giữa API server và kubelet nếu
cần để tránh kết nối qua
mạng không tin cậy hoặc mạng công khai.


Cuối cùng, [xác thực và/hoặc ủy quyền Kubelet](/docs/reference/access-authn-authz/kubelet-authn-authz/)
nên được bật để bảo mật API của kubelet.

### Từ API server tới các node, pod và service {#api-server-to-nodes-pods-and-services}

Các kết nối từ API server tới một node, pod hoặc service mặc định là kết nối HTTP thuần túy
và do đó không được xác thực cũng như không được mã hóa. Chúng có thể chạy qua kết nối HTTPS an toàn
bằng cách thêm tiền tố `https:` vào tên node, pod hoặc service trong URL API, nhưng chúng sẽ không
xác thực chứng chỉ do điểm cuối HTTPS cung cấp và cũng không cung cấp thông tin xác thực client. Vì vậy
mặc dù kết nối được mã hóa, nó không đảm bảo tính toàn vẹn. Những kết nối này
**hiện không an toàn** để chạy trên các mạng không tin cậy hoặc mạng công khai.

### Đường hầm SSH {#ssh-tunnels}

Kubernetes hỗ trợ [đường hầm SSH](https://www.ssh.com/academy/ssh/tunneling) để bảo vệ các đường giao tiếp từ control plane tới các node. Trong cấu hình
này, API server khởi tạo một đường hầm SSH tới mỗi node trong cluster (kết nối tới
máy chủ SSH lắng nghe trên cổng 22) và truyền toàn bộ lưu lượng hướng tới kubelet, node, pod hoặc
service qua đường hầm đó.
Đường hầm này đảm bảo rằng lưu lượng không bị lộ ra ngoài mạng nơi các node đang
chạy.

{{< note >}}
Đường hầm SSH hiện đã deprecated, vì vậy bạn không nên chọn sử dụng chúng trừ khi bạn biết rõ mình
đang làm gì. [Konnectivity service](#konnectivity-service) là giải pháp thay thế cho
kênh giao tiếp này.
{{< /note >}}

### Konnectivity service {#konnectivity-service}

{{< feature-state for_k8s_version="v1.18" state="beta" >}}

Là giải pháp thay thế cho đường hầm SSH, Konnectivity service cung cấp proxy ở tầng TCP cho
giao tiếp từ control plane tới cluster. Konnectivity service gồm hai phần:
Konnectivity server trong mạng control plane và các Konnectivity agent trong mạng của các node.
Các Konnectivity agent chủ động khởi tạo kết nối tới Konnectivity server và duy trì các kết nối mạng đó.
Sau khi bật Konnectivity service, toàn bộ lưu lượng từ control plane tới các node đều đi qua các
kết nối này.

Làm theo [hướng dẫn Konnectivity service](/docs/tasks/extend-kubernetes/setup-konnectivity/) để thiết lập
Konnectivity service trong cluster của bạn.

## {{% heading "whatsnext" %}}

* Đọc về [các thành phần của control plane Kubernetes](/docs/concepts/architecture/#control-plane-components)
* Tìm hiểu thêm về [mô hình Hub and Spoke](https://book.kubebuilder.io/multiversion-tutorial/conversion-concepts.html#hubs-spokes-and-other-wheel-metaphors)
* Tìm hiểu cách [Bảo mật một Cluster](/docs/tasks/administer-cluster/securing-a-cluster/) 
* Tìm hiểu thêm về [Kubernetes API](/docs/concepts/overview/kubernetes-api/)
* [Thiết lập Konnectivity service](/docs/tasks/extend-kubernetes/setup-konnectivity/)
* [Sử dụng Port Forwarding để truy cập ứng dụng trong Cluster](/docs/tasks/access-application-cluster/port-forward-access-application-cluster/)
* Tìm hiểu cách [Lấy log cho Pod](/docs/tasks/debug/debug-application/debug-running-pod/#examine-pod-logs), [sử dụng kubectl port-forward](/docs/tasks/access-application-cluster/port-forward-access-application-cluster/#forward-a-local-port-to-a-port-on-the-pod)
