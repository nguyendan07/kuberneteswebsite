---
title: ReplicaSet
api_metadata:
- apiVersion: "apps/v1"
  kind: "ReplicaSet"
content_type: concept
description: >-
  Mục đích của ReplicaSet là duy trì một tập hợp ổn định các Pod bản sao đang chạy tại bất kỳ thời điểm nào.
  Thông thường, bạn định nghĩa một Deployment và để Deployment đó quản lý các ReplicaSet tự động.
weight: 20
hide_summary: true # Listed separately in section index
---

<!-- overview -->

Mục đích của ReplicaSet là duy trì một tập hợp ổn định các Pod bản sao đang chạy tại bất kỳ thời điểm nào. Do đó, nó thường
được dùng để đảm bảo tính sẵn sàng của một số lượng Pod giống hệt nhau được chỉ định.

<!-- body -->

## ReplicaSet hoạt động như thế nào {#how-a-replicaset-works}

ReplicaSet được định nghĩa bằng các trường, bao gồm một selector chỉ định cách xác định các Pod mà nó có thể tiếp nhận, một số
lượng bản sao cho biết nó cần duy trì bao nhiêu Pod, và một Pod template chỉ định dữ liệu của các Pod mới mà nó cần tạo
để đạt số lượng bản sao mong muốn. Sau đó ReplicaSet hoàn thành mục đích của mình bằng cách tạo
và xóa các Pod khi cần để đạt được số lượng mong muốn. Khi ReplicaSet cần tạo Pod mới, nó sử dụng Pod
template của mình.

