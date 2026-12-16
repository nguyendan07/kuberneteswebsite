---
title: ReplicationController
api_metadata:
- apiVersion: "v1"
  kind: "ReplicationController"
content_type: concept
weight: 90
description: >-
  API cũ (legacy) để quản lý các workload có thể scale theo chiều ngang.
  Đã được thay thế bởi các API Deployment và ReplicaSet.
---

<!-- overview -->

{{< note >}}
Hiện nay, [`Deployment`](/docs/concepts/workloads/controllers/deployment/) cấu hình một [`ReplicaSet`](/docs/concepts/workloads/controllers/replicaset/) là cách được khuyến nghị để thiết lập việc nhân bản.
{{< /note >}}

Một _ReplicationController_ đảm bảo rằng một số lượng bản sao Pod được chỉ định luôn chạy tại
mọi thời điểm. Nói cách khác, ReplicationController đảm bảo một Pod hoặc một tập Pod đồng nhất
luôn hoạt động và sẵn sàng.

<!-- body -->

## Cách ReplicationController hoạt động

Nếu có quá nhiều Pod, ReplicationController sẽ chấm dứt các Pod dư. Nếu có quá ít,
ReplicationController sẽ khởi động thêm Pod. Không giống các Pod tạo thủ công, các Pod do
ReplicationController duy trì sẽ được tự động thay thế nếu chúng bị lỗi, bị xóa hoặc bị chấm dứt.
Ví dụ, các Pod của bạn được tạo lại trên một node sau khi bảo trì gây gián đoạn, chẳng hạn nâng cấp kernel.
Vì lý do này, bạn nên dùng ReplicationController ngay cả khi ứng dụng của bạn
chỉ cần một Pod. ReplicationController tương tự một process supervisor,
nhưng thay vì giám sát từng tiến trình riêng lẻ trên một node, ReplicationController giám sát nhiều Pod
trên nhiều node.

ReplicationController thường được viết tắt là "rc" trong thảo luận, và là lối tắt trong
các lệnh kubectl.

Một trường hợp đơn giản là tạo một đối tượng ReplicationController để chạy đáng tin cậy một thực thể của
một Pod vô thời hạn. Một trường hợp phức tạp hơn là chạy nhiều bản sao giống hệt nhau của một
service được nhân bản, chẳng hạn các web server.

## Chạy một ReplicationController ví dụ

Cấu hình ReplicationController ví dụ này chạy ba bản sao của web server nginx.

{{% code_sample file="controllers/replication.yaml" %}}

Chạy job ví dụ bằng cách tải tệp ví dụ xuống rồi chạy lệnh sau:

```shell
kubectl apply -f https://k8s.io/examples/controllers/replication.yaml
```

Đầu ra tương tự như sau:

```
replicationcontroller/nginx created
```

Kiểm tra trạng thái của ReplicationController bằng lệnh sau:

```shell
kubectl describe replicationcontrollers/nginx
```

Đầu ra tương tự như sau:

```
Name:        nginx
Namespace:   default
Selector:    app=nginx
Labels:      app=nginx
Annotations:    <none>
Replicas:    3 current / 3 desired
Pods Status: 0 Running / 3 Waiting / 0 Succeeded / 0 Failed
Pod Template:
  Labels:       app=nginx
  Containers:
   nginx:
    Image:              nginx
    Port:               80/TCP
    Environment:        <none>
    Mounts:             <none>
  Volumes:              <none>
Events:
  FirstSeen       LastSeen     Count    From                        SubobjectPath    Type      Reason              Message
  ---------       --------     -----    ----                        -------------    ----      ------              -------
  20s             20s          1        {replication-controller }                    Normal    SuccessfulCreate    Created pod: nginx-qrm3m
  20s             20s          1        {replication-controller }                    Normal    SuccessfulCreate    Created pod: nginx-3ntk0
  20s             20s          1        {replication-controller }                    Normal    SuccessfulCreate    Created pod: nginx-4ok8v
```

Ở đây, ba Pod được tạo, nhưng chưa Pod nào chạy, có thể vì image đang được kéo về.
Một lúc sau, cùng lệnh đó có thể cho kết quả:

```shell
Pods Status:    3 Running / 0 Waiting / 0 Succeeded / 0 Failed
```

