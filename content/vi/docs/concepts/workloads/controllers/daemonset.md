---
title: DaemonSet
api_metadata:
- apiVersion: "apps/v1"
  kind: "DaemonSet"
description: >-
 DaemonSet định nghĩa các Pod cung cấp tiện ích cục bộ trên node. Các tiện ích này có thể là thành phần nền tảng cho hoạt động của cluster, chẳng hạn công cụ hỗ trợ mạng, hoặc là một phần của add-on.
content_type: concept
weight: 40
hide_summary: true # Listed separately in section index
---

<!-- overview -->

Một _DaemonSet_ đảm bảo rằng tất cả (hoặc một số) Node chạy một bản sao của một Pod. Khi các node được thêm vào
cluster, các Pod được thêm vào chúng. Khi các node bị gỡ khỏi cluster, những Pod đó được thu gom
rác (garbage collected). Xóa một DaemonSet sẽ dọn dẹp các Pod mà nó đã tạo.

Một số cách dùng điển hình của DaemonSet:

- chạy một daemon lưu trữ cho cluster trên mọi node
- chạy một daemon thu thập log trên mọi node
- chạy một daemon giám sát node trên mọi node

Trong trường hợp đơn giản, một DaemonSet bao phủ tất cả các node sẽ được dùng cho mỗi loại daemon.
Một thiết lập phức tạp hơn có thể dùng nhiều DaemonSet cho cùng một loại daemon, nhưng với
các cờ (flag) khác nhau và/hoặc yêu cầu bộ nhớ và CPU khác nhau cho từng loại phần cứng.

<!-- body -->

## Viết DaemonSet Spec

### Tạo DaemonSet

Bạn có thể mô tả một DaemonSet trong một tệp YAML. Ví dụ, tệp `daemonset.yaml` dưới đây
mô tả một DaemonSet chạy image Docker fluentd-elasticsearch:

{{% code_sample file="controllers/daemonset.yaml" %}}

Tạo một DaemonSet từ tệp YAML:

```
kubectl apply -f https://k8s.io/examples/controllers/daemonset.yaml
```

### Các trường bắt buộc

Như với mọi cấu hình Kubernetes khác, một DaemonSet cần các trường `apiVersion`, `kind` và `metadata`. Để biết
thông tin chung về cách làm việc với tệp cấu hình, xem
[chạy ứng dụng stateless](/docs/tasks/run-application/run-stateless-application-deployment/)
và [quản lý đối tượng bằng kubectl](/docs/concepts/overview/working-with-objects/object-management/).

Tên của một đối tượng DaemonSet phải là một
[DNS subdomain name](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names)
hợp lệ.

