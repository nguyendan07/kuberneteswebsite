---
title: Cấu hình từng kubelet trong cluster bằng kubeadm
content_type: concept
weight: 80
---

<!-- overview -->

{{% dockershim-removal %}}

{{< feature-state for_k8s_version="v1.11" state="stable" >}}

Vòng đời của công cụ CLI kubeadm tách biệt với
[kubelet](/docs/reference/command-line-tools-reference/kubelet), một daemon chạy
trên mỗi node trong cluster Kubernetes. Người dùng chạy công cụ CLI kubeadm khi khởi tạo
hoặc nâng cấp Kubernetes, trong khi kubelet luôn chạy nền.

Vì kubelet là một daemon, nó cần được duy trì bởi một loại init system hoặc service manager nào đó.
Khi kubelet được cài bằng gói DEB hoặc RPM, systemd được cấu hình để quản lý kubelet.
Bạn có thể dùng một service manager khác, nhưng cần tự cấu hình thủ công.

Một số chi tiết cấu hình kubelet cần giống nhau trên tất cả các kubelet trong cluster, trong khi
các khía cạnh cấu hình khác cần đặt riêng cho từng kubelet để phù hợp với các đặc điểm khác nhau của
từng máy (như hệ điều hành, lưu trữ và mạng). Bạn có thể tự quản lý cấu hình
của các kubelet theo cách thủ công, nhưng giờ đây kubeadm cung cấp kiểu API `KubeletConfiguration` để
[quản lý tập trung cấu hình kubelet](#configure-kubelets-using-kubeadm).

<!-- body -->

## Các mẫu cấu hình kubelet

Các phần sau mô tả những mẫu cấu hình kubelet được đơn giản hóa nhờ
dùng kubeadm, thay vì quản lý cấu hình kubelet của từng Node theo cách thủ công.

### Lan truyền cấu hình cấp cluster tới từng kubelet {#propagating-cluster-level-configuration-to-each-kubelet}

Bạn có thể cung cấp cho kubelet các giá trị mặc định để các lệnh `kubeadm init` và `kubeadm join` sử dụng.
Một số ví dụ đáng chú ý là dùng một container runtime khác hoặc đặt subnet mặc định
cho các service.

Nếu bạn muốn các service dùng subnet `10.96.0.0/12` làm mặc định, bạn có thể truyền
tham số `--service-cidr` cho kubeadm:

```bash
kubeadm init --service-cidr 10.96.0.0/12
```

Các IP ảo cho service giờ được cấp phát từ subnet này. Bạn cũng cần đặt địa chỉ DNS mà
kubelet sử dụng, bằng flag `--cluster-dns`. Thiết lập này cần giống nhau trên mọi kubelet
ở mọi node quản lý và Node trong cluster. Kubelet cung cấp một đối tượng API có cấu trúc, có phiên bản,
có thể cấu hình hầu hết các tham số trong kubelet và đẩy cấu hình này tới từng
kubelet đang chạy trong cluster. Đối tượng này có tên là
[`KubeletConfiguration`](/docs/reference/config-api/kubelet-config.v1beta1/).
`KubeletConfiguration` cho phép người dùng chỉ định các flag, chẳng hạn các địa chỉ IP DNS của cluster, dưới dạng
danh sách giá trị gắn với một key viết theo camelCase, như ví dụ sau:

```yaml
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
clusterDNS:
- 10.96.0.10
```

Để biết thêm chi tiết về `KubeletConfiguration`, hãy xem [phần này](#configure-kubelets-using-kubeadm).

### Cung cấp chi tiết cấu hình riêng cho từng instance {#providing-instance-specific-configuration-details}

Một số host cần cấu hình kubelet riêng do khác biệt về phần cứng, hệ điều hành,
mạng hoặc các tham số đặc thù của host. Danh sách sau đưa ra một vài ví dụ.

- Đường dẫn tới tệp phân giải DNS, được chỉ định bởi flag cấu hình kubelet `--resolv-conf`,
  có thể khác nhau giữa các hệ điều hành, hoặc tùy theo việc bạn có dùng
  `systemd-resolved` hay không. Nếu đường dẫn này sai, việc phân giải DNS sẽ thất bại trên Node có kubelet
  được cấu hình không đúng.

- Trường `.metadata.name` của đối tượng API Node được đặt mặc định là hostname của máy,
  trừ khi bạn dùng cloud provider. Bạn có thể dùng flag `--hostname-override` để ghi đè
  hành vi mặc định nếu cần chỉ định tên Node khác với hostname của máy.

- Hiện tại, kubelet không thể tự động phát hiện cgroup driver mà container runtime sử dụng,
  nhưng giá trị của `--cgroup-driver` phải khớp với cgroup driver mà container runtime sử dụng để đảm bảo
  kubelet hoạt động ổn định.

- Để chỉ định container runtime, bạn phải đặt endpoint của nó bằng flag
`--container-runtime-endpoint=<path>`.

Cách được khuyến nghị để áp dụng cấu hình riêng cho từng instance như vậy là dùng
[các patch `KubeletConfiguration`](/docs/setup/production-environment/tools/kubeadm/control-plane-flags#patches).

## Cấu hình kubelet bằng kubeadm {#configure-kubelets-using-kubeadm}

Bạn có thể cấu hình kubelet mà kubeadm sẽ khởi động nếu truyền một đối tượng API
[`KubeletConfiguration`](/docs/reference/config-api/kubelet-config.v1beta1/) tùy chỉnh
qua một tệp cấu hình, như sau: `kubeadm ... --config some-config-file.yaml`.

Bằng cách gọi `kubeadm config print init-defaults --component-configs KubeletConfiguration`, bạn có thể
xem tất cả các giá trị mặc định của cấu trúc này.

Bạn cũng có thể áp dụng các patch riêng cho từng instance lên trên `KubeletConfiguration` cơ sở.
Xem [Tùy chỉnh kubelet](/docs/setup/production-environment/tools/kubeadm/control-plane-flags#customizing-the-kubelet)
để biết thêm chi tiết.

### Quy trình khi dùng `kubeadm init`

Khi bạn gọi `kubeadm init`, cấu hình kubelet được ghi (marshal) xuống đĩa
tại `/var/lib/kubelet/config.yaml`, đồng thời được tải lên một ConfigMap `kubelet-config`
trong namespace `kube-system` của cluster.
Ngoài ra, công cụ kubeadm phát hiện CRI socket trên node và ghi thông tin của nó
(gồm đường dẫn socket) vào một cấu hình cục bộ, `/var/lib/kubelet/instance-config.yaml`.
Một tệp cấu hình kubelet cũng được ghi vào `/etc/kubernetes/kubelet.conf`
với cấu hình cơ sở áp dụng cho toàn cluster, dành cho tất cả các kubelet trong cluster. Tệp cấu hình này
trỏ tới các client certificate cho phép kubelet giao tiếp với API server. Điều này
đáp ứng nhu cầu
[lan truyền cấu hình cấp cluster tới từng kubelet](#propagating-cluster-level-configuration-to-each-kubelet).

Để giải quyết mẫu thứ hai là
[cung cấp chi tiết cấu hình riêng cho từng instance](#providing-instance-specific-configuration-details),
kubeadm ghi một tệp môi trường vào `/var/lib/kubelet/kubeadm-flags.env`, chứa danh sách
các flag sẽ truyền cho kubelet khi nó khởi động. Các flag được trình bày trong tệp như sau:

```bash
KUBELET_KUBEADM_ARGS="--flag1=value1 --flag2=value2 ..."
```

Ngoài các flag dùng khi khởi động kubelet, tệp này còn chứa các tham số
động như cgroup driver.

Sau khi ghi hai tệp này xuống đĩa, kubeadm cố gắng chạy hai
lệnh sau, nếu bạn dùng systemd:

```bash
systemctl daemon-reload && systemctl restart kubelet
```

Nếu việc reload và restart thành công, quy trình `kubeadm init` thông thường sẽ tiếp tục.

### Quy trình khi dùng `kubeadm join`

Khi bạn chạy `kubeadm join`, kubeadm dùng thông tin xác thực Bootstrap Token để thực hiện
TLS bootstrap, qua đó lấy thông tin xác thực cần thiết để tải ConfigMap
`kubelet-config` và ghi nó vào `/var/lib/kubelet/config.yaml`.
Ngoài ra, công cụ kubeadm phát hiện CRI socket trên node và ghi thông tin của nó
(gồm đường dẫn socket) vào một cấu hình cục bộ, `/var/lib/kubelet/instance-config.yaml`.
Tệp môi trường động được tạo theo đúng cách như với `kubeadm init`.

Tiếp theo, `kubeadm` chạy hai lệnh sau để nạp cấu hình mới vào kubelet:

```bash
systemctl daemon-reload && systemctl restart kubelet
```

Sau khi kubelet nạp cấu hình mới, kubeadm ghi tệp KubeConfig
`/etc/kubernetes/bootstrap-kubelet.conf`, chứa một CA certificate và Bootstrap
Token. Kubelet dùng chúng để thực hiện TLS Bootstrap và nhận một
thông tin xác thực riêng, được lưu trong `/etc/kubernetes/kubelet.conf`.

Khi tệp `/etc/kubernetes/kubelet.conf` được ghi, kubelet đã hoàn tất TLS Bootstrap.
Kubeadm xóa tệp `/etc/kubernetes/bootstrap-kubelet.conf` sau khi hoàn tất TLS Bootstrap.

## Tệp drop-in của kubelet cho systemd {#the-kubelet-drop-in-file-for-systemd}

`kubeadm` đi kèm cấu hình cho biết systemd nên chạy kubelet như thế nào.
Lưu ý rằng lệnh CLI kubeadm không bao giờ chạm vào tệp drop-in này.

Tệp cấu hình này do [gói](https://github.com/kubernetes/release/blob/cd53840/cmd/krel/templates/latest/kubeadm/10-kubeadm.conf) `kubeadm`
cài đặt, được ghi vào
`/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf` và được systemd sử dụng.
Nó bổ sung cho
[`kubelet.service`](https://github.com/kubernetes/release/blob/cd53840/cmd/krel/templates/latest/kubelet/kubelet.service) cơ bản.

Nếu muốn ghi đè thêm, bạn có thể tạo thư mục `/etc/systemd/system/kubelet.service.d/`
(không phải `/usr/lib/systemd/system/kubelet.service.d/`) và đặt các tùy chỉnh của riêng bạn vào một tệp trong đó.
Ví dụ, bạn có thể thêm một tệp cục bộ mới `/etc/systemd/system/kubelet.service.d/local-overrides.conf`
để ghi đè các thiết lập unit do `kubeadm` cấu hình.

Đây là nội dung bạn có thể sẽ thấy trong `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf`:

{{< note title="Lưu ý" >}}
Nội dung bên dưới chỉ là một ví dụ. Nếu bạn không muốn dùng trình quản lý gói,
hãy làm theo hướng dẫn trong phần ([Không dùng trình quản lý gói](/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#k8s-install-2)).
{{< /note >}}

```none
[Service]
Environment="KUBELET_KUBECONFIG_ARGS=--bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf"
Environment="KUBELET_CONFIG_ARGS=--config=/var/lib/kubelet/config.yaml"
# This is a file that "kubeadm init" and "kubeadm join" generate at runtime, populating
# the KUBELET_KUBEADM_ARGS variable dynamically
EnvironmentFile=-/var/lib/kubelet/kubeadm-flags.env
# This is a file that the user can use for overrides of the kubelet args as a last resort. Preferably,
# the user should use the .NodeRegistration.KubeletExtraArgs object in the configuration files instead.
# KUBELET_EXTRA_ARGS should be sourced from this file.
EnvironmentFile=-/etc/default/kubelet
ExecStart=
ExecStart=/usr/bin/kubelet $KUBELET_KUBECONFIG_ARGS $KUBELET_CONFIG_ARGS $KUBELET_KUBEADM_ARGS $KUBELET_EXTRA_ARGS
```

Tệp này chỉ định các vị trí mặc định của tất cả các tệp do kubeadm quản lý cho kubelet.

- Tệp KubeConfig dùng cho TLS Bootstrap là `/etc/kubernetes/bootstrap-kubelet.conf`,
  nhưng nó chỉ được dùng nếu `/etc/kubernetes/kubelet.conf` không tồn tại.
- Tệp KubeConfig chứa định danh riêng của kubelet là `/etc/kubernetes/kubelet.conf`.
- Tệp chứa ComponentConfig của kubelet là `/var/lib/kubelet/config.yaml`.
- Tệp môi trường động chứa `KUBELET_KUBEADM_ARGS` được nạp từ `/var/lib/kubelet/kubeadm-flags.env`.
- Tệp có thể chứa các flag do người dùng chỉ định để ghi đè qua `KUBELET_EXTRA_ARGS` được nạp từ
  `/etc/default/kubelet` (với DEB), hoặc `/etc/sysconfig/kubelet` (với RPM). `KUBELET_EXTRA_ARGS`
  nằm cuối chuỗi flag và có độ ưu tiên cao nhất khi các thiết lập xung đột nhau.

## Các binary của Kubernetes và nội dung gói

Các gói DEB và RPM đi kèm các bản phát hành Kubernetes gồm:

| Tên gói | Mô tả |
|--------------|-------------|
| `kubeadm`    | Cài công cụ CLI `/usr/bin/kubeadm` và [tệp drop-in của kubelet](#the-kubelet-drop-in-file-for-systemd) cho kubelet. |
| `kubelet`    | Cài binary `/usr/bin/kubelet`. |
| `kubectl`    | Cài binary `/usr/bin/kubectl`. |
| `cri-tools` | Cài binary `/usr/bin/crictl` từ [kho git cri-tools](https://github.com/kubernetes-sigs/cri-tools). |
| `kubernetes-cni` | Cài các binary trong `/opt/cni/bin` từ [kho git plugins](https://github.com/containernetworking/plugins). |
