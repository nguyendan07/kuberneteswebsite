---
title: Cấu hình một Pod sử dụng PersistentVolume để lưu trữ
content_type: tutorial
weight: 90
---

<!-- overview -->

Trang này hướng dẫn bạn cách cấu hình một Pod sử dụng
{{< glossary_tooltip text="PersistentVolumeClaim" term_id="persistent-volume-claim" >}}
để lưu trữ.
Dưới đây là tóm tắt quy trình:

1. Bạn, với vai trò quản trị viên cluster, tạo một PersistentVolume được hỗ trợ bởi bộ nhớ
   vật lý. Bạn không gắn volume này với bất kỳ Pod nào.

1. Bạn, lúc này đóng vai trò là lập trình viên / người dùng cluster, tạo một
   PersistentVolumeClaim và nó sẽ tự động được liên kết (bind) tới một
   PersistentVolume phù hợp.

1. Bạn tạo một Pod sử dụng PersistentVolumeClaim ở trên để lưu trữ.

## {{% heading "prerequisites" %}}

* Bạn cần có một cluster Kubernetes chỉ có một Node duy nhất, và công cụ dòng lệnh
  {{< glossary_tooltip text="kubectl" term_id="kubectl" >}}
  phải được cấu hình để giao tiếp với cluster của bạn. Nếu bạn chưa có
  một cluster đơn node, bạn có thể tạo một cluster bằng
  [Minikube](https://minikube.sigs.k8s.io/docs/).

* Tìm hiểu trước nội dung trong
  [Persistent Volume](/docs/concepts/storage/persistent-volumes/).

<!-- steps -->

## Tạo tệp index.html trên Node của bạn {#create-an-index-html-file-on-your-node}

Mở một shell tới Node duy nhất trong cluster của bạn. Cách mở shell phụ thuộc
vào cách bạn thiết lập cluster. Ví dụ, nếu bạn đang dùng Minikube, bạn
có thể mở shell tới Node bằng lệnh `minikube ssh`.

Trong shell trên Node đó, tạo thư mục `/mnt/data`:

```shell
# Giả định rằng Node của bạn sử dụng "sudo" để chạy lệnh
# với quyền superuser
sudo mkdir /mnt/data
```

Trong thư mục `/mnt/data`, tạo tệp `index.html`:

```shell
# Một lần nữa giả định rằng Node của bạn sử dụng "sudo" để chạy lệnh
# với quyền superuser
sudo sh -c "echo 'Hello from Kubernetes storage' > /mnt/data/index.html"
```

{{< note >}}
Nếu Node của bạn sử dụng một công cụ khác ngoài `sudo` để có quyền superuser, bạn thường
có thể làm lệnh này hoạt động bằng cách thay thế `sudo` bằng tên công cụ đó.
{{< /note >}}

Kiểm tra xem tệp `index.html` đã tồn tại chưa:

```shell
cat /mnt/data/index.html
```

Kết quả đầu ra phải là:

```
Hello from Kubernetes storage
```

Bây giờ bạn có thể đóng shell tới Node của mình.

## Tạo một PersistentVolume

Trong bài thực hành này, bạn tạo một PersistentVolume loại *hostPath*. Kubernetes hỗ trợ
hostPath cho mục đích phát triển và thử nghiệm trên cluster đơn node. Một PersistentVolume
hostPath sử dụng một tệp hoặc thư mục trên Node để mô phỏng bộ nhớ gắn mạng.

Trong môi trường production, bạn sẽ không sử dụng hostPath. Thay vào đó, quản trị viên cluster
sẽ cấp phát một tài nguyên lưu trữ mạng như Google Compute Engine persistent disk,
chia sẻ NFS, hoặc volume Amazon Elastic Block Store. Quản trị viên cluster cũng có thể
sử dụng [StorageClass](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#storageclass-v1-storage-k8s-io)
để thiết lập
[cấp phát động (dynamic provisioning)](/docs/concepts/storage/dynamic-provisioning/).

Dưới đây là tệp cấu hình cho PersistentVolume hostPath:

{{% code_sample file="pods/storage/pv-volume.yaml" %}}

Tệp cấu hình chỉ định rằng volume nằm tại `/mnt/data` trên Node
của cluster. Cấu hình cũng chỉ định dung lượng là 10 gibibyte và
chế độ truy cập là `ReadWriteOnce`, nghĩa là volume có thể được gắn ở chế độ
đọc-ghi bởi một Node duy nhất. Nó định nghĩa [tên StorageClass](/docs/concepts/storage/persistent-volumes/#class)
là `manual` cho PersistentVolume, tên này sẽ được dùng để liên kết các yêu cầu
PersistentVolumeClaim tới PersistentVolume này.

{{< note >}}
Ví dụ này sử dụng chế độ truy cập `ReadWriteOnce` để đơn giản. Đối với
môi trường production, dự án Kubernetes khuyến nghị sử dụng chế độ truy cập
`ReadWriteOncePod` thay thế.
{{< /note >}}

Tạo PersistentVolume:

```shell
kubectl apply -f https://k8s.io/examples/pods/storage/pv-volume.yaml
```

Xem thông tin về PersistentVolume:

```shell
kubectl get pv task-pv-volume
```

Kết quả đầu ra cho thấy PersistentVolume có `STATUS` là `Available`. Điều này
có nghĩa là nó chưa được liên kết với bất kỳ PersistentVolumeClaim nào.

```
NAME             CAPACITY   ACCESSMODES   RECLAIMPOLICY   STATUS      CLAIM     STORAGECLASS   REASON    AGE
task-pv-volume   10Gi       RWO           Retain          Available             manual                   4s
```

## Tạo một PersistentVolumeClaim

Bước tiếp theo là tạo một PersistentVolumeClaim. Pod sử dụng PersistentVolumeClaim
để yêu cầu bộ nhớ vật lý. Trong bài thực hành này, bạn tạo một PersistentVolumeClaim
yêu cầu một volume có dung lượng tối thiểu 3 gibibyte có thể cung cấp quyền
truy cập đọc-ghi cho tối đa một Node tại một thời điểm.

Dưới đây là tệp cấu hình cho PersistentVolumeClaim:

{{% code_sample file="pods/storage/pv-claim.yaml" %}}

Tạo PersistentVolumeClaim:

```shell
kubectl apply -f https://k8s.io/examples/pods/storage/pv-claim.yaml
```

Sau khi bạn tạo PersistentVolumeClaim, control plane của Kubernetes sẽ tìm kiếm
một PersistentVolume đáp ứng các yêu cầu của claim. Nếu control plane
tìm thấy một PersistentVolume phù hợp có cùng StorageClass, nó sẽ liên kết
claim với volume đó.

Xem lại PersistentVolume:

```shell
kubectl get pv task-pv-volume
```

Lúc này kết quả đầu ra hiển thị `STATUS` là `Bound`.

```
NAME             CAPACITY   ACCESSMODES   RECLAIMPOLICY   STATUS    CLAIM                   STORAGECLASS   REASON    AGE
task-pv-volume   10Gi       RWO           Retain          Bound     default/task-pv-claim   manual                   2m
```

Xem PersistentVolumeClaim:

```shell
kubectl get pvc task-pv-claim
```

Kết quả đầu ra cho thấy PersistentVolumeClaim đã được liên kết với PersistentVolume của bạn,
`task-pv-volume`.

```
NAME            STATUS    VOLUME           CAPACITY   ACCESSMODES   STORAGECLASS   AGE
task-pv-claim   Bound     task-pv-volume   10Gi       RWO           manual         30s
```

## Tạo một Pod

Bước tiếp theo là tạo một Pod sử dụng PersistentVolumeClaim của bạn làm một volume.

Dưới đây là tệp cấu hình cho Pod:

{{% code_sample file="pods/storage/pv-pod.yaml" %}}

Lưu ý rằng tệp cấu hình của Pod chỉ định một PersistentVolumeClaim, chứ
không chỉ định PersistentVolume. Từ góc nhìn của Pod, claim
chính là một volume.

Tạo Pod:

```shell
kubectl apply -f https://k8s.io/examples/pods/storage/pv-pod.yaml
```

Xác minh rằng container trong Pod đang chạy:

```shell
kubectl get pod task-pv-pod
```

Mở một shell tới container đang chạy trong Pod của bạn:

```shell
kubectl exec -it task-pv-pod -- /bin/bash
```

Trong shell của bạn, xác minh rằng nginx đang phục vụ tệp `index.html` từ
volume hostPath:

```shell
# Đảm bảo chạy 3 lệnh này bên trong root shell có được từ
# việc chạy "kubectl exec" ở bước trước
apt update
apt install curl
curl http://localhost/
```

Kết quả đầu ra hiển thị dòng văn bản mà bạn đã ghi vào tệp `index.html` trên
volume hostPath:

```
Hello from Kubernetes storage
```

Nếu bạn thấy thông điệp đó, bạn đã cấu hình thành công một Pod để
sử dụng bộ nhớ lưu trữ từ một PersistentVolumeClaim.

## Dọn dẹp

Xóa Pod:

```shell
kubectl delete pod task-pv-pod
```

## Gắn cùng một PersistentVolume ở hai vị trí

Bạn đã hiểu cách tạo PersistentVolume & PersistentVolumeClaim, cũng như cách gắn
volume vào một vị trí duy nhất trong container. Hãy khám phá cách bạn có thể gắn cùng một PersistentVolume
tại hai vị trí khác nhau trong một container. Dưới đây là một ví dụ:

{{% code_sample file="pods/storage/pv-duplicate.yaml" %}}

Trong đó:

- `subPath`: Trường này cho phép phơi bày các tệp hoặc thư mục cụ thể từ PersistentVolume đã gắn tại
  các vị trí khác nhau bên trong container. Trong ví dụ này:
  - `subPath: html` gắn thư mục `html`.
  - `subPath: nginx.conf` gắn một tệp cụ thể, `nginx.conf`.

Vì `subPath` đầu tiên là `html`, một thư mục `html` cần được tạo bên trong `/mnt/data/`
trên node.

`subPath` thứ hai là `nginx.conf` có nghĩa là một tệp nằm trong thư mục `/mnt/data/` sẽ được sử dụng. Không cần
tạo thêm thư mục nào khác.

Hai điểm gắn volume sẽ được tạo trên container nginx của bạn:

- `/usr/share/nginx/html` cho trang web tĩnh
- `/etc/nginx/nginx.conf` cho cấu hình mặc định

### Di chuyển tệp index.html trên Node của bạn sang thư mục mới

Tệp `index.html` được đề cập ở đây là tệp đã tạo trong phần "[Tạo tệp index.html trên Node của bạn](#create-an-index-html-file-on-your-node)".

Mở một shell tới Node duy nhất trong cluster của bạn. Cách mở shell phụ thuộc vào cách bạn thiết lập cluster.
Ví dụ, nếu bạn đang dùng Minikube, bạn có thể mở shell tới Node bằng lệnh `minikube ssh`.

Tạo thư mục `/mnt/data/html`:

```shell
# Giả định rằng Node của bạn sử dụng "sudo" để chạy lệnh
# với quyền superuser
sudo mkdir /mnt/data/html
```

Di chuyển `index.html` vào thư mục này:

```shell
# Di chuyển index.html từ vị trí hiện tại vào thư mục con html
sudo mv /mnt/data/index.html /mnt/data/html/index.html
```

### Tạo tệp nginx.conf mới

{{% code_sample file="pods/storage/nginx.conf" %}}

Đây là phiên bản đã chỉnh sửa của tệp `nginx.conf` mặc định. Ở đây, giá trị `keepalive_timeout` mặc định đã được
đổi thành `60`.

Tạo tệp `nginx.conf`:

```shell
cat <<EOF > /mnt/data/nginx.conf
user  nginx;
worker_processes  auto;
error_log  /var/log/nginx/error.log notice;
pid        /var/run/nginx.pid;

events {
    worker_connections  1024;
}

http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;

    log_format  main  '\$remote_addr - \$remote_user [\$time_local] "\$request" '
                      '\$status \$body_bytes_sent "\$http_referer" '
                      '"\$http_user_agent" "\$http_x_forwarded_for"';

    access_log  /var/log/nginx/access.log  main;

    sendfile        on;
    #tcp_nopush     on;

    keepalive_timeout  60;

    #gzip  on;

    include /etc/nginx/conf.d/*.conf;
}
EOF
```

### Tạo một Pod

Ở đây chúng ta sẽ tạo một Pod sử dụng PersistentVolume và PersistentVolumeClaim hiện có.
Tuy nhiên, Pod chỉ gắn một tệp cụ thể, `nginx.conf`, và một thư mục, `html`, vào container.

Tạo Pod:

```shell
kubectl apply -f https://k8s.io/examples/pods/storage/pv-duplicate.yaml
```

Xác minh rằng container trong Pod đang chạy:

```shell
kubectl get pod test
```

Mở một shell tới container đang chạy trong Pod của bạn:

```shell
kubectl exec -it test -- /bin/bash
```

Trong shell của bạn, xác minh rằng nginx đang phục vụ tệp `index.html` từ
volume hostPath:

```shell
# Đảm bảo chạy 3 lệnh này bên trong root shell có được từ
# việc chạy "kubectl exec" ở bước trước
apt update
apt install curl
curl http://localhost/
```

Kết quả đầu ra hiển thị dòng văn bản mà bạn đã ghi vào tệp `index.html` trên
volume hostPath:

```
Hello from Kubernetes storage
```

Trong shell của bạn, hãy xác minh thêm rằng nginx đang sử dụng tệp `nginx.conf` từ
volume hostPath:

```shell
# Đảm bảo chạy các lệnh này bên trong root shell có được từ
# việc chạy "kubectl exec" ở bước trước
cat /etc/nginx/nginx.conf | grep keepalive_timeout
```

Kết quả đầu ra hiển thị nội dung đã chỉnh sửa mà bạn ghi vào tệp `nginx.conf` trên
volume hostPath:

```
keepalive_timeout  60;
```

Nếu bạn thấy các thông điệp này, bạn đã cấu hình thành công một Pod để
sử dụng một tệp và thư mục cụ thể trong bộ nhớ lưu trữ từ một PersistentVolumeClaim.

## Dọn dẹp

Xóa Pod:

```shell
kubectl delete pod test
kubectl delete pvc task-pv-claim
kubectl delete pv task-pv-volume
```

Nếu bạn chưa mở sẵn một shell tới Node trong cluster của mình,
hãy mở một shell mới theo cách tương tự như trước đó.

Trong shell trên Node của bạn, xóa tệp và thư mục mà bạn đã tạo:

```shell
# Giả định rằng Node của bạn sử dụng "sudo" để chạy lệnh
# với quyền superuser
sudo rm /mnt/data/html/index.html
sudo rm /mnt/data/nginx.conf
sudo rmdir /mnt/data/html
sudo rmdir /mnt/data
```

Bây giờ bạn có thể đóng shell tới Node của mình.

<!-- discussion -->

## Kiểm soát truy cập

Bộ nhớ lưu trữ được cấu hình với một group ID (GID) chỉ cho phép ghi bởi các Pod sử dụng cùng
GID đó. Các GID không khớp hoặc bị thiếu sẽ gây ra lỗi từ chối quyền truy cập (permission denied). Để giảm
nhu cầu phải phối hợp thủ công với người dùng, quản trị viên có thể gắn annotation cho một PersistentVolume
với một GID. Khi đó, GID sẽ tự động được thêm vào bất kỳ Pod nào sử dụng
PersistentVolume đó.

Sử dụng annotation `pv.beta.kubernetes.io/gid` như sau:

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv1
  annotations:
    pv.beta.kubernetes.io/gid: "1234"
```

Khi một Pod sử dụng một PersistentVolume có annotation GID, GID được gắn annotation
sẽ được áp dụng cho tất cả các container trong Pod giống như cách các GID được chỉ định trong
security context của Pod. Mọi GID, dù bắt nguồn từ annotation của PersistentVolume
hay từ đặc tả của Pod, đều được áp dụng cho tiến trình đầu tiên chạy trong
mỗi container.

{{< note >}}
Khi một Pod sử dụng một PersistentVolume, các GID gắn liền với
PersistentVolume sẽ không xuất hiện trên chính tài nguyên Pod.
{{< /note >}}

## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về [PersistentVolume](/docs/concepts/storage/persistent-volumes/).
* Đọc [tài liệu thiết kế Persistent Storage](https://git.k8s.io/design-proposals-archive/storage/persistent-storage.md).

### Tham khảo

* [PersistentVolume](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#persistentvolume-v1-core)
* [PersistentVolumeSpec](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#persistentvolumespec-v1-core)
* [PersistentVolumeClaim](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#persistentvolumeclaim-v1-core)
* [PersistentVolumeClaimSpec](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#persistentvolumeclaimspec-v1-core)
