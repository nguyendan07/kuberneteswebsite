---
title: Annotation
content_type: concept
weight: 60
---

<!-- overview -->
Bạn có thể sử dụng annotation của Kubernetes để gắn các siêu dữ liệu (metadata) không mang tính định danh tùy ý
vào các {{< glossary_tooltip text="đối tượng" term_id="object" >}}.
Các client như công cụ và thư viện có thể truy xuất siêu dữ liệu này.

<!-- body -->
## Gắn siêu dữ liệu vào đối tượng {#attaching-metadata-to-objects}

Bạn có thể dùng label hoặc annotation để gắn siêu dữ liệu vào các đối tượng
Kubernetes. Label có thể được dùng để chọn đối tượng và tìm
các tập hợp đối tượng thỏa mãn những điều kiện nhất định. Ngược lại, annotation
không được dùng để định danh và chọn đối tượng. Siêu dữ liệu
trong một annotation có thể nhỏ hoặc lớn, có cấu trúc hoặc phi cấu trúc, và có thể
chứa các ký tự không được phép trong label. Bạn có thể sử dụng cả label lẫn
annotation trong metadata của cùng một đối tượng.

Annotation, giống như label, là các map key/value:

```json
"metadata": {
  "annotations": {
    "key1" : "value1",
    "key2" : "value2"
  }
}
```

{{<note>}}
Key và value trong map phải là chuỗi (string). Nói cách khác, bạn không thể sử dụng
kiểu số, boolean, danh sách hay các kiểu khác cho cả key lẫn value.
{{</note>}}

Dưới đây là một số ví dụ về thông tin có thể được ghi lại trong annotation:

* Các trường được quản lý bởi một tầng cấu hình khai báo. Gắn các trường này
  dưới dạng annotation giúp phân biệt chúng với các giá trị mặc định do client hoặc
  máy chủ thiết lập, cũng như với các trường tự sinh và các trường được thiết lập bởi
  các hệ thống tự động điều chỉnh kích thước hoặc autoscaling.

* Thông tin build, phát hành hoặc image như dấu thời gian, ID bản phát hành, nhánh git,
  số PR, mã băm image và địa chỉ registry.

* Con trỏ tới các kho ghi log, giám sát, phân tích hoặc kiểm toán.

* Thông tin về thư viện client hoặc công cụ có thể dùng cho mục đích gỡ lỗi:
  ví dụ như tên, phiên bản và thông tin build.

* Thông tin nguồn gốc của người dùng hoặc công cụ/hệ thống, chẳng hạn URL của các đối tượng liên quan
  từ các thành phần khác trong hệ sinh thái.

* Siêu dữ liệu gọn nhẹ của công cụ rollout: ví dụ cấu hình hoặc các checkpoint.

* Số điện thoại hoặc máy nhắn tin của người phụ trách, hoặc các mục danh bạ
  chỉ định nơi tìm thông tin đó, chẳng hạn trang web của nhóm.

* Các chỉ thị từ người dùng cuối gửi tới bản triển khai nhằm điều chỉnh hành vi hoặc
  kích hoạt các tính năng không tiêu chuẩn.

Thay vì dùng annotation, bạn có thể lưu loại thông tin này trong một
cơ sở dữ liệu hoặc danh bạ bên ngoài, nhưng điều đó sẽ khiến việc xây dựng
các thư viện client và công cụ dùng chung cho triển khai, quản lý, kiểm tra nội tại
và các tác vụ tương tự trở nên khó khăn hơn nhiều.

## Cú pháp và tập ký tự {#syntax-and-character-set}

_Annotation_ là các cặp key/value. Key của annotation hợp lệ gồm hai phân đoạn: một tiền tố (prefix) tùy chọn và tên (name), phân tách bằng dấu gạch chéo (`/`). Phân đoạn tên là bắt buộc và phải dài tối đa 63 ký tự, bắt đầu và kết thúc bằng một ký tự chữ hoặc số (`[a-z0-9A-Z]`) với dấu gạch ngang (`-`), dấu gạch dưới (`_`), dấu chấm (`.`) và ký tự chữ hoặc số ở giữa. Tiền tố là tùy chọn. Nếu được chỉ định, tiền tố phải là một DNS subdomain: một chuỗi các nhãn DNS phân tách bằng dấu chấm (`.`), tổng độ dài không quá 253 ký tự, theo sau là dấu gạch chéo (`/`).

Nếu tiền tố bị bỏ qua, Key của annotation được mặc định là riêng tư của người dùng. Các thành phần hệ thống tự động (ví dụ `kube-scheduler`, `kube-controller-manager`, `kube-apiserver`, `kubectl` hoặc các công cụ tự động hóa bên thứ ba khác) khi thêm annotation vào đối tượng của người dùng cuối bắt buộc phải chỉ định tiền tố.

Các tiền tố `kubernetes.io/` và `k8s.io/` được dành riêng cho các thành phần lõi của Kubernetes.

Giá trị annotation hợp lệ không bị giới hạn tập ký tự — khác với giá trị label, giá trị annotation có thể chứa bất kỳ chuỗi nào, bao gồm ký tự đặc biệt, khoảng trắng và dữ liệu có cấu trúc như JSON hoặc YAML.
Nếu bạn dự định lưu dữ liệu nhị phân (chẳng hạn [CBOR](https://cbor.io/)),
dự án Kubernetes khuyến nghị bạn mã hóa base64 dữ liệu đó.
Tuy nhiên, tổng kích thước của **tất cả** annotation trên một đối tượng duy nhất (tính cả key và value) không được vượt quá 256 KiB.

Ví dụ, dưới đây là manifest cho một Pod có annotation `imageregistry: https://hub.docker.com/`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: annotations-demo
  annotations:
    imageregistry: "https://hub.docker.com/"
spec:
  containers:
  - name: nginx
    image: nginx:1.14.2
    ports:
    - containerPort: 80
```

## {{% heading "whatsnext" %}}

- Tìm hiểu thêm về [Label và Selector](/docs/concepts/overview/working-with-objects/labels/).
- Tra cứu [Các Label, Annotation và Taint phổ biến](/docs/reference/labels-annotations-taints/)
