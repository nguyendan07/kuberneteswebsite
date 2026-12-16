---
title: Tùy chỉnh các thành phần bằng kubeadm API
content_type: concept
weight: 40
---

<!-- overview -->

Trang này trình bày cách tùy chỉnh các thành phần mà kubeadm triển khai. Với các thành phần của control plane,
bạn có thể dùng các flag trong cấu trúc `ClusterConfiguration` hoặc dùng patch cho từng node. Với kubelet
và kube-proxy, bạn lần lượt dùng `KubeletConfiguration` và `KubeProxyConfiguration`.

Tất cả các tùy chọn này đều có thể thiết lập qua kubeadm configuration API.
Để biết chi tiết về từng trường trong cấu hình, bạn có thể xem
[các trang tham chiếu API](/docs/reference/config-api/kubeadm-config.v1beta4/).

{{< note title="Lưu ý" >}}
Để cấu hình lại một cluster đã được tạo, xem
[Cấu hình lại một cluster kubeadm](/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure).
{{< /note >}}

<!-- body -->

## Tùy chỉnh control plane bằng các flag trong `ClusterConfiguration`

Đối tượng `ClusterConfiguration` của kubeadm cho phép người dùng ghi đè các flag mặc định
truyền cho các thành phần control plane như APIServer, ControllerManager, Scheduler và Etcd.
Các thành phần được định nghĩa bằng những cấu trúc sau:

- `apiServer`
- `controllerManager`
- `scheduler`
- `etcd`

Các cấu trúc này đều có một trường chung là `extraArgs`, gồm các cặp `name` / `value`.
Để ghi đè một flag của một thành phần control plane:

1.  Thêm `extraArgs` phù hợp vào cấu hình của bạn.
2.  Thêm các flag vào trường `extraArgs`.
3.  Chạy `kubeadm init` với `--config <YOUR CONFIG YAML>`.

{{< note title="Lưu ý" >}}
Bạn có thể tạo một đối tượng `ClusterConfiguration` với các giá trị mặc định bằng cách chạy `kubeadm config print init-defaults`
và lưu kết quả vào một tệp tùy ý.
{{< /note >}}

