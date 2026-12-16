---
title: Chạy nhiều bản sao của ứng dụng
weight: 10
---

## {{% heading "objectives" %}}

* Mở rộng thủ công một ứng dụng hiện có bằng kubectl.

## {{% heading "prerequisites" %}}

Các lệnh shell trong hướng dẫn này dùng cú pháp POSIX shell, được hỗ trợ bởi
shell mặc định trên hầu hết các hệ thống Linux và macOS (ví dụ: bash, zsh hoặc sh).
Người dùng Windows phải dùng một shell tương thích POSIX như
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
hoặc [Git Bash](https://gitforwindows.org/) để chạy các lệnh đúng như được viết.
Các lệnh dùng `export`, `$()` và những cấu trúc tương tự **không** tương thích
với PowerShell hay Windows Command Prompt.



## Mở rộng một ứng dụng

{{% alert %}}
_Bạn có thể tạo ngay từ đầu một Deployment có nhiều bản sao bằng tham số --replicas
của lệnh kubectl create deployment._
{{% /alert %}}

Trước đó chúng ta đã tạo một [Deployment](/docs/concepts/workloads/controllers/deployment/),
rồi công khai nó ra bên ngoài qua một [Service](/docs/concepts/services-networking/service/).
Deployment chỉ tạo một Pod để chạy ứng dụng của chúng ta. Khi lưu lượng tăng lên,
chúng ta cần mở rộng ứng dụng để đáp ứng nhu cầu của người dùng.

Nếu bạn chưa làm các phần trước, hãy bắt đầu từ
[Dùng minikube để tạo một cluster](/docs/tutorials/kubernetes-basics/create-cluster/cluster-intro/).

Việc _mở rộng_ được thực hiện bằng cách thay đổi số bản sao trong một Deployment.

{{< alert color="info" title="Lưu ý" >}}
Nếu bạn thử phần này sau
[phần trước](/docs/tutorials/kubernetes-basics/expose/expose-intro/), có thể
bạn đã xóa Service đã tạo, hoặc đã tạo một Service có `type: NodePort`.
Trong phần này, giả định rằng một Service có `type: LoadBalancer` đã được tạo
cho Deployment kubernetes-bootcamp.

Nếu bạn _chưa_ xóa Service đã tạo ở
[phần trước](/docs/tutorials/kubernetes-basics/expose/expose-intro),
hãy xóa Service đó trước, rồi chạy lệnh sau để tạo một Service mới
với `type` được đặt là `LoadBalancer`:

```shell
kubectl expose deployment/kubernetes-bootcamp --type="LoadBalancer" --port 8080
```
{{< /alert >}}

## Tổng quan về mở rộng

<!-- animation -->
{{< tutorials/carousel id="myCarousel" interval="3000" >}}
  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_05_scaling1.svg"
      active="true" >}}

  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_05_scaling2.svg" >}}
{{< /tutorials/carousel >}}

{{% alert %}}
_Việc mở rộng được thực hiện bằng cách thay đổi số bản sao trong một Deployment._
{{% /alert %}}

Mở rộng (scale out) một Deployment sẽ đảm bảo các Pod mới được tạo và lập lịch lên các Node
còn tài nguyên khả dụng. Việc mở rộng sẽ tăng số Pod lên trạng thái mong muốn
mới. Kubernetes cũng hỗ trợ [tự động mở rộng](/docs/concepts/workloads/autoscaling/)
các Pod, nhưng nội dung đó nằm ngoài phạm vi của hướng dẫn này. Cũng có thể mở rộng về không,
khi đó tất cả Pod của Deployment đã chỉ định sẽ bị kết thúc.

Chạy nhiều bản sao của một ứng dụng đòi hỏi phải có cách phân phối
lưu lượng tới tất cả chúng. Service có một load balancer tích hợp để phân phối
lưu lượng mạng tới tất cả Pod của một Deployment được công khai. Service liên tục theo dõi
các Pod đang chạy thông qua endpoint, để đảm bảo lưu lượng chỉ được gửi tới các Pod khả dụng.

Khi đã có nhiều bản sao của ứng dụng đang chạy, bạn có thể
thực hiện rolling update mà không có downtime. Chúng ta sẽ tìm hiểu điều đó ở phần tiếp theo của
hướng dẫn. Bây giờ, hãy chuyển sang terminal và mở rộng ứng dụng của chúng ta.

### Mở rộng một Deployment

Để liệt kê các Deployment, dùng lệnh con `get deployments`:

```shell
kubectl get deployments
```

Kết quả sẽ tương tự như sau:

```
NAME                  READY   UP-TO-DATE   AVAILABLE   AGE
kubernetes-bootcamp   1/1     1            1           11m
```

Chúng ta nên có 1 Pod. Nếu không, hãy chạy lại lệnh. Kết quả này cho biết:

* _NAME_ liệt kê tên các Deployment trong cluster.
* _READY_ cho biết tỷ lệ bản sao READY/DESIRED.
* _UP-TO-DATE_ hiển thị số bản sao đã được cập nhật để đạt trạng thái mong muốn.
* _AVAILABLE_ hiển thị số bản sao của ứng dụng đang khả dụng với người dùng của bạn.
* _AGE_ hiển thị khoảng thời gian ứng dụng đã chạy.

