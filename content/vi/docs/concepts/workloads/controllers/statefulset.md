---
title: StatefulSet
api_metadata:
- apiVersion: "apps/v1"
  kind: "StatefulSet"
content_type: concept
description: >-
  StatefulSet chạy một nhóm Pod và duy trì một định danh cố định (sticky identity) cho từng Pod đó. Điều này hữu ích để quản lý
  các ứng dụng cần lưu trữ bền vững hoặc một định danh mạng ổn định, duy nhất.
weight: 30
hide_summary: true # Listed separately in section index
---

<!-- overview -->

StatefulSet là đối tượng API workload dùng để quản lý các ứng dụng có trạng thái (stateful).

{{< glossary_definition term_id="statefulset" length="all" >}}

<!-- body -->

## Sử dụng StatefulSet {#using-statefulsets}

StatefulSet hữu ích cho các ứng dụng cần một hoặc nhiều điều sau:

* Định danh mạng ổn định, duy nhất.
* Lưu trữ ổn định, bền vững.
* Triển khai và scale có thứ tự, êm ái (graceful).
* Rolling update tự động, có thứ tự.

Ở trên, "ổn định" đồng nghĩa với việc được giữ nguyên qua các lần lập lịch (hoặc lập lịch lại) Pod.
Nếu ứng dụng của bạn không cần định danh ổn định hay việc triển khai, xóa hoặc scale có thứ tự,
bạn nên triển khai ứng dụng bằng một đối tượng workload cung cấp một tập các bản sao không trạng thái (stateless).
[Deployment](/docs/concepts/workloads/controllers/deployment/) hoặc
[ReplicaSet](/docs/concepts/workloads/controllers/replicaset/) có thể phù hợp hơn với nhu cầu stateless của bạn.

## Hạn chế {#limitations}

* Phần lưu trữ cho một Pod phải được cấp phát bởi
  [PersistentVolume Provisioner](/docs/concepts/storage/dynamic-provisioning/)
  dựa trên _storage class_ được yêu cầu, hoặc được quản trị viên cấp phát sẵn.
* Xóa và/hoặc scale giảm một StatefulSet sẽ _không_ xóa các volume gắn với
  StatefulSet. Điều này nhằm đảm bảo an toàn dữ liệu, vốn thường có giá trị hơn việc
  tự động xóa sạch mọi resource liên quan đến StatefulSet.
