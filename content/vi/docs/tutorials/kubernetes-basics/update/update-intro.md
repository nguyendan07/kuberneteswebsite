---
title: Thực hiện Rolling Update
weight: 10
---

## {{% heading "objectives" %}}

Thực hiện một rolling update bằng kubectl.

## {{% heading "prerequisites" %}}

Các lệnh shell trong hướng dẫn này dùng cú pháp POSIX shell, được hỗ trợ bởi
shell mặc định trên hầu hết các hệ thống Linux và macOS (ví dụ: bash, zsh hoặc sh).
Người dùng Windows phải dùng một shell tương thích POSIX như
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
hoặc [Git Bash](https://gitforwindows.org/) để chạy các lệnh đúng như được viết.
Các lệnh dùng `export`, `$()` và những cấu trúc tương tự **không** tương thích
với PowerShell hay Windows Command Prompt.


## Cập nhật một ứng dụng

{{% alert %}}
_Rolling update cho phép cập nhật Deployment diễn ra mà không có downtime bằng cách
lần lượt thay các Pod cũ bằng Pod mới._
{{% /alert %}}

Người dùng mong muốn ứng dụng luôn sẵn sàng, còn các lập trình viên được kỳ vọng
triển khai các phiên bản mới của ứng dụng nhiều lần trong ngày. Trong Kubernetes, việc này được thực hiện bằng
rolling update. Một **rolling update** cho phép cập nhật Deployment diễn ra
mà không có downtime. Nó làm vậy bằng cách lần lượt thay các Pod hiện tại bằng Pod mới.
Các Pod mới được lập lịch lên các Node còn tài nguyên khả dụng, và Kubernetes chờ
các Pod mới đó khởi động xong rồi mới xóa các Pod cũ.

Ở mô-đun trước, chúng ta đã mở rộng ứng dụng để chạy nhiều bản sao. Đây
là điều kiện cần để thực hiện cập nhật mà không ảnh hưởng đến tính sẵn sàng của ứng dụng.
Theo mặc định, số Pod tối đa có thể không khả dụng trong lúc cập nhật
và số Pod mới tối đa có thể được tạo đều là một. Cả hai tùy chọn đều có thể
được cấu hình thành số lượng hoặc tỷ lệ phần trăm (của số Pod). Trong Kubernetes, các bản cập nhật được
đánh phiên bản và mọi bản cập nhật Deployment đều có thể được hoàn tác về phiên bản (ổn định) trước đó.

## Tổng quan về rolling update

<!-- animation -->
{{< tutorials/carousel id="myCarousel" interval="3000" >}}
  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_06_rollingupdates1.svg"
      active="true" >}}

  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_06_rollingupdates2.svg" >}}

  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_06_rollingupdates3.svg" >}}

  {{< tutorials/carousel-item
      image="/docs/tutorials/kubernetes-basics/public/images/module_06_rollingupdates4.svg" >}}
{{< /tutorials/carousel >}}

{{% alert %}}
Nếu một Deployment được công khai ra bên ngoài, Service sẽ chỉ gửi lưu lượng tới các Pod có thể xử lý request.  
Điều này đảm bảo người dùng tiếp tục truy cập được ứng dụng trong lúc cập nhật.
{{% /alert %}}

Trong một rolling update, cách hoạt động này giữ cho ứng dụng luôn khả dụng bằng cách chỉ định tuyến lưu lượng tới các Pod đang phục vụ request.
Rolling update cho phép thực hiện các hành động sau:

* Đưa một ứng dụng từ môi trường này sang môi trường khác (thông qua cập nhật container image)
* Rollback về các phiên bản trước
* Tích hợp liên tục và phân phối liên tục (CI/CD) ứng dụng mà không có downtime

Trong hướng dẫn tương tác sau, chúng ta sẽ cập nhật ứng dụng lên một phiên bản mới,
và cả thực hiện một rollback.

### Cập nhật phiên bản của ứng dụng

Để liệt kê các Deployment, chạy lệnh con `get deployments`:

```shell
kubectl get deployments
```

Để liệt kê các Pod đang chạy, chạy lệnh con `get pods`:

```shell
kubectl get pods
```

Để xem phiên bản image hiện tại của ứng dụng, chạy lệnh con `describe pods`
và tìm trường `Image`:

