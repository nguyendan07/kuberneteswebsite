---
title: Cấu hình Redis bằng ConfigMap
content_type: tutorial
weight: 30
---

<!-- overview -->

Trang này cung cấp một ví dụ thực tế về cách cấu hình Redis bằng ConfigMap và dựa trên tác vụ [Cấu hình một Pod sử dụng ConfigMap](/docs/tasks/configure-pod-container/configure-pod-configmap/).



## {{% heading "objectives" %}}


* Tạo một ConfigMap chứa các giá trị cấu hình Redis
* Tạo một Pod Redis gắn (mount) và sử dụng ConfigMap vừa tạo
* Xác minh rằng cấu hình đã được áp dụng chính xác.



## {{% heading "prerequisites" %}}


{{< include "task-tutorial-prereqs.md" >}} {{< version-check >}}

* Ví dụ trong trang này hoạt động với `kubectl` 1.14 trở lên.
* Nắm vững [Cấu hình một Pod sử dụng ConfigMap](/docs/tasks/configure-pod-container/configure-pod-configmap/).



<!-- lessoncontent -->


## Ví dụ thực tế: Cấu hình Redis bằng ConfigMap

Thực hiện các bước dưới đây để cấu hình bộ nhớ đệm Redis bằng dữ liệu được lưu trữ trong một ConfigMap.

Trước tiên, tạo một ConfigMap với khối cấu hình trống:

```shell
cat <<EOF >./example-redis-config.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: example-redis-config
data:
  redis-config: ""
EOF
```

Áp dụng ConfigMap vừa tạo ở trên cùng với manifest của Pod Redis:

```shell
kubectl apply -f example-redis-config.yaml
kubectl apply -f https://raw.githubusercontent.com/kubernetes/website/main/content/en/examples/pods/config/redis-pod.yaml
```

Kiểm tra nội dung của manifest Pod Redis và lưu ý các điểm sau:

* Một volume tên là `config` được tạo bởi `spec.volumes[1]`
* Hai trường `key` và `path` trong `spec.volumes[1].configMap.items[0]` phơi bày khóa `redis-config` từ ConfigMap
  `example-redis-config` dưới dạng một tệp có tên `redis.conf` trên volume `config`.
* Sau đó, volume `config` được gắn tại `/redis-master` bởi `spec.containers[0].volumeMounts[1]`.

Kết quả là dữ liệu trong `data.redis-config` từ ConfigMap `example-redis-config` ở trên
được phơi bày tại `/redis-master/redis.conf` bên trong Pod.

{{% code_sample file="pods/config/redis-pod.yaml" %}}

Kiểm tra các đối tượng vừa tạo:

```shell
kubectl get pod/redis configmap/example-redis-config 
```

Bạn sẽ thấy kết quả đầu ra như sau:

```
NAME        READY   STATUS    RESTARTS   AGE
pod/redis   1/1     Running   0          8s

NAME                             DATA   AGE
configmap/example-redis-config   1      14s
```

Nhớ lại rằng chúng ta đã để trống khóa `redis-config` trong ConfigMap `example-redis-config`:

```shell
kubectl describe configmap/example-redis-config
```

Bạn sẽ thấy khóa `redis-config` đang trống:

```shell
Name:         example-redis-config
Namespace:    default
Labels:       <none>
Annotations:  <none>

Data
====
redis-config:
```

Sử dụng `kubectl exec` để truy cập vào Pod và chạy công cụ `redis-cli` nhằm kiểm tra cấu hình hiện tại:

```shell
kubectl exec -it pod/redis -- redis-cli
```

Kiểm tra `maxmemory`:

```shell
127.0.0.1:6379> CONFIG GET maxmemory
```

Kết quả sẽ hiển thị giá trị mặc định là 0:

```shell
1) "maxmemory"
2) "0"
```

Tương tự, kiểm tra `maxmemory-policy`:

```shell
127.0.0.1:6379> CONFIG GET maxmemory-policy
```

Kết quả cũng sẽ trả về giá trị mặc định là `noeviction`:

```shell
1) "maxmemory-policy"
2) "noeviction"
```

Bây giờ hãy thêm một số giá trị cấu hình vào ConfigMap `example-redis-config`:

{{% code_sample file="pods/config/example-redis-config.yaml" %}}

Áp dụng ConfigMap đã cập nhật:

```shell
kubectl apply -f example-redis-config.yaml
```

Xác nhận rằng ConfigMap đã được cập nhật:

```shell
kubectl describe configmap/example-redis-config
```

Bạn sẽ thấy các giá trị cấu hình chúng ta vừa thêm:

```shell
Name:         example-redis-config
Namespace:    default
Labels:       <none>
Annotations:  <none>

Data
====
redis-config:
----
maxmemory 2mb
maxmemory-policy allkeys-lru
```

Kiểm tra lại Pod Redis bằng `redis-cli` thông qua `kubectl exec` để xem cấu hình đã được áp dụng hay chưa:

```shell
kubectl exec -it pod/redis -- redis-cli
```

Kiểm tra `maxmemory`:

```shell
127.0.0.1:6379> CONFIG GET maxmemory
```

Giá trị vẫn giữ nguyên ở mức mặc định là 0:

```shell
1) "maxmemory"
2) "0"
```

Tương tự, `maxmemory-policy` vẫn giữ nguyên thiết lập mặc định là `noeviction`:

```shell
127.0.0.1:6379> CONFIG GET maxmemory-policy
```

Kết quả trả về:

```shell
1) "maxmemory-policy"
2) "noeviction"
```

Các giá trị cấu hình chưa thay đổi vì Pod cần được khởi động lại để nạp các giá trị mới nhất
từ các ConfigMap liên kết. Hãy xóa và tạo lại Pod:

```shell
kubectl delete pod redis
kubectl apply -f https://raw.githubusercontent.com/kubernetes/website/main/content/en/examples/pods/config/redis-pod.yaml
```

Bây giờ hãy kiểm tra lại các giá trị cấu hình lần cuối:

```shell
kubectl exec -it pod/redis -- redis-cli
```

Kiểm tra `maxmemory`:

```shell
127.0.0.1:6379> CONFIG GET maxmemory
```

Lúc này kết quả sẽ trả về giá trị đã cập nhật là 2097152:

```shell
1) "maxmemory"
2) "2097152"
```

Tương tự, `maxmemory-policy` cũng đã được cập nhật:

```shell
127.0.0.1:6379> CONFIG GET maxmemory-policy
```

Bây giờ nó phản ánh đúng giá trị mong muốn là `allkeys-lru`:

```shell
1) "maxmemory-policy"
2) "allkeys-lru"
```

Dọn dẹp sau khi hoàn tất bằng cách xóa các tài nguyên đã tạo:

```shell
kubectl delete pod/redis configmap/example-redis-config
```

## {{% heading "whatsnext" %}}


* Tìm hiểu thêm về [ConfigMap](/docs/tasks/configure-pod-container/configure-pod-configmap/).
* Xem thêm ví dụ về [Cập nhật cấu hình thông qua ConfigMap](/docs/tutorials/configuration/updating-configuration-via-a-configmap/).
