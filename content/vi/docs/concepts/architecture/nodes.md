---
reviewers:
- caesarxuchao
- dchen1107
title: Nodes
api_metadata:
- apiVersion: "v1"
  kind: "Node"
content_type: concept
weight: 10
---

<!-- overview -->

Kubernetes chạy {{< glossary_tooltip text="workload" term_id="workload" >}} của bạn
bằng cách đặt các {{< glossary_tooltip text="container" term_id="container" >}} vào trong các Pod để chạy trên các _Node_.
Một node có thể là máy ảo hoặc máy vật lý, tùy thuộc vào cluster. Mỗi node
được quản lý bởi
{{< glossary_tooltip text="control plane" term_id="control-plane" >}}
và chứa các dịch vụ cần thiết để chạy
{{< glossary_tooltip text="Pod" term_id="pod" >}}.

Thông thường bạn có nhiều node trong một cluster; trong môi trường học tập hoặc có tài nguyên hạn chế,
bạn có thể chỉ có một node duy nhất.

Các [thành phần](/docs/concepts/architecture/#node-components) trên một node bao gồm
{{< glossary_tooltip text="kubelet" term_id="kubelet" >}}, một
{{< glossary_tooltip text="container runtime" term_id="container-runtime" >}}, và
{{< glossary_tooltip text="kube-proxy" term_id="kube-proxy" >}}.

<!-- body -->

## Quản lý {#management}

Có hai cách chính để thêm Node vào
{{< glossary_tooltip text="API server" term_id="kube-apiserver" >}}:

1. kubelet trên một node tự đăng ký với control plane
2. Bạn (hoặc một người dùng khác) thêm thủ công một đối tượng Node

Sau khi bạn tạo một {{< glossary_tooltip text="đối tượng" term_id="object" >}} Node,
hoặc kubelet trên node tự đăng ký, control plane sẽ kiểm tra xem đối tượng Node mới
có hợp lệ hay không. Ví dụ, nếu bạn thử tạo một Node từ tệp manifest JSON sau:

```json
{
  "kind": "Node",
  "apiVersion": "v1",
  "metadata": {
    "name": "10.240.79.157",
    "labels": {
      "name": "my-first-k8s-node"
    }
  }
}
```

Kubernetes tạo một đối tượng Node bên trong hệ thống (bản biểu diễn). Kubernetes kiểm tra
xem có một kubelet nào đã đăng ký với API server khớp với trường `metadata.name`
của Node hay không. Nếu node khỏe mạnh (tức là tất cả các dịch vụ cần thiết đều đang chạy),
thì nó đủ điều kiện để chạy Pod. Ngược lại, node đó sẽ bị bỏ qua trong mọi hoạt động của cluster
cho đến khi nó trở nên khỏe mạnh.

{{< note >}}
Kubernetes giữ lại đối tượng cho Node không hợp lệ và tiếp tục kiểm tra xem
nó có trở nên khỏe mạnh hay không.

Bạn, hoặc một {{< glossary_tooltip term_id="controller" text="controller">}}, phải xóa tường minh
đối tượng Node đó để dừng việc kiểm tra sức khỏe này.
{{< /note >}}

Tên của một đối tượng Node phải là một
[tên miền phụ DNS](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ.

### Tính duy nhất của tên Node {#node-name-uniqueness}

[Tên](/docs/concepts/overview/working-with-objects/names#names) định danh cho một Node. Hai Node
không thể có cùng tên tại cùng một thời điểm. Kubernetes cũng giả định rằng một tài nguyên có cùng
tên là cùng một đối tượng. Trong trường hợp của Node, hệ thống ngầm giả định rằng một thực thể sử dụng
cùng tên sẽ có cùng trạng thái (ví dụ: cấu hình mạng, nội dung ổ đĩa gốc) và các thuộc tính như
label của node. Điều này có thể dẫn đến sự không nhất quán nếu một thực thể bị sửa đổi mà không đổi tên.
Nếu Node cần được thay thế hoặc cập nhật đáng kể, đối tượng Node hiện có cần được
xóa khỏi API server trước rồi mới thêm lại sau khi cập nhật.

### Tự đăng ký của Node {#self-registration-of-nodes}

Khi cờ kubelet `--register-node` là true (mặc định), kubelet sẽ cố gắng
tự đăng ký với API server. Đây là mô hình được khuyến nghị và được sử dụng bởi hầu hết các bản phân phối.

Để tự đăng ký, kubelet được khởi chạy với các tùy chọn sau:

- `--kubeconfig` - Đường dẫn tới thông tin xác thực để tự xác thực với API server.
- `--cloud-provider` - Cách giao tiếp với {{< glossary_tooltip text="cloud provider" term_id="cloud-provider" >}}
  để đọc metadata về chính nó.
- `--register-node` - Tự động đăng ký với API server.
- `--register-with-taints` - Đăng ký node với danh sách các
  {{< glossary_tooltip text="taint" term_id="taint" >}} được cung cấp (phân tách bằng dấu phẩy `<key>=<value>:<effect>`).

  Không có tác dụng nếu `register-node` là false.
- `--node-ip` - Danh sách tùy chọn các địa chỉ IP cho node, phân tách bằng dấu phẩy.
  Bạn chỉ có thể chỉ định một địa chỉ duy nhất cho mỗi họ địa chỉ (address family).
  Ví dụ, trong một cluster IPv4 single-stack, bạn đặt giá trị này thành địa chỉ IPv4 mà
  kubelet nên sử dụng cho node.
  Xem [cấu hình IPv4/IPv6 dual-stack](/docs/concepts/services-networking/dual-stack/#configure-ipv4-ipv6-dual-stack)
  để biết chi tiết về việc chạy cluster dual-stack.

  Nếu bạn không cung cấp tham số này, kubelet sẽ sử dụng địa chỉ IPv4 mặc định của node nếu có;
  nếu node không có địa chỉ IPv4 nào thì kubelet sẽ sử dụng địa chỉ IPv6 mặc định của node.
- `--node-labels` - Các {{< glossary_tooltip text="label" term_id="label" >}} cần thêm khi đăng ký node
  vào cluster (xem các giới hạn về label được thực thi bởi
  [admission plugin NodeRestriction](/docs/reference/access-authn-authz/admission-controllers/#noderestriction)).
- `--node-status-update-frequency` - Chỉ định tần suất kubelet gửi trạng thái node lên API server.

Khi [chế độ ủy quyền Node](/docs/reference/access-authn-authz/node/) và
[admission plugin NodeRestriction](/docs/reference/access-authn-authz/admission-controllers/#noderestriction)
được bật, các kubelet chỉ được ủy quyền để tạo/sửa đổi tài nguyên Node của chính chúng.

{{< note >}}
Như đã đề cập trong phần [Tính duy nhất của tên Node](#node-name-uniqueness),
khi cần cập nhật cấu hình Node, thực hành tốt nhất là đăng ký lại
node với API server. Ví dụ, nếu kubelet được khởi động lại với
một tập `--node-labels` mới nhưng vẫn dùng cùng tên Node, thay đổi sẽ
không có hiệu lực, vì label chỉ được thiết lập (hoặc sửa đổi) khi Node đăng ký với API server.

Các Pod đã được lập lịch trên Node có thể hoạt động sai lệch hoặc gây sự cố nếu cấu hình Node
bị thay đổi khi khởi động lại kubelet. Ví dụ, một Pod đang chạy
có thể bị taint theo các label mới gán cho Node, trong khi các Pod khác
không tương thích với Pod đó lại được lập lịch dựa trên label mới này.
Việc đăng ký lại Node đảm bảo tất cả các Pod sẽ được drain và
lập lịch lại đúng cách.
{{< /note >}}

### Quản trị Node thủ công {#manual-node-administration}

Bạn có thể tạo và sửa đổi các đối tượng Node bằng
{{< glossary_tooltip text="kubectl" term_id="kubectl" >}}.

Khi bạn muốn tạo đối tượng Node thủ công, hãy đặt cờ kubelet `--register-node=false`.

Bạn có thể sửa đổi các đối tượng Node bất kể thiết lập của `--register-node`.
Ví dụ, bạn có thể gán label trên một Node hiện có hoặc đánh dấu nó không thể lập lịch (unschedulable).

Bạn có thể đặt vai trò (role) tùy chọn cho các node bằng cách thêm một hoặc nhiều label `node-role.kubernetes.io/<role>: <role>` vào node, trong đó các ký tự của `<role>`
tuân theo các quy tắc [cú pháp](/docs/concepts/overview/working-with-objects/labels/#syntax-and-character-set) cho label.

Kubernetes bỏ qua giá trị label của vai trò node; theo quy ước, bạn có thể đặt giá trị giống với chuỗi bạn dùng cho vai trò node trong khóa label.

Bạn có thể sử dụng label trên Node kết hợp với node selector trên Pod để kiểm soát
việc lập lịch. Ví dụ, bạn có thể ràng buộc một Pod chỉ đủ điều kiện chạy trên
một tập con các node hiện có.

Đánh dấu một node là không thể lập lịch sẽ ngăn scheduler đặt các Pod mới lên
Node đó nhưng không ảnh hưởng đến các Pod hiện có trên Node. Điều này hữu ích như một
bước chuẩn bị trước khi khởi động lại node hoặc thực hiện bảo trì khác.

Để đánh dấu một Node là không thể lập lịch, chạy:

```shell
kubectl cordon $NODENAME
```

Xem [Drain một Node một cách an toàn](/docs/tasks/administer-cluster/safely-drain-node/)
để biết thêm chi tiết.

{{< note >}}
Các Pod thuộc một {{< glossary_tooltip term_id="daemonset" >}} có toleration
để chạy trên một Node không thể lập lịch. Các DaemonSet thường cung cấp các dịch vụ cục bộ trên node
cần chạy trên Node ngay cả khi node đang được drain các ứng dụng workload.
{{< /note >}}

## Trạng thái Node {#node-status}

Trạng thái của một Node chứa các thông tin sau:

* [Địa chỉ (Addresses)](/docs/reference/node/node-status/#addresses)
* [Điều kiện (Conditions)](/docs/reference/node/node-status/#condition)
* [Dung lượng và khả năng cấp phát (Capacity và Allocatable)](/docs/reference/node/node-status/#capacity)
* [Thông tin (Info)](/docs/reference/node/node-status/#info)

Bạn có thể sử dụng `kubectl` để xem trạng thái của một Node và các chi tiết khác:

```shell
kubectl describe node <insert-node-name-here>
```

Xem [Trạng thái Node](/docs/reference/node/node-status/) để biết thêm chi tiết.

## Nhịp tim của Node (Node heartbeats) {#node-heartbeats}

Heartbeat do các node Kubernetes gửi đi giúp cluster của bạn xác định
tính sẵn sàng của từng node và thực hiện hành động khi phát hiện lỗi.

Đối với node, có hai hình thức heartbeat:

* Các cập nhật lên trường [`.status`](/docs/reference/node/node-status/) của một Node.
* Các đối tượng [Lease](/docs/concepts/architecture/leases/)
  trong {{< glossary_tooltip term_id="namespace" text="namespace">}} `kube-node-lease`.
  Mỗi Node có một đối tượng Lease tương ứng.

## Node controller {#node-controller}

Node {{< glossary_tooltip text="controller" term_id="controller" >}} là một
thành phần của control plane Kubernetes dùng để quản lý nhiều khía cạnh khác nhau của node.

Node controller đảm nhiệm nhiều vai trò trong vòng đời của một node. Vai trò đầu tiên là cấp phát một
dải CIDR cho node khi nó được đăng ký (nếu tính năng cấp phát CIDR được bật).

Vai trò thứ hai là giữ cho danh sách node nội bộ của node controller luôn đồng bộ với
danh sách các máy khả dụng từ cloud provider. Khi chạy trong môi trường đám mây
và bất cứ khi nào một node không khỏe mạnh, node controller sẽ hỏi cloud provider
xem máy ảo (VM) của node đó có còn khả dụng hay không. Nếu không, node
controller sẽ xóa node đó khỏi danh sách node của mình.

Vai trò thứ ba là giám sát sức khỏe của các node. Node controller chịu
trách nhiệm:

- Trong trường hợp một node không thể kết nối được, cập nhật điều kiện `Ready`
  trong trường `.status` của Node. Khi đó node controller đặt
  điều kiện `Ready` thành `Unknown`.
- Nếu một node vẫn tiếp tục không thể kết nối: kích hoạt
  [eviction khởi tạo qua API](/docs/concepts/scheduling-eviction/api-eviction/)
  cho tất cả các Pod trên node không thể kết nối đó. Theo mặc định, node controller
  chờ 5 phút giữa thời điểm đánh dấu node là `Unknown` và thời điểm gửi
  yêu cầu eviction đầu tiên.

Theo mặc định, node controller kiểm tra trạng thái của từng node mỗi 5 giây.
Chu kỳ này có thể được cấu hình bằng cờ `--node-monitor-period` trên
thành phần `kube-controller-manager`.

### Giới hạn tốc độ eviction {#rate-limits-on-eviction}

Trong hầu hết các trường hợp, node controller giới hạn tốc độ eviction ở mức
`--node-eviction-rate` (mặc định 0.1) mỗi giây, nghĩa là nó sẽ không evict các pod
từ nhiều hơn 1 node trong mỗi 10 giây.

Hành vi eviction trên node thay đổi khi một node trong một vùng sẵn sàng (availability zone) nhất định
trở nên không khỏe mạnh. Node controller kiểm tra tỷ lệ phần trăm các node trong vùng đó
đang không khỏe mạnh (điều kiện `Ready` là `Unknown` hoặc `False`) cùng một lúc:

- Nếu tỷ lệ các node không khỏe mạnh đạt ít nhất `--unhealthy-zone-threshold`
  (mặc định 0.55), thì tốc độ eviction sẽ bị giảm xuống.
- Nếu cluster nhỏ (tức là có ít hơn hoặc bằng
  `--large-cluster-size-threshold` node - mặc định 50), thì hoạt động eviction sẽ dừng lại.
- Ngược lại, tốc độ eviction sẽ giảm xuống `--secondary-node-eviction-rate`
  (mặc định 0.01) mỗi giây.

Lý do các chính sách này được triển khai theo từng vùng sẵn sàng là vì một
vùng sẵn sàng có thể bị phân tách mạng khỏi control plane trong khi các vùng khác vẫn
kết nối bình thường. Nếu cluster của bạn không trải rộng trên nhiều vùng sẵn sàng của cloud provider,
thì cơ chế eviction sẽ không tính đến tình trạng mất kết nối theo từng vùng.

Một lý do chính để phân bổ các node trên nhiều vùng sẵn sàng là để
workload có thể được chuyển sang các vùng khỏe mạnh khi toàn bộ một vùng gặp sự cố.
Do đó, nếu tất cả các node trong một vùng đều không khỏe mạnh, node controller sẽ evict ở
tốc độ bình thường `--node-eviction-rate`. Trường hợp đặc biệt là khi tất cả các vùng đều
hoàn toàn không khỏe mạnh (không có node nào trong cluster khỏe mạnh). Trong trường hợp đó,
node controller giả định rằng đang có sự cố kết nối
giữa control plane và các node, nên sẽ không thực hiện bất kỳ eviction nào.
(Nếu xảy ra gián đoạn và một số node kết nối lại được, node controller sẽ
evict các pod khỏi những node còn lại đang không khỏe mạnh hoặc không thể kết nối).

Node controller cũng chịu trách nhiệm evict các pod đang chạy trên các node có
taint `NoExecute`, trừ khi các pod đó có toleration cho taint đó.
Node controller cũng thêm các {{< glossary_tooltip text="taint" term_id="taint" >}}
tương ứng với các sự cố của node như node không thể kết nối hoặc chưa sẵn sàng. Điều này có nghĩa
là scheduler sẽ không đặt Pod lên các node không khỏe mạnh.

## Theo dõi dung lượng tài nguyên {#node-capacity}

Các đối tượng Node theo dõi thông tin về dung lượng tài nguyên của Node: ví dụ như lượng
bộ nhớ khả dụng và số lượng CPU.
Các node [tự đăng ký](#self-registration-of-nodes) sẽ báo cáo dung lượng của chúng trong quá trình
đăng ký. Nếu bạn thêm Node [thủ công](#manual-node-administration), thì
bạn cần thiết lập thông tin dung lượng của node khi thêm nó.

{{< glossary_tooltip text="Scheduler" term_id="kube-scheduler" >}} của Kubernetes đảm bảo rằng
có đủ tài nguyên cho tất cả các Pod trên một Node. Scheduler kiểm tra xem tổng
yêu cầu tài nguyên của các container trên node không vượt quá dung lượng của node.
Tổng yêu cầu đó bao gồm tất cả các container do kubelet quản lý, nhưng loại trừ bất kỳ
container nào được khởi chạy trực tiếp bởi container runtime, và cũng loại trừ bất kỳ
tiến trình nào chạy ngoài sự kiểm soát của kubelet.

{{< note >}}
Nếu bạn muốn dành riêng tài nguyên tường minh cho các tiến trình không phải Pod, xem
[dành riêng tài nguyên cho các system daemon](/docs/tasks/administer-cluster/reserve-compute-resources/#system-reserved).
{{< /note >}}

## Topology của Node {#node-topology}

{{< feature-state feature_gate_name="TopologyManager" >}}

Nếu bạn đã bật [feature gate](/docs/reference/command-line-tools-reference/feature-gates/)
`TopologyManager`, thì
kubelet có thể sử dụng các gợi ý về topology khi đưa ra quyết định phân bổ tài nguyên.
Xem [Kiểm soát các chính sách quản lý Topology trên Node](/docs/tasks/administer-cluster/topology-manager/)
để biết thêm thông tin.

## {{% heading "whatsnext" %}}

Tìm hiểu thêm về các chủ đề sau:

* [Các thành phần](/docs/concepts/architecture/#node-components) cấu thành nên một node.
* [Định nghĩa API cho Node](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#node-v1-core).
* Phần [Node](https://git.k8s.io/design-proposals-archive/architecture/architecture.md#the-kubernetes-node)
  trong tài liệu thiết kế kiến trúc.
* [Tắt node êm/không êm (Graceful/non-graceful node shutdown)](/docs/concepts/cluster-administration/node-shutdown/).
* [Node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/) để
  quản lý số lượng và kích thước các node trong cluster của bạn.
* [Taint và Toleration](/docs/concepts/scheduling-eviction/taint-and-toleration/).
* [Trình quản lý tài nguyên Node](/docs/concepts/resource-management/resource-managers/).
* [Quản lý tài nguyên cho các node Windows](/docs/concepts/configuration/windows-resource-management/).
