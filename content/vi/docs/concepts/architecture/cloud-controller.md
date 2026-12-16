---
title: Cloud Controller Manager
content_type: concept
weight: 40
theme_lock: light
---

<!-- overview -->

{{< feature-state state="beta" for_k8s_version="v1.11" >}}

Các công nghệ hạ tầng cloud cho phép bạn chạy Kubernetes trên public, private và hybrid cloud.
Kubernetes tin vào hạ tầng tự động hóa, điều khiển bằng API, không ghép nối chặt chẽ giữa các thành phần.

{{< glossary_definition term_id="cloud-controller-manager" length="all" prepend="Cloud-controller-manager:" >}}

Cloud-controller-manager được cấu trúc theo cơ chế plugin,
cho phép các nhà cung cấp cloud khác nhau tích hợp nền tảng của họ với Kubernetes.

<!-- body -->

## Thiết kế

![Các thành phần của Kubernetes](/images/docs/components-of-kubernetes.svg)

Cloud controller manager chạy trong control plane như một tập hợp các tiến trình được nhân bản
(thường là các container trong Pod). Mỗi cloud-controller-manager triển khai
nhiều {{< glossary_tooltip text="controller" term_id="controller" >}} trong một tiến trình duy nhất.

{{< note >}}
Bạn cũng có thể chạy cloud controller manager như một
{{< glossary_tooltip text="addon" term_id="addons" >}} của Kubernetes thay vì chạy như một phần
của control plane.
{{< /note >}}

## Các chức năng của Cloud controller manager {#functions-of-the-ccm}

Các controller bên trong cloud controller manager bao gồm:

### Node controller

Node controller chịu trách nhiệm cập nhật các đối tượng {{< glossary_tooltip text="Node" term_id="node" >}}
khi các server mới được tạo trong hạ tầng cloud của bạn. Node controller lấy thông tin về các
host đang chạy trong tenancy của bạn với cloud provider. Node controller thực hiện các chức năng sau:

1. Cập nhật đối tượng Node với định danh duy nhất của server tương ứng, lấy từ API của cloud provider.
1. Gắn annotation và label cho đối tượng Node với thông tin riêng của cloud, chẳng hạn như region
   nơi node được triển khai và các tài nguyên (CPU, bộ nhớ, v.v.) mà nó có sẵn.
1. Lấy hostname và các địa chỉ mạng của node.
1. Xác minh tình trạng của node. Trong trường hợp một node không còn phản hồi, controller này kiểm tra với
   API của cloud provider để xem server đã bị vô hiệu hóa / xóa / chấm dứt hay chưa.
   Nếu node đã bị xóa khỏi cloud, controller sẽ xóa đối tượng Node khỏi Kubernetes
   cluster của bạn.

Một số cách triển khai của cloud provider tách phần này thành một node controller và một
node lifecycle controller riêng.

### Route controller

Route controller chịu trách nhiệm cấu hình route trong cloud
một cách phù hợp để các container trên các node khác nhau trong Kubernetes
cluster của bạn có thể giao tiếp với nhau.

Tùy theo cloud provider, route controller cũng có thể cấp phát các khối
địa chỉ IP cho mạng Pod.

### Service controller

{{< glossary_tooltip text="Service" term_id="service" >}} tích hợp với các thành phần
hạ tầng cloud như load balancer được quản lý, địa chỉ IP, lọc gói tin mạng
và kiểm tra tình trạng của target. Service controller tương tác với các API của
cloud provider của bạn để thiết lập load balancer và các thành phần hạ tầng khác
khi bạn khai báo một tài nguyên Service cần đến chúng.

## Phân quyền

Phần này phân tích quyền truy cập mà cloud controller manager cần
trên các đối tượng API khác nhau để thực hiện các hoạt động của nó.

### Node controller {#authorization-node-controller}

Node controller chỉ làm việc với các đối tượng Node. Nó cần toàn quyền
đọc và sửa đổi các đối tượng Node.

`v1/Node`:

- get
- list
- create
- update
- patch
- watch
- delete

### Route controller {#authorization-route-controller}

Route controller lắng nghe việc tạo đối tượng Node và cấu hình
các route cho phù hợp. Nó cần quyền get đối với các đối tượng Node.

`v1/Node`:

- get

### Service controller {#authorization-service-controller}

Service controller lắng nghe các sự kiện **create**, **update** và **delete** của đối tượng Service và sau đó
cấu hình load balancer cho các Service đó một cách phù hợp.

Để truy cập các Service, nó cần quyền **list** và **watch**. Để cập nhật Service, nó cần quyền
**patch** và **update** trên subresource `status`.

`v1/Service`:

- list
- get
- watch
- patch
- update

### Các vấn đề khác {#authorization-miscellaneous}

Phần triển khai lõi của cloud controller manager cần quyền tạo các đối tượng Event,
và để đảm bảo hoạt động an toàn, nó cần quyền tạo ServiceAccount.

`v1/Event`:

- create
- patch
- update

`v1/ServiceAccount`:

- create

ClusterRole {{< glossary_tooltip term_id="rbac" text="RBAC" >}} cho cloud
controller manager trông như sau:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: cloud-controller-manager
rules:
- apiGroups:
  - ""
  resources:
  - events
  verbs:
  - create
  - patch
  - update
- apiGroups:
  - ""
  resources:
  - nodes
  verbs:
  - '*'
- apiGroups:
  - ""
  resources:
  - nodes/status
  verbs:
  - patch
- apiGroups:
  - ""
  resources:
  - services
  verbs:
  - list
  - watch
- apiGroups:
  - ""
  resources:
  - services/status
  verbs:
  - patch
  - update
- apiGroups:
  - ""
  resources:
  - serviceaccounts
  verbs:
  - create
- apiGroups:
  - ""
  resources:
  - persistentvolumes
  verbs:
  - get
  - list
  - update
  - watch
```


## {{% heading "whatsnext" %}}

* [Quản trị Cloud Controller Manager](/docs/tasks/administer-cluster/running-cloud-controller/#running-cloud-controller-manager)
  có hướng dẫn về chạy và quản lý cloud controller manager.

* Để nâng cấp một control plane HA sang dùng cloud controller manager, xem
  [Migrate Replicated Control Plane To Use Cloud Controller Manager](/docs/tasks/administer-cluster/controller-manager-leader-migration/).

* Bạn muốn biết cách tự triển khai cloud controller manager của riêng mình, hoặc mở rộng một dự án hiện có?

  - Cloud controller manager dùng các interface Go, cụ thể là interface `CloudProvider` được định nghĩa trong
    [`cloud.go`](https://github.com/kubernetes/cloud-provider/blob/release-1.21/cloud.go#L42-L69)
    từ [kubernetes/cloud-provider](https://github.com/kubernetes/cloud-provider) để cho phép
    các triển khai từ bất kỳ cloud nào được cắm vào.
  - Phần triển khai của các controller dùng chung được nêu trong tài liệu này (Node, Route và Service),
    cùng với một số khung sườn và interface cloudprovider dùng chung, là một phần của lõi Kubernetes.
    Các triển khai riêng cho từng cloud provider nằm ngoài lõi của Kubernetes và triển khai
    interface `CloudProvider`.
  - Để biết thêm thông tin về việc phát triển plugin,
    xem [Developing Cloud Controller Manager](/docs/tasks/administer-cluster/developing-cloud-controller-manager/).
