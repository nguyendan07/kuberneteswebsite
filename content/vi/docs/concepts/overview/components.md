---
title: Các thành phần của Kubernetes
content_type: concept
description: >
  Tổng quan về các thành phần chính tạo nên một cluster Kubernetes.
weight: 10
theme_lock: light
card:
  title: Các thành phần của một cluster
  name: concepts
  weight: 20
---

<!-- overview -->

Trang này cung cấp cái nhìn tổng quan ở mức cao về các thành phần thiết yếu tạo nên một cluster Kubernetes.

{{< figure src="/images/docs/components-of-kubernetes.svg" alt="Các thành phần của Kubernetes" caption="Các thành phần của một cluster Kubernetes" class="diagram-large" clicktozoom="true" >}}

<!-- body -->

## Các thành phần cốt lõi {#core-components}

Một cluster Kubernetes bao gồm một control plane và một hoặc nhiều worker node.
Dưới đây là tổng quan ngắn gọn về các thành phần chính:

### Các thành phần Control Plane {#control-plane-components}

Quản lý trạng thái tổng thể của cluster:

[kube-apiserver](/docs/concepts/architecture/#kube-apiserver)
: Máy chủ thành phần cốt lõi expose HTTP API của Kubernetes.

[etcd](/docs/concepts/architecture/#etcd)
: Kho lưu trữ key-value nhất quán và có tính sẵn sàng cao cho toàn bộ dữ liệu của API server.

[kube-scheduler](/docs/concepts/architecture/#kube-scheduler)
: Tìm kiếm các Pod chưa được gán vào node nào và lập lịch từng Pod vào một node phù hợp.

[kube-controller-manager](/docs/concepts/architecture/#kube-controller-manager)
: Chạy các {{< glossary_tooltip text="controller" term_id="controller" >}} để hiện thực hành vi của Kubernetes API.

[cloud-controller-manager](/docs/concepts/architecture/#cloud-controller-manager) (tùy chọn)
: Tích hợp với (các) nhà cung cấp cloud bên dưới.

### Các thành phần trên Node {#node-components}

Chạy trên mọi node, duy trì các Pod đang chạy và cung cấp môi trường thực thi Kubernetes:

[kubelet](/docs/concepts/architecture/#kubelet)
: Đảm bảo các Pod đang chạy, bao gồm cả các container bên trong chúng.

[kube-proxy](/docs/concepts/architecture/#kube-proxy) (tùy chọn)
: Duy trì các quy tắc mạng trên các node để hiện thực {{< glossary_tooltip text="Service" term_id="service" >}}.

[Container runtime](/docs/concepts/architecture/#container-runtime)
: Phần mềm chịu trách nhiệm chạy các container. Đọc
  [Container Runtimes](/docs/setup/production-environment/container-runtimes/) để tìm hiểu thêm.

{{% thirdparty-content single="true" %}}

Cluster của bạn có thể cần thêm phần mềm bổ sung trên mỗi node; ví dụ, bạn cũng có thể
chạy [systemd](https://systemd.io/) trên một Linux node để giám sát các thành phần cục bộ.

## Các Addon {#addons}

Addon mở rộng chức năng của Kubernetes. Một vài ví dụ quan trọng bao gồm:

[DNS](/docs/concepts/architecture/#dns)
: Cho phân giải DNS trên toàn cluster.

[Web UI](/docs/concepts/architecture/#web-ui-dashboard) (Dashboard)
: Cho quản lý cluster thông qua giao diện web.

[Giám sát tài nguyên Container](/docs/concepts/architecture/#container-resource-monitoring)
: Cho thu thập và lưu trữ các metric của container.

[Ghi log ở cấp độ Cluster](/docs/concepts/architecture/#cluster-level-logging)
: Cho lưu trữ log của container vào một kho log tập trung.

## Tính linh hoạt trong kiến trúc {#flexibility-in-architecture}

Kubernetes cho phép linh hoạt trong cách triển khai và quản lý các thành phần này.
Kiến trúc có thể được điều chỉnh theo nhiều nhu cầu khác nhau, từ môi trường phát triển nhỏ
đến các triển khai production quy mô lớn.

Để biết thông tin chi tiết hơn về từng thành phần và các cách khác nhau để cấu hình
kiến trúc cluster, xem trang [Kiến trúc Cluster](/docs/concepts/architecture/).
