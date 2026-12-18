---
title: Giới hạn quyền truy cập tài nguyên của Container bằng AppArmor
content_type: tutorial
weight: 30
---

<!-- overview -->

{{< feature-state feature_gate_name="AppArmor" >}}

Trang này hướng dẫn bạn cách nạp các profile AppArmor lên các node và thực thi
các profile đó trong Pod. Để tìm hiểu thêm về cách Kubernetes có thể cô lập (confine) Pod bằng
AppArmor, hãy xem
[Các ràng buộc bảo mật nhân Linux cho Pod và container](/docs/concepts/security/linux-kernel-security-constraints/#apparmor).

## {{% heading "objectives" %}}


* Xem ví dụ về cách nạp một profile lên Node
* Tìm hiểu cách thực thi profile trên một Pod
* Tìm hiểu cách kiểm tra xem profile đã được nạp hay chưa
* Xem điều gì xảy ra khi một profile bị vi phạm
* Xem điều gì xảy ra khi không thể nạp được profile



## {{% heading "prerequisites" %}}


AppArmor là một module nhân Linux tùy chọn và là một tính năng của Kubernetes, vì vậy hãy xác minh rằng nó được hỗ trợ trên các
Node của bạn trước khi tiếp tục:

1. Module nhân AppArmor đã được bật -- Để nhân Linux thực thi một profile AppArmor,
   module nhân AppArmor phải được cài đặt và bật. Một số bản phân phối bật module này theo
   mặc định, chẳng hạn như Ubuntu và SUSE, và nhiều bản phân phối khác cung cấp hỗ trợ tùy chọn. Để kiểm tra xem
   module đã được bật chưa, hãy kiểm tra tệp `/sys/module/apparmor/parameters/enabled`:

   ```shell
   cat /sys/module/apparmor/parameters/enabled
   Y
   ```

   kubelet sẽ xác minh rằng AppArmor đã được bật trên máy chủ trước khi chấp nhận một Pod có cấu hình AppArmor
   tường minh.

1. Container runtime hỗ trợ AppArmor -- Tất cả các container runtime phổ biến được Kubernetes hỗ trợ
   đều nên hỗ trợ AppArmor, bao gồm {{< glossary_tooltip term_id="containerd" >}} và
   {{< glossary_tooltip term_id="cri-o" >}}. Vui lòng tham khảo tài liệu của container runtime tương ứng
   và xác minh rằng cluster đáp ứng các yêu cầu để sử dụng AppArmor.

1. Profile đã được nạp -- AppArmor được áp dụng cho một Pod bằng cách chỉ định một profile AppArmor mà mỗi
   container sẽ chạy cùng. Nếu bất kỳ profile nào được chỉ định chưa được nạp trong
   nhân, kubelet sẽ từ chối Pod đó. Bạn có thể xem các profile nào đã được nạp trên một
   node bằng cách kiểm tra tệp `/sys/kernel/security/apparmor/profiles`. Ví dụ:

   ```shell
   ssh gke-test-default-pool-239f5d02-gyn2 "sudo cat /sys/kernel/security/apparmor/profiles | sort"
   ```
   ```
   apparmor-test-deny-write (enforce)
   apparmor-test-audit-write (enforce)
   docker-default (enforce)
   k8s-nginx (enforce)
   ```

   Để biết thêm chi tiết về việc nạp profile lên các node, hãy xem
   [Thiết lập Node với các profile](#setting-up-nodes-with-profiles).

<!-- lessoncontent -->

## Bảo mật một Pod

{{< alert color="info" title="Lưu ý" >}}
Trước Kubernetes v1.30, AppArmor được chỉ định thông qua các annotation. Hãy sử dụng trình chọn phiên bản tài liệu
để xem tài liệu với API đã bị deprecated này.
{{< /alert >}}

Các profile AppArmor có thể được chỉ định ở cấp độ Pod hoặc cấp độ container. Profile AppArmor của container
được ưu tiên hơn profile của Pod.

```yaml
securityContext:
  appArmorProfile:
    type: <profile_type>
```

Trong đó `<profile_type>` là một trong các giá trị sau:

* `RuntimeDefault` để sử dụng profile mặc định của container runtime
* `Localhost` để sử dụng một profile đã được nạp trên máy chủ (xem bên dưới)
* `Unconfined` để chạy không có AppArmor

Xem [Chỉ định giới hạn AppArmor](#specifying-apparmor-confinement) để biết đầy đủ chi tiết về API profile AppArmor.

Để xác minh rằng profile đã được áp dụng, bạn có thể kiểm tra xem tiến trình gốc của container có đang
chạy với đúng profile hay không bằng cách kiểm tra thuộc tính proc của nó:

```shell
kubectl exec <pod_name> -- cat /proc/1/attr/current
```

Kết quả đầu ra sẽ trông giống như sau:

```
cri-containerd.apparmor.d (enforce)
```

## Ví dụ

*Ví dụ này giả định bạn đã thiết lập một cluster có hỗ trợ AppArmor.*

Đầu tiên, hãy nạp profile bạn muốn sử dụng lên các Node của bạn. Profile này chặn tất cả các thao tác ghi tệp:

```
#include <tunables/global>

profile k8s-apparmor-example-deny-write flags=(attach_disconnected) {
  #include <abstractions/base>

  file,

  # Từ chối tất cả các thao tác ghi tệp.
  deny /** w,
}
```

Profile cần được nạp lên tất cả các node, vì bạn không biết Pod sẽ được lập lịch lên node nào.
Đối với ví dụ này, bạn có thể dùng SSH để cài đặt các profile, nhưng các cách tiếp cận khác được
thảo luận trong [Thiết lập Node với các profile](#setting-up-nodes-with-profiles).

```shell
# Ví dụ này giả định rằng tên node trùng với tên máy chủ và có thể truy cập qua SSH.
NODES=($( kubectl get node -o jsonpath='{.items[*].status.addresses[?(.type == "Hostname")].address}' ))

for NODE in ${NODES[*]}; do ssh $NODE 'sudo apparmor_parser -q <<EOF
#include <tunables/global>

profile k8s-apparmor-example-deny-write flags=(attach_disconnected) {
  #include <abstractions/base>

  file,

  # Từ chối tất cả các thao tác ghi tệp.
  deny /** w,
}
EOF'
done
```

Tiếp theo, chạy một Pod "Hello AppArmor" đơn giản với profile `deny-write`:

{{% code_sample file="pods/security/hello-apparmor.yaml" %}}

```shell
kubectl create -f hello-apparmor.yaml
```

Bạn có thể xác minh rằng container thực sự đang chạy với profile đó bằng cách kiểm tra `/proc/1/attr/current`:

```shell
kubectl exec hello-apparmor -- cat /proc/1/attr/current
```

Kết quả đầu ra phải là:
```
k8s-apparmor-example-deny-write (enforce)
```

Cuối cùng, bạn có thể xem điều gì xảy ra nếu bạn vi phạm profile bằng cách ghi vào một tệp:

```shell
kubectl exec hello-apparmor -- touch /tmp/test
```
```
touch: /tmp/test: Permission denied
error: error executing remote command: command terminated with non-zero exit code: Error executing in Docker Container: 1
```

Để kết thúc, hãy xem điều gì xảy ra nếu bạn thử chỉ định một profile chưa được nạp:

```shell
kubectl create -f /dev/stdin <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: hello-apparmor-2
spec:
  securityContext:
    appArmorProfile:
      type: Localhost
      localhostProfile: k8s-apparmor-example-allow-write
  containers:
  - name: hello
    image: busybox:1.28
    command: [ "sh", "-c", "echo 'Hello AppArmor!' && sleep 1h" ]
EOF
```
```
pod/hello-apparmor-2 created
```

Mặc dù Pod đã được tạo thành công, việc kiểm tra thêm sẽ cho thấy nó bị kẹt ở trạng thái `Pending`:

```shell
kubectl describe pod hello-apparmor-2
```
```
Name:          hello-apparmor-2
Namespace:     default
Node:          gke-test-default-pool-239f5d02-x1kf/10.128.0.27
Start Time:    Tue, 30 Aug 2016 17:58:56 -0700
Labels:        <none>
Annotations:   container.apparmor.security.beta.kubernetes.io/hello=localhost/k8s-apparmor-example-allow-write
Status:        Pending
... 
Events:
  Type     Reason     Age              From               Message
  ----     ------     ----             ----               -------
  Normal   Scheduled  10s              default-scheduler  Successfully assigned default/hello-apparmor to gke-test-default-pool-239f5d02-x1kf
  Normal   Pulled     8s               kubelet            Successfully pulled image "busybox:1.28" in 370.157088ms (370.172701ms including waiting)
  Normal   Pulling    7s (x2 over 9s)  kubelet            Pulling image "busybox:1.28"
  Warning  Failed     7s (x2 over 8s)  kubelet            Error: failed to get container spec opts: failed to generate apparmor spec opts: apparmor profile not found k8s-apparmor-example-allow-write
  Normal   Pulled     7s               kubelet            Successfully pulled image "busybox:1.28" in 90.980331ms (91.005869ms including waiting)
```

Một Event cung cấp thông báo lỗi cùng với lý do, nội dung cụ thể phụ thuộc vào container runtime:
```
  Warning  Failed     7s (x2 over 8s)  kubelet            Error: failed to get container spec opts: failed to generate apparmor spec opts: apparmor profile not found 
```

## Quản trị

### Thiết lập Node với các profile {#setting-up-nodes-with-profiles}

Kubernetes {{< skew currentVersion >}} không cung cấp cơ chế tích hợp sẵn nào để nạp các profile AppArmor lên
Node. Các profile có thể được nạp thông qua hạ tầng tùy chỉnh hoặc các công cụ như
[Kubernetes Security Profiles Operator](https://github.com/kubernetes-sigs/security-profiles-operator).

Scheduler không biết những profile nào được nạp trên Node nào, vì vậy toàn bộ tập hợp profile
phải được nạp lên mọi Node. Một cách tiếp cận thay thế là thêm một label cho Node tương ứng với từng profile (hoặc
nhóm profile) trên Node đó, và sử dụng một
[node selector](/docs/concepts/scheduling-eviction/assign-pod-node/) để đảm bảo Pod được chạy trên một
Node có profile cần thiết.

## Tạo profile

Việc viết các profile AppArmor chính xác có thể khá phức tạp. May mắn là có một số
công cụ hỗ trợ việc này:

* `aa-genprof` và `aa-logprof` tạo ra các quy tắc profile bằng cách giám sát hoạt động và
  nhật ký của ứng dụng, đồng thời chấp nhận các hành động mà ứng dụng thực hiện. Hướng dẫn chi tiết hơn được cung cấp trong
  [tài liệu AppArmor](https://gitlab.com/apparmor/apparmor/wikis/Profiling_with_tools).
* [bane](https://github.com/jfrazelle/bane) là một trình tạo profile AppArmor cho Docker sử dụng
  ngôn ngữ profile được đơn giản hóa.

Để gỡ lỗi các sự cố với AppArmor, bạn có thể kiểm tra nhật ký hệ thống để xem cụ thể điều gì đã bị
từ chối. AppArmor ghi các thông báo chi tiết vào `dmesg`, và các lỗi thường có thể được tìm thấy trong nhật ký
hệ thống hoặc thông qua `journalctl`. Thông tin thêm được cung cấp tại
[AppArmor failures](https://gitlab.com/apparmor/apparmor/wikis/AppArmor_Failures).


## Chỉ định giới hạn AppArmor {#specifying-apparmor-confinement}

{{< alert color="caution" title="Thận trọng" >}}
Trước Kubernetes v1.30, AppArmor được chỉ định thông qua các annotation. Hãy sử dụng trình chọn phiên bản tài liệu
để xem tài liệu với API đã bị deprecated này.
{{< /alert >}}

### Profile AppArmor trong security context {#appArmorProfile}

Bạn có thể chỉ định `appArmorProfile` trên `securityContext` của container hoặc trên `securityContext` của
Pod. Nếu profile được đặt ở cấp độ Pod, nó sẽ được sử dụng làm profile mặc định
cho tất cả các container trong Pod (bao gồm init container, sidecar container và ephemeral container). Nếu cả profile
AppArmor của Pod và container đều được đặt, profile của container sẽ được sử dụng.

Một profile AppArmor có 2 trường:

`type` _(bắt buộc)_ - chỉ ra loại profile AppArmor nào sẽ được áp dụng. Các tùy chọn hợp lệ là:

`Localhost`
: một profile đã được nạp sẵn trên node (được chỉ định bởi `localhostProfile`).

`RuntimeDefault`
: profile mặc định của container runtime.

`Unconfined`
: không thực thi AppArmor.

`localhostProfile` - Tên của một profile đã được nạp trên node sẽ được sử dụng.
Profile phải được cấu hình sẵn trên node thì mới hoạt động.
Tùy chọn này bắt buộc phải được cung cấp khi và chỉ khi `type` là `Localhost`.


## {{% heading "whatsnext" %}}


Tài nguyên bổ sung:

* [Hướng dẫn nhanh về ngôn ngữ profile AppArmor](https://gitlab.com/apparmor/apparmor/wikis/QuickProfileLanguage)
* [Tài liệu tham khảo chính sách cốt lõi của AppArmor](https://gitlab.com/apparmor/apparmor/wikis/Policy_Layout)
