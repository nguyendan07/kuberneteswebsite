---
title: Chứng chỉ PKI và các yêu cầu
content_type: concept
weight: 50
---

<!-- overview -->

Kubernetes yêu cầu chứng chỉ PKI để xác thực qua TLS.
Nếu bạn cài đặt Kubernetes bằng [kubeadm](/docs/reference/setup-tools/kubeadm/), các chứng chỉ
mà cluster của bạn cần sẽ được tạo tự động.
Bạn cũng có thể tự tạo chứng chỉ -- ví dụ, để giữ private key an toàn hơn
bằng cách không lưu chúng trên API server.
Trang này giải thích các chứng chỉ mà cluster của bạn cần.

<!-- body -->

## Cluster của bạn dùng chứng chỉ như thế nào

Kubernetes yêu cầu PKI cho các thao tác sau:

### Chứng chỉ server

* Chứng chỉ server cho endpoint của API server
* Chứng chỉ server cho etcd server
* [Chứng chỉ server](/docs/reference/access-authn-authz/kubelet-tls-bootstrapping/#client-and-serving-certificates)
  cho từng kubelet (mỗi {{< glossary_tooltip text="node" term_id="node" >}} chạy một kubelet)
* Chứng chỉ server tùy chọn cho [front-proxy](/docs/tasks/extend-kubernetes/configure-aggregation-layer/)

### Chứng chỉ client

* Chứng chỉ client cho từng kubelet, dùng để xác thực với API server với tư cách là client của
  Kubernetes API
* Chứng chỉ client cho từng API server, dùng để xác thực với etcd
* Chứng chỉ client để controller manager giao tiếp an toàn với API server
* Chứng chỉ client để scheduler giao tiếp an toàn với API server
* Chứng chỉ client, mỗi node một chứng chỉ, để kube-proxy xác thực với API server
* Chứng chỉ client tùy chọn để quản trị viên của cluster xác thực với API server
* Chứng chỉ client tùy chọn cho [front-proxy](/docs/tasks/extend-kubernetes/configure-aggregation-layer/)

### Chứng chỉ server và client của kubelet

Để thiết lập kết nối an toàn và tự xác thực với kubelet, API Server
cần một cặp chứng chỉ client và key.

Trong trường hợp này, có hai cách dùng chứng chỉ:

* Chứng chỉ dùng chung: kube-apiserver có thể dùng cùng cặp chứng chỉ và key mà nó dùng
  để xác thực với các client của mình. Điều này có nghĩa là các chứng chỉ hiện có, như `apiserver.crt`
  và `apiserver.key`, có thể được dùng để giao tiếp với các kubelet server.

* Chứng chỉ riêng: Ngoài ra, kube-apiserver có thể tạo một cặp chứng chỉ client
  và key mới để xác thực khi giao tiếp với các kubelet server. Trong trường hợp này,
  một chứng chỉ riêng tên `kubelet-client.crt` và private key tương ứng của nó,
  `kubelet-client.key`, sẽ được tạo.

{{< note >}}
Chứng chỉ `front-proxy` chỉ cần thiết khi dùng aggregation layer của API server
để hỗ trợ [một extension API server](/docs/tasks/extend-kubernetes/setup-extension-api-server/).
{{< /note >}}

etcd cũng triển khai mutual TLS để xác thực các client và peer.

## Nơi lưu trữ chứng chỉ

Nếu bạn cài đặt Kubernetes bằng kubeadm, hầu hết chứng chỉ được lưu trong `/etc/kubernetes/pki`.
Mọi đường dẫn trong tài liệu này đều tính tương đối so với thư mục đó, trừ các chứng chỉ
tài khoản người dùng mà kubeadm đặt trong `/etc/kubernetes`.

## Cấu hình chứng chỉ thủ công

Nếu bạn không muốn kubeadm tạo các chứng chỉ cần thiết, bạn có thể tạo chúng bằng một
root CA duy nhất hoặc bằng cách cung cấp tất cả chứng chỉ. Xem [Chứng chỉ](/docs/tasks/administer-cluster/certificates/)
để biết chi tiết về cách tạo certificate authority của riêng bạn. Xem
[Quản lý chứng chỉ với kubeadm](/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/)
để biết thêm về cách quản lý chứng chỉ.

### Root CA duy nhất

Bạn có thể tạo một root CA duy nhất, do quản trị viên kiểm soát. Root CA này sau đó có thể tạo
nhiều CA trung gian, và giao phó toàn bộ việc tạo chứng chỉ tiếp theo cho chính Kubernetes.

Các CA bắt buộc:

| Đường dẫn              | CN mặc định               | Mô tả                            |
|------------------------|---------------------------|----------------------------------|
| ca.crt,key             | kubernetes-ca             | CA chung của Kubernetes          |
| etcd/ca.crt,key        | etcd-ca                   | Cho mọi chức năng liên quan đến etcd |
| front-proxy-ca.crt,key | kubernetes-front-proxy-ca | Cho [front-end proxy](/docs/tasks/extend-kubernetes/configure-aggregation-layer/) |

Ngoài các CA trên, cũng cần có một cặp public/private key để quản lý service account,
gồm `sa.key` và `sa.pub`.
Ví dụ sau minh họa các tệp key và chứng chỉ CA được nêu trong bảng trước:

```
/etc/kubernetes/pki/ca.crt
/etc/kubernetes/pki/ca.key
/etc/kubernetes/pki/etcd/ca.crt
/etc/kubernetes/pki/etcd/ca.key
/etc/kubernetes/pki/front-proxy-ca.crt
/etc/kubernetes/pki/front-proxy-ca.key
```

### Tất cả chứng chỉ

Nếu bạn không muốn sao chép các private key của CA vào cluster, bạn có thể tự tạo tất cả chứng chỉ.

Các chứng chỉ bắt buộc:

| CN mặc định                   | CA cha                    | O (trong Subject) | kind             | hosts (SAN)                                         |
|-------------------------------|---------------------------|----------------|------------------|-----------------------------------------------------|
| kube-etcd                     | etcd-ca                   |                | server, client   | `<hostname>`, `<Host_IP>`, `localhost`, `127.0.0.1` |
| kube-etcd-peer                | etcd-ca                   |                | server, client   | `<hostname>`, `<Host_IP>`, `localhost`, `127.0.0.1` |
| kube-etcd-healthcheck-client  | etcd-ca                   |                | client           |                                                     |
| kube-apiserver-etcd-client    | etcd-ca                   |                | client           |                                                     |
| kube-apiserver                | kubernetes-ca             |                | server           | `<hostname>`, `<Host_IP>`, `<advertise_IP>`[^1]     |
| kube-apiserver-kubelet-client | kubernetes-ca             | system:masters | client           |                                                     |
| front-proxy-client            | kubernetes-front-proxy-ca |                | client           |                                                     |

{{< note >}}
Thay vì dùng nhóm siêu người dùng `system:masters` cho `kube-apiserver-kubelet-client`,
có thể dùng một nhóm ít đặc quyền hơn. kubeadm dùng nhóm `kubeadm:cluster-admins` cho
mục đích đó.
{{< /note >}}

[^1]: bất kỳ IP hoặc tên DNS nào khác mà bạn dùng để liên hệ với cluster (như được [kubeadm](/docs/reference/setup-tools/kubeadm/) sử dụng,
IP và/hoặc tên DNS ổn định của load balancer, `kubernetes`, `kubernetes.default`, `kubernetes.default.svc`,
`kubernetes.default.svc.cluster`, `kubernetes.default.svc.cluster.local`)

trong đó `kind` ánh xạ tới một hoặc nhiều x509 key usage, cũng được ghi trong
`.spec.usages` của kiểu [CertificateSigningRequest](/docs/reference/kubernetes-api/certificates/certificate-signing-request-v1/#CertificateSigningRequest):

| kind   | Key usage                                                                       |
|--------|---------------------------------------------------------------------------------|
| server | digital signature, key encipherment, server auth                                |
| client | digital signature, key encipherment, client auth                                |

{{< note >}}
Các host/SAN nêu trên là những giá trị được khuyến nghị để có một cluster hoạt động được; nếu một
thiết lập cụ thể yêu cầu, bạn có thể thêm các SAN bổ sung vào tất cả chứng chỉ server.
{{< /note >}}

{{< note >}}
Chỉ dành cho người dùng kubeadm:

* Trường hợp bạn sao chép vào cluster các chứng chỉ CA mà không có private key được
  gọi là external CA trong tài liệu kubeadm.
* Nếu bạn so sánh danh sách trên với PKI do kubeadm tạo ra, hãy lưu ý rằng các chứng chỉ
  `kube-etcd`, `kube-etcd-peer` và `kube-etcd-healthcheck-client` không được tạo
  trong trường hợp dùng etcd bên ngoài.

{{< /note >}}

### Đường dẫn chứng chỉ {#certificate-paths}

Chứng chỉ nên được đặt ở đường dẫn được khuyến nghị (như được [kubeadm](/docs/reference/setup-tools/kubeadm/) sử dụng).
Đường dẫn cần được chỉ định bằng tham số đã cho bất kể vị trí.

| DefaultCN | recommendedkeypath | recommendedcertpath | command | keyargument | certargument |
| --------- | ------------------ | ------------------- | ------- | ----------- | ------------ |
| etcd-ca | etcd/ca.key | etcd/ca.crt | kube-apiserver | | --etcd-cafile |
| kube-apiserver-etcd-client | apiserver-etcd-client.key | apiserver-etcd-client.crt | kube-apiserver | --etcd-keyfile | --etcd-certfile |
| kubernetes-ca | ca.key | ca.crt | kube-apiserver | | --client-ca-file |
| kubernetes-ca | ca.key | ca.crt | kube-controller-manager | --cluster-signing-key-file | --client-ca-file,--root-ca-file,--cluster-signing-cert-file |
| kube-apiserver | apiserver.key | apiserver.crt| kube-apiserver | --tls-private-key-file | --tls-cert-file |
| kube-apiserver-kubelet-client | apiserver-kubelet-client.key | apiserver-kubelet-client.crt | kube-apiserver | --kubelet-client-key | --kubelet-client-certificate |
| front-proxy-ca | front-proxy-ca.key | front-proxy-ca.crt | kube-apiserver | | --requestheader-client-ca-file |
| front-proxy-ca | front-proxy-ca.key | front-proxy-ca.crt | kube-controller-manager | | --requestheader-client-ca-file |
| front-proxy-client | front-proxy-client.key | front-proxy-client.crt | kube-apiserver | --proxy-client-key-file | --proxy-client-cert-file |
| etcd-ca | etcd/ca.key | etcd/ca.crt | etcd | | --trusted-ca-file,--peer-trusted-ca-file |
| kube-etcd | etcd/server.key | etcd/server.crt | etcd | --key-file | --cert-file |
| kube-etcd-peer | etcd/peer.key | etcd/peer.crt | etcd | --peer-key-file | --peer-cert-file |
| etcd-ca| | etcd/ca.crt | etcdctl | | --cacert |
| kube-etcd-healthcheck-client | etcd/healthcheck-client.key | etcd/healthcheck-client.crt | etcdctl | --key | --cert |

Các lưu ý tương tự áp dụng cho cặp key của service account:

| private key path  | public key path  | command                 | argument                             |
|-------------------|------------------|-------------------------|--------------------------------------|
|  sa.key           |                  | kube-controller-manager | --service-account-private-key-file   |
|                   | sa.pub           | kube-apiserver          | --service-account-key-file           |

Ví dụ sau minh họa các đường dẫn tệp [từ các bảng trước](#certificate-paths)
mà bạn cần cung cấp nếu bạn tự tạo tất cả key và chứng chỉ của mình:

```
/etc/kubernetes/pki/etcd/ca.key
/etc/kubernetes/pki/etcd/ca.crt
/etc/kubernetes/pki/apiserver-etcd-client.key
/etc/kubernetes/pki/apiserver-etcd-client.crt
/etc/kubernetes/pki/ca.key
/etc/kubernetes/pki/ca.crt
/etc/kubernetes/pki/apiserver.key
/etc/kubernetes/pki/apiserver.crt
/etc/kubernetes/pki/apiserver-kubelet-client.key
/etc/kubernetes/pki/apiserver-kubelet-client.crt
/etc/kubernetes/pki/front-proxy-ca.key
/etc/kubernetes/pki/front-proxy-ca.crt
/etc/kubernetes/pki/front-proxy-client.key
/etc/kubernetes/pki/front-proxy-client.crt
/etc/kubernetes/pki/etcd/server.key
/etc/kubernetes/pki/etcd/server.crt
/etc/kubernetes/pki/etcd/peer.key
/etc/kubernetes/pki/etcd/peer.crt
/etc/kubernetes/pki/etcd/healthcheck-client.key
/etc/kubernetes/pki/etcd/healthcheck-client.crt
/etc/kubernetes/pki/sa.key
/etc/kubernetes/pki/sa.pub
```

## Cấu hình chứng chỉ cho tài khoản người dùng

Bạn phải cấu hình thủ công các tài khoản quản trị viên và service account sau:

| Tên tệp                 | Tên credential             | CN mặc định                         | O (trong Subject)      |
|-------------------------|----------------------------|-------------------------------------|------------------------|
| admin.conf              | default-admin              | kubernetes-admin                    | `<admin-group>`        |
| super-admin.conf        | default-super-admin        | kubernetes-super-admin              | system:masters         |
| kubelet.conf            | default-auth               | system:node:`<nodeName>` (xem lưu ý) | system:nodes          |
| controller-manager.conf | default-controller-manager | system:kube-controller-manager      |                        |
| scheduler.conf          | default-scheduler          | system:kube-scheduler               |                        |

{{< note >}}
Giá trị của `<nodeName>` cho `kubelet.conf` **phải** khớp chính xác với giá trị tên node
mà kubelet cung cấp khi nó đăng ký với apiserver. Để biết thêm chi tiết, đọc
[Node Authorization](/docs/reference/access-authn-authz/node/).
{{< /note >}}

{{< note >}}
Trong ví dụ trên, `<admin-group>` phụ thuộc vào cách triển khai. Một số công cụ ký
chứng chỉ trong `admin.conf` mặc định để thuộc nhóm `system:masters`.
`system:masters` là nhóm siêu người dùng dùng trong tình huống khẩn cấp (break-glass), có thể bỏ qua
lớp phân quyền của Kubernetes, chẳng hạn RBAC. Ngoài ra, một số công cụ không tạo một
`super-admin.conf` riêng với chứng chỉ gắn với nhóm siêu người dùng này.

kubeadm tạo hai chứng chỉ quản trị viên riêng biệt trong các tệp kubeconfig.
Một chứng chỉ nằm trong `admin.conf` và có `Subject: O = kubeadm:cluster-admins, CN = kubernetes-admin`.
`kubeadm:cluster-admins` là một nhóm tùy chỉnh gắn với ClusterRole `cluster-admin`.
Tệp này được tạo trên mọi máy control plane do kubeadm quản lý.

Chứng chỉ còn lại nằm trong `super-admin.conf` và có `Subject: O = system:masters, CN = kubernetes-super-admin`.
Tệp này chỉ được tạo trên node nơi `kubeadm init` được gọi.
{{< /note >}}

1. Với mỗi cấu hình, tạo một cặp chứng chỉ/key x509 với
   Common Name (CN) và Organization (O) đã cho.

1. Chạy `kubectl` như sau cho mỗi cấu hình:

   ```
   KUBECONFIG=<filename> kubectl config set-cluster default-cluster --server=https://<host ip>:6443 --certificate-authority <path-to-kubernetes-ca> --embed-certs
   KUBECONFIG=<filename> kubectl config set-credentials <credential-name> --client-key <path-to-key>.pem --client-certificate <path-to-cert>.pem --embed-certs
   KUBECONFIG=<filename> kubectl config set-context default-system --cluster default-cluster --user <credential-name>
   KUBECONFIG=<filename> kubectl config use-context default-system
   ```

Các tệp này được dùng như sau:

| Tên tệp                 | Lệnh                    | Ghi chú                                                               |
|-------------------------|-------------------------|-----------------------------------------------------------------------|
| admin.conf              | kubectl                 | Cấu hình người dùng quản trị viên cho cluster                         |
| super-admin.conf        | kubectl                 | Cấu hình người dùng siêu quản trị viên cho cluster                    |
| kubelet.conf            | kubelet                 | Cần một tệp cho mỗi node trong cluster.                               |
| controller-manager.conf | kube-controller-manager | Phải được thêm vào manifest trong `manifests/kube-controller-manager.yaml` |
| scheduler.conf          | kube-scheduler          | Phải được thêm vào manifest trong `manifests/kube-scheduler.yaml`     |

Các tệp sau minh họa đường dẫn đầy đủ tới các tệp được liệt kê trong bảng trước:

```
/etc/kubernetes/admin.conf
/etc/kubernetes/super-admin.conf
/etc/kubernetes/kubelet.conf
/etc/kubernetes/controller-manager.conf
/etc/kubernetes/scheduler.conf
```
