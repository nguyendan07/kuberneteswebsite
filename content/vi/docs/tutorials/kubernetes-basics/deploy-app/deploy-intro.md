---
title: Dùng kubectl để tạo một Deployment
weight: 10
---

## {{% heading "objectives" %}}

* Tìm hiểu về Deployment của ứng dụng.
* Triển khai ứng dụng đầu tiên của bạn lên Kubernetes bằng kubectl.


## {{% heading "prerequisites" %}}

Các lệnh shell trong hướng dẫn này dùng cú pháp POSIX shell, được hỗ trợ bởi
shell mặc định trên hầu hết các hệ thống Linux và macOS (ví dụ: bash, zsh hoặc sh).
Người dùng Windows phải dùng một shell tương thích POSIX như
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
hoặc [Git Bash](https://gitforwindows.org/) để chạy các lệnh đúng như được viết.
Các lệnh dùng `export`, `$()` và những cấu trúc tương tự **không** tương thích
với PowerShell hay Windows Command Prompt.


## Kubernetes Deployment

{{% alert %}}
_Deployment chịu trách nhiệm tạo và cập nhật các bản sao của ứng dụng._
{{% /alert %}}

{{< alert color="info" title="Lưu ý" >}}
Hướng dẫn này dùng một container yêu cầu kiến trúc AMD64. Nếu bạn dùng
minikube trên máy tính có kiến trúc CPU khác, bạn có thể thử dùng minikube với
một driver có khả năng giả lập AMD64. Ví dụ, driver Docker Desktop làm được điều này.
{{< /alert >}}

Khi bạn đã có một [Kubernetes cluster đang chạy](/docs/tutorials/kubernetes-basics/create-cluster/cluster-intro/),
bạn có thể triển khai các ứng dụng container hóa của mình lên đó. Để làm vậy, bạn tạo một
**Deployment** của Kubernetes. Deployment hướng dẫn Kubernetes cách tạo và
cập nhật các bản sao của ứng dụng. Sau khi bạn tạo Deployment, control plane của Kubernetes
lập lịch để các bản sao ứng dụng thuộc Deployment đó chạy trên
từng Node trong cluster.

Sau khi các bản sao ứng dụng được tạo, Deployment controller của Kubernetes liên tục
theo dõi chúng. Nếu Node đang chạy một bản sao bị ngừng hoạt động hoặc bị xóa,
Deployment controller sẽ thay bản sao đó bằng một bản sao trên Node khác
trong cluster. **Điều này tạo ra cơ chế tự phục hồi để xử lý sự cố máy
hoặc việc bảo trì.**

Trước khi có điều phối, người ta thường dùng các script cài đặt để khởi động
ứng dụng, nhưng chúng không cho phép phục hồi sau sự cố máy. Bằng việc vừa tạo
các bản sao ứng dụng vừa giữ chúng chạy xuyên suốt các Node, Kubernetes Deployment
mang lại một cách tiếp cận hoàn toàn khác để quản lý ứng dụng.

## Triển khai ứng dụng đầu tiên của bạn trên Kubernetes

{{% alert %}}
_Ứng dụng cần được đóng gói theo một trong các định dạng container được hỗ trợ
để có thể triển khai trên Kubernetes._
{{% /alert %}}

{{< figure src="/docs/tutorials/kubernetes-basics/public/images/module_02_first_app.svg" class="diagram-medium" >}}

Bạn có thể tạo và quản lý Deployment bằng giao diện dòng lệnh của Kubernetes,
[kubectl](/docs/reference/kubectl/). `kubectl` dùng Kubernetes API để tương tác
với cluster. Trong mô-đun này, bạn sẽ học các lệnh `kubectl` phổ biến nhất
cần có để tạo các Deployment chạy ứng dụng của bạn trên một Kubernetes cluster.

Khi tạo Deployment, bạn cần chỉ định container image của
ứng dụng và số bản sao bạn muốn chạy. Bạn có thể thay đổi
thông tin đó sau này bằng cách cập nhật Deployment; [Mô-đun 5](/docs/tutorials/kubernetes-basics/scale/scale-intro/)
và [Mô-đun 6](/docs/tutorials/kubernetes-basics/update/update-intro/) của khóa học này
trình bày cách mở rộng và cập nhật các Deployment.

Với Deployment đầu tiên, bạn sẽ dùng một ứng dụng hello-node được đóng gói trong một Docker
container dùng NGINX để phản hồi lại (echo) mọi request. (Nếu bạn chưa thử
tạo một ứng dụng hello-node và triển khai nó bằng container, bạn có thể
làm việc đó trước bằng cách làm theo hướng dẫn [Hello Minikube](/docs/tutorials/hello-minikube/).)

Bạn cũng cần cài đặt kubectl. Nếu cần cài đặt, hãy xem
[cài đặt các công cụ](/docs/tasks/tools/#kubectl).

Bây giờ bạn đã biết Deployment là gì, hãy triển khai ứng dụng đầu tiên!

### Kiến thức cơ bản về kubectl

Định dạng chung của một lệnh kubectl là: `kubectl action resource`.

Lệnh này thực hiện _action_ (hành động) đã chỉ định (như `create`, `describe` hoặc `delete`) trên
_resource_ (tài nguyên) đã chỉ định (như `node` hoặc `deployment`). Bạn có thể dùng `--help` sau
lệnh con để xem thêm thông tin về các tham số có thể dùng (ví dụ: `kubectl get nodes --help`).

Kiểm tra kubectl đã được cấu hình để giao tiếp với cluster của bạn bằng cách chạy lệnh `kubectl version`.

Kiểm tra kubectl đã được cài đặt và bạn thấy được cả phiên bản client lẫn server.

Để xem các Node trong cluster, chạy lệnh `kubectl get nodes`.

Bạn sẽ thấy các Node khả dụng. Sau này, Kubernetes sẽ chọn nơi triển khai
ứng dụng của chúng ta dựa trên tài nguyên khả dụng của Node.

### Triển khai một ứng dụng {#deploy-an-app}

Hãy triển khai ứng dụng đầu tiên lên Kubernetes bằng lệnh `kubectl create deployment`.
Chúng ta cần cung cấp tên deployment và vị trí image của ứng dụng (kèm URL
repository đầy đủ cho các image được lưu ngoài Docker Hub).

```shell
kubectl create deployment kubernetes-bootcamp --image=gcr.io/google-samples/kubernetes-bootcamp:v1
```

Tuyệt vời! Bạn vừa triển khai ứng dụng đầu tiên bằng cách tạo một deployment. Lệnh này đã làm giúp bạn một vài việc:

* tìm một Node phù hợp để có thể chạy một bản sao của ứng dụng (chúng ta chỉ có 1 Node khả dụng)
* lập lịch để ứng dụng chạy trên Node đó
* cấu hình cluster để lập lịch lại bản sao trên một Node mới khi cần

Để liệt kê các deployment của bạn, dùng lệnh `kubectl get deployments`:

```shell
kubectl get deployments
```

Chúng ta thấy có 1 deployment đang chạy một bản sao duy nhất của ứng dụng. Bản sao
đó đang chạy trong một container trên Node của bạn.

### Xem ứng dụng

Các [Pod](/docs/concepts/workloads/pods/) đang chạy bên trong Kubernetes chạy
trên một mạng riêng, cô lập. Theo mặc định, chúng hiển thị với các Pod và Service khác
trong cùng Kubernetes cluster, nhưng không hiển thị bên ngoài mạng đó. Khi dùng `kubectl`,
chúng ta tương tác qua một API endpoint để giao tiếp với ứng dụng.

Chúng ta sẽ tìm hiểu các cách khác để công khai ứng dụng ra bên ngoài Kubernetes
cluster ở phần sau, trong [Mô-đun 4](/docs/tutorials/kubernetes-basics/expose/).
Ngoài ra, vì đây là hướng dẫn cơ bản, chúng ta không giải thích chi tiết `Pod` là gì
ở đây; nội dung này sẽ được trình bày ở các chủ đề sau.

Lệnh `kubectl proxy` có thể tạo một proxy chuyển tiếp các giao tiếp
vào mạng riêng của toàn cluster. Có thể dừng proxy bằng cách nhấn
control-C, và proxy sẽ không hiển thị kết quả nào khi đang chạy.

**Bạn cần mở một cửa sổ terminal thứ hai để chạy proxy.**

```shell
kubectl proxy
```
Proxy kết nối máy chủ của bạn với Kubernetes cluster. Nó tiếp tục chạy trong
terminal thứ hai, vì vậy hãy chạy các lệnh bên dưới trong terminal ban đầu của bạn.

Bạn có thể thấy tất cả các API đó được cung cấp qua proxy endpoint. Ví dụ, chúng ta có thể
truy vấn phiên bản trực tiếp qua API bằng lệnh `curl`:

```shell
curl http://localhost:8001/version
```

{{< alert color="info" title="Lưu ý" >}}
Nếu không truy cập được cổng 8001, hãy đảm bảo `kubectl proxy` mà bạn đã khởi động
ở trên đang chạy trong terminal thứ hai.
{{< /alert >}}

API server sẽ tự động tạo một endpoint cho mỗi Pod, dựa trên tên
Pod, endpoint này cũng truy cập được qua proxy.

Trước tiên chúng ta cần lấy tên Pod và lưu vào biến môi trường `POD_NAME`.

```shell
export POD_NAME=$(kubectl get pods -o go-template --template '{{range .items}}{{.metadata.name}}{{"\n"}}{{end}}')
echo Name of the Pod: $POD_NAME
```

Bạn có thể truy cập Pod qua API được proxy bằng cách chạy:

```shell
curl http://localhost:8001/api/v1/namespaces/default/pods/$POD_NAME:8080/proxy/
```

Để Deployment mới có thể truy cập được mà không cần proxy, cần có một Service,
sẽ được giải thích trong [Mô-đun 4](/docs/tutorials/kubernetes-basics/expose/).

## {{% heading "whatsnext" %}}

* Hướng dẫn [Xem Pod và Node](/docs/tutorials/kubernetes-basics/explore/explore-intro/).
* Tìm hiểu thêm về [Deployment](/docs/concepts/workloads/controllers/deployment/).
