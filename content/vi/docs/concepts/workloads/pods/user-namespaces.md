---
title: User Namespace
content_type: concept
weight: 160
min-kubernetes-server-version: v1.25
---

<!-- overview -->
{{< feature-state feature_gate_name="UserNamespacesSupport" >}}

Trang này giải thích cách dùng user namespace trong các Pod của Kubernetes. Một user
namespace cô lập người dùng chạy bên trong container khỏi người dùng
trên host.

Một tiến trình chạy với quyền root trong container có thể chạy dưới một người dùng khác (không phải root)
trên host; nói cách khác, tiến trình có đầy đủ đặc quyền cho các thao tác
bên trong user namespace, nhưng không có đặc quyền cho các thao tác bên ngoài
namespace đó.

Bạn có thể dùng tính năng này để giảm thiệt hại mà một container bị xâm nhập có thể gây ra cho
host hoặc các Pod khác trên cùng node. Có [một số lỗ hổng
bảo mật][KEP-vulns] được xếp mức **HIGH** hoặc **CRITICAL** mà không thể
khai thác được khi user namespace đang hoạt động. Dự kiến user namespace
cũng sẽ giảm thiểu một số lỗ hổng trong tương lai.

[KEP-vulns]: https://github.com/kubernetes/enhancements/tree/217d790720c5aef09b8bd4d6ca96284a0affe6c2/keps/sig-node/127-user-namespaces#motivation

<!-- body -->
## {{% heading "prerequisites" %}}

{{% thirdparty-content %}}

Đây là tính năng chỉ có trên Linux và Linux cần hỗ trợ idmap mount trên
các filesystem được dùng. Điều này có nghĩa là:

* Trên node, filesystem bạn dùng cho `/var/lib/kubelet/pods/`, hoặc
  thư mục tùy chỉnh bạn cấu hình cho việc này, cần hỗ trợ idmap mount.
* Tất cả filesystem được dùng trong các volume của Pod phải hỗ trợ idmap mount.

Trên thực tế, điều này có nghĩa là bạn cần ít nhất Linux 6.3, vì tmpfs bắt đầu hỗ trợ
idmap mount từ phiên bản đó. Yêu cầu này thường là cần thiết vì nhiều tính năng
của Kubernetes dùng tmpfs (service account token được mount theo mặc định dùng
tmpfs, Secret dùng tmpfs, v.v.)

Một số filesystem phổ biến hỗ trợ idmap mount trong Linux 6.3 là: btrfs,
ext4, xfs, fat, tmpfs, overlayfs.

Ngoài ra, container runtime và OCI runtime bên dưới nó phải hỗ trợ
user namespace. Các OCI runtime sau có hỗ trợ:

