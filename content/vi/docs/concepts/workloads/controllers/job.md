---
title: Jobs
api_metadata:
- apiVersion: "batch/v1"
  kind: "Job"
feature:
  title: Thực thi theo lô
  description: >
    Ngoài các dịch vụ, Kubernetes có thể quản lý các khối công việc theo lô (batch) và CI của bạn,
    thay thế các container bị lỗi, nếu muốn.
description: >-
  Job đại diện cho các tác vụ chạy một lần, chạy đến khi hoàn thành rồi dừng.
content_type: concept
weight: 50
hide_summary: true # Listed separately in section index
---

<!-- overview -->

Một Job tạo ra một hoặc nhiều Pod và sẽ tiếp tục thử chạy lại các Pod cho đến khi một số lượng Pod được chỉ định kết thúc thành công.
Khi các Pod hoàn thành thành công, Job theo dõi số lần hoàn thành thành công. Khi đạt đến số lần hoàn thành thành công được chỉ định,
tác vụ (tức là Job) hoàn thành. Xóa một Job sẽ dọn dẹp các Pod mà nó đã tạo. Tạm ngưng (suspend) một Job sẽ xóa các Pod đang hoạt động của nó
cho đến khi Job được tiếp tục trở lại.

Một trường hợp đơn giản là tạo một đối tượng Job để chạy đáng tin cậy một Pod cho đến khi hoàn thành.
Đối tượng Job sẽ khởi động một Pod mới nếu Pod đầu tiên bị lỗi hoặc bị xóa (ví dụ
do lỗi phần cứng của node hoặc node khởi động lại).

Bạn cũng có thể dùng Job để chạy song song nhiều Pod.

Nếu bạn muốn chạy một Job (một tác vụ đơn lẻ, hoặc nhiều tác vụ song song) theo lịch,
hãy xem [CronJob](/docs/concepts/workloads/controllers/cron-jobs/).

<!-- body -->

## Chạy một Job ví dụ

Đây là một cấu hình Job ví dụ. Nó tính π đến 2000 chữ số thập phân và in ra.
Job mất khoảng 10 giây để hoàn thành.

{{% code_sample file="controllers/job.yaml" %}}

Bạn có thể chạy ví dụ này bằng lệnh sau:

```shell
kubectl apply -f https://kubernetes.io/examples/controllers/job.yaml
```

Kết quả đầu ra tương tự như sau:

```
job.batch/pi created
```

Kiểm tra trạng thái của Job bằng `kubectl`:

{{< tabs name="Kiểm tra trạng thái của Job" >}}
{{< tab name="kubectl describe job pi" codelang="bash" >}}
Name:           pi
Namespace:      default
Selector:       batch.kubernetes.io/controller-uid=c9948307-e56d-4b5d-8302-ae2d7b7da67c
Labels:         batch.kubernetes.io/controller-uid=c9948307-e56d-4b5d-8302-ae2d7b7da67c
                batch.kubernetes.io/job-name=pi
                ...
Annotations:    batch.kubernetes.io/job-tracking: ""
Parallelism:    1
Completions:    1
Start Time:     Mon, 02 Dec 2019 15:20:11 +0200
Completed At:   Mon, 02 Dec 2019 15:21:16 +0200
Duration:       65s
Pods Statuses:  0 Running / 1 Succeeded / 0 Failed
Pod Template:
  Labels:  batch.kubernetes.io/controller-uid=c9948307-e56d-4b5d-8302-ae2d7b7da67c
           batch.kubernetes.io/job-name=pi
  Containers:
   pi:
    Image:      perl:5.34.0
    Port:       <none>
    Host Port:  <none>
    Command:
      perl
      -Mbignum=bpi
      -wle
      print bpi(2000)
    Environment:  <none>
    Mounts:       <none>
  Volumes:        <none>
Events:
  Type    Reason            Age   From            Message
  ----    ------            ----  ----            -------
  Normal  SuccessfulCreate  21s   job-controller  Created pod: pi-xf9p4
  Normal  Completed         18s   job-controller  Job completed
{{< /tab >}}
{{< tab name="kubectl get job pi -o yaml" codelang="bash" >}}
apiVersion: batch/v1
kind: Job
metadata:
  annotations: batch.kubernetes.io/job-tracking: ""
             ...  
  creationTimestamp: "2022-11-10T17:53:53Z"
  generation: 1
  labels:
    batch.kubernetes.io/controller-uid: 863452e6-270d-420e-9b94-53a54146c223
    batch.kubernetes.io/job-name: pi
  name: pi
  namespace: default
  resourceVersion: "4751"
  uid: 204fb678-040b-497f-9266-35ffa8716d14
spec:
  backoffLimit: 4
  completionMode: NonIndexed
  completions: 1
  parallelism: 1
  selector:
    matchLabels:
      batch.kubernetes.io/controller-uid: 863452e6-270d-420e-9b94-53a54146c223
  suspend: false
  template:
    metadata:
      creationTimestamp: null
      labels:
        batch.kubernetes.io/controller-uid: 863452e6-270d-420e-9b94-53a54146c223
        batch.kubernetes.io/job-name: pi
    spec:
      containers:
      - command:
        - perl
        - -Mbignum=bpi
        - -wle
        - print bpi(2000)
        image: perl:5.34.0
        imagePullPolicy: IfNotPresent
        name: pi
        resources: {}
        terminationMessagePath: /dev/termination-log
        terminationMessagePolicy: File
      dnsPolicy: ClusterFirst
      restartPolicy: Never
      schedulerName: default-scheduler
      securityContext: {}
      terminationGracePeriodSeconds: 30
status:
  active: 1
  ready: 0
  startTime: "2022-11-10T17:53:57Z"
  uncountedTerminatedPods: {}
{{< /tab >}}
{{< /tabs >}}

Để xem các Pod đã hoàn thành của một Job, hãy dùng `kubectl get pods`.

Để liệt kê tất cả các Pod thuộc về một Job ở dạng máy có thể đọc được, bạn có thể dùng một lệnh như sau:

```shell
pods=$(kubectl get pods --selector=batch.kubernetes.io/job-name=pi --output=jsonpath='{.items[*].metadata.name}')
echo $pods
```

Kết quả đầu ra tương tự như sau:

```
pi-5rwd7
```

Ở đây, selector giống với selector của Job. Tùy chọn `--output=jsonpath` chỉ định một biểu thức
lấy tên của từng Pod trong danh sách trả về.

Xem đầu ra chuẩn (standard output) của một trong các Pod:

```shell
kubectl logs $pods
```

Một cách khác để xem log của một Job:

```shell
kubectl logs jobs/pi
```

Kết quả đầu ra tương tự như sau:

```
3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821480865132823066470938446095505822317253594081284811174502841027019385211055596446229489549303819644288109756659334461284756482337867831652712019091456485669234603486104543266482133936072602491412737245870066063155881748815209209628292540917153643678925903600113305305488204665213841469519415116094330572703657595919530921861173819326117931051185480744623799627495673518857527248912279381830119491298336733624406566430860213949463952247371907021798609437027705392171762931767523846748184676694051320005681271452635608277857713427577896091736371787214684409012249534301465495853710507922796892589235420199561121290219608640344181598136297747713099605187072113499999983729780499510597317328160963185950244594553469083026425223082533446850352619311881710100031378387528865875332083814206171776691473035982534904287554687311595628638823537875937519577818577805321712268066130019278766111959092164201989380952572010654858632788659361533818279682303019520353018529689957736225994138912497217752834791315155748572424541506959508295331168617278558890750983817546374649393192550604009277016711390098488240128583616035637076601047101819429555961989467678374494482553797747268471040475346462080466842590694912933136770289891521047521620569660240580381501935112533824300355876402474964732639141992726042699227967823547816360093417216412199245863150302861829745557067498385054945885869269956909272107975093029553211653449872027559602364806654991198818347977535663698074265425278625518184175746728909777727938000816470600161452491921732172147723501414419735685481613611573525521334757418494684385233239073941433345477624168625189835694855620992192221842725502542568876717904946016534668049886272327917860857843838279679766814541009538837863609506800642251252051173929848960841284886269456042419652850222106611863067442786220391949450471237137869609563643719172874677646575739624138908658326459958133904780275901
```

## Viết một Job spec

Như với mọi cấu hình Kubernetes khác, một Job cần các trường `apiVersion`, `kind` và `metadata`.

Khi control plane tạo các Pod mới cho một Job, `.metadata.name` của
Job là một phần cơ sở để đặt tên cho các Pod đó. Tên của một Job phải là một giá trị
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ,
nhưng điều này có thể cho ra kết quả không mong muốn đối với hostname của Pod. Để tương thích tốt nhất,
tên nên tuân theo các quy tắc chặt chẽ hơn của một
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names).
Ngay cả khi tên là một DNS subdomain, tên đó cũng không được dài quá 63
ký tự.

