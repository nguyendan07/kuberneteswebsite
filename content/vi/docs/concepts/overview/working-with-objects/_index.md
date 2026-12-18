---
title: Đối tượng trong Kubernetes
content_type: concept
weight: 30
description: >
  Các đối tượng Kubernetes là những thực thể bền vững trong hệ thống Kubernetes.
  Kubernetes sử dụng các thực thể này để biểu diễn trạng thái của cluster của bạn.
  Tìm hiểu về mô hình đối tượng của Kubernetes và cách làm việc với các đối tượng này.
simple_list: true
card:
  name: concepts
  weight: 40
---

<!-- overview -->

Trang này giải thích cách các đối tượng Kubernetes được biểu diễn trong Kubernetes API, và cách bạn có thể
mô tả chúng ở định dạng `.yaml`.

<!-- body -->

## Hiểu về các đối tượng Kubernetes {#kubernetes-objects}

*Đối tượng Kubernetes* (Kubernetes objects) là các thực thể bền vững trong hệ thống Kubernetes. Kubernetes sử dụng
những thực thể này để biểu diễn trạng thái của cluster. Cụ thể, chúng có thể mô tả:

* Những ứng dụng được container hóa nào đang chạy (và trên các node nào)
* Các tài nguyên sẵn có cho những ứng dụng đó
* Các chính sách về cách những ứng dụng đó hoạt động, chẳng hạn như chính sách khởi động lại, nâng cấp và chịu lỗi

Một đối tượng Kubernetes là một "bản ghi ý định" (record of intent) -- một khi bạn tạo đối tượng, hệ thống Kubernetes
sẽ liên tục làm việc để đảm bảo đối tượng đó tồn tại. Bằng cách tạo một đối tượng, bạn đang
cho hệ thống Kubernetes biết bạn muốn workload của cluster trông như thế nào; đây là
*trạng thái mong muốn* (desired state) của cluster.

Để làm việc với các đối tượng Kubernetes—dù là tạo, chỉnh sửa hay xóa—bạn cần sử dụng
[Kubernetes API](/docs/concepts/overview/kubernetes-api/). Ví dụ, khi bạn dùng giao diện dòng lệnh `kubectl`,
CLI sẽ thay bạn thực hiện các lời gọi Kubernetes API cần thiết. Bạn cũng có thể sử dụng
Kubernetes API trực tiếp trong các chương trình của mình bằng một trong các
[Thư viện Client](/docs/reference/using-api/client-libraries/).

### Spec và status của đối tượng {#object-spec-and-status}

Hầu hết mọi đối tượng Kubernetes đều bao gồm hai trường đối tượng lồng nhau chi phối
cấu hình của đối tượng: *`spec`* của đối tượng và *`status`* của đối tượng.
Đối với các đối tượng có `spec`, bạn phải thiết lập trường này khi tạo đối tượng,
cung cấp mô tả về các đặc tính bạn muốn tài nguyên đó có:
_trạng thái mong muốn_ (desired state) của nó.

Trường `status` mô tả _trạng thái hiện tại_ (current state) của đối tượng, được cung cấp và cập nhật
bởi hệ thống Kubernetes và các thành phần của nó.
{{< glossary_tooltip text="Control plane" term_id="control-plane" >}} của Kubernetes liên tục
và chủ động quản lý trạng thái thực tế của mọi đối tượng để khớp với trạng thái mong muốn bạn đã
cung cấp.

Ví dụ: trong Kubernetes, một Deployment là một đối tượng có thể đại diện cho một
ứng dụng đang chạy trên cluster của bạn. Khi bạn tạo Deployment, bạn
có thể thiết lập `spec` của Deployment để chỉ định rằng bạn muốn ba bản sao của
ứng dụng đang chạy. Hệ thống Kubernetes đọc `spec` của Deployment
và khởi chạy ba thực thể của ứng dụng bạn mong muốn--đồng thời cập nhật
`status` để khớp với `spec` của bạn. Nếu bất kỳ thực thể nào trong số đó bị lỗi
(một sự thay đổi về `status`), hệ thống Kubernetes sẽ phản hồi lại sự khác biệt
giữa `spec` và `status` bằng cách thực hiện điều chỉnh--trong trường hợp này là khởi chạy
một thực thể thay thế.

Để biết thêm thông tin về `spec`, `status` và `metadata` của đối tượng, xem
[Quy ước Kubernetes API](https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md).

### Mô tả một đối tượng Kubernetes {#describing-a-kubernetes-object}

Khi tạo một đối tượng trong Kubernetes, bạn phải cung cấp `spec` của đối tượng mô tả
trạng thái mong muốn của nó, cùng với một số thông tin cơ bản về đối tượng (chẳng hạn như tên). Khi bạn sử dụng
Kubernetes API để tạo đối tượng (trực tiếp hoặc qua `kubectl`), yêu cầu API đó phải
bao gồm thông tin này dưới dạng JSON trong phần thân yêu cầu (request body).
Thông thường nhất, bạn cung cấp thông tin cho `kubectl` trong một tệp được gọi là _manifest_.
Theo quy ước, manifest có định dạng YAML (bạn cũng có thể dùng định dạng JSON).
Các công cụ như `kubectl` sẽ chuyển đổi thông tin từ manifest thành JSON hoặc một định dạng
tuần tự hóa được hỗ trợ khác khi gửi yêu cầu API qua HTTP.

Dưới đây là một manifest ví dụ cho thấy các trường bắt buộc và `spec` đối tượng cho một Kubernetes
Deployment:

{{% code_sample file="application/deployment.yaml" %}}