```shell
kubectl describe pods
```

Để cập nhật image của ứng dụng lên phiên bản 2, dùng lệnh con `set image`,
theo sau là tên deployment và phiên bản image mới:

```shell
kubectl set image deployments/kubernetes-bootcamp kubernetes-bootcamp=docker.io/jocatalin/kubernetes-bootcamp:v2
```

Lệnh này thông báo cho Deployment dùng một image khác cho ứng dụng của bạn và khởi động
một rolling update. Kiểm tra trạng thái của các Pod mới, và xem Pod cũ đang kết thúc
bằng lệnh con `get pods`:

```shell
kubectl get pods
```

### Xác minh một bản cập nhật

Trước tiên, kiểm tra Service đang chạy, vì có thể bạn đã xóa nó ở bước hướng dẫn
trước; chạy `describe services/kubernetes-bootcamp`. Nếu thiếu,
bạn có thể tạo lại bằng:

```shell
kubectl expose deployment/kubernetes-bootcamp --type="NodePort" --port 8080
```

Tạo một biến môi trường tên `NODE_PORT` có giá trị là cổng Node
được gán:

```shell
export NODE_PORT="$(kubectl get services/kubernetes-bootcamp -o go-template='{{(index .spec.ports 0).nodePort}}')"
echo "NODE_PORT=$NODE_PORT"
```

Tiếp theo, chạy `curl` tới IP và cổng được công khai:

```shell
curl http://"$(minikube ip):$NODE_PORT"
```

Mỗi lần chạy lệnh `curl`, bạn sẽ gọi tới một Pod khác nhau. Lưu ý rằng
tất cả Pod bây giờ đều chạy phiên bản mới nhất (`v2`).

Bạn cũng có thể xác nhận bản cập nhật bằng cách chạy lệnh con `rollout status`:

```shell
kubectl rollout status deployments/kubernetes-bootcamp
```

Để xem phiên bản image hiện tại của ứng dụng, chạy lệnh con describe pods:

```shell
kubectl describe pods
```

Trong trường `Image` của kết quả, xác minh rằng bạn đang chạy phiên bản image
mới nhất (`v2`).

### Hoàn tác một bản cập nhật

Hãy thực hiện một bản cập nhật nữa, và thử triển khai một image gắn tag `v10`:

```shell
kubectl set image deployments/kubernetes-bootcamp kubernetes-bootcamp=gcr.io/google-samples/kubernetes-bootcamp:v10
```

Dùng `get deployments` để xem trạng thái của deployment:

```shell
kubectl get deployments
```

Lưu ý rằng kết quả không liệt kê số Pod khả dụng mong muốn. Chạy lệnh con
`get pods` để liệt kê tất cả Pod:

```shell
kubectl get pods
```

Lưu ý rằng một số Pod có trạng thái `ImagePullBackOff`.

Để hiểu rõ hơn về vấn đề, chạy lệnh con `describe pods` với cờ
`--show-events`:

```shell
kubectl describe pods --show-events=true
```

Trong phần `Events` của kết quả cho các Pod bị ảnh hưởng, lưu ý rằng phiên bản image `v10`
không tồn tại trong repository.

Để rollback deployment về phiên bản chạy được gần nhất, dùng lệnh con
`rollout undo`:

```shell
kubectl rollout undo deployments/kubernetes-bootcamp
```

Lệnh `rollout undo` đưa deployment về trạng thái đã biết trước đó
(image `v2`). Các bản cập nhật được đánh phiên bản và bạn có thể hoàn tác về bất kỳ trạng thái
đã biết nào trước đó của một Deployment.

Dùng lệnh con `get pods` để liệt kê lại các Pod:

```shell
kubectl get pods
```

Để kiểm tra image được triển khai trên các Pod đang chạy, dùng lệnh con `describe pods`:

```shell
kubectl describe pods
```

Deployment lại đang dùng một phiên bản ổn định của ứng dụng (`v2`). Việc rollback
đã thành công.

Nhớ dọn dẹp cluster cục bộ của bạn.

```shell
kubectl delete deployments/kubernetes-bootcamp services/kubernetes-bootcamp
```

## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [Deployment](/docs/concepts/workloads/controllers/deployment/).