Một Job cũng cần một [phần `.spec`](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md#spec-and-status).

### Label của Job

Label của Job sẽ có tiền tố `batch.kubernetes.io/` cho `job-name` và `controller-uid`.

### Pod Template

`.spec.template` là trường bắt buộc duy nhất của `.spec`.

`.spec.template` là một [pod template](/docs/concepts/workloads/pods/#pod-templates).
Nó có schema giống hệt một {{< glossary_tooltip text="Pod" term_id="pod" >}},
ngoại trừ việc nó được lồng vào trong và không có `apiVersion` hay `kind`.

Ngoài các trường bắt buộc của một Pod, pod template trong một Job phải chỉ định
các label phù hợp (xem [pod selector](#pod-selector)) và một restart policy phù hợp.

Chỉ cho phép [`RestartPolicy`](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy)
bằng `Never` hoặc `OnFailure`.

### Pod selector {#pod-selector}

Trường `.spec.selector` là tùy chọn. Trong hầu hết mọi trường hợp bạn không nên chỉ định nó.
Xem mục [tự chỉ định pod selector](#specifying-your-own-pod-selector).

### Thực thi song song cho Job {#parallel-jobs}

Có ba loại tác vụ chính phù hợp để chạy dưới dạng Job:

1. Job không song song
   - thông thường, chỉ một Pod được khởi động, trừ khi Pod bị lỗi.
   - Job hoàn thành ngay khi Pod của nó kết thúc thành công.
1. Job song song với *số lần hoàn thành cố định*:
   - chỉ định một giá trị dương khác không cho `.spec.completions`.
   - Job đại diện cho tác vụ tổng thể, và hoàn thành khi có `.spec.completions` Pod thành công.
   - khi dùng `.spec.completionMode="Indexed"`, mỗi Pod nhận một chỉ số (index) khác nhau trong khoảng từ 0 đến `.spec.completions-1`.
1. Job song song với *hàng đợi công việc (work queue)*:
   - không chỉ định `.spec.completions`, giá trị mặc định là `.spec.parallelism`.
   - các Pod phải tự phối hợp với nhau hoặc với một dịch vụ bên ngoài để xác định
     mỗi Pod nên làm việc gì. Ví dụ, một Pod có thể lấy một lô tối đa N mục từ hàng đợi công việc.
   - mỗi Pod độc lập có khả năng xác định liệu tất cả các Pod ngang hàng của nó đã xong hay chưa,
     và do đó toàn bộ Job đã xong.
   - khi _bất kỳ_ Pod nào của Job kết thúc thành công, sẽ không có Pod mới nào được tạo.
   - khi có ít nhất một Pod đã kết thúc thành công và tất cả các Pod đã kết thúc,
     thì Job hoàn thành thành công.
   - khi một Pod đã thoát thành công, không Pod nào khác còn được làm việc gì
     cho tác vụ này hay ghi bất kỳ đầu ra nào. Tất cả chúng phải đang trong quá trình thoát.

Với Job _không song song_, bạn có thể để trống cả `.spec.completions` lẫn `.spec.parallelism`.
Khi cả hai đều không được đặt, cả hai nhận giá trị mặc định là 1.

Với Job có _số lần hoàn thành cố định_, bạn nên đặt `.spec.completions` bằng số lần hoàn thành cần thiết.
Bạn có thể đặt `.spec.parallelism`, hoặc để trống và nó sẽ nhận giá trị mặc định là 1.

Với Job dạng _hàng đợi công việc_, bạn phải để trống `.spec.completions`, và đặt `.spec.parallelism` bằng
một số nguyên không âm.

Để biết thêm thông tin về cách sử dụng các loại job khác nhau,
hãy xem mục [mẫu job](#job-patterns).

#### Kiểm soát mức song song

Mức song song được yêu cầu (`.spec.parallelism`) có thể đặt thành bất kỳ giá trị không âm nào.
Nếu không được chỉ định, giá trị mặc định là 1.
Nếu được chỉ định là 0, thì Job về thực chất bị tạm dừng cho đến khi giá trị được tăng lên.

Mức song song thực tế (số Pod chạy tại một thời điểm bất kỳ) có thể nhiều hơn hoặc ít hơn mức song song
được yêu cầu, vì nhiều lý do:

- Với Job có _số lần hoàn thành cố định_, số Pod thực tế chạy song song sẽ không vượt quá số
  lần hoàn thành còn lại. Các giá trị `.spec.parallelism` cao hơn về thực chất bị bỏ qua.
- Với Job dạng _hàng đợi công việc_, không có Pod mới nào được khởi động sau khi có một Pod thành công -- tuy nhiên các Pod còn lại vẫn được phép hoàn thành.
- Nếu {{< glossary_tooltip term_id="controller" >}} của Job chưa kịp phản ứng.
- Nếu Job controller không thể tạo Pod vì bất kỳ lý do nào (thiếu `ResourceQuota`, thiếu quyền, v.v.),
  thì số Pod có thể ít hơn số được yêu cầu.
- Job controller có thể hạn chế việc tạo Pod mới do các Pod trước đó trong cùng Job bị lỗi quá nhiều.
- Khi một Pod được tắt một cách êm ái (gracefully), cần có thời gian để nó dừng hẳn.

### Chế độ hoàn thành {#completion-mode}

{{< feature-state for_k8s_version="v1.24" state="stable" >}}

Các Job có _số lần hoàn thành cố định_ - tức là các job có
`.spec.completions` khác null - có thể có một chế độ hoàn thành (completion mode) được chỉ định trong `.spec.completionMode`:

- `NonIndexed` (mặc định): Job được coi là hoàn thành khi có
  `.spec.completions` Pod hoàn thành thành công. Nói cách khác, việc hoàn thành của mỗi Pod
  tương đương với nhau. Lưu ý rằng các Job có
  `.spec.completions` là null được ngầm hiểu là `NonIndexed`.
- `Indexed`: các Pod của một Job được gán một chỉ số hoàn thành (completion index) từ 0 đến
  `.spec.completions-1`. Chỉ số này có thể truy cập qua bốn cơ chế:
  - Annotation của Pod `batch.kubernetes.io/job-completion-index`.
  - Label của Pod `batch.kubernetes.io/job-completion-index` (từ v1.28 trở lên). Lưu ý
    feature gate `PodIndexLabel` phải được bật để dùng label này, và nó được bật
    theo mặc định.
  - Là một phần của hostname của Pod, theo mẫu `$(job-name)-$(index)`.
    Khi bạn dùng một Indexed Job kết hợp với một
    {{< glossary_tooltip term_id="Service" >}}, các Pod trong Job có thể dùng
    các hostname xác định để liên lạc với nhau qua DNS. Để biết thêm thông tin về
    cách cấu hình việc này, xem [Job với giao tiếp Pod-to-Pod](/docs/tasks/job/job-with-pod-to-pod-communication/).
  - Từ bên trong tác vụ chạy trong container, qua biến môi trường `JOB_COMPLETION_INDEX`.
  
  Job được coi là hoàn thành khi có một Pod hoàn thành thành công
  cho mỗi chỉ số. Để biết thêm thông tin về cách dùng chế độ này, xem
  [Indexed Job cho xử lý song song với phân công công việc tĩnh](/docs/tasks/job/indexed-parallel-processing-static/).

{{< note >}}
Mặc dù hiếm gặp, có thể có nhiều hơn một Pod được khởi động cho cùng một chỉ số (do nhiều nguyên nhân như node bị lỗi,
kubelet khởi động lại, hoặc Pod bị evict). Trong trường hợp này, chỉ Pod đầu tiên hoàn thành thành công mới
được tính vào số lần hoàn thành và cập nhật trạng thái của Job. Các Pod khác đang chạy
hoặc đã hoàn thành cho cùng chỉ số đó sẽ bị Job controller xóa ngay khi được phát hiện.
{{< /note >}}

## Tích hợp với các Workload API {#integrate-with-workload-apis}

{{< feature-state feature_gate_name="WorkloadWithJob" >}}

Khi feature gate [`WorkloadWithJob`](/docs/reference/command-line-tools-reference/feature-gates/) 
được bật, Job controller biên dịch cấu hình `.spec.scheduling` của một Job thành các đối tượng
[Workload](/docs/concepts/workloads/workload-api/) và 
[PodGroup](/docs/concepts/workloads/podgroup-api/) (`scheduling.k8s.io/v1beta1`) 
trước khi tạo bất kỳ Pod nào. Điều này cho phép bạn diễn đạt rõ ràng ý định lập lịch cho một Job, 
chẳng hạn như [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/) (tất cả Pod
được lập lịch cùng nhau hoặc không Pod nào được lập lịch), đặt cùng vị trí theo topology, và hành vi khi bị gián đoạn.

Khi bạn bỏ qua `.spec.scheduling`, Job mặc định dùng chính sách lập lịch `Basic`,
chính sách này giữ nguyên kết quả lập lịch từng Pod một như một Job thông thường. Controller vẫn tạo một `Workload` và `PodGroup` cho mọi
Job đủ điều kiện (kể cả các Job `Basic`), nên các đối tượng quan sát được luôn nhất quán
bất kể chính sách nào.

### Cấu hình lập lịch

Trường `.spec.scheduling` chấp nhận các trường sau:

- `schedulingPolicy`: phải chỉ định đúng một trong `basic` hoặc `gang`. Với `gang`, 
  tất cả Pod phải có thể được lập lịch cùng nhau trước khi bất kỳ Pod nào được bind. Nếu bỏ qua 
  `gang.minCount`, giá trị mặc định là `.spec.parallelism` của Job. Xem
  [các chính sách lập lịch của PodGroup](/docs/concepts/workloads/workload-api/policies/).
- `schedulingConstraints`:
  các ràng buộc đặt cùng vị trí theo [topology](/docs/concepts/workloads/workload-api/topology-aware-scheduling/)
  cho các Pod của Job.
- `disruptionMode`: các Pod bị gián đoạn riêng lẻ (`single`) hay theo
  nhóm (`all`). Xem
  [gián đoạn và mức ưu tiên](/docs/concepts/workloads/workload-api/disruption-and-priority/).
- `resourceClaims`: các resource claim động được chia sẻ giữa các Pod của Job.

Tất cả các trường `.spec.scheduling` là bất biến sau khi Job được tạo, ngoại trừ
`schedulingPolicy.gang.minCount`, mà bạn có thể thay đổi để
[co giãn một gang một cách linh hoạt](#elastic-indexed-jobs).

### Gang scheduling

Job sau yêu cầu gang scheduling cho 8 Pod của nó, đặt cùng vị trí trong
một zone duy nhất, và bị gián đoạn cùng nhau:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: distributed-training
  namespace: training
spec:
  parallelism: 8
  completions: 8
  completionMode: Indexed
  scheduling:
    schedulingPolicy:
      gang: {}                # minCount omitted -> defaults to parallelism (8)
    schedulingConstraints:
      key:
      - level: topology.kubernetes.io/zone
    disruptionMode:
      all: {}                 # the entire group is disrupted together
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: trainer
        image: training-image:latest
        resources:
          limits:
            nvidia.com/gpu: 1
```

Khi Job controller xử lý Job này, nó sẽ:

1. Tạo một đối tượng [Workload](/docs/concepts/workloads/workload-api/) trong cùng
   namespace, chứa một `podGroupTemplate` được biên dịch từ `.spec.scheduling`
   (ở đây là một [chính sách gang](/docs/concepts/workloads/workload-api/policies/) với
   `minCount: 8`).
1. Tạo một đối tượng PodGroup từ template đó. PodGroup là đơn vị lập lịch
   ở thời gian chạy và mang một bản sao nội tuyến của chính sách.
1. Tạo các Pod với `.spec.schedulingGroup.podGroupName` được đặt thành tên của
   PodGroup, liên kết mỗi Pod với nhóm lập lịch của nó.

Controller tìm ra các đối tượng này thông qua các tham chiếu trong spec
(`Workload.spec.controllerRef` và `PodGroup.spec.workloadRef`), chứ không phải theo
tên. Các đối tượng do controller tạo ra mang một mục `ownerReferences` trỏ tới
Job, nên chúng được thu gom rác (garbage collect) khi Job bị xóa.

### Lập lịch mặc định (Basic)

Một Job bỏ qua `.spec.scheduling` mặc định dùng `Basic`, tương đương với việc ngầm
không chọn gang scheduling. Các Pod của nó được lập lịch giống như một Job thông thường,
trong khi một `Workload` và `PodGroup` loại `Basic` vẫn được tạo:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: batch-processor
  namespace: batch
spec:
  parallelism: 10
  completions: 10
  # .spec.scheduling omitted -> defaults to Basic scheduling.
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: processor
        image: processor-image:v1
```

### Các controller cấp cao hơn

Với một Job độc lập, Job controller sở hữu cả `Workload` lẫn
`PodGroup`. Khi một Job thay vào đó mang một `ownerReference` tới một controller cha
biên dịch `Workload` (ví dụ `JobSet`), Job controller giao quyền sở hữu
`Workload` cho controller cha đó. Việc Job controller có còn tạo
`PodGroup` ở thời gian chạy hay không phụ thuộc vào những gì controller cha ủy thác:

- Nếu controller cha đặt annotation `scheduling.k8s.io/group-template-name` trên
  Job, Job controller tạo và sở hữu `PodGroup`, ánh xạ tới `PodGroupTemplate`
  có tên của controller cha.
- Ngược lại, controller cha sở hữu cả hai đối tượng và Job controller không tạo đối tượng nào;
  nó tìm các đối tượng hiện có và dùng chúng khi tạo Pod.

Nếu pod template của một Job đã đặt `.spec.template.spec.schedulingGroup`, thì
Job controller không tạo đối tượng nào, để bạn (hoặc một controller cấp cao hơn)
tự quản lý vòng đời của `Workload`/`PodGroup`.

### Hành vi của CronJob

Các Job do `CronJob` tạo ra là độc lập; `CronJob` không tạo hay quản lý
các đối tượng `Workload`. Nếu `jobTemplate` của một `CronJob` đặt `.spec.scheduling`, Job
controller tạo một `Workload` và `PodGroup` riêng cho từng Job,
được biên dịch từ `.spec.scheduling` của Job đó (mặc định là `Basic` khi bỏ qua).
Các đối tượng này được thu gom rác khi mỗi Job hoàn thành hoặc bị xóa.

### Hạn chế của bản phát hành Alpha {#workload-integration-limitations}

- Mỗi Job ánh xạ tới đúng một `PodGroup`; tất cả Pod trong Job dùng chung một
  chính sách lập lịch.
- Chỉ `schedulingPolicy.gang.minCount` là có thể thay đổi; tất cả các trường `.spec.scheduling`
  khác là bất biến sau khi tạo.
- Các Job bị tạm ngưng giữ lại các đối tượng `Workload` và `PodGroup` của chúng; chúng không bị xóa
  khi tạm ngưng hay được tạo lại khi tiếp tục.

## Xử lý lỗi của Pod và container

Một container trong Pod có thể bị lỗi vì nhiều lý do, chẳng hạn tiến trình trong đó thoát với
mã thoát khác không, hoặc container bị kill vì vượt quá giới hạn bộ nhớ, v.v. Nếu điều này
xảy ra, và `.spec.template.spec.restartPolicy = "OnFailure"`, thì Pod vẫn ở
trên node, nhưng container được chạy lại. Do đó, chương trình của bạn cần xử lý trường hợp bị
khởi động lại tại chỗ, hoặc nếu không thì chỉ định `.spec.template.spec.restartPolicy = "Never"`.
Xem [vòng đời Pod](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) để biết thêm thông tin về `restartPolicy`.

Toàn bộ một Pod cũng có thể bị lỗi vì nhiều lý do, chẳng hạn khi pod bị đuổi khỏi node
(node được nâng cấp, khởi động lại, bị xóa, v.v.), hoặc nếu một container của Pod bị lỗi và
`.spec.template.spec.restartPolicy = "Never"`. Khi một Pod bị lỗi, Job controller
sẽ khởi động một Pod mới. Điều này có nghĩa là ứng dụng của bạn cần xử lý trường hợp nó được khởi động lại trong một
pod mới. Cụ thể, nó cần xử lý các tệp tạm, khóa (lock), đầu ra dở dang và những thứ tương tự
do các lần chạy trước để lại.

Theo mặc định, mỗi lần Pod bị lỗi được tính vào giới hạn `.spec.backoffLimit`,
xem [chính sách backoff khi Pod lỗi](#pod-backoff-failure-policy). Tuy nhiên, bạn có thể
tùy chỉnh cách xử lý lỗi Pod bằng cách đặt [pod failure policy](#pod-failure-policy) của Job.

Ngoài ra, bạn có thể chọn đếm các lỗi Pod một cách độc lập cho từng
chỉ số của một Job [Indexed](#completion-mode) bằng cách đặt trường `.spec.backoffLimitPerIndex`
(để biết thêm thông tin, xem [backoff limit theo từng chỉ số](#backoff-limit-per-index)).

Lưu ý rằng ngay cả khi bạn chỉ định `.spec.parallelism = 1` và `.spec.completions = 1` và
`.spec.template.spec.restartPolicy = "Never"`, cùng một chương trình đôi khi
vẫn có thể được khởi động hai lần.

Nếu bạn chỉ định cả `.spec.parallelism` và `.spec.completions` đều lớn hơn 1, thì có thể có
nhiều pod chạy cùng lúc. Do đó, các pod của bạn cũng phải chịu được tính đồng thời.

Nếu bạn chỉ định trường `.spec.podFailurePolicy`, Job controller không coi một Pod đang
bị kết thúc (một pod có trường `.metadata.deletionTimestamp` được đặt) là lỗi cho đến khi Pod đó
ở trạng thái cuối (`.status.phase` của nó là `Failed` hoặc `Succeeded`). Tuy nhiên, Job controller
tạo một Pod thay thế ngay khi việc kết thúc trở nên rõ ràng. Khi
pod kết thúc, Job controller đánh giá `.backoffLimit` và `.podFailurePolicy`
cho Job liên quan, có tính đến Pod vừa kết thúc này.

Nếu một trong hai yêu cầu này không được thỏa mãn, Job controller tính
một Pod đang bị kết thúc là lỗi ngay lập tức, ngay cả khi Pod đó sau đó kết thúc
với `phase: "Succeeded"`.

### Chính sách backoff khi Pod lỗi {#pod-backoff-failure-policy}

Có những tình huống bạn muốn đánh dấu Job là thất bại sau một số lần thử lại
do lỗi logic trong cấu hình, v.v.
Để làm vậy, hãy đặt `.spec.backoffLimit` để chỉ định số lần thử lại trước khi
coi một Job là thất bại.

`.spec.backoffLimit` được đặt mặc định là 6, trừ khi
[backoff limit theo từng chỉ số](#backoff-limit-per-index) (chỉ với Indexed Job) được chỉ định.
Khi `.spec.backoffLimitPerIndex` được chỉ định, thì `.spec.backoffLimit` mặc định
là 2147483647 (MaxInt32).

Các Pod bị lỗi gắn với Job được Job controller tạo lại với độ trễ
back-off theo cấp số nhân (10s, 20s, 40s ...) và bị chặn trên ở mười phút.

Số lần thử lại được tính theo hai cách:

- Số Pod có `.status.phase = "Failed"`.
- Khi dùng `restartPolicy = "OnFailure"`, số lần thử lại trong tất cả các
  container của các Pod có `.status.phase` bằng `Pending` hoặc `Running`.

Nếu một trong hai cách tính đạt đến `.spec.backoffLimit`, Job được
coi là thất bại.

{{< note >}}
Nếu Job của bạn có `restartPolicy = "OnFailure"`, hãy nhớ rằng Pod chạy job của bạn
sẽ bị kết thúc khi đạt đến backoff limit của job. Điều này có thể làm việc gỡ lỗi
tệp thực thi của Job khó khăn hơn. Chúng tôi khuyên đặt
`restartPolicy = "Never"` khi gỡ lỗi Job hoặc dùng một hệ thống ghi log để đảm bảo đầu ra
từ các Job bị lỗi không bị mất đi một cách vô tình.
{{< /note >}}

### Backoff limit theo từng chỉ số {#backoff-limit-per-index}

{{< feature-state feature_gate_name="JobBackoffLimitPerIndex" >}}

Khi bạn chạy một Job [indexed](#completion-mode), bạn có thể chọn xử lý việc thử lại
khi pod lỗi một cách độc lập cho từng chỉ số. Để làm vậy, hãy đặt
`.spec.backoffLimitPerIndex` để chỉ định số lần pod lỗi tối đa
cho mỗi chỉ số.

Khi backoff limit theo từng chỉ số bị vượt quá đối với một chỉ số, Kubernetes coi chỉ số đó là thất bại và thêm nó vào trường
`.status.failedIndexes`. Các chỉ số thành công, tức là những chỉ số có pod
chạy thành công, được ghi vào trường `.status.completedIndexes`, bất kể bạn có đặt
trường `backoffLimitPerIndex` hay không.

Lưu ý rằng một chỉ số bị lỗi không làm gián đoạn việc thực thi các chỉ số khác.
Khi tất cả các chỉ số của một Job có chỉ định backoff limit theo từng chỉ số đã kết thúc,
nếu có ít nhất một trong các chỉ số đó thất bại, Job controller đánh dấu toàn bộ
Job là thất bại, bằng cách đặt condition Failed trong status. Job được
đánh dấu là thất bại ngay cả khi một số chỉ số, thậm chí có thể gần như tất cả, đã được
xử lý thành công.

Bạn có thể giới hạn thêm số chỉ số tối đa bị đánh dấu thất bại bằng cách
đặt trường `.spec.maxFailedIndexes`.
Khi số chỉ số thất bại vượt quá trường `maxFailedIndexes`, 
Job controller kích hoạt việc kết thúc tất cả các Pod còn đang chạy của Job đó.
Khi tất cả các pod đã kết thúc, toàn bộ Job được Job
controller đánh dấu là thất bại, bằng cách đặt condition Failed trong status của Job.

Đây là một manifest ví dụ cho một Job định nghĩa `backoffLimitPerIndex`:

{{< code_sample file="/controllers/job-backoff-limit-per-index-example.yaml" >}}

Trong ví dụ trên, Job controller cho phép khởi động lại một lần cho mỗi
chỉ số. Khi tổng số chỉ số thất bại vượt quá 5, thì
toàn bộ Job bị kết thúc.

Khi job đã kết thúc, status của Job trông như sau:

```sh
kubectl get -o yaml job job-backoff-limit-per-index-example
```

```yaml
  status:
    completedIndexes: 1,3,5,7,9
    failedIndexes: 0,2,4,6,8
    succeeded: 5          # 1 succeeded pod for each of 5 succeeded indexes
    failed: 10            # 2 failed pods (1 retry) for each of 5 failed indexes
    conditions:
    - message: Job has failed indexes
      reason: FailedIndexes
      status: "True"
      type: FailureTarget
    - message: Job has failed indexes
      reason: FailedIndexes
      status: "True"
      type: Failed
```

Job controller thêm condition `FailureTarget` của Job để kích hoạt
[việc kết thúc và dọn dẹp Job](#job-termination-and-cleanup). Khi tất cả các
Pod của Job đã kết thúc, Job controller thêm condition `Failed`
với cùng giá trị `reason` và `message` như condition `FailureTarget` của Job.
Để biết chi tiết, xem [Kết thúc các Pod của Job](#termination-of-job-pods).

Ngoài ra, bạn có thể muốn dùng backoff theo từng chỉ số cùng với một
[pod failure policy](#pod-failure-policy). Khi dùng
backoff theo từng chỉ số, có một action mới là `FailIndex` cho phép bạn
tránh các lần thử lại không cần thiết trong một chỉ số.

### Pod failure policy {#pod-failure-policy}

{{< feature-state feature_gate_name="JobPodFailurePolicy" >}}

Một Pod failure policy, được định nghĩa bằng trường `.spec.podFailurePolicy`, cho phép
cluster của bạn xử lý lỗi Pod dựa trên mã thoát của container và các
condition của Pod.

Trong một số tình huống, bạn có thể muốn kiểm soát tốt hơn khi xử lý lỗi
Pod so với mức kiểm soát mà [chính sách backoff khi Pod lỗi](#pod-backoff-failure-policy) cung cấp,
chính sách này dựa trên `.spec.backoffLimit` của Job. Sau đây là một số ví dụ về các trường hợp sử dụng:

* Để tối ưu chi phí chạy các workload bằng cách tránh khởi động lại Pod không cần thiết,
  bạn có thể kết thúc một Job ngay khi một trong các Pod của nó lỗi với một mã thoát
  cho biết có lỗi phần mềm.
* Để đảm bảo Job của bạn hoàn thành ngay cả khi có gián đoạn, bạn có thể
  bỏ qua các lỗi Pod do gián đoạn gây ra (chẳng hạn như {{< glossary_tooltip text="preemption" term_id="preemption" >}},
  {{< glossary_tooltip text="eviction do API khởi tạo" term_id="api-eviction" >}}
  hoặc eviction dựa trên {{< glossary_tooltip text="taint" term_id="taint" >}}) để
  chúng không được tính vào giới hạn thử lại `.spec.backoffLimit`.

Bạn có thể cấu hình một Pod failure policy, trong trường `.spec.podFailurePolicy`,
để đáp ứng các trường hợp sử dụng ở trên. Chính sách này có thể xử lý lỗi Pod dựa trên
mã thoát của container và các condition của Pod.

Đây là một manifest cho một Job định nghĩa `podFailurePolicy`:

{{% code_sample file="/controllers/job-pod-failure-policy-example.yaml" %}}

Trong ví dụ trên, quy tắc đầu tiên của Pod failure policy chỉ định rằng
Job nên bị đánh dấu thất bại nếu container `main` lỗi với mã thoát
42. Sau đây là các quy tắc dành riêng cho container `main`:

- mã thoát 0 nghĩa là container thành công
- mã thoát 42 nghĩa là **toàn bộ Job** thất bại
- bất kỳ mã thoát nào khác cho biết container bị lỗi, và do đó toàn bộ
  Pod bị lỗi. Pod sẽ được tạo lại nếu tổng số lần khởi động lại
  thấp hơn `backoffLimit`. Nếu đạt đến `backoffLimit` thì **toàn bộ Job** thất bại.

{{< note >}}
Vì Pod template chỉ định `restartPolicy: Never`,
kubelet không khởi động lại container `main` trong Pod cụ thể đó.
{{< /note >}}

Quy tắc thứ hai của Pod failure policy, chỉ định action `Ignore` cho
các Pod lỗi có condition `DisruptionTarget`, loại trừ các gián đoạn Pod khỏi
việc được tính vào giới hạn thử lại `.spec.backoffLimit`.

{{< note >}}
Nếu Job thất bại, do Pod failure policy hoặc do chính sách backoff
khi Pod lỗi, và Job đang chạy nhiều Pod, Kubernetes kết thúc tất cả
các Pod trong Job đó vẫn đang ở trạng thái Pending hoặc Running.
{{< /note >}}

Sau đây là một số yêu cầu và ngữ nghĩa của API:

- nếu bạn muốn dùng trường `.spec.podFailurePolicy` cho một Job, bạn cũng
  phải định nghĩa pod template của Job đó với `.spec.restartPolicy` đặt là `Never`.
- các quy tắc Pod failure policy bạn chỉ định dưới `spec.podFailurePolicy.rules`
  được đánh giá theo thứ tự. Khi một quy tắc khớp với một lỗi Pod, các quy tắc còn lại
  bị bỏ qua. Khi không có quy tắc nào khớp với lỗi Pod, cách xử lý
  mặc định được áp dụng.
- bạn có thể muốn giới hạn một quy tắc cho một container cụ thể bằng cách chỉ định tên của nó
  trong `spec.podFailurePolicy.rules[*].onExitCodes.containerName`. Khi không chỉ định, quy tắc
  áp dụng cho tất cả container. Khi chỉ định, nó phải khớp với một trong các tên container
  hoặc `initContainer` trong Pod template.
- bạn có thể chỉ định action được thực hiện khi một Pod failure policy khớp bằng
  `spec.podFailurePolicy.rules[*].action`. Các giá trị có thể là:
  - `FailJob`: dùng để cho biết job của Pod nên bị đánh dấu là Failed và
     tất cả các Pod đang chạy nên bị kết thúc.
  - `Ignore`: dùng để cho biết bộ đếm cho `.spec.backoffLimit`
     không nên được tăng và một Pod thay thế nên được tạo.
  - `Count`: dùng để cho biết Pod nên được xử lý theo cách mặc định.
     Bộ đếm cho `.spec.backoffLimit` nên được tăng.
  - `FailIndex`: dùng action này cùng với [backoff limit theo từng chỉ số](#backoff-limit-per-index)
     để tránh các lần thử lại không cần thiết trong chỉ số của một pod bị lỗi.

{{< note >}}
Khi bạn dùng `podFailurePolicy`, job controller chỉ khớp các Pod ở
phase `Failed`. Các Pod có deletion timestamp nhưng chưa ở phase cuối
(`Failed` hoặc `Succeeded`) được coi là vẫn đang kết thúc. Điều này có nghĩa là
các pod đang kết thúc giữ một [tracking finalizer](#job-tracking-with-finalizers)
cho đến khi chúng đạt phase cuối.
Kể từ Kubernetes 1.27, Kubelet chuyển các pod bị xóa sang phase cuối
(xem: [Pod Phase](/docs/concepts/workloads/pods/pod-lifecycle/#pod-phase)). Điều này
đảm bảo các pod bị xóa được Job controller gỡ finalizer của chúng.
{{< /note >}}

{{< note >}}
Bắt đầu từ Kubernetes v1.28, khi dùng Pod failure policy, Job controller chỉ tạo lại
các Pod đang kết thúc khi các Pod này đạt phase cuối `Failed`. Hành vi này tương tự
`podReplacementPolicy: Failed`. Để biết thêm thông tin, xem [Pod replacement policy](#pod-replacement-policy).
{{< /note >}}

Khi bạn dùng `podFailurePolicy`, và Job thất bại do pod
khớp với quy tắc có action `FailJob`, thì Job controller kích hoạt
quy trình kết thúc Job bằng cách thêm condition `FailureTarget`.
Để biết thêm chi tiết, xem [Kết thúc và dọn dẹp Job](#job-termination-and-cleanup).

## Success policy {#success-policy}

Khi tạo một Indexed Job, bạn có thể định nghĩa khi nào một Job được tuyên bố là thành công bằng `.spec.successPolicy`,
dựa trên các pod đã thành công.

Theo mặc định, một Job thành công khi số Pod thành công bằng `.spec.completions`.
Sau đây là một số tình huống bạn có thể muốn có thêm quyền kiểm soát để tuyên bố một Job thành công:

* Khi chạy các mô phỏng với các tham số khác nhau, 
  bạn có thể không cần tất cả các mô phỏng thành công để Job nói chung được coi là thành công.
* Khi theo mẫu leader-worker, chỉ sự thành công của leader mới quyết định Job thành công hay
  thất bại. Ví dụ về điều này là các framework như MPI và PyTorch, v.v.

Bạn có thể cấu hình một success policy, trong trường `.spec.successPolicy`,
để đáp ứng các trường hợp sử dụng ở trên. Chính sách này có thể xử lý việc Job thành công dựa trên các
pod đã thành công. Sau khi Job đáp ứng success policy, job controller kết thúc các Pod còn sót lại.
Một success policy được định nghĩa bằng các quy tắc. Mỗi quy tắc có thể có một trong các dạng sau:

* Khi bạn chỉ chỉ định `succeededIndexes`,
  một khi tất cả các chỉ số được chỉ định trong `succeededIndexes` thành công, job controller đánh dấu Job là thành công.
  `succeededIndexes` phải là một danh sách các khoảng nằm giữa 0 và `.spec.completions-1`.
* Khi bạn chỉ chỉ định `succeededCount`,
  một khi số chỉ số thành công đạt đến `succeededCount`, job controller đánh dấu Job là thành công.
* Khi bạn chỉ định cả `succeededIndexes` và `succeededCount`,
  một khi số chỉ số thành công trong tập con các chỉ số được chỉ định trong `succeededIndexes` đạt đến `succeededCount`,
  job controller đánh dấu Job là thành công.

Lưu ý rằng khi bạn chỉ định nhiều quy tắc trong `.spec.successPolicy.rules`,
job controller đánh giá các quy tắc theo thứ tự. Khi Job đáp ứng một quy tắc, job controller bỏ qua các quy tắc còn lại.

Đây là một manifest cho một Job có `successPolicy`:

{{% code_sample file="/controllers/job-success-policy.yaml" %}}

Trong ví dụ trên, cả `succeededIndexes` và `succeededCount` đều được chỉ định.
Do đó, job controller sẽ đánh dấu Job là thành công và kết thúc các Pod còn sót lại 
khi một trong các chỉ số được chỉ định, 0, 2 hoặc 3, thành công.
Job đáp ứng success policy nhận condition `SuccessCriteriaMet` với lý do `SuccessPolicy`.
Sau khi yêu cầu xóa các Pod còn sót lại được đưa ra, Job nhận condition `Complete`.

Lưu ý rằng `succeededIndexes` được biểu diễn dưới dạng các khoảng phân tách bằng dấu gạch nối.
Các số được liệt kê và biểu diễn bằng phần tử đầu và phần tử cuối của dãy, phân tách bằng dấu gạch nối.

{{< note >}}
Khi bạn chỉ định cả success policy lẫn một số chính sách kết thúc như `.spec.backoffLimit` và `.spec.podFailurePolicy`,
một khi Job đáp ứng một trong hai chính sách, job controller tuân theo chính sách kết thúc và bỏ qua success policy.
{{< /note >}}

## Kết thúc và dọn dẹp Job {#job-termination-and-cleanup}

Khi một Job hoàn thành, không có Pod nào được tạo thêm, nhưng các Pod cũng [thường](#pod-backoff-failure-policy) không bị xóa.
Giữ chúng lại cho phép bạn vẫn xem được log của các pod đã hoàn thành để kiểm tra lỗi, cảnh báo, hoặc đầu ra chẩn đoán khác.
Đối tượng job cũng vẫn còn sau khi hoàn thành để bạn có thể xem trạng thái của nó. Người dùng có trách nhiệm xóa
các job cũ sau khi ghi nhận trạng thái của chúng. Xóa job bằng `kubectl` (ví dụ `kubectl delete jobs/pi` hoặc `kubectl delete -f ./job.yaml`).
Khi bạn xóa job bằng `kubectl`, tất cả các pod mà nó đã tạo cũng bị xóa.

Theo mặc định, một Job sẽ chạy không bị gián đoạn trừ khi một Pod bị lỗi (`restartPolicy=Never`)
hoặc một Container thoát với lỗi (`restartPolicy=OnFailure`), khi đó Job chuyển sang áp dụng
`.spec.backoffLimit` đã mô tả ở trên. Khi đạt đến `.spec.backoffLimit`, Job sẽ
bị đánh dấu là thất bại và mọi Pod đang chạy sẽ bị kết thúc.

Một cách khác để kết thúc một Job là đặt một thời hạn hoạt động (active deadline).
Hãy làm điều này bằng cách đặt trường `.spec.activeDeadlineSeconds` của Job thành một số giây.
`activeDeadlineSeconds` áp dụng cho thời lượng của job, bất kể có bao nhiêu Pod được tạo.
Khi một Job đạt đến `activeDeadlineSeconds`, tất cả các Pod đang chạy của nó bị kết thúc và status của Job
trở thành `type: Failed` với `reason: DeadlineExceeded`.

Lưu ý rằng `.spec.activeDeadlineSeconds` của Job được ưu tiên hơn `.spec.backoffLimit` của nó.
Do đó, một Job đang thử lại một hoặc nhiều Pod bị lỗi sẽ không triển khai thêm Pod nào khi
đạt đến giới hạn thời gian được chỉ định bởi `activeDeadlineSeconds`, ngay cả khi chưa đạt đến `backoffLimit`.

Ví dụ:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: pi-with-timeout
spec:
  backoffLimit: 5
  activeDeadlineSeconds: 100
  template:
    spec:
      containers:
      - name: pi
        image: perl:5.34.0
        command: ["perl", "-Mbignum=bpi", "-wle", "print bpi(2000)"]
      restartPolicy: Never
```

Lưu ý rằng cả Job spec lẫn [Pod template spec](/docs/concepts/workloads/pods/init-containers/#detailed-behavior)
bên trong Job đều có trường `activeDeadlineSeconds`. Hãy đảm bảo bạn đặt trường này ở đúng cấp.

Hãy nhớ rằng `restartPolicy` áp dụng cho Pod, chứ không phải cho chính Job:
không có việc tự động khởi động lại Job khi status của Job là `type: Failed`.
Nghĩa là, các cơ chế kết thúc Job được kích hoạt bởi `.spec.activeDeadlineSeconds`
và `.spec.backoffLimit` dẫn đến việc Job thất bại vĩnh viễn và cần can thiệp thủ công để giải quyết.

### Các condition cuối của Job {#terminal-job-conditions}

Một Job có hai trạng thái cuối có thể có, mỗi trạng thái có một
condition của Job tương ứng:
* Thành công:  condition `Complete` của Job
* Thất bại: condition `Failed` của Job

Job thất bại vì các lý do sau:
- Số lần Pod lỗi vượt quá `.spec.backoffLimit` được chỉ định trong
  đặc tả Job. Để biết chi tiết, xem [Chính sách backoff khi Pod lỗi](#pod-backoff-failure-policy).
- Thời gian chạy của Job vượt quá `.spec.activeDeadlineSeconds` được chỉ định
- Một Indexed Job dùng `.spec.backoffLimitPerIndex` có các chỉ số thất bại.
  Để biết chi tiết, xem [Backoff limit theo từng chỉ số](#backoff-limit-per-index).
- Số chỉ số thất bại trong Job vượt quá
  `spec.maxFailedIndexes` được chỉ định. Để biết chi tiết, xem [Backoff limit theo từng chỉ số](#backoff-limit-per-index)
- Một Pod lỗi khớp với một quy tắc trong `.spec.podFailurePolicy` có action
   `FailJob`. Để biết chi tiết về cách các quy tắc Pod failure policy có thể ảnh hưởng đến việc
   đánh giá lỗi, xem [Pod failure policy](#pod-failure-policy).

Job thành công vì các lý do sau:
- Số Pod thành công đạt `.spec.completions` được chỉ định
- Các tiêu chí được chỉ định trong `.spec.successPolicy` được đáp ứng. Để biết chi tiết, xem
  [Success policy](#success-policy).

Trong Kubernetes v1.31 trở lên, Job controller trì hoãn việc thêm các
condition cuối, `Failed` hoặc `Complete`, cho đến khi tất cả các Pod của Job đã kết thúc.

Trong Kubernetes v1.30 trở xuống, Job controller thêm các condition cuối `Complete` hoặc
`Failed` của Job ngay khi quy trình kết thúc Job được
kích hoạt và tất cả finalizer của Pod đã được gỡ. Tuy nhiên, một số Pod vẫn có thể
đang chạy hoặc đang kết thúc vào thời điểm condition cuối được thêm.

Trong Kubernetes v1.31 trở lên, controller chỉ thêm các condition cuối của Job
_sau khi_ tất cả các Pod đã kết thúc. Bạn có thể kiểm soát hành vi này bằng cách dùng các
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `JobManagedBy` và `JobPodReplacementPolicy` (cả hai đều được bật theo mặc định).

### Kết thúc các Pod của Job {#termination-of-job-pods}

Job controller thêm condition `FailureTarget` hoặc condition `SuccessCriteriaMet`
vào Job để kích hoạt việc kết thúc Pod sau khi một Job đáp ứng tiêu chí
thành công hoặc thất bại.

Các yếu tố như `terminationGracePeriodSeconds` có thể làm tăng khoảng thời gian
từ lúc Job controller thêm condition `FailureTarget` hoặc condition
`SuccessCriteriaMet` đến lúc tất cả các Pod của Job kết thúc
và Job controller thêm một [condition cuối](#terminal-job-conditions)
(`Failed` hoặc `Complete`).

Bạn có thể dùng condition `FailureTarget` hoặc `SuccessCriteriaMet` để đánh giá
Job đã thất bại hay thành công mà không cần chờ controller
thêm condition cuối.

Ví dụ, bạn có thể muốn quyết định khi nào tạo một Job thay thế
cho một Job đã thất bại. Nếu bạn thay thế Job thất bại khi condition `FailureTarget`
xuất hiện, Job thay thế của bạn chạy sớm hơn, nhưng có thể dẫn đến việc các Pod
của Job thất bại và Job thay thế chạy cùng lúc, tiêu tốn thêm
tài nguyên tính toán.

Ngoài ra, nếu cluster của bạn có dung lượng tài nguyên hạn chế, bạn có thể chọn
chờ đến khi condition `Failed` xuất hiện trên Job, điều này sẽ làm chậm
Job thay thế của bạn nhưng đảm bảo bạn tiết kiệm tài nguyên bằng cách chờ
cho đến khi tất cả các Pod thất bại được gỡ bỏ.

## Tự động dọn dẹp các job đã kết thúc {#clean-up-finished-jobs-automatically}

Các Job đã kết thúc thường không còn cần thiết trong hệ thống. Giữ chúng lại
trong hệ thống sẽ gây áp lực lên API server. Nếu các Job được quản lý trực tiếp
bởi một controller cấp cao hơn, chẳng hạn
[CronJob](/docs/concepts/workloads/controllers/cron-jobs/), thì các Job có thể được
CronJob dọn dẹp dựa trên chính sách dọn dẹp theo dung lượng được chỉ định.

### Cơ chế TTL cho các Job đã kết thúc

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

Một cách khác để tự động dọn dẹp các Job đã kết thúc (`Complete` hoặc `Failed`)
là dùng cơ chế TTL do
[TTL controller](/docs/concepts/workloads/controllers/ttlafterfinished/) cung cấp cho
các tài nguyên đã kết thúc, bằng cách chỉ định trường `.spec.ttlSecondsAfterFinished` của
Job.

Khi TTL controller dọn dẹp Job, nó sẽ xóa Job theo kiểu xếp tầng (cascading),
tức là xóa các đối tượng phụ thuộc của nó, chẳng hạn Pod, cùng với Job. Lưu ý
rằng khi Job bị xóa, các đảm bảo về vòng đời của nó, chẳng hạn finalizer, sẽ
được tôn trọng.

Ví dụ:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: pi-with-ttl
spec:
  ttlSecondsAfterFinished: 100
  template:
    spec:
      containers:
      - name: pi
        image: perl:5.34.0
        command: ["perl", "-Mbignum=bpi", "-wle", "print bpi(2000)"]
      restartPolicy: Never
```

Job `pi-with-ttl` sẽ đủ điều kiện để bị tự động xóa, `100`
giây sau khi nó kết thúc.

Nếu trường này được đặt là `0`, Job sẽ đủ điều kiện để bị tự động xóa
ngay sau khi nó kết thúc. Nếu trường này không được đặt, Job này sẽ không được TTL controller
dọn dẹp sau khi nó kết thúc.

{{< note >}}
Nên đặt trường `ttlSecondsAfterFinished` vì các job không được quản lý
(các Job bạn tạo trực tiếp, chứ không phải gián tiếp qua các workload API khác
như CronJob) có chính sách xóa
mặc định là `orphanDependents`, khiến các Pod do một Job không được quản lý tạo ra bị bỏ lại
sau khi Job đó đã bị xóa hoàn toàn.
Mặc dù {{< glossary_tooltip text="control plane" term_id="control-plane" >}} cuối cùng sẽ
[thu gom rác](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection)
các Pod của một Job đã bị xóa sau khi chúng lỗi hoặc hoàn thành, đôi khi những
pod còn sót lại đó có thể gây suy giảm hiệu năng cluster hoặc trong trường hợp xấu nhất khiến
cluster ngừng hoạt động do sự suy giảm này.

Bạn có thể dùng [LimitRange](/docs/concepts/policy/limit-range/) và
[ResourceQuota](/docs/concepts/policy/resource-quotas/) để đặt một
giới hạn trên cho lượng tài nguyên mà một namespace cụ thể có thể
tiêu thụ.
{{< /note >}}

## Mẫu job {#job-patterns}

Đối tượng Job có thể được dùng để xử lý một tập các *mục công việc* độc lập nhưng có liên quan.
Đó có thể là các email cần gửi, các khung hình cần render, các tệp cần chuyển mã,
các khoảng khóa trong cơ sở dữ liệu NoSQL cần quét, v.v.

Trong một hệ thống phức tạp, có thể có nhiều tập mục công việc khác nhau. Ở đây chúng ta chỉ
xét một tập mục công việc mà người dùng muốn quản lý cùng nhau &mdash; một *batch job*.

Có nhiều mẫu khác nhau cho tính toán song song, mỗi mẫu có điểm mạnh và điểm yếu.
Các đánh đổi là:

- Một đối tượng Job cho mỗi mục công việc, so với một đối tượng Job duy nhất cho tất cả các mục công việc.
  Một Job cho mỗi mục công việc tạo ra một số chi phí phụ cho người dùng và cho hệ thống để quản lý
  số lượng lớn đối tượng Job.
  Một Job duy nhất cho tất cả các mục công việc phù hợp hơn với số lượng mục lớn. 
- Số Pod được tạo bằng số mục công việc, so với mỗi Pod có thể xử lý nhiều mục công việc.
  Khi số Pod bằng số mục công việc, các Pod thường
  cần ít thay đổi hơn đối với mã và container hiện có. Để mỗi Pod
  xử lý nhiều mục công việc phù hợp hơn với số lượng mục lớn.
- Một số cách tiếp cận dùng hàng đợi công việc (work queue). Điều này đòi hỏi phải chạy một dịch vụ hàng đợi,
  và sửa đổi chương trình hoặc container hiện có để nó dùng hàng đợi công việc.
  Các cách tiếp cận khác dễ điều chỉnh hơn cho một ứng dụng đã được container hóa sẵn.
- Khi Job được liên kết với một
  [headless Service](/docs/concepts/services-networking/service/#headless-services),
  bạn có thể cho phép các Pod trong một Job giao tiếp với nhau để
  cộng tác trong một phép tính.

Các đánh đổi được tóm tắt ở đây, với các cột 2 đến 4 tương ứng với các đánh đổi ở trên.
Tên các mẫu cũng là các liên kết đến ví dụ và mô tả chi tiết hơn.

|                  Mẫu                            | Một đối tượng Job | Ít pod hơn số mục công việc? | Dùng ứng dụng không sửa đổi? |
| ----------------------------------------------- |:-----------------:|:---------------------------:|:-------------------:|
| [Hàng đợi với một Pod cho mỗi mục công việc]    |         ✓         |                             |      đôi khi        |
| [Hàng đợi với số Pod thay đổi]                  |         ✓         |             ✓               |                     |
| [Indexed Job với phân công công việc tĩnh]      |         ✓         |                             |          ✓          |
| [Job với giao tiếp Pod-to-Pod]                  |         ✓         |         đôi khi             |      đôi khi        |
| [Mở rộng template cho Job]                      |                   |                             |          ✓          |

Khi bạn chỉ định số lần hoàn thành bằng `.spec.completions`, mỗi Pod do Job controller tạo ra
có một [`spec`](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md#spec-and-status) giống hệt nhau.
Điều này có nghĩa là tất cả các pod của một tác vụ sẽ có cùng dòng lệnh và cùng
image, cùng các volume, và (gần như) cùng các biến môi trường. Các mẫu này
là những cách khác nhau để sắp xếp cho các pod làm các việc khác nhau.

Bảng này cho thấy các thiết lập bắt buộc của `.spec.parallelism` và `.spec.completions` cho từng mẫu.
Ở đây, `W` là số mục công việc.

|             Mẫu                                 | `.spec.completions` |  `.spec.parallelism` |
| ----------------------------------------------- |:-------------------:|:--------------------:|
| [Hàng đợi với một Pod cho mỗi mục công việc]    |          W          |        bất kỳ        |
| [Hàng đợi với số Pod thay đổi]                  |         null        |        bất kỳ        |
| [Indexed Job với phân công công việc tĩnh]      |          W          |        bất kỳ        |
| [Job với giao tiếp Pod-to-Pod]                  |          W          |         W            |
| [Mở rộng template cho Job]                      |          1          |     nên là 1         |

## Cách dùng nâng cao

### Tạm ngưng một Job {#suspending-a-job}

{{< feature-state for_k8s_version="v1.24" state="stable" >}}

Khi một Job được tạo, Job controller sẽ lập tức bắt đầu tạo các Pod
để đáp ứng yêu cầu của Job và sẽ tiếp tục làm vậy cho đến khi Job
hoàn thành. Tuy nhiên, bạn có thể muốn tạm ngưng việc thực thi một Job và
tiếp tục lại sau, hoặc khởi động các Job ở trạng thái tạm ngưng và để một controller tùy chỉnh
quyết định sau khi nào bắt đầu chạy chúng.

Để tạm ngưng một Job, bạn có thể cập nhật trường `.spec.suspend` của
Job thành true; sau đó, khi bạn muốn tiếp tục lại, hãy cập nhật nó thành false.
Tạo một Job với `.spec.suspend` đặt là true sẽ tạo nó ở trạng thái
tạm ngưng.

Trong Kubernetes 1.35 trở lên, trường `.status.startTime` bị xóa khi Job bị tạm ngưng
nếu feature gate [MutableSchedulingDirectivesForSuspendedJobs](#mutable-scheduling-directives-for-suspended-jobs)
được bật.

Khi một Job được tiếp tục sau khi tạm ngưng, trường `.status.startTime` của nó sẽ được
đặt lại về thời điểm hiện tại. Điều này có nghĩa là bộ đếm thời gian `.spec.activeDeadlineSeconds`
sẽ bị dừng và đặt lại khi một Job bị tạm ngưng rồi được tiếp tục.

Khi bạn tạm ngưng một Job, mọi Pod đang chạy có trạng thái khác `Completed`
sẽ bị [kết thúc](/docs/concepts/workloads/pods/pod-termination/)
bằng tín hiệu SIGTERM. Khoảng thời gian kết thúc êm ái (graceful termination) của Pod sẽ được tôn trọng và
Pod của bạn phải xử lý tín hiệu này trong khoảng thời gian đó. Việc này có thể bao gồm lưu
tiến độ để dùng sau hoặc hoàn tác các thay đổi. Các Pod bị kết thúc theo cách này sẽ không được tính
vào số `completions` của Job.

Một định nghĩa Job ví dụ ở trạng thái tạm ngưng có thể như sau:

```shell
kubectl get job myjob -o yaml
```

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: myjob
spec:
  suspend: true
  parallelism: 1
  completions: 5
  template:
    spec:
      ...
```

Bạn cũng có thể bật/tắt việc tạm ngưng Job bằng cách patch Job qua dòng lệnh.

Tạm ngưng một Job đang hoạt động:

```shell
kubectl patch job/myjob --type=strategic --patch '{"spec":{"suspend":true}}'
```

Tiếp tục một Job đang bị tạm ngưng:

```shell
kubectl patch job/myjob --type=strategic --patch '{"spec":{"suspend":false}}'
```

Có thể dùng status của Job để xác định một Job đang bị tạm ngưng hay đã từng bị
tạm ngưng trong quá khứ:

```shell
kubectl get jobs/myjob -o yaml
```

```yaml
apiVersion: batch/v1
kind: Job
# .metadata and .spec omitted
status:
  conditions:
  - lastProbeTime: "2021-02-05T13:14:33Z"
    lastTransitionTime: "2021-02-05T13:14:33Z"
    status: "True"
    type: Suspended
  startTime: "2021-02-05T13:13:48Z"
```

Condition của Job có type "Suspended" với status "True" nghĩa là Job đang
bị tạm ngưng; có thể dùng trường `lastTransitionTime` để xác định Job
đã bị tạm ngưng được bao lâu. Nếu status của condition đó là "False", thì
Job trước đây đã bị tạm ngưng và hiện đang chạy. Nếu không có condition như vậy
trong status của Job, Job chưa bao giờ bị dừng.

Các event cũng được tạo ra khi Job bị tạm ngưng và được tiếp tục:

```shell
kubectl describe jobs/myjob
```

```
Name:           myjob
...
Events:
  Type    Reason            Age   From            Message
  ----    ------            ----  ----            -------
  Normal  SuccessfulCreate  12m   job-controller  Created pod: myjob-hlrpl
  Normal  SuccessfulDelete  11m   job-controller  Deleted pod: myjob-hlrpl
  Normal  Suspended         11m   job-controller  Job suspended
  Normal  SuccessfulCreate  3s    job-controller  Created pod: myjob-jvb44
  Normal  Resumed           3s    job-controller  Job resumed
```

Bốn event cuối, đặc biệt là các event "Suspended" và "Resumed", là
kết quả trực tiếp của việc bật/tắt trường `.spec.suspend`. Trong khoảng thời gian giữa
hai event này, chúng ta thấy không có Pod nào được tạo, nhưng việc tạo Pod được khởi động lại
ngay khi Job được tiếp tục.

### Mutable Scheduling Directives

{{< feature-state for_k8s_version="v1.27" state="stable" >}}

Trong hầu hết các trường hợp, một job song song sẽ muốn các pod chạy với các ràng buộc,
chẳng hạn tất cả nằm trong cùng một zone, hoặc tất cả chạy trên GPU model x hoặc y nhưng không trộn lẫn cả hai.

Trường [suspend](#suspending-a-job) là bước đầu tiên để đạt được các ngữ nghĩa đó. Suspend cho phép một
controller hàng đợi tùy chỉnh quyết định khi nào một job nên bắt đầu; Tuy nhiên, một khi job được bỏ tạm ngưng,
controller hàng đợi tùy chỉnh không còn ảnh hưởng đến nơi các pod của job thực sự được đặt.

Tính năng này cho phép cập nhật các scheduling directive của một Job trước khi nó bắt đầu, giúp các controller
hàng đợi tùy chỉnh có khả năng tác động đến vị trí đặt pod đồng thời giao việc gán
pod vào node thực tế cho kube-scheduler. 

Các trường trong pod template của Job có thể được cập nhật là node affinity, node selector,
toleration, label, annotation và [scheduling gate](/docs/concepts/scheduling-eviction/pod-scheduling-readiness/).

#### Mutable Scheduling Directives cho các Job bị tạm ngưng {#mutable-scheduling-directives-for-suspended-jobs}

{{< feature-state feature_gate_name="MutableSchedulingDirectivesForSuspendedJobs" >}}

Trong Kubernetes 1.34 trở xuống, việc thay đổi các scheduling directive của Pod chỉ được phép đối với
các Job bị tạm ngưng chưa từng được bỏ tạm ngưng trước đó. Trong Kubernetes 1.35, điều này được cho phép
với bất kỳ Job bị tạm ngưng nào khi feature gate `MutableSchedulingDirectivesForSuspendedJobs` được bật.

Ngoài ra, feature gate này cho phép xóa trường `.status.startTime` khi [tạm ngưng Job](#suspending-a-job).

### Mutable Pod resources cho các Job bị tạm ngưng

{{< feature-state feature_gate_name="MutablePodResourcesForSuspendedJobs" >}}

Quản trị viên cluster có thể định nghĩa các admission control trong Kubernetes, sửa đổi yêu cầu tài nguyên (resource requests) hoặc giới hạn (limits) của một Job dựa trên các quy tắc chính sách.

Với tính năng này, Kubernetes cũng cho phép bạn sửa đổi pod template của một [job bị tạm ngưng](#suspending-a-job), để thay đổi yêu cầu tài nguyên của các Pod trong Job.
Điều này khác với _thay đổi kích thước Pod tại chỗ (in-place Pod resize)_, vốn cho phép bạn cập nhật tài nguyên, từng Pod một, cho các Pod đang chạy.

Client đặt yêu cầu tài nguyên hoặc giới hạn mới có thể khác với client ban đầu tạo Job, và không cần là quản trị viên cluster.

### Tự chỉ định Pod selector {#specifying-your-own-pod-selector}

Thông thường, khi bạn tạo một đối tượng Job, bạn không chỉ định `.spec.selector`.
Logic đặt giá trị mặc định của hệ thống sẽ thêm trường này khi Job được tạo.
Nó chọn một giá trị selector sẽ không trùng với bất kỳ job nào khác.

Tuy nhiên, trong một số trường hợp, bạn có thể cần ghi đè selector được đặt tự động này.
Để làm vậy, bạn có thể chỉ định `.spec.selector` của Job.

Hãy hết sức cẩn thận khi làm điều này. Nếu bạn chỉ định một label selector không
duy nhất cho các pod của Job đó, và khớp với các Pod không liên quan, thì các pod của job
không liên quan có thể bị xóa, hoặc Job này có thể tính các Pod khác là đã hoàn thành nó, hoặc một hoặc cả hai
Job có thể từ chối tạo Pod hoặc chạy đến khi hoàn thành. Nếu chọn một selector không duy nhất,
thì các controller khác (ví dụ ReplicationController) và các Pod của chúng cũng có thể hoạt động
theo những cách không thể đoán trước. Kubernetes sẽ không ngăn bạn mắc lỗi khi
chỉ định `.spec.selector`.

Sau đây là một ví dụ về trường hợp bạn có thể muốn dùng tính năng này.

Giả sử Job `old` đã đang chạy. Bạn muốn các Pod hiện có
tiếp tục chạy, nhưng bạn muốn các Pod còn lại do nó tạo ra
dùng một pod template khác và muốn Job có một tên mới.
Bạn không thể cập nhật Job vì các trường này không thể cập nhật.
Do đó, bạn xóa Job `old` nhưng _để các pod của nó
tiếp tục chạy_, bằng `kubectl delete jobs/old --cascade=orphan`.
Trước khi xóa nó, bạn ghi lại selector mà nó dùng:

```shell
kubectl get job old -o yaml
```

Kết quả đầu ra tương tự như sau:

```yaml
kind: Job
metadata:
  name: old
  ...
spec:
  selector:
    matchLabels:
      batch.kubernetes.io/controller-uid: a8f3d00d-c6d2-11e5-9f87-42010af00002
  ...
```

Sau đó bạn tạo một Job mới có tên `new` và chỉ định tường minh cùng selector đó.
Vì các Pod hiện có có label `batch.kubernetes.io/controller-uid=a8f3d00d-c6d2-11e5-9f87-42010af00002`,
chúng cũng được Job `new` kiểm soát.

Bạn cần chỉ định `manualSelector: true` trong Job mới vì bạn không dùng
selector mà hệ thống thường tự động tạo ra cho bạn.

```yaml
kind: Job
metadata:
  name: new
  ...
spec:
  manualSelector: true
  selector:
    matchLabels:
      batch.kubernetes.io/controller-uid: a8f3d00d-c6d2-11e5-9f87-42010af00002
  ...
```

Bản thân Job mới sẽ có uid khác với `a8f3d00d-c6d2-11e5-9f87-42010af00002`. Việc đặt
`manualSelector: true` cho hệ thống biết rằng bạn hiểu mình đang làm gì và cho phép
sự không khớp này.

### Theo dõi Job bằng finalizer {#job-tracking-with-finalizers}

{{< feature-state for_k8s_version="v1.26" state="stable" >}}

Control plane theo dõi các Pod thuộc về bất kỳ Job nào và nhận biết nếu
có Pod nào như vậy bị gỡ khỏi API server. Để làm điều đó, Job controller
tạo các Pod với finalizer `batch.kubernetes.io/job-tracking`. Controller
chỉ gỡ finalizer sau khi Pod đã được ghi nhận trong status của
Job, cho phép Pod được gỡ bỏ bởi các controller hoặc người dùng khác.

{{< note >}}
Xem [Pod của tôi bị kẹt ở trạng thái terminating](/docs/tasks/debug/debug-application/debug-pods/) nếu bạn
thấy các pod của một Job bị kẹt với tracking finalizer.
{{< /note >}}

### Elastic Indexed Job {#elastic-indexed-jobs}

{{< feature-state feature_gate_name="ElasticIndexedJob" >}}

Bạn có thể scale up hoặc scale down các Indexed Job bằng cách thay đổi đồng thời cả `.spec.parallelism` 
và `.spec.completions` sao cho `.spec.parallelism == .spec.completions`. 
Khi scale down, Kubernetes gỡ các Pod có chỉ số cao hơn.

Các trường hợp sử dụng cho elastic Indexed Job bao gồm các workload theo lô cần 
scale một indexed Job, chẳng hạn các job huấn luyện MPI, Horovod, Ray và PyTorch.

{{< note >}}
Khi feature gate [`WorkloadWithJob`](/docs/reference/command-line-tools-reference/feature-gates/)
được bật và một Job dùng [gang scheduling](#integrate-with-workload-apis), 
kích thước gang theo `schedulingPolicy.gang.minCount` có thể thay đổi (hoặc 
`.spec.parallelism` khi `minCount` không được đặt).
Bạn có thể scale gang theo một trong hai cách:

- đặt trực tiếp `.spec.scheduling.schedulingPolicy.gang.minCount`, hoặc
- thay đổi `.spec.parallelism` khi `minCount` không được đặt.

Với bất kỳ thay đổi nào, controller biên dịch lại `Workload` và đồng bộ lại kích thước
`PodGroup`, scale lại gang tại chỗ mà không cần tạo lại Job. Các cập nhật
chỉ áp dụng cho các Pod được đánh giá trong các chu kỳ lập lịch sau này và không ảnh hưởng đến
các Pod đã được lập lịch. Một `gang.minCount` lớn hơn `.spec.parallelism` bị
từ chối, vì một gang như vậy không bao giờ có thể được thỏa mãn.
{{< /note >}}

### Trì hoãn việc tạo các pod thay thế {#pod-replacement-policy}

{{< feature-state feature_gate_name="JobPodReplacementPolicy" >}}

Theo mặc định, Job controller tạo lại các Pod ngay khi chúng bị lỗi hoặc đang kết thúc (có deletion timestamp).
Điều này có nghĩa là, tại một thời điểm nhất định, khi một số Pod đang kết thúc, số Pod đang chạy của một Job
có thể lớn hơn `parallelism` hoặc lớn hơn một Pod cho mỗi chỉ số (nếu bạn dùng Indexed Job).

Bạn có thể chọn chỉ tạo các Pod thay thế khi Pod đang kết thúc đã hoàn toàn ở trạng thái cuối (có `status.phase: Failed`).
Để làm vậy, hãy đặt `.spec.podReplacementPolicy: Failed`.
Chính sách thay thế mặc định phụ thuộc vào việc Job có đặt `podFailurePolicy` hay không.
Khi không có Pod failure policy nào được định nghĩa cho Job, việc bỏ qua trường `podReplacementPolicy` sẽ chọn
chính sách thay thế `TerminatingOrFailed`:
control plane tạo các Pod thay thế ngay khi Pod bị xóa
(ngay khi control plane thấy một Pod của Job này có `deletionTimestamp` được đặt).
Với các Job có đặt Pod failure policy, `podReplacementPolicy` mặc định là `Failed`, và không cho phép
giá trị nào khác.
Xem [Pod failure policy](#pod-failure-policy) để tìm hiểu thêm về Pod failure policy cho các Job.

```yaml
kind: Job
metadata:
  name: new
  ...
spec:
  podReplacementPolicy: Failed
  ...
```

Nếu cluster của bạn đã bật feature gate, bạn có thể kiểm tra trường `.status.terminating` của một Job.
Giá trị của trường là số Pod thuộc sở hữu của Job hiện đang kết thúc.

```shell
kubectl get jobs/myjob -o yaml
```

```yaml
apiVersion: batch/v1
kind: Job
# .metadata and .spec omitted
status:
  terminating: 3 # three Pods are terminating and have not yet reached the Failed phase
```

### Ủy quyền quản lý một đối tượng Job cho controller bên ngoài

{{< feature-state feature_gate_name="JobManagedBy" >}}

Tính năng này cho phép bạn tắt Job controller tích hợp sẵn, đối với một
Job cụ thể, và ủy quyền việc reconcile Job cho một controller bên ngoài.

Bạn chỉ ra controller reconcile Job bằng cách đặt một giá trị tùy chỉnh
cho trường `spec.managedBy` - bất kỳ giá trị nào
khác `kubernetes.io/job-controller`. Giá trị của trường này là bất biến.

{{< note >}}
Khi dùng tính năng này, hãy đảm bảo controller được chỉ ra bởi trường này đã được
cài đặt, nếu không Job có thể hoàn toàn không được reconcile.
{{< /note >}}

{{< note >}}
Khi phát triển một Job controller bên ngoài, hãy lưu ý rằng controller của bạn cần
hoạt động theo cách phù hợp với các định nghĩa của API spec và các
trường status của đối tượng Job.

Vui lòng xem xét chi tiết các định nghĩa này trong [Job API](/docs/reference/kubernetes-api/batch/job-v1/).
Chúng tôi cũng khuyên bạn chạy các bài kiểm thử e2e conformance cho đối tượng Job để
xác minh phần triển khai của bạn.

Cuối cùng, khi phát triển một Job controller bên ngoài, hãy đảm bảo nó không dùng
finalizer `batch.kubernetes.io/job-tracking`, vốn dành riêng cho controller tích hợp sẵn.
{{< /note >}}

## Các lựa chọn thay thế

### Pod trần (Bare Pod)

Khi node mà một Pod đang chạy khởi động lại hoặc bị lỗi, pod bị kết thúc
và sẽ không được khởi động lại. Tuy nhiên, một Job sẽ tạo các Pod mới để thay thế các Pod đã bị kết thúc.
Vì lý do này, chúng tôi khuyên bạn nên dùng Job thay vì Pod trần, ngay cả khi ứng dụng của bạn
chỉ cần một Pod duy nhất.

### Replication Controller

Job bổ sung cho [Replication Controller](/docs/concepts/workloads/controllers/replicationcontroller/).
Một Replication Controller quản lý các Pod không được kỳ vọng sẽ kết thúc (ví dụ web server), còn một Job
quản lý các Pod được kỳ vọng sẽ kết thúc (ví dụ các tác vụ theo lô).

Như đã thảo luận trong [Vòng đời Pod](/docs/concepts/workloads/pods/pod-lifecycle/), `Job` *chỉ* phù hợp
với các pod có `RestartPolicy` bằng `OnFailure` hoặc `Never`.

{{< note >}}
Nếu `RestartPolicy` không được đặt, giá trị mặc định là `Always`.
{{< /note >}}

### Một Job khởi động Pod controller

Một mẫu khác là để một Job duy nhất tạo một Pod, và Pod đó lại tạo các Pod khác, đóng vai trò như một
controller tùy chỉnh cho các Pod đó. Cách này cho phép linh hoạt nhất, nhưng có thể hơi
phức tạp khi bắt đầu và ít tích hợp với Kubernetes hơn.

Một ưu điểm của cách tiếp cận này là toàn bộ quá trình nhận được đảm bảo hoàn thành của một đối tượng
Job, nhưng vẫn giữ toàn quyền kiểm soát việc các Pod nào được tạo và công việc được giao cho chúng như thế nào.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods).
* Đọc về các cách khác nhau để chạy Job:
  * [Xử lý song song thô bằng hàng đợi công việc](/docs/tasks/job/coarse-parallel-processing-work-queue/)
  * [Xử lý song song tinh bằng hàng đợi công việc](/docs/tasks/job/fine-parallel-processing-work-queue/)
  * Dùng một [indexed Job cho xử lý song song với phân công công việc tĩnh](/docs/tasks/job/indexed-parallel-processing-static/)
  * Tạo nhiều Job dựa trên một template: [Xử lý song song bằng mở rộng template](/docs/tasks/job/parallel-processing-expansion/)
* Theo các liên kết trong [Tự động dọn dẹp các job đã kết thúc](#clean-up-finished-jobs-automatically)
  để tìm hiểu thêm về cách cluster của bạn có thể dọn dẹp các tác vụ đã hoàn thành và/hoặc bị lỗi.
* `Job` là một phần của Kubernetes REST API.
  Đọc định nghĩa đối tượng {{< api-reference page="batch/job-v1" >}}
  để hiểu API cho job.
* Đọc về [`CronJob`](/docs/concepts/workloads/controllers/cron-jobs/), mà bạn
  có thể dùng để định nghĩa một chuỗi các Job sẽ chạy theo lịch, tương tự
  công cụ `cron` của UNIX.
* Thực hành cách cấu hình việc xử lý các lỗi pod có thể thử lại và không thể thử lại
  bằng `podFailurePolicy`, dựa trên các [ví dụ](/docs/tasks/job/pod-failure-policy/) từng bước.
* Tìm hiểu về [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/)
  cho việc lập lịch tất cả-hoặc-không-có-gì của các Job song song.

[Indexed Job với phân công công việc tĩnh]: /docs/tasks/job/indexed-parallel-processing-static/
[Mở rộng template cho Job]: /docs/tasks/job/parallel-processing-expansion/
[Job với giao tiếp Pod-to-Pod]: /docs/tasks/job/job-with-pod-to-pod-communication/
[Hàng đợi với một Pod cho mỗi mục công việc]: /docs/tasks/job/coarse-parallel-processing-work-queue/
[Hàng đợi với số Pod thay đổi]: /docs/tasks/job/fine-parallel-processing-work-queue/
