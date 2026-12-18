---
title: Giới hạn các Syscall của Container bằng seccomp
content_type: tutorial
weight: 40
min-kubernetes-server-version: v1.22
---

<!-- overview -->

{{< feature-state for_k8s_version="v1.19" state="stable" >}}

Seccomp là viết tắt của secure computing mode (chế độ tính toán an toàn) và đã là một tính năng của nhân Linux
từ phiên bản 2.6.12. Nó có thể được sử dụng để sandbox các đặc quyền của một
tiến trình, giới hạn các lời gọi hệ thống (syscall) mà tiến trình có thể thực hiện từ không gian người dùng (userspace) vào
nhân. Kubernetes cho phép bạn tự động áp dụng các profile seccomp đã được nạp lên một
{{< glossary_tooltip text="node" term_id="node" >}} cho các Pod và container của bạn.

Việc xác định các đặc quyền cần thiết cho các workload của bạn có thể gặp khó khăn. Trong hướng dẫn
này, bạn sẽ đi qua cách nạp các profile seccomp vào một cluster Kubernetes
cục bộ, cách áp dụng chúng cho một Pod, và cách bạn có thể bắt đầu tạo các
profile chỉ cấp những đặc quyền cần thiết cho các tiến trình trong container của bạn.

## {{% heading "objectives" %}}

* Tìm hiểu cách nạp các profile seccomp lên một node
* Tìm hiểu cách áp dụng một profile seccomp cho một container
* Quan sát quá trình ghi nhật ký kiểm tra (audit) các syscall được thực hiện bởi một tiến trình container
* Quan sát hành vi khi một profile bị thiếu được chỉ định
* Quan sát một vi phạm đối với profile seccomp
* Tìm hiểu cách tạo các profile seccomp chi tiết (fine-grained)
* Tìm hiểu cách áp dụng profile seccomp mặc định của container runtime

## {{% heading "prerequisites" %}}

