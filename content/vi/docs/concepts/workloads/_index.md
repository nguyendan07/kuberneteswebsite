---
title: "Workloads"
weight: 55
description: >
  Tìm hiểu về Pod, đối tượng tính toán nhỏ nhất có thể triển khai trong Kubernetes, và các lớp trừu tượng cấp cao hơn giúp bạn chạy chúng.
no_list: true
card:
  title: Workloads và Pod
  name: concepts
  weight: 60
---

{{< glossary_definition term_id="workload" length="short" >}}
Dù workload của bạn là một thành phần đơn lẻ hay gồm nhiều thành phần phối hợp với nhau, trên Kubernetes bạn chạy
nó bên trong một tập hợp [_Pod_](/docs/concepts/workloads/pods).
Trong Kubernetes, một Pod đại diện cho một tập hợp gồm một hoặc nhiều
{{< glossary_tooltip text="container" term_id="container" >}} đang chạy trên cluster của bạn.

Các Pod của Kubernetes có một [vòng đời xác định](/docs/concepts/workloads/pods/pod-lifecycle/).
Ví dụ, khi một Pod đang chạy trong cluster của bạn, nếu {{< glossary_tooltip text="node" term_id="node" >}}
chạy Pod đó gặp lỗi nghiêm trọng thì toàn bộ các Pod trên node đó đều thất bại.
Kubernetes coi mức độ lỗi này là cuối cùng: bạn sẽ cần tạo một Pod mới để phục hồi,
ngay cả khi node sau đó hoạt động bình thường trở lại.

Tuy nhiên, để công việc dễ dàng hơn đáng kể, bạn không cần quản lý từng Pod trực tiếp.
Thay vào đó, bạn có thể dùng các _workload resource_ để quản lý một tập hợp Pod thay cho bạn.
Các resource này cấu hình các {{< glossary_tooltip term_id="controller" text="controller" >}}
để đảm bảo đúng số lượng Pod đúng loại đang chạy, khớp với trạng thái
bạn đã chỉ định.

Kubernetes cung cấp một số workload resource tích hợp sẵn:

* [Deployment](/docs/concepts/workloads/controllers/deployment/) và [ReplicaSet](/docs/concepts/workloads/controllers/replicaset/)
  (thay thế resource cũ
  {{< glossary_tooltip text="ReplicationController" term_id="replication-controller" >}}).
  Deployment phù hợp để quản lý workload ứng dụng stateless trên cluster của bạn,
  trong đó mọi Pod trong Deployment có thể thay thế cho nhau và có thể được thay mới khi cần.
* [StatefulSet](/docs/concepts/workloads/controllers/statefulset/) cho phép bạn
  chạy một hoặc nhiều Pod có liên quan và theo dõi trạng thái theo một cách nào đó. Ví dụ, nếu workload của bạn
  ghi dữ liệu bền vững, bạn có thể chạy một StatefulSet ghép mỗi Pod với một
  [PersistentVolume](/docs/concepts/storage/persistent-volumes/). Mã của bạn, chạy trong các
  Pod của StatefulSet đó, có thể sao chép dữ liệu sang các Pod khác trong cùng StatefulSet
  để tăng khả năng chịu lỗi tổng thể.
