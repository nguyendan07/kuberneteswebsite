---
title: Disruption và Priority của Pod Group
content_type: concept
weight: 10
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

PodGroup có thể khai báo một disruption mode. Mode này quy định cách
scheduler có thể gây disruption cho một PodGroup đang chạy, chẳng hạn để nhường chỗ cho
một PodGroup có priority cao hơn. PodGroup cũng có một priority,
giá trị này ghi đè priority của từng Pod riêng lẻ trong nhóm
đối với các sự kiện [workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).

<!-- body -->

## Các loại disruption mode

{{< note >}}
Trong v1.36, các trường `priority` hoặc `disruptionMode` của PodGroup chỉ được
[workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/) tôn trọng.
Trong giai đoạn lập lịch Pod, scheduler không xét đến
các trường `priority` hay `disruptionMode` của PodGroup. Giới hạn này không còn
áp dụng từ v1.37.
{{< /note >}}

API hỗ trợ hai disruption mode: `Single` và `All`.
Mặc định là `Single`.

### Single

Mode `Single` chỉ thị cho scheduler xem mọi Pod trong nhóm là các thực thể riêng biệt,
cho phép gây disruption độc lập cho từng Pod trong một PodGroup.

### All

Mode `All` nhấn mạnh ngữ nghĩa "tất cả hoặc không gì cả" đối với disruption.
Nó chỉ thị cho scheduler rằng mọi Pod của PodGroup phải bị gây disruption cùng nhau.

## CompositePodGroup

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Một `CompositePodGroup` cũng có thể khai báo `disruptionMode` trong đặc tả của nó, trường này kiểm soát
cách scheduler gây disruption cho các nhóm con trong composite group trong các sự kiện preemption.

API hỗ trợ hai disruption mode cho `CompositePodGroups`:

- **`Single`**: Cho phép các nhóm con riêng lẻ trong `CompositePodGroup` bị gây disruption
  một cách độc lập trong quá trình preemption.
- **`All`**: Áp đặt ngữ nghĩa disruption "tất cả hoặc không gì cả" trên toàn bộ cây phân cấp của `CompositePodGroup`.
  Nếu bất kỳ Pod nào nằm trong cây phân cấp bên dưới `CompositePodGroup` này phải bị preempt, thì tất cả
  các Pod trong toàn bộ cây phân cấp đều phải bị preempt.

Nếu không chỉ định, mode mặc định là `Single`.

{{< note >}}
Trong v1.37, một nhóm có thể đặt disruption mode của nó là `All` và có các nhóm con đặt mode là
`Single`. Trong trường hợp đó, mode `All` ở cấp cao nhất ghi đè các mode `Single` của các nhóm con cháu.

Cấu hình này không được khuyến khích vì ngữ nghĩa không rõ ràng.
{{< /note >}}

## Priority của Pod group

