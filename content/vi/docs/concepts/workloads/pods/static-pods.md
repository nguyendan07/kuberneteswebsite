---
title: "Static Pod"
content_type: concept
weight: 150
---

_Static Pod_ được daemon kubelet quản lý trực tiếp trên một node cụ thể,
mà không có {{< glossary_tooltip text="API server" term_id="kube-apiserver" >}}
theo dõi chúng.
Khác với các Pod do control plane quản lý (ví dụ, một
{{< glossary_tooltip text="Deployment" term_id="deployment" >}}),
kubelet theo dõi từng static Pod và khởi động lại nó nếu nó bị lỗi.

Static Pod luôn được gắn với một {{< glossary_tooltip text="kubelet" term_id="kubelet" >}} trên một node cụ thể.

Công dụng chính của static Pod là chạy một control plane tự lưu trữ (self-hosted): nói cách khác,
dùng kubelet để giám sát từng
[thành phần của control plane](/docs/concepts/overview/components/#control-plane-components).
Ví dụ, [kubeadm](/docs/reference/setup-tools/kubeadm/) dùng static Pod để chạy
`kube-apiserver`, `kube-controller-manager`, `kube-scheduler` và `etcd` trên các node control plane.

{{< note title="Lưu ý" >}}
Nếu cluster của bạn chạy các thành phần control plane dưới dạng Pod, nhiều khả năng chúng là
static Pod. Bạn có thể nhận ra các mirror Pod của chúng trong namespace `kube-system`
qua annotation `kubernetes.io/config.mirror`.
{{< /note >}}

## Mirror Pod {#mirror-pods}

Kubelet tự động cố gắng tạo một
{{< glossary_tooltip text="mirror Pod" term_id="mirror-pod" >}}
trên API server của Kubernetes cho mỗi static Pod.
Điều này có nghĩa là các Pod đang chạy trên một node có thể thấy được trên API server,
nhưng không thể điều khiển từ đó.
Tên Pod sẽ có hậu tố là hostname của node, đứng sau một dấu gạch nối.

Kubelet chuyển các {{< glossary_tooltip text="label" term_id="label" >}}
từ static Pod sang mirror Pod. Bạn có thể dùng các label đó như bình thường qua
{{< glossary_tooltip text="selector" term_id="selector" >}}.

Nếu bạn thử dùng `kubectl` để xóa mirror Pod khỏi API server,
kubelet _không_ xóa static Pod. Kubelet sẽ tạo lại
mirror Pod.

## Hạn chế {#limitations}

Spec của một static Pod không thể tham chiếu tới các đối tượng API khác,
chẳng hạn {{< glossary_tooltip text="ServiceAccount" term_id="service-account" >}},
{{< glossary_tooltip text="ConfigMap" term_id="configmap" >}} hoặc
{{< glossary_tooltip text="Secret" term_id="secret" >}}.

Static Pod không hỗ trợ [ephemeral container](/docs/concepts/workloads/pods/ephemeral-containers/).

## Static Pod so với DaemonSet {#static-pods-vs-daemonsets}

<!-- Source: tasks/configure-pod-container/static-pod/ -->
Nếu bạn đang chạy Kubernetes dạng cluster và dùng static Pod để chạy một Pod
trên mọi node, có lẽ bạn nên dùng
{{< glossary_tooltip text="DaemonSet" term_id="daemonset" >}} thay thế.

Static Pod không do control plane quản lý, nên không thể rollout,
rollback hay scale bằng các cơ chế Kubernetes tiêu chuẩn. DaemonSet cung cấp
những khả năng này và là cách được khuyến nghị để chạy các workload cấp node.

Static Pod được kubelet khởi động trước khi API server sẵn sàng, điều này
khiến chúng phù hợp để bootstrap các thành phần control plane. DaemonSet đòi hỏi
một control plane đang chạy.

## {{% heading "whatsnext" %}}

- Tìm hiểu cách [tạo static Pod](/docs/tasks/configure-pod-container/static-pod/).
- Tìm hiểu về [các thành phần của Kubernetes](/docs/concepts/overview/components/) và cách control plane dùng static Pod.
- Tìm hiểu về [DaemonSet](/docs/concepts/workloads/controllers/daemonset/) như một lựa chọn thay thế cho static Pod.
