---
title: Tên và ID của đối tượng
content_type: concept
weight: 30
---

<!-- overview -->

Mỗi {{< glossary_tooltip text="đối tượng" term_id="object" >}} trong cluster của bạn đều có một [_Tên (Name)_](#names) duy nhất đối với loại tài nguyên đó.
Mọi đối tượng Kubernetes cũng có một [_UID_](#uids) duy nhất trên toàn bộ cluster của bạn.

Ví dụ, bạn chỉ có thể có một Pod tên là `myapp-1234` trong cùng một [namespace](/docs/concepts/overview/working-with-objects/namespaces/), nhưng bạn có thể có một Pod và một Deployment đều mang tên `myapp-1234`.

Đối với các thuộc tính không duy nhất do người dùng cung cấp, Kubernetes cung cấp [label](/docs/concepts/overview/working-with-objects/labels/) và [annotation](/docs/concepts/overview/working-with-objects/annotations/).



<!-- body -->

## Tên {#names}

{{< glossary_definition term_id="name" length="all" >}}

Tên phải là duy nhất trên tất cả các [phiên bản API](/docs/concepts/overview/kubernetes-api/#api-groups-and-versioning) của cùng một tài nguyên.

Kubernetes định danh duy nhất các đối tượng bằng cách kết hợp bốn thuộc tính:
* **API group** (ví dụ: `apps`)
* **Loại tài nguyên** (ví dụ: `deployments`)
* **Namespace** (đối với tài nguyên có phạm vi namespace)
* **Name** (Tên)

Mặc dù bạn có thể truy cập một tài nguyên thông qua các phiên bản API khác nhau (chẳng hạn `v1` hoặc `v1beta1`), phiên bản chỉ đơn giản là một biểu diễn khác của cùng một đối tượng nền tảng. Vì phiên bản không phải là một phần của định danh duy nhất, bạn không thể tạo hai đối tượng có cùng tên và cùng loại tài nguyên trong cùng một namespace bằng cách dùng các phiên bản API khác nhau.

{{< note >}}
Trong các trường hợp đối tượng đại diện cho một thực thể vật lý, như một Node đại diện cho một máy chủ vật lý, khi máy chủ được tạo lại với cùng tên mà không xóa và tạo lại Node, Kubernetes sẽ coi máy chủ mới là máy chủ cũ, điều này có thể dẫn đến sự thiếu nhất quán.
{{< /note >}}

Máy chủ có thể tự sinh tên khi `generateName` được cung cấp thay cho `name` trong yêu cầu tạo tài nguyên.
Khi dùng `generateName`, giá trị được cung cấp sẽ được dùng làm tiền tố tên, và máy chủ sẽ nối thêm một hậu tố tự sinh
vào sau. Mặc dù tên được tự sinh, nó vẫn có thể xung đột với các tên hiện có dẫn đến phản hồi HTTP 409. Điều này
trở nên ít xảy ra hơn nhiều từ Kubernetes v1.31 trở đi, vì máy chủ sẽ thử tối đa 8 lần để sinh ra một
tên duy nhất trước khi trả về phản hồi HTTP 409.

Dưới đây là bốn loại ràng buộc đặt tên thường được sử dụng cho các tài nguyên.

### Tên miền phụ DNS (DNS Subdomain Names) {#dns-subdomain-names}

Hầu hết các loại tài nguyên yêu cầu tên có thể dùng làm tên miền phụ DNS (DNS subdomain name)
như được định nghĩa trong [RFC 1123](https://tools.ietf.org/html/rfc1123).
Điều này có nghĩa là tên phải:

- chứa không quá 253 ký tự
- chỉ chứa các ký tự chữ thường, chữ số, '-' hoặc '.'
- bắt đầu bằng một ký tự chữ hoặc số
- kết thúc bằng một ký tự chữ hoặc số

### Tên nhãn RFC 1123 {#dns-label-names}

Một số loại tài nguyên yêu cầu tên tuân theo chuẩn nhãn DNS (DNS label)
như được định nghĩa trong [RFC 1123](https://tools.ietf.org/html/rfc1123).
Điều này có nghĩa là tên phải:

- chứa tối đa 63 ký tự
- chỉ chứa các ký tự chữ thường, chữ số hoặc '-'
- bắt đầu bằng một ký tự chữ cái
- kết thúc bằng một ký tự chữ hoặc số

{{< note >}}
Khi feature gate `RelaxedServiceNameValidation` được bật,
tên của các đối tượng Service được phép bắt đầu bằng một chữ số.
{{< /note >}}

### Tên nhãn RFC 1035 {#rfc-1035-label-names}

Một số loại tài nguyên yêu cầu tên tuân theo chuẩn nhãn DNS (DNS label)
như được định nghĩa trong [RFC 1035](https://tools.ietf.org/html/rfc1035).
Điều này có nghĩa là tên phải:

- chứa tối đa 63 ký tự
- chỉ chứa các ký tự chữ thường, chữ số hoặc '-'
- bắt đầu bằng một ký tự chữ cái
- kết thúc bằng một ký tự chữ hoặc số

{{< note >}}
Mặc dù về mặt kỹ thuật RFC 1123 cho phép nhãn bắt đầu bằng chữ số, triển khai
Kubernetes hiện tại yêu cầu cả nhãn RFC 1035 và RFC 1123 đều phải bắt đầu
bằng một ký tự chữ cái. Ngoại lệ là khi feature gate `RelaxedServiceNameValidation`
được bật cho các đối tượng Service, cho phép tên Service bắt đầu bằng chữ số.
{{< /note >}}

### Tên phân đoạn đường dẫn (Path Segment Names) {#path-segment-names}

Một số loại tài nguyên yêu cầu tên của chúng có thể được mã hóa an toàn dưới dạng một
phân đoạn đường dẫn (path segment). Nói cách khác, tên không được là "." hoặc ".." và tên không được
chứa "/" hoặc "%".

Dưới đây là một manifest ví dụ cho một Pod có tên là `nginx-demo`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-demo
spec:
  containers:
  - name: nginx
    image: nginx:1.14.2
    ports:
    - containerPort: 80
```


{{< note >}}
Một số loại tài nguyên có thêm các giới hạn bổ sung đối với tên của chúng.
{{< /note >}}

## UID {#uids}

{{< glossary_definition term_id="uid" length="all" >}}

UID của Kubernetes là các định danh duy nhất toàn cục (universally unique identifiers, còn gọi là UUID).
UUID được chuẩn hóa theo ISO/IEC 9834-8 và ITU-T X.667.


## {{% heading "whatsnext" %}}

* Đọc về [label](/docs/concepts/overview/working-with-objects/labels/) và [annotation](/docs/concepts/overview/working-with-objects/annotations/) trong Kubernetes.
* Xem tài liệu thiết kế [Identifiers and Names in Kubernetes](https://git.k8s.io/design-proposals-archive/architecture/identifiers.md).
