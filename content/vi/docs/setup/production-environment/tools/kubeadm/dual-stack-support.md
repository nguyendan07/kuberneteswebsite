---
title: Hỗ trợ dual-stack với kubeadm
content_type: task
weight: 100
min-kubernetes-server-version: 1.21
---

<!-- overview -->

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

Cluster Kubernetes của bạn hỗ trợ mạng [dual-stack](/docs/concepts/services-networking/dual-stack/),
nghĩa là mạng của cluster cho phép bạn dùng cả hai họ địa chỉ.
Trong một cluster, control plane có thể gán đồng thời một địa chỉ IPv4 và một địa chỉ IPv6 cho một
{{< glossary_tooltip text="Pod" term_id="pod" >}} hoặc một {{< glossary_tooltip text="Service" term_id="service" >}}.

<!-- body -->

## {{% heading "prerequisites" %}}

Bạn cần cài đặt công cụ {{< glossary_tooltip text="kubeadm" term_id="kubeadm" >}},
theo các bước trong [Cài đặt kubeadm](/docs/setup/production-environment/tools/kubeadm/install-kubeadm/).

Với mỗi máy chủ mà bạn muốn dùng làm {{< glossary_tooltip text="node" term_id="node" >}},
hãy đảm bảo máy chủ đó cho phép chuyển tiếp (forward) IPv6.

### Bật chuyển tiếp gói tin IPv6 {#prerequisite-ipv6-forwarding}

Để kiểm tra chuyển tiếp gói tin IPv6 đã được bật hay chưa:

```bash
sysctl net.ipv6.conf.all.forwarding
```
Nếu kết quả là `net.ipv6.conf.all.forwarding = 1` thì tính năng này đã được bật.
Ngược lại, nó chưa được bật.

Để bật chuyển tiếp gói tin IPv6 thủ công:

```bash
# sysctl params required by setup, params persist across reboots
cat <<EOF | sudo tee -a /etc/sysctl.d/k8s.conf
net.ipv6.conf.all.forwarding = 1
EOF

# Apply sysctl params without reboot
sudo sysctl --system
```


Bạn cần có một dải địa chỉ IPv4 và một dải địa chỉ IPv6 để sử dụng. Người vận hành cluster thường
dùng các dải địa chỉ riêng (private) cho IPv4. Với IPv6, người vận hành cluster thường chọn một khối
địa chỉ global unicast trong `2000::/3`, dùng một dải đã được cấp cho người vận hành đó.
Bạn không cần định tuyến các dải địa chỉ IP của cluster ra Internet công cộng.

Kích thước của các dải địa chỉ IP được cấp phát phải phù hợp với số lượng Pod và
Service mà bạn dự định chạy.

{{< note title="Lưu ý" >}}
Nếu bạn đang nâng cấp một cluster hiện có bằng lệnh `kubeadm upgrade`,
`kubeadm` không hỗ trợ thay đổi dải địa chỉ IP của Pod
("cluster CIDR") cũng như dải địa chỉ của Service trong cluster ("Service CIDR").
{{< /note >}}

### Tạo một cluster dual-stack

Để tạo một cluster dual-stack bằng `kubeadm init`, bạn có thể truyền các đối số dòng lệnh
tương tự như ví dụ sau:

```shell
# These address ranges are examples
kubeadm init --pod-network-cidr=10.244.0.0/16,2001:db8:42:0::/56 --service-cidr=10.96.0.0/16,2001:db8:42:1::/112
```

Để dễ hiểu hơn, đây là một ví dụ về
[tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) kubeadm
`kubeadm-config.yaml` cho node control plane dual-stack chính.

```yaml
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
networking:
  podSubnet: 10.244.0.0/16,2001:db8:42:0::/56
  serviceSubnet: 10.96.0.0/16,2001:db8:42:1::/112
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
localAPIEndpoint:
  advertiseAddress: "10.100.0.1"
  bindPort: 6443
nodeRegistration:
  kubeletExtraArgs:
  - name: "node-ip"
    value: "10.100.0.2,fd00:1:2:3::2"
```