{{< note title="Lưu ý" >}}
Hiện tại, đối tượng `ClusterConfiguration` có phạm vi toàn cục trong các cluster kubeadm. Điều này có nghĩa là mọi flag bạn thêm
sẽ áp dụng cho tất cả các instance của cùng một thành phần trên các node khác nhau. Để áp dụng cấu hình riêng cho từng thành phần
trên các node khác nhau, bạn có thể dùng [patch](#patches).
{{< /note >}}

{{< note title="Lưu ý" >}}
Hiện chưa hỗ trợ flag (key) trùng lặp, tức là truyền cùng một flag `--foo` nhiều lần.
Để giải quyết, bạn phải dùng [patch](#patches).
{{< /note >}}

### Các flag của APIServer

Để biết chi tiết, xem [tài liệu tham chiếu của kube-apiserver](/docs/reference/command-line-tools-reference/kube-apiserver/).

Ví dụ sử dụng:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: v1.16.0
apiServer:
  extraArgs:
  - name: "enable-admission-plugins"
    value: "AlwaysPullImages,DefaultStorageClass"
  - name: "audit-log-path"
    value: "/home/johndoe/audit.log"
```

### Các flag của ControllerManager

Để biết chi tiết, xem [tài liệu tham chiếu của kube-controller-manager](/docs/reference/command-line-tools-reference/kube-controller-manager/).

Ví dụ sử dụng:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: v1.16.0
controllerManager:
  extraArgs:
  - name: "cluster-signing-key-file"
    value: "/home/johndoe/keys/ca.key"
  - name: "deployment-controller-sync-period"
    value: "50"
```

### Các flag của Scheduler

Để biết chi tiết, xem [tài liệu tham chiếu của kube-scheduler](/docs/reference/command-line-tools-reference/kube-scheduler/).

Ví dụ sử dụng:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: v1.16.0
scheduler:
  extraArgs:
  - name: "config"
    value: "/etc/kubernetes/scheduler-config.yaml"
  extraVolumes:
    - name: schedulerconfig
      hostPath: /home/johndoe/schedconfig.yaml
      mountPath: /etc/kubernetes/scheduler-config.yaml
      readOnly: true
      pathType: "File"
```

### Các flag của Etcd

Để biết chi tiết, xem [tài liệu của etcd server](https://etcd.io/docs/).

Ví dụ sử dụng:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
etcd:
  local:
    extraArgs:
    - name: "election-timeout"
      value: 1000
```

## Tùy chỉnh bằng patch {#patches}

{{< feature-state for_k8s_version="v1.22" state="beta" >}}

Kubeadm cho phép bạn truyền một thư mục chứa các tệp patch vào `InitConfiguration`,
`JoinConfiguration` và `UpgradeConfiguration`
trên từng node riêng lẻ. Các patch này có thể dùng làm bước tùy chỉnh cuối cùng trước khi cấu hình của thành phần
được ghi xuống đĩa.

Bạn có thể truyền tệp này cho `kubeadm init` bằng `--config <YOUR CONFIG YAML>`:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
patches:
  directory: /home/user/somedir
```

{{< note title="Lưu ý" >}}
Với `kubeadm init`, bạn có thể truyền một tệp chứa cả `ClusterConfiguration` và `InitConfiguration`
phân tách bằng `---`.
{{< /note >}}

Bạn có thể truyền tệp này cho `kubeadm join` bằng `--config <YOUR CONFIG YAML>`:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: JoinConfiguration
patches:
  directory: /home/user/somedir
```

Nếu bạn dùng `kubeadm upgrade apply` và `kubeadm upgrade node` để nâng cấp các node kubeadm,
bạn phải cung cấp lại cùng các patch đó để phần tùy chỉnh được giữ nguyên sau khi nâng cấp.

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: UpgradeConfiguration
apply:
  patches:
    directory: /home/user/somedir
```

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: UpgradeConfiguration
node:
  patches:
    directory: /home/user/somedir
```

Thư mục phải chứa các tệp có tên theo dạng `target[suffix][+patchtype].extension`.
Ví dụ, `kube-apiserver0+merge.yaml` hoặc chỉ `etcd.json`.
Các tệp patch trong thư mục con cũng được đọc, theo cách đệ quy và theo thứ tự từ điển (depth-first).

- `target` có thể là một trong các giá trị `kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, `etcd`,
`kubeletconfiguration` và `corednsdeployment`.
- `suffix` là một chuỗi tùy chọn, dùng để xác định patch nào được áp dụng trước theo thứ tự
chữ và số.
- `patchtype` có thể là `strategic`, `merge` hoặc `json`, và phải khớp với các định dạng patch
[được kubectl hỗ trợ](/docs/tasks/manage-kubernetes-objects/update-api-object-kubectl-patch).
`patchtype` mặc định là `strategic`.
- `extension` phải là `json` hoặc `yaml`.

<a id="customizing-the-kubelet"></a>
## Tùy chỉnh kubelet {#kubelet}

Để tùy chỉnh kubelet, bạn có thể thêm một [`KubeletConfiguration`](/docs/reference/config-api/kubelet-config.v1beta1/)
cạnh `ClusterConfiguration` hoặc `InitConfiguration`, phân tách bằng `---` trong cùng một tệp cấu hình.
Sau đó bạn truyền tệp này cho `kubeadm init` và kubeadm sẽ áp dụng cùng một `KubeletConfiguration` cơ sở
cho tất cả các node trong cluster.

Để áp dụng cấu hình riêng cho từng instance lên trên `KubeletConfiguration` cơ sở, bạn có thể dùng
[patch target `kubeletconfiguration`](#patches).

Ngoài ra, bạn có thể dùng các flag của kubelet để ghi đè bằng cách truyền chúng qua trường
`nodeRegistration.kubeletExtraArgs`, được cả `InitConfiguration` và `JoinConfiguration` hỗ trợ.
Một số flag của kubelet đã bị deprecated, vì vậy hãy kiểm tra trạng thái của chúng trong
[tài liệu tham chiếu của kubelet](/docs/reference/command-line-tools-reference/kubelet) trước khi dùng.

Để biết thêm chi tiết, xem [Cấu hình từng kubelet trong cluster bằng kubeadm](/docs/setup/production-environment/tools/kubeadm/kubelet-integration)

## Tùy chỉnh kube-proxy

Để tùy chỉnh kube-proxy, bạn có thể truyền một `KubeProxyConfiguration` cạnh `ClusterConfiguration` hoặc
`InitConfiguration` vào `kubeadm init`, phân tách bằng `---`.

Để biết thêm chi tiết, bạn có thể xem [các trang tham chiếu API](/docs/reference/config-api/kubeadm-config.v1beta4/).

{{< note title="Lưu ý" >}}
kubeadm triển khai kube-proxy dưới dạng {{< glossary_tooltip text="DaemonSet" term_id="daemonset" >}}, nghĩa là
`KubeProxyConfiguration` sẽ áp dụng cho tất cả các instance của kube-proxy trong cluster.
{{< /note >}}

## Tùy chỉnh CoreDNS

kubeadm cho phép bạn tùy chỉnh Deployment của CoreDNS bằng các patch nhắm vào
[patch target `corednsdeployment`](#patches).

Hiện chưa hỗ trợ patch cho các đối tượng API khác liên quan đến CoreDNS, như
{{< glossary_tooltip text="ConfigMap" term_id="configmap" >}} `kube-system/coredns`.
Bạn phải tự patch các đối tượng này bằng kubectl, rồi tạo lại các
{{< glossary_tooltip text="Pod" term_id="pod" >}} của CoreDNS sau đó.

Ngoài ra, bạn có thể tắt Deployment CoreDNS do kubeadm tạo bằng cách thêm tùy chọn sau
vào `ClusterConfiguration`:

```yaml
dns:
  disabled: true
```

Đồng thời, bằng cách chạy lệnh sau:

```shell
kubeadm init phase addon coredns --print-manifest --config my-config.yaml`
```

bạn có thể lấy tệp manifest mà kubeadm sẽ tạo cho CoreDNS trong thiết lập của bạn.