ReplicaSet được liên kết với các Pod của nó thông qua trường [metadata.ownerReferences](/docs/concepts/architecture/garbage-collection/#owners-dependents) của Pod,
trường này chỉ định đối tượng hiện tại được sở hữu bởi tài nguyên nào. Tất cả các Pod được ReplicaSet tiếp nhận đều có thông tin định danh của
ReplicaSet sở hữu chúng trong trường ownerReferences. Chính nhờ liên kết này mà ReplicaSet
biết trạng thái của các Pod mà nó đang duy trì và lập kế hoạch tương ứng.

ReplicaSet xác định các Pod mới cần tiếp nhận bằng selector của nó. Nếu có một Pod không có
OwnerReference hoặc OwnerReference không phải là một {{< glossary_tooltip term_id="controller" >}} và Pod đó
khớp với selector của một ReplicaSet, thì Pod đó sẽ được ReplicaSet này tiếp nhận ngay lập tức.

## Khi nào nên dùng ReplicaSet

ReplicaSet đảm bảo rằng một số lượng bản sao Pod được chỉ định đang chạy tại bất kỳ thời điểm nào.
Tuy nhiên, Deployment là một khái niệm ở mức cao hơn, quản lý các ReplicaSet và
cung cấp các bản cập nhật dạng khai báo cho Pod cùng với nhiều tính năng hữu ích khác.
Do đó, chúng tôi khuyến nghị sử dụng Deployment thay vì sử dụng trực tiếp ReplicaSet, trừ khi
bạn cần điều phối cập nhật tùy chỉnh hoặc hoàn toàn không cần cập nhật.

Điều này thực chất có nghĩa là bạn có thể không bao giờ cần thao tác với các đối tượng ReplicaSet:
hãy dùng Deployment, và định nghĩa ứng dụng của bạn trong phần spec.

## Ví dụ

{{% code_sample file="controllers/frontend.yaml" %}}

Lưu manifest này vào `frontend.yaml` và gửi nó tới một cluster Kubernetes sẽ
tạo ra ReplicaSet được định nghĩa và các Pod mà nó quản lý.

```shell
kubectl apply -f https://kubernetes.io/examples/controllers/frontend.yaml
```

Sau đó bạn có thể lấy danh sách các ReplicaSet hiện đang được triển khai:

```shell
kubectl get rs
```

Và thấy ReplicaSet frontend mà bạn đã tạo:

```
NAME       DESIRED   CURRENT   READY   AGE
frontend   3         3         3       6s
```

Bạn cũng có thể kiểm tra trạng thái của ReplicaSet:

```shell
kubectl describe rs/frontend
```

Và bạn sẽ thấy đầu ra tương tự như sau:

```
Name:         frontend
Namespace:    default
Selector:     tier=frontend
Labels:       app=guestbook
              tier=frontend
Annotations:  <none>
Replicas:     3 current / 3 desired
Pods Status:  3 Running / 0 Waiting / 0 Succeeded / 0 Failed
Pod Template:
  Labels:  tier=frontend
  Containers:
   php-redis:
    Image:        us-docker.pkg.dev/google-samples/containers/gke/gb-frontend:v5
    Port:         <none>
    Host Port:    <none>
    Environment:  <none>
    Mounts:       <none>
  Volumes:        <none>
Events:
  Type    Reason            Age   From                   Message
  ----    ------            ----  ----                   -------
  Normal  SuccessfulCreate  13s   replicaset-controller  Created pod: frontend-gbgfx
  Normal  SuccessfulCreate  13s   replicaset-controller  Created pod: frontend-rwz57
  Normal  SuccessfulCreate  13s   replicaset-controller  Created pod: frontend-wkl7w
```

Và cuối cùng bạn có thể kiểm tra các Pod đã được khởi tạo:

```shell
kubectl get pods
```

Bạn sẽ thấy thông tin Pod tương tự như sau:

```
NAME             READY   STATUS    RESTARTS   AGE
frontend-gbgfx   1/1     Running   0          10m
frontend-rwz57   1/1     Running   0          10m
frontend-wkl7w   1/1     Running   0          10m
```

Bạn cũng có thể xác minh rằng owner reference của các Pod này được đặt thành ReplicaSet frontend.
Để làm điều này, hãy lấy yaml của một trong các Pod đang chạy:

```shell
kubectl get pods frontend-gbgfx -o yaml
```

Đầu ra sẽ tương tự như sau, với thông tin của ReplicaSet frontend được đặt trong trường ownerReferences của metadata:

```yaml
apiVersion: v1
kind: Pod
metadata:
  creationTimestamp: "2024-02-28T22:30:44Z"
  generateName: frontend-
  labels:
    tier: frontend
  name: frontend-gbgfx
  namespace: default
  ownerReferences:
  - apiVersion: apps/v1
    blockOwnerDeletion: true
    controller: true
    kind: ReplicaSet
    name: frontend
    uid: e129deca-f864-481b-bb16-b27abfd92292
...
```

## Tiếp nhận các Pod không thuộc template

Bạn hoàn toàn có thể tạo các Pod trần (bare Pod), nhưng chúng tôi rất khuyến nghị đảm bảo rằng các Pod trần này không có
label khớp với selector của bất kỳ ReplicaSet nào của bạn. Lý do là ReplicaSet không bị giới hạn ở việc sở hữu các Pod được chỉ định bởi template của nó --
nó có thể tiếp nhận các Pod khác theo cách đã nêu ở các phần trước.

Hãy lấy ví dụ ReplicaSet frontend ở trên, và các Pod được chỉ định trong manifest sau:

{{% code_sample file="pods/pod-rs.yaml" %}}

Vì các Pod này không có Controller (hay bất kỳ đối tượng nào) làm owner reference và khớp với selector của
ReplicaSet frontend, chúng sẽ lập tức được ReplicaSet này tiếp nhận.

Giả sử bạn tạo các Pod này sau khi ReplicaSet frontend đã được triển khai và đã thiết lập xong các bản sao Pod ban đầu để
đáp ứng yêu cầu về số lượng bản sao:

```shell
kubectl apply -f https://kubernetes.io/examples/pods/pod-rs.yaml
```

Các Pod mới sẽ được ReplicaSet tiếp nhận, rồi bị chấm dứt ngay lập tức vì ReplicaSet sẽ vượt quá
số lượng mong muốn.

Lấy danh sách Pod:

```shell
kubectl get pods
```

Đầu ra cho thấy các Pod mới hoặc đã bị chấm dứt, hoặc đang trong quá trình bị chấm dứt:

```
NAME             READY   STATUS        RESTARTS   AGE
frontend-b2zdv   1/1     Running       0          10m
frontend-vcmts   1/1     Running       0          10m
frontend-wtsmm   1/1     Running       0          10m
pod1             0/1     Terminating   0          1s
pod2             0/1     Terminating   0          1s
```

Nếu bạn tạo các Pod trước:

```shell
kubectl apply -f https://kubernetes.io/examples/pods/pod-rs.yaml
```

Rồi sau đó mới tạo ReplicaSet:

```shell
kubectl apply -f https://kubernetes.io/examples/controllers/frontend.yaml
```

Bạn sẽ thấy ReplicaSet đã tiếp nhận các Pod đó và chỉ tạo thêm Pod mới theo spec của nó cho đến khi
tổng số Pod mới và Pod ban đầu khớp với số lượng mong muốn. Khi lấy danh sách Pod:

```shell
kubectl get pods
```

Đầu ra sẽ cho thấy:
```
NAME             READY   STATUS    RESTARTS   AGE
frontend-hmmj2   1/1     Running   0          9s
pod1             1/1     Running   0          36s
pod2             1/1     Running   0          36s
```

Theo cách này, một ReplicaSet có thể sở hữu một tập hợp Pod không đồng nhất

## Viết manifest cho ReplicaSet

Cũng như tất cả các đối tượng API Kubernetes khác, ReplicaSet cần các trường `apiVersion`, `kind` và `metadata`.
Đối với ReplicaSet, `kind` luôn là ReplicaSet.

Khi control plane tạo các Pod mới cho một ReplicaSet, `.metadata.name` của
ReplicaSet là một phần cơ sở để đặt tên cho các Pod đó. Tên của ReplicaSet phải là một giá trị
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names)
hợp lệ, nhưng điều này có thể cho kết quả không mong muốn đối với hostname của Pod. Để đạt khả năng tương thích tốt nhất,
tên nên tuân theo các quy tắc chặt chẽ hơn của
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names).

