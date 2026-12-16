---
title: Lập lịch workload nhận biết topology
content_type: concept
weight: 10
---

<!-- overview -->
{{< feature-state feature_gate_name="TopologyAwareWorkloadScheduling" >}}

*Lập lịch nhận biết topology* (Topology-Aware Scheduling, TAS) là một tính năng của Workload API
giúp tối ưu việc đặt các Pod trong cluster.

TAS đảm bảo mọi Pod trong một PodGroup được đặt cùng nhau vào một topology domain cụ thể,
chẳng hạn một rack máy chủ hoặc một zone. Điều này giảm thiểu độ trễ giao tiếp giữa các Pod
và ngăn workload bị phân mảnh trên hạ tầng cluster.

## Lập lịch nhận biết topology với chính sách lập lịch gang

Khi áp dụng cho các PodGroup có chính sách lập lịch `gang`, TAS mô phỏng việc gán
(*placement*) toàn bộ nhóm Pod cùng một lúc. TAS đảm bảo rằng ít nhất `minCount` Pod
được chỉ định có thể vừa với nhau trong cùng một topology domain trước khi cam kết tài nguyên.
Nếu không tìm được placement khả thi, toàn bộ PodGroup trở thành không thể lập lịch.

Đây là cách tiếp cận được khuyến nghị cho các workload như huấn luyện AI và ML phân tán,
vốn đòi hỏi nghiêm ngặt sự gần nhau để giảm thiểu độ trễ giao tiếp giữa các Pod.

Nếu có thêm Pod mới vào PodGroup trong khi một số Pod đã được lập lịch (ví dụ khi các Pod
được tạo lại), scheduler sẽ buộc mọi Pod mới đến phải được đặt vào đúng topology domain
nơi các Pod hiện có đang chạy. Nếu domain cụ thể đó không đủ dung lượng cho các Pod mới,
các Pod sẽ ở trạng thái pending - ngay cả khi điều đó có nghĩa là tại thời điểm này
có ít hơn `minCount` Pod được lập lịch.

{{< note >}}
Tính đến v1.36, Topology-Aware Scheduling không kích hoạt preemption workload hay Pod.
Nếu không thể tìm được placement khả thi mà không kích hoạt preemption, PodGroup trở thành
không thể lập lịch.
{{< /note >}}

## Lập lịch nhận biết topology với chính sách lập lịch basic

Dùng TAS với chính sách lập lịch `basic` có thể cho hành vi không nhất quán. Scheduler có thể
chỉ quan sát được một tập con các Pod khi bước vào chu kỳ lập lịch PodGroup - do đó tính khả thi
của placement chỉ được đánh giá cho các Pod đã quan sát, thay vì toàn bộ PodGroup. Để giảm bớt
phần nào hạn chế này, bạn có thể dùng scheduling gate để hoãn việc lập lịch PodGroup cho đến khi
mọi Pod trong PodGroup đều nằm trong hàng đợi lập lịch.

Nếu không tìm được placement khả thi cho toàn bộ PodGroup, chỉ một tập con các Pod có thể
được lập lịch, và các Pod đó được đảm bảo thỏa mãn các ràng buộc lập lịch.

Nếu có thêm Pod mới vào PodGroup trong khi một số Pod đã được lập lịch, scheduler sẽ hành xử
giống như với chính sách `gang` - buộc các Pod mới vào cùng domain, trừ khi không đủ dung lượng
(trong trường hợp đó các Pod mới sẽ ở trạng thái pending).

## Cấu hình API: ràng buộc lập lịch

