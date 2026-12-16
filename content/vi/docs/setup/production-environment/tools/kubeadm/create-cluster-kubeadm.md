---
title: Tạo một cluster bằng kubeadm
content_type: task
weight: 30
---

<!-- overview -->

<img src="/images/kubeadm-stacked-color.png" align="right" width="150px"></img>
Với `kubeadm`, bạn có thể tạo một cluster Kubernetes tối thiểu khả dụng (minimum viable) tuân theo các thực hành tốt nhất.
Thực tế, bạn có thể dùng `kubeadm` để thiết lập một cluster vượt qua
[các bài kiểm tra Kubernetes Conformance](/blog/2017/10/software-conformance-certification/).
`kubeadm` cũng hỗ trợ các chức năng khác trong vòng đời cluster, như
[bootstrap token](/docs/reference/access-authn-authz/bootstrap-tokens/) và nâng cấp cluster.

Công cụ `kubeadm` phù hợp nếu bạn cần:

- Một cách đơn giản để thử Kubernetes, có thể là lần đầu tiên của bạn.
- Một cách để người dùng hiện tại tự động hóa việc thiết lập cluster và kiểm thử ứng dụng của họ.
- Một thành phần nền tảng trong các công cụ hệ sinh thái và/hoặc công cụ cài đặt khác
  có phạm vi rộng hơn.

Bạn có thể cài đặt và dùng `kubeadm` trên nhiều loại máy: laptop, một
nhóm máy chủ cloud, Raspberry Pi, và nhiều loại khác. Dù bạn triển khai lên
cloud hay on-premises, bạn đều có thể tích hợp `kubeadm` vào các hệ thống provisioning
như Ansible hoặc Terraform.

## {{% heading "prerequisites" %}}

Để làm theo hướng dẫn này, bạn cần:

- Một hoặc nhiều máy chạy hệ điều hành Linux tương thích deb/rpm; ví dụ: Ubuntu hoặc CentOS.
- 2 GiB RAM trở lên cho mỗi máy--ít hơn sẽ để lại rất ít chỗ cho các ứng dụng của bạn.
- Ít nhất 2 CPU trên máy mà bạn dùng làm node control-plane.
- Kết nối mạng đầy đủ giữa tất cả các máy trong cluster. Bạn có thể dùng mạng
  công cộng hoặc mạng riêng.

Bạn cũng cần dùng một phiên bản `kubeadm` có thể triển khai phiên bản
Kubernetes mà bạn muốn dùng cho cluster mới.