Một cách để tạo Deployment bằng tệp manifest như trên là sử dụng lệnh
[`kubectl apply`](/docs/reference/generated/kubectl/kubectl-commands#apply)
trong giao diện dòng lệnh `kubectl`, truyền tệp `.yaml` làm đối số. Dưới đây là một ví dụ:

```shell
kubectl apply -f https://k8s.io/examples/application/deployment.yaml
```

Đầu ra sẽ tương tự như sau:

```
deployment.apps/nginx-deployment created
```

### Các trường bắt buộc {#required-fields}

Trong manifest (tệp YAML hoặc JSON) cho đối tượng Kubernetes bạn muốn tạo, bạn cần thiết lập giá trị cho
các trường sau:

* `apiVersion` - Phiên bản Kubernetes API nào bạn đang dùng để tạo đối tượng này
* `kind` - Loại đối tượng bạn muốn tạo
* `metadata` - Dữ liệu giúp định danh duy nhất đối tượng, bao gồm chuỗi `name`, `UID` và `namespace` tùy chọn
* `spec` - Trạng thái bạn mong muốn cho đối tượng

Định dạng chính xác của `spec` khác nhau đối với mỗi đối tượng Kubernetes và chứa
các trường lồng nhau đặc thù cho đối tượng đó. [Tài liệu tham chiếu Kubernetes API](/docs/reference/kubernetes-api/)
có thể giúp bạn tìm định dạng `spec` cho tất cả các đối tượng bạn có thể tạo bằng Kubernetes.

Ví dụ, xem [trường `spec`](/docs/reference/kubernetes-api/workload-resources/pod-v1/#PodSpec)
trong tài liệu tham chiếu Pod API.
Với mỗi Pod, trường `.spec` chỉ định Pod và trạng thái mong muốn của nó (chẳng hạn tên container image cho
từng container trong Pod đó).
Một ví dụ khác về đặc tả đối tượng là
[trường `spec`](/docs/reference/kubernetes-api/workload-resources/stateful-set-v1/#StatefulSetSpec)
trong StatefulSet API. Với StatefulSet, trường `.spec` chỉ định StatefulSet và
trạng thái mong muốn của nó.
Bên trong `.spec` của một StatefulSet là một [template](/docs/concepts/workloads/pods/#pod-templates)
cho các đối tượng Pod. Template đó mô tả các Pod mà StatefulSet controller sẽ tạo ra để
đáp ứng đặc tả của StatefulSet.
Các loại đối tượng khác nhau cũng có thể có `.status` khác nhau; một lần nữa, các trang tài liệu tham chiếu API
mô tả chi tiết cấu trúc của trường `.status` đó và nội dung của nó cho từng loại đối tượng khác nhau.

Xem [Thực hành tốt nhất về cấu hình Kubernetes](/blog/2025/11/25/configuration-good-practices/) để biết thêm
thông tin về cách viết tệp cấu hình YAML.

## Xác thực trường phía máy chủ {#server-side-field-validation}

Bắt đầu từ Kubernetes v1.25, API server cung cấp tính năng
[xác thực trường (field validation)](/docs/reference/using-api/api-concepts/#field-validation) phía máy chủ
giúp phát hiện các trường không được nhận diện hoặc bị trùng lặp trong một đối tượng. Nó cung cấp toàn bộ chức năng
của `kubectl --validate` ở phía máy chủ.

Công cụ `kubectl` sử dụng cờ `--validate` để thiết lập mức độ xác thực trường. Cờ này chấp nhận các
giá trị `ignore`, `warn` và `strict`, đồng thời cũng chấp nhận các giá trị `true` (tương đương `strict`)
và `false` (tương đương `ignore`). Thiết lập xác thực mặc định của `kubectl` là `--validate=true`.

`Strict`
: Xác thực trường nghiêm ngặt, báo lỗi khi xác thực thất bại

`Warn`
: Thực hiện xác thực trường, nhưng các lỗi được hiển thị dưới dạng cảnh báo thay vì làm thất bại yêu cầu

`Ignore`
: Không thực hiện xác thực trường phía máy chủ

Khi `kubectl` không thể kết nối tới một API server hỗ trợ xác thực trường, nó sẽ quay về
sử dụng xác thực phía client. Kubernetes 1.27 và các phiên bản mới hơn luôn hỗ trợ xác thực trường;
các bản phát hành Kubernetes cũ hơn có thể không hỗ trợ. Nếu cluster của bạn cũ hơn v1.27, hãy kiểm tra tài liệu
cho phiên bản Kubernetes của bạn.

## {{% heading "whatsnext" %}}

Nếu bạn mới làm quen với Kubernetes, hãy đọc thêm về các chủ đề sau:

* [Pod](/docs/concepts/workloads/pods/) — các đối tượng Kubernetes cơ bản quan trọng nhất.
* Đối tượng [Deployment](/docs/concepts/workloads/controllers/deployment/).
* [Controller](/docs/concepts/architecture/controller/) trong Kubernetes.
* [kubectl](/docs/reference/kubectl/) và [các lệnh kubectl](/docs/reference/generated/kubectl/kubectl-commands).

[Quản lý đối tượng Kubernetes](/docs/concepts/overview/working-with-objects/object-management/)
giải thích cách dùng `kubectl` để quản lý các đối tượng.
Bạn có thể cần [cài đặt kubectl](/docs/tasks/tools/#kubectl) nếu chưa có sẵn.

Để tìm hiểu về Kubernetes API nói chung, truy cập:

* [Tổng quan Kubernetes API](/docs/reference/using-api/)

Để tìm hiểu sâu hơn về các đối tượng trong Kubernetes, hãy đọc các trang khác trong phần này:
<!-- Docsy automatically includes a list of pages in the section -->
