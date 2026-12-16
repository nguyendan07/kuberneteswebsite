---
title: Các lớp Quality of Service của Pod
content_type: concept
weight: 85
---

<!-- overview -->

Trang này giới thiệu các _lớp Quality of Service (QoS)_ trong Kubernetes, và giải thích
cách Kubernetes gán một lớp QoS cho mỗi Pod dựa trên các ràng buộc tài nguyên
mà bạn chỉ định cho các container trong Pod đó. Kubernetes dựa vào cách phân loại này
để quyết định Pod nào sẽ bị evict khi Node không còn đủ tài nguyên khả dụng.

<!-- body -->

## Các lớp Quality of Service

Kubernetes phân loại các Pod mà bạn chạy và xếp mỗi Pod vào một
_lớp quality of service (QoS)_ cụ thể. Kubernetes dùng cách phân loại đó để tác động đến cách xử lý các
Pod khác nhau. Kubernetes phân loại dựa trên
[yêu cầu tài nguyên](/docs/concepts/configuration/manage-resources-containers/)
của các {{< glossary_tooltip text="Container" term_id="container" >}} trong Pod đó, cùng với
mối quan hệ giữa các yêu cầu này và giới hạn tài nguyên.
Đây được gọi là lớp {{< glossary_tooltip text="Quality of Service" term_id="qos-class" >}}
(QoS). Kubernetes gán cho mỗi Pod một lớp QoS dựa trên yêu cầu và giới hạn tài nguyên
của các Container cấu thành nó. Kubernetes dùng các lớp QoS để quyết định
Pod nào sẽ bị evict khỏi một Node đang chịu
[Node Pressure](/docs/concepts/scheduling-eviction/node-pressure-eviction/). Các
lớp QoS có thể có là `Guaranteed`, `Burstable` và `BestEffort`. Khi một Node cạn tài nguyên,
Kubernetes sẽ evict các Pod `BestEffort` chạy trên Node đó trước, tiếp theo là `Burstable` và
cuối cùng là các Pod `Guaranteed`. Khi việc evict này do áp lực tài nguyên, chỉ những Pod vượt quá
yêu cầu tài nguyên mới là ứng viên để bị evict.

### Guaranteed