* [crun](https://github.com/containers/crun) phiên bản 1.9 trở lên (khuyến nghị phiên bản 1.13+).
* [runc](https://github.com/opencontainers/runc) phiên bản 1.2 trở lên

Để dùng user namespace với Kubernetes, bạn cũng cần dùng một
{{< glossary_tooltip text="container runtime" term_id="container-runtime" >}} CRI
để dùng tính năng này với các Pod của Kubernetes:

* containerd: phiên bản 2.0 (và mới hơn) hỗ trợ user namespace cho container.
* CRI-O: phiên bản 1.25 (và mới hơn) hỗ trợ user namespace cho container.

Bạn có thể xem tình trạng hỗ trợ user namespace trong cri-dockerd được theo dõi trong một [issue][CRI-dockerd-issue]
trên GitHub.

[CRI-dockerd-issue]: https://github.com/Mirantis/cri-dockerd/issues/74

## Giới thiệu

User namespace là một tính năng của Linux cho phép bạn ánh xạ người dùng trong container sang
những người dùng khác trên host. Hơn nữa, các capability được cấp cho một Pod trong
một user namespace chỉ có hiệu lực trong namespace đó và vô hiệu bên ngoài nó.

Một Pod có thể chọn dùng user namespace bằng cách đặt trường `pod.spec.hostUsers`
thành `false`.

Kubelet sẽ chọn các UID/GID trên host mà Pod được ánh xạ tới, và làm theo cách
đảm bảo không có hai Pod nào trên cùng node dùng cùng một ánh xạ.

Các trường `runAsUser`, `runAsGroup`, `fsGroup`, v.v. trong `pod.spec` luôn
chỉ người dùng bên trong container. Những người dùng này sẽ được dùng cho việc mount
volume (chỉ định trong `pod.spec.volumes`) và do đó UID/GID trên host sẽ không
ảnh hưởng gì đến việc ghi/đọc từ các volume mà Pod có thể mount. Nói cách khác,
các inode được tạo/đọc trong các volume được Pod mount sẽ giống như khi
Pod không dùng user namespace.

Nhờ vậy, một Pod có thể dễ dàng bật và tắt user namespace (mà không ảnh hưởng đến
quyền sở hữu tệp trong volume của nó) và cũng có thể chia sẻ volume với các Pod không dùng user
namespace chỉ bằng cách đặt các người dùng phù hợp bên trong container
(`RunAsUser`, `RunAsGroup`, `fsGroup`, v.v.). Điều này áp dụng cho mọi volume mà Pod
có thể mount, kể cả `hostPath` (nếu Pod được phép mount volume `hostPath`).

Theo mặc định, khi tính năng này được bật, các UID/GID hợp lệ nằm trong dải 0-65535.
Điều này áp dụng cho tệp và tiến trình (`runAsUser`, `runAsGroup`, v.v.).

Các tệp dùng UID/GID nằm ngoài dải này sẽ được xem là thuộc về
overflow ID, thường là 65534 (cấu hình trong `/proc/sys/kernel/overflowuid` và
`/proc/sys/kernel/overflowgid`). Tuy nhiên, không thể sửa đổi những
tệp đó, kể cả khi chạy với người dùng/nhóm 65534.

Nếu dải 0-65535 được mở rộng bằng một tùy chọn cấu hình, các hạn chế nêu trên
áp dụng cho dải đã mở rộng.

Hầu hết các ứng dụng cần chạy với quyền root nhưng không truy cập các
namespace hoặc tài nguyên khác của host, nên tiếp tục chạy bình thường mà không cần thay đổi gì
nếu user namespace được kích hoạt.

## Tìm hiểu user namespace cho Pod {#pods-and-userns}

Nhiều container runtime với cấu hình mặc định (như Docker Engine,
containerd, CRI-O) dùng namespace của Linux để cô lập. Có những công nghệ khác
cũng có thể dùng với các runtime đó (ví dụ Kata Containers dùng VM thay cho
namespace của Linux). Trang này áp dụng cho các container runtime dùng
namespace của Linux để cô lập.

Khi tạo một Pod, theo mặc định, nhiều namespace mới được dùng để cô lập:
một network namespace để cô lập mạng của container, một PID namespace để
cô lập góc nhìn về các tiến trình, v.v. Nếu dùng user namespace, nó sẽ
cô lập người dùng trong container khỏi người dùng trên node.

Điều này có nghĩa là container có thể chạy với quyền root và được ánh xạ tới một người dùng không phải root trên
host. Bên trong container, tiến trình sẽ nghĩ rằng nó đang chạy với quyền root (và
do đó các công cụ như `apt`, `dnf`, v.v. hoạt động bình thường), trong khi thực tế tiến trình
không có đặc quyền trên host. Bạn có thể kiểm chứng điều này, ví dụ, nếu bạn
kiểm tra tiến trình của container đang chạy dưới người dùng nào bằng cách chạy `ps aux` từ
host. Người dùng mà `ps` hiển thị không giống với người dùng bạn thấy khi
chạy lệnh `id` bên trong container.

Lớp trừu tượng này giới hạn những gì có thể xảy ra, ví dụ, nếu container tìm được
cách thoát ra host. Vì container đang chạy dưới một người dùng không có đặc quyền
trên host, những gì nó có thể làm với host bị hạn chế.

Hơn nữa, vì người dùng trên mỗi Pod sẽ được ánh xạ tới các người dùng khác nhau,
không chồng lấn nhau trên host, những gì họ có thể làm với các Pod khác cũng bị hạn chế.

Các capability được cấp cho một Pod cũng bị giới hạn trong user namespace của Pod và
hầu hết không có hiệu lực bên ngoài nó, một số thậm chí hoàn toàn vô hiệu. Dưới đây là hai ví dụ:
- `CAP_SYS_MODULE` không có tác dụng nào nếu được cấp cho một Pod dùng user
namespace, Pod không thể nạp kernel module.
- `CAP_SYS_ADMIN` bị giới hạn trong user namespace của Pod và không có hiệu lực
bên ngoài nó.

Nếu không dùng user namespace, một container chạy với quyền root, trong trường hợp
container bị breakout, có đặc quyền root trên node. Và nếu container được cấp một capability nào đó,
capability đó cũng có hiệu lực trên host. Không điều nào trong số này đúng khi chúng ta dùng user namespace.

Nếu bạn muốn biết thêm chi tiết về những gì thay đổi khi dùng user namespace,
hãy xem `man 7 user_namespaces`.

## Thiết lập node để hỗ trợ user namespace

Theo mặc định, kubelet gán cho Pod các UID/GID nằm trên dải 0-65535, dựa trên
giả định rằng các tệp và tiến trình của host dùng UID/GID trong
dải này, vốn là chuẩn ở hầu hết các bản phân phối Linux. Cách làm này ngăn mọi
sự chồng lấn giữa UID/GID của host và của Pod.

Tránh chồng lấn là quan trọng để giảm thiểu tác động của các lỗ hổng như
[CVE-2021-25741][CVE-2021-25741], trong đó một Pod có thể đọc các tệp tùy ý
trên host. Nếu UID/GID của Pod và của host không chồng lấn, những gì
Pod có thể làm sẽ bị hạn chế: UID/GID của Pod sẽ không khớp với
chủ sở hữu/nhóm của tệp trên host.

Kubelet có thể dùng một dải tùy chỉnh cho user ID và group ID của Pod. Để
cấu hình dải tùy chỉnh, node cần có:

 * Một người dùng `kubelet` trong hệ thống (bạn không thể dùng tên người dùng nào khác ở đây)
 * Binary `getsubids` được cài đặt (thuộc [shadow-utils][shadow-utils]) và
   nằm trong `PATH` của binary kubelet.
 * Một cấu hình subordinate UID/GID cho người dùng `kubelet` (xem
   [`man 5 subuid`](https://man7.org/linux/man-pages/man5/subuid.5.html) và
   [`man 5 subgid`](https://man7.org/linux/man-pages/man5/subgid.5.html)).

Thiết lập này chỉ thu thập cấu hình dải UID/GID và không thay đổi
người dùng thực thi `kubelet`.

Bạn phải tuân theo một số ràng buộc đối với dải subordinate ID mà bạn gán
cho người dùng `kubelet`:

* Subordinate user ID, tức điểm bắt đầu của dải UID cho Pod, **phải** là
  bội số của 65536 và cũng phải lớn hơn hoặc bằng 65536. Nói cách
  khác, bạn không thể dùng bất kỳ ID nào trong dải 0-65535 cho Pod; kubelet
  áp đặt hạn chế này để khó vô tình tạo ra một cấu hình không an toàn.

* Số lượng subordinate ID phải là bội số của 65536

* Số lượng subordinate ID phải ít nhất là `65536 x <maxPods>` trong đó `<maxPods>`
  là số Pod tối đa có thể chạy trên node.

* Bạn phải gán cùng một dải cho cả user ID và group ID. Việc người dùng khác
  có dải user ID không khớp với dải group ID là không quan trọng.

* Không dải nào được gán được chồng lấn với bất kỳ dải được gán nào khác.

* Cấu hình subordinate chỉ được có một dòng. Nói cách khác, bạn không thể
  có nhiều dải.

Ví dụ, bạn có thể định nghĩa `/etc/subuid` và `/etc/subgid` đều có
các mục này cho người dùng `kubelet`:

```
# The format is
#   name:firstID:count of IDs
# where
# - firstID is 65536 (the minimum value possible)
# - count of IDs is 110 * 65536
#   (110 is the default limit for number of pods on the node)

kubelet:65536:7208960
```

### Lưu ý khi cấu hình lại một node

Nếu bạn có một node đang chạy các Pod dùng user namespace và muốn thực hiện
các cấu hình nêu trên, đây là một số lưu ý quan trọng.

Cấu hình chỉ nên được thay đổi khi không có Pod nào dùng user namespace đang chạy trên node.
Khi thay đổi cấu hình này trên một node đang chạy bất kỳ Pod nào dùng user namespace,
bạn cần {{< glossary_tooltip text="drain" term_id="drain" >}}
node trước khi áp dụng cấu hình và khởi động lại kubelet. 
Khi drain node, hãy nhớ rằng các Pod của DaemonSet, hoặc các Pod khác
chịu được taint unschedulable sẽ **không** bị evict.

Lý do không được có Pod nào dùng user namespace đang chạy là vì chúng có thể đang dùng một dải bất kỳ,
có thể nằm ngoài dải cấu hình mới. Kubelet sẽ không khởi động được nếu không thể đáp ứng
cấu hình mới cho các Pod hiện có trên node.

[CVE-2021-25741]: https://github.com/kubernetes/kubernetes/issues/104980
[shadow-utils]: https://github.com/shadow-maint/shadow

## Số lượng ID cho mỗi Pod
Bắt đầu từ Kubernetes v1.33, số lượng ID cho mỗi Pod có thể được đặt trong
[`KubeletConfiguration`](/docs/reference/config-api/kubelet-config.v1beta1/).

```yaml
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
userNamespaces:
  idsPerPod: 1048576
```

Giá trị của `idsPerPod` (uint32) phải là bội số của 65536.
Giá trị mặc định là 65536.
Giá trị này chỉ áp dụng cho các container được tạo sau khi kubelet được khởi động với
`KubeletConfiguration` này.
Các container đang chạy không bị ảnh hưởng bởi cấu hình này.

Trong Kubernetes trước v1.33, số lượng ID cho mỗi Pod được gán cứng là
65536.

## Tích hợp với các kiểm tra Pod security admission

Với các Pod Linux bật user namespace, Kubernetes nới lỏng việc áp dụng
[Pod Security Standards](/docs/concepts/security/pod-security-standards) một cách có kiểm soát.

Nếu bạn tạo một Pod dùng user
namespace, các trường sau sẽ không bị ràng buộc ngay cả trong các ngữ cảnh áp dụng
chuẩn bảo mật Pod _Baseline_ hoặc _Restricted_. Hành vi này không
gây ra lo ngại về bảo mật vì `root` bên trong một Pod dùng user namespace
thực chất chỉ người dùng bên trong container, và không bao giờ được ánh xạ tới một
người dùng có đặc quyền trên host. Dưới đây là danh sách các trường **không** bị kiểm tra đối với Pod trong
những hoàn cảnh đó:

- `spec.securityContext.runAsNonRoot`
- `spec.containers[*].securityContext.runAsNonRoot`
- `spec.initContainers[*].securityContext.runAsNonRoot`
- `spec.ephemeralContainers[*].securityContext.runAsNonRoot`
- `spec.securityContext.runAsUser`
- `spec.containers[*].securityContext.runAsUser`
- `spec.initContainers[*].securityContext.runAsUser`
- `spec.ephemeralContainers[*].securityContext.runAsUser`

Hơn nữa, nếu Pod nằm trong ngữ cảnh áp dụng chuẩn bảo mật Pod _Baseline_,
việc xác thực các trường sau cũng sẽ được nới lỏng tương tự:

- `spec.containers[*].securityContext.procMount`
- `spec.initContainers[*].securityContext.procMount`
- `spec.ephemeralContainers[*].securityContext.procMount`

với chuẩn bảo mật Pod _Restricted_, một Pod vẫn chỉ được dùng ProcMount
mặc định hoặc để trống.


## Hạn chế

Khi dùng user namespace cho Pod, việc dùng các namespace khác của host bị cấm.
Cụ thể, nếu bạn đặt `hostUsers: false` thì bạn không
được phép đặt bất kỳ trường nào sau đây:

 * `hostNetwork: true`
 * `hostIPC: true`
 * `hostPID: true`

Không container nào được dùng `volumeDevices` (raw block volume, như /dev/sda) cả.
Điều này bao gồm tất cả các mảng container trong spec của Pod:
 * `containers`
 * `initContainers`
 * `ephemeralContainers`
 
### Hỗ trợ filesystem

Các Pod dùng user namespace yêu cầu filesystem hỗ trợ idmap mount.
Một số filesystem không hỗ trợ idmap mount, do đó không thể dùng với user namespace.
Trong những trường hợp như vậy, các event sau sẽ được tạo ra. Lưu ý rằng chi tiết cảnh báo phụ thuộc vào container runtime bạn đang dùng.

```
Warning  Failed 1s kubelet Error: failed to create containerd task: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: failed to fulfil mount request: failed to set MOUNT_ATTR_IDMAP on ${your mount path} invalid argument (maybe the filesystem used doesn't support idmap mounts on this kernel?): unknown
```

Volume NFS không thể được mount trong Pod dùng user namespace vì NFS client của Linux chưa hỗ trợ idmap mount.
Để xem danh sách filesystem được hỗ trợ hiện tại, hãy xem [trang man `mount_setattr(2)`](https://man7.org/linux/man-pages/man2/mount_setattr.2.html) của kernel Linux.

## Metric và khả năng quan sát

Kubelet xuất hai metric prometheus dành riêng cho user namespace:
 * `started_user_namespaced_pods_total`: một counter theo dõi số lượng Pod dùng user namespace được thử tạo.
 * `started_user_namespaced_pods_errors_total`: một counter theo dõi số lỗi khi tạo các Pod dùng user namespace.

## {{% heading "whatsnext" %}}

* Xem [Dùng User Namespace với Pod](/docs/tasks/configure-pod-container/user-namespaces/)
