---
title: Disruption
content_type: concept
weight: 70
---

<!-- overview -->
Hướng dẫn này dành cho chủ sở hữu ứng dụng muốn xây dựng các ứng dụng
có tính sẵn sàng cao, và do đó cần hiểu
những loại disruption nào có thể xảy ra với Pod.

Nó cũng dành cho quản trị viên cluster muốn thực hiện các thao tác
tự động trên cluster, như nâng cấp và autoscaling cluster.

<!-- body -->

## Voluntary và involuntary disruption {#voluntary-and-involuntary-disruptions}

Pod không biến mất cho đến khi ai đó (một người hoặc một controller) hủy chúng, hoặc
có một lỗi phần cứng hay phần mềm hệ thống không thể tránh khỏi.

Chúng tôi gọi những trường hợp không thể tránh khỏi này là *involuntary disruption* đối với
một ứng dụng. Ví dụ gồm:

- lỗi phần cứng của máy vật lý chứa node
- quản trị viên cluster xóa nhầm VM (instance)
- sự cố của nhà cung cấp đám mây hoặc hypervisor khiến VM biến mất
- kernel panic
- node biến mất khỏi cluster do phân vùng mạng của cluster
- Pod bị evict do node [hết tài nguyên](/docs/concepts/scheduling-eviction/node-pressure-eviction/).

Ngoại trừ tình trạng hết tài nguyên, tất cả các tình huống này
hẳn đã quen thuộc với hầu hết người dùng; chúng không dành riêng
cho Kubernetes.

Chúng tôi gọi các trường hợp còn lại là *voluntary disruption*. Chúng bao gồm cả
các hành động do chủ sở hữu ứng dụng khởi tạo lẫn những hành động do Quản trị viên
Cluster khởi tạo. Các hành động điển hình của chủ sở hữu ứng dụng gồm:

- xóa Deployment hoặc controller khác quản lý Pod
- cập nhật pod template của Deployment gây ra khởi động lại
- xóa trực tiếp một Pod (ví dụ do nhầm lẫn)

Các hành động của quản trị viên cluster gồm:

- [Drain một node](/docs/tasks/administer-cluster/safely-drain-node/) để sửa chữa hoặc nâng cấp.
- Drain một node khỏi cluster để thu nhỏ cluster (tìm hiểu về
[Node Autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)).
- Gỡ một Pod khỏi node để nhường chỗ cho thứ khác trên node đó.

Các hành động này có thể do quản trị viên cluster trực tiếp thực hiện, hoặc do hệ thống tự động
do quản trị viên cluster vận hành, hoặc do nhà cung cấp dịch vụ lưu trữ cluster của bạn thực hiện.

Hãy hỏi quản trị viên cluster hoặc tham khảo tài liệu của nhà cung cấp đám mây hay bản phân phối
để xác định xem cluster của bạn có bật nguồn voluntary disruption nào không.
Nếu không có nguồn nào được bật, bạn có thể bỏ qua việc tạo Pod Disruption Budget.

{{< caution title="Thận trọng" >}}
Không phải mọi voluntary disruption đều bị ràng buộc bởi Pod Disruption Budget. Ví dụ,
việc xóa Deployment hoặc Pod sẽ bỏ qua Pod Disruption Budget.
{{< /caution >}}

## Đối phó với disruption

Dưới đây là một số cách giảm thiểu involuntary disruption:

- Đảm bảo Pod của bạn [yêu cầu các tài nguyên](/docs/tasks/configure-pod-container/assign-memory-resource) mà nó cần.
- Nhân bản ứng dụng nếu bạn cần tính sẵn sàng cao hơn. (Tìm hiểu về chạy các ứng dụng
  [stateless](/docs/tasks/run-application/run-stateless-application-deployment/)
  và [stateful](/docs/tasks/run-application/run-replicated-stateful-application/) có nhân bản.)