PodGroup dùng cùng khái niệm [PriorityClass](/docs/concepts/scheduling-eviction/pod-priority-preemption/#priorityclass) như các Pod đơn lẻ.
Sau khi tạo một hoặc nhiều PriorityClass,
bạn có thể tạo một PodGroup chỉ định một trong các tên PriorityClass đó trong đặc tả của nó.
Priority admission controller dùng trường `priorityClassName` và điền giá trị số nguyên của priority.
Nếu không tìm thấy priority class, PodGroup bị từ chối.
Khi `priorityClassName` không được đặt cho một PodGroup, Kubernetes tìm một giá trị mặc định (một PriorityClass có `globalDefault` đặt là true).
Nếu không có PriorityClass nào có `globalDefault` đặt là true, một PodGroup không có `priorityClassName` có priority bằng không.

Priority của PodGroup là priority có thẩm quyền đối với mọi Pod trong nhóm trong các sự kiện [workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).
Giá trị này cũng được dùng để sắp xếp thứ tự các PodGroup trong hàng đợi lập lịch.
Khi priority của từng Pod tạo nên PodGroup này khác với priority của PodGroup
thì PodGroup sẽ không được lập lịch và báo lỗi `all pods in a single pod group should have the same priority as the pod group`.

Khi feature gate [PodGroupPreemptionPolicy](/docs/reference/command-line-tools-reference/feature-gates/#PodGroupPreemptionPolicy/)
được bật, PodGroup còn có trường `preemptionPolicy`. Trường này cũng được lấy từ PriorityClass.
Đây là trường có thẩm quyền đối với mọi Pod trong nhóm và nó quyết định liệu PodGroup có thể preempt
các Pod và Pod group có priority thấp hơn để lấy chỗ cho chính nó hay không.  Khi feature gate được bật, mọi Pod trong PodGroup
phải có cùng `preemptionPolicy` với PodGroup. Nếu không, PodGroup sẽ không được lập lịch và báo lỗi
`all pods in a single pod group should have the same preemption policy as the pod group's preemption policy`.
Khi PodGroup có `preemptionPolicy: Never`, nó sẽ không thực hiện workload-aware preemption.
Nếu feature flag bị tắt, mọi Pod tạo nên PodGroup phải có cùng `preemptionPolicy`.
Nếu không, PodGroup sẽ không được lập lịch và báo lỗi
`all pods in a single pod group should have the same preemption policy`.

YAML sau là ví dụ về cấu hình PodGroup dùng PriorityClass `high-priority`,
ánh xạ tới giá trị priority số nguyên 1000000.
Priority admission controller kiểm tra đặc tả và xác định priority của PodGroup là 1000000.

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  namespace: ns-1
  name: job-1
spec:
  priorityClassName: high-priority
```

### Priority của CompositePodGroup

{{< feature-state feature_gate_name="CompositePodGroup" >}}

API `CompositePodGroup` cũng có các trường `priorityClassName` và `priority`, và việc xác định giá trị của chúng
được thực hiện giống như với `PodGroups`, thông qua priority admission controller.

Priority của `CompositePodGroup` gốc đóng vai trò là priority có thẩm quyền đối với mọi nhóm con
và Pod trong cây phân cấp của nó trong các sự kiện
[workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).
Mọi Pod trong một cây phân cấp nhóm phải có priority hoàn toàn giống nhau và phải bằng
priority của `CompositePodGroup` gốc.

Giá trị priority cũng được dùng để sắp xếp thứ tự các `CompositePodGroups` gốc trong
hàng đợi lập lịch active.

{{< note >}}
Trong v1.37, scheduler không kiểm tra xem các nhóm không phải gốc có giá trị priority bằng
priority của `CompositePodGroup` gốc hay không.
{{< /note >}}

### PreemptionPolicy trong CompositePodGroup

{{< feature-state feature_gate_name="PodGroupPreemptionPolicy" >}}

API `CompositePodGroup` cũng có trường `preemptionPolicy`, và việc xác định giá trị của nó được thực hiện
hoàn toàn giống như với API `PodGroup`.

Giá trị `preemptionPolicy` của `CompositePodGroup` gốc xác định liệu
[workload-aware preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/) có thể
được gọi để xếp vừa các Pod của nó trong quá trình lập lịch khi cần hay không:

- Chính sách `PreemptLowerPriority` cho phép preempt các victim có priority thấp hơn,
- Chính sách `Never` vô hiệu hóa workload-aware preemption cho `CompositePodGroup` gốc đó.

Mọi Pod trong một cây phân cấp nhóm phải có preemption policy hoàn toàn giống nhau và phải
bằng preemption policy của `CompositePodGroup` gốc.

Nếu feature flag bị tắt, `CompositePodGroup` gốc được phép thực hiện preemption
trừ khi một trong các Pod thuộc cây phân cấp nhóm có `preemptionPolicy` đặt là `Never`.

{{< note >}}
Trong v1.37, khi feature gate được bật, scheduler không kiểm tra xem các nhóm không phải gốc
có preemption policy bằng preemption policy của `CompositePodGroup` gốc hay không.
{{< /note >}}

## {{% heading "whatsnext" %}}

* Đọc về thuật toán [Workload-Aware Preemption](/docs/concepts/scheduling-eviction/workload-aware-preemption/).
* Tìm hiểu về [Workload API](/docs/concepts/workloads/workload-api/).
* Tìm hiểu về [các scheduling building block và thư viện workloadbuilder](/docs/concepts/workloads/workload-api/workloadbuilder/), bao gồm building block disruption mode.
