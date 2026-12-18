---
title: Leases
api_metadata:
- apiVersion: "coordination.k8s.io/v1"
  kind: "Lease"
content_type: concept
weight: 30
---

<!-- overview -->

Các hệ thống phân tán thường cần đến _lease_, một cơ chế dùng để khóa tài nguyên dùng chung
và điều phối hoạt động giữa các thành viên trong một tập hợp.
Trong Kubernetes, khái niệm lease được biểu diễn bởi các đối tượng [Lease](/docs/reference/kubernetes-api/cluster-resources/lease-v1/)
trong {{< glossary_tooltip text="API Group" term_id="api-group" >}} `coordination.k8s.io`,
được sử dụng cho các khả năng thiết yếu của hệ thống như node heartbeat và bầu chọn leader (leader election) ở cấp thành phần.

<!-- body -->

## Node heartbeats {#node-heart-beats}

Kubernetes sử dụng Lease API để truyền tín hiệu node heartbeat từ kubelet tới Kubernetes API server.
Với mỗi `Node`, có một đối tượng `Lease` với tên tương ứng trong namespace `kube-node-lease`.
Ở tầng bên dưới, mỗi lần kubelet gửi heartbeat là một yêu cầu **update** lên đối tượng `Lease` này, cập nhật
trường `spec.renewTime` của Lease. Control plane của Kubernetes sử dụng dấu thời gian của trường này
để xác định tính khả dụng của `Node` đó.