- Để có tính sẵn sàng cao hơn nữa khi chạy các ứng dụng có nhân bản,
  hãy rải ứng dụng ra nhiều rack (dùng
  [anti-affinity](/docs/concepts/scheduling-eviction/assign-pod-node/#affinity-and-anti-affinity))
  hoặc nhiều zone (nếu dùng
  [cluster nhiều zone](/docs/setup/multiple-zones).)

Tần suất của voluntary disruption khác nhau. Trên một cluster Kubernetes cơ bản, không có
voluntary disruption tự động nào (chỉ có những disruption do người dùng kích hoạt). Tuy nhiên, quản trị viên cluster hoặc nhà cung cấp dịch vụ lưu trữ
có thể chạy một số dịch vụ bổ sung gây ra voluntary disruption. Ví dụ,
việc rollout các bản cập nhật phần mềm cho node có thể gây ra voluntary disruption. Ngoài ra, một số triển khai
autoscaling cluster (node) có thể gây ra voluntary disruption để chống phân mảnh và gom gọn các node.
Quản trị viên cluster hoặc nhà cung cấp dịch vụ lưu trữ của bạn nên có tài liệu nêu rõ mức voluntary
disruption nào, nếu có, cần dự kiến. Một số tùy chọn cấu hình, chẳng hạn
[dùng PriorityClass](/docs/concepts/scheduling-eviction/pod-priority-preemption/)
trong pod spec của bạn, cũng có thể gây ra voluntary (và involuntary) disruption.


## Pod disruption budget

{{< feature-state for_k8s_version="v1.21" state="stable" >}}

Kubernetes cung cấp các tính năng giúp bạn chạy các ứng dụng có tính sẵn sàng cao ngay cả khi
bạn đưa vào các voluntary disruption thường xuyên.

Là chủ sở hữu ứng dụng, bạn có thể tạo một PodDisruptionBudget (PDB) cho mỗi ứng dụng.
PDB giới hạn số lượng Pod của một ứng dụng có nhân bản bị ngừng hoạt động đồng thời do
voluntary disruption. Ví dụ, một ứng dụng dựa trên quorum
muốn đảm bảo số bản sao đang chạy không bao giờ bị kéo xuống dưới
số lượng cần thiết cho quorum. Một web front end có thể muốn
đảm bảo số bản sao đang phục vụ tải không bao giờ giảm xuống dưới một
tỷ lệ phần trăm nhất định của tổng số.

Các nhà quản lý cluster và nhà cung cấp dịch vụ lưu trữ nên dùng các công cụ
tôn trọng PodDisruptionBudget bằng cách gọi [Eviction API](/docs/tasks/administer-cluster/safely-drain-node/#eviction-api)
thay vì xóa trực tiếp Pod hoặc Deployment.

Ví dụ, lệnh con `kubectl drain` cho phép bạn đánh dấu một node là sắp ngừng
phục vụ. Khi bạn chạy `kubectl drain`, công cụ này cố gắng evict tất cả Pod trên
Node mà bạn sắp cho ngừng phục vụ. Yêu cầu evict mà `kubectl` gửi thay bạn
có thể tạm thời bị từ chối, nên công cụ định kỳ thử lại tất cả các yêu cầu thất bại
cho đến khi tất cả Pod trên node đích đã kết thúc, hoặc cho đến khi đạt thời gian chờ có thể cấu hình.

PDB chỉ định số bản sao mà một ứng dụng có thể chịu đựng được, so với số lượng
mà nó dự định có. Ví dụ, một Deployment có `.spec.replicas: 5` được
cho là có 5 Pod tại bất kỳ thời điểm nào. Nếu PDB của nó cho phép chỉ còn 4 Pod cùng lúc,
thì Eviction API sẽ cho phép voluntary disruption một Pod (nhưng không phải hai Pod) tại một thời điểm.

Nhóm Pod cấu thành ứng dụng được chỉ định bằng label selector, giống
với selector mà controller của ứng dụng (Deployment, StatefulSet, v.v.) sử dụng.

{{< caution title="Thận trọng" >}}
Đừng cấu hình PodDisruptionBudget sao cho cùng một Pod khớp với nhiều hơn một PDB.
Eviction API từ chối việc evict một Pod được nhiều PDB bao phủ. Các selector chồng lấn
không được hỗ trợ cho việc bảo vệ liên tục; xem
[Workload tùy ý và selector tùy ý](/docs/tasks/run-application/configure-pdb/#arbitrary-controllers-and-selectors)
để biết về sự chồng lấn tạm thời được dùng khi di chuyển giữa các PDB.
{{< /caution >}}

Số Pod "dự định" được tính từ `.spec.replicas` của tài nguyên workload
đang quản lý các Pod đó. Control plane phát hiện tài nguyên workload sở hữu bằng cách
kiểm tra `.metadata.ownerReferences` của Pod.

[Involuntary disruption](#voluntary-and-involuntary-disruptions) không thể bị PDB ngăn chặn; tuy nhiên chúng
vẫn được tính vào ngân sách.

Các Pod bị xóa hoặc không khả dụng do rolling upgrade của ứng dụng vẫn được tính
vào disruption budget, nhưng các tài nguyên workload (như Deployment và StatefulSet)
không bị PDB giới hạn khi thực hiện rolling upgrade. Thay vào đó, việc xử lý lỗi
trong quá trình cập nhật ứng dụng được cấu hình trong spec của tài nguyên workload cụ thể.

Nên đặt `AlwaysAllow` [Unhealthy Pod Eviction Policy](/docs/tasks/run-application/configure-pdb/#unhealthy-pod-eviction-policy)
cho các PodDisruptionBudget của bạn để hỗ trợ việc evict các ứng dụng hoạt động bất thường trong lúc drain node.
Hành vi mặc định là chờ các Pod của ứng dụng trở nên [khỏe mạnh](/docs/tasks/run-application/configure-pdb/#healthiness-of-a-pod)
trước khi việc drain có thể tiếp tục.

Khi một Pod bị evict bằng eviction API, nó được
[kết thúc](/docs/concepts/workloads/pods/pod-termination/) một cách êm (graceful), tuân theo
thiết lập `terminationGracePeriodSeconds` trong [PodSpec](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#podspec-v1-core) của nó.

## Ví dụ về PodDisruptionBudget {#pdb-example}

Hãy xét một cluster có 3 node, từ `node-1` đến `node-3`.
Cluster đang chạy nhiều ứng dụng. Một trong số đó ban đầu có 3 bản sao, gọi là
`pod-a`, `pod-b` và `pod-c`. Một Pod khác, không liên quan và không có PDB, gọi là `pod-x`, cũng được hiển thị.
Ban đầu, các Pod được bố trí như sau:

|       node-1         |       node-2        |       node-3       |
|:--------------------:|:-------------------:|:------------------:|
| pod-a  *available*   | pod-b *available*   | pod-c *available*  |
| pod-x  *available*   |                     |                    |

Cả 3 Pod đều thuộc một Deployment, và chúng cùng có một PDB yêu cầu
phải có ít nhất 2 trong 3 Pod khả dụng mọi lúc.

Ví dụ, giả sử quản trị viên cluster muốn khởi động lại sang phiên bản kernel mới để sửa một lỗi trong kernel.
Quản trị viên cluster trước tiên thử drain `node-1` bằng lệnh `kubectl drain`.
Công cụ đó cố gắng evict `pod-a` và `pod-x`. Việc này thành công ngay lập tức.
Cả hai Pod chuyển sang trạng thái `terminating` cùng lúc.
Điều này đưa cluster vào trạng thái sau:

|   node-1 *draining*  |       node-2        |       node-3       |
|:--------------------:|:-------------------:|:------------------:|
| pod-a  *terminating* | pod-b *available*   | pod-c *available*  |
| pod-x  *terminating* |                     |                    |

Deployment nhận thấy một trong các Pod đang terminating, nên nó tạo một Pod thay thế
tên là `pod-d`. Vì `node-1` đã bị cordon, nó được đặt lên một node khác. Một thứ gì đó
cũng đã tạo `pod-y` để thay thế `pod-x`.

(Lưu ý: với StatefulSet, `pod-a`, vốn sẽ có tên dạng `pod-0`, cần
kết thúc hoàn toàn trước khi Pod thay thế của nó, cũng tên là `pod-0` nhưng có
UID khác, có thể được tạo. Ngoài ra, ví dụ này cũng áp dụng cho StatefulSet.)

Bây giờ cluster ở trạng thái sau:

|   node-1 *draining*  |       node-2        |       node-3       |
|:--------------------:|:-------------------:|:------------------:|
| pod-a  *terminating* | pod-b *available*   | pod-c *available*  |
| pod-x  *terminating* | pod-d *starting*    | pod-y              |

Đến một lúc nào đó, các Pod kết thúc, và cluster trông như sau:

|    node-1 *drained*  |       node-2        |       node-3       |
|:--------------------:|:-------------------:|:------------------:|
|                      | pod-b *available*   | pod-c *available*  |
|                      | pod-d *starting*    | pod-y              |

Lúc này, nếu một quản trị viên cluster thiếu kiên nhẫn thử drain `node-2` hoặc
`node-3`, lệnh drain sẽ bị chặn, vì chỉ có 2 Pod khả dụng
cho Deployment, và PDB của nó yêu cầu ít nhất 2. Sau một thời gian, `pod-d` trở nên khả dụng.

Trạng thái cluster bây giờ trông như sau:

|    node-1 *drained*  |       node-2        |       node-3       |
|:--------------------:|:-------------------:|:------------------:|
|                      | pod-b *available*   | pod-c *available*  |
|                      | pod-d *available*   | pod-y              |

Bây giờ, quản trị viên cluster thử drain `node-2`.
Lệnh drain sẽ cố evict hai Pod theo một thứ tự nào đó, giả sử
`pod-b` trước rồi đến `pod-d`. Nó sẽ evict `pod-b` thành công.
Nhưng khi cố evict `pod-d`, yêu cầu sẽ bị từ chối vì như vậy chỉ còn lại
một Pod khả dụng cho Deployment.

Deployment tạo một Pod thay thế cho `pod-b` tên là `pod-e`.
Vì không đủ tài nguyên trong cluster để lập lịch
`pod-e`, việc drain sẽ lại bị chặn. Cluster có thể kết thúc ở
trạng thái sau:

|    node-1 *drained*  |       node-2        |       node-3       | *no node*          |
|:--------------------:|:-------------------:|:------------------:|:------------------:|
|                      | pod-b *terminating* | pod-c *available*  | pod-e *pending*    |
|                      | pod-d *available*   | pod-y              |                    |

Lúc này, quản trị viên cluster cần
thêm một node trở lại cluster để tiếp tục nâng cấp.

Bạn có thể thấy Kubernetes thay đổi tốc độ mà disruption
có thể xảy ra như thế nào, tùy theo:

- ứng dụng cần bao nhiêu bản sao
- mất bao lâu để tắt êm một instance
- mất bao lâu để một instance mới khởi động
- loại controller
- dung lượng tài nguyên của cluster

## Pod disruption condition {#pod-disruption-conditions}

{{< feature-state feature_gate_name="PodDisruptionConditions" >}}

Một [condition](/docs/concepts/workloads/pods/pod-lifecycle/#pod-conditions) `DisruptionTarget` riêng của Pod
được thêm vào để cho biết
Pod sắp bị xóa do một {{<glossary_tooltip term_id="disruption" text="disruption">}}.
Trường `reason` của condition còn
cho biết một trong các lý do sau khiến Pod bị kết thúc:

`PreemptionByScheduler`
: Pod sắp bị scheduler {{<glossary_tooltip term_id="preemption" text="preempt">}} để nhường chỗ cho một Pod mới có độ ưu tiên cao hơn. Để biết thêm thông tin, xem [Pod priority preemption](/docs/concepts/scheduling-eviction/pod-priority-preemption/).

`DeletionByTaintManager`
: Pod sắp bị Taint Manager (một phần của node lifecycle controller trong `kube-controller-manager`) xóa do một taint `NoExecute` mà Pod không có toleration; xem các eviction dựa trên {{<glossary_tooltip term_id="taint" text="taint">}}.

`EvictionByEvictionAPI`
: Pod đã được đánh dấu để {{<glossary_tooltip term_id="api-eviction" text="evict bằng Kubernetes API">}} .

`DeletionByPodGC`
: Pod, đang được ràng buộc với một Node không còn tồn tại, sắp bị xóa bởi [Pod garbage collection](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection).

`TerminationByKubelet`
: Pod đã bị kubelet kết thúc, do {{<glossary_tooltip term_id="node-pressure-eviction" text="node pressure eviction">}},
  [graceful node shutdown](/docs/concepts/cluster-administration/node-shutdown/#graceful-node-shutdown),
  hoặc preemption cho [Pod quan trọng của hệ thống](/docs/tasks/administer-cluster/guaranteed-scheduling-critical-addon-pods/).

Trong tất cả các tình huống disruption khác, như eviction do vượt quá
[giới hạn của container trong Pod](/docs/concepts/configuration/manage-resources-containers/),
Pod không nhận condition `DisruptionTarget` vì disruption đó
có thể do chính Pod gây ra và sẽ tái diễn khi thử lại.

{{< note title="Lưu ý" >}}
Một Pod disruption có thể bị gián đoạn. Control plane có thể thử lại để
tiếp tục disruption cùng Pod đó, nhưng điều này không được đảm bảo. Do đó,
condition `DisruptionTarget` có thể được thêm vào một Pod, nhưng Pod đó sau đó có thể không thực sự
bị xóa. Trong tình huống như vậy, sau một thời gian,
Pod disruption condition sẽ bị xóa.
{{< /note >}}

Cùng với việc dọn dẹp các Pod, Pod garbage collector (PodGC) cũng sẽ đánh dấu chúng là failed nếu chúng đang ở pha chưa kết thúc
(xem thêm [Pod garbage collection](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection)).

Khi dùng Job (hoặc CronJob), bạn có thể muốn dùng các Pod disruption condition này như một phần của
[Pod failure policy](/docs/concepts/workloads/controllers/job#pod-failure-policy) của Job.

## Tách biệt vai trò Chủ sở hữu Cluster và Chủ sở hữu Ứng dụng

Thường thì sẽ hữu ích khi xem Cluster Manager
và Application Owner là các vai trò riêng biệt, có hiểu biết hạn chế
về nhau. Sự tách biệt trách nhiệm này
có thể hợp lý trong các tình huống sau:

- khi có nhiều nhóm ứng dụng dùng chung một cluster Kubernetes, và
  có sự chuyên môn hóa vai trò một cách tự nhiên
- khi dùng các công cụ hoặc dịch vụ của bên thứ ba để tự động hóa việc quản lý cluster

Pod Disruption Budget hỗ trợ sự tách biệt vai trò này bằng cách cung cấp một
giao diện giữa các vai trò.

Nếu tổ chức của bạn không có sự tách biệt trách nhiệm như vậy,
bạn có thể không cần dùng Pod Disruption Budget.

## Cách thực hiện các hành động gây gián đoạn trên Cluster

Nếu bạn là Quản trị viên Cluster, và cần thực hiện một hành động gây gián đoạn trên tất cả
các node trong cluster, chẳng hạn nâng cấp node hoặc phần mềm hệ thống, dưới đây là một số lựa chọn:

- Chấp nhận downtime trong lúc nâng cấp.
- Failover sang một cluster bản sao hoàn chỉnh khác.
   -  Không có downtime, nhưng có thể tốn kém cả cho các node nhân đôi
     lẫn công sức của con người để điều phối việc chuyển đổi.
- Viết các ứng dụng chịu được disruption và dùng PDB.
   - Không có downtime.
   - Trùng lặp tài nguyên ở mức tối thiểu.
   - Cho phép tự động hóa nhiều hơn việc quản trị cluster.
   - Viết ứng dụng chịu được disruption là việc khó, nhưng công sức để chịu được voluntary
     disruption phần lớn trùng với công sức để hỗ trợ autoscaling và chịu được
     involuntary disruption.




## {{% heading "whatsnext" %}}


* Làm theo các bước để bảo vệ ứng dụng của bạn bằng cách [cấu hình Pod Disruption Budget](/docs/tasks/run-application/configure-pdb/).

* Tìm hiểu thêm về [drain node](/docs/tasks/administer-cluster/safely-drain-node/)

* Tìm hiểu về [cập nhật Deployment](/docs/concepts/workloads/controllers/deployment/#updating-a-deployment)
  bao gồm các bước để duy trì tính sẵn sàng của nó trong quá trình rollout.