Để liệt kê tất cả các Pod thuộc về ReplicationController dưới dạng máy có thể đọc được, bạn có thể dùng lệnh như sau:

```shell
pods=$(kubectl get pods --selector=app=nginx --output=jsonpath={.items..metadata.name})
echo $pods
```

Đầu ra tương tự như sau:

```
nginx-3ntk0 nginx-4ok8v nginx-qrm3m
```

Ở đây, selector giống với selector của ReplicationController (thấy trong đầu ra của
`kubectl describe`), và ở dạng khác trong `replication.yaml`. Tùy chọn `--output=jsonpath`
chỉ định một biểu thức lấy tên từ mỗi Pod trong danh sách trả về.

## Viết Manifest cho ReplicationController

Như với mọi cấu hình Kubernetes khác, một ReplicationController cần các trường `apiVersion`, `kind` và `metadata`.

Khi control plane tạo các Pod mới cho một ReplicationController, `.metadata.name` của
ReplicationController là một phần cơ sở để đặt tên cho các Pod đó. Tên của một ReplicationController phải là một giá trị
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names)
hợp lệ, nhưng điều này có thể cho kết quả không mong muốn với hostname của Pod. Để tương thích tốt nhất,
tên nên tuân theo các quy tắc chặt chẽ hơn của
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names).

Để biết thông tin chung về cách làm việc với tệp cấu hình, xem [quản lý đối tượng](/docs/concepts/overview/working-with-objects/object-management/).