Xem [Các đối tượng Node Lease](/docs/concepts/architecture/nodes/#node-heartbeats) để biết thêm chi tiết.

## Bầu chọn leader (Leader election) {#leader-election}

Kubernetes cũng sử dụng Lease để đảm bảo chỉ có một phiên bản duy nhất của một thành phần đang chạy tại bất kỳ thời điểm nào.
Cơ chế này được dùng bởi các thành phần của control plane như `kube-controller-manager` và `kube-scheduler` trong
các cấu hình HA (High Availability), nơi chỉ một phiên bản của thành phần chạy chính trong khi các phiên bản
còn lại ở chế độ chờ (stand-by).

Đọc [bầu chọn leader có điều phối (coordinated leader election)](/docs/concepts/cluster-administration/coordinated-leader-election)
để tìm hiểu cách Kubernetes xây dựng trên Lease API để chọn phiên bản thành phần nào
đóng vai trò leader.

### Giải phóng khóa của kube-controller-manager khi thoát {#kube-controller-manager-lock-release-on-exit}

{{< feature-state feature_gate_name="ControllerManagerReleaseLeaderElectionLockOnExit" >}}

Khi feature gate `ControllerManagerReleaseLeaderElectionLockOnExit` được bật,
`kube-controller-manager` sẽ chủ động giải phóng khóa bầu chọn leader của nó trong quá trình
chuyển giao leader, thay vì chờ TTL của khóa hết hạn. Điều này cho phép
bầu chọn leader mới nhanh hơn, giảm độ trễ khi chuyển giao leader.

## Danh tính API server (API server identity) {#api-server-identity}

{{< feature-state feature_gate_name="APIServerIdentity" >}}

Từ Kubernetes v1.26, mỗi `kube-apiserver` sử dụng Lease API để công bố danh tính của mình tới
phần còn lại của hệ thống. Mặc dù không đặc biệt hữu ích khi đứng một mình, cơ chế này cung cấp cách để các client
khám phá có bao nhiêu phiên bản `kube-apiserver` đang vận hành control plane của Kubernetes.
Sự tồn tại của các lease cho kube-apiserver mở đường cho các tính năng tương lai có thể cần sự phối hợp giữa
các kube-apiserver với nhau.

Bạn có thể kiểm tra các Lease thuộc sở hữu của từng kube-apiserver bằng cách tìm các đối tượng lease trong namespace `kube-system`
với tên `apiserver-<sha256-hash>`. Ngoài ra, bạn có thể dùng label selector `apiserver.kubernetes.io/identity=kube-apiserver`:

```shell
kubectl -n kube-system get lease -l apiserver.kubernetes.io/identity=kube-apiserver
```
```
NAME                                        HOLDER                                                                           AGE
apiserver-07a5ea9b9b072c4a5f3d1c3702        apiserver-07a5ea9b9b072c4a5f3d1c3702_0c8914f7-0f35-440e-8676-7844977d3a05        5m33s
apiserver-7be9e061c59d368b3ddaf1376e        apiserver-7be9e061c59d368b3ddaf1376e_84f2a85d-37c1-4b14-b6b9-603e62e4896f        4m23s
apiserver-1dfef752bcb36637d2763d1868        apiserver-1dfef752bcb36637d2763d1868_c5ffa286-8a9a-45d4-91e7-61118ed58d2e        4m43s

```

Chuỗi băm SHA256 dùng trong tên lease dựa trên hostname của hệ điều hành mà API server đó nhìn thấy. Mỗi kube-apiserver nên được
cấu hình để sử dụng một hostname duy nhất trong cluster. Các phiên bản kube-apiserver mới sử dụng cùng hostname
sẽ tiếp quản các Lease hiện có bằng một holder identity mới, thay vì khởi tạo các đối tượng Lease mới. Bạn có thể kiểm tra
hostname mà kube-apiserver đang dùng bằng cách xem giá trị của label `kubernetes.io/hostname`:

```shell
kubectl -n kube-system get lease apiserver-07a5ea9b9b072c4a5f3d1c3702 -o yaml
```
```yaml
apiVersion: coordination.k8s.io/v1
kind: Lease
metadata:
  creationTimestamp: "2023-07-02T13:16:48Z"
  labels:
    apiserver.kubernetes.io/identity: kube-apiserver
    kubernetes.io/hostname: master-1
  name: apiserver-07a5ea9b9b072c4a5f3d1c3702
  namespace: kube-system
  resourceVersion: "334899"
  uid: 90870ab5-1ba9-4523-b215-e4d4e662acb1
spec:
  holderIdentity: apiserver-07a5ea9b9b072c4a5f3d1c3702_0c8914f7-0f35-440e-8676-7844977d3a05
  leaseDurationSeconds: 3600
  renewTime: "2023-07-04T21:58:48.065888Z"
```

Các lease đã hết hạn từ những kube-apiserver không còn tồn tại sẽ được các kube-apiserver mới thu gom rác (garbage collect) sau 1 giờ.

Bạn có thể tắt các lease định danh API server bằng cách vô hiệu hóa
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `APIServerIdentity`.

## Workloads {#custom-workload}

Workload của riêng bạn cũng có thể tự định nghĩa cách sử dụng Lease. Ví dụ, bạn có thể chạy một
{{< glossary_tooltip term_id="controller" text="controller" >}} tùy chỉnh trong đó một thành viên chính (primary hoặc leader)
thực hiện các thao tác mà các thành viên ngang hàng không làm. Bạn định nghĩa một Lease để các bản sao controller có thể chọn
hoặc bầu chọn ra một leader, sử dụng Kubernetes API để phối hợp.
Nếu bạn sử dụng Lease, thực hành tốt nhất là đặt tên cho Lease sao cho gắn liền rõ ràng với
sản phẩm hoặc thành phần đó. Ví dụ, nếu bạn có một thành phần tên là Example Foo, hãy dùng Lease tên là
`example-foo`.

Nếu người vận hành cluster hoặc người dùng cuối khác có thể triển khai nhiều phiên bản của một thành phần, hãy chọn một
tiền tố tên và áp dụng một cơ chế (chẳng hạn như băm tên của Deployment) để tránh trùng tên
cho các Lease.

Bạn có thể sử dụng một cách tiếp cận khác miễn là đạt được cùng kết quả: các sản phẩm phần mềm khác nhau
không xung đột với nhau.