Các Pod `Guaranteed` có giới hạn tài nguyên chặt chẽ nhất và ít có khả năng
bị evict nhất. Chúng được đảm bảo không bị kill cho tới khi vượt quá giới hạn của mình
hoặc không còn Pod nào có mức ưu tiên thấp hơn để preempt khỏi Node. Chúng không thể
lấy thêm tài nguyên vượt quá giới hạn đã chỉ định. Các Pod này cũng có thể
dùng CPU độc quyền nhờ chính sách quản lý CPU
[`static`](/docs/tasks/administer-cluster/cpu-management-policies/#static-policy-configuration).

#### Tiêu chí

Để một Pod được gán lớp QoS `Guaranteed`:

* Mọi Container trong Pod phải có giới hạn bộ nhớ và yêu cầu bộ nhớ, cả hai đều lớn hơn không.
* Với mọi Container trong Pod, giới hạn bộ nhớ phải bằng yêu cầu bộ nhớ.
* Mọi Container trong Pod phải có giới hạn CPU và yêu cầu CPU, cả hai đều lớn hơn không.
* Với mọi Container trong Pod, giới hạn CPU phải bằng yêu cầu CPU.

Nếu thay vào đó Pod dùng [tài nguyên ở cấp Pod](/docs/concepts/configuration/manage-resources-containers/#pod-level-resource-specification):

{{< feature-state feature_gate_name="PodLevelResources" >}}

* Pod phải có giới hạn bộ nhớ và yêu cầu bộ nhớ ở cấp Pod, và giá trị của chúng phải bằng nhau.
* Pod phải có giới hạn CPU và yêu cầu CPU ở cấp Pod, và giá trị của chúng phải bằng nhau.

### Burstable

Các Pod `Burstable` có một số đảm bảo tài nguyên tối thiểu dựa trên yêu cầu, nhưng
không đòi hỏi một giới hạn cụ thể. Nếu không chỉ định giới hạn, giá trị mặc định là một
giới hạn tương đương dung lượng của Node, cho phép Pod linh hoạt tăng
tài nguyên của mình khi còn tài nguyên. Trong trường hợp Pod bị evict do áp lực tài nguyên
của Node, các Pod này chỉ bị evict sau khi tất cả Pod `BestEffort` đã bị evict.
Vì một Pod `Burstable` có thể chứa một Container không có giới hạn hay yêu cầu tài nguyên, một Pod
`Burstable` có thể cố dùng bất kỳ lượng tài nguyên node nào.

#### Tiêu chí

Một Pod được gán lớp QoS `Burstable` nếu:

* Pod không đáp ứng tiêu chí của lớp QoS `Guaranteed`.
* Ít nhất một Container trong Pod có yêu cầu hoặc giới hạn bộ nhớ hay CPU,
  hoặc Pod có yêu cầu hoặc giới hạn bộ nhớ hay CPU ở cấp Pod.

### BestEffort

Các Pod thuộc lớp QoS `BestEffort` có thể dùng những tài nguyên node không được gán riêng
cho các Pod thuộc lớp QoS khác. Ví dụ, nếu bạn có một node với 16 nhân CPU dành cho
kubelet, và bạn gán 4 nhân CPU cho một Pod `Guaranteed`, thì một Pod thuộc lớp QoS
`BestEffort` có thể cố dùng bất kỳ lượng nào trong 12 nhân CPU còn lại.

Kubelet ưu tiên evict các Pod `BestEffort` nếu node chịu áp lực tài nguyên.

#### Tiêu chí

Một Pod có lớp QoS `BestEffort` nếu nó không đáp ứng tiêu chí của `Guaranteed`
hoặc `Burstable`. Nói cách khác, một Pod là `BestEffort` chỉ khi không Container nào trong Pod có
giới hạn bộ nhớ hay yêu cầu bộ nhớ, không Container nào trong Pod có
giới hạn CPU hay yêu cầu CPU, và Pod không có bất kỳ giới hạn hay yêu cầu bộ nhớ hoặc CPU nào ở cấp Pod.
Các Container trong Pod có thể yêu cầu những tài nguyên khác (không phải CPU hay bộ nhớ) mà vẫn được phân loại là
`BestEffort`.

## Memory QoS với cgroup v2 {#memory-qos-with-cgroup-v2}

{{< feature-state feature_gate_name="MemoryQoS" >}}

[Memory QoS](/docs/reference/command-line-tools-reference/feature-gates/#memoryqos) dùng memory controller của cgroup v2 để quản lý việc throttling
và bảo vệ bộ nhớ trong Kubernetes. Nó dùng lớp QoS của Pod để quyết định áp dụng
thiết lập cgroup nào, nhưng không thay đổi cách phân loại Pod.

Cấu hình `kubelet` mặc định không bật memory
throttling hay memory protection. Để bật một trong hai hành vi này, hãy [cấu hình](/docs/reference/config-api/kubelet-config.v1beta1/)
lần lượt `memoryThrottlingFactor` hoặc `memoryReservationPolicy`.

### Memory throttling

Memory throttling được điều khiển bởi trường cấu hình `memoryThrottlingFactor` của
`kubelet`. Giá trị mặc định của nó là `nil`, nghĩa là
`kubelet` không đặt `memory.high`. Để bật memory throttling, hãy đặt
`memoryThrottlingFactor` thành một giá trị lớn hơn 0 và nhỏ hơn hoặc bằng 1.

Với các Pod Burstable, kubelet dùng `memory.high` để throttle việc cấp phát bộ nhớ
trước khi workload chạm giới hạn cứng của nó (`memory.max`). Ngưỡng throttling
của một container được tính như sau:

```
memory.high = requests + memoryThrottlingFactor * (limits - requests)
```

Ví dụ, với `memoryThrottlingFactor` đặt là `0.9`, một container có yêu cầu
`256 MiB` và giới hạn `1 GiB` sẽ được đặt `memory.high` xấp xỉ `947 MiB`.
Nếu một container Burstable không có giới hạn bộ nhớ, kubelet dùng bộ nhớ allocatable
của node thay cho giới hạn.

Với các container BestEffort, vốn không có yêu cầu hay giới hạn bộ nhớ, kubelet
tính `memory.high` bằng cách dùng yêu cầu bằng không và bộ nhớ allocatable của node
thay cho giới hạn. Các container Guaranteed không được đặt `memory.high` vì
yêu cầu của chúng bằng giới hạn.

### Cấu hình memory reservation

Memory reservation được điều khiển qua trường cấu hình kubelet
`memoryReservationPolicy`:

- `None` (mặc định): kubelet không đặt `memory.min` hay `memory.low` cho
  container và Pod. Không có bộ nhớ nào bị kernel khóa cứng.
- `TieredReservation`: kubelet đặt cơ chế bảo vệ bộ nhớ theo bậc dựa trên
  lớp QoS của Pod:
  - Pod **Guaranteed**: `memory.min` được đặt bằng yêu cầu bộ nhớ. Kernel
    sẽ không thu hồi vùng bộ nhớ này trong bất kỳ trường hợp nào.
  - Pod **Burstable**: `memory.low` được đặt bằng yêu cầu bộ nhớ. Kernel
    ưu tiên giữ lại vùng bộ nhớ này nhưng có thể thu hồi khi chịu áp lực cực đoan.
  - Pod **BestEffort**: không đặt cơ chế bảo vệ bộ nhớ.

Ví dụ, cấu hình kubelet sau bật memory throttling với
hệ số `0.9` và cơ chế bảo vệ bộ nhớ theo bậc:

```yaml
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
memoryThrottlingFactor: 0.9
memoryReservationPolicy: TieredReservation
```

Bạn có thể cấu hình độc lập từng trường. Hãy bỏ `memoryThrottlingFactor` để
kubelet không đặt `memory.high`, hoặc đặt
`memoryReservationPolicy: None` để tắt cơ chế bảo vệ bộ nhớ.

Vì cơ chế bảo vệ bộ nhớ của cgroup v2 mang tính phân cấp, kubelet cũng cấu hình
các cgroup cấp trên. Nó đặt `memory.min` trên cgroup gốc kubepods bằng tổng
yêu cầu bộ nhớ của các Pod Guaranteed và Burstable. Nó đặt `memory.low`
trên cgroup gốc kubepods và cgroup QoS Burstable bằng tổng
yêu cầu bộ nhớ của các Pod Burstable. Nếu thiếu phần bao phủ ở các cgroup cấp trên này, cơ chế
bảo vệ theo từng Pod và từng container sẽ không có hiệu lực.

{{< caution title="Thận trọng" >}}
Với một Pod Guaranteed, yêu cầu bộ nhớ bằng giới hạn bộ nhớ. Với
`memoryReservationPolicy: TieredReservation`, do đó `memory.min` bằng
`memory.max`. Với workload dùng nhiều page cache, kernel có thể
không thu hồi đủ page cache trước khi cgroup đạt `memory.max`,
dẫn đến việc bị OOM kill. Hãy định cỡ giới hạn bộ nhớ sao cho có đủ
khoảng trống cho page cache.
{{< /caution >}}

### Tắt hoặc rollback Memory QoS

Để tắt Memory QoS, hãy đặt feature gate `MemoryQoS` thành `false`, bảo đảm
`memoryReservationPolicy` chưa được đặt hoặc là `None`, rồi khởi động lại kubelet.
Khi khởi động, kubelet đặt lại `memory.min` và `memory.low` trên cgroup gốc kubepods,
và `memory.low` trên cgroup QoS Burstable, về không. Các giá trị `memory.min` và `memory.low`
ở cấp Pod và cấp container có thể vẫn còn, nhưng chúng
không có hiệu lực vì cơ chế bảo vệ tương ứng ở cấp trên bằng không.

Khi Memory QoS bị tắt, kubelet đặt `memory.high` thành `max` mỗi khi
container runtime áp dụng cấu hình tài nguyên cho một container mới, được khởi động lại, hoặc
được resize tại chỗ. Một container đang chạy mà không được khởi động lại
hay resize có thể giữ nguyên giá trị `memory.high` trước đó cho tới lần khởi động lại hoặc
resize tại chỗ kế tiếp.

### Yêu cầu hệ thống

Memory QoS yêu cầu Linux với cgroup v2. Khuyến nghị dùng kernel 5.9 trở lên
vì việc throttling `memory.high` trên các kernel cũ hơn có thể gây ra một
[lỗi livelock](https://lore.kernel.org/all/20200710012662.GA29679@chep.ntu.edu.tw/) đã biết.
Nếu feature gate `MemoryQoS` được bật trên kernel cũ hơn, kubelet ghi log
một cảnh báo khi khởi động.

## Một số hành vi không phụ thuộc vào lớp QoS {#class-independent-behavior}

Một số hành vi không phụ thuộc vào lớp QoS do Kubernetes gán. Ví dụ:

* Bất kỳ Container nào vượt quá giới hạn tài nguyên sẽ bị kubelet kill và khởi động lại mà không
  ảnh hưởng đến các Container khác trong Pod đó.

* Nếu một Container vượt quá yêu cầu tài nguyên của nó và node chứa nó chịu
  áp lực tài nguyên, Pod chứa Container đó trở thành ứng viên để bị [evict](/docs/concepts/scheduling-eviction/node-pressure-eviction/).
  Nếu điều này xảy ra, tất cả Container trong Pod sẽ bị chấm dứt. Kubernetes có thể tạo một
  Pod thay thế, thường là trên một node khác.

* Yêu cầu tài nguyên của một Pod bằng tổng các yêu cầu tài nguyên của
  các Container cấu thành nó, và giới hạn tài nguyên của một Pod bằng tổng
  các giới hạn tài nguyên của các Container cấu thành nó.

* kube-scheduler không xét lớp QoS khi chọn Pod nào để
  [preempt](/docs/concepts/scheduling-eviction/pod-priority-preemption/#preemption).
  Preemption có thể xảy ra khi cluster không đủ tài nguyên để chạy tất cả các Pod
  mà bạn đã định nghĩa.

* Lớp QoS được xác định khi Pod được tạo và không thay đổi trong suốt
  vòng đời của Pod. Nếu sau đó bạn thử một
  [resize tại chỗ](/docs/concepts/workloads/pods/pod-lifecycle/#pod-resize)
  dẫn đến một lớp QoS khác, thao tác resize sẽ bị admission từ chối.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [quản lý tài nguyên cho Pod và Container](/docs/concepts/configuration/manage-resources-containers/).
* Tìm hiểu về [Node-pressure eviction](/docs/concepts/scheduling-eviction/node-pressure-eviction/).
* Tìm hiểu về [mức ưu tiên và preemption của Pod](/docs/concepts/scheduling-eviction/pod-priority-preemption/).
* Tìm hiểu về [Pod disruption](/docs/concepts/workloads/pods/disruptions/).
* Tìm hiểu cách [gán tài nguyên bộ nhớ cho container và Pod](/docs/tasks/configure-pod-container/assign-memory-resource/).
* Tìm hiểu cách [gán tài nguyên CPU cho container và Pod](/docs/tasks/configure-pod-container/assign-cpu-resource/).
* Tìm hiểu cách [cấu hình Quality of Service cho Pod](/docs/tasks/configure-pod-container/quality-service-pod/).