Một ReplicationController cũng cần một [phần `.spec`](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md#spec-and-status).

### Pod Template

`.spec.template` là trường bắt buộc duy nhất của `.spec`.

`.spec.template` là một [Pod template](/docs/concepts/workloads/pods/#pod-templates). Nó có schema giống hệt một {{< glossary_tooltip text="Pod" term_id="pod" >}}, ngoại trừ việc nó được lồng vào trong và không có `apiVersion` hay `kind`.

Ngoài các trường bắt buộc của một Pod, Pod template trong ReplicationController phải chỉ định
các label phù hợp và một restart policy phù hợp. Với label, hãy đảm bảo không trùng lặp với các controller khác. Xem [Pod selector](#pod-selector).

Chỉ cho phép [`.spec.template.spec.restartPolicy`](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) bằng `Always`, đây cũng là giá trị mặc định nếu không chỉ định.

Với việc khởi động lại container cục bộ, ReplicationController ủy quyền cho một agent trên node,
ví dụ [kubelet](/docs/reference/command-line-tools-reference/kubelet/).

### Label trên ReplicationController

Bản thân ReplicationController có thể có label (`.metadata.labels`). Thông thường, bạn
sẽ đặt chúng giống `.spec.template.metadata.labels`; nếu `.metadata.labels` không được chỉ định
thì nó mặc định là `.spec.template.metadata.labels`. Tuy nhiên, chúng được phép
khác nhau, và `.metadata.labels` không ảnh hưởng đến hành vi của ReplicationController.

### Pod Selector {#pod-selector}

Trường `.spec.selector` là một [label selector](/docs/concepts/overview/working-with-objects/labels/#label-selectors). Một ReplicationController
quản lý tất cả các Pod có label khớp với selector. Nó không phân biệt
giữa các Pod do nó tạo hoặc xóa với các Pod do người hay tiến trình khác tạo hoặc
xóa. Điều này cho phép thay thế ReplicationController mà không ảnh hưởng đến các Pod đang chạy.

Nếu được chỉ định, `.spec.template.metadata.labels` phải bằng `.spec.selector`, nếu không nó sẽ
bị API từ chối. Nếu `.spec.selector` không được chỉ định, nó sẽ mặc định là
`.spec.template.metadata.labels`.

Ngoài ra, bạn thường không nên tạo bất kỳ Pod nào có label khớp với selector này, dù trực tiếp, bằng
một ReplicationController khác, hay bằng một controller khác như Job. Nếu làm vậy,
ReplicationController sẽ cho rằng nó đã tạo ra các Pod kia. Kubernetes không ngăn
bạn làm điều này.

Nếu cuối cùng bạn có nhiều controller với các selector chồng lấn nhau, bạn
sẽ phải tự quản lý việc xóa (xem [bên dưới](#working-with-replicationcontrollers)).

### Nhiều bản sao

Bạn có thể chỉ định số Pod chạy đồng thời bằng cách đặt `.spec.replicas` thành số
Pod bạn muốn chạy đồng thời. Số Pod đang chạy tại một thời điểm có thể cao hơn
hoặc thấp hơn, chẳng hạn khi số bản sao vừa được tăng hoặc giảm, hoặc khi một Pod đang được
tắt êm (graceful shutdown) và một Pod thay thế khởi động sớm.

Nếu bạn không chỉ định `.spec.replicas`, giá trị mặc định là 1.

## Làm việc với ReplicationController {#working-with-replicationcontrollers}

### Xóa ReplicationController và các Pod của nó

Để xóa một ReplicationController và tất cả Pod của nó, dùng [`kubectl
delete`](/docs/reference/generated/kubectl/kubectl-commands#delete). Kubectl sẽ scale ReplicationController về 0 và đợi
nó xóa từng Pod trước khi xóa chính ReplicationController. Nếu lệnh kubectl
này bị gián đoạn, có thể khởi động lại nó.

Khi dùng REST API hoặc [client library](/docs/reference/using-api/client-libraries), bạn cần thực hiện các bước một cách tường minh (scale số bản sao về
0, đợi các Pod bị xóa, rồi xóa ReplicationController).

### Chỉ xóa ReplicationController

Bạn có thể xóa một ReplicationController mà không ảnh hưởng đến bất kỳ Pod nào của nó.

Với kubectl, chỉ định tùy chọn `--cascade=orphan` cho [`kubectl delete`](/docs/reference/generated/kubectl/kubectl-commands#delete).

Khi dùng REST API hoặc [client library](/docs/reference/using-api/client-libraries), bạn có thể xóa đối tượng ReplicationController.

Sau khi bản gốc bị xóa, bạn có thể tạo một ReplicationController mới để thay thế. Miễn
là `.spec.selector` cũ và mới giống nhau, bản mới sẽ nhận các Pod cũ.
Tuy nhiên, nó sẽ không nỗ lực làm cho các Pod hiện có khớp với một Pod template mới, khác đi.
Để cập nhật các Pod lên spec mới một cách có kiểm soát, hãy dùng [rolling update](#rolling-updates).

### Tách Pod khỏi ReplicationController

Có thể loại các Pod khỏi tập đích của một ReplicationController bằng cách thay đổi label của chúng. Kỹ thuật này có thể dùng để gỡ Pod khỏi dịch vụ phục vụ nhằm gỡ lỗi và khôi phục dữ liệu. Các Pod bị loại theo cách này sẽ được tự động thay thế (giả sử số bản sao không bị thay đổi).

## Các mẫu sử dụng phổ biến

### Lập lịch lại (Rescheduling)

Như đã đề cập ở trên, dù bạn có 1 Pod muốn giữ chạy, hay 1000, ReplicationController sẽ đảm bảo số Pod được chỉ định tồn tại, ngay cả khi node hỏng hoặc Pod bị chấm dứt (ví dụ do hành động của một control agent khác).

### Scale

ReplicationController cho phép tăng hoặc giảm số bản sao, thủ công hoặc bởi một control agent autoscaling, bằng cách cập nhật trường `replicas`.

### Rolling update {#rolling-updates}

ReplicationController được thiết kế để hỗ trợ rolling update cho một service bằng cách thay từng Pod một.

Như được giải thích trong [#1353](https://issue.k8s.io/1353), cách tiếp cận được khuyến nghị là tạo một ReplicationController mới với 1 bản sao, scale controller mới (+1) và controller cũ (-1) từng bước một, rồi xóa controller cũ sau khi nó về 0 bản sao. Cách này cập nhật tập Pod một cách dễ dự đoán bất kể có lỗi bất ngờ nào.

Lý tưởng nhất, controller rolling update sẽ tính đến mức độ sẵn sàng (readiness) của ứng dụng, và đảm bảo có đủ số Pod đang phục vụ hiệu quả tại mọi thời điểm.

Hai ReplicationController cần tạo các Pod với ít nhất một label phân biệt, chẳng hạn image tag của container chính trong Pod, vì thường chính các cập nhật image là lý do để thực hiện rolling update.

### Nhiều release track

Ngoài việc chạy nhiều bản phát hành của một ứng dụng trong khi rolling update đang diễn ra, việc chạy nhiều bản phát hành trong một thời gian dài, thậm chí liên tục, bằng nhiều release track cũng là điều phổ biến. Các track được phân biệt bằng label.

Ví dụ, một service có thể nhắm tới tất cả Pod có `tier in (frontend), environment in (prod)`. Giả sử bạn có 10 Pod được nhân bản tạo nên tier này. Nhưng bạn muốn có thể chạy 'canary' một phiên bản mới của thành phần này. Bạn có thể thiết lập một ReplicationController với `replicas` đặt là 9 cho phần lớn các bản sao, với label `tier=frontend, environment=prod, track=stable`, và một ReplicationController khác với `replicas` đặt là 1 cho canary, với label `tier=frontend, environment=prod, track=canary`. Lúc này service bao phủ cả Pod canary và không phải canary. Nhưng bạn có thể thao tác riêng các ReplicationController để thử nghiệm, theo dõi kết quả, v.v.

### Dùng ReplicationController với Service

Nhiều ReplicationController có thể đứng sau một service duy nhất, để chẳng hạn một phần lưu lượng
đi tới phiên bản cũ, và một phần đi tới phiên bản mới.

Một ReplicationController sẽ không bao giờ tự chấm dứt, nhưng không được kỳ vọng sẽ tồn tại lâu như service. Service có thể gồm các Pod do nhiều ReplicationController điều khiển, và dự kiến nhiều ReplicationController có thể được tạo và hủy trong suốt vòng đời của một service (ví dụ để cập nhật các Pod chạy service). Cả bản thân service lẫn client của chúng đều không cần biết gì về các ReplicationController duy trì các Pod của service.

## Viết chương trình cho việc nhân bản

Các Pod do ReplicationController tạo ra được dự định là có thể thay thế cho nhau và giống nhau về mặt ngữ nghĩa, dù cấu hình của chúng có thể trở nên không đồng nhất theo thời gian. Điều này rõ ràng phù hợp với các server stateless được nhân bản, nhưng ReplicationController cũng có thể dùng để duy trì tính sẵn sàng của các ứng dụng master-elected, sharded và worker-pool. Những ứng dụng như vậy nên dùng các cơ chế phân công công việc động, chẳng hạn [hàng đợi công việc RabbitMQ](https://www.rabbitmq.com/tutorials/tutorial-two-python.html), thay vì tùy biến cấu hình tĩnh/một lần cho từng Pod, vốn bị coi là anti-pattern. Mọi tùy biến Pod được thực hiện, chẳng hạn tự động điều chỉnh kích thước tài nguyên theo chiều dọc (ví dụ CPU hoặc bộ nhớ), nên do một tiến trình controller trực tuyến khác thực hiện, tương tự như chính ReplicationController.

## Trách nhiệm của ReplicationController

ReplicationController đảm bảo số lượng Pod mong muốn khớp với label selector của nó và đang hoạt động. Hiện tại, chỉ các Pod đã chấm dứt bị loại khỏi số đếm của nó. Trong tương lai, [readiness](https://issue.k8s.io/620) và các thông tin khác từ hệ thống có thể được tính đến, chúng tôi có thể bổ sung thêm cách kiểm soát chính sách thay thế, và dự định phát ra các event mà client bên ngoài có thể dùng để triển khai các chính sách thay thế và/hoặc thu nhỏ phức tạp tùy ý.

ReplicationController sẽ mãi mãi bị giới hạn trong trách nhiệm hẹp này. Bản thân nó sẽ không thực hiện readiness probe hay liveness probe. Thay vì thực hiện autoscaling, nó được thiết kế để được điều khiển bởi một auto-scaler bên ngoài (như thảo luận trong [#492](https://issue.k8s.io/492)), thành phần này sẽ thay đổi trường `replicas` của nó. Chúng tôi sẽ không thêm các chính sách lập lịch (ví dụ [spreading](https://issue.k8s.io/367#issuecomment-48428019)) vào ReplicationController. Nó cũng không nên kiểm tra rằng các Pod được điều khiển khớp với template hiện được chỉ định, vì điều đó sẽ cản trở việc tự động điều chỉnh kích thước và các tiến trình tự động khác. Tương tự, thời hạn hoàn thành, phụ thuộc về thứ tự, mở rộng cấu hình và các tính năng khác thuộc về nơi khác. Chúng tôi thậm chí dự định tách riêng cơ chế tạo Pod hàng loạt ([#170](https://issue.k8s.io/170)).

ReplicationController được dự định là một primitive khối xây dựng có thể kết hợp. Chúng tôi kỳ vọng các API và/hoặc công cụ cấp cao hơn sẽ được xây dựng trên nó và các primitive bổ trợ khác để thuận tiện cho người dùng trong tương lai. Các thao tác "macro" hiện được kubectl hỗ trợ (run, scale) là các ví dụ proof-of-concept cho điều này. Chẳng hạn, ta có thể hình dung một thứ như [Asgard](https://netflixtechblog.com/asgard-web-based-cloud-management-and-deployment-2c9fc4e4d3a1) quản lý các ReplicationController, auto-scaler, service, chính sách lập lịch, canary, v.v.

## Đối tượng API

Replication controller là một resource cấp cao nhất trong Kubernetes REST API. Bạn có thể tìm thêm chi tiết về
đối tượng API tại:
[Đối tượng API ReplicationController](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#replicationcontroller-v1-core).

## Các lựa chọn thay thế cho ReplicationController

### ReplicaSet

[`ReplicaSet`](/docs/concepts/workloads/controllers/replicaset/) là ReplicationController thế hệ kế tiếp, hỗ trợ [label selector dựa trên tập hợp](/docs/concepts/overview/working-with-objects/labels/#set-based-requirement) mới.
Nó chủ yếu được [Deployment](/docs/concepts/workloads/controllers/deployment/) dùng như một cơ chế điều phối việc tạo, xóa và cập nhật Pod.
Lưu ý rằng chúng tôi khuyến nghị dùng Deployment thay vì dùng trực tiếp ReplicaSet, trừ khi bạn cần điều phối cập nhật tùy chỉnh hoặc hoàn toàn không cần cập nhật.

### Deployment (Khuyến nghị)

[`Deployment`](/docs/concepts/workloads/controllers/deployment/) là một đối tượng API cấp cao hơn, cập nhật các ReplicaSet bên dưới và các Pod của chúng. Nên dùng Deployment nếu bạn muốn có chức năng rolling update, vì chúng mang tính khai báo, chạy phía server và có thêm các tính năng bổ sung.

### Pod trần (Bare Pod)

Không giống trường hợp người dùng tự tạo trực tiếp các Pod, ReplicationController thay thế các Pod bị xóa hoặc bị chấm dứt vì bất kỳ lý do gì, chẳng hạn khi node hỏng hoặc khi bảo trì node gây gián đoạn, ví dụ nâng cấp kernel. Vì lý do này, chúng tôi khuyến nghị bạn dùng ReplicationController ngay cả khi ứng dụng của bạn chỉ cần một Pod. Hãy nghĩ về nó tương tự một process supervisor, chỉ khác là nó giám sát nhiều Pod trên nhiều node thay vì từng tiến trình riêng lẻ trên một node. ReplicationController ủy quyền việc khởi động lại container cục bộ cho một agent nào đó trên node, chẳng hạn kubelet.

### Job

Dùng [`Job`](/docs/concepts/workloads/controllers/job/) thay vì ReplicationController cho các Pod được kỳ vọng sẽ tự kết thúc
(tức là các batch job).

### DaemonSet

Dùng [`DaemonSet`](/docs/concepts/workloads/controllers/daemonset/) thay vì ReplicationController cho các Pod cung cấp
chức năng cấp máy, chẳng hạn giám sát máy hoặc ghi log của máy. Những Pod này có vòng đời gắn với
vòng đời của máy: Pod cần chạy trên máy trước khi các Pod khác khởi động, và
có thể chấm dứt an toàn khi máy sẵn sàng để khởi động lại/tắt.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods).
* Tìm hiểu về [Deployment](/docs/concepts/workloads/controllers/deployment/), giải pháp thay thế
  cho ReplicationController.
* `ReplicationController` là một phần của Kubernetes REST API.
  Đọc định nghĩa đối tượng {{< api-reference page="core/replication-controller-v1" >}}
  để hiểu API dành cho replication controller.