ReplicaSet cũng cần một [phần `.spec`](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md#spec-and-status).

### Pod Template

`.spec.template` là một [pod template](/docs/concepts/workloads/pods/#pod-templates), cũng bắt buộc phải có label.
Trong ví dụ `frontend.yaml` của chúng ta có một label: `tier: frontend`.
Hãy cẩn thận để không trùng với selector của các controller khác, kẻo chúng cố gắng tiếp nhận Pod này.

Đối với trường [restart policy](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) của template,
`.spec.template.spec.restartPolicy`, giá trị duy nhất được phép là `Always`, cũng là giá trị mặc định.

### Pod Selector

Trường `.spec.selector` là một [label selector](/docs/concepts/overview/working-with-objects/labels/). Như đã thảo luận
[ở trên](#how-a-replicaset-works), đây là các label dùng để xác định những Pod có thể được tiếp nhận. Trong ví dụ
`frontend.yaml` của chúng ta, selector là:

```yaml
matchLabels:
  tier: frontend
```

Trong ReplicaSet, `.spec.template.metadata.labels` phải khớp với `spec.selector`, nếu không nó sẽ
bị API từ chối.

{{< note >}}
Đối với 2 ReplicaSet chỉ định cùng một `.spec.selector` nhưng khác các trường
`.spec.template.metadata.labels` và `.spec.template.spec`, mỗi ReplicaSet sẽ bỏ qua các
Pod do ReplicaSet kia tạo ra.
{{< /note >}}

### Replicas

Bạn có thể chỉ định số lượng Pod chạy đồng thời bằng cách đặt `.spec.replicas`. ReplicaSet sẽ tạo/xóa
các Pod của nó để khớp với con số này.

Nếu bạn không chỉ định `.spec.replicas`, giá trị mặc định là 1.

## Làm việc với ReplicaSet

### Xóa một ReplicaSet và các Pod của nó

Để xóa một ReplicaSet và tất cả các Pod của nó, hãy dùng
[`kubectl delete`](/docs/reference/generated/kubectl/kubectl-commands#delete).
[Garbage collector](/docs/concepts/architecture/garbage-collection/) mặc định sẽ tự động xóa tất cả
các Pod phụ thuộc.

Khi sử dụng REST API hoặc thư viện `client-go`, bạn phải đặt `propagationPolicy` thành
`Background` hoặc `Foreground` trong tùy chọn `-d`. Ví dụ:

```shell
kubectl proxy --port=8080
curl -X DELETE  'localhost:8080/apis/apps/v1/namespaces/default/replicasets/frontend' \
  -d '{"kind":"DeleteOptions","apiVersion":"v1","propagationPolicy":"Foreground"}' \
  -H "Content-Type: application/json"
```

### Chỉ xóa ReplicaSet

Bạn có thể xóa một ReplicaSet mà không ảnh hưởng đến bất kỳ Pod nào của nó bằng cách dùng
[`kubectl delete`](/docs/reference/generated/kubectl/kubectl-commands#delete)
với tùy chọn `--cascade=orphan`.
Khi sử dụng REST API hoặc thư viện `client-go`, bạn phải đặt `propagationPolicy` thành `Orphan`.
Ví dụ:

```shell
kubectl proxy --port=8080
curl -X DELETE  'localhost:8080/apis/apps/v1/namespaces/default/replicasets/frontend' \
  -d '{"kind":"DeleteOptions","apiVersion":"v1","propagationPolicy":"Orphan"}' \
  -H "Content-Type: application/json"
```

Sau khi ReplicaSet gốc bị xóa, bạn có thể tạo một ReplicaSet mới để thay thế nó. Miễn là
`.spec.selector` cũ và mới giống nhau, ReplicaSet mới sẽ tiếp nhận các Pod cũ.
Tuy nhiên, nó sẽ không nỗ lực làm cho các Pod hiện có khớp với một pod template mới, khác.
Để cập nhật các Pod lên spec mới một cách có kiểm soát, hãy dùng
[Deployment](/docs/concepts/workloads/controllers/deployment/#creating-a-deployment), vì
ReplicaSet không hỗ trợ trực tiếp rolling update.

### Các Pod đang bị chấm dứt

{{< feature-state feature_gate_name="DeploymentReplicaSetTerminatingReplicas" >}}

Bạn có thể bật tính năng này bằng cách đặt
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `DeploymentReplicaSetTerminatingReplicas`
trên [API server](/docs/reference/command-line-tools-reference/kube-apiserver/)
và trên [kube-controller-manager](/docs/reference/command-line-tools-reference/kube-controller-manager/)

Các Pod chuyển sang trạng thái đang bị chấm dứt do bị xóa hoặc scale down có thể mất nhiều thời gian để kết thúc, và có thể tiêu thụ
thêm tài nguyên trong khoảng thời gian đó. Do đó, tổng số tất cả các Pod có thể tạm thời vượt quá
`.spec.replicas`. Bạn có thể theo dõi các Pod đang bị chấm dứt bằng trường `.status.terminatingReplicas` của ReplicaSet.

### Tách các Pod khỏi một ReplicaSet

Bạn có thể loại bỏ các Pod khỏi một ReplicaSet bằng cách thay đổi label của chúng. Kỹ thuật này có thể được dùng để đưa các Pod
ra khỏi dịch vụ nhằm gỡ lỗi, khôi phục dữ liệu, v.v. Các Pod bị loại bỏ theo cách này sẽ được thay thế tự động (
với điều kiện số lượng bản sao cũng không bị thay đổi).

### Scale một ReplicaSet

Có thể dễ dàng scale up hoặc scale down một ReplicaSet bằng cách cập nhật trường `.spec.replicas`. Controller của ReplicaSet
đảm bảo rằng một số lượng mong muốn các Pod có label selector khớp luôn sẵn sàng và hoạt động.

Khi scale down, controller của ReplicaSet chọn Pod nào để xóa bằng cách sắp xếp các Pod hiện có
để ưu tiên scale down các Pod theo thuật toán chung sau:

1. Các Pod đang Pending (và không thể lên lịch) được scale down trước
1. Nếu annotation `controller.kubernetes.io/pod-deletion-cost` được đặt, thì
   Pod có giá trị thấp hơn sẽ đứng trước.
1. Các Pod trên node có nhiều bản sao hơn đứng trước các Pod trên node có ít bản sao hơn.
1. Nếu thời gian tạo của các Pod khác nhau, Pod được tạo gần đây hơn
   đứng trước Pod cũ hơn (thời gian tạo được gom nhóm theo thang log số nguyên).

Nếu tất cả các tiêu chí trên đều khớp, việc chọn sẽ là ngẫu nhiên.

### Chi phí xóa Pod

{{< feature-state for_k8s_version="v1.22" state="beta" >}}

Bằng cách sử dụng annotation [`controller.kubernetes.io/pod-deletion-cost`](/docs/reference/labels-annotations-taints/#pod-deletion-cost),
người dùng có thể đặt ưu tiên về việc Pod nào được xóa trước khi scale down một ReplicaSet.

Annotation này cần được đặt trên Pod, với phạm vi giá trị là [-2147483648, 2147483647]. Nó biểu thị chi phí
xóa một Pod so với các Pod khác thuộc cùng ReplicaSet. Các Pod có chi phí xóa
thấp hơn sẽ được ưu tiên xóa trước các Pod có chi phí xóa cao hơn.

Giá trị ngầm định của annotation này đối với các Pod không đặt nó là 0; cho phép dùng giá trị âm.
Các giá trị không hợp lệ sẽ bị API server từ chối.

Tính năng này ở mức beta và được bật theo mặc định. Bạn có thể tắt nó bằng
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/)
`PodDeletionCost` ở cả kube-apiserver và kube-controller-manager.

{{< note >}}
- Annotation này được tôn trọng theo cơ chế nỗ lực tối đa (best-effort), nên không đảm bảo bất kỳ thứ tự xóa Pod nào.
- Người dùng nên tránh cập nhật annotation này thường xuyên, chẳng hạn cập nhật dựa trên giá trị của một metric,
  vì làm vậy sẽ tạo ra một lượng lớn các lần cập nhật Pod trên apiserver.
  {{< /note >}}

#### Ví dụ về trường hợp sử dụng

Các Pod khác nhau của một ứng dụng có thể có mức sử dụng khác nhau. Khi scale down, ứng dụng
có thể muốn loại bỏ các Pod có mức sử dụng thấp hơn. Để tránh cập nhật Pod thường xuyên, ứng dụng
nên cập nhật `controller.kubernetes.io/pod-deletion-cost` một lần trước khi thực hiện scale down (đặt
annotation thành một giá trị tỷ lệ với mức sử dụng của Pod). Cách này hiệu quả khi chính ứng dụng
kiểm soát việc scale down; ví dụ, Pod driver của một Spark deployment.

### ReplicaSet làm đối tượng đích của Horizontal Pod Autoscaler

ReplicaSet cũng có thể là đối tượng đích của
[Horizontal Pod Autoscaler (HPA)](/docs/tasks/run-application/horizontal-pod-autoscale/). Nghĩa là,
một ReplicaSet có thể được HPA tự động scale. Dưới đây là một ví dụ về HPA nhắm tới
ReplicaSet mà chúng ta đã tạo trong ví dụ trước.

{{% code_sample file="controllers/hpa-rs.yaml" %}}

Lưu manifest này vào `hpa-rs.yaml` và gửi nó tới một cluster Kubernetes sẽ
tạo ra HPA được định nghĩa, HPA này tự động scale ReplicaSet đích dựa trên mức sử dụng CPU
của các Pod bản sao.

```shell
kubectl apply -f https://k8s.io/examples/controllers/hpa-rs.yaml
```

Ngoài ra, bạn có thể dùng lệnh `kubectl autoscale` để đạt kết quả tương tự
(và dễ hơn!)

```shell
kubectl autoscale rs frontend --max=10 --min=3 --cpu=50%
```

## Các lựa chọn thay thế cho ReplicaSet

### Deployment (khuyến nghị)

[`Deployment`](/docs/concepts/workloads/controllers/deployment/) là một đối tượng có thể sở hữu các ReplicaSet và cập nhật
chúng cùng các Pod của chúng thông qua rolling update dạng khai báo, phía server.
Mặc dù ReplicaSet có thể được dùng độc lập, ngày nay chúng chủ yếu được Deployment sử dụng như một cơ chế để điều phối việc tạo, xóa và
cập nhật Pod. Khi bạn dùng Deployment, bạn không cần lo lắng về việc quản lý các ReplicaSet mà
chúng tạo ra. Deployment sở hữu và quản lý các ReplicaSet của mình.
Do đó, nên dùng Deployment khi bạn muốn dùng ReplicaSet.

### Pod trần (Bare Pod)

Khác với trường hợp người dùng trực tiếp tạo Pod, ReplicaSet thay thế các Pod bị xóa hoặc
bị chấm dứt vì bất kỳ lý do nào, chẳng hạn như khi node gặp sự cố hoặc khi bảo trì node gây gián đoạn,
ví dụ nâng cấp kernel. Vì lý do này, chúng tôi khuyến nghị bạn dùng ReplicaSet ngay cả khi
ứng dụng của bạn chỉ cần một Pod duy nhất. Hãy hình dung nó tương tự như một trình giám sát tiến trình (process supervisor), chỉ khác là nó
giám sát nhiều Pod trên nhiều node thay vì các tiến trình riêng lẻ trên một node. ReplicaSet
ủy thác việc khởi động lại container cục bộ cho một agent nào đó trên node, chẳng hạn Kubelet.

### Job

Hãy dùng [`Job`](/docs/concepts/workloads/controllers/job/) thay vì ReplicaSet cho các Pod được
kỳ vọng sẽ tự kết thúc (tức là các batch job).

### DaemonSet

Hãy dùng [`DaemonSet`](/docs/concepts/workloads/controllers/daemonset/) thay vì ReplicaSet cho các Pod cung cấp
chức năng ở cấp máy, chẳng hạn giám sát máy hoặc ghi log máy. Các Pod này có vòng đời gắn
với vòng đời của máy: Pod cần chạy trên máy trước khi các Pod khác khởi động, và
có thể chấm dứt an toàn khi máy sẵn sàng để khởi động lại/tắt.

### ReplicationController

ReplicaSet là phiên bản kế nhiệm của [ReplicationController](/docs/concepts/workloads/controllers/replicationcontroller/).
Hai loại này phục vụ cùng một mục đích và hoạt động tương tự nhau, ngoại trừ việc ReplicationController không hỗ trợ các yêu cầu selector
dựa trên tập hợp (set-based) như mô tả trong [hướng dẫn label cho người dùng](/docs/concepts/overview/working-with-objects/labels/#label-selectors).
Do đó, ReplicaSet được ưu tiên hơn ReplicationController

## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods).
* Tìm hiểu về [Deployment](/docs/concepts/workloads/controllers/deployment/).
* [Chạy một ứng dụng không trạng thái bằng Deployment](/docs/tasks/run-application/run-stateless-application-deployment/),
  vốn dựa vào ReplicaSet để hoạt động.
* `ReplicaSet` là một tài nguyên cấp cao nhất trong Kubernetes REST API.
  Hãy đọc định nghĩa đối tượng {{< api-reference page="apps/replica-set-v1" >}}
  để hiểu API dành cho replica set.
* Đọc về [PodDisruptionBudget](/docs/concepts/workloads/pods/disruptions/) và cách
  bạn có thể dùng nó để quản lý tính sẵn sàng của ứng dụng trong thời gian xảy ra gián đoạn.
