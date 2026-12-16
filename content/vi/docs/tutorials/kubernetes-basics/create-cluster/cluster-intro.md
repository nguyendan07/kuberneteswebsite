---
title: Dùng Minikube để tạo một Cluster
content_type: tutorial
weight: 10
---

## {{% heading "objectives" %}}

* Tìm hiểu Kubernetes cluster là gì.
* Tìm hiểu Minikube là gì.
* Khởi động một Kubernetes cluster trên máy tính của bạn.

## {{% heading "prerequisites" %}}

Hướng dẫn này giả định bạn đã cài đặt `minikube`.
Xem [minikube start](https://minikube.sigs.k8s.io/docs/start/) để biết cách cài đặt.
{{< note >}}
Chỉ thực hiện các hướng dẫn trong **step 1: Installation**. Phần còn lại được trình bày ngay trong hướng dẫn này.
{{< /note >}}

Bạn cũng cần cài đặt `kubectl`.
Xem [Cài đặt các công cụ](/docs/tasks/tools/#kubectl) để biết cách cài đặt.

Các lệnh shell trong hướng dẫn này dùng cú pháp POSIX shell, được hỗ trợ bởi
shell mặc định trên hầu hết các hệ thống Linux và macOS (ví dụ: bash, zsh hoặc sh).
Người dùng Windows phải dùng một shell tương thích POSIX như
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
hoặc [Git Bash](https://gitforwindows.org/) để chạy các lệnh đúng như được viết.
Các lệnh dùng `export`, `$()` và những cấu trúc tương tự **không** tương thích
với PowerShell hay Windows Command Prompt.

## Kubernetes Cluster

{{% alert %}}
_Kubernetes là một nền tảng mã nguồn mở, đạt chuẩn production, điều phối
việc sắp đặt (scheduling) và thực thi các container ứng dụng
trong và giữa các cluster máy tính._
{{% /alert %}}

**Kubernetes điều phối một cluster máy tính có tính sẵn sàng cao, được kết nối
để hoạt động như một khối thống nhất.** Các abstraction trong Kubernetes cho phép bạn triển khai
các ứng dụng container hóa lên cluster mà không gắn chúng với từng máy cụ thể.
Để tận dụng mô hình triển khai mới này, ứng dụng cần được đóng gói theo cách
tách chúng khỏi từng máy chủ riêng lẻ: chúng cần được container hóa.
Ứng dụng container hóa linh hoạt và sẵn sàng hơn so với các mô hình triển khai trước đây,
khi ứng dụng được cài trực tiếp lên từng máy cụ thể dưới dạng các package gắn chặt
với máy chủ. **Kubernetes tự động hóa việc phân phối và lập lịch các
container ứng dụng trên cluster theo cách hiệu quả hơn.** Kubernetes là một
nền tảng mã nguồn mở và đã sẵn sàng cho production.

Một Kubernetes cluster gồm hai loại tài nguyên:

* **Control Plane** điều phối cluster
* **Node** là các máy worker chạy ứng dụng

### Sơ đồ cluster

{{< figure src="/docs/tutorials/kubernetes-basics/public/images/module_01_cluster.svg" style="width: 100%;" >}}

**Control Plane chịu trách nhiệm quản lý cluster.** Control Plane
điều phối mọi hoạt động trong cluster của bạn, chẳng hạn lập lịch ứng dụng, duy trì
trạng thái mong muốn của ứng dụng, mở rộng ứng dụng và triển khai các bản cập nhật mới.

{{% alert %}}
_Control Plane quản lý cluster và các Node dùng để chạy
các ứng dụng._
{{% /alert %}}

**Node là một máy ảo hoặc một máy tính vật lý đóng vai trò máy worker trong một
Kubernetes cluster.** Mỗi Node có một Kubelet, là agent để quản lý Node và
giao tiếp với control plane của Kubernetes. Node cũng nên có các công cụ
xử lý thao tác container, chẳng hạn {{< glossary_tooltip text="containerd" term_id="containerd" >}}
hoặc {{< glossary_tooltip term_id="cri-o" >}}. Một mô hình triển khai phổ biến và được hỗ trợ
là chạy các thành phần control plane của Kubernetes trên các control plane Node chuyên dụng.

Khi bạn triển khai ứng dụng trên Kubernetes, bạn yêu cầu control plane khởi động
các container ứng dụng. Control plane lập lịch để các container chạy trên
các Node của cluster. **Các thành phần ở cấp Node, như kubelet, giao tiếp
với control plane thông qua [Kubernetes API](/docs/concepts/overview/kubernetes-api/)**
mà control plane cung cấp. Người dùng cuối cũng có thể dùng trực tiếp Kubernetes API
để tương tác với cluster.

Một Kubernetes cluster có thể được triển khai trên máy vật lý hoặc máy ảo. Để
bắt đầu phát triển với Kubernetes, bạn có thể dùng Minikube. Minikube là một bản triển khai
Kubernetes gọn nhẹ, tạo một máy ảo trên máy cục bộ của bạn và triển khai một
cluster đơn giản chỉ có một Node. Minikube có sẵn cho các hệ thống Linux, macOS
và Windows. Minikube CLI cung cấp các thao tác khởi tạo cơ bản để
làm việc với cluster, gồm start, stop, status và delete.

## Tạo một minikube cluster

Để khởi động một minikube cluster:

```shell
minikube start
```

Để kiểm tra trạng thái của cluster:

```shell
minikube status
```

Để xem hướng dẫn đầy đủ, gồm triển khai ứng dụng đầu tiên và khám phá Kubernetes dashboard, xem hướng dẫn [Hello Minikube](/docs/tutorials/hello-minikube/).

## {{% heading "whatsnext" %}}

* Hướng dẫn [Triển khai một ứng dụng](/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/).
* Tìm hiểu thêm về [Kiến trúc cluster](/docs/concepts/architecture/).
