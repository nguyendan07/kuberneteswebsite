---
title: Xem Pod và Node
weight: 10
---

## {{% heading "objectives" %}}

* Tìm hiểu về Kubernetes Pod.
* Tìm hiểu về Kubernetes Node.
* Khắc phục sự cố các ứng dụng đã triển khai.

## {{% heading "prerequisites" %}}

Các lệnh shell trong hướng dẫn này dùng cú pháp POSIX shell, được hỗ trợ bởi
shell mặc định trên hầu hết các hệ thống Linux và macOS (ví dụ: bash, zsh hoặc sh).
Người dùng Windows phải dùng một shell tương thích POSIX như
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
hoặc [Git Bash](https://gitforwindows.org/) để chạy các lệnh đúng như được viết.
Các lệnh dùng `export`, `$()` và những cấu trúc tương tự **không** tương thích
với PowerShell hay Windows Command Prompt.


## Kubernetes Pod

{{% alert %}}
_Pod là một nhóm gồm một hoặc nhiều container ứng dụng (như Docker), kèm
bộ nhớ lưu trữ dùng chung (volume), địa chỉ IP và thông tin về cách chạy chúng._
{{% /alert %}}

Khi bạn tạo một Deployment ở [Mô-đun 2](/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/),
Kubernetes đã tạo một **Pod** để chạy bản sao ứng dụng của bạn. Pod là một
abstraction của Kubernetes, đại diện cho một nhóm gồm một hoặc nhiều container ứng dụng (như Docker)
cùng một số tài nguyên dùng chung cho các container đó. Những tài nguyên này gồm:

* Bộ nhớ lưu trữ dùng chung, dưới dạng Volume
* Mạng, dưới dạng một địa chỉ IP duy nhất trong cluster
* Thông tin về cách chạy từng container, chẳng hạn phiên bản container image
hoặc các cổng cụ thể cần dùng

Một Pod mô hình hóa một "máy chủ logic" dành riêng cho ứng dụng và có thể chứa nhiều container
ứng dụng khác nhau, được gắn kết tương đối chặt chẽ với nhau. Ví dụ, một Pod có thể gồm
cả container chứa ứng dụng Node.js của bạn lẫn một container khác cấp
dữ liệu để web server Node.js xuất bản. Các container trong một Pod dùng chung
địa chỉ IP và không gian cổng, luôn được đặt cùng chỗ và lập lịch cùng nhau, và chạy trong một
ngữ cảnh dùng chung trên cùng một Node.

Pod là đơn vị nhỏ nhất (atomic) trên nền tảng Kubernetes. Khi chúng ta tạo một Deployment
trên Kubernetes, Deployment đó tạo ra các Pod chứa container bên trong (thay vì
tạo trực tiếp các container). Mỗi Pod gắn với Node nơi nó được lập lịch,
và ở lại đó cho đến khi kết thúc (theo restart policy) hoặc bị xóa. Trong
trường hợp Node gặp sự cố, các Pod giống hệt sẽ được lập lịch trên các Node khả dụng khác
trong cluster.

### Tổng quan về Pod

{{< figure src="/docs/tutorials/kubernetes-basics/public/images/module_03_pods.svg" class="diagram-medium" >}}

{{% alert %}}
_Chỉ nên lập lịch các container cùng nhau trong một Pod nếu chúng gắn kết
chặt chẽ và cần chia sẻ tài nguyên như đĩa._
{{% /alert %}}

## Node

Một Pod luôn chạy trên một **Node**. Node là một máy worker trong Kubernetes và có thể
là máy ảo hoặc máy vật lý, tùy cluster. Mỗi Node được
control plane quản lý. Một Node có thể có nhiều Pod, và control plane của Kubernetes
tự động xử lý việc lập lịch các Pod trên các Node trong
cluster. Việc lập lịch tự động của control plane có tính đến tài nguyên khả dụng
trên mỗi Node.

Mỗi Kubernetes Node chạy ít nhất:

* Kubelet, một tiến trình chịu trách nhiệm giao tiếp giữa control
plane của Kubernetes và Node; nó quản lý các Pod và container đang chạy trên một máy.

* Một container runtime (như containerd) chịu trách nhiệm kéo container image
từ registry, giải nén container và chạy ứng dụng.

### Tổng quan về Node

{{< figure src="/docs/tutorials/kubernetes-basics/public/images/module_03_nodes.svg" class="diagram-medium" >}}

## Khắc phục sự cố bằng kubectl

Ở [Mô-đun 2](/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/), bạn đã dùng
giao diện dòng lệnh kubectl. Bạn sẽ tiếp tục dùng nó ở Mô-đun 3 để lấy
thông tin về các ứng dụng đã triển khai và môi trường của chúng. Các thao tác
phổ biến nhất có thể thực hiện bằng các lệnh con kubectl sau:

* `kubectl get` - liệt kê các tài nguyên
* `kubectl describe` - hiển thị thông tin chi tiết về một tài nguyên
* `kubectl logs`  - in log từ một container trong một Pod
* `kubectl exec` - thực thi một lệnh trên một container trong một Pod

Bạn có thể dùng các lệnh này để xem ứng dụng được triển khai khi nào, trạng thái
hiện tại ra sao, chúng đang chạy ở đâu và cấu hình của chúng là gì.

Bây giờ chúng ta đã biết thêm về các thành phần của cluster và dòng lệnh, hãy
khám phá ứng dụng của chúng ta.

### Kiểm tra cấu hình ứng dụng

Hãy xác minh ứng dụng chúng ta đã triển khai ở kịch bản trước đang chạy.
Chúng ta sẽ dùng lệnh `kubectl get` và tìm các Pod hiện có:

```shell
kubectl get pods
```

Nếu chưa có Pod nào đang chạy, hãy chờ vài giây rồi liệt kê lại các Pod.
Bạn có thể tiếp tục khi thấy một Pod đang chạy.

Tiếp theo, để xem những container nào nằm trong Pod đó và các container ấy được tạo từ image nào,
chúng ta chạy lệnh `kubectl describe pods`:

```shell
kubectl describe pods
```

Ở đây chúng ta thấy chi tiết về container của Pod: địa chỉ IP, các cổng được dùng và
danh sách các event liên quan đến vòng đời của Pod.

Kết quả của lệnh con `describe` rất dài và đề cập một số khái niệm
chúng ta chưa giải thích, nhưng đừng lo, bạn sẽ quen dần với chúng khi kết thúc hướng dẫn này.

{{< alert color="info" title="Lưu ý" >}}
Lệnh con `describe` có thể dùng để lấy thông tin chi tiết về hầu hết các
primitive của Kubernetes, gồm Node, Pod và Deployment. Kết quả của describe được
thiết kế để con người đọc, không phải để dùng trong script.
{{< /alert >}}

### Hiển thị ứng dụng trong terminal

Hãy nhớ rằng các Pod chạy trong một mạng riêng, cô lập - nên chúng ta cần proxy truy cập
tới chúng để có thể debug và tương tác với chúng. Để làm vậy, chúng ta sẽ dùng lệnh `kubectl proxy`
để chạy một proxy trong **terminal thứ hai**. Mở một cửa sổ terminal mới, và
trong terminal mới đó, chạy:

```shell
kubectl proxy
```

Bây giờ, một lần nữa chúng ta sẽ lấy tên Pod và truy vấn trực tiếp Pod đó qua proxy.
Để lấy tên Pod và lưu vào biến môi trường `POD_NAME`:

```shell
export POD_NAME="$(kubectl get pods -o go-template --template '{{range .items}}{{.metadata.name}}{{"\n"}}{{end}}')"
echo Name of the Pod: $POD_NAME
```

Để xem kết quả của ứng dụng, chạy một request `curl`:

```shell
curl http://localhost:8001/api/v1/namespaces/default/pods/$POD_NAME:8080/proxy/
```

URL này là đường dẫn tới API của Pod.

{{< alert color="info" title="Lưu ý" >}}
Chúng ta không cần chỉ định tên container, vì chỉ có một container bên trong Pod.
{{< /alert >}}

### Thực thi lệnh trên container

Chúng ta có thể thực thi lệnh trực tiếp trên container khi Pod đã chạy.
Để làm vậy, chúng ta dùng lệnh con `exec` với tên Pod làm tham số.
Hãy liệt kê các biến môi trường:

```shell
kubectl exec "$POD_NAME" -- env
```

Một lần nữa, đáng nhắc rằng có thể bỏ qua tên container
vì chúng ta chỉ có một container duy nhất trong Pod.

Tiếp theo, hãy bắt đầu một phiên bash trong container của Pod:

```shell
kubectl exec -ti $POD_NAME -- bash
```

Bây giờ chúng ta có một console đang mở trên container chạy ứng dụng NodeJS của chúng ta.
Mã nguồn của ứng dụng nằm trong tệp `server.js`:

```shell
cat server.js
```

Bạn có thể kiểm tra ứng dụng đang chạy bằng cách chạy lệnh curl:

```shell
curl http://localhost:8080
```

{{< alert color="info" title="Lưu ý" >}}
Ở đây chúng ta dùng `localhost` vì đã thực thi lệnh bên trong Pod NodeJS.
Nếu bạn không kết nối được tới `localhost:8080`, hãy đảm bảo bạn đã chạy
lệnh `kubectl exec` và đang chạy lệnh từ bên trong Pod.
{{< /alert >}}

Để đóng kết nối tới container, gõ `exit`.

## {{% heading "whatsnext" %}}

* Hướng dẫn
[Dùng Service để công khai ứng dụng của bạn](/docs/tutorials/kubernetes-basics/expose/expose-intro/).
* Tìm hiểu thêm về [Pod](/docs/concepts/workloads/pods/).
* Tìm hiểu thêm về [Node](/docs/concepts/architecture/nodes/).
