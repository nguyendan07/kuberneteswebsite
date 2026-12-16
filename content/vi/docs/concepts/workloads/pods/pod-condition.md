---
title: "Pod Condition"
content_type: concept
weight: 35
---

Trong Kubernetes, nhiều đối tượng có _condition_ (điều kiện).
Condition là các dấu hiệu cho biết một khía cạnh nào đó trong trạng thái thực tế của thứ mà đối tượng đại diện.
Pod cũng có condition, và các Pod condition của Kubernetes là một phần quan trọng giúp các controller
(cùng những người đang khắc phục sự cố) hiểu được tình trạng của một Pod.

[Phase](/docs/concepts/workloads/pods/pod-lifecycle/#pod-phase) của Pod cho biết tóm tắt ở mức cao
về việc Pod đang ở đâu trong vòng đời của nó, nhưng một giá trị đơn lẻ không thể thể hiện đầy đủ
bức tranh. Chẳng hạn, một Pod có thể đang ở phase `Running` nhưng chưa sẵn sàng phục vụ lưu lượng.
Pod condition bổ sung cho phase bằng cách theo dõi độc lập nhiều khía cạnh trong trạng thái của Pod,
chẳng hạn như Pod đã được lập lịch hay chưa, các container của nó đã sẵn sàng hay chưa,
một thao tác resize có đang diễn ra hay không, hoặc Pod có sắp bị disrupt do một
{{< glossary_tooltip text="taint" term_id="taint" >}} hay không.

## Cấu trúc của một Pod condition

Status của Pod bao gồm một mảng
[PodConditions](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#podcondition-v1-core)
cho biết Pod đã vượt qua một số mốc kiểm tra nhất định hay chưa.

Mỗi phần tử của mảng PodCondition có các trường sau:

{{< table caption="Các trường của PodCondition" >}}
| Tên trường           | Mô tả                                                                                                |
|:---------------------|:-----------------------------------------------------------------------------------------------------|
| `type`               | Tên của Pod condition này.                                                                           |
| `status`             | Cho biết condition đó có áp dụng hay không, với các giá trị có thể là `"True"`, `"False"` hoặc `"Unknown"`. |
| `lastProbeTime`      | Mốc thời gian của lần gần nhất Pod condition được probe.                                             |
| `lastTransitionTime` | Mốc thời gian của lần gần nhất Pod chuyển từ status này sang status khác.                            |
| `reason`             | Văn bản UpperCamelCase, dành cho máy đọc, nêu lý do của lần chuyển đổi gần nhất của condition.       |
| `message`            | Thông điệp dành cho người đọc, nêu chi tiết về lần chuyển đổi status gần nhất.                       |
| `observedGeneration` | Giá trị `.metadata.generation` của Pod tại thời điểm condition được ghi nhận. Xem [Pod generation](/docs/concepts/workloads/pods/#pod-generation). |
{{< /table >}}

## Các Pod condition tích hợp sẵn {#built-in-pod-conditions}

Kubernetes quản lý các Pod condition sau:

[Lifecycle condition](#lifecycle-pod-conditions): được đặt khi Pod đi qua vòng đời của nó, theo thứ tự đại khái như sau:
`PodScheduled`, `PodReadyToStartContainers`, `Initialized`, `ContainersReady`, `Ready`.

[Các condition khác](#other-pod-conditions): được đặt để phản hồi các thao tác hoặc sự kiện cụ thể:
`DisruptionTarget`, `PodResizePending`, `PodResizeInProgress`.

Ngoài các condition tích hợp sẵn ở trên, bạn có thể định nghĩa condition tùy chỉnh
bằng cách dùng [Pod readiness gate](#enhanced-pod-readiness).

## Lifecycle Pod condition {#lifecycle-pod-conditions}

Khi một Pod đi qua vòng đời của nó, kubelet đặt các condition sau theo thứ tự đại khái như sau:

1. `PodScheduled`: Pod đã được lập lịch lên một node.
1. `PodReadyToStartContainers`: Pod sandbox đã được tạo thành công và mạng đã được cấu hình. Sandbox và mạng được thiết lập bởi {{< glossary_tooltip text="container runtime" term_id="container-runtime" >}} và plugin {{< glossary_tooltip text="CNI" term_id="cni" >}}.
1. `Initialized`: tất cả [init container](/docs/concepts/workloads/pods/init-containers/) đã hoàn thành thành công. Với Pod không có init container, condition này được đặt thành `True` trước khi tạo sandbox.
1. `ContainersReady`: tất cả container trong Pod đã sẵn sàng. Mức độ sẵn sàng của một container được xác định bởi [readiness probe](/docs/concepts/workloads/pods/probes/#readiness-probe) của nó, nếu có cấu hình.
1. `Ready`: Pod có thể phục vụ các yêu cầu và cần được thêm vào các nhóm cân bằng tải của mọi [Service](/docs/concepts/services-networking/service/) khớp với nó. Các Pod chưa `Ready` sẽ bị loại khỏi endpoint của Service.

{{< note title="Lưu ý" >}}
Condition `Ready` phụ thuộc vào nhiều hơn chỉ `ContainersReady`. Nếu Pod chỉ định `readinessGates`, tất cả các condition tùy chỉnh đó cũng phải là `True` thì Pod mới `Ready`. Xem [mức độ sẵn sàng của Pod](#enhanced-pod-readiness) để biết chi tiết.
{{< /note >}}

Bạn có thể kiểm tra các condition của một Pod bằng kubectl:

```shell
kubectl get pod <pod-name> -o yaml
```

Dưới đây là dạng của `status.conditions` đối với một Pod đang chạy:

```yaml
status:
  conditions:
    - type: PodScheduled
      status: "True"
      lastProbeTime: null
      lastTransitionTime: "2026-03-29T08:52:21Z"
      observedGeneration: 1
    - type: PodReadyToStartContainers
      status: "True"
      lastProbeTime: null
      lastTransitionTime: "2026-04-11T06:02:16Z"
      observedGeneration: 1
    - type: Initialized
      status: "True"
      lastProbeTime: null
      lastTransitionTime: "2026-03-29T08:52:21Z"
      observedGeneration: 1
    - type: ContainersReady
      status: "True"
      lastProbeTime: null
      lastTransitionTime: "2026-04-11T06:02:45Z"
      observedGeneration: 1
    - type: Ready
      status: "True"
      lastProbeTime: null
      lastTransitionTime: "2026-04-11T06:02:45Z"
      observedGeneration: 1
```

### PodReadyToStartContainers {#pod-ready-to-start-containers}

{{< feature-state feature_gate_name="PodReadyToStartContainersCondition" >}}

{{< note title="Lưu ý" >}}
Trong giai đoạn phát triển ban đầu, condition này có tên là `PodHasNetwork`.
{{< /note >}}

Sau khi một Pod được lập lịch lên một node, nó cần được kubelet chấp nhận (admit)
và có các storage volume cần thiết được mount. Khi các giai đoạn này hoàn tất,
kubelet làm việc với container runtime
(thông qua {{< glossary_tooltip text="Container Runtime Interface (CRI)" term_id="cri" >}})
để thiết lập runtime sandbox và cấu hình mạng cho Pod.
Condition `PodReadyToStartContainers` được thêm vào trường `status.conditions` của Pod.

Condition này được kubelet đặt thành `False` khi nó phát hiện một Pod không có runtime sandbox với mạng đã được cấu hình. Điều này xảy ra trong các tình huống sau:

- Sớm trong vòng đời của Pod, khi kubelet chưa bắt đầu thiết lập sandbox cho Pod bằng container runtime.
- Muộn hơn trong vòng đời của Pod, khi Pod sandbox đã bị hủy do một trong hai nguyên nhân:
  - node khởi động lại mà Pod không bị evict
  - với các container runtime dùng máy ảo để cô lập, máy ảo chứa Pod sandbox khởi động lại, khi đó cần tạo sandbox mới và cấu hình mạng container mới.

Condition `PodReadyToStartContainers` được kubelet đặt thành `True` sau khi plugin runtime hoàn tất thành công việc tạo sandbox và cấu hình mạng cho Pod. Kubelet có thể bắt đầu pull image và tạo container sau khi condition `PodReadyToStartContainers` được đặt thành `True`.

Với Pod có init container, kubelet đặt condition `Initialized` thành `True` sau khi các init container hoàn thành thành công (việc này diễn ra sau khi plugin runtime tạo sandbox và cấu hình mạng thành công). Với Pod không có init container, kubelet đặt condition `Initialized` thành `True` trước khi việc tạo sandbox và cấu hình mạng bắt đầu.

## Các Pod condition khác {#other-pod-conditions}

Các condition sau không thuộc tiến trình vòng đời thông thường của Pod.
Chúng được đặt để phản hồi các thao tác hoặc sự kiện cụ thể.

### DisruptionTarget {#disruption-target}

Một Pod condition `DisruptionTarget` riêng được thêm vào để cho biết
Pod sắp bị xóa do một {{<glossary_tooltip term_id="disruption" text="disruption">}}.
Trường `reason` của condition này còn cho biết một trong các lý do sau khiến Pod bị chấm dứt:

`PreemptionByScheduler`
: Pod sắp bị scheduler {{<glossary_tooltip term_id="preemption" text="preempt">}} để nhường chỗ cho một Pod mới có mức ưu tiên cao hơn. Để biết thêm thông tin, xem [Pod priority preemption](/docs/concepts/scheduling-eviction/pod-priority-preemption/).

`DeletionByTaintManager`
: Pod sắp bị Taint Manager (một phần của node lifecycle controller trong `kube-controller-manager`) xóa do một taint `NoExecute` mà Pod không chịu được; xem cơ chế evict dựa trên {{<glossary_tooltip term_id="taint" text="taint">}}.

`EvictionByEvictionAPI`
: Pod đã được đánh dấu để {{<glossary_tooltip term_id="api-eviction" text="evict bằng Kubernetes API">}} .

`DeletionByPodGC`
: Pod đang gắn với một Node không còn tồn tại sắp bị xóa bởi [Pod garbage collection](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection).

`TerminationByKubelet`
: Pod đã bị kubelet chấm dứt, do {{<glossary_tooltip term_id="node-pressure-eviction" text="node pressure eviction">}},
  [graceful node shutdown](/docs/concepts/cluster-administration/node-shutdown/#graceful-node-shutdown),
  hoặc preemption dành cho [Pod quan trọng của hệ thống](/docs/tasks/administer-cluster/guaranteed-scheduling-critical-addon-pods/).

Trong mọi tình huống disruption khác, như evict do vượt quá
[giới hạn của container trong Pod](/docs/concepts/configuration/manage-resources-containers/),
Pod không nhận condition `DisruptionTarget` vì disruption đó
nhiều khả năng do chính Pod gây ra và sẽ lặp lại khi thử lại.

{{< note title="Lưu ý" >}}
Một disruption đối với Pod có thể bị gián đoạn. Control plane có thể thử lại để
tiếp tục disruption cho cùng Pod đó, nhưng điều này không được đảm bảo. Do đó,
condition `DisruptionTarget` có thể được thêm vào một Pod, nhưng Pod đó sau đó có thể không thực sự
bị xóa. Trong tình huống này, sau một thời gian,
condition disruption của Pod sẽ bị xóa.
{{< /note >}}

Cùng với việc dọn dẹp các Pod, Pod garbage collector (PodGC) cũng sẽ đánh dấu chúng là failed nếu chúng đang ở một
phase chưa kết thúc (xem thêm [Pod garbage collection](/docs/concepts/workloads/pods/pod-termination/#pod-garbage-collection)).

Khi dùng Job (hoặc CronJob), bạn có thể muốn dùng các Pod disruption condition này như một phần của
[Pod failure policy](/docs/concepts/workloads/controllers/job#pod-failure-policy) của Job.

Để biết thêm chi tiết, xem [Disruption](/docs/concepts/workloads/pods/disruptions/).

### PodResizePending và PodResizeInProgress {#pod-resize-conditions}

Kubelet cập nhật các status condition của Pod để cho biết trạng thái của một yêu cầu resize:

- `type: PodResizePending`: Kubelet không thể chấp thuận yêu cầu ngay lập tức. Trường `message` giải thích lý do.
  - `reason: Infeasible`: Thao tác resize được yêu cầu là bất khả thi trên node hiện tại
    (ví dụ, resize CPU hoặc bộ nhớ tại chỗ cùng với một tính năng khác như Swap hoặc chính sách static của CPU manager vốn không hỗ trợ resize).
  - `reason: Deferred`: Thao tác resize được yêu cầu hiện chưa thể thực hiện, nhưng có thể khả thi sau này (ví dụ khi một Pod khác bị xóa). Kubelet sẽ thử lại việc resize.
- `type: PodResizeInProgress`: Kubelet đã chấp nhận yêu cầu resize và cấp phát tài nguyên, nhưng các thay đổi vẫn đang được áp dụng. Quá trình này thường ngắn nhưng có thể lâu hơn tùy loại tài nguyên và hành vi của runtime. Mọi lỗi trong quá trình áp dụng đều được báo trong trường `message` (cùng với `reason: Error`).

Nếu yêu cầu resize bị _Deferred_, kubelet sẽ định kỳ thử lại việc resize, ví dụ khi một Pod khác bị xóa hoặc bị scale down.

Để biết thêm chi tiết về resize Pod, xem [Thay đổi tài nguyên CPU và bộ nhớ được gán cho container](/docs/tasks/configure-pod-container/resize-container-resources/).

## Mức độ sẵn sàng nâng cao của Pod {#enhanced-pod-readiness}

Ứng dụng của bạn có thể đưa thêm phản hồi hoặc tín hiệu vào `.status` của Pod;
việc này được gọi là _enhanced Pod readiness_ (mức độ sẵn sàng nâng cao của Pod).
Để dùng, hãy đặt `readinessGates` trong `spec` của Pod để chỉ định danh sách các
condition bổ sung mà kubelet đánh giá khi xác định mức độ sẵn sàng của Pod.
Sau đó bạn triển khai, hoặc cài đặt, một controller quản lý các condition tùy chỉnh này,
và kubelet dùng chúng như một đầu vào bổ sung để quyết định Pod đã sẵn sàng hay chưa.

Readiness gate được xác định dựa trên trạng thái hiện tại của các trường `status.condition` của Pod.
Nếu Kubernetes không tìm thấy condition như vậy trong trường `status.conditions` của Pod, status của condition đó mặc định là "`False`".

```yaml
kind: Pod
...
spec:
  readinessGates:
    - conditionType: "www.example.com/feature-1"
status:
  conditions:
    - type: Ready                              # a built-in PodCondition
      status: "False"
      lastProbeTime: null
      lastTransitionTime: 2018-01-01T00:00:00Z
    - type: "www.example.com/feature-1"        # an extra PodCondition
      status: "False"
      lastProbeTime: null
      lastTransitionTime: 2018-01-01T00:00:00Z
  containerStatuses:
    - containerID: docker://abcd...
      ready: true
...
```

Các Pod condition bạn thêm phải có tên đáp ứng [định dạng label key](/docs/concepts/overview/working-with-objects/labels/#syntax-and-character-set) của Kubernetes.

### Status cho mức độ sẵn sàng của Pod

Để đặt các `status.conditions` này cho Pod, ứng dụng và
{{< glossary_tooltip term_id="operator-pattern" text="operator">}} nên dùng
thao tác `PATCH` trên subresource status của Pod. Bạn có thể dùng `kubectl patch`
với `--subresource=status`, hoặc một [thư viện client Kubernetes](/docs/reference/using-api/client-libraries/) để viết
mã đặt các Pod condition tùy chỉnh cho mức độ sẵn sàng của Pod.

Với Pod dùng condition tùy chỉnh, Pod đó được đánh giá là sẵn sàng **chỉ khi** cả hai điều sau đều đúng:

- Tất cả container trong Pod đều sẵn sàng.
- Tất cả condition được chỉ định trong `readinessGates` đều là `True`.

Khi các container của Pod đã Ready nhưng có ít nhất một condition tùy chỉnh bị thiếu hoặc là `False`,
kubelet đặt condition `Ready` của Pod thành `status: "False"` với `reason: ReadinessGatesNotReady`.

## {{% heading "whatsnext" %}}

- Tìm hiểu về [Vòng đời của Pod](/docs/concepts/workloads/pods/pod-lifecycle/).
- Tìm hiểu về [Disruption](/docs/concepts/workloads/pods/disruptions/).
- Tìm hiểu về [container probe](/docs/concepts/workloads/pods/probes/) và cách chúng ảnh hưởng đến mức độ sẵn sàng của Pod.
- Tìm hiểu cách [resize tài nguyên của Pod tại chỗ](/docs/tasks/configure-pod-container/resize-container-resources/).
