---
title: Vertical Pod Autoscaling
feature:
  title: Vertical scaling
  description: >
    Tự động điều chỉnh yêu cầu tài nguyên và giới hạn tài nguyên dựa trên mô hình sử dụng thực tế.
content_type: concept
weight: 70
math: true
---

<!-- overview -->

Trong Kubernetes, _VerticalPodAutoscaler_ tự động cập nhật một {{< glossary_tooltip text="tài nguyên" term_id="api-resource" >}}
quản lý workload (chẳng hạn một {{< glossary_tooltip text="Deployment" term_id="deployment" >}} hoặc
{{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}}), nhằm tự động điều chỉnh
[yêu cầu tài nguyên và giới hạn tài nguyên](/docs/concepts/configuration/manage-resources-containers/#requests-and-limits)
của {{< glossary_tooltip text="tài nguyên" term_id="infrastructure-resource" >}} hạ tầng cho khớp với mức sử dụng thực tế.

Vertical scaling nghĩa là khi nhu cầu tài nguyên tăng, ta phản ứng bằng cách cấp thêm tài nguyên (ví dụ: bộ nhớ hoặc CPU)
cho các {{< glossary_tooltip text="Pod" term_id="pod" >}} đang chạy của workload.
Cách này còn được gọi là _rightsizing_, hoặc đôi khi là _autopilot_.
Điều này khác với horizontal scaling, vốn trong Kubernetes có nghĩa là triển khai thêm Pod để phân tán tải.

Nếu mức sử dụng tài nguyên giảm xuống và yêu cầu tài nguyên của Pod cao hơn mức tối ưu,
VerticalPodAutoscaler sẽ yêu cầu tài nguyên workload (Deployment, StatefulSet hoặc tài nguyên tương tự khác)
điều chỉnh yêu cầu tài nguyên xuống lại, tránh lãng phí tài nguyên.

VerticalPodAutoscaler được triển khai dưới dạng một tài nguyên API của Kubernetes và một
{{< glossary_tooltip text="controller" term_id="controller" >}}.
Tài nguyên này quyết định hành vi của controller.
Controller vertical pod autoscaling, chạy trong data plane của Kubernetes,
định kỳ điều chỉnh yêu cầu tài nguyên và giới hạn tài nguyên của đối tượng đích (ví dụ: một Deployment)
dựa trên việc phân tích mức sử dụng tài nguyên trong quá khứ,
lượng tài nguyên sẵn có trong cluster, và các sự kiện thời gian thực như tình trạng hết bộ nhớ (out-of-memory, OOM).

<!-- body -->

## Đối tượng API

VerticalPodAutoscaler được định nghĩa dưới dạng {{< glossary_tooltip text="Custom Resource Definition" term_id="customresourcedefinition" >}} (CRD) trong Kubernetes. Khác với HorizontalPodAutoscaler vốn là một phần của API lõi Kubernetes, VPA phải được cài đặt riêng vào cluster của bạn.

Phiên bản API ổn định hiện tại là `autoscaling.k8s.io/v1`. Bạn có thể tìm thêm thông tin về cài đặt VPA và API của nó trong [kho GitHub của VPA](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler).

## VerticalPodAutoscaler hoạt động như thế nào?

{{< figure
  src="/images/docs/concepts/vpa-architecture.svg"
  alt="Kiến trúc Vertical Pod Autoscaling"
  class="diagram-large"
  caption="Hình 1. VerticalPodAutoscaler điều khiển yêu cầu tài nguyên và giới hạn tài nguyên của các Pod trong một Deployment"
>}}

<!-- https://mermaid-js.github.io/mermaid-live-editor/edit#pako:eNqlVG1P2zAQ_iuW-RpY0rVNG6RJpSkSH9hQuzFpLZo850o9nDiznQKj_PddYqcvMGmaSKXG53vuuefuHD9RrjKgCb3VrFyRs8-LguBjqh9uY1SWUnBmhSrIV6XvpGKZg9QPV4XVSkrQ8xRKqR5zKCx5R6Zj_JtZZmFZyRnYm11IqbL5lcrQP8ZgJgrQ3guFZ3b_OVgtuJlfujeZgV5vsawU89HVxYvNLBfGoNL59dWIjFqrSeRU3uwnWJfsO9fza9AWK5QoalRZZXAJmoynqQdr4CrHujIssubdsz2iKjOs1Hn9Gj0HVZDj4w_7ka-oa8BmZpUGQ6btdtN2s_FKW0pnNQHjFfA7Q5ZKE75ixS0g2Cs4kNaAJ2vBrSF18xH_pfEYIgpSSsZhszdMF7uzm_Ap_KrAIEEB9zXJph5CqwmXDeij85Gxhkb8ZjeUFzPynNgdWKMMWYuxu4746Lby16EXxU_gXg02TVWaA1kzWdU9-IuyRhEYp_wfpbZV3Au7Ip9KK3ImcSouCdLjGW7puWTGpLCslZKlkDI5Gp6Pe5NBYJDxDpKjaIK_1JvH9yKzqyQqHwKupNKt-_QFG9eZZ0t7o_5Z-ja29hA6xvPzdNjvv42RlaVnO-un8ej_q93j2_8MAn9gg92wsbH72dvjjx062G5r9O8D3268AY6uFn9KA7zxREYTqysIaA46Z7VJn-rABbUryGFBE1xmsGSVtAu6KJ4xrGTFN6XyNlKr6nZFkyWTBi0nPxUMb88txG1OMoGf9xbJ8K6ZPRZ8y9PUP1ZVYWkSdZs8NHmiDzSJOyedXhiGUe_9IIw63SigjzQZhCfhMO5FcTwcdgaDuPsc0N-NsPBkENf4MBr0O_1uNx4GFJrsl-6ub6785z9_1f9X -->

Kubernetes triển khai vertical pod autoscaling thông qua nhiều thành phần phối hợp với nhau và chạy gián đoạn (không phải một tiến trình liên tục). VPA gồm ba thành phần chính:

* _Recommender_, phân tích mức sử dụng tài nguyên và đưa ra các khuyến nghị.
* _Updater_, cập nhật yêu cầu tài nguyên của Pod bằng cách evict Pod hoặc sửa đổi Pod tại chỗ.
* Và webhook VPA _admission controller_, áp dụng các khuyến nghị tài nguyên cho các Pod mới hoặc được tạo lại.

Mỗi chu kỳ, Recommender truy vấn mức sử dụng tài nguyên của các Pod được mỗi định nghĩa VerticalPodAutoscaler nhắm tới. Recommender tìm tài nguyên đích được định nghĩa bởi `targetRef`, sau đó chọn các Pod dựa trên label trong `.spec.selector` của tài nguyên đích, và lấy các metric từ resource metrics API để phân tích mức tiêu thụ CPU và bộ nhớ thực tế.

Recommender phân tích cả dữ liệu sử dụng tài nguyên hiện tại và trong quá khứ (CPU và bộ nhớ) của từng Pod được VerticalPodAutoscaler nhắm tới. Nó xem xét:
- Mô hình tiêu thụ trong quá khứ theo thời gian để nhận diện xu hướng
- Mức sử dụng đỉnh và độ biến thiên để đảm bảo có đủ khoảng dự phòng (headroom)
- Các sự kiện hết bộ nhớ (OOM) và những sự cố khác liên quan đến tài nguyên

Dựa trên phân tích này, Recommender tính ra ba loại khuyến nghị:
- Khuyến nghị mục tiêu (target; tài nguyên tối ưu cho mức sử dụng thông thường)
- Cận dưới (lower bound; tài nguyên tối thiểu khả thi)
- Cận trên (upper bound; tài nguyên tối đa hợp lý).

Các khuyến nghị này được lưu trong trường `.status.recommendation` của tài nguyên VerticalPodAutoscaler.


Thành phần _updater_ theo dõi các tài nguyên VerticalPodAutoscaler và so sánh yêu cầu tài nguyên hiện tại của Pod với các khuyến nghị. Khi chênh lệch vượt ngưỡng đã cấu hình và chính sách cập nhật cho phép, updater có thể:

- Evict Pod, kích hoạt việc tạo lại Pod với yêu cầu tài nguyên mới (cách truyền thống)
- Cập nhật tài nguyên của Pod tại chỗ mà không cần evict, khi cluster hỗ trợ cập nhật tài nguyên Pod tại chỗ

Phương pháp được chọn phụ thuộc vào chế độ cập nhật đã cấu hình, khả năng của cluster và loại thay đổi tài nguyên cần thực hiện. Khi khả dụng, cập nhật tại chỗ tránh được việc gián đoạn Pod nhưng có thể bị giới hạn về những tài nguyên có thể sửa đổi. Updater tuân thủ các PodDisruptionBudget để giảm thiểu ảnh hưởng đến dịch vụ.

_Admission controller_ hoạt động như một mutating webhook chặn các yêu cầu tạo Pod. Nó
kiểm tra xem Pod có được một VerticalPodAutoscaler nhắm tới hay không và nếu có, áp dụng
yêu cầu tài nguyên và giới hạn tài nguyên được khuyến nghị trước khi Pod được tạo. Cụ thể hơn, admission controller dùng khuyến nghị Target trong phần `.status.recommendation` của tài nguyên VerticalPodAutoscaler làm yêu cầu tài nguyên mới. Admission controller đảm bảo các Pod mới khởi động với lượng tài nguyên được cấp phát có kích thước phù hợp, dù chúng được tạo trong lần triển khai ban đầu, sau khi bị updater evict, hay do các thao tác scale.

VerticalPodAutoscaler yêu cầu phải cài đặt một nguồn metric trong cluster, chẳng hạn {{< glossary_tooltip text="add-on" term_id="addons" >}} Metrics Server của Kubernetes.
Các thành phần VPA lấy metric từ API `metrics.k8s.io`. Metrics Server cần được khởi chạy riêng vì nó không được triển khai mặc định trong hầu hết các cluster. Để biết thêm về resource metric, xem [Metrics Server](/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/#metrics-server).

## Chế độ cập nhật

VerticalPodAutoscaler hỗ trợ nhiều _chế độ cập nhật_ khác nhau để kiểm soát cách thức và thời điểm
các khuyến nghị tài nguyên được áp dụng cho Pod của bạn. Bạn cấu hình chế độ cập nhật bằng
trường `updateMode` trong spec của VPA, dưới `updatePolicy`:

```yaml
---
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: my-app-vpa
spec:
  targetRef:
    apiVersion: "apps/v1"
    kind: Deployment
    name: my-app
  updatePolicy:
    updateMode: "Recreate"  # Off, Initial, Recreate, InPlaceOrRecreate, InPlace
```

### Off {#updateMode-Off}

Ở chế độ _Off_, VPA recommender vẫn phân tích mức sử dụng tài nguyên và tạo ra
các khuyến nghị, nhưng các khuyến nghị này không được tự động áp dụng cho Pod.
Các khuyến nghị chỉ được lưu trong trường `.status` của đối tượng VPA.

Bạn có thể dùng một công cụ như `kubectl` để xem `.status` và các khuyến nghị trong đó.

### Initial {#updateMode-Initial}

Ở chế độ _Initial_, VPA chỉ đặt yêu cầu tài nguyên khi Pod được tạo lần đầu. Nó không cập nhật tài nguyên của các Pod đang chạy, kể cả khi các khuyến nghị thay đổi theo thời gian. Các khuyến nghị chỉ được áp dụng trong lúc tạo Pod.

### Recreate {#updateMode-Recreate}

Ở chế độ _Recreate_, VPA chủ động quản lý tài nguyên của Pod bằng cách evict Pod khi yêu cầu tài nguyên hiện tại
khác biệt đáng kể so với các khuyến nghị. Khi một Pod bị evict, controller của workload
(quản lý Deployment, StatefulSet, v.v.) tạo một Pod thay thế, và VPA admission
controller áp dụng yêu cầu tài nguyên đã cập nhật cho Pod mới.

### InPlaceOrRecreate {#updateMode-InPlaceOrRecreate}

Ở chế độ `InPlaceOrRecreate`, VPA cố gắng cập nhật yêu cầu tài nguyên và giới hạn tài nguyên của Pod mà không khởi động lại Pod khi có thể. Tuy nhiên, nếu không thể cập nhật tại chỗ cho một thay đổi tài nguyên cụ thể, VPA sẽ chuyển sang evict Pod
(tương tự chế độ `Recreate`) và để controller của workload tạo một Pod thay thế với tài nguyên đã cập nhật.

Ở chế độ này, updater áp dụng các khuyến nghị tại chỗ bằng tính năng [Resize Container Resources In-Place](/docs/tasks/configure-pod-container/resize-container-resources/).


### InPlace {#updateMode-InPlace}

Chế độ này có sẵn dưới dạng tính năng alpha trong VPA 1.7.0 và yêu cầu
Kubernetes 1.33 trở lên với feature gate `InPlacePodVerticalScaling` của cluster được bật,
cùng feature gate `InPlace` được bật trên updater và admission controller của VPA. Chế độ này dùng
tính năng [resize Pod tại chỗ](/docs/concepts/workloads/pods/pod-lifecycle/#pod-resize)
để áp dụng cập nhật mà không làm gián đoạn Pod.

Ở chế độ `InPlace`, VPA cố gắng cập nhật yêu cầu tài nguyên và giới hạn tài nguyên của Pod mà không
khởi động lại hay evict Pod. Khác với `InPlaceOrRecreate`, chế độ này **không bao giờ chuyển
sang evict**. Nếu không thể áp dụng một cập nhật tại chỗ (ví dụ vì
node không đủ dung lượng), VPA hoãn cập nhật đó và thử lại ở
vòng reconcile tiếp theo.

Để dùng chế độ `InPlace`, hãy bật feature gate `InPlace` trên cả updater
và admission controller của VPA:

```shell
--feature-gates=InPlace=true
```

Sau đó đặt `updateMode` thành `"InPlace"` trong spec VPA của bạn:

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: my-app-vpa
spec:
  targetRef:
    apiVersion: "apps/v1"
    kind: Deployment
    name: my-app
  updatePolicy:
    updateMode: "InPlace"
```

**Điểm khác biệt chính so với `InPlaceOrRecreate`:** Khi một lần resize bị hoãn, đang diễn ra
hoặc không khả thi, chế độ `InPlace` luôn chờ và thử lại — không bao giờ evict Pod,
bất kể bản cập nhật bị treo bao lâu.

### Auto (deprecated) {#updateMode-Auto}

{{< note >}}
Chế độ cập nhật `Auto` đã **deprecated từ VPA phiên bản 1.4.0**. Hãy dùng `Recreate` cho
các cập nhật dựa trên evict, hoặc `InPlaceOrRecreate` cho các cập nhật tại chỗ có dự phòng bằng evict.
{{< /note >}}

Chế độ `Auto` hiện là bí danh của chế độ `Recreate` và hoạt động giống hệt. Nó được đưa vào để cho phép mở rộng các chiến lược cập nhật tự động trong tương lai.

## Chính sách tài nguyên

Chính sách tài nguyên cho phép bạn tinh chỉnh cách VerticalPodAutoscaler tạo khuyến nghị và áp dụng cập nhật.
Bạn có thể đặt các giới hạn cho khuyến nghị tài nguyên, chỉ định tài nguyên nào cần quản lý, và cấu hình các chính sách khác nhau cho từng container trong một Pod.

Bạn định nghĩa chính sách tài nguyên trong trường `resourcePolicy` của spec VPA:

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: my-app-vpa
spec:
  targetRef:
    apiVersion: "apps/v1"
    kind: Deployment
    name: my-app
  updatePolicy:
    updateMode: "Recreate"
  resourcePolicy:
    containerPolicies:
    - containerName: "application"
      minAllowed:
        cpu: 100m
        memory: 128Mi
      maxAllowed:
        cpu: 2
        memory: 2Gi
      controlledResources:
      - cpu
      - memory
      controlledValues: RequestsAndLimits
```

#### minAllowed và maxAllowed

Các trường này đặt ranh giới cho khuyến nghị của VPA.
VPA sẽ không bao giờ khuyến nghị tài nguyên thấp hơn `minAllowed` hoặc cao hơn `maxAllowed`, ngay cả khi dữ liệu sử dụng thực tế gợi ý các giá trị khác.

#### controlledResources

Trường `controlledResources` chỉ định các loại tài nguyên mà VPA nên quản lý cho một container trong Pod.
Nếu không chỉ định, VPA mặc định quản lý cả CPU và bộ nhớ. Bạn có thể giới hạn VPA chỉ quản lý một số tài nguyên cụ thể.
Tên tài nguyên hợp lệ gồm `cpu` và `memory`.

### controlledValues

Trường `controlledValues` xác định VPA kiểm soát yêu cầu tài nguyên, giới hạn tài nguyên hay cả hai:

RequestsAndLimits
: VPA đặt cả yêu cầu lẫn giới hạn. Giới hạn được scale tỷ lệ theo yêu cầu dựa trên tỷ lệ yêu cầu-trên-giới hạn đã định nghĩa trong spec của Pod. Đây là chế độ mặc định.

RequestsOnly
: VPA chỉ đặt yêu cầu và giữ nguyên giới hạn. Giới hạn vẫn được tôn trọng và vẫn có thể gây throttling hoặc kill do hết bộ nhớ nếu mức sử dụng vượt quá giới hạn.

Xem [yêu cầu và giới hạn tài nguyên](/docs/concepts/configuration/manage-resources-containers/#requests-and-limits) để tìm hiểu thêm về hai khái niệm này.

## Tài nguyên LimitRange

Các thành phần admission controller và updater của VPA xử lý hậu kỳ các khuyến nghị để tuân thủ các ràng buộc được định nghĩa trong [LimitRange](/docs/concepts/policy/limit-range/). Các tài nguyên LimitRange có `type` là Pod và Container được kiểm tra trong cluster Kubernetes.

Ví dụ, nếu trường `max` trong tài nguyên LimitRange của Container bị vượt quá, cả hai thành phần VPA sẽ hạ giới hạn xuống giá trị định nghĩa trong trường `max`, và yêu cầu được giảm theo tỷ lệ để duy trì tỷ lệ yêu cầu-trên-giới hạn trong spec của Pod.

## {{% heading "whatsnext" %}}

Nếu bạn cấu hình autoscaling trong cluster của mình, bạn cũng có thể cân nhắc dùng
[node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)
để đảm bảo chạy đúng số lượng node.
Bạn cũng có thể đọc thêm về [Pod autoscaling _theo chiều ngang_ (horizontal)](/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/).