Mỗi PodGroup (hoặc PodGroupTemplate) có thể tùy chọn khai báo trường `schedulingConstraints`,
được diễn giải bởi [thuật toán lập lịch PodGroup dựa trên placement](/docs/concepts/scheduling-eviction/podgroup-scheduling/#placement-scheduling-algorithm).
Nếu các ràng buộc được định nghĩa trong PodGroupTemplate, chúng sẽ được sao chép sang các PodGroup tham chiếu tới nó.

Tính đến Kubernetes v1.36, API hỗ trợ các ràng buộc topology.

{{< note >}}
Tính đến Kubernetes v1.36, bạn chỉ có thể chỉ định một ràng buộc topology duy nhất trong mỗi PodGroup.
{{< /note >}}

### Ràng buộc topology

Để định nghĩa một ràng buộc topology cho PodGroup, bạn cần đặt một `key`, tương ứng với
một label của node Kubernetes, đại diện cho topology domain đích (ví dụ một rack hoặc một zone).
Scheduler thực thi nghiêm ngặt việc mọi Pod trong PodGroup phải được đặt lên các node có
cùng giá trị y hệt cho label được chỉ định này.

Dưới đây là ví dụ về một PodGroup được cấu hình với ràng buộc topology:

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: example-podgroup
spec:
  schedulingPolicy:
    gang:
      minCount: 4
  schedulingConstraints:
    topology:
      - key: topology.example.com/rack
```

## Lập lịch nhận biết topology nhiều cấp

{{< feature-state feature_gate_name="CompositePodGroup" >}}

Các workload phức tạp có thể cần đặt các Pod cùng nhau ở nhiều cấp khác nhau của hạ tầng cluster.
Ví dụ, toàn bộ workload có thể cần chạy trong một availability zone duy nhất, trong khi
các phần khác nhau của workload đó có thể cần được đặt cùng nhau chặt chẽ trong các rack máy chủ cụ thể.

Những yêu cầu đặt cùng nhau nhiều cấp như vậy có thể được biểu diễn bằng API `CompositePodGroup`
và bằng cách chỉ định các ràng buộc topology ở các cấp khác nhau của một phân cấp nhóm.

Để dùng API `CompositePodGroup`, bạn cần bật feature gate
[`CompositePodGroup`](/docs/reference/command-line-tools-reference/feature-gates/#CompositePodGroup)
và {{< glossary_tooltip text="API group" term_id="api-group" >}} `scheduling.k8s.io/v1alpha3`.

### Phân giải các ràng buộc topology nhiều cấp

Mỗi nhóm trong một phân cấp `CompositePodGroup` có thể chỉ định một ràng buộc topology
đảm bảo rằng mọi Pod con cháu của nhóm đó sẽ được lập lịch trong cùng một topology domain,
khớp với ràng buộc của nhóm đó.

Trong quá trình [lập lịch phân cấp](/docs/concepts/scheduling-eviction/podgroup-scheduling),
scheduler phân giải các ràng buộc này theo cách **từ trên xuống**. Cụ thể, các topology domain
được xem xét khi lập lịch một nhóm con bị giới hạn trong một topology domain tương ứng với
placement mà nhóm cha đã giả định.

Kubernetes không áp đặt yêu cầu chặt chẽ nào lên phân cấp vật lý của các topology label - các topology
key là các node label tùy ý. Tuy nhiên, thứ tự bạn chỉ định các ràng buộc topology từ
cha đến con quyết định thứ tự scheduler chia nhỏ các topology domain.

{{< note >}}
Tính đến Kubernetes v1.37, bạn chỉ có thể chỉ định một ràng buộc topology duy nhất trong mỗi
`CompositePodGroup`.
{{< /note >}}

### Ví dụ

Ví dụ sau cấu hình một `Workload` trong đó `CompositePodGroupTemplate` cha
giới hạn toàn bộ workload vào một availability zone duy nhất (`topology.example.com/zone`), còn
hai mục `PodGroupTemplate` con (`workers` và `driver`) giới hạn các Pod tương ứng của chúng
vào các rack máy chủ (`topology.example.com/rack`) trong zone đó:

```yaml
apiVersion: scheduling.k8s.io/v1alpha3
kind: Workload
metadata:
  name: example-workload
spec:
  compositePodGroupTemplates:
  - name: root
    schedulingPolicy:
      gang:
        minGroupCount: 2
    schedulingConstraints:
      topology:
      - key: topology.example.com/zone
    podGroupTemplates:
    - name: workers
      schedulingPolicy:
        gang:
          minCount: 8
      schedulingConstraints:
        topology:
        - key: topology.example.com/rack
    - name: driver
      schedulingPolicy:
        gang:
          minCount: 1
      schedulingConstraints:
        topology:
        - key: topology.example.com/rack
```

Sau khi tạo đối tượng `Workload`, các đối tượng nhóm tương ứng được tạo ra như sau:

- `CompositePodGroup` gốc tham chiếu tới template `root`.
- Hai đối tượng `PodGroup` con (`workers` và `driver`), mỗi đối tượng tham chiếu tới
  `CompositePodGroup` gốc làm nhóm cha.

```yaml
apiVersion: scheduling.k8s.io/v1alpha3
kind: CompositePodGroup
metadata:
  name: workload-root
spec:
  workloadRef:
    workloadName: example-workload
    templateName: root
  schedulingPolicy:
    gang:
      minGroupCount: 2
  schedulingConstraints:
    topology:
    - key: topology.example.com/zone
---
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: workload-workers
spec:
  parentCompositePodGroupName: workload-root
  workloadRef:
    workloadName: example-workload
    templateName: workers
  schedulingPolicy:
    gang:
      minCount: 8
  schedulingConstraints:
    topology:
    - key: topology.example.com/rack
---
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: workload-driver
spec:
  parentCompositePodGroupName: workload-root
  workloadRef:
    workloadName: example-workload
    templateName: driver
  schedulingPolicy:
    gang:
      minCount: 1
  schedulingConstraints:
    topology:
    - key: topology.example.com/rack
```

Trong quá trình lập lịch, scheduler trước hết chọn một availability zone cho `workload-root`. Sau đó
scheduler chia nhỏ các node trong zone đó theo rack để tìm các placement rack khả thi cho
`workload-workers` và `workload-driver` trong zone đã chọn.

Ví dụ, xét một cluster có năm node được gắn label như sau:

| Node | `topology.example.com/zone` | `topology.example.com/rack` |
| --- | --- | --- |
| `node-a` | `zone-1` | `rack-1` |
| `node-b` | `zone-1` | `rack-1` |
| `node-c` | `zone-1` | `rack-2` |
| `node-d` | `zone-2` | `rack-1` |
| `node-e` | `zone-2` | `rack-3` |

Khi xử lý `workload-root`, scheduler đánh giá các placement ứng viên trên mọi node của cluster
dựa trên topology key `topology.example.com/zone`:

| Placement ứng viên được đánh giá | Các node trong placement ứng viên |
| --- | --- |
| `zone-1` | `node-a`, `node-b`, `node-c` |
| `zone-2` | `node-d`, `node-e` |

Khi đánh giá các placement ứng viên cho `workload-workers`, scheduler chỉ chia nhỏ các node
nằm trong placement mà `workload-root` đã giả định, dựa trên topology key `topology.example.com/rack`:

| Placement của nhóm cha | Placement ứng viên được đánh giá | Các node trong placement ứng viên |
| --- | --- | --- |
| `zone-1` | `rack-1` | `node-a`, `node-b` |
| `zone-1` | `rack-2` | `node-c` |
| `zone-2` | `rack-1` | `node-d` |
| `zone-2` | `rack-3` | `node-e` |

Các placement ứng viên được tạo cho PodGroup `workload-driver` cùng cấp giống hệt
những placement được tạo cho `workload-workers`, vì cả hai nhóm chỉ định cùng một topology key
(`topology.example.com/rack`).

## {{% heading "whatsnext" %}}

* Tìm hiểu về [chính sách của pod group](/docs/concepts/workloads/workload-api/policies/).
* Tìm hiểu về [các plugin liên quan đến Topology-aware Scheduling](/docs/concepts/scheduling-eviction/topology-aware-scheduling/)
* Đọc về thuật toán [gang scheduling](/docs/concepts/scheduling-eviction/gang-scheduling/).
* Tìm hiểu về [các building block lập lịch và thư viện workloadbuilder](/docs/concepts/workloads/workload-api/workloadbuilder/), bao gồm building block ràng buộc lập lịch.