* [DaemonSet](/docs/concepts/workloads/controllers/daemonset/) định nghĩa các Pod cung cấp
  các tiện ích cục bộ cho node.
  Mỗi khi bạn thêm vào cluster một node khớp với đặc tả trong DaemonSet,
  control plane sẽ lập lịch một Pod của DaemonSet đó lên node mới.
  Mỗi Pod trong một DaemonSet thực hiện công việc tương tự một system daemon trên một máy chủ
  Unix / POSIX cổ điển. Một DaemonSet có thể là thành phần cốt yếu cho hoạt động của cluster, chẳng hạn
  một plugin chạy [mạng của cluster](/docs/concepts/cluster-administration/networking/#how-to-implement-the-kubernetes-network-model),
  nó có thể giúp bạn quản lý node,
  hoặc cung cấp các hành vi tùy chọn nhằm nâng cao nền tảng container mà bạn đang chạy.
* [Job](/docs/concepts/workloads/controllers/job/) và
  [CronJob](/docs/concepts/workloads/controllers/cron-jobs/) cung cấp các cách khác nhau để
  định nghĩa những tác vụ chạy đến khi hoàn thành rồi dừng.
  Bạn có thể dùng [Job](/docs/concepts/workloads/controllers/job/)  để
  định nghĩa một tác vụ chạy đến khi hoàn thành, chỉ một lần. Bạn có thể dùng
  [CronJob](/docs/concepts/workloads/controllers/cron-jobs/) để chạy
  cùng một Job nhiều lần theo lịch.

Trong hệ sinh thái Kubernetes rộng hơn, bạn có thể tìm thấy các workload resource của bên thứ ba cung cấp
các hành vi bổ sung. Bằng cách dùng
[custom resource definition](/docs/concepts/extend-kubernetes/api-extension/custom-resources/),
bạn có thể thêm một workload resource của bên thứ ba nếu muốn một hành vi cụ thể không thuộc
lõi của Kubernetes. Ví dụ, nếu bạn muốn chạy một nhóm Pod cho ứng dụng của mình nhưng
dừng công việc trừ khi _tất cả_ các Pod đều sẵn sàng (có thể cho một tác vụ phân tán thông lượng cao nào đó),
thì bạn có thể triển khai hoặc cài đặt một extension cung cấp tính năng đó.

## Vị trí đặt workload {#workload-placement}

{{< feature-state feature_gate_name="GenericWorkload" >}}

Trong khi các workload resource chuẩn (như Deployment và Job) quản lý vòng đời của Pod,
bạn có thể có những yêu cầu lập lịch phức tạp, trong đó các nhóm Pod phải được xử lý như một đơn vị duy nhất.

[Workload API](/docs/concepts/workloads/workload-api/) cho phép bạn định nghĩa `PodGroupTemplates` để nhóm các Pod và áp dụng các chính sách lập lịch nâng cao cho chúng, 
chẳng hạn [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
Các controller tạo các đối tượng [PodGroup](/docs/concepts/workloads/podgroup-api/) từ các template này khi chạy, 
và các `Pods` tham chiếu tới `PodGroup` của chúng qua trường
`spec.schedulingGroup`. Điều này đặc biệt hữu ích cho các workload xử lý theo lô (batch) và machine
learning, nơi cần đặt Pod theo kiểu "tất cả hoặc không gì cả".

## {{% heading "whatsnext" %}}

Ngoài việc đọc về từng kiểu API dùng để quản lý workload, bạn có thể đọc cách
thực hiện các tác vụ cụ thể:

* [Chạy một ứng dụng stateless bằng Deployment](/docs/tasks/run-application/run-stateless-application-deployment/)
* Chạy một ứng dụng stateful dưới dạng [một instance duy nhất](/docs/tasks/run-application/run-single-instance-stateful-application/)
  hoặc [một tập bản sao](/docs/tasks/run-application/run-replicated-stateful-application/)
* [Chạy các tác vụ tự động bằng CronJob](/docs/tasks/job/automated-tasks-with-cron-jobs/)

Để tìm hiểu các cơ chế của Kubernetes nhằm tách mã khỏi cấu hình,
hãy xem [Cấu hình](/docs/concepts/configuration/).

Có hai khái niệm hỗ trợ cung cấp kiến thức nền về cách Kubernetes quản lý Pod
cho các ứng dụng:
* [Garbage collection](/docs/concepts/architecture/garbage-collection/) dọn dẹp các đối tượng
  khỏi cluster sau khi _resource sở hữu_ chúng đã bị xóa.
* [Controller _time-to-live after finished_](/docs/concepts/workloads/controllers/ttlafterfinished/)
  xóa các Job khi đã qua một khoảng thời gian xác định kể từ lúc chúng hoàn thành.

Khi ứng dụng của bạn đã chạy, bạn có thể muốn công khai nó ra Internet dưới dạng
[Service](/docs/concepts/services-networking/service/) hoặc, chỉ với ứng dụng web,
dùng [Ingress](/docs/concepts/services-networking/ingress).

