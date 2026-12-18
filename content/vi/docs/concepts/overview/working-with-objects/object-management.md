---
title: Quản lý đối tượng Kubernetes
content_type: concept
weight: 20
---

<!-- overview -->
Công cụ dòng lệnh `kubectl` hỗ trợ nhiều cách khác nhau để tạo và quản lý
các {{< glossary_tooltip text="đối tượng" term_id="object" >}} Kubernetes. Tài liệu này cung cấp cái nhìn tổng quan về các
phương pháp tiếp cận khác nhau. Đọc [Kubectl book](https://kubectl.docs.kubernetes.io) để biết
chi tiết về việc quản lý đối tượng bằng Kubectl.

<!-- body -->

## Các kỹ thuật quản lý {#management-techniques}

{{< warning >}}
Một đối tượng Kubernetes chỉ nên được quản lý bằng duy nhất một kỹ thuật. Việc pha trộn
và kết hợp nhiều kỹ thuật cho cùng một đối tượng sẽ dẫn đến hành vi không xác định.
{{< /warning >}}

| Kỹ thuật quản lý                 | Thao tác trên            | Môi trường khuyến nghị | Số người ghi hỗ trợ | Đường cong học tập |
|----------------------------------|--------------------------|------------------------|---------------------|--------------------|
| Lệnh mệnh lệnh (Imperative commands) | Đối tượng đang chạy      | Dự án phát triển       | 1+                  | Thấp nhất          |
| Cấu hình đối tượng mệnh lệnh (Imperative object configuration) | Từng tệp riêng lẻ        | Dự án production       | 1                   | Trung bình         |
| Cấu hình đối tượng khai báo (Declarative object configuration) | Các thư mục chứa tệp     | Dự án production       | 1+                  | Cao nhất           |

## Lệnh mệnh lệnh {#imperative-commands}

Khi sử dụng lệnh mệnh lệnh (imperative commands), người dùng thao tác trực tiếp lên các đối tượng đang chạy
trong cluster. Người dùng cung cấp các thao tác cho
lệnh `kubectl` dưới dạng đối số hoặc cờ.

Đây là cách được khuyến nghị để bắt đầu làm quen hoặc chạy một tác vụ một lần trong
cluster. Vì kỹ thuật này thao tác trực tiếp lên các đối tượng đang chạy,
nó không lưu lại lịch sử của các cấu hình trước đó.

### Ví dụ {#imperative-commands-examples}

Chạy một thực thể của container nginx bằng cách tạo một đối tượng Deployment:

```sh
kubectl create deployment nginx --image nginx
```

### Đánh đổi {#imperative-commands-trade-offs}

Ưu điểm so với cấu hình đối tượng:

- Lệnh được diễn đạt bằng một từ hành động duy nhất.
- Lệnh chỉ cần một bước duy nhất để thực hiện thay đổi lên cluster.

Nhược điểm so với cấu hình đối tượng:

- Lệnh không tích hợp với các quy trình duyệt thay đổi (change review).
- Lệnh không cung cấp lịch sử kiểm toán (audit trail) gắn với các thay đổi.
- Lệnh không cung cấp nguồn lưu trữ bản ghi nào ngoài trạng thái đang chạy.
- Lệnh không cung cấp template để tạo các đối tượng mới.

## Cấu hình đối tượng mệnh lệnh {#imperative-object-configuration}

Trong cấu hình đối tượng mệnh lệnh (imperative object configuration), lệnh kubectl chỉ định
thao tác (create, replace, v.v.), các cờ tùy chọn và ít nhất một tên tệp.
Tệp được chỉ định phải chứa định nghĩa đầy đủ của đối tượng
ở định dạng YAML hoặc JSON.

Xem [Tài liệu tham chiếu API](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/)
để biết thêm chi tiết về định nghĩa đối tượng.

{{< warning >}}
Lệnh mệnh lệnh `replace` sẽ thay thế `spec` hiện có
bằng `spec` mới được cung cấp, làm mất tất cả các thay đổi đối với đối tượng không có trong
tệp cấu hình. Cách tiếp cận này không nên dùng với các loại tài nguyên
có `spec` được cập nhật độc lập với tệp cấu hình.
Ví dụ, các Service thuộc loại `LoadBalancer` có trường `externalIPs` được
cluster cập nhật độc lập với tệp cấu hình.
{{< /warning >}}

### Ví dụ {#imperative-object-configuration-examples}

Tạo các đối tượng được định nghĩa trong một tệp cấu hình:

```sh
kubectl create -f nginx.yaml
```

Xóa các đối tượng được định nghĩa trong hai tệp cấu hình:

```sh
kubectl delete -f nginx.yaml -f redis.yaml
```

Cập nhật các đối tượng được định nghĩa trong một tệp cấu hình bằng cách ghi đè
cấu hình đang chạy:

```sh
kubectl replace -f nginx.yaml
```

### Đánh đổi {#imperative-object-configuration-trade-offs}

Ưu điểm so với lệnh mệnh lệnh:

- Cấu hình đối tượng có thể được lưu trữ trong hệ thống quản lý mã nguồn như Git.
- Cấu hình đối tượng có thể tích hợp với các quy trình như duyệt thay đổi trước khi push và lịch sử kiểm toán.
- Cấu hình đối tượng cung cấp một template để tạo các đối tượng mới.

Nhược điểm so với lệnh mệnh lệnh:

- Cấu hình đối tượng đòi hỏi hiểu biết cơ bản về schema của đối tượng.
- Cấu hình đối tượng đòi hỏi thêm bước viết tệp YAML.

Ưu điểm so với cấu hình đối tượng khai báo:

- Hành vi của cấu hình đối tượng mệnh lệnh đơn giản hơn và dễ hiểu hơn.
- Kể từ phiên bản Kubernetes 1.5, cấu hình đối tượng mệnh lệnh đã chín muồi hơn.

Nhược điểm so với cấu hình đối tượng khai báo:

- Cấu hình đối tượng mệnh lệnh hoạt động tốt nhất trên từng tệp, không phải trên thư mục.
- Các cập nhật lên đối tượng đang chạy phải được phản ánh lại vào tệp cấu hình, nếu không chúng sẽ bị mất trong lần thay thế tiếp theo.

## Cấu hình đối tượng khai báo {#declarative-object-configuration}

Khi sử dụng cấu hình đối tượng khai báo (declarative object configuration), người dùng thao tác trên các tệp
cấu hình đối tượng được lưu cục bộ, tuy nhiên người dùng không định nghĩa
các thao tác cần thực hiện trên các tệp đó. Các thao tác tạo, cập nhật và xóa
được `kubectl` tự động phát hiện cho từng đối tượng. Điều này cho phép làm việc trên
cả thư mục, nơi các đối tượng khác nhau có thể cần các thao tác khác nhau.

{{< note >}}
Cấu hình đối tượng khai báo giữ lại các thay đổi được thực hiện bởi những
người ghi khác, ngay cả khi các thay đổi đó chưa được hợp nhất lại vào tệp cấu hình đối tượng.
Điều này có thể thực hiện được nhờ sử dụng thao tác API `patch` để chỉ ghi
những khác biệt quan sát được, thay vì sử dụng thao tác API `replace`
để thay thế toàn bộ cấu hình đối tượng.
{{< /note >}}

### Ví dụ {#declarative-object-configuration-examples}

Xử lý tất cả các tệp cấu hình đối tượng trong thư mục `configs`, và tạo hoặc
patch các đối tượng đang chạy. Bạn có thể chạy `diff` trước để xem những thay đổi nào sẽ được
thực hiện, sau đó mới áp dụng:

```sh
kubectl diff -f configs/
kubectl apply -f configs/
```

Xử lý đệ quy các thư mục:

```sh
kubectl diff -R -f configs/
kubectl apply -R -f configs/
```

### Đánh đổi {#declarative-object-configuration-trade-offs}

Ưu điểm so với cấu hình đối tượng mệnh lệnh:

- Các thay đổi được thực hiện trực tiếp lên đối tượng đang chạy được giữ lại, ngay cả khi chúng chưa được hợp nhất lại vào tệp cấu hình.
- Cấu hình đối tượng khai báo hỗ trợ tốt hơn việc thao tác trên thư mục và tự động phát hiện loại thao tác (create, patch, delete) cho từng đối tượng.

Nhược điểm so với cấu hình đối tượng mệnh lệnh:

- Cấu hình đối tượng khai báo khó gỡ lỗi và khó hiểu kết quả hơn khi kết quả không như mong đợi.
- Các cập nhật từng phần sử dụng diff tạo ra các thao tác merge và patch phức tạp.

## {{% heading "whatsnext" %}}

- [Quản lý đối tượng Kubernetes bằng lệnh mệnh lệnh](/docs/tasks/manage-kubernetes-objects/imperative-command/)
- [Quản lý mệnh lệnh đối tượng Kubernetes bằng tệp cấu hình](/docs/tasks/manage-kubernetes-objects/imperative-config/)
- [Quản lý khai báo đối tượng Kubernetes bằng tệp cấu hình](/docs/tasks/manage-kubernetes-objects/declarative-config/)
- [Quản lý khai báo đối tượng Kubernetes bằng Kustomize](/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Tài liệu tham chiếu lệnh Kubectl](/docs/reference/generated/kubectl/kubectl-commands/)
- [Kubectl Book](https://kubectl.docs.kubernetes.io)
- [Tài liệu tham chiếu Kubernetes API](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/)
