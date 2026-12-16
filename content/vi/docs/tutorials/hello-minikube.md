---
title: Hello Minikube
content_type: tutorial
weight: 5
card:
  name: tutorials
  weight: 10
---

<!-- overview -->

Hướng dẫn này chỉ cho bạn cách chạy một ứng dụng mẫu trên Kubernetes bằng minikube.
Hướng dẫn cung cấp sẵn một container image dùng NGINX để phản hồi lại (echo) mọi request nhận được.

## {{% heading "objectives" %}}

* Triển khai một ứng dụng mẫu lên minikube.
* Chạy ứng dụng.
* Xem log của ứng dụng.

## {{% heading "prerequisites" %}}


Hướng dẫn này giả định bạn đã thiết lập `minikube`.
Xem __Step 1__ trong [minikube start](https://minikube.sigs.k8s.io/docs/start/) để biết cách cài đặt.
{{< alert color="info" title="Lưu ý" >}}
Chỉ thực hiện các hướng dẫn trong __Step 1, Installation__. Phần còn lại được trình bày ngay trong trang này.
{{< /alert >}}

Bạn cũng cần cài đặt `kubectl`.
Xem [Cài đặt các công cụ](/docs/tasks/tools/#kubectl) để biết cách cài đặt.


<!-- lessoncontent -->

## Tạo một minikube cluster

```shell
minikube start
```

{{< alert color="info" title="Lưu ý" >}}
Lệnh `minikube start` tạo một cluster chỉ có một Node. Node đó vừa đóng vai trò control plane vừa là worker Node. Điều này khác với nhiều cluster Kubernetes production, nơi các control plane Node thường được tách biệt khỏi worker Node bằng
[taint](/docs/concepts/scheduling-eviction/taint-and-toleration/) hoặc hoàn toàn không hiển thị với người dùng.
{{< /alert >}}

## Kiểm tra trạng thái của minikube cluster

Kiểm tra trạng thái của minikube cluster để đảm bảo mọi thành phần đều đang chạy.

```shell
minikube status
```
Kết quả của lệnh trên phải cho thấy mọi thành phần đều ở trạng thái Running hoặc Configured, như trong ví dụ kết quả bên dưới:

```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

## Mở Dashboard

Mở Kubernetes dashboard. Bạn có thể làm việc này theo hai cách:

{{< tabs name="dashboard" >}}
{{% tab name="Mở bằng trình duyệt" %}}
Mở một terminal **mới** và chạy:
```shell
# Start a new terminal, and leave this running.
minikube dashboard
```

Bây giờ, quay lại terminal nơi bạn đã chạy `minikube start`.

{{< alert color="info" title="Lưu ý" >}}
Lệnh `dashboard` bật add-on dashboard và mở proxy trong trình duyệt web mặc định.
Bạn có thể tạo các tài nguyên Kubernetes như Deployment và Service ngay trên dashboard.

Để biết cách tránh việc gọi trực tiếp trình duyệt từ terminal và chỉ lấy URL của web dashboard, xem tab "Sao chép và dán URL".

Theo mặc định, dashboard chỉ truy cập được từ bên trong mạng ảo nội bộ của Kubernetes.
Lệnh `dashboard` tạo một proxy tạm thời để có thể truy cập dashboard từ bên ngoài mạng ảo của Kubernetes.

Để dừng proxy, nhấn `Ctrl+C` để thoát tiến trình.
Sau khi lệnh kết thúc, dashboard vẫn tiếp tục chạy trong Kubernetes cluster.
Bạn có thể chạy lại lệnh `dashboard` để tạo một proxy khác nhằm truy cập dashboard.
{{< /alert >}}

{{% /tab %}}
{{% tab name="Sao chép và dán URL" %}}

Nếu bạn không muốn minikube tự mở trình duyệt web, hãy chạy lệnh con `dashboard` với cờ
`--url`. `minikube` sẽ in ra một URL để bạn mở bằng trình duyệt ưa thích.

Mở một terminal **mới** và chạy:
```shell
# Start a new terminal, and leave this running.
minikube dashboard --url
```

Bây giờ, bạn có thể dùng URL này và quay lại terminal nơi bạn đã chạy `minikube start`.

{{% /tab %}}
{{< /tabs >}}

## Tạo một Deployment

[*Pod*](/docs/concepts/workloads/pods/) trong Kubernetes là một nhóm gồm một hoặc nhiều Container,
được liên kết với nhau nhằm mục đích quản trị và kết nối mạng. Pod trong hướng dẫn
này chỉ có một Container. [*Deployment*](/docs/concepts/workloads/controllers/deployment/)
trong Kubernetes theo dõi tình trạng của Pod và khởi động lại Container của Pod nếu nó bị dừng.
Deployment là cách được khuyến nghị để quản lý việc tạo và mở rộng các Pod.

1. Dùng lệnh `kubectl create` để tạo một Deployment quản lý một Pod. Pod
   chạy một Container dựa trên Docker image được cung cấp.

    ```shell
    # Run a test container image that includes a webserver
    kubectl create deployment hello-node --image=registry.k8s.io/e2e-test-images/agnhost:2.53 -- /agnhost netexec --http-port=8080
    ```

1. Xem Deployment:

    ```shell
    kubectl get deployments
    ```

    Kết quả tương tự như sau:

    ```
    NAME         READY   UP-TO-DATE   AVAILABLE   AGE
    hello-node   1/1     1            1           1m
    ```

    (Có thể mất một lúc để Pod sẵn sàng. Nếu bạn thấy "0/1", hãy thử lại sau vài giây.)

1. Xem Pod:

    ```shell
    kubectl get pods
    ```

    Kết quả tương tự như sau:

    ```
    NAME                          READY     STATUS    RESTARTS   AGE
    hello-node-5f76cf6ccf-br9b5   1/1       Running   0          1m
    ```

1. Xem các event của cluster:

    ```shell
    kubectl get events
    ```

1. Xem cấu hình của `kubectl`:

    ```shell
    kubectl config view
    ```

1. Xem log ứng dụng của một container trong Pod (thay tên Pod bằng tên bạn nhận được từ `kubectl get pods`).

   {{< alert color="info" title="Lưu ý" >}}
   Thay `hello-node-5f76cf6ccf-br9b5` trong lệnh `kubectl logs` bằng tên Pod lấy từ kết quả của lệnh `kubectl get pods`.
   {{< /alert >}}

   ```shell
   kubectl logs hello-node-5f76cf6ccf-br9b5
   ```

   Kết quả tương tự như sau:

   ```
   I0911 09:19:26.677397       1 log.go:195] Started HTTP server on port 8080
   I0911 09:19:26.677586       1 log.go:195] Started UDP server on port  8081
   ```


{{< alert color="info" title="Lưu ý" >}}
Để biết thêm về các lệnh `kubectl`, xem [tổng quan về kubectl](/docs/reference/kubectl/).
{{< /alert >}}

## Tạo một Service

Theo mặc định, Pod chỉ truy cập được bằng địa chỉ IP nội bộ của nó trong
Kubernetes cluster. Để Container `hello-node` truy cập được từ bên ngoài mạng ảo của
Kubernetes, bạn phải công khai Pod dưới dạng một
[*Service*](/docs/concepts/services-networking/service/) của Kubernetes.

{{< alert color="danger" title="Cảnh báo" >}}
Container agnhost có một endpoint `/shell`, hữu ích khi
debug nhưng nguy hiểm nếu công khai ra internet. Đừng chạy nó trên cluster
kết nối với internet hoặc cluster production.
{{< /alert >}}

1. Công khai Pod ra internet bằng lệnh `kubectl expose`:

    ```shell
    kubectl expose deployment hello-node --type=LoadBalancer --port=8080
    ```

    Cờ `--type=LoadBalancer` cho biết bạn muốn công khai Service
    ra bên ngoài cluster.

    Mã ứng dụng bên trong test image chỉ lắng nghe trên cổng TCP 8080. Nếu bạn dùng
    `kubectl expose` để công khai một cổng khác, client sẽ không thể kết nối tới cổng đó.

2. Xem Service bạn vừa tạo:

    ```shell
    kubectl get services
    ```

    Kết quả tương tự như sau:

    ```
    NAME         TYPE           CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
    hello-node   LoadBalancer   10.108.144.78   <pending>     8080:30369/TCP   21s
    kubernetes   ClusterIP      10.96.0.1       <none>        443/TCP          23m
    ```

    Trên các nhà cung cấp cloud hỗ trợ load balancer,
    một địa chỉ IP bên ngoài sẽ được cấp phát để truy cập Service. Trên minikube,
    kiểu `LoadBalancer` cho phép truy cập Service thông qua lệnh `minikube service`.

3. Chạy lệnh sau:

    ```shell
    minikube service hello-node
    ```

    Lệnh này mở một cửa sổ trình duyệt hiển thị ứng dụng của bạn và phản hồi của ứng dụng.

## Bật các addon

Công cụ minikube có sẵn một tập {{< glossary_tooltip text="addon" term_id="addons" >}} tích hợp, có thể được bật, tắt và mở trong môi trường Kubernetes cục bộ.

1. Liệt kê các addon hiện được hỗ trợ:

    ```shell
    minikube addons list
    ```

    Kết quả tương tự như sau:

    ```
    addon-manager: enabled
    dashboard: enabled
    default-storageclass: enabled
    efk: disabled
    freshpod: disabled
    gvisor: disabled
    helm-tiller: disabled
    ingress: disabled
    ingress-dns: disabled
    logviewer: disabled
    metrics-server: disabled
    nvidia-driver-installer: disabled
    nvidia-gpu-device-plugin: disabled
    registry: disabled
    registry-creds: disabled
    storage-provisioner: enabled
    storage-provisioner-gluster: disabled
    ```

1. Bật một addon, ví dụ `metrics-server`:

    ```shell
    minikube addons enable metrics-server
    ```

    Kết quả tương tự như sau:

    ```
    The 'metrics-server' addon is enabled
    ```

1. Xem Pod và Service được tạo ra khi cài addon đó:

    ```shell
    kubectl get pod,svc -n kube-system
    ```

    Kết quả tương tự như sau:

    ```
    NAME                                        READY     STATUS    RESTARTS   AGE
    pod/coredns-5644d7b6d9-mh9ll                1/1       Running   0          34m
    pod/coredns-5644d7b6d9-pqd2t                1/1       Running   0          34m
    pod/metrics-server-67fb648c5                1/1       Running   0          26s
    pod/etcd-minikube                           1/1       Running   0          34m
    pod/influxdb-grafana-b29w8                  2/2       Running   0          26s
    pod/kube-addon-manager-minikube             1/1       Running   0          34m
    pod/kube-apiserver-minikube                 1/1       Running   0          34m
    pod/kube-controller-manager-minikube        1/1       Running   0          34m
    pod/kube-proxy-rnlps                        1/1       Running   0          34m
    pod/kube-scheduler-minikube                 1/1       Running   0          34m
    pod/storage-provisioner                     1/1       Running   0          34m

    NAME                           TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)             AGE
    service/metrics-server         ClusterIP   10.96.241.45    <none>        80/TCP              26s
    service/kube-dns               ClusterIP   10.96.0.10      <none>        53/UDP,53/TCP       34m
    service/monitoring-grafana     NodePort    10.99.24.54     <none>        80:30002/TCP        26s
    service/monitoring-influxdb    ClusterIP   10.111.169.94   <none>        8083/TCP,8086/TCP   26s
    ```

1. Kiểm tra kết quả từ `metrics-server`:

    ```shell
    kubectl top pods
    ```

    Kết quả tương tự như sau:

    ```
    NAME                         CPU(cores)   MEMORY(bytes)
    hello-node-ccf4b9788-4jn97   1m           6Mi
    ```

    Nếu bạn thấy thông báo sau, hãy chờ một lúc rồi thử lại:

    ```
    error: Metrics API not available
    ```

1. Tắt `metrics-server`:

    ```shell
    minikube addons disable metrics-server
    ```

    Kết quả tương tự như sau:

    ```
    metrics-server was successfully disabled
    ```

## Dọn dẹp

Bây giờ bạn có thể dọn dẹp các tài nguyên đã tạo trong cluster:

```shell
kubectl delete service hello-node
kubectl delete deployment hello-node
```

Dừng Minikube cluster

```shell
minikube stop
```

Tùy chọn, xóa Minikube VM:

```shell
# Optional
minikube delete
```

Nếu bạn muốn dùng lại minikube để tìm hiểu thêm về Kubernetes, bạn không cần xóa nó.

## Kết luận

Trang này đã trình bày những điều cơ bản để chạy một minikube cluster. Bây giờ bạn đã sẵn sàng triển khai các ứng dụng.

## {{% heading "whatsnext" %}}


* Hướng dẫn _[triển khai ứng dụng đầu tiên của bạn trên Kubernetes bằng kubectl](/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro/)_.
* Tìm hiểu thêm về [đối tượng Deployment](/docs/concepts/workloads/controllers/deployment/).
* Tìm hiểu thêm về [triển khai ứng dụng](/docs/tasks/run-application/run-stateless-application-deployment/).
* Tìm hiểu thêm về [đối tượng Service](/docs/concepts/services-networking/service/).