`advertiseAddress` trong InitConfiguration chỉ định địa chỉ IP mà API Server
sẽ quảng bá là đang lắng nghe. Giá trị của `advertiseAddress` bằng với
flag `--apiserver-advertise-address` của `kubeadm init`.

Chạy kubeadm để khởi tạo node control plane dual-stack:

```shell
kubeadm init --config=kubeadm-config.yaml
```

Các flag `--node-cidr-mask-size-ipv4|--node-cidr-mask-size-ipv6` của kube-controller-manager
được đặt giá trị mặc định. Xem [cấu hình dual-stack IPv4/IPv6](/docs/concepts/services-networking/dual-stack#configure-ipv4-ipv6-dual-stack).

{{< note title="Lưu ý" >}}
Flag `--apiserver-advertise-address` không hỗ trợ dual-stack.
{{< /note >}}

### Join một node vào cluster dual-stack

Trước khi join một node, hãy đảm bảo node đó có giao diện mạng định tuyến được IPv6 và cho phép chuyển tiếp IPv6.

Đây là một ví dụ về [tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) kubeadm
`kubeadm-config.yaml` để join một node worker vào cluster.

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: JoinConfiguration
discovery:
  bootstrapToken:
    apiServerEndpoint: 10.100.0.1:6443
    token: "clvldh.vjjwg16ucnhp94qr"
    caCertHashes:
    - "sha256:a4863cde706cfc580a439f842cc65d5ef112b7b2be31628513a9881cf0d9fe0e"
    # change auth info above to match the actual token and CA certificate hash for your cluster
nodeRegistration:
  kubeletExtraArgs:
  - name: "node-ip"
    value: "10.100.0.2,fd00:1:2:3::3"
```

Ngoài ra, đây là một ví dụ về [tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) kubeadm
`kubeadm-config.yaml` để join thêm một node control plane khác vào cluster.

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: JoinConfiguration
controlPlane:
  localAPIEndpoint:
    advertiseAddress: "10.100.0.2"
    bindPort: 6443
discovery:
  bootstrapToken:
    apiServerEndpoint: 10.100.0.1:6443
    token: "clvldh.vjjwg16ucnhp94qr"
    caCertHashes:
    - "sha256:a4863cde706cfc580a439f842cc65d5ef112b7b2be31628513a9881cf0d9fe0e"
    # change auth info above to match the actual token and CA certificate hash for your cluster
nodeRegistration:
  kubeletExtraArgs:
  - name: "node-ip"
    value: "10.100.0.2,fd00:1:2:3::4"
```

`advertiseAddress` trong JoinConfiguration.controlPlane chỉ định địa chỉ IP mà
API Server sẽ quảng bá là đang lắng nghe. Giá trị của `advertiseAddress` bằng với
flag `--apiserver-advertise-address` của `kubeadm join`.

```shell
kubeadm join --config=kubeadm-config.yaml
```

### Tạo một cluster single-stack

{{< note title="Lưu ý" >}}
Hỗ trợ dual-stack không có nghĩa là bạn bắt buộc phải dùng địa chỉ dual-stack.
Bạn có thể triển khai một cluster single-stack có bật tính năng mạng dual-stack.
{{< /note >}}

Để dễ hiểu hơn, đây là một ví dụ về
[tệp cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) kubeadm
`kubeadm-config.yaml` cho node control plane single-stack.

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
networking:
  podSubnet: 10.244.0.0/16
  serviceSubnet: 10.96.0.0/16
```

## {{% heading "whatsnext" %}}

* [Xác thực mạng dual-stack IPv4/IPv6](/docs/tasks/network/validate-dual-stack)
* Đọc về mạng cluster [dual-stack](/docs/concepts/services-networking/dual-stack/)
* Tìm hiểu thêm về [định dạng cấu hình](/docs/reference/config-api/kubeadm-config.v1beta4/) của kubeadm