Một DaemonSet cũng cần một phần
[`.spec`](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md#spec-and-status).

### Pod Template

`.spec.template` là một trong các trường bắt buộc trong `.spec`.

`.spec.template` là một [Pod template](/docs/concepts/workloads/pods/#pod-templates).
Nó có schema giống hệt một {{< glossary_tooltip text="Pod" term_id="pod" >}},
ngoại trừ việc nó được lồng vào trong và không có `apiVersion` hay `kind`.

Ngoài các trường bắt buộc của một Pod, Pod template trong DaemonSet phải chỉ định
các label phù hợp (xem [Pod selector](#pod-selector)).

Pod template trong DaemonSet phải có [`RestartPolicy`](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy)
 bằng `Always`, hoặc để trống, khi đó mặc định là `Always`.

### Pod Selector {#pod-selector}

Trường `.spec.selector` là một Pod selector. Nó hoạt động giống như `.spec.selector` của
một [Job](/docs/concepts/workloads/controllers/job/).

Bạn phải chỉ định một Pod selector khớp với các label của
`.spec.template`.
Ngoài ra, khi một DaemonSet đã được tạo,
`.spec.selector` của nó không thể bị thay đổi. Việc thay đổi Pod selector có thể dẫn đến
việc vô tình làm các Pod trở thành orphan (mồ côi), và người dùng thấy điều này gây nhầm lẫn.

`.spec.selector` là một đối tượng gồm hai trường:

* `matchLabels` - hoạt động giống như `.spec.selector` của một
  [ReplicationController](/docs/concepts/workloads/controllers/replicationcontroller/).
* `matchExpressions` - cho phép xây dựng các selector phức tạp hơn bằng cách chỉ định key,
  danh sách các giá trị và một toán tử liên hệ giữa key và các giá trị.

Khi cả hai được chỉ định, kết quả là phép AND của chúng.

`.spec.selector` phải khớp với `.spec.template.metadata.labels`.
Cấu hình mà hai phần này không khớp nhau sẽ bị API từ chối.

### Chạy Pod trên các Node được chọn

Nếu bạn chỉ định `.spec.template.spec.nodeSelector`, DaemonSet controller sẽ
tạo Pod trên các node khớp với [node selector](/docs/concepts/scheduling-eviction/assign-pod-node/) đó.
Tương tự, nếu bạn chỉ định `.spec.template.spec.affinity`,
DaemonSet controller sẽ tạo Pod trên các node khớp với
[node affinity](/docs/concepts/scheduling-eviction/assign-pod-node/) đó.
Nếu bạn không chỉ định cái nào, DaemonSet controller sẽ tạo Pod trên tất cả các node.

## Cách các Daemon Pod được lập lịch {#how-daemon-pods-are-scheduled}

Có thể dùng DaemonSet để đảm bảo rằng mọi node đủ điều kiện đều chạy một bản sao của một Pod.
DaemonSet controller tạo một Pod cho mỗi node đủ điều kiện và thêm
trường `spec.affinity.nodeAffinity` của Pod để khớp với host đích. Sau
khi Pod được tạo, scheduler mặc định thường tiếp quản và gắn (bind)
Pod vào host đích bằng cách đặt trường `.spec.nodeName`. Nếu Pod mới
không vừa với node, scheduler mặc định có thể preempt (evict) một số
Pod hiện có dựa trên
[mức ưu tiên](/docs/concepts/scheduling-eviction/pod-priority-preemption/#pod-priority)
của Pod mới.

{{< note >}}
Nếu việc Pod của DaemonSet chạy trên mỗi node là quan trọng, bạn thường nên
đặt `.spec.template.spec.priorityClassName` của DaemonSet thành một
[PriorityClass](/docs/concepts/scheduling-eviction/pod-priority-preemption/#priorityclass)
có mức ưu tiên cao hơn để đảm bảo việc evict này xảy ra.
{{< /note >}}

Người dùng có thể chỉ định một scheduler khác cho các Pod của DaemonSet, bằng cách
đặt trường `.spec.template.spec.schedulerName` của DaemonSet.

Node affinity ban đầu được chỉ định tại trường
`.spec.template.spec.affinity.nodeAffinity` (nếu có) được DaemonSet controller
xem xét khi đánh giá các node đủ điều kiện,
nhưng được thay thế trên Pod được tạo bằng node affinity khớp với tên
của node đủ điều kiện.

```yaml
nodeAffinity:
  requiredDuringSchedulingIgnoredDuringExecution:
    nodeSelectorTerms:
    - matchFields:
      - key: metadata.name
        operator: In
        values:
        - target-host-name
```


### Taint và toleration

DaemonSet controller tự động thêm một tập hợp các {{< glossary_tooltip
text="toleration" term_id="toleration" >}} vào các Pod của DaemonSet:

{{< table caption="Các toleration cho Pod của DaemonSet" >}}

| Toleration key                                                                                                        | Effect       | Chi tiết                                                                                                                                       |
| --------------------------------------------------------------------------------------------------------------------- | ------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| [`node.kubernetes.io/not-ready`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-not-ready)             | `NoExecute`  | Pod của DaemonSet có thể được lập lịch lên các node không khỏe mạnh hoặc chưa sẵn sàng nhận Pod. Mọi Pod của DaemonSet đang chạy trên các node như vậy sẽ không bị evict. |
| [`node.kubernetes.io/unreachable`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-unreachable)         | `NoExecute`  | Pod của DaemonSet có thể được lập lịch lên các node mà node controller không thể liên lạc tới. Mọi Pod của DaemonSet đang chạy trên các node như vậy sẽ không bị evict. |
| [`node.kubernetes.io/disk-pressure`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-disk-pressure)     | `NoSchedule` | Pod của DaemonSet có thể được lập lịch lên các node gặp vấn đề về áp lực đĩa (disk pressure).                                                                         |
| [`node.kubernetes.io/memory-pressure`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-memory-pressure) | `NoSchedule` | Pod của DaemonSet có thể được lập lịch lên các node gặp vấn đề về áp lực bộ nhớ (memory pressure).                                                                        |
| [`node.kubernetes.io/pid-pressure`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-pid-pressure) | `NoSchedule` | Pod của DaemonSet có thể được lập lịch lên các node gặp vấn đề về áp lực tiến trình (process pressure).                                                                        |
| [`node.kubernetes.io/unschedulable`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-unschedulable)   | `NoSchedule` | Pod của DaemonSet có thể được lập lịch lên các node không thể lập lịch (unschedulable).                                                                            |
| [`node.kubernetes.io/network-unavailable`](/docs/reference/labels-annotations-taints/#node-kubernetes-io-network-unavailable) | `NoSchedule` | **Chỉ được thêm cho các Pod của DaemonSet yêu cầu host networking**, tức là các Pod có `spec.hostNetwork: true`. Các Pod của DaemonSet như vậy có thể được lập lịch lên các node không có mạng khả dụng.|

{{< /table >}}

Bạn cũng có thể thêm toleration riêng vào các Pod của DaemonSet bằng cách
định nghĩa chúng trong Pod template của DaemonSet.

Vì DaemonSet controller tự động đặt toleration
`node.kubernetes.io/unschedulable:NoSchedule`,
Kubernetes có thể chạy các Pod của DaemonSet trên những node được đánh dấu là _unschedulable_.

Nếu bạn dùng DaemonSet để cung cấp một chức năng quan trọng ở cấp node, chẳng hạn
[mạng cho cluster](/docs/concepts/cluster-administration/networking/), việc
Kubernetes đặt các Pod của DaemonSet lên node trước khi chúng sẵn sàng là điều hữu ích.
Ví dụ, nếu không có toleration đặc biệt đó, bạn có thể rơi vào tình huống deadlock
khi node không được đánh dấu là sẵn sàng vì network plugin chưa chạy ở đó, và đồng thời
network plugin không chạy trên node đó vì node chưa sẵn sàng.

## Giao tiếp với các Daemon Pod {#communicating-with-daemon-pods}

Một số mô hình có thể dùng để giao tiếp với các Pod trong một DaemonSet:

- **Push**: Các Pod trong DaemonSet được cấu hình để gửi cập nhật tới một service khác, chẳng hạn
  một cơ sở dữ liệu thống kê. Chúng không có client.
- **NodeIP và cổng đã biết**: Các Pod trong DaemonSet có thể dùng `hostPort`, để các Pod
  có thể truy cập được qua IP của node.
  Client bằng cách nào đó biết danh sách IP của node, và biết cổng theo quy ước.
- **DNS**: Tạo một [headless service](/docs/concepts/services-networking/service/#headless-services)
  với cùng Pod selector, rồi khám phá các DaemonSet bằng resource `endpoints`
  hoặc lấy nhiều bản ghi A từ DNS.
- **Service**: Tạo một service với cùng Pod selector, và dùng service đó để truy cập một
  daemon trên một node ngẫu nhiên. Dùng [Service Internal Traffic Policy](/docs/concepts/services-networking/service-traffic-policy/)
  để giới hạn trong các Pod trên cùng node.

## Cập nhật DaemonSet

Nếu label của node bị thay đổi, DaemonSet sẽ nhanh chóng thêm Pod vào các node mới khớp và xóa
Pod khỏi các node không còn khớp.

Bạn có thể sửa đổi các Pod mà DaemonSet tạo ra. Tuy nhiên, Pod không cho phép cập nhật mọi
trường. Ngoài ra, DaemonSet controller sẽ dùng template ban đầu vào lần
tiếp theo một node (kể cả cùng tên) được tạo.

Bạn có thể xóa một DaemonSet. Nếu bạn chỉ định `--cascade=orphan` với `kubectl`, các Pod
sẽ được để lại trên các node. Nếu sau đó bạn tạo một DaemonSet mới với cùng selector,
DaemonSet mới sẽ nhận các Pod hiện có. Nếu có Pod nào cần được thay thế, DaemonSet sẽ thay
chúng theo `updateStrategy` của nó.

Bạn có thể [thực hiện rolling update](/docs/tasks/manage-daemon/update-daemon-set/) cho một DaemonSet.

## Các lựa chọn thay thế cho DaemonSet

### Init script

Hoàn toàn có thể chạy các tiến trình daemon bằng cách khởi động chúng trực tiếp trên node (ví dụ dùng
`init`, `upstartd` hoặc `systemd`). Cách này hoàn toàn ổn. Tuy nhiên, chạy các tiến trình như vậy
qua DaemonSet có một số ưu điểm:

- Có thể giám sát và quản lý log của daemon theo cùng cách như với ứng dụng.
- Cùng ngôn ngữ cấu hình và công cụ (ví dụ Pod template, `kubectl`) cho daemon và ứng dụng.
- Chạy daemon trong container với giới hạn tài nguyên giúp tăng cách ly giữa daemon và các
  container của ứng dụng. Tuy nhiên, điều này cũng có thể đạt được bằng cách chạy daemon trong container nhưng không trong Pod.

### Pod trần (Bare Pod)

Bạn có thể tạo trực tiếp các Pod chỉ định một node cụ thể để chạy. Tuy nhiên,
DaemonSet thay thế các Pod bị xóa hoặc bị chấm dứt vì bất kỳ lý do gì, chẳng hạn khi
node hỏng hoặc khi bảo trì node gây gián đoạn, ví dụ nâng cấp kernel. Vì lý do này, bạn nên
dùng DaemonSet thay vì tạo từng Pod riêng lẻ.

### Static Pod

Bạn có thể tạo Pod bằng cách ghi một tệp vào một thư mục nhất định do kubelet theo dõi. Chúng
được gọi là [static Pod](/docs/tasks/configure-pod-container/static-pod/).
Không giống DaemonSet, static Pod không thể được quản lý bằng kubectl
hoặc các API client khác của Kubernetes. Static Pod không phụ thuộc vào apiserver, nên hữu ích
trong các trường hợp bootstrap cluster. Ngoài ra, static Pod có thể bị ngừng hỗ trợ (deprecated) trong tương lai.

### Deployment

DaemonSet tương tự [Deployment](/docs/concepts/workloads/controllers/deployment/) ở chỗ
cả hai đều tạo Pod, và các Pod đó có những tiến trình không được kỳ vọng sẽ kết thúc (ví dụ web server,
storage server).

Dùng Deployment cho các service stateless, như frontend, nơi việc tăng giảm
số bản sao và rollout các bản cập nhật quan trọng hơn việc kiểm soát chính xác Pod chạy trên host nào. Dùng DaemonSet khi
việc luôn có một bản sao của Pod chạy trên
tất cả hoặc một số host nhất định là quan trọng, nếu DaemonSet cung cấp chức năng cấp node cho phép các Pod khác chạy đúng trên node cụ thể đó.

Ví dụ, [network plugin](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/) thường có một thành phần chạy dưới dạng DaemonSet. Thành phần DaemonSet đó đảm bảo node nơi nó đang chạy có mạng cluster hoạt động được.


## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods):
  * Tìm hiểu về [static Pod](/docs/tasks/configure-pod-container/static-pod/), hữu ích để chạy các thành phần
    {{< glossary_tooltip text="control plane" term_id="control-plane" >}} của Kubernetes.
* Tìm hiểu cách dùng DaemonSet:
  * [Thực hiện rolling update cho DaemonSet](/docs/tasks/manage-daemon/update-daemon-set/).
  * [Thực hiện rollback cho DaemonSet](/docs/tasks/manage-daemon/rollback-daemon-set/)
    (ví dụ, nếu một lần rollout không diễn ra như bạn mong đợi).
* Tìm hiểu [cách Kubernetes gán Pod cho Node](/docs/concepts/scheduling-eviction/assign-pod-node/).
* Tìm hiểu về [device plugin](/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/) và
  [add-on](/docs/concepts/cluster-administration/addons/), thường chạy dưới dạng DaemonSet.
* `DaemonSet` là một resource cấp cao nhất trong Kubernetes REST API.
  Đọc định nghĩa đối tượng {{< api-reference page="apps/daemon-set-v1" >}}
  để hiểu API dành cho daemon set.
