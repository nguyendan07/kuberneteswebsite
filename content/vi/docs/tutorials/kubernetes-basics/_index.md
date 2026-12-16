---
title: Học kiến thức cơ bản về Kubernetes
linkTitle: Học kiến thức cơ bản về Kubernetes
no_list: true
weight: 10
content_type: concept
card:
  name: tutorials
  weight: 20
  title: Hướng dẫn những điều cơ bản
aliases:
- /vi/docs/tutorials/kubernetes-basics/create-cluster/cluster-interactive/
- /vi/docs/tutorials/kubernetes-basics/deploy-app/deploy-interactive/
- /vi/docs/tutorials/kubernetes-basics/explore/explore-interactive/
---

## {{% heading "objectives" %}}

Hướng dẫn này cung cấp những kiến thức cơ bản về hệ thống điều phối cụm Kubernetes.
Mỗi mô-đun chứa một số thông tin cơ bản về các tính năng cũng như khái niệm chính của
Kubernetes, kèm theo một hướng dẫn để bạn làm theo.

Bằng các hướng dẫn này, bạn có thể học cách:

* Triển khai một ứng dụng container trong một cluster.
* Thay đổi quy mô triển khai.
* Cập nhật ứng dụng container lên phiên bản mới.
* Debug ứng dụng container.

## Kubernetes có thể làm những gì?

Với các dịch vụ web hiện đại, người dùng mong muốn các ứng dụng luôn sẵn sàng hoạt động 24/7
và các lập trình viên muốn triển khai các phiên bản của ứng dụng đó nhiều lần trong ngày.
Việc đóng gói ứng dụng vào container giúp giải quyết mục tiêu này, cho phép các ứng dụng được
phát hành và cập nhật một cách dễ dàng, nhanh chóng mà không có downtime. Kubernetes giúp bạn
đảm bảo các ứng dụng container chạy ở bất kì đâu và bất kì lúc nào bạn muốn, đồng thời giúp
chúng tìm thấy các tài nguyên và công cụ cần thiết để chạy. Kubernetes là nền tảng mã nguồn mở,
chạy được trong môi trường production, được thiết kế dựa trên kinh nghiệm tích lũy của Google
về điều phối container, kết hợp với những ý tưởng tốt nhất từ cộng đồng.

## Những mô-đun Kubernetes cơ bản

<!-- For translators, translate only the values of the 'alt' and 'title' keys -->
{{< tutorials/modules >}}
  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/create-cluster/cluster-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_01.svg?v=1469803628347"
      alt="Mô-đun 1"
      title="1. Tạo một cluster Kubernetes" >}}

  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_02.svg?v=1469803628347"
      alt="Mô-đun 2"
      title="2. Triển khai một ứng dụng" >}}

  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/explore/explore-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_03.svg?v=1469803628347"
      alt="Mô-đun 3"
      title="3. Khám phá ứng dụng" >}}

  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/expose/expose-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_04.svg?v=1469803628347"
      alt="Mô-đun 4"
      title="4. Công khai ứng dụng ra bên ngoài" >}}

  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/scale/scale-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_05.svg?v=1469803628347"
      alt="Mô-đun 5"
      title="5. Mở rộng ứng dụng" >}}

  {{< tutorials/module
      path="/docs/tutorials/kubernetes-basics/update/update-intro/"
      image="/docs/tutorials/kubernetes-basics/public/images/module_06.svg?v=1469803628347"
      alt="Mô-đun 6"
      title="6. Cập nhật ứng dụng" >}}
{{< /tutorials/modules >}}

## {{% heading "whatsnext" %}}

* Xem trang [Môi trường học tập](/docs/setup/learning-environment/) để biết thêm về các cluster dùng để thực hành và cách tự chạy một cluster.
