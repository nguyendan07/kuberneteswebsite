---
title: "Kiến Trúc Cluster"
weight: 30
no_list: true
description: >
  Các khái niệm kiến trúc đằng sau Kubernetes.
---

Một cluster Kubernetes gồm một control plane cùng một tập các máy worker, gọi là node,
chạy các ứng dụng được container hóa. Mỗi cluster cần ít nhất một worker node để chạy Pod.

Các worker node chứa các Pod là thành phần của workload ứng dụng.
Control plane quản lý các worker node và các Pod trong cluster. Trong môi trường
production, control plane thường chạy trên nhiều máy tính và một cluster
thường chạy nhiều node, giúp chịu lỗi và có tính sẵn sàng cao.

Tài liệu này phác thảo các thành phần khác nhau mà bạn cần có để có một cluster Kubernetes hoàn chỉnh và hoạt động được.

{{< figure src="/images/docs/kubernetes-cluster-architecture.svg" alt="Control plane (kube-apiserver, etcd, kube-controller-manager, kube-scheduler) và nhiều node. Mỗi node chạy một kubelet và kube-proxy." caption="Hình 1. Các thành phần của cluster Kubernetes." class="diagram-large" >}}

{{< details summary="Về kiến trúc này" >}}
Sơ đồ trong Hình 1 trình bày một kiến trúc tham chiếu mẫu cho một cluster Kubernetes.
Việc phân bổ thực tế các thành phần có thể khác nhau tùy theo thiết lập và yêu cầu cụ thể của cluster.

