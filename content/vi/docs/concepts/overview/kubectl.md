---
title: Công cụ dòng lệnh kubectl
content_type: concept
description: >
  kubectl là công cụ dòng lệnh chính để giao tiếp với một cluster Kubernetes. Trang này cung cấp cái nhìn tổng quan về kubectl và vai trò của nó trong hệ sinh thái Kubernetes.
weight: 50
card:
  name: concepts
  title: kubectl
  weight: 40
---

<!-- overview -->

{{< glossary_definition prepend="Kubernetes cung cấp" term_id="kubectl" length="short" >}}

Công cụ `kubectl` giao tiếp với cluster của bạn thông qua [Kubernetes API](/docs/concepts/overview/kubernetes-api/).
Để cấu hình, `kubectl` tìm kiếm một tệp có tên là `config` trong thư mục `$HOME/.kube`.
Bạn có thể chỉ định các tệp [kubeconfig](/docs/concepts/configuration/organize-cluster-access-kubeconfig/)
khác bằng cách thiết lập biến môi trường `KUBECONFIG` hoặc thiết lập cờ
[`--kubeconfig`](/docs/concepts/configuration/organize-cluster-access-kubeconfig/).

<!-- body -->

## Vai trò của kubectl {#role-of-kubectl}

Công cụ `kubectl` là giao diện chính để tạo, kiểm tra, cập nhật và xóa các đối tượng Kubernetes.
Nó bổ trợ cho [Các thành phần của Kubernetes](/docs/concepts/overview/components/) chạy bên trong cluster của bạn
và [Kubernetes API](/docs/concepts/overview/kubernetes-api/) mà các thành phần đó triển khai.
Dù bạn chạy `kubectl` từ máy tính cá nhân hay từ một Pod bên trong cluster, nó đều gửi yêu cầu tới API server.
Các client khác, chẳng hạn như [thư viện client](/docs/reference/using-api/client-libraries/) và các bảng điều khiển web
như [Headlamp](https://headlamp.dev/), cũng giao tiếp thông qua cùng API này.

## Cách hoạt động của kubectl {#how-kubectl-works}

Công cụ `kubectl` kết nối tới API server và xác thực bằng cluster, user và context được định nghĩa trong tệp
[kubeconfig](/docs/concepts/configuration/organize-cluster-access-kubeconfig/) của bạn.
Khi bạn chạy `kubectl` từ bên ngoài cluster, nó sử dụng tệp kubeconfig để tìm địa chỉ API server và thông tin xác thực.
Khi `kubectl` chạy bên trong một Pod (ví dụ, trong một pipeline CI/CD), nó có thể sử dụng xác thực trong cluster (in-cluster authentication)
dựa trên ServiceAccount token được mount vào Pod.

Khi bạn chạy một lệnh, `kubectl` chuyển đổi ý định của bạn thành một hoặc nhiều yêu cầu HTTP gửi tới
[Kubernetes API](/docs/concepts/overview/kubernetes-api/). API server xác thực từng yêu cầu,
áp dụng nó vào trạng thái cluster được lưu trong {{< glossary_tooltip text="etcd" term_id="etcd" >}} và
trả về kết quả. Điều này có nghĩa là mọi hành động của `kubectl`, dù là tạo một Deployment hay đọc log,
đều đi theo cùng một luồng dựa trên API.

Vì tệp kubeconfig của bạn có thể định nghĩa nhiều cluster, user và context, bạn có thể dùng `kubectl` để
chuyển đổi giữa các cluster mà không cần cấu hình lại môi trường. Chạy `kubectl config use-context` để
thay đổi context đang hoạt động.

## Những việc bạn có thể làm với kubectl {#what-you-can-do-with-kubectl}

Công cụ `kubectl` hỗ trợ nhiều thao tác, thuộc các nhóm chính sau:

* **Quản lý tài nguyên** – Tạo, cập nhật và xóa các đối tượng như Pod, Deployment và Service.
  Sử dụng `kubectl apply` để quản lý khai báo từ các tệp cấu hình.
* **Kiểm tra trạng thái cluster** – Liệt kê và mô tả các đối tượng, xem sự kiện và kiểm tra mức sử dụng tài nguyên.
* **Gỡ lỗi** – Xem log từ các container, thực thi lệnh bên trong một container đang chạy hoặc port-forward tới một Pod.
* **Vận hành cluster** – Drain node để bảo trì, cordon node để ngăn các workload mới và quản lý cấu hình cluster.
* **Viết script và tự động hóa** – Định dạng đầu ra dưới dạng JSON, YAML hoặc các cột tùy chỉnh bằng [JSONPath](/docs/reference/kubectl/jsonpath/) để sử dụng trong script và pipeline.

Để xem cú pháp, tài liệu tham chiếu lệnh và ví dụ, xem [tài liệu tham chiếu kubectl](/docs/reference/kubectl/).

## Khai báo và mệnh lệnh {#declarative-vs-imperative}

Đối với các workload production, hãy ưu tiên [quản lý đối tượng khai báo](/docs/concepts/overview/working-with-objects/object-management/)
bằng `kubectl apply` cùng các tệp cấu hình được quản lý phiên bản.
Quản lý khai báo giúp bạn theo dõi thay đổi, cộng tác và tích hợp với các quy trình GitOps.
Các lệnh mệnh lệnh (chẳng hạn `kubectl create` hoặc `kubectl run`) hữu ích cho phát triển và thử nghiệm,
nhưng khó tái lập và kiểm toán hơn.

## Mở rộng kubectl với plugin {#extending-kubectl-with-plugins}

Bạn có thể mở rộng `kubectl` bằng các [plugin](/docs/tasks/extend-kubectl/kubectl-plugins/) bổ sung thêm các
lệnh con mới. Plugin là các tệp thực thi độc lập tuân theo quy ước đặt tên `kubectl-<plugin-name>`.
Cộng đồng Kubernetes duy trì nhiều plugin, và bạn có thể quản lý chúng bằng trình quản lý plugin
[Krew](https://krew.sigs.io/).

## Khả năng tương thích phiên bản {#version-compatibility}

Công cụ `kubectl` hỗ trợ độ lệch phiên bản cộng hoặc trừ một phiên bản minor so với
control plane của cluster. Ví dụ, `kubectl` v1.32 hoạt động với các control plane ở phiên bản v1.31, v1.32 và v1.33.
Sử dụng phiên bản tương thích giúp tránh các hành vi không mong muốn. Xem
[chính sách độ lệch phiên bản](/releases/version-skew-policy/) để biết chi tiết.

## {{% heading "whatsnext" %}}

* Đọc [tài liệu tham chiếu kubectl](/docs/reference/kubectl/) để xem cú pháp và chi tiết lệnh.
* [Cài đặt kubectl](/docs/tasks/tools/#kubectl) trên máy của bạn.
* Tìm hiểu về [Kubernetes API](/docs/concepts/overview/kubernetes-api/) mà `kubectl` sử dụng.
* Xem lại [Các thành phần của Kubernetes](/docs/concepts/overview/components/) tạo nên một cluster.
* Khám phá [Quản lý đối tượng](/docs/concepts/overview/working-with-objects/object-management/) và cấu hình khai báo.
* Kiểm tra [chính sách độ lệch phiên bản](/releases/version-skew-policy/) để biết các tổ hợp phiên bản được hỗ trợ.
