---
title: Khắc phục sự cố kubeadm
content_type: concept
weight: 20
---

<!-- overview -->

Như với bất kỳ chương trình nào, bạn có thể gặp lỗi khi cài đặt hoặc chạy kubeadm.
Trang này liệt kê một số tình huống lỗi phổ biến và đưa ra các bước giúp bạn hiểu và khắc phục vấn đề.

Nếu vấn đề của bạn không có trong danh sách bên dưới, hãy làm theo các bước sau:

- Nếu bạn nghĩ vấn đề của mình là một bug của kubeadm:
  - Truy cập [github.com/kubernetes/kubeadm](https://github.com/kubernetes/kubeadm/issues) và tìm các issue hiện có.
  - Nếu chưa có issue nào, vui lòng [mở một issue](https://github.com/kubernetes/kubeadm/issues/new) và làm theo mẫu issue.

- Nếu bạn chưa chắc kubeadm hoạt động như thế nào, bạn có thể hỏi trên [Slack](https://slack.k8s.io/) tại `#kubeadm`,
  hoặc đăng câu hỏi trên [StackOverflow](https://stackoverflow.com/questions/tagged/kubernetes). Vui lòng gắn
  các tag liên quan như `#kubernetes` và `#kubeadm` để mọi người có thể giúp bạn.

<!-- body -->

## Không thể join node v1.18 vào cluster v1.17 do thiếu RBAC

Ở v1.18, kubeadm bổ sung cơ chế ngăn join một Node vào cluster nếu đã có một Node cùng tên.
Điều này đòi hỏi thêm RBAC để người dùng bootstrap-token có thể GET một đối tượng Node.

Tuy nhiên, điều này gây ra vấn đề là `kubeadm join` từ v1.18 không thể join vào cluster được tạo bởi kubeadm v1.17.

Để khắc phục, bạn có hai lựa chọn:

Chạy `kubeadm init phase bootstrap-token` trên một node control-plane dùng kubeadm v1.18.
Lưu ý rằng cách này cũng bật phần còn lại của các quyền bootstrap-token.

hoặc

Áp dụng thủ công RBAC sau bằng `kubectl apply -f ...`:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: kubeadm:get-nodes
rules:
  - apiGroups:
      - ""
    resources:
      - nodes
    verbs:
      - get
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: kubeadm:get-nodes
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: kubeadm:get-nodes
subjects:
  - apiGroup: rbac.authorization.k8s.io
    kind: Group
    name: system:bootstrappers:kubeadm:default-node-token
```

## Không tìm thấy `ebtables` hoặc một tệp thực thi tương tự trong lúc cài đặt

Nếu bạn thấy các cảnh báo sau khi chạy `kubeadm init`

```console
[preflight] WARNING: ebtables not found in system path
[preflight] WARNING: ethtool not found in system path
```

thì có thể node của bạn thiếu `ebtables`, `ethtool` hoặc một tệp thực thi tương tự.
Bạn có thể cài chúng bằng các lệnh sau:

- Với người dùng Ubuntu/Debian, chạy `apt install ebtables ethtool`.
- Với người dùng CentOS/Fedora, chạy `dnf install ebtables ethtool`.

## kubeadm bị treo khi chờ control plane trong lúc cài đặt

Nếu bạn thấy `kubeadm init` bị treo sau khi in ra dòng sau:

```console
[apiclient] Created API client, waiting for the control plane to become ready
```

Điều này có thể do nhiều vấn đề gây ra. Phổ biến nhất là:

- sự cố kết nối mạng. Hãy kiểm tra máy của bạn có kết nối mạng đầy đủ trước khi tiếp tục.
- các container của control plane bị crashloop hoặc bị treo. Bạn có thể kiểm tra bằng cách chạy `docker ps`
  và điều tra từng container bằng cách chạy `docker logs`. Với container runtime khác, xem
  [Gỡ lỗi các node Kubernetes bằng crictl](/docs/tasks/debug/debug-cluster/crictl/).

## kubeadm bị treo khi gỡ các container do nó quản lý

Tình huống sau có thể xảy ra nếu container runtime bị dừng và không gỡ
bất kỳ container nào do Kubernetes quản lý:

```shell
sudo kubeadm reset
```

```console
[preflight] Running pre-flight checks
[reset] Stopping the kubelet service
[reset] Unmounting mounted directories in "/var/lib/kubelet"
[reset] Removing kubernetes-managed containers
(block)
```

Một giải pháp khả thi là khởi động lại container runtime rồi chạy lại `kubeadm reset`.
Bạn cũng có thể dùng `crictl` để gỡ lỗi trạng thái của container runtime. Xem
[Gỡ lỗi các node Kubernetes bằng crictl](/docs/tasks/debug/debug-cluster/crictl/).

## Các Pod ở trạng thái `RunContainerError`, `CrashLoopBackOff` hoặc `Error`

Ngay sau `kubeadm init` không được có Pod nào ở các trạng thái này.

- Nếu có Pod ở một trong các trạng thái này _ngay sau_ `kubeadm init`, vui lòng mở một
  issue trong kho kubeadm. `coredns` (hoặc `kube-dns`) phải ở trạng thái `Pending`
  cho đến khi bạn triển khai network add-on.
- Nếu bạn thấy các Pod ở trạng thái `RunContainerError`, `CrashLoopBackOff` hoặc `Error`
  sau khi triển khai network add-on và `coredns` (hoặc `kube-dns`) không có chuyển biến gì,
  rất có thể Pod Network add-on mà bạn đã cài đang gặp lỗi ở đâu đó.
  Bạn có thể phải cấp cho nó thêm quyền RBAC hoặc dùng phiên bản mới hơn. Vui lòng tạo
  một issue trong issue tracker của nhà cung cấp Pod Network và nhờ họ xử lý tại đó.

## `coredns` bị kẹt ở trạng thái `Pending`

Điều này là **bình thường** và là một phần của thiết kế. kubeadm không phụ thuộc vào nhà cung cấp mạng, nên quản trị viên
cần [cài đặt pod network add-on](/docs/concepts/cluster-administration/addons/)
mà mình chọn. Bạn phải cài một Pod Network
trước khi CoreDNS có thể được triển khai đầy đủ. Do đó có trạng thái `Pending` trước khi mạng được thiết lập.

## Các service `HostPort` không hoạt động

Chức năng `HostPort` và `HostIP` có sẵn hay không tùy thuộc vào nhà cung cấp Pod Network
của bạn. Vui lòng liên hệ tác giả của Pod Network add-on để biết
chức năng `HostPort` và `HostIP` có sẵn hay không.

Các nhà cung cấp CNI Calico, Canal và Flannel đã được xác minh là hỗ trợ HostPort.

Để biết thêm thông tin, xem
[tài liệu CNI portmap](https://github.com/containernetworking/plugins/blob/master/plugins/meta/portmap/README.md).

Nếu nhà cung cấp mạng của bạn không hỗ trợ CNI plugin portmap, bạn có thể cần dùng
[tính năng NodePort của service](/docs/concepts/services-networking/service/#type-nodeport)
hoặc dùng `HostNetwork=true`.

## Không truy cập được Pod qua Service IP của chính nó

- Nhiều network add-on chưa bật [hairpin mode](/docs/tasks/debug/debug-application/debug-service/#a-pod-fails-to-reach-itself-via-the-service-ip)
  cho phép Pod truy cập chính nó qua Service IP của nó. Đây là vấn đề liên quan đến
  [CNI](https://github.com/containernetworking/cni/issues/476). Vui lòng liên hệ nhà cung cấp
  network add-on để biết tình trạng mới nhất về việc hỗ trợ hairpin mode.

- Nếu bạn dùng VirtualBox (trực tiếp hoặc qua Vagrant), bạn cần
  đảm bảo `hostname -i` trả về một địa chỉ IP định tuyến được. Theo mặc định, giao diện
  đầu tiên được nối với một mạng host-only không định tuyến được. Một cách khắc phục
  là sửa `/etc/hosts`, xem
  [Vagrantfile](https://github.com/errordeveloper/k8s-playground/blob/22dd39dfc06111235620e6c4404a96ae146f26fd/Vagrantfile#L11)
  này làm ví dụ.

## Lỗi chứng chỉ TLS

Lỗi sau cho thấy có thể chứng chỉ không khớp.

```none
# kubectl get pods
Unable to connect to the server: x509: certificate signed by unknown authority (possibly because of "crypto/rsa: verification error" while trying to verify candidate authority certificate "kubernetes")
```

- Kiểm tra tệp `$HOME/.kube/config` có chứa chứng chỉ hợp lệ hay không, và
  tạo lại chứng chỉ nếu cần. Các chứng chỉ trong tệp kubeconfig
  được mã hóa base64. Bạn có thể dùng lệnh `base64 --decode` để giải mã chứng chỉ
  và `openssl x509 -text -noout` để xem thông tin chứng chỉ.

- Bỏ đặt (unset) biến môi trường `KUBECONFIG` bằng:

  ```sh
  unset KUBECONFIG
  ```

  Hoặc đặt nó về vị trí `KUBECONFIG` mặc định:

  ```sh
  export KUBECONFIG=/etc/kubernetes/admin.conf
  ```

- Một cách khắc phục khác là ghi đè `kubeconfig` hiện có của người dùng "admin":

  ```sh
  mv $HOME/.kube $HOME/.kube.bak
  mkdir $HOME/.kube
  sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
  sudo chown $(id -u):$(id -g) $HOME/.kube/config
  ```

## Việc luân chuyển client certificate của kubelet bị lỗi {#kubelet-client-cert}

Theo mặc định, kubeadm cấu hình kubelet tự động luân chuyển client certificate bằng
symlink `/var/lib/kubelet/pki/kubelet-client-current.pem` được chỉ định trong `/etc/kubernetes/kubelet.conf`.
Nếu quá trình luân chuyển này thất bại, bạn có thể thấy các lỗi như `x509: certificate has expired or is not yet valid`
trong log của kube-apiserver. Để khắc phục, bạn phải làm theo các bước sau:

1. Sao lưu và xóa `/etc/kubernetes/kubelet.conf` và `/var/lib/kubelet/pki/kubelet-client*` khỏi node bị lỗi.
1. Từ một node control plane đang hoạt động trong cluster có `/etc/kubernetes/pki/ca.key`, chạy
   `kubeadm kubeconfig user --org system:nodes --client-name system:node:$NODE > kubelet.conf`.
   `$NODE` phải được đặt thành tên của node bị lỗi hiện có trong cluster.
   Sửa thủ công `kubelet.conf` thu được để điều chỉnh tên cluster và server endpoint,
   hoặc truyền `kubeconfig user --config` (xem [Tạo tệp kubeconfig cho người dùng bổ sung](/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#kubeconfig-additional-users)). Nếu cluster của bạn không có
   `ca.key`, bạn phải ký các chứng chỉ nhúng trong `kubelet.conf` từ bên ngoài.
1. Sao chép `kubelet.conf` thu được này vào `/etc/kubernetes/kubelet.conf` trên node bị lỗi.
1. Khởi động lại kubelet (`systemctl restart kubelet`) trên node bị lỗi và chờ
   `/var/lib/kubelet/pki/kubelet-client-current.pem` được tạo lại.
1. Sửa thủ công `kubelet.conf` để trỏ tới các client certificate của kubelet đã được luân chuyển, bằng cách thay
   `client-certificate-data` và `client-key-data` bằng:

   ```yaml
   client-certificate: /var/lib/kubelet/pki/kubelet-client-current.pem
   client-key: /var/lib/kubelet/pki/kubelet-client-current.pem
   ```

1. Khởi động lại kubelet.
1. Đảm bảo node chuyển sang trạng thái `Ready`.

## NIC mặc định khi dùng flannel làm pod network trong Vagrant

Lỗi sau có thể cho thấy pod network có vấn đề:

```sh
Error from server (NotFound): the server could not find the requested resource
```

- Nếu bạn dùng flannel làm pod network bên trong Vagrant, bạn sẽ phải
  chỉ định tên giao diện mặc định cho flannel.

  Vagrant thường gán hai giao diện cho mọi VM. Giao diện đầu tiên, mà mọi host
  đều được gán địa chỉ IP `10.0.2.15`, dùng cho lưu lượng bên ngoài được NAT.

  Điều này có thể gây vấn đề với flannel, vì flannel mặc định dùng giao diện đầu tiên trên host.
  Khi đó mọi host đều nghĩ rằng chúng có cùng một địa chỉ IP công cộng. Để tránh điều này,
  hãy truyền flag `--iface eth1` cho flannel để giao diện thứ hai được chọn.

## IP không công cộng được dùng cho container

Trong một số tình huống, các lệnh `kubectl logs` và `kubectl run` có thể trả về
các lỗi sau trên một cluster vốn hoạt động bình thường:

```console
Error from server: Get https://10.19.0.41:10250/containerLogs/default/mysql-ddc65b868-glc5m/mysql: dial tcp 10.19.0.41:10250: getsockopt: no route to host
```

- Điều này có thể do Kubernetes dùng một IP không thể giao tiếp với các IP khác trên
  subnet có vẻ giống nhau, có thể do chính sách của nhà cung cấp máy.
- DigitalOcean gán một IP công cộng cho `eth0` cùng một IP riêng dùng nội bộ
  làm anchor cho tính năng floating IP của họ, nhưng `kubelet` sẽ chọn IP riêng làm
  `InternalIP` của node thay vì IP công cộng.

  Hãy dùng `ip addr show` để kiểm tra tình huống này thay vì `ifconfig`, vì `ifconfig` sẽ
  không hiển thị địa chỉ IP alias gây lỗi. Ngoài ra, một API endpoint dành riêng cho
  DigitalOcean cho phép bạn truy vấn anchor IP từ droplet:

  ```sh
  curl http://169.254.169.254/metadata/v1/interfaces/public/0/anchor_ipv4/address
  ```

  Cách khắc phục là chỉ cho `kubelet` biết IP cần dùng bằng `--node-ip`.
  Khi dùng DigitalOcean, đó có thể là IP công cộng (gán cho `eth0`) hoặc
  IP riêng (gán cho `eth1`) nếu bạn muốn dùng mạng riêng
  tùy chọn. Bạn có thể dùng phần `kubeletExtraArgs` của
  [cấu trúc `NodeRegistrationOptions`](/docs/reference/config-api/kubeadm-config.v1beta4/#kubeadm-k8s-io-v1beta4-NodeRegistrationOptions)
  của kubeadm cho việc này.

  Sau đó khởi động lại `kubelet`:

  ```sh
  systemctl daemon-reload
  systemctl restart kubelet
  ```

## Các pod `coredns` ở trạng thái `CrashLoopBackOff` hoặc `Error`

Nếu bạn có các node chạy SELinux với phiên bản Docker cũ, bạn có thể gặp tình huống
các pod `coredns` không khởi động được. Để giải quyết, bạn có thể thử một trong các cách sau:

- Nâng cấp lên [phiên bản Docker mới hơn](/docs/setup/production-environment/container-runtimes/#docker).

- [Tắt SELinux](https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/6/html/security-enhanced_linux/sect-security-enhanced_linux-enabling_and_disabling_selinux-disabling_selinux).

- Sửa deployment `coredns` để đặt `allowPrivilegeEscalation` thành `true`:

```bash
kubectl -n kube-system get deployment coredns -o yaml | \
  sed 's/allowPrivilegeEscalation: false/allowPrivilegeEscalation: true/g' | \
  kubectl apply -f -
```

Một nguyên nhân khác khiến CoreDNS ở trạng thái `CrashLoopBackOff` là khi một Pod CoreDNS được triển khai trong Kubernetes phát hiện một vòng lặp (loop).
[Một số cách khắc phục](https://github.com/coredns/coredns/tree/master/plugin/loop#troubleshooting-loops-in-kubernetes-clusters)
có sẵn để tránh việc Kubernetes cố khởi động lại Pod CoreDNS mỗi lần CoreDNS phát hiện vòng lặp và thoát.

{{< warning title="Cảnh báo" >}}
Tắt SELinux hoặc đặt `allowPrivilegeEscalation` thành `true` có thể làm ảnh hưởng
đến bảo mật của cluster.
{{< /warning >}}

## Các pod etcd khởi động lại liên tục

Nếu bạn gặp lỗi sau:

```
rpc error: code = 2 desc = oci runtime error: exec failed: container_linux.go:247: starting container process caused "process_linux.go:110: decoding init error from pipe caused \"read parent: connection reset by peer\""
```

Vấn đề này xuất hiện nếu bạn chạy CentOS 7 với Docker 1.13.1.84.
Phiên bản Docker này có thể ngăn kubelet thực thi lệnh trong container etcd.

Để khắc phục, hãy chọn một trong các cách sau:

- Quay về phiên bản Docker cũ hơn, chẳng hạn 1.13.1-75

  ```
  dnf downgrade docker-1.13.1-75.git8633870.el7.centos.x86_64 docker-client-1.13.1-75.git8633870.el7.centos.x86_64 docker-common-1.13.1-75.git8633870.el7.centos.x86_64
  ```

- Cài một trong các phiên bản được khuyến nghị mới hơn, chẳng hạn 18.06:

  ```bash
  sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
  dnf install docker-ce-18.06.1.ce-3.el7.x86_64
  ```

## Không thể truyền danh sách giá trị phân tách bằng dấu phẩy cho các đối số trong flag `--component-extra-args`

Các flag của `kubeadm init` như `--component-extra-args` cho phép bạn truyền các đối số tùy chỉnh cho một thành phần
control-plane như kube-apiserver. Tuy nhiên, cơ chế này bị giới hạn do kiểu dữ liệu bên dưới dùng để phân tích
các giá trị (`mapStringString`).

Nếu bạn quyết định truyền một đối số hỗ trợ nhiều giá trị phân tách bằng dấu phẩy, chẳng hạn
`--apiserver-extra-args "enable-admission-plugins=LimitRanger,NamespaceExists"`, flag này sẽ lỗi với
`flag: malformed pair, expect string=string`. Điều này xảy ra vì danh sách đối số của
`--apiserver-extra-args` mong đợi các cặp `key=value`, và trong trường hợp này `NamespacesExists` bị coi
là một key thiếu giá trị.

Ngoài ra, bạn có thể thử tách các cặp `key=value` như sau:
`--apiserver-extra-args "enable-admission-plugins=LimitRanger,enable-admission-plugins=NamespaceExists"`
nhưng cách này sẽ khiến key `enable-admission-plugins` chỉ có giá trị `NamespaceExists`.

Một cách khắc phục đã biết là dùng [tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) của kubeadm.

## kube-proxy được lập lịch trước khi node được cloud-controller-manager khởi tạo

Trong các kịch bản cloud provider, kube-proxy có thể được lập lịch lên các node worker mới trước khi
cloud-controller-manager khởi tạo địa chỉ của node. Điều này khiến kube-proxy không
lấy đúng địa chỉ IP của node và gây ảnh hưởng dây chuyền lên chức năng proxy quản lý
load balancer.

Bạn có thể thấy lỗi sau trong các Pod kube-proxy:

```
server.go:610] Failed to retrieve node IP: host IP unknown; known addresses: []
proxier.go:340] invalid nodeIP, initializing kube-proxy with 127.0.0.1 as nodeIP
```

Một giải pháp đã biết là patch DaemonSet kube-proxy để cho phép lập lịch nó lên các node control-plane
bất kể điều kiện của chúng, đồng thời không cho nó chạy trên các node khác cho đến khi các điều kiện bảo vệ ban đầu
của chúng không còn:

```
kubectl -n kube-system patch ds kube-proxy -p='{
  "spec": {
    "template": {
      "spec": {
        "tolerations": [
          {
            "key": "CriticalAddonsOnly",
            "operator": "Exists"
          },
          {
            "effect": "NoSchedule",
            "key": "node-role.kubernetes.io/control-plane"
          }
        ]
      }
    }
  }
}'
```

Issue theo dõi cho vấn đề này nằm [ở đây](https://github.com/kubernetes/kubeadm/issues/1027).

## `/usr` được mount ở chế độ chỉ đọc trên các node {#usr-mounted-read-only}

Trên các bản phân phối Linux như Fedora CoreOS hoặc Flatcar Container Linux, thư mục `/usr` được mount dưới dạng hệ thống tệp chỉ đọc.
Để hỗ trợ [flex-volume](https://github.com/kubernetes/community/blob/ab55d85/contributors/devel/sig-storage/flexvolume.md),
các thành phần Kubernetes như kubelet và kube-controller-manager dùng đường dẫn mặc định
`/usr/libexec/kubernetes/kubelet-plugins/volume/exec/`, nhưng thư mục flex-volume _phải ghi được_
để tính năng này hoạt động.

{{< note title="Lưu ý" >}}
FlexVolume đã bị deprecated từ bản phát hành Kubernetes v1.23.
{{< /note >}}

Để khắc phục vấn đề này, bạn có thể cấu hình thư mục flex-volume bằng
[tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) của kubeadm.

Trên Node control-plane chính (được tạo bằng `kubeadm init`), hãy truyền tệp sau
bằng `--config`:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
nodeRegistration:
  kubeletExtraArgs:
  - name: "volume-plugin-dir"
    value: "/opt/libexec/kubernetes/kubelet-plugins/volume/exec/"
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
controllerManager:
  extraArgs:
  - name: "flex-volume-plugin-dir"
    value: "/opt/libexec/kubernetes/kubelet-plugins/volume/exec/"
```

Trên các Node join:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: JoinConfiguration
nodeRegistration:
  kubeletExtraArgs:
  - name: "volume-plugin-dir"
    value: "/opt/libexec/kubernetes/kubelet-plugins/volume/exec/"
```

Ngoài ra, bạn có thể sửa `/etc/fstab` để mount `/usr` ở chế độ ghi được, nhưng xin lưu ý
rằng đây là thay đổi một nguyên tắc thiết kế của bản phân phối Linux.

## `kubeadm upgrade plan` in ra thông báo lỗi `context deadline exceeded`

Thông báo lỗi này xuất hiện khi nâng cấp một cluster Kubernetes bằng `kubeadm` trong
trường hợp chạy etcd bên ngoài. Đây không phải là lỗi nghiêm trọng và xảy ra vì
các phiên bản kubeadm cũ hơn thực hiện kiểm tra phiên bản trên cluster etcd bên ngoài.
Bạn có thể tiếp tục với `kubeadm upgrade apply ...`.

Vấn đề này đã được sửa từ phiên bản 1.19.

## `kubeadm reset` unmount `/var/lib/kubelet`

Nếu `/var/lib/kubelet` đang được mount, việc thực hiện `kubeadm reset` sẽ unmount nó.

Để khắc phục, hãy mount lại thư mục `/var/lib/kubelet` sau khi thực hiện thao tác `kubeadm reset`.

Đây là một regression được đưa vào ở kubeadm 1.15. Vấn đề đã được sửa ở 1.20.

## Không thể dùng metrics-server một cách an toàn trong cluster kubeadm

Trong một cluster kubeadm, [metrics-server](https://github.com/kubernetes-sigs/metrics-server)
có thể được dùng theo cách không an toàn bằng cách truyền `--kubelet-insecure-tls` cho nó. Cách này không được khuyến nghị cho các cluster production.

Nếu bạn muốn dùng TLS giữa metrics-server và kubelet thì có một vấn đề,
vì kubeadm triển khai một serving certificate tự ký cho kubelet. Điều này có thể gây ra các lỗi sau
ở phía metrics-server:

```
x509: certificate signed by unknown authority
x509: certificate is valid for IP-foo not IP-bar
```

Xem [Bật serving certificate của kubelet được ký đúng cách](/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#kubelet-serving-certs)
để hiểu cách cấu hình các kubelet trong cluster kubeadm có serving certificate được ký đúng cách.

Xem thêm [Cách chạy metrics-server một cách an toàn](https://github.com/kubernetes-sigs/metrics-server/blob/master/FAQ.md#how-to-run-metrics-server-securely).

## Nâng cấp thất bại do hash của etcd không thay đổi

Chỉ áp dụng khi nâng cấp một node control plane bằng binary kubeadm v1.28.3 trở lên,
trong đó node hiện đang do các phiên bản kubeadm v1.28.0, v1.28.1 hoặc v1.28.2 quản lý.

Đây là thông báo lỗi bạn có thể gặp:

```
[upgrade/etcd] Failed to upgrade etcd: couldn't upgrade control plane. kubeadm has tried to recover everything into the earlier state. Errors faced: static Pod hash for component etcd on Node kinder-upgrade-control-plane-1 did not change after 5m0s: timed out waiting for the condition
[upgrade/etcd] Waiting for previous etcd to become available
I0907 10:10:09.109104    3704 etcd.go:588] [etcd] attempting to see if all cluster endpoints ([https://172.17.0.6:2379/ https://172.17.0.4:2379/ https://172.17.0.3:2379/]) are available 1/10
[upgrade/etcd] Etcd was rolled back and is now available
static Pod hash for component etcd on Node kinder-upgrade-control-plane-1 did not change after 5m0s: timed out waiting for the condition
couldn't upgrade control plane. kubeadm has tried to recover everything into the earlier state. Errors faced
k8s.io/kubernetes/cmd/kubeadm/app/phases/upgrade.rollbackOldManifests
	cmd/kubeadm/app/phases/upgrade/staticpods.go:525
k8s.io/kubernetes/cmd/kubeadm/app/phases/upgrade.upgradeComponent
	cmd/kubeadm/app/phases/upgrade/staticpods.go:254
k8s.io/kubernetes/cmd/kubeadm/app/phases/upgrade.performEtcdStaticPodUpgrade
	cmd/kubeadm/app/phases/upgrade/staticpods.go:338
...
```

Nguyên nhân của lỗi này là các phiên bản bị ảnh hưởng tạo ra một tệp manifest etcd với
các giá trị mặc định không mong muốn trong PodSpec. Điều này dẫn đến chênh lệch khi so sánh manifest,
và kubeadm sẽ mong đợi hash của Pod thay đổi, nhưng kubelet sẽ không bao giờ cập nhật hash.

Có hai cách khắc phục vấn đề này nếu bạn gặp nó trong cluster của mình:

- Có thể bỏ qua việc nâng cấp etcd giữa các phiên bản bị ảnh hưởng và v1.28.3 (hoặc mới hơn) bằng cách dùng:

  ```shell
  kubeadm upgrade {apply|node} [version] --etcd-upgrade=false
  ```

  Không nên làm vậy nếu một phiên bản etcd mới đã được đưa vào bởi một bản vá v1.28 muộn hơn.

- Trước khi nâng cấp, hãy patch manifest của static Pod etcd để gỡ các thuộc tính mặc định gây vấn đề:

  ```patch
  diff --git a/etc/kubernetes/manifests/etcd_defaults.yaml b/etc/kubernetes/manifests/etcd_origin.yaml
  index d807ccbe0aa..46b35f00e15 100644
  --- a/etc/kubernetes/manifests/etcd_defaults.yaml
  +++ b/etc/kubernetes/manifests/etcd_origin.yaml
  @@ -43,7 +43,6 @@ spec:
          scheme: HTTP
        initialDelaySeconds: 10
        periodSeconds: 10
  -      successThreshold: 1
        timeoutSeconds: 15
      name: etcd
      resources:
  @@ -59,26 +58,18 @@ spec:
          scheme: HTTP
        initialDelaySeconds: 10
        periodSeconds: 10
  -      successThreshold: 1
        timeoutSeconds: 15
  -    terminationMessagePath: /dev/termination-log
  -    terminationMessagePolicy: File
      volumeMounts:
      - mountPath: /var/lib/etcd
        name: etcd-data
      - mountPath: /etc/kubernetes/pki/etcd
        name: etcd-certs
  -  dnsPolicy: ClusterFirst
  -  enableServiceLinks: true
    hostNetwork: true
    priority: 2000001000
    priorityClassName: system-node-critical
  -  restartPolicy: Always
  -  schedulerName: default-scheduler
    securityContext:
      seccompProfile:
        type: RuntimeDefault
  -  terminationGracePeriodSeconds: 30
    volumes:
    - hostPath:
        path: /etc/kubernetes/pki/etcd
  ```

Bạn có thể tìm thêm thông tin trong
[issue theo dõi](https://github.com/kubernetes/kubeadm/issues/2927) của bug này.