* Hiện tại StatefulSet yêu cầu một [Headless Service](/docs/concepts/services-networking/service/#headless-services)
  chịu trách nhiệm về định danh mạng của các Pod. Bạn có trách nhiệm tạo
  Service này.
* StatefulSet không đảm bảo gì về việc kết thúc các Pod khi StatefulSet bị
  xóa. Để các Pod trong StatefulSet kết thúc có thứ tự và êm ái, bạn
  có thể scale StatefulSet xuống 0 trước khi xóa.
* Khi dùng [Rolling Update](#rolling-updates) với
  [chính sách quản lý Pod](#pod-management-policies) mặc định (`OrderedReady`),
  có thể rơi vào trạng thái hỏng cần
  [can thiệp thủ công để sửa](#forced-rollback).

## Các thành phần {#components}

Ví dụ dưới đây minh họa các thành phần của một StatefulSet.

{{% code_sample file="controllers/statefulset.yaml" %}}

{{< note >}}
Để đơn giản, ví dụ này dùng chế độ truy cập `ReadWriteOnce`. Với môi trường
production, dự án Kubernetes khuyến nghị dùng chế độ truy cập `ReadWriteOncePod`
thay thế.
{{< /note >}}

Trong ví dụ trên:

* Một Headless Service, tên là `nginx`, được dùng để kiểm soát miền mạng (network domain).
* StatefulSet tên `web` có Spec cho biết 3 bản sao của container nginx sẽ được khởi chạy trong các Pod riêng biệt.
* `volumeClaimTemplates` sẽ cung cấp lưu trữ ổn định bằng các
  [PersistentVolume](/docs/concepts/storage/persistent-volumes/) được cấp phát bởi một
  PersistentVolume Provisioner.

Tên của một đối tượng StatefulSet phải là một
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names) hợp lệ.

### Pod selector {#pod-selector}

Bạn phải đặt trường `.spec.selector` của StatefulSet khớp với các label trong
`.spec.template.metadata.labels`. Nếu không chỉ định selector khớp cho Pod, việc tạo StatefulSet sẽ
gặp lỗi xác thực (validation).

### Volume Claim Template {#volume-claim-templates}

Bạn có thể đặt trường `.spec.volumeClaimTemplates` để tạo một
[PersistentVolumeClaim](/docs/concepts/storage/persistent-volumes/#persistentvolumeclaims).
Điều này sẽ cung cấp lưu trữ ổn định cho StatefulSet nếu một trong hai điều kiện sau đúng:

* StorageClass được chỉ định cho volume claim được thiết lập để dùng [dynamic
  provisioning](/docs/concepts/storage/dynamic-provisioning/).
* cluster đã có sẵn một PersistentVolume với StorageClass đúng
  và đủ dung lượng lưu trữ khả dụng.

### Số giây sẵn sàng tối thiểu {#minimum-ready-seconds}

{{< feature-state for_k8s_version="v1.25" state="stable" >}}

`.spec.minReadySeconds` là một trường tùy chọn chỉ định số giây tối thiểu mà một Pod mới
được tạo phải chạy và sẵn sàng (ready) mà không có container nào bị crash, thì mới được coi là khả dụng (available).
Trường này dùng để kiểm tra tiến độ của một rollout khi dùng chiến lược [Rolling Update](#rolling-updates).
Mặc định trường này là 0 (Pod được coi là khả dụng ngay khi nó ready). Để tìm hiểu thêm về lúc nào
một Pod được coi là ready, xem [Container Probes](/docs/concepts/workloads/pods/pod-lifecycle/#container-probes).

## Định danh của Pod {#pod-identity}

Các Pod của StatefulSet có một định danh duy nhất gồm số thứ tự (ordinal), một
định danh mạng ổn định và lưu trữ ổn định. Định danh này gắn liền với Pod,
bất kể Pod được lập lịch (hoặc lập lịch lại) lên node nào.

### Chỉ số thứ tự {#ordinal-index}

Với một StatefulSet có N [bản sao](#replicas), mỗi Pod trong StatefulSet
sẽ được gán một số thứ tự nguyên, duy nhất trong cả Set. Mặc định,
các Pod được gán số thứ tự từ 0 đến N-1. controller của StatefulSet
cũng sẽ thêm một label cho Pod với chỉ số này: `apps.kubernetes.io/pod-index`.

### Số thứ tự bắt đầu {#start-ordinal}

{{< feature-state feature_gate_name="StatefulSetStartOrdinal" >}}

`.spec.ordinals` là một trường tùy chọn cho phép bạn cấu hình các số thứ tự nguyên
gán cho từng Pod. Mặc định là nil. Trong trường này, bạn có thể
cấu hình các tùy chọn sau:

* `.spec.ordinals.start`: Nếu trường `.spec.ordinals.start` được đặt, các Pod sẽ
  được gán số thứ tự từ `.spec.ordinals.start` đến
  `.spec.ordinals.start + .spec.replicas - 1`.

### Định danh mạng ổn định {#stable-network-id}

Mỗi Pod trong StatefulSet lấy hostname từ tên của StatefulSet
và số thứ tự của Pod. Mẫu của hostname được tạo
là `$(statefulset name)-$(ordinal)`. Ví dụ trên sẽ tạo ba Pod
tên `web-0,web-1,web-2`.
Một StatefulSet có thể dùng một [Headless Service](/docs/concepts/services-networking/service/#headless-services)
để kiểm soát miền của các Pod. Miền do Service này quản lý có dạng:
`$(service name).$(namespace).svc.cluster.local`, trong đó "cluster.local" là
miền của cluster.
Khi mỗi Pod được tạo, nó nhận một DNS subdomain tương ứng, có dạng:
`$(podname).$(governing service domain)`, trong đó governing service được xác định
bởi trường `serviceName` trên StatefulSet.

Tùy cách cấu hình DNS trong cluster, bạn có thể không tra cứu được ngay
tên DNS của một Pod vừa mới chạy. Hành vi này có thể xảy ra khi các client khác trong
cluster đã gửi truy vấn cho hostname của Pod trước khi nó được tạo.
Negative caching (vốn bình thường trong DNS) nghĩa là kết quả của các lần tra cứu thất bại trước đó
được ghi nhớ và dùng lại, ngay cả sau khi Pod đã chạy, trong ít nhất vài giây.

Nếu bạn cần phát hiện các Pod ngay sau khi chúng được tạo, bạn có một vài lựa chọn:

* Truy vấn trực tiếp Kubernetes API (ví dụ, dùng watch) thay vì dựa vào tra cứu DNS.
* Giảm thời gian caching trong nhà cung cấp DNS của Kubernetes (thường nghĩa là sửa
  config map của CoreDNS, hiện đang cache 30 giây).

Như đã đề cập ở mục [hạn chế](#limitations), bạn có trách nhiệm
tạo [Headless Service](/docs/concepts/services-networking/service/#headless-services)
chịu trách nhiệm về định danh mạng của các Pod.

Dưới đây là một số ví dụ về lựa chọn Cluster Domain, tên Service,
tên StatefulSet, và cách chúng ảnh hưởng đến tên DNS của các Pod trong StatefulSet.

| Cluster Domain | Service (ns/tên) | StatefulSet (ns/tên) | StatefulSet Domain              | Pod DNS                                      | Pod Hostname |
| -------------- | ----------------- | --------------------- | ------------------------------- | -------------------------------------------- | ------------ |
| cluster.local  | default/nginx     | default/web           | nginx.default.svc.cluster.local | web-{0..N-1}.nginx.default.svc.cluster.local | web-{0..N-1} |
| cluster.local  | foo/nginx         | foo/web               | nginx.foo.svc.cluster.local     | web-{0..N-1}.nginx.foo.svc.cluster.local     | web-{0..N-1} |
| kube.local     | foo/nginx         | foo/web               | nginx.foo.svc.kube.local        | web-{0..N-1}.nginx.foo.svc.kube.local        | web-{0..N-1} |

{{< note >}}
Cluster Domain sẽ được đặt là `cluster.local` trừ khi
[được cấu hình khác](/docs/concepts/services-networking/dns-pod-service/).
{{< /note >}}

### Lưu trữ ổn định {#stable-storage}

Với mỗi mục VolumeClaimTemplate được định nghĩa trong StatefulSet, mỗi Pod nhận một
PersistentVolumeClaim. Trong ví dụ nginx ở trên, mỗi Pod nhận một PersistentVolume
với StorageClass là `my-storage-class` và 1 GiB dung lượng được cấp phát. Nếu không chỉ định
StorageClass, StorageClass mặc định sẽ được dùng. Khi một Pod được lập lịch (hoặc lập lịch lại)
lên một node, các `volumeMounts` của nó sẽ mount các PersistentVolume gắn với
PersistentVolume Claim của Pod. Lưu ý rằng các PersistentVolume gắn với
PersistentVolume Claim của các Pod không bị xóa khi các Pod, hoặc StatefulSet bị xóa.
Việc này phải được thực hiện thủ công.

### Label tên Pod {#pod-name-label}

Khi {{<glossary_tooltip text="controller" term_id="controller">}} của StatefulSet tạo một Pod,
nó thêm một label, `statefulset.kubernetes.io/pod-name`, có giá trị là tên của
Pod. Label này cho phép bạn gắn một Service vào một Pod cụ thể trong
StatefulSet.

### Label chỉ số Pod {#pod-index-label}

{{< feature-state feature_gate_name="PodIndexLabel" >}}

Khi {{<glossary_tooltip text="controller" term_id="controller">}} của StatefulSet tạo một Pod,
Pod mới được gắn label `apps.kubernetes.io/pod-index`. Giá trị của label này là chỉ số thứ tự của
Pod. Label này cho phép bạn định tuyến lưu lượng tới một chỉ số Pod cụ thể, lọc log/metric
theo label chỉ số Pod, và nhiều việc khác. Lưu ý feature gate `PodIndexLabel` được bật và khóa theo mặc định cho
tính năng này; để tắt nó, người dùng phải dùng emulated version của server là v1.31.

## Đảm bảo khi triển khai và scale {#deployment-and-scaling-guarantees}

* Với một StatefulSet có N bản sao, khi các Pod được triển khai, chúng được tạo tuần tự, theo thứ tự từ {0..N-1}.
* Khi các Pod bị xóa, chúng được kết thúc theo thứ tự ngược lại, từ {N-1..0}.
* Trước khi áp dụng một thao tác scale lên một Pod, tất cả các Pod đứng trước nó phải ở trạng thái Running và Ready. Nếu [`.spec.minReadySeconds`](#minimum-ready-seconds) được đặt, các Pod đứng trước phải khả dụng (Ready trong ít nhất `minReadySeconds`).
* Trước khi một Pod bị kết thúc, tất cả các Pod đứng sau nó phải đã tắt hoàn toàn.

StatefulSet không nên chỉ định `pod.Spec.TerminationGracePeriodSeconds` bằng 0. Cách làm này
không an toàn và rất không khuyến khích. Để biết thêm giải thích, vui lòng tham khảo
[buộc xóa các Pod của StatefulSet](/docs/tasks/run-application/force-delete-stateful-set-pod/).

Khi ví dụ nginx ở trên được tạo, ba Pod sẽ được triển khai theo thứ tự
web-0, web-1, web-2. web-1 sẽ không được triển khai trước khi web-0
[Running và Ready](/docs/concepts/workloads/pods/pod-lifecycle/), và web-2 sẽ không được triển khai cho đến khi
web-1 Running và Ready. Nếu web-0 bị lỗi, sau khi web-1 đã Running và Ready, nhưng trước khi
web-2 được khởi chạy, web-2 sẽ không được khởi chạy cho đến khi web-0 được khởi chạy lại thành công và
trở thành Running và Ready.

Nếu người dùng scale ví dụ đã triển khai bằng cách patch StatefulSet sao cho
`replicas=1`, web-2 sẽ bị kết thúc trước. web-1 sẽ không bị kết thúc cho đến khi web-2
tắt hoàn toàn và bị xóa. Nếu web-0 bị lỗi sau khi web-2 đã bị kết thúc và
tắt hoàn toàn, nhưng trước khi web-1 bị kết thúc, web-1 sẽ không bị kết thúc
cho đến khi web-0 Running và Ready.

### Chính sách quản lý Pod {#pod-management-policies}

StatefulSet cho phép bạn nới lỏng các đảm bảo về thứ tự trong khi
vẫn giữ các đảm bảo về tính duy nhất và định danh, thông qua trường `.spec.podManagementPolicy`.

#### Quản lý Pod kiểu OrderedReady {#orderedready-pod-management}

Quản lý Pod kiểu `OrderedReady` là mặc định cho StatefulSet. Nó triển khai hành vi
được mô tả ở mục [Đảm bảo khi triển khai và scale](#deployment-and-scaling-guarantees).

#### Quản lý Pod kiểu Parallel {#parallel-pod-management}

Quản lý Pod kiểu `Parallel` yêu cầu controller của StatefulSet khởi chạy hoặc
kết thúc tất cả các Pod song song, và không chờ các Pod trở thành Running
và Ready hoặc kết thúc hoàn toàn trước khi khởi chạy hoặc kết thúc một
Pod khác.

Với các thao tác scale, điều này nghĩa là tất cả các Pod được tạo hoặc kết thúc đồng thời.

Với rolling update khi [`.spec.updateStrategy.rollingUpdate.maxUnavailable`](#maximum-unavailable-pods)
lớn hơn 1, controller của StatefulSet kết thúc và tạo tối đa `maxUnavailable` Pod
đồng thời (còn gọi là "bursting"). Điều này có thể tăng tốc cập nhật nhưng có thể khiến các Pod ready không theo thứ tự, và có thể không phù hợp với các ứng dụng đòi hỏi thứ tự nghiêm ngặt.

## Chiến lược cập nhật {#update-strategies}

Trường `.spec.updateStrategy` của StatefulSet cho phép bạn cấu hình
và tắt các rolling update tự động cho container, label, yêu cầu/giới hạn tài nguyên và
annotation của các Pod trong StatefulSet. Có ba giá trị khả dĩ:

`OnDelete`
: Khi `.spec.updateStrategy.type` của StatefulSet được đặt là `OnDelete`,
  controller của StatefulSet sẽ không tự động cập nhật các Pod trong
  StatefulSet. Người dùng phải xóa Pod thủ công để controller
  tạo các Pod mới phản ánh những thay đổi đã thực hiện đối với `.spec.template` của StatefulSet.

`RollingUpdate`
: Chiến lược cập nhật `RollingUpdate` triển khai các rolling update tự động cho các Pod trong
  StatefulSet. Đây là chiến lược cập nhật mặc định.

`Recreate`
: {{< feature-state feature_gate_name="StatefulSetRecreateStrategy" >}}
  Chiến lược cập nhật `Recreate` xóa tất cả các Pod của StatefulSet trước khi tạo các Pod
  mới phản ánh những thay đổi đã thực hiện đối với `.spec.template` của StatefulSet. Để dùng
  chiến lược này cần bật
  [feature gate](/docs/reference/command-line-tools-reference/feature-gates/#StatefulSetRecreateStrategy) `StatefulSetRecreateStrategy`.
  Xem [Recreate](#recreate) để biết chi tiết.

## Rolling Update {#rolling-updates}

Khi `.spec.updateStrategy.type` của StatefulSet được đặt là `RollingUpdate`,
controller của StatefulSet sẽ xóa và tạo lại từng Pod trong StatefulSet. Nó tiến hành
theo cùng thứ tự với việc kết thúc Pod (từ số thứ tự lớn nhất đến nhỏ nhất), cập nhật
từng Pod một.

control plane của Kubernetes chờ cho đến khi một Pod đã cập nhật ở trạng thái Running và Ready trước khi
cập nhật Pod đứng trước nó. Nếu bạn đã đặt `.spec.minReadySeconds` (xem
[Số giây sẵn sàng tối thiểu](#minimum-ready-seconds)), control plane sẽ chờ thêm
khoảng thời gian đó sau khi Pod chuyển sang ready, rồi mới tiếp tục.

### Rolling update theo phân vùng {#partitions}

Chiến lược cập nhật `RollingUpdate` có thể được phân vùng, bằng cách chỉ định
`.spec.updateStrategy.rollingUpdate.partition`. Nếu một partition được chỉ định, tất cả các Pod có
số thứ tự lớn hơn hoặc bằng partition sẽ được cập nhật khi
`.spec.template` của StatefulSet được cập nhật. Tất cả các Pod có số thứ tự nhỏ hơn partition sẽ không
được cập nhật, và, ngay cả khi bị xóa, chúng sẽ được tạo lại ở phiên bản trước đó. Nếu
`.spec.updateStrategy.rollingUpdate.partition` của một StatefulSet lớn hơn `.spec.replicas`,
các cập nhật đối với `.spec.template` sẽ không được lan truyền tới các Pod.
Trong hầu hết trường hợp bạn sẽ không cần dùng partition, nhưng chúng hữu ích nếu bạn muốn triển khai
cập nhật theo giai đoạn, chạy canary, hoặc roll out theo từng đợt.

### Số Pod không khả dụng tối đa {#maximum-unavailable-pods}

{{< feature-state feature_gate_name="MaxUnavailableStatefulSet" >}}

Bạn có thể kiểm soát số Pod tối đa có thể không khả dụng trong một lần cập nhật
bằng cách chỉ định trường `.spec.updateStrategy.rollingUpdate.maxUnavailable`.
Giá trị có thể là một số tuyệt đối (ví dụ, `5`) hoặc một tỷ lệ phần trăm của số Pod
mong muốn (ví dụ, `10%`). Số tuyệt đối được tính từ giá trị phần trăm
bằng cách làm tròn lên. Trường này không thể bằng 0. Giá trị mặc định là 1.

Trường này áp dụng cho tất cả các Pod trong khoảng `0` đến `replicas - 1`. Nếu có bất kỳ
Pod không khả dụng nào trong khoảng `0` đến `replicas - 1`, nó sẽ được tính vào
`maxUnavailable`.

### Rollback bắt buộc {#forced-rollback}

Khi dùng [Rolling Update](#rolling-updates) với
[chính sách quản lý Pod](#pod-management-policies) mặc định (`OrderedReady`),
có thể rơi vào trạng thái hỏng cần can thiệp thủ công để sửa.

Nếu bạn cập nhật Pod template sang một cấu hình không bao giờ trở thành Running và
Ready (ví dụ, do binary lỗi hoặc lỗi cấu hình ở mức ứng dụng),
StatefulSet sẽ dừng rollout và chờ.

Ở trạng thái này, việc hoàn nguyên Pod template về cấu hình tốt là chưa đủ.
Do một [vấn đề đã biết](https://github.com/kubernetes/kubernetes/issues/67250),
StatefulSet sẽ tiếp tục chờ Pod bị hỏng trở thành Ready
(điều không bao giờ xảy ra) rồi mới thử hoàn nguyên nó về cấu hình
đang hoạt động.

Sau khi hoàn nguyên template, bạn cũng phải xóa mọi Pod mà StatefulSet đã
thử chạy với cấu hình lỗi.
Sau đó StatefulSet sẽ bắt đầu tạo lại các Pod bằng template đã hoàn nguyên.

## Recreate {#recreate}

{{< feature-state feature_gate_name="StatefulSetRecreateStrategy" >}}

Khi `.spec.updateStrategy.type` của StatefulSet được đặt là `Recreate`, controller
của StatefulSet xóa tất cả các Pod của StatefulSet cùng một lúc và chờ chúng kết thúc
hoàn toàn trước khi tạo bất kỳ Pod mới nào từ `.spec.template` đã cập nhật. Không giống
[`RollingUpdate`](#rolling-updates), các revision cũ và mới của một Pod không bao giờ chạy
cùng lúc, nên chiến lược này gây downtime trong suốt thời gian cập nhật. Điều này phản chiếu
chiến lược `Recreate` của Deployment và hữu ích cho các ứng dụng không thể chạy hai
phiên bản đồng thời, chẳng hạn các workload cần truy cập độc quyền vào một resource dùng chung
hoặc dùng định dạng trên đĩa không tương thích giữa các phiên bản.

Việc xóa luôn loại bỏ mọi Pod cùng nhau, bất kể
[chính sách quản lý Pod](#pod-management-policies). Khi tất cả Pod đã kết thúc, các
Pod mới được tạo theo chính sách đó: với `OrderedReady` (mặc định) các Pod được
tạo lại từng cái một, theo thứ tự số thứ tự tăng dần, chờ từng Pod trở thành Running và
Ready trước khi tạo Pod kế tiếp; với `Parallel` tất cả các Pod được tạo lại cùng lúc.

Vì đây là tính năng alpha, bạn phải bật
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/#StatefulSetRecreateStrategy) `StatefulSetRecreateStrategy`
trên kube-controller-manager và kube-apiserver để dùng chiến lược này.

## Lịch sử revision {#revision-history}

ControllerRevision là một API resource của Kubernetes được các controller, chẳng hạn controller của StatefulSet, dùng để theo dõi lịch sử thay đổi cấu hình.

StatefulSet dùng ControllerRevision để duy trì lịch sử revision, cho phép rollback và theo dõi phiên bản.

### Cách StatefulSet theo dõi thay đổi bằng ControllerRevision {#how-statefulsets-track-changes-using-controllerrevisions}

Khi bạn cập nhật Pod template (`spec.template`) của một StatefulSet, controller của StatefulSet:

1. Chuẩn bị một đối tượng ControllerRevision mới  
2. Lưu một bản chụp (snapshot) của Pod template và metadata  
3. Gán một số revision tăng dần  

#### Các thuộc tính chính {#key-properties}

Xem [ControllerRevision](/docs/reference/kubernetes-api/apps/controller-revision-v1/) để tìm hiểu thêm về các thuộc tính chính và các chi tiết khác. 

---

### Quản lý lịch sử revision {#managing-revision-history}

Kiểm soát số revision được giữ lại bằng `.spec.revisionHistoryLimit`:

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: webapp
spec:
  revisionHistoryLimit: 5  # Keep last 5 revisions
  # ... other spec fields ...
```

* **Mặc định**: giữ lại 10 revision nếu không chỉ định  
* **Dọn dẹp**: các revision cũ nhất bị garbage-collect khi vượt quá giới hạn

#### Thực hiện rollback {#performing-rollbacks}

Bạn có thể hoàn nguyên về cấu hình trước đó bằng:

```bash
# View revision history
kubectl rollout history statefulset/webapp

# Rollback to a specific revision
kubectl rollout undo statefulset/webapp --to-revision=3
```

Thao tác này sẽ:

* Áp dụng Pod template từ revision 3  
* Tạo một ControllerRevision mới với số revision đã cập nhật  

#### Kiểm tra ControllerRevision {#inspecting-controllerrevisions}

Để xem các ControllerRevision liên quan:

```bash
# List all revisions for the StatefulSet
kubectl get controllerrevisions -l app.kubernetes.io/name=webapp

# View detailed configuration of a specific revision
kubectl get controllerrevision/webapp-3 -o yaml
```

#### Thực hành tốt nhất {#best-practices}

##### Chính sách lưu giữ {#retention-policy}

- Đặt `revisionHistoryLimit` trong khoảng **5–10** cho hầu hết các workload.  
- Chỉ tăng khi cần **lịch sử rollback sâu**.

##### Giám sát {#monitoring}

* Thường xuyên kiểm tra các revision bằng:

  ```bash
  kubectl get controllerrevisions
  ```

- Cảnh báo khi **số revision tăng nhanh**.

##### Cần tránh {#avoid}

* Sửa thủ công các đối tượng ControllerRevision.  
* Dùng revision như một cơ chế sao lưu (hãy dùng các công cụ sao lưu thực thụ).
* Đặt `revisionHistoryLimit: 0` (vô hiệu hóa khả năng rollback).

## Lưu giữ PersistentVolumeClaim {#persistentvolumeclaim-retention}

{{< feature-state feature_gate_name="StatefulSetAutoDeletePVC" >}}

Trường tùy chọn `.spec.persistentVolumeClaimRetentionPolicy` kiểm soát việc
các PVC có bị xóa hay không và bị xóa như thế nào trong vòng đời của một StatefulSet. Bạn phải bật
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `StatefulSetAutoDeletePVC`
trên API server và controller manager để dùng trường này.
Sau khi bật, có hai chính sách bạn có thể cấu hình cho mỗi StatefulSet:

`whenDeleted`
: Cấu hình hành vi lưu giữ volume áp dụng khi StatefulSet bị xóa.

`whenScaled`
: Cấu hình hành vi lưu giữ volume áp dụng khi số bản sao của
  StatefulSet bị giảm; ví dụ, khi scale giảm Set.
  
Với mỗi chính sách bạn có thể cấu hình, bạn có thể đặt giá trị là `Delete` hoặc `Retain`.

`Delete`
: Các PVC được tạo từ `volumeClaimTemplate` của StatefulSet sẽ bị xóa cho mỗi Pod
  chịu ảnh hưởng của chính sách. Với chính sách `whenDeleted`, tất cả PVC từ
  `volumeClaimTemplate` bị xóa sau khi các Pod của chúng đã bị xóa. Với chính sách
  `whenScaled`, chỉ các PVC tương ứng với các bản sao Pod bị scale giảm
  bị xóa, sau khi các Pod của chúng đã bị xóa.

`Retain` (mặc định)
: Các PVC từ `volumeClaimTemplate` không bị ảnh hưởng khi Pod của chúng bị
  xóa. Đây là hành vi trước khi có tính năng mới này.

Hãy nhớ rằng các chính sách này **chỉ** áp dụng khi các Pod bị loại bỏ do
StatefulSet bị xóa hoặc scale giảm. Ví dụ, nếu một Pod gắn với StatefulSet
bị lỗi do node hỏng, và control plane tạo một Pod thay thế, StatefulSet
giữ lại PVC hiện có.  Volume hiện có không bị ảnh hưởng, và cluster sẽ gắn nó vào
node nơi Pod mới sắp được khởi chạy.
  
Mặc định của các chính sách là `Retain`, khớp với hành vi của StatefulSet trước khi có tính năng mới này.

Dưới đây là một chính sách ví dụ:

```yaml
apiVersion: apps/v1
kind: StatefulSet
...
spec:
  persistentVolumeClaimRetentionPolicy:
    whenDeleted: Retain
    whenScaled: Delete
...
```

{{<glossary_tooltip text="controller" term_id="controller">}} của StatefulSet thêm
[owner reference](/docs/concepts/overview/working-with-objects/owners-dependents/#owner-references-in-object-specifications)
vào các PVC của nó, sau đó các PVC này bị xóa bởi {{<glossary_tooltip text="garbage collector"
term_id="garbage-collection">}} sau khi Pod đã kết thúc. Điều này cho phép Pod
unmount sạch sẽ mọi volume trước khi các PVC bị xóa (và trước khi PV và
volume phía sau bị xóa, tùy chính sách retain).  Khi bạn đặt chính sách `whenDeleted`
là `Delete`, một owner reference tới instance StatefulSet được đặt trên tất cả các PVC
gắn với StatefulSet đó.

Chính sách `whenScaled` chỉ được xóa PVC khi một Pod bị scale giảm, chứ không phải khi
Pod bị xóa vì lý do khác. Khi reconcile, controller của StatefulSet so sánh
số bản sao mong muốn với các Pod thực tế đang có trong cluster. Bất kỳ Pod nào của StatefulSet
có id lớn hơn số bản sao đều bị "kết án" (condemned) và đánh dấu để xóa. Nếu
chính sách `whenScaled` là `Delete`, các Pod bị kết án trước tiên được đặt làm owner của
các PVC template StatefulSet liên quan, trước khi Pod bị xóa. Điều này khiến các PVC
được garbage collect chỉ sau khi các Pod bị kết án đã kết thúc.

Điều này nghĩa là nếu controller crash và khởi động lại, không Pod nào bị xóa trước khi
owner reference của nó được cập nhật phù hợp với chính sách. Nếu một Pod bị kết án bị
buộc xóa khi controller đang ngừng hoạt động, owner reference có thể đã hoặc chưa được
thiết lập, tùy thời điểm controller crash. Có thể cần vài vòng reconcile để
cập nhật các owner reference, nên một số Pod bị kết án có thể đã có owner reference
và số khác thì chưa. Vì lý do này chúng tôi khuyến nghị chờ controller hoạt động trở lại,
nó sẽ xác minh các owner reference trước khi kết thúc Pod. Nếu không thể, thì
operator nên xác minh các owner reference trên PVC để đảm bảo các đối tượng mong đợi
bị xóa khi các Pod bị buộc xóa.

### Bản sao {#replicas}

`.spec.replicas` là một trường tùy chọn chỉ định số Pod mong muốn. Mặc định là 1.

Nếu bạn scale thủ công một StatefulSet, qua `kubectl scale
statefulset statefulset --replicas=X`, rồi sau đó bạn cập nhật StatefulSet đó
dựa trên một manifest (ví dụ: bằng cách chạy `kubectl apply -f
statefulset.yaml`), thì việc áp dụng manifest đó sẽ ghi đè việc scale thủ công
mà bạn đã làm trước đó.

Nếu một [HorizontalPodAutoscaler](/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
(hoặc bất kỳ API tương tự nào cho horizontal scaling) đang quản lý việc scale cho một
StatefulSet, đừng đặt `.spec.replicas`. Thay vào đó, hãy để
{{<glossary_tooltip text="control plane" term_id="control-plane" >}} của Kubernetes tự động quản lý
trường `.spec.replicas`.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods).
* Tìm hiểu cách dùng StatefulSet
  * Làm theo ví dụ [triển khai một ứng dụng stateful](/docs/tutorials/stateful-application/basic-stateful-set/).
  * Làm theo ví dụ [triển khai Cassandra với Stateful Set](/docs/tutorials/stateful-application/cassandra/).
  * Làm theo ví dụ [chạy một ứng dụng stateful có nhân bản](/docs/tasks/run-application/run-replicated-stateful-application/).
  * Tìm hiểu cách [scale một StatefulSet](/docs/tasks/run-application/scale-stateful-set/).
  * Tìm hiểu những gì liên quan khi bạn [xóa một StatefulSet](/docs/tasks/run-application/delete-stateful-set/).
  * Tìm hiểu cách [cấu hình Pod dùng volume để lưu trữ](/docs/tasks/configure-pod-container/configure-volume-storage/).
  * Tìm hiểu cách [cấu hình Pod dùng PersistentVolume để lưu trữ](/docs/tutorials/configuration/configure-persistent-volume-storage/).
* `StatefulSet` là một resource cấp cao nhất trong Kubernetes REST API.
  Đọc định nghĩa đối tượng {{< api-reference page="apps/stateful-set-v1" >}}
  để hiểu API cho stateful set.
* Đọc về [PodDisruptionBudget](/docs/concepts/workloads/pods/disruptions/) và cách
  bạn có thể dùng nó để quản lý tính khả dụng của ứng dụng khi có disruption.