Trong sơ đồ, mỗi node chạy thành phần [`kube-proxy`](#kube-proxy). Bạn cần một
thành phần network proxy trên mỗi node để đảm bảo API
{{< glossary_tooltip text="Service" term_id="service">}} và các hành vi liên quan
khả dụng trên mạng cluster của bạn. Tuy nhiên, một số network plugin cung cấp cách hiện thực proxy
riêng của bên thứ ba. Khi bạn dùng loại network plugin đó,
node không cần chạy `kube-proxy`.
{{< /details >}}

## Các thành phần control plane {#control-plane-components}

Các thành phần của control plane đưa ra các quyết định toàn cục về cluster (ví dụ, lập lịch),
cũng như phát hiện và phản hồi các sự kiện của cluster (ví dụ, khởi động một
{{< glossary_tooltip text="pod" term_id="pod">}} mới khi trường
`{{< glossary_tooltip text="replicas" term_id="replica" >}}` của một Deployment không được đáp ứng).

Các thành phần control plane có thể chạy trên bất kỳ máy nào trong cluster. Tuy nhiên, để đơn giản, các script thiết lập
thường khởi động tất cả thành phần control plane trên cùng một máy, và không chạy container của người dùng trên máy này.
Xem [Tạo cluster có tính sẵn sàng cao với kubeadm](/docs/setup/production-environment/tools/kubeadm/high-availability/)
để biết ví dụ về thiết lập control plane chạy trên nhiều máy.

### kube-apiserver

{{< glossary_definition term_id="kube-apiserver" length="all" >}}

### etcd

{{< glossary_definition term_id="etcd" length="all" >}}

### kube-scheduler

{{< glossary_definition term_id="kube-scheduler" length="all" >}}

### kube-controller-manager

{{< glossary_definition term_id="kube-controller-manager" length="all" >}}

Có nhiều loại controller khác nhau. Một vài ví dụ:

- Node controller: Chịu trách nhiệm nhận biết và phản ứng khi node ngừng hoạt động.
- Job controller: Theo dõi các đối tượng Job biểu diễn các tác vụ chạy một lần, rồi tạo Pod để chạy các tác vụ đó cho đến khi hoàn thành.
- EndpointSlice controller: Điền dữ liệu cho các đối tượng EndpointSlice (để tạo liên kết giữa Service và Pod).
- ServiceAccount controller: Tạo ServiceAccount mặc định cho các namespace mới.

Danh sách trên chưa đầy đủ.

### cloud-controller-manager

{{< glossary_definition term_id="cloud-controller-manager" length="short" >}}

cloud-controller-manager chỉ chạy các controller dành riêng cho nhà cung cấp cloud của bạn.
Nếu bạn chạy Kubernetes tại cơ sở của riêng mình, hoặc trong môi trường học tập trên
máy tính cá nhân, cluster sẽ không có cloud controller manager.

Cũng như kube-controller-manager, cloud-controller-manager kết hợp nhiều vòng lặp điều khiển
độc lập về mặt logic thành một tệp nhị phân duy nhất mà bạn chạy như một tiến trình. Bạn có thể mở rộng
theo chiều ngang (chạy nhiều hơn một bản sao) để cải thiện hiệu năng hoặc giúp chịu lỗi.

Các controller sau có thể phụ thuộc vào nhà cung cấp cloud:

- Node controller: Để kiểm tra với nhà cung cấp cloud xem một node đã bị
  xóa trên cloud hay chưa sau khi nó ngừng phản hồi
- Route controller: Để thiết lập các route trong hạ tầng cloud bên dưới
- Service controller: Để tạo, cập nhật và xóa các load balancer của nhà cung cấp cloud

---

## Các thành phần của node {#node-components}

Các thành phần của node chạy trên mọi node, duy trì các pod đang chạy và cung cấp môi trường runtime của Kubernetes.

### kubelet

{{< glossary_definition term_id="kubelet" length="all" >}}

### kube-proxy (tùy chọn) {#kube-proxy}

{{< glossary_definition term_id="kube-proxy" length="all" >}}
Nếu bạn dùng một [network plugin](#network-plugins) tự hiện thực việc chuyển tiếp gói tin cho Service,
và cung cấp hành vi tương đương với kube-proxy, thì bạn không cần chạy
kube-proxy trên các node trong cluster.

### Container runtime

{{< glossary_definition term_id="container-runtime" length="all" >}}

## Addon

Addon dùng các tài nguyên Kubernetes ({{< glossary_tooltip term_id="daemonset" >}},
{{< glossary_tooltip term_id="deployment" >}}, v.v.) để hiện thực các tính năng của cluster.
Vì chúng cung cấp các tính năng ở mức cluster, các tài nguyên thuộc namespace của
addon nằm trong namespace `kube-system`.

Một số addon được chọn lọc được mô tả bên dưới; để xem danh sách mở rộng các addon khả dụng,
hãy xem [Addons](/docs/concepts/cluster-administration/addons/).

### DNS

Mặc dù các addon khác không thực sự bắt buộc, mọi cluster Kubernetes đều nên có
[DNS của cluster](/docs/concepts/services-networking/dns-pod-service/), vì nhiều ví dụ dựa vào nó.

DNS của cluster là một DNS server, bên cạnh (các) DNS server khác trong môi trường của bạn,
phục vụ các bản ghi DNS cho các service của Kubernetes.

Các container do Kubernetes khởi động tự động đưa DNS server này vào danh sách tìm kiếm DNS của chúng.

### Web UI (Dashboard)

[Dashboard](/docs/tasks/access-application-cluster/web-ui-dashboard/) là giao diện
web đa dụng cho các cluster Kubernetes. Nó cho phép người dùng quản lý và khắc phục sự cố các ứng dụng
đang chạy trong cluster, cũng như chính cluster đó.

### Giám sát tài nguyên container

[Giám sát tài nguyên container](/docs/tasks/debug/debug-cluster/resource-usage-monitoring/)
ghi lại các metric chuỗi thời gian chung về container vào một cơ sở dữ liệu tập trung, và cung cấp giao diện UI để duyệt dữ liệu đó.

### Ghi log mức cluster

Cơ chế [ghi log mức cluster](/docs/concepts/cluster-administration/logging/) chịu trách nhiệm
lưu log của container vào một kho log tập trung có giao diện tìm kiếm/duyệt.

### Network plugin {#network-plugins}

[Network plugin](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins)
là các thành phần phần mềm hiện thực đặc tả container network interface (CNI).
Chúng chịu trách nhiệm cấp phát địa chỉ IP cho pod và cho phép các pod giao tiếp
với nhau trong cluster.

## Các biến thể kiến trúc

Trong khi các thành phần cốt lõi của Kubernetes giữ nguyên, cách chúng được triển khai và
quản lý có thể khác nhau. Hiểu các biến thể này rất quan trọng để thiết kế và duy trì
các cluster Kubernetes đáp ứng nhu cầu vận hành cụ thể.

### Các tùy chọn triển khai control plane

Các thành phần control plane có thể được triển khai theo nhiều cách:

Triển khai truyền thống
: Các thành phần control plane chạy trực tiếp trên các máy hoặc VM chuyên dụng, thường được quản lý như các dịch vụ systemd.

Static Pod
: Các thành phần control plane được triển khai dưới dạng static Pod, do kubelet quản lý trên các node cụ thể.
  Đây là cách tiếp cận phổ biến được các công cụ như kubeadm sử dụng.

Self-hosted
: Control plane chạy dưới dạng các Pod ngay trong chính cluster Kubernetes, được quản lý bởi Deployment
  và StatefulSet hoặc các nguyên mẫu Kubernetes khác.

Dịch vụ Kubernetes được quản lý
: Các nhà cung cấp cloud thường che giấu control plane, quản lý các thành phần của nó như một phần của dịch vụ họ cung cấp.

### Các lưu ý về vị trí đặt workload

Vị trí đặt các workload, bao gồm cả các thành phần control plane, có thể khác nhau tùy theo quy mô cluster,
yêu cầu hiệu năng và chính sách vận hành:

- Trong các cluster nhỏ hơn hoặc dùng để phát triển, các thành phần control plane và workload của người dùng có thể chạy trên cùng các node.
- Các cluster production lớn hơn thường dành riêng một số node cho các thành phần control plane,
  tách chúng khỏi workload của người dùng.
- Một số tổ chức chạy các add-on quan trọng hoặc công cụ giám sát trên các node control plane.

### Các công cụ quản lý cluster

Các công cụ như kubeadm, kops và Kubespray đưa ra các cách tiếp cận khác nhau để triển khai và quản lý cluster,
mỗi công cụ có cách bố trí và quản lý thành phần riêng.

### Tùy biến và khả năng mở rộng

Kiến trúc Kubernetes cho phép tùy biến đáng kể:

- Có thể triển khai scheduler tùy chỉnh để hoạt động song song với scheduler mặc định của Kubernetes hoặc thay thế hoàn toàn nó.
- API server có thể được mở rộng bằng CustomResourceDefinition và API Aggregation.
- Các nhà cung cấp cloud có thể tích hợp sâu với Kubernetes bằng cloud-controller-manager.

Sự linh hoạt của kiến trúc Kubernetes cho phép các tổ chức điều chỉnh cluster theo nhu cầu cụ thể,
cân bằng các yếu tố như độ phức tạp vận hành, hiệu năng và chi phí quản lý.

## {{% heading "whatsnext" %}}

Tìm hiểu thêm về các nội dung sau:

- [Node](/docs/concepts/architecture/nodes/) và
  [giao tiếp của chúng](/docs/concepts/architecture/control-plane-node-communication/)
  với control plane.
- [Controller](/docs/concepts/architecture/controller/) của Kubernetes.
- [Thu gom rác](/docs/concepts/architecture/garbage-collection/) các đối tượng của cluster.
- [kube-scheduler](/docs/concepts/scheduling-eviction/kube-scheduler/), scheduler mặc định của Kubernetes.
- [Tài liệu](https://etcd.io/docs/) chính thức của etcd.
- Một số [container runtime](/docs/setup/production-environment/container-runtimes/) trong Kubernetes.
- Tích hợp với các nhà cung cấp cloud bằng [cloud-controller-manager](/docs/concepts/architecture/cloud-controller/).
- Các lệnh [kubectl](/docs/reference/generated/kubectl/kubectl-commands).
