---
title: "Quản lý Workload"
weight: 20
simple_list: true
---

Kubernetes cung cấp một số API tích hợp sẵn để quản lý theo kiểu khai báo (declarative) các
{{< glossary_tooltip text="workload" term_id="workload" >}}
và các thành phần của những workload đó.

Rốt cuộc, các ứng dụng của bạn chạy dưới dạng container bên trong
{{< glossary_tooltip term_id="Pod" text="Pod" >}}; tuy nhiên, quản lý từng Pod riêng lẻ
sẽ tốn rất nhiều công sức. Ví dụ, nếu một Pod bị lỗi, bạn có lẽ muốn
chạy một Pod mới để thay thế. Kubernetes có thể làm việc đó cho bạn.

Bạn dùng Kubernetes API để tạo một
{{< glossary_tooltip text="đối tượng" term_id="object" >}} workload biểu diễn một mức trừu tượng cao hơn
Pod, rồi
{{< glossary_tooltip text="control plane" term_id="control-plane" >}} của Kubernetes sẽ tự động quản lý
các đối tượng Pod thay bạn, dựa trên đặc tả của đối tượng workload mà bạn đã định nghĩa.

Các API tích hợp sẵn để quản lý workload gồm:

[Deployment](/docs/concepts/workloads/controllers/deployment/) (và, gián tiếp, [ReplicaSet](/docs/concepts/workloads/controllers/replicaset/)),
cách phổ biến nhất để chạy một ứng dụng trên cluster của bạn.
Deployment phù hợp để quản lý một workload ứng dụng stateless trên cluster, nơi
mọi Pod trong Deployment đều có thể thay thế cho nhau và có thể được thay thế khi cần.
(Deployment thay thế cho API
{{< glossary_tooltip text="ReplicationController" term_id="replication-controller" >}} cũ).

[StatefulSet](/docs/concepts/workloads/controllers/statefulset/) cho phép bạn
quản lý một hoặc nhiều Pod – đều chạy cùng một mã ứng dụng – trong đó các Pod phụ thuộc
vào việc có một định danh riêng biệt. Điều này khác với Deployment, nơi các Pod
được kỳ vọng là có thể thay thế cho nhau.
Cách dùng phổ biến nhất của StatefulSet là tạo liên kết giữa các Pod của nó và
lưu trữ bền vững của chúng. Ví dụ, bạn có thể chạy một StatefulSet gắn mỗi Pod
với một [PersistentVolume](/docs/concepts/storage/persistent-volumes/). Nếu một Pod
trong StatefulSet bị lỗi, Kubernetes tạo một Pod thay thế được kết nối với
cùng PersistentVolume đó.

[DaemonSet](/docs/concepts/workloads/controllers/daemonset/) định nghĩa các Pod cung cấp
các tiện ích cục bộ cho một {{< glossary_tooltip text="node" term_id="node" >}} cụ thể;
ví dụ, một driver cho phép các container trên node đó truy cập một hệ thống lưu trữ. Bạn dùng DaemonSet
khi driver, hoặc dịch vụ cấp node khác, phải chạy trên node nơi nó hữu ích.
Mỗi Pod trong một DaemonSet đảm nhận vai trò tương tự một system daemon trên một máy chủ
Unix / POSIX cổ điển.
DaemonSet có thể là thành phần cốt lõi cho hoạt động của cluster,
chẳng hạn một plugin cho phép node đó truy cập
[mạng của cluster](/docs/concepts/cluster-administration/networking/#how-to-implement-the-kubernetes-network-model),
nó có thể giúp bạn quản lý node,
hoặc nó có thể cung cấp các tiện ích ít thiết yếu hơn nhằm nâng cao nền tảng container mà bạn đang chạy.
Bạn có thể chạy DaemonSet (và các Pod của nó) trên mọi node trong cluster, hoặc chỉ trên một tập con (ví dụ,
chỉ cài driver GPU accelerator trên những node có cài GPU).

Bạn có thể dùng [Job](/docs/concepts/workloads/controllers/job/) và/hoặc
[CronJob](/docs/concepts/workloads/controllers/cron-jobs/) để
định nghĩa các tác vụ chạy đến khi hoàn thành rồi dừng. Một Job biểu diễn một tác vụ chạy một lần,
trong khi mỗi CronJob lặp lại theo một lịch.

Các chủ đề khác trong mục này:
<!-- relies on simple_list: true in the front matter -->
