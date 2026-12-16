---
title: Horizontal Pod Autoscaling
feature:
  title: Horizontal scaling
  description: >
    Scale ứng dụng của bạn lên hoặc xuống bằng một lệnh đơn giản, qua giao diện UI, hoặc tự động dựa trên mức sử dụng CPU.
content_type: concept
weight: 60
math: true
---

<!-- overview -->

Trong Kubernetes, một _HorizontalPodAutoscaler_ tự động cập nhật một tài nguyên workload (chẳng hạn
một {{< glossary_tooltip text="Deployment" term_id="deployment" >}} hoặc
{{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}}), với
mục tiêu tự động scale năng lực xử lý cho khớp với nhu cầu.

Horizontal scaling nghĩa là phản ứng trước tải tăng bằng cách triển khai thêm
các {{< glossary_tooltip text="Pod" term_id="pod" >}}.
Điều này khác với _vertical_ scaling, vốn trong Kubernetes có nghĩa là
cấp thêm tài nguyên (ví dụ: bộ nhớ hoặc CPU) cho các Pod đang
chạy của workload.

Nếu tải giảm và số lượng Pod vẫn cao hơn mức tối thiểu đã cấu hình,
HorizontalPodAutoscaler sẽ yêu cầu tài nguyên workload (Deployment, StatefulSet,
hoặc tài nguyên tương tự khác) scale giảm trở lại.

Horizontal pod autoscaling không áp dụng cho các đối tượng không thể scale (ví dụ:
một {{< glossary_tooltip text="DaemonSet" term_id="daemonset" >}}.)

HorizontalPodAutoscaler được triển khai dưới dạng một tài nguyên API của Kubernetes và một
{{< glossary_tooltip text="controller" term_id="controller" >}}.
Tài nguyên này quyết định hành vi của controller.
Controller horizontal pod autoscaling, chạy bên trong
{{< glossary_tooltip text="control plane" term_id="control-plane" >}} của Kubernetes, định kỳ điều chỉnh
số lượng bản sao mong muốn của đối tượng đích (ví dụ, một Deployment) cho khớp với các metric quan sát được, chẳng hạn mức sử dụng
CPU trung bình, mức sử dụng bộ nhớ trung bình, hoặc bất kỳ metric tùy chỉnh nào khác mà bạn chỉ định.

Có một [ví dụ hướng dẫn từng bước](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/) về việc sử dụng
horizontal pod autoscaling.

<!-- body -->

## HorizontalPodAutoscaler hoạt động như thế nào?

{{< mermaid >}}
graph BT

hpa[HorizontalPodAutoscaler] --> scale[Scale]

subgraph rc[Deployment]
    scale
end

scale -.-> pod1[Pod 1]
scale -.-> pod2[Pod 2]
scale -.-> pod3[Pod N]

classDef hpa fill:#D5A6BD,stroke:#1E1E1D,stroke-width:1px,color:#1E1E1D;
classDef rc fill:#F9CB9C,stroke:#1E1E1D,stroke-width:1px,color:#1E1E1D;
classDef scale fill:#B6D7A8,stroke:#1E1E1D,stroke-width:1px,color:#1E1E1D;
classDef pod fill:#9FC5E8,stroke:#1E1E1D,stroke-width:1px,color:#1E1E1D;
class hpa hpa;
class rc rc;
class scale scale;
class pod1,pod2,pod3 pod
{{< /mermaid >}}

Hình 1. HorizontalPodAutoscaler điều khiển quy mô của một Deployment và ReplicaSet của nó

Kubernetes triển khai horizontal pod autoscaling dưới dạng một vòng lặp điều khiển chạy ngắt quãng
(không phải một tiến trình liên tục). Khoảng thời gian giữa các lần chạy được đặt bởi tham số
`--horizontal-pod-autoscaler-sync-period` của
[`kube-controller-manager`](/docs/reference/command-line-tools-reference/kube-controller-manager/)
(và khoảng thời gian mặc định là 15 giây).

Một lần trong mỗi chu kỳ, controller manager truy vấn mức sử dụng tài nguyên so với các
metric được chỉ định trong định nghĩa của từng HorizontalPodAutoscaler. Controller manager
tìm tài nguyên đích được xác định bởi `scaleTargetRef`,
sau đó chọn các Pod dựa trên các label trong `.spec.selector` của tài nguyên đích,
và lấy các metric từ resource metrics API (đối với metric tài nguyên theo từng Pod),
hoặc từ custom metrics API (đối với tất cả các metric khác).