Để hoàn thành tất cả các bước trong hướng dẫn này, bạn phải cài đặt
[kind](/docs/tasks/tools/#kind) và [kubectl](/docs/tasks/tools/#kubectl).

Các lệnh được sử dụng trong hướng dẫn giả định rằng bạn đang sử dụng
[Docker](https://www.docker.com/) làm container runtime của mình. (Cluster mà `kind` tạo ra có thể
sử dụng một container runtime khác ở bên trong). Bạn cũng có thể sử dụng
[Podman](https://podman.io/) nhưng trong trường hợp đó, bạn sẽ phải làm theo các
[hướng dẫn](https://kind.sigs.k8s.io/docs/user/rootless/) cụ thể để hoàn thành các tác vụ
thành công.

Hướng dẫn này trình bày một số ví dụ vẫn đang ở giai đoạn beta (từ v1.25) và
những ví dụ khác chỉ sử dụng chức năng seccomp đã đạt mức ổn định (GA). Bạn nên
đảm bảo rằng cluster của bạn được
[cấu hình đúng cách](https://kind.sigs.k8s.io/docs/user/quick-start/#setting-kubernetes-version)
cho phiên bản bạn đang sử dụng.

Hướng dẫn cũng sử dụng công cụ `curl` để tải các ví dụ về máy tính của bạn.
Bạn có thể điều chỉnh các bước để sử dụng một công cụ khác nếu muốn.

{{< alert color="info" title="Lưu ý" >}}
Không thể áp dụng một profile seccomp cho một container đang chạy với
`privileged: true` được đặt trong `securityContext` của container. Các container đặc quyền (privileged) luôn
chạy ở chế độ `Unconfined`.
{{< /alert >}}

<!-- steps -->

## Tải xuống các profile seccomp ví dụ {#download-profiles}

Nội dung của các profile này sẽ được khám phá sau, nhưng trước mắt hãy tải
chúng vào một thư mục có tên là `profiles/` để có thể nạp
vào cluster.

{{< tabs name="tab_with_code" >}}
{{< tab name="audit.json" >}}
{{% code_sample file="pods/security/seccomp/profiles/audit.json" %}}
{{< /tab >}}
{{< tab name="violation.json" >}}
{{% code_sample file="pods/security/seccomp/profiles/violation.json" %}}
{{< /tab >}}
{{< tab name="fine-grained.json" >}}
{{% code_sample file="pods/security/seccomp/profiles/fine-grained.json" %}}
{{< /tab >}}
{{< /tabs >}}

Chạy các lệnh sau:

```shell
mkdir ./profiles
curl -L -o profiles/audit.json https://k8s.io/examples/pods/security/seccomp/profiles/audit.json
curl -L -o profiles/violation.json https://k8s.io/examples/pods/security/seccomp/profiles/violation.json
curl -L -o profiles/fine-grained.json https://k8s.io/examples/pods/security/seccomp/profiles/fine-grained.json
ls profiles
```

Bạn sẽ thấy ba profile được liệt kê ở cuối bước cuối cùng:
```
audit.json  fine-grained.json  violation.json
```

## Tạo một cluster Kubernetes cục bộ với kind

Để đơn giản, có thể sử dụng [kind](https://kind.sigs.k8s.io/) để tạo một cluster một
node với các profile seccomp đã được nạp sẵn. Kind chạy Kubernetes trong Docker,
vì vậy mỗi node của cluster là một container. Điều này cho phép gắn các tệp
vào hệ thống tệp của mỗi container tương tự như việc nạp tệp
lên một node.

{{% code_sample file="pods/security/seccomp/kind.yaml" %}}

Tải xuống cấu hình kind ví dụ đó và lưu vào một tệp có tên là `kind.yaml`:
```shell
curl -L -O https://k8s.io/examples/pods/security/seccomp/kind.yaml
```

Bạn có thể đặt một phiên bản Kubernetes cụ thể bằng cách thiết lập container image của node.
Xem phần [Nodes](https://kind.sigs.k8s.io/docs/user/configuration/#nodes) trong tài liệu
cấu hình của kind để biết thêm chi tiết về việc này.
Hướng dẫn này giả định bạn đang sử dụng Kubernetes {{< param "version" >}}.

Là một tính năng beta, bạn có thể cấu hình Kubernetes sử dụng profile mà
{{< glossary_tooltip text="container runtime" term_id="container-runtime" >}}
ưu tiên theo mặc định, thay vì quay về `Unconfined`.
Nếu bạn muốn thử điều đó, hãy xem
[bật sử dụng `RuntimeDefault` làm profile seccomp mặc định cho tất cả các workload](#enable-the-use-of-runtimedefault-as-the-default-seccomp-profile-for-all-workloads)
trước khi bạn tiếp tục.

Khi bạn đã có cấu hình kind sẵn sàng, hãy tạo cluster kind với
cấu hình đó:

```shell
kind create cluster --config=kind.yaml
```

Sau khi cluster Kubernetes mới đã sẵn sàng, hãy xác định container Docker đang chạy
làm cluster một node:

```shell
docker ps
```

Bạn sẽ thấy kết quả đầu ra cho biết một container đang chạy với tên
`kind-control-plane`. Kết quả đầu ra tương tự như:

```
CONTAINER ID        IMAGE                  COMMAND                  CREATED             STATUS              PORTS                       NAMES
6a96207fed4b        kindest/node:v1.18.2   "/usr/local/bin/entr…"   27 seconds ago      Up 24 seconds       127.0.0.1:42223->6443/tcp   kind-control-plane
```

Khi quan sát hệ thống tệp của container đó, bạn sẽ thấy thư mục
`profiles/` đã được nạp thành công vào đường dẫn seccomp mặc định
của kubelet. Sử dụng `docker exec` để chạy một lệnh trong Pod:

```shell
docker exec -it kind-control-plane ls /var/lib/kubelet/seccomp/profiles
```

```
audit.json  fine-grained.json  violation.json
```

Bạn đã xác minh rằng các profile seccomp này đã sẵn sàng cho kubelet
đang chạy bên trong kind.

## Tạo một Pod sử dụng profile seccomp mặc định của container runtime

Hầu hết các container runtime đều cung cấp một tập hợp hợp lý các syscall mặc định được phép
hoặc không được phép. Bạn có thể áp dụng các mặc định này cho workload của mình bằng cách đặt loại seccomp
trong security context của một Pod hoặc container thành `RuntimeDefault`.

{{< alert color="info" title="Lưu ý" >}}
Nếu bạn đã bật [cấu hình](/docs/reference/config-api/kubelet-config.v1beta1/) `seccompDefault`,
thì các Pod sẽ sử dụng profile seccomp `RuntimeDefault` bất cứ khi nào
không có profile seccomp nào khác được chỉ định. Nếu không, giá trị mặc định là `Unconfined`.
{{< /alert >}}

Đây là một manifest cho một Pod yêu cầu profile seccomp `RuntimeDefault`
cho tất cả các container của nó:

{{% code_sample file="pods/security/seccomp/ga/default-pod.yaml" %}}

Tạo Pod đó:
```shell
kubectl apply -f https://k8s.io/examples/pods/security/seccomp/ga/default-pod.yaml
```

```shell
kubectl get pod default-pod
```

Pod sẽ hiển thị là đã khởi chạy thành công:
```
NAME        READY   STATUS    RESTARTS   AGE
default-pod 1/1     Running   0          20s
```

Xóa Pod trước khi chuyển sang phần tiếp theo:

```shell
kubectl delete pod default-pod --wait --now
```

## Tạo một Pod với profile seccomp để kiểm tra nhật ký (audit) syscall

Để bắt đầu, hãy áp dụng profile `audit.json`, vốn sẽ ghi nhật ký tất cả các syscall của
tiến trình, cho một Pod mới.

Đây là một manifest cho Pod đó:

{{% code_sample file="pods/security/seccomp/ga/audit-pod.yaml" %}}

{{< alert color="info" title="Lưu ý" >}}
Các phiên bản Kubernetes cũ hơn cho phép bạn cấu hình hành vi seccomp
bằng cách sử dụng {{< glossary_tooltip text="annotations" term_id="annotation" >}}.
Kubernetes {{< skew currentVersion >}} chỉ hỗ trợ sử dụng các trường bên trong
`.spec.securityContext` để cấu hình seccomp, và hướng dẫn này giải thích cách tiếp cận
đó.
{{< /alert >}}

Tạo Pod trong cluster:

```shell
kubectl apply -f https://k8s.io/examples/pods/security/seccomp/ga/audit-pod.yaml
```

Profile này không giới hạn bất kỳ syscall nào, vì vậy Pod sẽ khởi chạy
thành công.

```shell
kubectl get pod audit-pod
```

```
NAME        READY   STATUS    RESTARTS   AGE
audit-pod   1/1     Running   0          30s
```

Để có thể tương tác với endpoint do container này mở ra,
hãy tạo một NodePort {{< glossary_tooltip text="Service" term_id="service" >}}
cho phép truy cập vào endpoint từ bên trong container control plane của kind.

```shell
kubectl expose pod audit-pod --type NodePort --port 5678
```

Kiểm tra cổng nào đã được gán cho Service trên node.

```shell
kubectl get service audit-pod
```

Kết quả đầu ra tương tự như:
```
NAME        TYPE       CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
audit-pod   NodePort   10.111.36.142   <none>        5678:32373/TCP   72s
```

Bây giờ bạn có thể sử dụng `curl` để truy cập endpoint đó từ bên trong container control plane của kind,
tại cổng được mở bởi Service này. Sử dụng `docker exec` để chạy lệnh `curl` bên trong
container thuộc về container control plane đó:

```shell
# Đổi 32373 thành số cổng bạn thấy từ "kubectl get service audit-pod"
docker exec -it kind-control-plane curl localhost:32373
```

```
just made some syscalls!
```

Bạn có thể thấy rằng tiến trình đang chạy, nhưng nó thực sự đã gọi những syscall nào?
Vì Pod này đang chạy trong một cluster cục bộ, bạn sẽ có thể xem chúng
trong `/var/log/syslog` trên hệ thống cục bộ của mình. Mở một cửa sổ terminal mới và dùng `tail` để theo dõi đầu ra cho các
lời gọi từ `http-echo`:

```shell
# Đường dẫn nhật ký trên máy tính của bạn có thể khác với "/var/log/syslog"
tail -f /var/log/syslog | grep 'http-echo'
```

Bạn sẽ thấy ngay một số nhật ký về các syscall do `http-echo` thực hiện, và nếu bạn chạy `curl` lần nữa bên trong
container control plane, bạn sẽ thấy thêm nhiều đầu ra được ghi vào nhật ký.

Ví dụ:
```
Jul  6 15:37:40 my-machine kernel: [369128.669452] audit: type=1326 audit(1594067860.484:14536): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=51 compat=0 ip=0x46fe1f code=0x7ffc0000
Jul  6 15:37:40 my-machine kernel: [369128.669453] audit: type=1326 audit(1594067860.484:14537): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=54 compat=0 ip=0x46fdba code=0x7ffc0000
Jul  6 15:37:40 my-machine kernel: [369128.669455] audit: type=1326 audit(1594067860.484:14538): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=202 compat=0 ip=0x455e53 code=0x7ffc0000
Jul  6 15:37:40 my-machine kernel: [369128.669456] audit: type=1326 audit(1594067860.484:14539): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=288 compat=0 ip=0x46fdba code=0x7ffc0000
Jul  6 15:37:40 my-machine kernel: [369128.669517] audit: type=1326 audit(1594067860.484:14540): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=0 compat=0 ip=0x46fd44 code=0x7ffc0000
Jul  6 15:37:40 my-machine kernel: [369128.669519] audit: type=1326 audit(1594067860.484:14541): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=270 compat=0 ip=0x4559b1 code=0x7ffc0000
Jul  6 15:38:40 my-machine kernel: [369188.671648] audit: type=1326 audit(1594067920.488:14559): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=270 compat=0 ip=0x4559b1 code=0x7ffc0000
Jul  6 15:38:40 my-machine kernel: [369188.671726] audit: type=1326 audit(1594067920.488:14560): auid=4294967295 uid=0 gid=0 ses=4294967295 pid=29064 comm="http-echo" exe="/http-echo" sig=0 arch=c000003e syscall=202 compat=0 ip=0x455e53 code=0x7ffc0000
```

Bạn có thể bắt đầu hiểu các syscall mà tiến trình `http-echo` cần bằng cách
xem mục `syscall=` trên mỗi dòng. Mặc dù những dòng này khó có thể
bao gồm toàn bộ các syscall mà nó sử dụng, đây có thể là cơ sở để xây dựng một profile seccomp
cho container này.

Xóa Service và Pod trước khi chuyển sang phần tiếp theo:

```shell
kubectl delete service audit-pod --wait
kubectl delete pod audit-pod --wait --now
```

## Tạo một Pod với profile seccomp gây ra vi phạm

Để minh họa, hãy áp dụng một profile cho Pod mà không cho phép bất kỳ
syscall nào.

Manifest cho phần minh họa này là:

{{% code_sample file="pods/security/seccomp/ga/violation-pod.yaml" %}}

Thử tạo Pod trong cluster:

```shell
kubectl apply -f https://k8s.io/examples/pods/security/seccomp/ga/violation-pod.yaml
```

Pod được tạo, nhưng có sự cố xảy ra.
Nếu bạn kiểm tra trạng thái của Pod, bạn sẽ thấy nó không thể khởi chạy.

```shell
kubectl get pod violation-pod
```

```
NAME            READY   STATUS             RESTARTS   AGE
violation-pod   0/1     CrashLoopBackOff   1          6s
```

Như đã thấy trong ví dụ trước, tiến trình `http-echo` yêu cầu khá nhiều
syscall. Ở đây seccomp đã được chỉ thị trả về lỗi đối với mọi syscall bằng cách đặt
`"defaultAction": "SCMP_ACT_ERRNO"`. Cách này cực kỳ an toàn, nhưng lại loại bỏ
khả năng thực hiện bất kỳ việc gì có ích. Điều bạn thực sự muốn là chỉ cấp cho các workload
những đặc quyền mà chúng cần.

Xóa Pod trước khi chuyển sang phần tiếp theo:

```shell
kubectl delete pod violation-pod --wait --now
```

## Tạo một Pod với profile seccomp chỉ cho phép các syscall cần thiết

Nếu bạn xem qua profile `fine-grained.json`, bạn sẽ nhận thấy một số syscall
đã xuất hiện trong syslog của ví dụ đầu tiên khi profile đặt `"defaultAction":
"SCMP_ACT_LOG"`. Bây giờ profile đang đặt `"defaultAction": "SCMP_ACT_ERRNO"`,
nhưng cho phép tường minh một tập hợp các syscall trong khối `"action": "SCMP_ACT_ALLOW"`.
Lý tưởng là container sẽ chạy thành công và bạn sẽ không thấy thông báo nào
được gửi tới `syslog`.

Manifest cho ví dụ này là:

{{% code_sample file="pods/security/seccomp/ga/fine-pod.yaml" %}}

Tạo Pod trong cluster của bạn:

```shell
kubectl apply -f https://k8s.io/examples/pods/security/seccomp/ga/fine-pod.yaml
```

```shell
kubectl get pod fine-pod
```

Pod sẽ hiển thị là đã khởi chạy thành công:
```
NAME        READY   STATUS    RESTARTS   AGE
fine-pod   1/1     Running   0          30s
```

Mở một cửa sổ terminal mới và dùng `tail` để theo dõi các mục nhật ký
đề cập đến các lời gọi từ `http-echo`:

```shell
# Đường dẫn nhật ký trên máy tính của bạn có thể khác với "/var/log/syslog"
tail -f /var/log/syslog | grep 'http-echo'
```

Tiếp theo, mở Pod bằng một NodePort Service:

```shell
kubectl expose pod fine-pod --type NodePort --port 5678
```

Kiểm tra cổng nào đã được gán cho Service trên node:

```shell
kubectl get service fine-pod
```

Kết quả đầu ra tương tự như:
```
NAME        TYPE       CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
fine-pod    NodePort   10.111.36.142   <none>        5678:32373/TCP   72s
```

Sử dụng `curl` để truy cập endpoint đó từ bên trong container control plane của kind:

```shell
# Đổi 32373 thành số cổng bạn thấy từ "kubectl get service fine-pod"
docker exec -it kind-control-plane curl localhost:32373
```

```
just made some syscalls!
```

Bạn sẽ không thấy đầu ra nào trong `syslog`. Điều này là do profile đã cho phép tất cả
các syscall cần thiết và chỉ định rằng lỗi sẽ xảy ra nếu một syscall nằm ngoài
danh sách được gọi. Đây là tình huống lý tưởng xét về góc độ bảo mật, nhưng
đòi hỏi nhiều công sức để phân tích chương trình. Sẽ rất tốt nếu có một
cách đơn giản hơn để tiến gần hơn tới mức bảo mật này mà không cần bỏ ra quá nhiều công sức.

Xóa Service và Pod trước khi chuyển sang phần tiếp theo:

```shell
kubectl delete service fine-pod --wait
kubectl delete pod fine-pod --wait --now
```

## Bật sử dụng `RuntimeDefault` làm profile seccomp mặc định cho tất cả các workload {#enable-the-use-of-runtimedefault-as-the-default-seccomp-profile-for-all-workloads}

{{< feature-state state="stable" for_k8s_version="v1.27" >}}

Để sử dụng cơ chế profile seccomp mặc định, bạn phải chạy kubelet với
[cờ dòng lệnh](/docs/reference/command-line-tools-reference/kubelet) `--seccomp-default`
được bật cho từng node nơi bạn muốn sử dụng tính năng này.

Nếu được bật, kubelet sẽ sử dụng profile seccomp `RuntimeDefault` theo mặc định, vốn được
định nghĩa bởi container runtime, thay vì sử dụng chế độ `Unconfined` (tắt seccomp).
Các profile mặc định hướng tới việc cung cấp một tập hợp
các thiết lập bảo mật mặc định mạnh mẽ trong khi vẫn bảo toàn chức năng của workload. Có khả năng
các profile mặc định sẽ khác nhau giữa các container runtime và các phiên bản
phát hành của chúng, ví dụ khi so sánh giữa CRI-O và containerd.

{{< alert color="info" title="Lưu ý" >}}
Việc bật tính năng này sẽ không thay đổi trường API `securityContext.seccompProfile` của Kubernetes
cũng như không thêm các annotation đã bị deprecated của
workload. Điều này mang lại cho người dùng khả năng quay lui (rollback) bất cứ lúc nào mà không
thực sự phải thay đổi cấu hình workload. Các công cụ như
[`crictl inspect`](https://github.com/kubernetes-sigs/cri-tools) có thể được sử dụng để
xác minh profile seccomp nào đang được một container sử dụng.
{{< /alert >}}

Một số workload có thể yêu cầu mức độ giới hạn syscall thấp hơn các workload khác.
Điều này có nghĩa là chúng có thể gặp lỗi trong thời gian chạy ngay cả với profile `RuntimeDefault`.
Để khắc phục lỗi như vậy, bạn có thể:

- Chạy workload một cách tường minh ở chế độ `Unconfined`.
- Tắt tính năng `SeccompDefault` cho các node. Đồng thời đảm bảo rằng
  các workload được lập lịch trên các node nơi tính năng này bị tắt.
- Tạo một profile seccomp tùy chỉnh cho workload.

Nếu bạn đang đưa tính năng này vào một cluster giống môi trường production, dự án Kubernetes
khuyến nghị bạn bật feature gate này trên một nhóm nhỏ các node của mình rồi
kiểm thử việc thực thi workload trước khi triển khai thay đổi trên toàn cluster.

Bạn có thể tìm thông tin chi tiết hơn về chiến lược nâng cấp và hạ cấp khả thi
trong Kubernetes Enhancement Proposal (KEP) liên quan:
[Enable seccomp by default](https://github.com/kubernetes/enhancements/tree/9a124fd29d1f9ddf2ff455c49a630e3181992c25/keps/sig-node/2413-seccomp-by-default#upgrade--downgrade-strategy).

Kubernetes {{< skew currentVersion >}} cho phép bạn cấu hình profile seccomp
được áp dụng khi spec của một Pod không định nghĩa một profile seccomp cụ thể.
Tuy nhiên, bạn vẫn cần bật cơ chế mặc định này cho từng node nơi bạn muốn
sử dụng nó.

Nếu bạn đang chạy một cluster Kubernetes {{< skew currentVersion >}} và muốn
bật tính năng này, hãy chạy kubelet với cờ dòng lệnh `--seccomp-default`,
hoặc bật nó thông qua [tệp cấu hình kubelet](/docs/tasks/administer-cluster/kubelet-config-file/). Để bật
feature gate trong [kind](https://kind.sigs.k8s.io), hãy đảm bảo rằng `kind` cung cấp
phiên bản Kubernetes tối thiểu được yêu cầu và bật tính năng `SeccompDefault`
[trong cấu hình kind](https://kind.sigs.k8s.io/docs/user/quick-start/#enable-feature-gates-in-your-cluster):

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
    image: kindest/node:v1.28.0@sha256:9f3ff58f19dcf1a0611d11e8ac989fdb30a28f40f236f59f0bea31fb956ccf5c
    kubeadmConfigPatches:
      - |
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            seccomp-default: "true"
  - role: worker
    image: kindest/node:v1.28.0@sha256:9f3ff58f19dcf1a0611d11e8ac989fdb30a28f40f236f59f0bea31fb956ccf5c
    kubeadmConfigPatches:
      - |
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            seccomp-default: "true"
```

Nếu cluster đã sẵn sàng, thì khi chạy một Pod:

```shell
kubectl run --rm -it --restart=Never --image=alpine alpine -- sh
```

Giờ đây sẽ có profile seccomp mặc định được gắn kèm. Điều này có thể được xác minh bằng cách
sử dụng `docker exec` để chạy `crictl inspect` cho container trên node worker
của kind:

```shell
docker exec -it kind-worker bash -c \
    'crictl inspect $(crictl ps --name=alpine -q) | jq .info.runtimeSpec.linux.seccomp'
```

```json
{
  "defaultAction": "SCMP_ACT_ERRNO",
  "architectures": ["SCMP_ARCH_X86_64", "SCMP_ARCH_X86", "SCMP_ARCH_X32"],
  "syscalls": [
    {
      "names": ["..."]
    }
  ]
}
```

## {{% heading "whatsnext" %}}

Bạn có thể tìm hiểu thêm về Linux seccomp:

* [Tổng quan về seccomp](https://lwn.net/Articles/656307/)
* [Các profile bảo mật seccomp cho Docker](https://docs.docker.com/engine/security/seccomp/)
