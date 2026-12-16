---
title: Cấu hình Pod nâng cao
api_metadata:
- apiVersion: "v1"
  kind: "Pod"
content_type: concept
weight: 180
---

<!-- overview -->

Trang này đề cập các chủ đề cấu hình Pod nâng cao, gồm [PriorityClass](#priorityclasses), [RuntimeClass](#runtimeclasses),
[security context](#security-context) trong Pod, và giới thiệu các khía cạnh của [lập lịch](/docs/concepts/scheduling-eviction/#scheduling).

<!-- body -->

## PriorityClass {#priorityclasses}

_PriorityClass_ cho phép bạn đặt mức độ quan trọng của Pod so với các Pod khác.
Nếu bạn gán một priority class cho Pod, Kubernetes sẽ đặt trường `.spec.priority` của Pod đó
dựa trên PriorityClass mà bạn đã chỉ định (bạn không thể đặt trực tiếp `.spec.priority`).
Khi một Pod không thể được lập lịch, và nguyên nhân là thiếu tài nguyên, {{< glossary_tooltip term_id="kube-scheduler" text="kube-scheduler" >}}
sẽ cố {{< glossary_tooltip text="preempt" term_id="preemption" >}} (đẩy ra) các Pod có độ ưu tiên thấp hơn,
để có thể lập lịch cho Pod có độ ưu tiên cao hơn.

PriorityClass là một đối tượng API có phạm vi cluster, ánh xạ tên priority class tới một giá trị ưu tiên là số nguyên. Số càng lớn thì độ ưu tiên càng cao.

### Định nghĩa một PriorityClass

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 10000
globalDefault: false
description: "Priority class for high-priority workloads"
```

### Chỉ định độ ưu tiên của Pod bằng PriorityClass

{{< highlight yaml "hl_lines=9" >}}
apiVersion: v1
kind: Pod
metadata:
  name: nginx
spec:
  containers:
  - name: nginx
    image: nginx
  priorityClassName: high-priority
{{< /highlight >}}

### PriorityClass có sẵn

Kubernetes cung cấp hai PriorityClass có sẵn:
- `system-cluster-critical`: Dành cho các thành phần hệ thống quan trọng đối với cluster
- `system-node-critical`: Dành cho các thành phần hệ thống quan trọng đối với từng node. Đây là độ ưu tiên cao nhất mà Pod có thể có trong Kubernetes.

Để biết thêm thông tin, xem [Pod Priority và Preemption](/docs/concepts/scheduling-eviction/pod-priority-preemption/).

## RuntimeClass {#runtimeclasses}

_RuntimeClass_ cho phép bạn chỉ định container runtime cấp thấp cho một Pod. Nó hữu ích khi bạn muốn chỉ định các container runtime khác nhau cho các loại Pod khác nhau, chẳng hạn khi cần mức cô lập hoặc tính năng runtime khác nhau.

### Ví dụ về Pod {#runtimeclass-pod-example}

{{< highlight yaml "hl_lines=6" >}}
apiVersion: v1
kind: Pod
metadata:
  name: mypod
spec:
  runtimeClassName: myclass
  containers:
  - name: mycontainer
    image: nginx
{{< /highlight >}}

[RuntimeClass](/docs/concepts/containers/runtime-class/) là một đối tượng có phạm vi cluster, đại diện cho một container runtime có sẵn trên một số hoặc tất cả node của bạn.

Quản trị viên cluster cài đặt và cấu hình các runtime cụ thể đứng sau RuntimeClass.

Họ có thể thiết lập cấu hình container runtime đặc biệt đó trên tất cả node, hoặc chỉ trên một số node.

Để biết thêm thông tin, xem tài liệu về [RuntimeClass](/docs/concepts/containers/runtime-class/).

## Cấu hình security context ở cấp Pod và cấp container {#security-context}

Trường `Security context` trong đặc tả Pod cung cấp khả năng kiểm soát chi tiết các thiết lập bảo mật cho Pod và container.

### `securityContext` áp dụng cho toàn Pod {#pod-level-security-context}

Một số khía cạnh bảo mật áp dụng cho toàn bộ Pod; với các khía cạnh khác,
bạn có thể muốn đặt giá trị mặc định mà không có ghi đè ở cấp container.

Dưới đây là ví dụ về cách dùng `securityContext` ở cấp Pod:

#### Ví dụ về Pod {#pod-level-security-context-example}

{{< highlight yaml "hl_lines=5-9" >}}
apiVersion: v1
kind: Pod
metadata:
  name: security-context-demo
spec:
  securityContext:  # This applies to the entire Pod
    runAsUser: 1000
    runAsGroup: 3000
    fsGroup: 2000
  containers:
  - name: sec-ctx-demo
    image: registry.k8s.io/e2e-test-images/agnhost:2.45
    command: ["sh", "-c", "sleep 1h"]
{{< /highlight >}}

### Security context ở cấp container {#container-level-security-context}

Bạn có thể chỉ định security context riêng cho một container cụ thể.
Dưới đây là một ví dụ:

#### Ví dụ về Pod {#container-level-security-context-example}

{{< highlight yaml "hl_lines=9-17" >}}
apiVersion: v1
kind: Pod
metadata:
  name: security-context-demo-2
spec:
  containers:
  - name: sec-ctx-demo-2
    image: gcr.io/google-samples/node-hello:1.0
    securityContext:
      allowPrivilegeEscalation: false
      runAsNonRoot: true
      runAsUser: 1000
      capabilities:
        drop:
        - ALL
      seccompProfile:
        type: RuntimeDefault
{{< /highlight >}}

### Các tùy chọn security context

- **User và Group ID**: Kiểm soát container chạy với user/group nào
- **Capability**: Thêm hoặc bỏ các Linux capability
- **Seccomp Profile**: Thiết lập các security computing profile
- **SELinux Options**: Cấu hình ngữ cảnh SELinux
- **AppArmor**: Cấu hình các profile AppArmor để kiểm soát truy cập bổ sung
- **Windows Options**: Cấu hình các thiết lập bảo mật dành riêng cho Windows

{{< caution title="Thận trọng" >}}
Bạn cũng có thể dùng `securityContext` của Pod để cho phép
[_chế độ privileged_](/docs/concepts/security/linux-kernel-security-constraints/#privileged-containers)
trong các container Linux. Chế độ privileged ghi đè nhiều thiết lập bảo mật khác trong `securityContext`.
Hãy tránh dùng thiết lập này trừ khi bạn không thể cấp các quyền tương đương bằng cách dùng các trường khác trong `securityContext`.
Bạn có thể chạy container Windows ở một chế độ privileged tương tự
bằng cách đặt cờ `windowsOptions.hostProcess` trong
security context cấp Pod. Để biết chi tiết và hướng dẫn, xem
[Tạo Windows HostProcess Pod](/docs/tasks/configure-pod-container/create-hostprocess-pod/).
{{< /caution >}}

Để biết thêm thông tin, xem [Cấu hình Security Context cho Pod hoặc Container](/docs/tasks/configure-pod-container/security-context/).

## Tác động đến quyết định lập lịch Pod {#scheduling}

Kubernetes cung cấp nhiều cơ chế để kiểm soát Pod của bạn được lập lịch lên node nào.

### Node selector

Dạng ràng buộc chọn node đơn giản nhất:

{{< highlight yaml "hl_lines=9-11" >}}
apiVersion: v1
kind: Pod
metadata:
  name: nginx
spec:
  containers:
  - name: nginx
    image: nginx
  nodeSelector:
    disktype: ssd
{{< /highlight >}}

### Node affinity

Node affinity cho phép bạn chỉ định các quy tắc ràng buộc Pod có thể được lập lịch lên những node nào. Dưới đây là ví dụ về một Pod ưu tiên chạy trên các node được gắn label thuộc một châu lục cụ thể, chọn dựa trên giá trị của label [`topology.kubernetes.io/zone`](/docs/reference/labels-annotations-taints/#topologykubernetesiozone).

{{< highlight yaml "hl_lines=6-15" >}}
apiVersion: v1
kind: Pod
metadata:
  name: with-node-affinity
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
        - matchExpressions:
          - key: topology.kubernetes.io/zone
            operator: In
            values:
            - antarctica-east1
            - antarctica-west1
  containers:
  - name: with-node-affinity
    image: registry.k8s.io/pause:3.8
{{< /highlight >}}

### Pod affinity và anti-affinity

Ngoài node affinity, bạn cũng có thể ràng buộc Pod được lập lịch lên node nào dựa trên label của _các Pod khác_ đang chạy trên node. Pod affinity cho phép bạn chỉ định các quy tắc về vị trí đặt một Pod so với các Pod khác.

{{< highlight yaml "hl_lines=6-15" >}}
apiVersion: v1
kind: Pod
metadata:
  name: with-pod-affinity
spec:
  affinity:
    podAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
      - labelSelector:
          matchExpressions:
          - key: app
            operator: In
            values:
            - database
        topologyKey: topology.kubernetes.io/zone
  containers:
  - name: with-pod-affinity
    image: registry.k8s.io/pause:3.8
{{< /highlight >}}

### Toleration

_Toleration_ cho phép Pod được lập lịch lên các node có taint tương ứng:

{{< highlight yaml "hl_lines=9-13" >}}
apiVersion: v1
kind: Pod
metadata:
  name: mypod
spec:
  containers:
  - name: myapp
    image: nginx
  tolerations:
  - key: "key"
    operator: "Equal"
    value: "value"
    effect: "NoSchedule"
{{< /highlight >}}

Để biết thêm thông tin, xem [Gán Pod vào Node](/docs/concepts/scheduling-eviction/assign-pod-node/).

## Pod overhead

Pod overhead cho phép bạn tính đến tài nguyên mà hạ tầng của Pod tiêu thụ, cộng thêm vào các yêu cầu và giới hạn của container.

{{< highlight yaml "hl_lines=7-10" >}}
---
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: kvisor-runtime
handler: kvisor-runtime
overhead:
  podFixed:
    memory: "2Gi"
    cpu: "500m"
---
apiVersion: v1
kind: Pod
metadata:
  name: mypod
spec:
  runtimeClassName: kvisor-runtime
  containers:
  - name: myapp
    image: nginx
    resources:
      requests:
        memory: "64Mi"
        cpu: "250m"
      limits:
        memory: "128Mi"
        cpu: "500m"
{{< /highlight >}}


## {{% heading "whatsnext" %}}

* Đọc về [Pod Priority và Preemption](/docs/concepts/scheduling-eviction/pod-priority-preemption/)
* Đọc về [RuntimeClass](/docs/concepts/containers/runtime-class/)
* Khám phá [Cấu hình Security Context cho Pod hoặc Container](/docs/tasks/configure-pod-container/security-context/)
* Tìm hiểu cách Kubernetes [gán Pod vào Node](/docs/concepts/scheduling-eviction/assign-pod-node/)
* [Pod Overhead](/docs/concepts/scheduling-eviction/pod-overhead/)