- Đối với metric tài nguyên theo từng Pod (như CPU), controller lấy các metric
  từ resource metrics API cho mỗi Pod được HorizontalPodAutoscaler nhắm tới.
  Sau đó, nếu có đặt giá trị mức sử dụng mục tiêu, controller tính giá trị
  mức sử dụng dưới dạng phần trăm của
  [yêu cầu tài nguyên](/docs/concepts/configuration/manage-resources-containers/#requests-and-limits)
  tương ứng của các container trong mỗi Pod. Nếu có đặt giá trị thô (raw) mục tiêu, các giá trị metric thô sẽ được dùng trực tiếp.
  Tiếp theo, controller lấy giá trị trung bình của mức sử dụng hoặc giá trị thô (tùy theo loại
  mục tiêu được chỉ định) trên tất cả các Pod được nhắm tới, và tạo ra một tỷ lệ dùng để scale
  số lượng bản sao mong muốn.

  Lưu ý rằng nếu một số container của Pod không đặt yêu cầu tài nguyên tương ứng,
  mức sử dụng CPU của Pod đó sẽ không được xác định và autoscaler sẽ
  không thực hiện hành động nào đối với metric đó. Xem phần [chi tiết thuật toán](#algorithm-details) bên dưới
  để biết thêm về cách thuật toán autoscaling hoạt động.

- Đối với metric tùy chỉnh theo từng Pod, controller hoạt động tương tự như với metric tài nguyên theo từng Pod,
  ngoại trừ việc nó làm việc với giá trị thô, không phải giá trị mức sử dụng.

- Đối với metric đối tượng và metric bên ngoài, chỉ một metric duy nhất được lấy, mô tả
  đối tượng đang xét. Metric này được so sánh với giá trị
  mục tiêu để tạo ra một tỷ lệ như trên. Trong phiên bản API `autoscaling/v2`,
  giá trị này có thể được chia cho số lượng Pod trước khi
  thực hiện phép so sánh.

Cách dùng phổ biến của HorizontalPodAutoscaler là cấu hình nó để lấy metric từ
các {{< glossary_tooltip text="aggregated API" term_id="aggregation-layer" >}}
(`metrics.k8s.io`, `custom.metrics.k8s.io`, hoặc `external.metrics.k8s.io`). API `metrics.k8s.io`
thường được cung cấp bởi một add-on có tên Metrics Server, cần được khởi chạy riêng.
Để biết thêm về các metric tài nguyên, xem
[Metrics Server](/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/#metrics-server).

[Hỗ trợ cho các metrics API](#support-for-metrics-apis) giải thích các đảm bảo về độ ổn định và trạng thái hỗ trợ của
những API khác nhau này.

Controller HorizontalPodAutoscaler truy cập các tài nguyên workload tương ứng có hỗ trợ scale (chẳng hạn Deployment
và StatefulSet). Mỗi tài nguyên này có một subresource tên `scale`, là giao diện cho phép bạn đặt động
số lượng bản sao và xem trạng thái hiện tại của từng tài nguyên.
Để biết thông tin chung về các subresource trong Kubernetes API, xem
[Các khái niệm về Kubernetes API](/docs/reference/using-api/api-concepts/).

### Chi tiết thuật toán {#algorithm-details}

Xét từ góc nhìn cơ bản nhất, controller HorizontalPodAutoscaler
hoạt động dựa trên tỷ lệ giữa giá trị metric mong muốn và giá trị
metric hiện tại:

```math
\begin{equation*}
desiredReplicas = ceil\left\lceil currentReplicas \times \frac{currentMetricValue}{desiredMetricValue} \right\rceil
\end{equation*}
```

Ví dụ, nếu giá trị metric hiện tại là `200m` và giá trị mong muốn
là `100m`, số lượng bản sao sẽ được nhân đôi, vì
\\( { 200.0 \div 100.0 } = 2.0 \\).  
Nếu giá trị hiện tại thay vào đó là `50m`, bạn sẽ giảm một nửa số
bản sao, vì \\( { 50.0 \div 100.0 } = 0.5 \\). Control plane bỏ qua mọi hành động
scale nếu tỷ lệ đủ gần 1.0 (trong phạm vi một
[ngưỡng dung sai có thể cấu hình](#tolerance), mặc định là 0.1).

Khi `targetAverageValue` hoặc `targetAverageUtilization` được chỉ định,
`currentMetricValue` được tính bằng cách lấy giá trị trung bình của metric đã cho
trên tất cả các Pod thuộc đối tượng đích scale của HorizontalPodAutoscaler.

Trước khi kiểm tra ngưỡng dung sai và quyết định các giá trị cuối cùng, control
plane còn xem xét có metric nào bị thiếu hay không, và có bao nhiêu Pod
đang ở trạng thái [`Ready`](/docs/concepts/workloads/pods/pod-lifecycle/#pod-conditions).
Đối với metric tài nguyên theo từng Pod, mọi Pod có đặt deletion timestamp
(các đối tượng có deletion timestamp đang trong quá trình bị tắt
/ xóa) đều bị bỏ qua, và mọi Pod bị lỗi (failed) đều bị loại.
Đối với metric bên ngoài và metric đối tượng, số lượng bản sao được tính dựa trên
số Pod đang Running và Ready; các Pod đang kết thúc (terminating) mà vẫn Ready
tiếp tục được tính vào tổng số đó.

Nếu một Pod cụ thể thiếu metric, nó được để sang một bên xử lý sau; các Pod
thiếu metric sẽ được dùng để điều chỉnh mức scale cuối cùng.

Khi scale theo CPU, nếu có Pod nào chưa sẵn sàng (vẫn đang
khởi tạo, hoặc có thể không khỏe mạnh) _hoặc_ điểm metric gần nhất của
Pod được ghi trước khi nó sẵn sàng, Pod đó cũng được để sang một bên.

Do các ràng buộc kỹ thuật, controller HorizontalPodAutoscaler
không thể xác định chính xác thời điểm đầu tiên một Pod sẵn sàng khi
quyết định có để sang một bên một số metric CPU hay không. Thay vào đó, nó
coi một Pod là "chưa sẵn sàng" nếu Pod chưa sẵn sàng và đã chuyển sang
sẵn sàng trong một khoảng thời gian ngắn, có thể cấu hình, kể từ khi nó khởi động.
Giá trị này được cấu hình bằng tùy chọn dòng lệnh `--horizontal-pod-autoscaler-initial-readiness-delay`,
và mặc định là 30 giây.
Khi một Pod đã sẵn sàng, controller coi mọi lần chuyển sang
sẵn sàng là lần đầu tiên nếu nó xảy ra trong một khoảng thời gian dài hơn, có thể cấu hình,
kể từ khi Pod khởi động. Giá trị này được cấu hình bằng tùy chọn dòng lệnh
`--horizontal-pod-autoscaler-cpu-initialization-period`,
và mặc định là 5 phút.

Tỷ lệ scale cơ sở \\( currentMetricValue \over desiredMetricValue \\) sau đó được
tính bằng các Pod còn lại, không bị để sang một bên hay bị loại ở trên.

Nếu có metric bị thiếu, control plane tính lại giá trị trung bình theo hướng
thận trọng hơn, giả định rằng các Pod đó đang dùng 100% giá trị mong muốn
trong trường hợp scale giảm, và 0% trong trường hợp scale tăng. Điều này làm giảm
biên độ của mọi lần scale có thể xảy ra.

Hơn nữa, nếu có các Pod chưa sẵn sàng, và workload lẽ ra sẽ
scale tăng nếu không tính đến metric bị thiếu hoặc các Pod chưa sẵn sàng,
controller thận trọng giả định rằng các Pod chưa sẵn sàng đang dùng 0%
metric mong muốn, làm giảm thêm biên độ của lần scale tăng.

Sau khi tính đến các Pod chưa sẵn sàng và metric bị thiếu,
controller tính lại tỷ lệ sử dụng. Nếu tỷ lệ mới đảo ngược hướng scale,
hoặc nằm trong ngưỡng dung sai, controller không thực hiện hành động scale nào.
Trong các trường hợp khác, tỷ lệ mới được dùng để quyết định mọi thay đổi về
số lượng Pod.

Lưu ý rằng giá trị _gốc_ của mức sử dụng trung bình được báo cáo
lại qua status của HorizontalPodAutoscaler, không tính đến các
Pod chưa sẵn sàng hay metric bị thiếu, ngay cả khi tỷ lệ sử dụng mới
được dùng.

Nếu một HorizontalPodAutoscaler chỉ định nhiều metric, phép
tính này được thực hiện cho từng metric, rồi số lượng bản sao mong muốn
lớn nhất được chọn. Nếu có metric nào không thể được chuyển
thành số lượng bản sao mong muốn (ví dụ do lỗi khi lấy metric
từ các metrics API) và các metric lấy được đề xuất scale giảm,
thì việc scale bị bỏ qua. Điều này có nghĩa là HPA vẫn có khả năng
scale tăng nếu một hoặc nhiều metric cho ra `desiredReplicas` lớn hơn
giá trị hiện tại.

Cuối cùng, ngay trước khi HPA scale đối tượng đích, khuyến nghị scale được ghi lại. Controller
xem xét tất cả các khuyến nghị trong một khoảng thời gian có thể cấu hình và chọn
khuyến nghị cao nhất trong khoảng đó. Bạn có thể cấu hình giá trị này bằng tùy chọn dòng lệnh
`--horizontal-pod-autoscaler-downscale-stabilization`, mặc định là 5 phút.
Điều này có nghĩa là việc scale giảm sẽ diễn ra dần dần, làm dịu tác động của
các giá trị metric dao động nhanh.

## Pod readiness và các metric autoscaling

Controller HorizontalPodAutoscaler (HPA) có hai tùy chọn dòng lệnh ảnh hưởng đến cách metric CPU được thu thập từ các Pod trong lúc khởi động:

1. `--horizontal-pod-autoscaler-cpu-initialization-period` (mặc định: 5 phút)

  Tùy chọn này xác định khoảng thời gian sau khi Pod khởi động mà trong đó **mức sử dụng CPU của Pod bị bỏ qua**, trừ khi:
    - Pod đang ở trạng thái `Ready` **và**
    - Mẫu metric được lấy hoàn toàn trong khoảng thời gian Pod ở trạng thái `Ready`.

  Tùy chọn dòng lệnh này giúp **loại trừ mức sử dụng CPU cao gây hiểu lầm** từ các Pod đang khởi tạo (ví dụ: ứng dụng Java đang warm up) khỏi các quyết định scale của HPA.

1. `--horizontal-pod-autoscaler-initial-readiness-delay` (mặc định: 30 giây)

  Tùy chọn này xác định một khoảng trễ ngắn sau khi Pod khởi động, trong đó controller HPA coi các Pod hiện đang `Unready` là vẫn đang khởi tạo, **ngay cả khi trước đó chúng đã chuyển sang `Ready` trong thoáng chốc**.

  Tùy chọn này được thiết kế để:
    - Tránh tính các Pod dao động nhanh giữa `Ready` và `Unready` trong lúc khởi động.
    - Đảm bảo tín hiệu readiness ban đầu ổn định trước khi HPA coi metric của chúng là hợp lệ.


Bạn chỉ có thể đặt các tùy chọn dòng lệnh này ở phạm vi toàn cluster.

### Các hành vi chính đối với Pod readiness {#pod-readiness-key-behaviors}

- Nếu một Pod đang `Ready` và duy trì `Ready`, nó có thể được tính là đang đóng góp metric ngay cả trong khoảng trễ.
- Nếu một Pod chuyển đổi nhanh giữa `Ready` và `Unready`, metric bị bỏ qua cho đến khi nó được coi là `Ready` ổn định.

### Thực hành tốt đối với Pod readiness {#pod-readiness-good-practices}

- Cấu hình một `startupProbe` không thành công cho đến khi mức sử dụng CPU cao qua đi, hoặc
- Đảm bảo `readinessProbe` của bạn chỉ báo `Ready` **sau khi** đợt tăng đột biến CPU lắng xuống, bằng cách dùng `initialDelaySeconds`.

Và lý tưởng nhất là cũng đặt `--horizontal-pod-autoscaler-cpu-initialization-period` để **bao trùm thời gian khởi động**.

## Đối tượng API

HorizontalPodAutoscaler là một API kind trong nhóm API `autoscaling`
của Kubernetes. Phiên bản ổn định hiện tại nằm ở phiên bản API
`autoscaling/v2`, có hỗ trợ scale theo bộ nhớ và metric tùy chỉnh. Các trường mới được thêm trong
`autoscaling/v2` được lưu giữ dưới dạng annotation khi làm việc với
`autoscaling/v1`.

Khi bạn tạo một đối tượng API HorizontalPodAutoscaler, hãy đảm bảo tên được chỉ định là một
[tên miền con DNS](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ.
Chi tiết hơn về đối tượng API có thể xem tại
[HorizontalPodAutoscaler Object](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#horizontalpodautoscaler-v2-autoscaling).

## Độ ổn định của quy mô workload {#flapping}

Khi quản lý quy mô của một nhóm bản sao bằng HorizontalPodAutoscaler,
số lượng bản sao có thể liên tục dao động thường xuyên do tính
động của các metric được đánh giá. Hiện tượng này đôi khi được gọi là _thrashing_,
hoặc _flapping_. Nó tương tự khái niệm _hysteresis_ trong điều khiển học.

## Autoscaling trong lúc rolling update

Kubernetes cho phép bạn thực hiện rolling update trên một Deployment. Trong
trường hợp đó, Deployment quản lý các ReplicaSet bên dưới giúp bạn.
Khi bạn cấu hình autoscaling cho một Deployment, bạn gắn một
HorizontalPodAutoscaler với một Deployment duy nhất. HorizontalPodAutoscaler
quản lý trường `replicas` của Deployment. Controller của Deployment chịu trách nhiệm
đặt `replicas` của các ReplicaSet bên dưới sao cho tổng của chúng bằng một
con số phù hợp trong suốt rollout và cả sau đó.

Nếu bạn thực hiện rolling update một StatefulSet có số lượng
bản sao được autoscale, StatefulSet trực tiếp quản lý tập Pod của nó (không có tài nguyên trung gian
tương tự ReplicaSet).

## Hỗ trợ metric tài nguyên {#support-for-resource-metrics}

Bất kỳ đối tượng đích nào của HPA cũng có thể được scale dựa trên mức sử dụng tài nguyên của các Pod trong đối tượng đích scale.
Khi định nghĩa Pod specification, các yêu cầu tài nguyên như `cpu` và `memory` nên
được chỉ định. Chúng được dùng để xác định mức sử dụng tài nguyên và được controller HPA
dùng để scale đối tượng đích lên hoặc xuống. Để dùng việc scale dựa trên mức sử dụng tài nguyên, hãy chỉ định một nguồn metric
như sau:

```yaml
type: Resource
resource:
  name: cpu
  target:
    type: Utilization
    averageUtilization: 60
```
Với metric này, controller HPA sẽ giữ mức sử dụng trung bình của các Pod trong đối tượng đích scale
ở mức 60%. Mức sử dụng là tỷ lệ giữa mức sử dụng hiện tại của tài nguyên và tài nguyên
được yêu cầu của Pod. Xem [Thuật toán](#algorithm-details) để biết thêm chi tiết về cách mức sử dụng
được tính và lấy trung bình.

{{< note >}}
Vì mức sử dụng tài nguyên của tất cả các container được cộng lại, tổng mức sử dụng của Pod có thể không
phản ánh chính xác mức sử dụng tài nguyên của từng container. Điều này có thể dẫn đến tình huống
một container riêng lẻ đang chạy với mức sử dụng cao mà HPA không scale out vì
tổng mức sử dụng của Pod vẫn nằm trong giới hạn chấp nhận được.
{{< /note >}}

### Metric tài nguyên theo container {#container-resource-metrics}

{{< feature-state feature_gate_name="HPAContainerMetrics" >}}

API HorizontalPodAutoscaler cũng hỗ trợ một nguồn metric theo container, trong đó HPA có thể theo dõi
mức sử dụng tài nguyên của từng container riêng lẻ trên một tập Pod, để scale tài nguyên đích.
Điều này cho phép bạn cấu hình ngưỡng scale cho những container quan trọng nhất trong một Pod cụ thể.
Ví dụ, nếu bạn có một ứng dụng web và một sidecar container cung cấp chức năng ghi log, bạn có thể scale dựa trên mức sử dụng
tài nguyên của ứng dụng web, bỏ qua sidecar container và mức sử dụng tài nguyên của nó.

Nếu bạn sửa tài nguyên đích để có Pod specification mới với một tập container khác,
bạn nên sửa HPA spec nếu container mới thêm đó cũng cần được dùng để
scale. Nếu container được chỉ định trong nguồn metric không có mặt hoặc chỉ có mặt ở một tập con
các Pod thì những Pod đó bị bỏ qua và khuyến nghị được tính lại. Xem [Thuật toán](#algorithm-details)
để biết thêm chi tiết về phép tính. Để dùng tài nguyên của container cho autoscaling, hãy định nghĩa một nguồn
metric như sau:

```yaml
type: ContainerResource
containerResource:
  name: cpu
  container: application
  target:
    type: Utilization
    averageUtilization: 60
```

Trong ví dụ trên, controller HPA scale đối tượng đích sao cho mức sử dụng cpu trung bình
trong container `application` của tất cả các Pod là 60%.

{{< note >}}
Nếu bạn đổi tên một container mà HorizontalPodAutoscaler đang theo dõi, bạn có thể
thực hiện thay đổi đó theo một thứ tự cụ thể để đảm bảo việc scale vẫn khả dụng và hiệu quả
trong khi thay đổi đang được áp dụng. Trước khi cập nhật tài nguyên định nghĩa container
(chẳng hạn một Deployment), bạn nên cập nhật HPA liên quan để theo dõi cả tên container mới và
tên cũ. Nhờ vậy, HPA có thể tính khuyến nghị scale
trong suốt quá trình cập nhật.

Sau khi bạn đã rollout việc đổi tên container lên tài nguyên workload, hãy dọn dẹp bằng cách xóa
tên container cũ khỏi HPA specification.
{{< /note >}}

## Scale theo metric tùy chỉnh {#scaling-on-custom-metrics}

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

(phiên bản API `autoscaling/v2beta2` trước đây cung cấp khả năng này dưới dạng tính năng beta)

Với điều kiện bạn dùng phiên bản API `autoscaling/v2`, bạn có thể cấu hình một HorizontalPodAutoscaler
để scale dựa trên một metric tùy chỉnh (không được tích hợp sẵn trong Kubernetes hay bất kỳ thành phần Kubernetes nào).
Controller HorizontalPodAutoscaler sau đó truy vấn các metric tùy chỉnh này từ
Kubernetes API.

Xem [Hỗ trợ cho các metrics API](#support-for-metrics-apis) để biết các yêu cầu.

## Scale theo nhiều metric

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

(phiên bản API `autoscaling/v2beta2` trước đây cung cấp khả năng này dưới dạng tính năng beta)

Với điều kiện bạn dùng phiên bản API `autoscaling/v2`, bạn có thể chỉ định nhiều metric để một
HorizontalPodAutoscaler scale theo. Khi đó, controller HorizontalPodAutoscaler đánh giá từng metric,
và đề xuất một quy mô mới dựa trên metric đó. HorizontalPodAutoscaler lấy quy mô lớn nhất
được đề xuất cho từng metric và đặt workload về kích thước đó (với điều kiện nó không vượt quá
mức tối đa tổng thể mà bạn đã cấu hình).

## Hỗ trợ cho các metrics API {#support-for-metrics-apis}

Theo mặc định, controller HorizontalPodAutoscaler lấy metric từ một loạt API.
Để có thể truy cập các API này, quản trị viên cluster phải đảm bảo rằng:

- [API aggregation layer](/docs/tasks/extend-kubernetes/configure-aggregation-layer/) đã được bật.

- Các API tương ứng đã được đăng ký:

  - Đối với metric tài nguyên, đó là [API](/docs/reference/external-api/metrics.v1beta1/) `metrics.k8s.io`,
    thường được cung cấp bởi [metrics-server](https://github.com/kubernetes-sigs/metrics-server).
    Nó có thể được khởi chạy như một add-on của cluster.

    {{< note >}}
    HorizontalPodAutoscaler hiện hỗ trợ API `metrics.k8s.io/v1beta1`
    cho metric tài nguyên. Nó chưa hỗ trợ `metrics.k8s.io/v1`.
    {{< /note >}}

  - Đối với metric tùy chỉnh, đó là [API](/docs/reference/external-api/custom-metrics.v1beta2/) `custom.metrics.k8s.io`.
    API này được cung cấp bởi các API server "adapter" do các nhà cung cấp giải pháp metrics phát hành.
    Hãy kiểm tra với metrics pipeline của bạn xem có sẵn một Kubernetes metrics adapter hay không.

  - Đối với metric bên ngoài, đó là [API](/docs/reference/external-api/external-metrics.v1beta1/) `external.metrics.k8s.io`.
    API này có thể được cung cấp bởi các custom metrics adapter nêu trên.

Để biết thêm về các đường dẫn metric khác nhau này và chúng khác nhau thế nào, hãy xem các design proposal liên quan cho
[HPA V2](https://git.k8s.io/design-proposals-archive/autoscaling/hpa-v2.md),
[custom.metrics.k8s.io](https://git.k8s.io/design-proposals-archive/instrumentation/custom-metrics-api.md)
và [external.metrics.k8s.io](https://git.k8s.io/design-proposals-archive/instrumentation/external-metrics-api.md).

Để xem ví dụ về cách sử dụng chúng, hãy xem
[hướng dẫn từng bước dùng metric tùy chỉnh](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/#autoscaling-on-multiple-metrics-and-custom-metrics)
và [hướng dẫn từng bước dùng metric bên ngoài](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/#autoscaling-on-metrics-not-related-to-kubernetes-objects).

## Hành vi scale có thể cấu hình

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

(phiên bản API `autoscaling/v2beta2` trước đây cung cấp khả năng này dưới dạng tính năng beta)

Nếu bạn dùng API HorizontalPodAutoscaler `v2`, bạn có thể dùng trường `behavior`
(xem [tham chiếu API](/docs/reference/kubernetes-api/workload-resources/horizontal-pod-autoscaler-v2/#HorizontalPodAutoscalerSpec))
để cấu hình riêng hành vi scale tăng và scale giảm.
Bạn chỉ định các hành vi này bằng cách đặt `scaleUp` và / hoặc `scaleDown`
trong trường `behavior`.

Các chính sách scale (scaling policy) cho phép bạn kiểm soát tốc độ thay đổi số bản sao trong khi scale.
Ngoài ra, có hai thiết lập có thể dùng để ngăn [flapping](#flapping): bạn có thể chỉ định một
_stabilization window_ để làm mượt số lượng bản sao, và một ngưỡng dung sai (tolerance) để bỏ qua
các dao động metric nhỏ dưới một ngưỡng được chỉ định.

### Chính sách scale

Có thể chỉ định một hoặc nhiều chính sách scale trong phần `behavior` của spec.
Khi chỉ định nhiều chính sách, chính sách cho phép mức thay đổi lớn nhất
là chính sách được chọn theo mặc định. Ví dụ sau cho thấy hành vi này
khi scale giảm:

```yaml
behavior:
  scaleDown:
    policies:
    - type: Pods
      value: 4
      periodSeconds: 60
    - type: Percent
      value: 10
      periodSeconds: 60
```

`periodSeconds` cho biết khoảng thời gian trong quá khứ mà chính sách phải đúng.
Giá trị tối đa bạn có thể đặt cho `periodSeconds` là 1800 (nửa giờ).
Chính sách đầu tiên _(Pods)_ cho phép scale giảm tối đa 4 bản sao trong một phút. Chính sách thứ hai
_(Percent)_ cho phép scale giảm tối đa 10% số bản sao hiện tại trong một phút.

Vì theo mặc định chính sách cho phép mức thay đổi lớn nhất được chọn, chính sách thứ hai chỉ
được dùng khi số bản sao Pod lớn hơn 40. Với 40 bản sao trở xuống, chính sách đầu tiên sẽ được áp dụng.
Ví dụ, nếu có 80 bản sao và đối tượng đích cần được scale giảm xuống 10 bản sao
thì ở bước đầu tiên 8 bản sao sẽ bị giảm. Ở lần lặp tiếp theo, khi số
bản sao là 72, 10% số Pod là 7.2 nhưng con số này được làm tròn lên 8. Ở mỗi vòng lặp của
controller autoscaler, số Pod cần thay đổi được tính lại dựa trên số
bản sao hiện tại. Khi số bản sao giảm xuống dưới 40, chính sách đầu tiên _(Pods)_ được áp dụng
và mỗi lần sẽ giảm 4 bản sao.

Có thể thay đổi cách chọn chính sách bằng cách chỉ định trường `selectPolicy` cho một
hướng scale. Đặt giá trị là `Min` sẽ chọn chính sách cho phép
mức thay đổi nhỏ nhất về số bản sao. Đặt giá trị là `Disabled` sẽ tắt hoàn toàn
việc scale theo hướng đó.

### Stabilization window

Stabilization window được dùng để hạn chế [flapping](#flapping) của
số lượng bản sao khi các metric dùng để scale liên tục dao động. Thuật toán autoscaling
dùng khoảng thời gian này để suy ra trạng thái mong muốn trước đó và tránh những thay đổi không mong muốn đối với
quy mô của workload.

Ví dụ, trong đoạn mã dưới đây, một stabilization window được chỉ định cho `scaleDown`.

```yaml
behavior:
  scaleDown:
    stabilizationWindowSeconds: 300
```

Khi các metric cho thấy đối tượng đích nên được scale giảm, thuật toán xem
các trạng thái mong muốn đã tính trước đó, và dùng giá trị cao nhất trong khoảng
thời gian được chỉ định. Trong ví dụ trên, tất cả các trạng thái mong muốn trong 5 phút qua sẽ được xem xét.

Cách này xấp xỉ một giá trị cực đại trượt (rolling maximum), và tránh việc thuật toán scale
liên tục xóa các Pod rồi chỉ ít lâu sau lại phải kích hoạt tạo lại một Pod tương đương.

### Tolerance {#tolerance}

{{< feature-state feature_gate_name="HPAConfigurableTolerance" >}}

Trường `tolerance` cấu hình một ngưỡng cho các biến thiên của metric, ngăn
autoscaler scale đối với các thay đổi nhỏ hơn giá trị đó.

Tolerance này được định nghĩa là mức biến thiên quanh giá trị metric mong muốn mà
dưới mức đó sẽ không có việc scale nào xảy ra. Ví dụ, xét một HorizontalPodAutoscaler được cấu hình
với mức tiêu thụ bộ nhớ mục tiêu là 100MiB và tolerance scale tăng là 5%:

```yaml
behavior:
  scaleUp:
    tolerance: 0.05 # 5% tolerance for scale up
```

Với cấu hình này, thuật toán HPA sẽ chỉ cân nhắc scale tăng nếu mức tiêu thụ
bộ nhớ cao hơn 105MiB (tức là: cao hơn mục tiêu 5%).

Nếu bạn không đặt trường này, HPA áp dụng tolerance mặc định toàn cluster là 10%. Giá trị
mặc định này có thể được cập nhật cho cả scale tăng và scale giảm bằng tham số dòng lệnh
`--horizontal-pod-autoscaler-tolerance` của
[kube-controller-manager](/docs/reference/command-line-tools-reference/kube-controller-manager/).
(Bạn không thể dùng Kubernetes API để cấu hình giá trị mặc định này.)

### Hành vi mặc định

Để dùng scale tùy chỉnh, không cần chỉ định tất cả các trường. Chỉ cần chỉ định những giá trị
cần tùy chỉnh. Các giá trị tùy chỉnh này được gộp với các giá trị mặc định. Các giá trị mặc định
khớp với hành vi hiện có trong thuật toán HPA.

```yaml
behavior:
  scaleDown:
    stabilizationWindowSeconds: 300
    policies:
    - type: Percent
      value: 100
      periodSeconds: 15
  scaleUp:
    stabilizationWindowSeconds: 0
    policies:
    - type: Percent
      value: 100
      periodSeconds: 15
    - type: Pods
      value: 4
      periodSeconds: 15
    selectPolicy: Max
```
Khi scale giảm, stabilization window là _300_ giây (hoặc giá trị của tùy chọn dòng lệnh
`--horizontal-pod-autoscaler-downscale-stabilization`, nếu được cung cấp). Chỉ có một chính sách duy nhất
cho scale giảm, cho phép loại bỏ 100% số bản sao đang chạy, nghĩa là
đối tượng đích scale có thể được scale giảm xuống số bản sao tối thiểu cho phép.
Khi scale tăng, không có stabilization window. Khi các metric cho thấy đối tượng đích nên được
scale tăng, đối tượng đích được scale tăng ngay lập tức. Có 2 chính sách, theo đó tối đa 4 Pod hoặc 100% số
bản sao đang chạy có thể được thêm mỗi 15 giây cho đến khi HPA đạt trạng thái ổn định.

### Ví dụ: thay đổi stabilization window khi scale giảm

Để đặt một stabilization window scale giảm tùy chỉnh là 1 phút, hãy thêm
behavior sau vào HPA:

```yaml
behavior:
  scaleDown:
    stabilizationWindowSeconds: 60
```

### Ví dụ: giới hạn tốc độ scale giảm

Để giới hạn tốc độ HPA xóa Pod ở mức 10% mỗi phút, hãy thêm
behavior sau vào HPA:

```yaml
behavior:
  scaleDown:
    policies:
    - type: Percent
      value: 10
      periodSeconds: 60
```

Để đảm bảo không quá 5 Pod bị xóa mỗi phút, bạn có thể thêm chính sách scale giảm thứ hai
với kích thước cố định là 5, và đặt `selectPolicy` thành minimum. Đặt `selectPolicy` là `Min` nghĩa là
autoscaler chọn chính sách ảnh hưởng đến số Pod ít nhất:

```yaml
behavior:
  scaleDown:
    policies:
    - type: Percent
      value: 10
      periodSeconds: 60
    - type: Pods
      value: 5
      periodSeconds: 60
    selectPolicy: Min
```

### Ví dụ: tắt scale giảm

Giá trị `Disabled` của `selectPolicy` tắt việc scale theo hướng đã cho.
Vì vậy, để ngăn scale giảm, có thể dùng chính sách sau:

```yaml
behavior:
  scaleDown:
    selectPolicy: Disabled
```

## Hỗ trợ HorizontalPodAutoscaler trong kubectl

HorizontalPodAutoscaler, như mọi tài nguyên API, được `kubectl` hỗ trợ theo cách chuẩn.
Bạn có thể tạo một autoscaler mới bằng lệnh `kubectl create`.
Bạn có thể liệt kê các autoscaler bằng `kubectl get hpa` hoặc xem mô tả chi tiết bằng `kubectl describe hpa`.
Cuối cùng, bạn có thể xóa một autoscaler bằng `kubectl delete hpa`.

Ngoài ra, có một lệnh đặc biệt `kubectl autoscale` để tạo đối tượng HorizontalPodAutoscaler.
Ví dụ, chạy `kubectl autoscale rs foo --min=2 --max=5 --cpu=80%`
sẽ tạo một autoscaler cho ReplicaSet _foo_, với mức sử dụng CPU mục tiêu là `80%`
và số lượng bản sao từ 2 đến 5.

## Scale xuống và lên từ 0 {#scaling-to-and-from-zero}

{{< feature-state feature_gate_name="HPAScaleToZero" >}}

Đối với các HorizontalPodAutoscaler scale theo metric [tùy chỉnh](#scaling-on-custom-metrics) (đối tượng) hoặc
metric bên ngoài, bạn có thể đặt `spec.minReplicas` là `0`. Khi đó workload được scale giảm hẳn
xuống 0 bản sao khi không có tải, và được scale tăng trở lại khi metric cho thấy cần ít nhất
một bản sao. Điều này hữu ích cho các workload nhàn rỗi trong thời gian dài và
tốn kém để duy trì chạy, chẳng hạn các consumer của một hàng đợi ít được dùng hoặc các job cần
phần cứng chuyên dụng như GPU.

Việc scale về 0 chỉ được hỗ trợ cho metric đối tượng và metric bên ngoài. Nó không khả dụng cho
metric tài nguyên (như mức sử dụng CPU hoặc bộ nhớ), vì các metric đó chỉ có thể đo được trên
các Pod đang chạy. Đặt `minReplicas: 0` đòi hỏi phải cấu hình ít nhất một metric đối tượng hoặc metric bên ngoài;
nếu không, API server sẽ từ chối HorizontalPodAutoscaler đó.

Hành vi này được điều khiển bởi
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `HPAScaleToZero`, được bật theo
mặc định. Feature gate phải được bật trên cả
{{< glossary_tooltip text="kube-apiserver" term_id="kube-apiserver" >}} (cho phép
`minReplicas: 0`) và
{{< glossary_tooltip text="kube-controller-manager" term_id="kube-controller-manager" >}}
(thực hiện việc scale).

Khi HPA đang giữ một workload ở 0 bản sao, nó ghi lại một condition `ScaledToZero` có giá trị
`True` trong status của HorizontalPodAutoscaler. HPA dùng condition này để phân biệt một
workload mà nó đã scale về 0 (và sẽ scale tăng trở lại khi metric quay lại) với một workload đã bị
[vô hiệu hóa thủ công](#implicit-maintenance-mode-deactivation) bằng cách đặt số bản sao của nó là
`0`. Khi workload được scale tăng trở lại, condition được đặt thành `False` với lý do
`NotScaledToZero`.

## Vô hiệu hóa ngầm định bằng chế độ bảo trì {#implicit-maintenance-mode-deactivation}

Bạn có thể vô hiệu hóa ngầm định HPA cho một đối tượng đích mà không cần
thay đổi cấu hình của chính HPA. Nếu số bản sao mong muốn của đối tượng đích
được đặt là 0, và số bản sao tối thiểu của HPA lớn hơn 0, HPA
ngừng điều chỉnh đối tượng đích (và đặt Condition `ScalingActive` của chính nó
thành `false`) cho đến khi bạn kích hoạt lại bằng cách điều chỉnh thủ công số bản sao
mong muốn của đối tượng đích hoặc số bản sao tối thiểu của HPA.

### Chuyển các Deployment và StatefulSet sang horizontal autoscaling

Khi một HPA được bật, bạn nên xóa giá trị `spec.replicas` của
Deployment và / hoặc StatefulSet khỏi
{{< glossary_tooltip text="manifest" term_id="manifest" >}} của chúng. Nếu không làm vậy, mỗi khi
một thay đổi cho đối tượng đó được áp dụng, ví dụ qua `kubectl apply -f
deployment.yaml`, điều này sẽ chỉ thị Kubernetes scale số Pod hiện tại
về giá trị của khóa `spec.replicas`. Điều này có thể không
mong muốn và có thể gây rắc rối khi một HPA đang hoạt động, dẫn đến hành vi thrashing hoặc flapping.

Hãy lưu ý rằng việc xóa `spec.replicas` có thể gây ra một lần
suy giảm số lượng Pod duy nhất vì giá trị mặc định của khóa này là 1 (tham khảo
[Deployment Replicas](/docs/concepts/workloads/controllers/deployment#replicas)).
Khi cập nhật, tất cả các Pod trừ 1 sẽ bắt đầu quy trình kết thúc. Mọi lần áp dụng
deployment sau đó sẽ hoạt động bình thường và tuân theo cấu hình rolling
update như mong muốn. Bạn có thể tránh sự suy giảm này bằng cách chọn một trong hai
phương pháp sau, tùy theo cách bạn sửa đổi các deployment của mình:

{{< tabs name="fix_replicas_instructions" >}}
{{% tab name="Client Side Apply (đây là mặc định)" %}}

1. `kubectl apply edit-last-applied deployment/<deployment_name>`
2. Trong trình soạn thảo, xóa `spec.replicas`. Khi bạn lưu và thoát trình soạn thảo, `kubectl`
   áp dụng bản cập nhật. Ở bước này không có thay đổi nào về số lượng Pod xảy ra.
3. Bây giờ bạn có thể xóa `spec.replicas` khỏi manifest. Nếu bạn dùng quản lý mã nguồn,
   hãy commit các thay đổi của bạn hoặc thực hiện các bước khác để sửa mã nguồn
   phù hợp với cách bạn theo dõi các bản cập nhật.
4. Từ đây trở đi bạn có thể chạy `kubectl apply -f deployment.yaml`

{{% /tab %}}
{{% tab name="Server Side Apply" %}}

Khi dùng [Server-Side Apply](/docs/reference/using-api/server-side-apply/)
bạn có thể làm theo hướng dẫn [chuyển quyền sở hữu](/docs/reference/using-api/server-side-apply/#transferring-ownership),
bao gồm chính xác trường hợp sử dụng này.

{{% /tab %}}
{{< /tabs >}}

## {{% heading "whatsnext" %}}

Nếu bạn cấu hình autoscaling trong cluster của mình, bạn cũng có thể cân nhắc dùng
[node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)
để đảm bảo bạn đang chạy đúng số lượng node.
Bạn cũng có thể đọc thêm về [_vertical_ Pod autoscaling](/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/).

Để biết thêm thông tin về HorizontalPodAutoscaler:

- Đọc một [ví dụ hướng dẫn từng bước](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/) về horizontal pod autoscaling.
- Đọc tài liệu về [`kubectl autoscale`](/docs/reference/kubectl/generated/kubectl_autoscale/).
- Nếu bạn muốn viết custom metrics adapter của riêng mình, hãy xem
  [boilerplate](https://github.com/kubernetes-sigs/custom-metrics-apiserver) để bắt đầu.
- Đọc [tham chiếu API](/docs/reference/kubernetes-api/workload-resources/horizontal-pod-autoscaler-v2/) của HorizontalPodAutoscaler.