[Chính sách hỗ trợ phiên bản và version skew của Kubernetes](/releases/version-skew-policy/#supported-versions)
áp dụng cho `kubeadm` cũng như cho Kubernetes nói chung.
Hãy xem chính sách đó để biết những phiên bản Kubernetes và `kubeadm`
nào được hỗ trợ. Trang này được viết cho Kubernetes {{< param "version" >}}.

Trạng thái tính năng tổng thể của công cụ `kubeadm` là General Availability (GA). Một số tính năng con
vẫn đang được phát triển tích cực. Cách triển khai việc tạo cluster có thể thay đổi
đôi chút khi công cụ phát triển, nhưng nhìn chung cách triển khai sẽ khá ổn định.

{{< note title="Lưu ý" >}}
Mọi lệnh thuộc `kubeadm alpha`, theo định nghĩa, chỉ được hỗ trợ ở mức alpha.
{{< /note >}}

<!-- steps -->

## Mục tiêu

* Cài đặt một cluster Kubernetes với một control-plane duy nhất
* Cài đặt một Pod network trên cluster để các Pod có thể
  giao tiếp với nhau

## Hướng dẫn

### Chuẩn bị các host

#### Cài đặt thành phần

Cài một {{< glossary_tooltip term_id="container-runtime" text="container runtime" >}}
và kubeadm trên tất cả các host. Để xem hướng dẫn chi tiết và các điều kiện tiên quyết khác, xem
[Cài đặt kubeadm](/docs/setup/production-environment/tools/kubeadm/install-kubeadm/).

{{< note title="Lưu ý" >}}
Nếu bạn đã cài kubeadm, hãy xem hai bước đầu của tài liệu
[Nâng cấp các node Linux](/docs/tasks/administer-cluster/kubeadm/upgrading-linux-nodes)
để biết cách nâng cấp kubeadm.

Khi bạn nâng cấp, kubelet khởi động lại sau mỗi vài giây vì nó chờ trong một crashloop để
kubeadm cho biết cần làm gì. Crashloop này là điều bình thường và được dự kiến.
Sau khi bạn khởi tạo control-plane, kubelet sẽ chạy bình thường.
{{< /note >}}

#### Thiết lập mạng

Giống như các thành phần Kubernetes khác, kubeadm cố gắng tìm một IP dùng được trên
các giao diện mạng gắn với default gateway của một host. IP đó
sau đó được dùng để quảng bá (advertise) và/hoặc lắng nghe (listen) của một thành phần.

Để biết IP này trên một host Linux, bạn có thể dùng:

```shell
ip route show # Look for a line starting with "default via"
```

{{< note title="Lưu ý" >}}
Nếu host có từ hai default gateway trở lên, một thành phần Kubernetes sẽ
cố dùng default gateway đầu tiên mà nó gặp có địa chỉ IP global unicast phù hợp.
Khi đưa ra lựa chọn này, thứ tự chính xác của các gateway có thể khác nhau giữa các
hệ điều hành và phiên bản kernel khác nhau.
{{< /note >}}

Các thành phần Kubernetes không nhận giao diện mạng tùy chỉnh làm một tùy chọn,
vì vậy một địa chỉ IP tùy chỉnh phải được truyền dưới dạng flag cho tất cả các instance của thành phần
cần cấu hình tùy chỉnh như vậy.

{{< note title="Lưu ý" >}}
Nếu host không có default gateway và không truyền địa chỉ IP tùy chỉnh
cho một thành phần Kubernetes, thành phần đó có thể thoát với lỗi.
{{< /note >}}

Để cấu hình địa chỉ advertise của API server cho các node control plane được tạo bằng cả
`init` và `join`, bạn có thể dùng flag `--apiserver-advertise-address`.
Tốt hơn, bạn nên đặt tùy chọn này trong [kubeadm API](/docs/reference/config-api/kubeadm-config.v1beta4)
dưới dạng `InitConfiguration.localAPIEndpoint` và `JoinConfiguration.controlPlane.localAPIEndpoint`.

Với kubelet trên tất cả các node, bạn có thể truyền tùy chọn `--node-ip` trong
`.nodeRegistration.kubeletExtraArgs` bên trong tệp cấu hình kubeadm
(`InitConfiguration` hoặc `JoinConfiguration`).

Với dual-stack, xem
[Hỗ trợ dual-stack với kubeadm](/docs/setup/production-environment/tools/kubeadm/dual-stack-support).

Các địa chỉ IP bạn gán cho các thành phần control plane trở thành một phần của trường subject alternative name
trong các chứng chỉ X.509 của chúng. Thay đổi các địa chỉ IP này đòi hỏi phải
ký chứng chỉ mới và khởi động lại các thành phần bị ảnh hưởng để thay đổi trong
các tệp chứng chỉ được áp dụng. Xem
[Gia hạn chứng chỉ thủ công](/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#manual-certificate-renewal)
để biết thêm chi tiết về chủ đề này.

{{< warning title="Cảnh báo" >}}
Dự án Kubernetes không khuyến nghị cách tiếp cận này (cấu hình tất cả các instance của thành phần
với địa chỉ IP tùy chỉnh). Thay vào đó, những người duy trì Kubernetes khuyến nghị thiết lập mạng của host
sao cho IP của default gateway là IP mà các thành phần Kubernetes tự động phát hiện và sử dụng.
Trên các node Linux, bạn có thể dùng các lệnh như `ip route` để cấu hình mạng; hệ điều hành của bạn
cũng có thể cung cấp các công cụ quản lý mạng cấp cao hơn. Nếu default gateway của node
là một địa chỉ IP công cộng, bạn nên cấu hình lọc gói tin hoặc các biện pháp bảo mật khác để
bảo vệ các node và cluster của bạn.
{{< /warning >}}

### Chuẩn bị các container image cần thiết

Bước này là tùy chọn và chỉ áp dụng nếu bạn muốn `kubeadm init` và `kubeadm join`
không tải các container image mặc định được lưu trữ tại `registry.k8s.io`.

Kubeadm có các lệnh giúp bạn pull trước các image cần thiết
khi tạo cluster mà các node không có kết nối Internet.
Xem [Chạy kubeadm không có kết nối Internet](/docs/reference/setup-tools/kubeadm/kubeadm-init#without-internet-connection)
để biết thêm chi tiết.

Kubeadm cho phép bạn dùng một image repository tùy chỉnh cho các image cần thiết.
Xem [Dùng image tùy chỉnh](/docs/reference/setup-tools/kubeadm/kubeadm-init#custom-images)
để biết thêm chi tiết.

### Khởi tạo node control-plane

Node control-plane là máy mà các thành phần control plane chạy trên đó, gồm
{{< glossary_tooltip term_id="etcd" >}} (cơ sở dữ liệu của cluster) và
{{< glossary_tooltip text="API Server" term_id="kube-apiserver" >}}
(mà công cụ dòng lệnh {{< glossary_tooltip text="kubectl" term_id="kubectl" >}}
giao tiếp với).

1. (Khuyến nghị) Nếu bạn có kế hoạch nâng cấp cluster `kubeadm` với một control-plane duy nhất này
   lên [high availability](/docs/setup/production-environment/tools/kubeadm/high-availability/),
   bạn nên chỉ định `--control-plane-endpoint` để đặt endpoint dùng chung cho tất cả các node control-plane.
   Endpoint như vậy có thể là một tên DNS hoặc một địa chỉ IP của load-balancer.
1. Chọn một Pod network add-on, và kiểm tra xem nó có yêu cầu truyền đối số nào cho
   `kubeadm init` hay không. Tùy vào nhà cung cấp bên thứ ba bạn chọn,
   bạn có thể cần đặt `--pod-network-cidr` thành một giá trị riêng của nhà cung cấp. Xem [Cài đặt một Pod network add-on](#pod-network).
1. (Tùy chọn) `kubeadm` cố gắng phát hiện container runtime bằng một danh sách các endpoint
   phổ biến. Để dùng container runtime khác, hoặc nếu có nhiều hơn một runtime được cài trên
   node đã provision, hãy chỉ định đối số `--cri-socket` cho `kubeadm`. Xem
   [Cài đặt một runtime](/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#installing-runtime).

Để khởi tạo node control-plane, chạy:

```bash
kubeadm init <args>
```

### Lưu ý về apiserver-advertise-address và ControlPlaneEndpoint

Trong khi `--apiserver-advertise-address` có thể dùng để đặt địa chỉ được quảng bá cho API server của
node control-plane cụ thể này, `--control-plane-endpoint` có thể dùng để đặt endpoint dùng chung
cho tất cả các node control-plane.

`--control-plane-endpoint` cho phép cả địa chỉ IP và tên DNS có thể ánh xạ tới địa chỉ IP.
Vui lòng liên hệ quản trị viên mạng của bạn để đánh giá các giải pháp khả thi cho việc ánh xạ như vậy.

Đây là một ví dụ ánh xạ:

```
192.168.0.102 cluster-endpoint
```

Trong đó `192.168.0.102` là địa chỉ IP của node này và `cluster-endpoint` là một tên DNS tùy chỉnh ánh xạ tới IP này.
Điều này cho phép bạn truyền `--control-plane-endpoint=cluster-endpoint` cho `kubeadm init` và truyền cùng tên DNS đó cho
`kubeadm join`. Sau này bạn có thể sửa `cluster-endpoint` để trỏ tới địa chỉ của load-balancer trong một
kịch bản high availability.

Kubeadm không hỗ trợ chuyển một cluster có control plane duy nhất được tạo mà không có `--control-plane-endpoint`
thành một cluster high availability.

### Thông tin thêm

Để biết thêm về các đối số của `kubeadm init`, xem [hướng dẫn tham chiếu kubeadm](/docs/reference/setup-tools/kubeadm/).

Để cấu hình `kubeadm init` bằng tệp cấu hình, xem
[Dùng kubeadm init với tệp cấu hình](/docs/reference/setup-tools/kubeadm/kubeadm-init/#config-file).

Để tùy chỉnh các thành phần control plane, gồm cả việc gán IPv6 tùy chọn cho liveness probe
của các thành phần control plane và etcd server, hãy cung cấp các đối số bổ sung cho từng thành phần như được ghi trong
[đối số tùy chỉnh](/docs/setup/production-environment/tools/kubeadm/control-plane-flags/).

Để cấu hình lại một cluster đã được tạo, xem
[Cấu hình lại một cluster kubeadm](/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure).

Để chạy lại `kubeadm init`, trước tiên bạn phải [gỡ bỏ cluster](#tear-down).

Nếu bạn join một node có kiến trúc khác vào cluster, hãy đảm bảo các DaemonSet đã triển khai
có hỗ trợ container image cho kiến trúc đó.

`kubeadm init` trước tiên chạy một loạt kiểm tra sơ bộ (precheck) để đảm bảo máy
sẵn sàng chạy Kubernetes. Các precheck này hiển thị cảnh báo và thoát khi có lỗi. Sau đó `kubeadm init`
tải xuống và cài đặt các thành phần control plane của cluster. Việc này có thể mất vài phút.
Sau khi hoàn tất, bạn sẽ thấy:

```none
Your Kubernetes control-plane has initialized successfully!

To start using your cluster, you need to run the following as a regular user:

  mkdir -p $HOME/.kube
  sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
  sudo chown $(id -u):$(id -g) $HOME/.kube/config

You should now deploy a Pod network to the cluster.
Run "kubectl apply -f [podnetwork].yaml" with one of the options listed at:
  /docs/concepts/cluster-administration/addons/

You can now join any number of machines by running the following on each node
as root:

  kubeadm join <control-plane-host>:<control-plane-port> --token <token> --discovery-token-ca-cert-hash sha256:<hash>
```

Để kubectl hoạt động với người dùng không phải root, hãy chạy các lệnh sau, chúng
cũng là một phần của kết quả `kubeadm init`:

```bash
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

Ngoài ra, nếu bạn là người dùng `root`, bạn có thể chạy:

```bash
export KUBECONFIG=/etc/kubernetes/admin.conf
```

{{< warning title="Cảnh báo" >}}
Tệp kubeconfig `admin.conf` mà `kubeadm init` tạo ra chứa một chứng chỉ với
`Subject: O = kubeadm:cluster-admins, CN = kubernetes-admin`. Nhóm `kubeadm:cluster-admins`
được gắn (bind) với ClusterRole `cluster-admin` có sẵn.
Không chia sẻ tệp `admin.conf` với bất kỳ ai.

`kubeadm init` tạo thêm một tệp kubeconfig khác là `super-admin.conf`, chứa một chứng chỉ với
`Subject: O = system:masters, CN = kubernetes-super-admin`.
`system:masters` là một nhóm super user dùng trong tình huống khẩn cấp (break-glass), bỏ qua tầng phân quyền (ví dụ RBAC).
Không chia sẻ tệp `super-admin.conf` với bất kỳ ai. Nên chuyển tệp này tới một nơi an toàn.

Xem
[Tạo tệp kubeconfig cho người dùng bổ sung](/docs/tasks/administer-cluster/kubeadm/kubeadm-certs#kubeconfig-additional-users)
để biết cách dùng `kubeadm kubeconfig user` tạo tệp kubeconfig cho người dùng bổ sung.
{{< /warning >}}

Hãy ghi lại lệnh `kubeadm join` mà `kubeadm init` in ra. Bạn
cần lệnh này để [join các node vào cluster](#join-nodes).

Token được dùng để xác thực lẫn nhau giữa node control-plane và các node đang join.
Token ở đây là bí mật. Hãy giữ nó an toàn, vì bất kỳ ai có
token này đều có thể thêm các node đã xác thực vào cluster của bạn. Bạn có thể liệt kê,
tạo và xóa các token này bằng lệnh `kubeadm token`. Xem
[hướng dẫn tham chiếu kubeadm](/docs/reference/setup-tools/kubeadm/kubeadm-token/).

### Cài đặt một Pod network add-on {#pod-network}

{{< caution title="Thận trọng" >}}
Phần này chứa thông tin quan trọng về thiết lập mạng và
thứ tự triển khai.
Hãy đọc kỹ toàn bộ lời khuyên này trước khi tiếp tục.

**Bạn phải triển khai một Pod network add-on dựa trên
{{< glossary_tooltip text="Container Network Interface" term_id="cni" >}}
(CNI) để các Pod có thể giao tiếp với nhau.
DNS của cluster (CoreDNS) sẽ không khởi động trước khi mạng được cài đặt.**

- Lưu ý rằng Pod network của bạn không được chồng lấn với bất kỳ mạng
  host nào: bạn rất có thể gặp sự cố nếu có chồng lấn.
  (Nếu bạn thấy xung đột giữa Pod network mà network plugin ưu tiên và
  một số mạng host của bạn, bạn nên nghĩ ra một khối
  CIDR phù hợp để dùng thay thế, rồi dùng nó trong `kubeadm init` với
  `--pod-network-cidr` và thay thế nó trong YAML của network plugin).

- Theo mặc định, `kubeadm` thiết lập cluster của bạn để dùng và bắt buộc dùng
  [RBAC](/docs/reference/access-authn-authz/rbac/) (kiểm soát truy cập dựa trên
  vai trò).
  Hãy đảm bảo Pod network plugin của bạn hỗ trợ RBAC, và các manifest
  bạn dùng để triển khai nó cũng vậy.

- Nếu bạn muốn dùng IPv6--dù là dual-stack hay mạng chỉ single-stack IPv6--cho cluster,
  hãy đảm bảo Pod network plugin của bạn
  hỗ trợ IPv6.
  Hỗ trợ IPv6 được thêm vào CNI ở [v0.6.0](https://github.com/containernetworking/cni/releases/tag/v0.6.0).

{{< /caution >}}

{{< note title="Lưu ý" >}}
Kubeadm cần trung lập với CNI (CNI agnostic) và việc xác thực các nhà cung cấp CNI nằm ngoài phạm vi kiểm thử e2e hiện tại của chúng tôi.
Nếu bạn gặp sự cố liên quan đến một CNI plugin, bạn nên tạo ticket trong issue
tracker của chính plugin đó thay vì issue tracker của kubeadm hay kubernetes.
{{< /note >}}

Một số dự án bên ngoài cung cấp Pod network cho Kubernetes bằng CNI, trong đó một số cũng
hỗ trợ [Network Policy](/docs/concepts/services-networking/network-policies/).

Xem danh sách các add-on triển khai
[mô hình mạng của Kubernetes](/docs/concepts/cluster-administration/networking/#how-to-implement-the-kubernetes-network-model).

Vui lòng xem trang [Cài đặt Addon](/docs/concepts/cluster-administration/addons/#networking-and-network-policy)
để có danh sách chưa đầy đủ các addon mạng được Kubernetes hỗ trợ.
Bạn có thể cài một Pod network add-on bằng lệnh sau trên
node control-plane hoặc một node có thông tin xác thực kubeconfig:

```bash
kubectl apply -f <add-on.yaml>
```

{{< note title="Lưu ý" >}}
Chỉ một số ít CNI plugin hỗ trợ Windows. Bạn có thể xem thêm chi tiết và hướng dẫn thiết lập
trong [Thêm các node worker Windows](/docs/tasks/administer-cluster/kubeadm/adding-windows-nodes/#network-configuration).
{{< /note >}}

Bạn chỉ có thể cài một Pod network cho mỗi cluster.

Sau khi cài Pod network, bạn có thể xác nhận nó đang hoạt động bằng cách
kiểm tra Pod CoreDNS ở trạng thái `Running` trong kết quả của `kubectl get pods --all-namespaces`.
Và khi Pod CoreDNS đã chạy, bạn có thể tiếp tục bằng việc join các node.

Nếu mạng không hoạt động hoặc CoreDNS không ở trạng thái `Running`, hãy xem
[hướng dẫn khắc phục sự cố](/docs/setup/production-environment/tools/kubeadm/troubleshooting-kubeadm/)
của `kubeadm`.

### Label của node do kubeadm quản lý

Theo mặc định, kubeadm bật admission controller [NodeRestriction](/docs/reference/access-authn-authz/admission-controllers/#noderestriction),
giới hạn những label mà kubelet có thể tự áp dụng khi đăng ký node.
Tài liệu về admission controller nêu rõ những label nào được phép dùng với tùy chọn
`--node-labels` của kubelet.

{{< caution title="Thận trọng" >}}
Do admission controller `NodeRestriction`, bạn **không thể** dùng flag
`--node-labels` của kubelet để áp dụng các label bị hạn chế (như `node-role.kubernetes.io/*`) trong lúc khởi tạo.

Nếu bạn cố thêm các label bị hạn chế bằng flag kubelet này, node sẽ không đăng ký được
với API server.
{{< /caution >}}

Để áp dụng các label này thủ công, bạn phải dùng `kubectl label` sau khi node đã join vào cluster.
Hãy đảm bảo bạn dùng một kubeconfig có đặc quyền, như `/etc/kubernetes/admin.conf` do kubeadm quản lý.

### Cô lập node control plane

Theo mặc định, cluster của bạn sẽ không lập lịch Pod lên các node control plane vì lý do
bảo mật. Nếu bạn muốn có thể lập lịch Pod lên các node control plane,
ví dụ với một cluster Kubernetes chạy trên một máy duy nhất, hãy chạy:

```bash
kubectl taint nodes --all node-role.kubernetes.io/control-plane-
```

Kết quả sẽ trông giống như:

```
node "test-01" untainted
...
```

Lệnh này sẽ gỡ taint `node-role.kubernetes.io/control-plane:NoSchedule`
khỏi mọi node có taint đó, gồm cả các node control plane, nghĩa là
scheduler sẽ có thể lập lịch Pod ở mọi nơi.

Ngoài ra, bạn có thể chạy lệnh sau để gỡ label
[`node.kubernetes.io/exclude-from-external-load-balancers`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-exclude-from-external-load-balancers)
khỏi node control plane, label này loại node đó khỏi danh sách các backend server:

```bash
kubectl label nodes --all node.kubernetes.io/exclude-from-external-load-balancers-
```

### Thêm các node control plane

Xem [Tạo cluster High Availability bằng kubeadm](/docs/setup/production-environment/tools/kubeadm/high-availability/)
để biết các bước tạo một cluster kubeadm high availability bằng cách thêm các node control plane.

### Thêm các node worker {#join-nodes}

Các node worker là nơi các workload của bạn chạy.

Các trang sau hướng dẫn cách thêm node worker Linux và Windows vào cluster bằng
lệnh `kubeadm join`:

* [Thêm các node worker Linux](/docs/tasks/administer-cluster/kubeadm/adding-linux-nodes/)
* [Thêm các node worker Windows](/docs/tasks/administer-cluster/kubeadm/adding-windows-nodes/)

### (Tùy chọn) Điều khiển cluster từ các máy khác ngoài node control-plane

Để kubectl trên một máy tính khác (ví dụ laptop) có thể giao tiếp với
cluster, bạn cần sao chép tệp kubeconfig của quản trị viên từ node control-plane
sang máy làm việc của bạn như sau:

```bash
scp root@<control-plane-host>:/etc/kubernetes/admin.conf .
kubectl --kubeconfig ./admin.conf get nodes
```

{{< note title="Lưu ý" >}}
Ví dụ trên giả định đã bật truy cập SSH cho root. Nếu không phải
như vậy, bạn có thể sao chép tệp `admin.conf` để một người dùng khác truy cập được
và dùng `scp` với người dùng khác đó.

Tệp `admin.conf` cấp cho người dùng đặc quyền _superuser_ trên cluster.
Tệp này nên được dùng một cách tiết kiệm. Với người dùng thông thường, nên
tạo một thông tin xác thực riêng và cấp quyền cho nó. Bạn có thể làm
việc này bằng lệnh `kubeadm kubeconfig user --client-name <CN>`.
Lệnh đó sẽ in ra một tệp KubeConfig tới STDOUT, bạn
nên lưu nó vào một tệp và phân phối cho người dùng của mình. Sau đó, cấp
quyền bằng `kubectl create (cluster)rolebinding`.
{{< /note >}}

### (Tùy chọn) Proxy API Server tới localhost

Nếu bạn muốn kết nối tới API Server từ bên ngoài cluster, bạn có thể dùng
`kubectl proxy`:

```bash
scp root@<control-plane-host>:/etc/kubernetes/admin.conf .
kubectl --kubeconfig ./admin.conf proxy
```

Bây giờ bạn có thể truy cập API Server cục bộ tại `http://localhost:8001/api/v1`

## Dọn dẹp {#tear-down}

Nếu bạn dùng các máy chủ dùng một lần cho cluster, để kiểm thử, bạn có thể
tắt chúng và không cần dọn dẹp thêm. Bạn có thể dùng
`kubectl config delete-cluster` để xóa các tham chiếu cục bộ tới
cluster.

Tuy nhiên, nếu bạn muốn gỡ cluster một cách gọn gàng hơn, trước tiên bạn nên
[drain node](/docs/reference/generated/kubectl/kubectl-commands#drain)
và đảm bảo node đã trống, rồi mới gỡ cấu hình node.

### Gỡ node

Giao tiếp với node control-plane bằng thông tin xác thực phù hợp, chạy:

```bash
kubectl drain <node name> --delete-emptydir-data --force --ignore-daemonsets
```

Trước khi gỡ node, hãy đặt lại trạng thái do `kubeadm` cài đặt:

```bash
kubeadm reset
```

Quá trình reset không đặt lại hoặc dọn các quy tắc iptables hay bảng IPVS.
Nếu muốn đặt lại iptables, bạn phải làm thủ công:

```bash
iptables -F && iptables -t nat -F && iptables -t mangle -F && iptables -X
```

Nếu muốn đặt lại các bảng IPVS, bạn phải chạy lệnh sau:

```bash
ipvsadm -C
```

Bây giờ hãy gỡ node:

```bash
kubectl delete node <node name>
```

Nếu muốn bắt đầu lại, hãy chạy `kubeadm init` hoặc `kubeadm join` với các
đối số phù hợp.

### Dọn dẹp control plane

Bạn có thể dùng `kubeadm reset` trên host control plane để kích hoạt việc dọn dẹp
theo hướng nỗ lực tối đa (best-effort).

Xem tài liệu tham chiếu [`kubeadm reset`](/docs/reference/setup-tools/kubeadm/kubeadm-reset/)
để biết thêm về lệnh con này và các tùy chọn của nó.

## Chính sách version skew {#version-skew-policy}

Mặc dù kubeadm cho phép version skew với một số thành phần mà nó quản lý, bạn nên
đảm bảo phiên bản kubeadm khớp với phiên bản của các thành phần control plane, kube-proxy và kubelet.

### Skew của kubeadm so với phiên bản Kubernetes

kubeadm có thể dùng với các thành phần Kubernetes cùng phiên bản với kubeadm
hoặc cũ hơn một phiên bản. Bạn có thể chỉ định phiên bản Kubernetes cho kubeadm bằng
flag `--kubernetes-version` của `kubeadm init` hoặc trường
[`ClusterConfiguration.kubernetesVersion`](/docs/reference/config-api/kubeadm-config.v1beta4/)
khi dùng `--config`. Tùy chọn này sẽ kiểm soát phiên bản
của kube-apiserver, kube-controller-manager, kube-scheduler và kube-proxy.

Ví dụ:

* kubeadm ở phiên bản {{< skew currentVersion >}}
* `kubernetesVersion` phải ở phiên bản {{< skew currentVersion >}} hoặc {{< skew currentVersionAddMinor -1 >}}

### Skew của kubeadm so với kubelet

Tương tự phiên bản Kubernetes, kubeadm có thể dùng với phiên bản kubelet
cùng phiên bản với kubeadm hoặc cũ hơn ba phiên bản.

Ví dụ:

* kubeadm ở phiên bản {{< skew currentVersion >}}
* kubelet trên host phải ở phiên bản {{< skew currentVersion >}}, {{< skew currentVersionAddMinor -1 >}},
  {{< skew currentVersionAddMinor -2 >}} hoặc {{< skew currentVersionAddMinor -3 >}}

### Skew của kubeadm so với kubeadm

Có một số hạn chế về cách các lệnh kubeadm có thể thao tác trên các node hiện có hoặc toàn bộ cluster
do kubeadm quản lý.

Nếu các node mới được join vào cluster, binary kubeadm dùng cho `kubeadm join` phải khớp với
phiên bản kubeadm gần nhất đã dùng để tạo cluster bằng `kubeadm init` hoặc để nâng cấp
chính node đó bằng `kubeadm upgrade`. Các quy tắc tương tự áp dụng cho các lệnh kubeadm còn lại,
trừ `kubeadm upgrade`.

Ví dụ với `kubeadm join`:

* Phiên bản kubeadm {{< skew currentVersion >}} đã được dùng để tạo cluster bằng `kubeadm init`
* Các node join phải dùng binary kubeadm ở phiên bản {{< skew currentVersion >}}

Các node đang được nâng cấp phải dùng phiên bản kubeadm có cùng phiên bản MINOR
hoặc mới hơn một phiên bản MINOR so với phiên bản kubeadm dùng để quản lý
node.

Ví dụ với `kubeadm upgrade`:

* Phiên bản kubeadm {{< skew currentVersionAddMinor -1 >}} đã được dùng để tạo hoặc nâng cấp node
* Phiên bản kubeadm dùng để nâng cấp node phải là {{< skew currentVersionAddMinor -1 >}}
  hoặc {{< skew currentVersion >}}

Để tìm hiểu thêm về version skew giữa các thành phần Kubernetes khác nhau, xem
[Chính sách Version Skew](/releases/version-skew-policy/).

## Hạn chế {#limitations}

### Khả năng chịu lỗi của cluster {#resilience}

Cluster được tạo ở đây có một node control-plane duy nhất, với một cơ sở dữ liệu etcd duy nhất
chạy trên đó. Điều này có nghĩa là nếu node control-plane gặp sự cố, cluster của bạn có thể mất
dữ liệu và có thể phải tạo lại từ đầu.

Cách khắc phục:

* Thường xuyên [sao lưu etcd](https://etcd.io/docs/v3.5/op-guide/recovery/).
  Thư mục dữ liệu etcd do kubeadm cấu hình nằm ở `/var/lib/etcd` trên node control-plane.

* Dùng nhiều node control-plane. Bạn có thể đọc
  [Các lựa chọn cho topology High Availability](/docs/setup/production-environment/tools/kubeadm/ha-topology/) để chọn một
  topology cluster cung cấp [high availability](/docs/setup/production-environment/tools/kubeadm/high-availability/).

### Tương thích nền tảng {#multi-platform}

Các gói deb/rpm và binary của kubeadm được build cho amd64, arm (32-bit), arm64, ppc64le và s390x
theo [đề xuất multi-platform](https://git.k8s.io/design-proposals-archive/multi-platform.md).

Các container image đa nền tảng cho control plane và addon cũng được hỗ trợ từ v1.12.

Chỉ một số nhà cung cấp mạng cung cấp giải pháp cho mọi nền tảng. Vui lòng xem danh sách
các nhà cung cấp mạng ở trên hoặc tài liệu của từng nhà cung cấp để biết nhà cung cấp đó
có hỗ trợ nền tảng bạn chọn hay không.

## Khắc phục sự cố {#troubleshooting}

Nếu gặp khó khăn với kubeadm, vui lòng xem
[tài liệu khắc phục sự cố](/docs/setup/production-environment/tools/kubeadm/troubleshooting-kubeadm/) của chúng tôi.

<!-- discussion -->

## {{% heading "whatsnext" %}}

* Xác minh cluster của bạn đang chạy đúng với [Sonobuoy](https://github.com/heptio/sonobuoy)
* <a id="lifecycle" />Xem [Nâng cấp các cluster kubeadm](/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
  để biết chi tiết về nâng cấp cluster bằng `kubeadm`.
* Tìm hiểu về cách dùng nâng cao của `kubeadm` trong [tài liệu tham chiếu kubeadm](/docs/reference/setup-tools/kubeadm/)
* Tìm hiểu thêm về [các khái niệm](/docs/concepts/) của Kubernetes và [`kubectl`](/docs/reference/kubectl/).
* Xem trang [Mạng cluster](/docs/concepts/cluster-administration/networking/) để có danh sách
  Pod network add-on đầy đủ hơn.
* <a id="other-addons" />Xem [danh sách add-on](/docs/concepts/cluster-administration/addons/) để
  khám phá các add-on khác, gồm các công cụ ghi log, giám sát, network policy, trực quan hóa &amp;
  điều khiển cluster Kubernetes của bạn.
* Cấu hình cách cluster xử lý log cho các sự kiện của cluster và từ
  các ứng dụng chạy trong Pod.
  Xem [Kiến trúc Logging](/docs/concepts/cluster-administration/logging/) để có
  cái nhìn tổng quan về những gì liên quan.

### Phản hồi {#feedback}

* Với lỗi (bug), truy cập [kubeadm GitHub issue tracker](https://github.com/kubernetes/kubeadm/issues)
* Để được hỗ trợ, truy cập kênh Slack
  [#kubeadm](https://kubernetes.slack.com/messages/kubeadm/)
* Kênh Slack phát triển chung của SIG Cluster Lifecycle:
  [#sig-cluster-lifecycle](https://kubernetes.slack.com/messages/sig-cluster-lifecycle/)
* [Thông tin SIG](https://github.com/kubernetes/community/tree/main/sig-cluster-lifecycle#readme) của SIG Cluster Lifecycle
* Mailing list của SIG Cluster Lifecycle:
  [kubernetes-sig-cluster-lifecycle](https://groups.google.com/forum/#!forum/kubernetes-sig-cluster-lifecycle)