Để xem ReplicaSet do Deployment tạo ra, chạy:

```shell
kubectl get rs
```

Lưu ý rằng tên của ReplicaSet luôn có định dạng
<nobr>[DEPLOYMENT-NAME]-[RANDOM-STRING]</nobr>.
Chuỗi ngẫu nhiên được sinh ngẫu nhiên và dùng pod-template-hash làm seed.

Hai cột quan trọng trong kết quả này là:

* _DESIRED_ hiển thị số bản sao mong muốn của ứng dụng, được bạn
định nghĩa khi tạo Deployment. Đây là trạng thái mong muốn.
* _CURRENT_ hiển thị số bản sao hiện đang chạy.

Tiếp theo, hãy mở rộng Deployment lên 4 bản sao. Chúng ta sẽ dùng lệnh `kubectl scale`,
theo sau là loại Deployment, tên và số bản sao mong muốn:

```shell
kubectl scale deployments/kubernetes-bootcamp --replicas=4
```

Để liệt kê lại các Deployment, dùng `get deployments`:

```shell
kubectl get deployments
```

Thay đổi đã được áp dụng, và chúng ta có 4 bản sao của ứng dụng khả dụng. Tiếp theo,
hãy kiểm tra xem số Pod có thay đổi không:

```shell
kubectl get pods -o wide
```

Bây giờ có 4 Pod, với các địa chỉ IP khác nhau. Thay đổi đã được ghi nhận trong
nhật ký event của Deployment. Để kiểm tra, dùng lệnh con `describe`:

```shell
kubectl describe deployments/kubernetes-bootcamp
```

Bạn cũng có thể thấy trong kết quả của lệnh này rằng bây giờ có 4 bản sao.

### Cân bằng tải

Hãy kiểm tra Service có đang cân bằng tải lưu lượng không. Để tìm ra
IP và Port được công khai, chúng ta có thể dùng `describe service` như đã học ở phần trước của hướng dẫn:

```shell
kubectl describe services/kubernetes-bootcamp
```

Tạo một biến môi trường tên NODE_PORT có giá trị là cổng của Node:

```shell
export NODE_PORT="$(kubectl get services/kubernetes-bootcamp -o go-template='{{(index .spec.ports 0).nodePort}}')"
echo NODE_PORT=$NODE_PORT
```

Tiếp theo, chúng ta sẽ chạy `curl` tới địa chỉ IP và cổng được công khai. Thực thi lệnh nhiều lần:

```shell
curl http://"$(minikube ip):$NODE_PORT"
```

Mỗi request chúng ta gọi tới một Pod khác nhau. Điều này cho thấy cân bằng tải đang hoạt động.

Kết quả sẽ tương tự như sau:

```
Hello Kubernetes bootcamp! | Running on: kubernetes-bootcamp-644c5687f4-wp67j | v=1
Hello Kubernetes bootcamp! | Running on: kubernetes-bootcamp-644c5687f4-hs9dj | v=1
Hello Kubernetes bootcamp! | Running on: kubernetes-bootcamp-644c5687f4-4hjvf | v=1
Hello Kubernetes bootcamp! | Running on: kubernetes-bootcamp-644c5687f4-wp67j | v=1
Hello Kubernetes bootcamp! | Running on: kubernetes-bootcamp-644c5687f4-4hjvf | v=1
```

{{< alert color="info" title="Lưu ý" >}}
Nếu bạn chạy minikube với Docker Desktop làm container driver, cần có một minikube
tunnel. Lý do là các container bên trong Docker Desktop bị cô lập
khỏi máy tính chủ của bạn.

Trong một cửa sổ terminal riêng, thực thi:

```shell
minikube service kubernetes-bootcamp --url
```

Kết quả trông như sau:

```
http://127.0.0.1:51082
!  Because you are using a Docker driver on darwin, the terminal needs to be open to run it.
```

Sau đó dùng URL được cung cấp để truy cập ứng dụng:

```shell
curl 127.0.0.1:51082
```
{{< /alert >}}

### Thu nhỏ

Để thu nhỏ Deployment xuống 2 bản sao, chạy lại lệnh con `scale`:

```shell
kubectl scale deployments/kubernetes-bootcamp --replicas=2
```

Liệt kê các Deployment để kiểm tra thay đổi đã được áp dụng bằng lệnh con `get deployments`:

```shell
kubectl get deployments
```

Số bản sao đã giảm xuống 2. Liệt kê số Pod bằng `get pods`:

```shell
kubectl get pods -o wide
```

Điều này xác nhận 2 Pod đã bị kết thúc.

## {{% heading "whatsnext" %}}

* Hướng dẫn
[Thực hiện Rolling Update](/docs/tutorials/kubernetes-basics/update/update-intro/).
* Tìm hiểu thêm về [ReplicaSet](/docs/concepts/workloads/controllers/replicaset/).
* Tìm hiểu thêm về [Autoscaling](/docs/concepts/workloads/autoscaling/).
