---
title: Cập nhật cấu hình thông qua ConfigMap
content_type: tutorial
weight: 20
---

<!-- overview -->
Trang này cung cấp một ví dụ từng bước về cách cập nhật cấu hình bên trong một Pod thông qua ConfigMap
và dựa trên tác vụ [Cấu hình một Pod sử dụng ConfigMap](/docs/tasks/configure-pod-container/configure-pod-configmap/).  
Sau khi hoàn thành hướng dẫn này, bạn sẽ hiểu cách thay đổi cấu hình cho một ứng dụng đang chạy.  
Hướng dẫn này sử dụng các image `alpine` và `nginx` làm ví dụ.

## {{% heading "prerequisites" %}}
{{< include "task-tutorial-prereqs.md" >}}

Bạn cần có công cụ dòng lệnh [curl](https://curl.se/) để gửi các yêu cầu HTTP từ
terminal hoặc cửa sổ dòng lệnh. Nếu bạn chưa có sẵn `curl`, hãy cài đặt nó. Tham khảo
tài liệu của hệ điều hành bạn đang sử dụng.

## {{% heading "objectives" %}}
* Cập nhật cấu hình thông qua ConfigMap được gắn dưới dạng Volume
* Cập nhật biến môi trường của một Pod thông qua ConfigMap
* Cập nhật cấu hình thông qua ConfigMap trong một Pod đa container
* Cập nhật cấu hình thông qua ConfigMap trong một Pod có chứa Sidecar Container

<!-- lessoncontent -->

## Cập nhật cấu hình thông qua ConfigMap được gắn dưới dạng Volume {#rollout-configmap-volume}

Sử dụng lệnh `kubectl create configmap` để tạo một ConfigMap từ
[các giá trị tường minh (literal values)](/docs/tasks/configure-pod-container/configure-pod-configmap/#create-configmaps-from-literal-values):

```shell
kubectl create configmap sport --from-literal=sport=football
```

Dưới đây là một ví dụ về manifest của Deployment có ConfigMap `sport` được gắn dưới dạng một
{{< glossary_tooltip text="volume" term_id="volume" >}} vào container duy nhất của Pod.
{{% code_sample file="deployments/deployment-with-configmap-as-volume.yaml" %}}

Tạo Deployment:

```shell
kubectl apply -f https://k8s.io/examples/deployments/deployment-with-configmap-as-volume.yaml
```

Kiểm tra các Pod thuộc Deployment này để đảm bảo chúng đã sẵn sàng (lọc theo
{{< glossary_tooltip text="selector" term_id="selector" >}}):

```shell
kubectl get pods --selector=app.kubernetes.io/name=configmap-volume
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                READY   STATUS    RESTARTS   AGE
configmap-volume-6b976dfdcf-qxvbm   1/1     Running   0          72s
configmap-volume-6b976dfdcf-skpvm   1/1     Running   0          72s
configmap-volume-6b976dfdcf-tbc6r   1/1     Running   0          72s
```

Trên mỗi node nơi một trong các Pod này đang chạy, kubelet lấy dữ liệu cho
ConfigMap đó và chuyển đổi thành các tệp trong một volume cục bộ.
Sau đó, kubelet gắn volume đó vào container như đã chỉ định trong Pod template.
Mã nguồn chạy trong container sẽ nạp thông tin từ tệp đó
và dùng nó để in báo cáo ra stdout.
Bạn có thể kiểm tra báo cáo này bằng cách xem log của một trong các Pod thuộc Deployment đó:

```shell
# Chọn một Pod thuộc Deployment và xem log của nó
kubectl logs deployments/configmap-volume
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
Found 3 pods, using pod/configmap-volume-76d9c5678f-x5rgj
Thu Jan  4 14:06:46 UTC 2024 My preferred sport is football
Thu Jan  4 14:06:56 UTC 2024 My preferred sport is football
Thu Jan  4 14:07:06 UTC 2024 My preferred sport is football
Thu Jan  4 14:07:16 UTC 2024 My preferred sport is football
Thu Jan  4 14:07:26 UTC 2024 My preferred sport is football
```

Chỉnh sửa ConfigMap:

```shell
kubectl edit configmap sport
```

Trong trình soạn thảo xuất hiện, thay đổi giá trị của khóa `sport` từ `football` thành `cricket`. Lưu thay đổi của bạn.
Công cụ kubectl sẽ cập nhật ConfigMap tương ứng (nếu bạn gặp lỗi, hãy thử lại).

Dưới đây là một ví dụ về hình dạng manifest sau khi bạn chỉnh sửa:

```yaml
apiVersion: v1
data:
  sport: cricket
kind: ConfigMap
# Bạn có thể giữ nguyên phần metadata hiện có.
# Các giá trị bạn thấy sẽ không giống hệt những giá trị này.
metadata:
  creationTimestamp: "2024-01-04T14:05:06Z"
  name: sport
  namespace: default
  resourceVersion: "1743935"
  uid: 024ee001-fe72-487e-872e-34d6464a8a23
```

Bạn sẽ thấy kết quả đầu ra như sau:

```
configmap/sport edited
```

Theo dõi (tail) các dòng log mới nhất của một trong các Pod thuộc Deployment này:

```shell
kubectl logs deployments/configmap-volume --follow
```

Sau vài giây, bạn sẽ thấy đầu ra log thay đổi như sau:

```
Thu Jan  4 14:11:36 UTC 2024 My preferred sport is football
Thu Jan  4 14:11:46 UTC 2024 My preferred sport is football
Thu Jan  4 14:11:56 UTC 2024 My preferred sport is football
Thu Jan  4 14:12:06 UTC 2024 My preferred sport is cricket
Thu Jan  4 14:12:16 UTC 2024 My preferred sport is cricket
```

Khi bạn có một ConfigMap được ánh xạ vào một Pod đang chạy bằng
volume `configMap` hoặc volume `projected`, và bạn cập nhật ConfigMap đó,
Pod đang chạy sẽ nhận thấy bản cập nhật gần như ngay lập tức.  
Tuy nhiên, ứng dụng của bạn chỉ nhận thấy thay đổi nếu nó được viết để chủ động kiểm tra định kỳ (poll) thay đổi,
hoặc theo dõi (watch) các cập nhật tệp.  
Một ứng dụng chỉ nạp cấu hình một lần lúc khởi động sẽ không nhận ra thay đổi.

{{< alert color="info" title="Lưu ý" >}}
Tổng độ trễ từ thời điểm ConfigMap được cập nhật đến thời điểm các khóa mới
được chiếu (project) vào Pod có thể kéo dài bằng chu kỳ đồng bộ (sync period) của kubelet.  
Hãy xem thêm [ConfigMap được gắn sẽ tự động cập nhật](/docs/tasks/configure-pod-container/configure-pod-configmap/#mounted-configmaps-are-updated-automatically).
{{< /alert >}}

## Cập nhật biến môi trường của một Pod thông qua ConfigMap {#rollout-configmap-env}

Sử dụng lệnh `kubectl create configmap` để tạo một ConfigMap từ
[các giá trị tường minh (literal values)](/docs/tasks/configure-pod-container/configure-pod-configmap/#create-configmaps-from-literal-values):

```shell
kubectl create configmap fruits --from-literal=fruits=apples
```

Dưới đây là một ví dụ về manifest của Deployment có biến môi trường được cấu hình thông qua ConfigMap `fruits`.

{{% code_sample file="deployments/deployment-with-configmap-as-envvar.yaml" %}}

Tạo Deployment:

```shell
kubectl apply -f https://k8s.io/examples/deployments/deployment-with-configmap-as-envvar.yaml
```

Kiểm tra các Pod thuộc Deployment này để đảm bảo chúng đã sẵn sàng (lọc theo
{{< glossary_tooltip text="selector" term_id="selector" >}}):

```shell
kubectl get pods --selector=app.kubernetes.io/name=configmap-env-var
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                 READY   STATUS    RESTARTS   AGE
configmap-env-var-59cfc64f7d-74d7z   1/1     Running   0          46s
configmap-env-var-59cfc64f7d-c4wmj   1/1     Running   0          46s
configmap-env-var-59cfc64f7d-dpr98   1/1     Running   0          46s
```

Cặp khóa-giá trị trong ConfigMap được cấu hình làm biến môi trường trong container của Pod.
Kiểm tra điều này bằng cách xem log của một Pod thuộc Deployment.

```shell
kubectl logs deployment/configmap-env-var
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
Found 3 pods, using pod/configmap-env-var-7c994f7769-l74nq
Thu Jan  4 16:07:06 UTC 2024 The basket is full of apples
Thu Jan  4 16:07:16 UTC 2024 The basket is full of apples
Thu Jan  4 16:07:26 UTC 2024 The basket is full of apples
```

Chỉnh sửa ConfigMap:

```shell
kubectl edit configmap fruits
```

Trong trình soạn thảo xuất hiện, thay đổi giá trị của khóa `fruits` từ `apples` thành `mangoes`. Lưu thay đổi của bạn.
Công cụ kubectl sẽ cập nhật ConfigMap tương ứng (nếu bạn gặp lỗi, hãy thử lại).

Dưới đây là một ví dụ về hình dạng manifest sau khi bạn chỉnh sửa:

```yaml
apiVersion: v1
data:
  fruits: mangoes
kind: ConfigMap
# Bạn có thể giữ nguyên phần metadata hiện có.
# Các giá trị bạn thấy sẽ không giống hệt những giá trị này.
metadata:
  creationTimestamp: "2024-01-04T16:04:19Z"
  name: fruits
  namespace: default
  resourceVersion: "1749472"
```

Bạn sẽ thấy kết quả đầu ra như sau:

```
configmap/fruits edited
```

Theo dõi log của Deployment và quan sát kết quả trong vài giây:

```shell
# Như phần giải thích đã nêu, đầu ra KHÔNG thay đổi
kubectl logs deployments/configmap-env-var --follow
```

Lưu ý rằng đầu ra vẫn **không thay đổi**, mặc dù bạn đã chỉnh sửa ConfigMap:

```
Thu Jan  4 16:12:56 UTC 2024 The basket is full of apples
Thu Jan  4 16:13:06 UTC 2024 The basket is full of apples
Thu Jan  4 16:13:16 UTC 2024 The basket is full of apples
Thu Jan  4 16:13:26 UTC 2024 The basket is full of apples
```

{{< alert color="info" title="Lưu ý" >}}
Mặc dù giá trị của khóa bên trong ConfigMap đã thay đổi, biến môi trường
trong Pod vẫn hiển thị giá trị cũ. Điều này là do các biến môi trường của một
tiến trình đang chạy bên trong Pod **không** được cập nhật khi dữ liệu nguồn thay đổi; nếu bạn
muốn buộc áp dụng bản cập nhật, bạn cần để Kubernetes thay thế các Pod hiện có.
Các Pod mới sau đó sẽ chạy với thông tin đã được cập nhật.
{{< /alert >}}

Bạn có thể kích hoạt việc thay thế đó. Thực hiện rollout cho Deployment bằng
[`kubectl rollout`](/docs/reference/kubectl/generated/kubectl_rollout/):

```shell
# Kích hoạt rollout
kubectl rollout restart deployment configmap-env-var

# Chờ rollout hoàn tất
kubectl rollout status deployment configmap-env-var --watch=true
```

Tiếp theo, kiểm tra Deployment:

```shell
kubectl get deployment configmap-env-var
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                READY   UP-TO-DATE   AVAILABLE   AGE
configmap-env-var   3/3     3            3           12m
```

Kiểm tra các Pod:

```shell
kubectl get pods --selector=app.kubernetes.io/name=configmap-env-var
```

Quá trình rollout khiến Kubernetes tạo ra một {{< glossary_tooltip term_id="replica-set" text="ReplicaSet" >}} mới
cho Deployment; điều đó có nghĩa là các Pod hiện có cuối cùng sẽ kết thúc và các Pod mới sẽ được tạo ra.
Sau vài giây, bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                 READY   STATUS        RESTARTS   AGE
configmap-env-var-6d94d89bf5-2ph2l   1/1     Running       0          13s
configmap-env-var-6d94d89bf5-74twx   1/1     Running       0          8s
configmap-env-var-6d94d89bf5-d5vx8   1/1     Running       0          11s
```

{{< alert color="info" title="Lưu ý" >}}
Hãy chờ cho đến khi các Pod cũ kết thúc hoàn toàn trước khi tiếp tục các bước tiếp theo.
{{< /alert >}}

Xem log của một Pod trong Deployment này:

```shell
# Chọn một Pod thuộc Deployment và xem log của nó
kubectl logs deployment/configmap-env-var
```

Bạn sẽ thấy kết quả đầu ra tương tự như dưới đây:

```
Found 3 pods, using pod/configmap-env-var-6d9ff89fb6-bzcf6
Thu Jan  4 16:30:35 UTC 2024 The basket is full of mangoes
Thu Jan  4 16:30:45 UTC 2024 The basket is full of mangoes
Thu Jan  4 16:30:55 UTC 2024 The basket is full of mangoes
```

Điều này minh họa kịch bản cập nhật các biến môi trường trong Pod lấy giá trị
từ một ConfigMap. Các thay đổi đối với giá trị ConfigMap được áp dụng cho Pod trong lần rollout
tiếp theo. Nếu các Pod được tạo ra vì lý do khác, chẳng hạn như scale tăng Deployment, thì các Pod mới
cũng sử dụng các giá trị cấu hình mới nhất; nếu bạn không kích hoạt rollout, ứng dụng của bạn có thể
sẽ chạy với sự pha trộn giữa các giá trị biến môi trường cũ và mới.

## Cập nhật cấu hình thông qua ConfigMap trong một Pod đa container {#rollout-configmap-multiple-containers}

Sử dụng lệnh `kubectl create configmap` để tạo một ConfigMap từ
[các giá trị tường minh (literal values)](/docs/tasks/configure-pod-container/configure-pod-configmap/#create-configmaps-from-literal-values):

```shell
kubectl create configmap color --from-literal=color=red
```

Dưới đây là một ví dụ manifest cho một Deployment quản lý một tập hợp các Pod, mỗi Pod có hai container.
Hai container chia sẻ một volume `emptyDir` dùng để giao tiếp với nhau.
Container thứ nhất chạy một máy chủ web (`nginx`). Đường dẫn gắn cho volume dùng chung trong
container máy chủ web là `/usr/share/nginx/html`. Container hỗ trợ thứ hai dựa trên `alpine`,
và đối với container này, volume `emptyDir` được gắn tại `/pod-data`. Container hỗ trợ ghi
một tệp HTML có nội dung dựa trên một ConfigMap. Container máy chủ web phục vụ tệp HTML đó qua HTTP.

{{% code_sample file="deployments/deployment-with-configmap-two-containers.yaml" %}}

Tạo Deployment:

```shell
kubectl apply -f https://k8s.io/examples/deployments/deployment-with-configmap-two-containers.yaml
```

Kiểm tra các Pod thuộc Deployment này để đảm bảo chúng đã sẵn sàng (lọc theo
{{< glossary_tooltip text="selector" term_id="selector" >}}):

```shell
kubectl get pods --selector=app.kubernetes.io/name=configmap-two-containers
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                        READY   STATUS    RESTARTS   AGE
configmap-two-containers-565fb6d4f4-2xhxf   2/2     Running   0          20s
configmap-two-containers-565fb6d4f4-g5v4j   2/2     Running   0          20s
configmap-two-containers-565fb6d4f4-mzsmf   2/2     Running   0          20s
```

Phơi bày Deployment (công cụ `kubectl` sẽ tạo một
{{<glossary_tooltip text="Service" term_id="service">}} cho bạn):

```shell
kubectl expose deployment configmap-two-containers --name=configmap-service --port=8080 --target-port=80
```

Sử dụng `kubectl` để chuyển tiếp cổng (port-forward):

```shell
# lệnh này sẽ tiếp tục chạy ở chế độ nền
kubectl port-forward service/configmap-service 8080:8080 &
```

Truy cập vào Service.

```shell
curl http://localhost:8080
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
Fri Jan  5 08:08:22 UTC 2024 My preferred color is red
```

Chỉnh sửa ConfigMap:

```shell
kubectl edit configmap color
```

Trong trình soạn thảo xuất hiện, thay đổi giá trị của khóa `color` từ `red` thành `blue`. Lưu thay đổi của bạn.
Công cụ kubectl sẽ cập nhật ConfigMap tương ứng (nếu bạn gặp lỗi, hãy thử lại).

Dưới đây là một ví dụ về hình dạng manifest sau khi bạn chỉnh sửa:

```yaml
apiVersion: v1
data:
  color: blue
kind: ConfigMap
# Bạn có thể giữ nguyên phần metadata hiện có.
# Các giá trị bạn thấy sẽ không giống hệt những giá trị này.
metadata:
  creationTimestamp: "2024-01-05T08:12:05Z"
  name: color
  namespace: configmap
  resourceVersion: "1801272"
  uid: 80d33e4a-cbb4-4bc9-ba8c-544c68e425d6
```

Gửi yêu cầu lặp lại đến URL của Service trong vài giây.

```shell
# Hủy lệnh này khi bạn đã xem xong (Ctrl-C)
while true; do curl --connect-timeout 7.5 http://localhost:8080; sleep 10; done
```

Bạn sẽ thấy đầu ra thay đổi như sau:

```
Fri Jan  5 08:14:00 UTC 2024 My preferred color is red
Fri Jan  5 08:14:02 UTC 2024 My preferred color is red
Fri Jan  5 08:14:20 UTC 2024 My preferred color is red
Fri Jan  5 08:14:22 UTC 2024 My preferred color is red
Fri Jan  5 08:14:32 UTC 2024 My preferred color is blue
Fri Jan  5 08:14:43 UTC 2024 My preferred color is blue
Fri Jan  5 08:15:00 UTC 2024 My preferred color is blue
```

## Cập nhật cấu hình thông qua ConfigMap trong một Pod có chứa sidecar container {#rollout-configmap-sidecar}

Kịch bản trên có thể được tái hiện bằng cách sử dụng một [Sidecar Container](/docs/concepts/workloads/pods/sidecar-containers/)
làm container hỗ trợ để ghi tệp HTML.  
Vì Sidecar Container về mặt khái niệm là một Init Container, nó được đảm bảo khởi động trước container máy chủ web chính.  
Điều này đảm bảo rằng tệp HTML luôn sẵn sàng khi máy chủ web bắt đầu phục vụ.  

Nếu bạn đang tiếp tục từ kịch bản trước, bạn có thể tái sử dụng ConfigMap tên `color` cho kịch bản này.  
Nếu bạn thực hiện kịch bản này một cách độc lập, hãy sử dụng lệnh `kubectl create configmap` để tạo một ConfigMap
từ [các giá trị tường minh (literal values)](/docs/tasks/configure-pod-container/configure-pod-configmap/#create-configmaps-from-literal-values):

```shell
kubectl create configmap color --from-literal=color=blue
```

Dưới đây là một ví dụ manifest cho một Deployment quản lý một tập hợp các Pod, mỗi Pod có một container chính và
một sidecar container. Hai container chia sẻ một volume `emptyDir` dùng để giao tiếp với nhau.
Container chính chạy một máy chủ web (NGINX). Đường dẫn gắn cho volume dùng chung trong container máy chủ web
là `/usr/share/nginx/html`. Container thứ hai là một Sidecar Container dựa trên Alpine Linux đóng vai trò
là container hỗ trợ. Đối với container này, volume `emptyDir` được gắn tại `/pod-data`. Sidecar Container
ghi một tệp HTML có nội dung dựa trên một ConfigMap. Container máy chủ web phục vụ tệp HTML đó qua HTTP.

{{% code_sample file="deployments/deployment-with-configmap-and-sidecar-container.yaml" %}}

Tạo Deployment:

```shell
kubectl apply -f https://k8s.io/examples/deployments/deployment-with-configmap-and-sidecar-container.yaml
```

Kiểm tra các Pod thuộc Deployment này để đảm bảo chúng đã sẵn sàng (lọc theo
{{< glossary_tooltip text="selector" term_id="selector" >}}):

```shell
kubectl get pods --selector=app.kubernetes.io/name=configmap-sidecar-container
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                           READY   STATUS    RESTARTS   AGE
configmap-sidecar-container-5fb59f558b-87rp7   2/2     Running   0          94s
configmap-sidecar-container-5fb59f558b-ccs7s   2/2     Running   0          94s
configmap-sidecar-container-5fb59f558b-wnmgk   2/2     Running   0          94s
```

Phơi bày Deployment (công cụ `kubectl` sẽ tạo một
{{<glossary_tooltip text="Service" term_id="service">}} cho bạn):

```shell
kubectl expose deployment configmap-sidecar-container --name=configmap-sidecar-service --port=8081 --target-port=80
```

Sử dụng `kubectl` để chuyển tiếp cổng (port-forward):

```shell
# lệnh này sẽ tiếp tục chạy ở chế độ nền
kubectl port-forward service/configmap-sidecar-service 8081:8081 &
```

Truy cập vào Service.

```shell
curl http://localhost:8081
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
Sat Feb 17 13:09:05 UTC 2024 My preferred color is blue
```

Chỉnh sửa ConfigMap:

```shell
kubectl edit configmap color
```

Trong trình soạn thảo xuất hiện, thay đổi giá trị của khóa `color` từ `blue` thành `green`. Lưu thay đổi của bạn.
Công cụ kubectl sẽ cập nhật ConfigMap tương ứng (nếu bạn gặp lỗi, hãy thử lại).

Dưới đây là một ví dụ về hình dạng manifest sau khi bạn chỉnh sửa:

```yaml
apiVersion: v1
data:
  color: green
kind: ConfigMap
# Bạn có thể giữ nguyên phần metadata hiện có.
# Các giá trị bạn thấy sẽ không giống hệt những giá trị này.
metadata:
  creationTimestamp: "2024-02-17T12:20:30Z"
  name: color
  namespace: default
  resourceVersion: "1054"
  uid: e40bb34c-58df-4280-8bea-6ed16edccfaa
```

Gửi yêu cầu lặp lại đến URL của Service trong vài giây.

```shell
# Hủy lệnh này khi bạn đã xem xong (Ctrl-C)
while true; do curl --connect-timeout 7.5 http://localhost:8081; sleep 10; done
```

Bạn sẽ thấy đầu ra thay đổi như sau:

```
Sat Feb 17 13:12:35 UTC 2024 My preferred color is blue
Sat Feb 17 13:12:45 UTC 2024 My preferred color is blue
Sat Feb 17 13:12:55 UTC 2024 My preferred color is blue
Sat Feb 17 13:13:05 UTC 2024 My preferred color is blue
Sat Feb 17 13:13:15 UTC 2024 My preferred color is green
Sat Feb 17 13:13:25 UTC 2024 My preferred color is green
Sat Feb 17 13:13:35 UTC 2024 My preferred color is green
```

## Cập nhật cấu hình thông qua ConfigMap bất biến được gắn dưới dạng volume {#rollout-configmap-immutable-volume}

{{< alert color="info" title="Lưu ý" >}}
ConfigMap bất biến (Immutable ConfigMap) đặc biệt hữu ích cho các cấu hình cố định và **không** dự kiến
thay đổi theo thời gian. Việc đánh dấu một ConfigMap là bất biến giúp cải thiện hiệu năng vì kubelet không cần theo dõi các thay đổi của nó.

Nếu bạn thực sự cần thay đổi, bạn nên lên kế hoạch theo một trong các cách sau:

- đổi tên ConfigMap và chuyển sang chạy các Pod tham chiếu tới tên mới
- thay thế tất cả các node trong cluster trước đây từng chạy Pod sử dụng giá trị cũ
- khởi động lại kubelet trên bất kỳ node nào mà trước đó kubelet đã nạp ConfigMap cũ
{{< /alert >}}

Một ví dụ manifest cho [ConfigMap bất biến (Immutable ConfigMap)](/docs/concepts/configuration/configmap/#configmap-immutable) được hiển thị bên dưới.
{{% code_sample file="configmap/immutable-configmap.yaml" %}}

Tạo ConfigMap bất biến:

```shell
kubectl apply -f https://k8s.io/examples/configmap/immutable-configmap.yaml
```

Dưới đây là một ví dụ về manifest của Deployment có ConfigMap bất biến `company-name-20150801` được gắn dưới dạng một
{{< glossary_tooltip text="volume" term_id="volume" >}} vào container duy nhất của Pod.

{{% code_sample file="deployments/deployment-with-immutable-configmap-as-volume.yaml" %}}

Tạo Deployment:

```shell
kubectl apply -f https://k8s.io/examples/deployments/deployment-with-immutable-configmap-as-volume.yaml
```

Kiểm tra các Pod thuộc Deployment này để đảm bảo chúng đã sẵn sàng (lọc theo
{{< glossary_tooltip text="selector" term_id="selector" >}}):

```shell
kubectl get pods --selector=app.kubernetes.io/name=immutable-configmap-volume
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                          READY   STATUS    RESTARTS   AGE
immutable-configmap-volume-78b6fbff95-5gsfh   1/1     Running   0          62s
immutable-configmap-volume-78b6fbff95-7vcj4   1/1     Running   0          62s
immutable-configmap-volume-78b6fbff95-vdslm   1/1     Running   0          62s
```

Container của Pod tham chiếu tới dữ liệu được định nghĩa trong ConfigMap và dùng nó để in báo cáo ra stdout.
Bạn có thể kiểm tra báo cáo này bằng cách xem log của một trong các Pod thuộc Deployment đó:

```shell
# Chọn một Pod thuộc Deployment và xem log của nó
kubectl logs deployments/immutable-configmap-volume
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
Found 3 pods, using pod/immutable-configmap-volume-78b6fbff95-5gsfh
Wed Mar 20 03:52:34 UTC 2024 The name of the company is ACME, Inc.
Wed Mar 20 03:52:44 UTC 2024 The name of the company is ACME, Inc.
Wed Mar 20 03:52:54 UTC 2024 The name of the company is ACME, Inc.
```

{{< alert color="info" title="Lưu ý" >}}
Một khi ConfigMap đã được đánh dấu là bất biến (immutable), bạn không thể hoàn tác thay đổi này
cũng như không thể chỉnh sửa nội dung của trường `data` hoặc `binaryData`.  
Để thay đổi hành vi của các Pod sử dụng cấu hình này,
bạn sẽ tạo một ConfigMap bất biến mới và chỉnh sửa Deployment
để định nghĩa một Pod template hơi khác, tham chiếu tới ConfigMap mới.
{{< /alert >}}

Tạo một ConfigMap bất biến mới bằng manifest dưới đây:

{{% code_sample file="configmap/new-immutable-configmap.yaml" %}}

```shell
kubectl apply -f https://k8s.io/examples/configmap/new-immutable-configmap.yaml
```

Bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
configmap/company-name-20240312 created
```

Kiểm tra ConfigMap vừa mới tạo:

```shell
kubectl get configmap
```

Bạn sẽ thấy kết quả đầu ra hiển thị cả ConfigMap cũ và mới:

```
NAME                    DATA   AGE
company-name-20150801   1      22m
company-name-20240312   1      24s
```

Chỉnh sửa Deployment để tham chiếu tới ConfigMap mới.

Chỉnh sửa Deployment:

```shell
kubectl edit deployment immutable-configmap-volume
```

Trong trình soạn thảo xuất hiện, cập nhật định nghĩa volume hiện có để sử dụng ConfigMap mới.

```yaml
volumes:
- configMap:
    defaultMode: 420
    name: company-name-20240312 # Cập nhật trường này
  name: config-volume
```

Bạn sẽ thấy kết quả đầu ra như sau:

```
deployment.apps/immutable-configmap-volume edited
```

Thao tác này sẽ kích hoạt một rollout. Chờ cho đến khi tất cả các Pod trước đó kết thúc và các Pod mới ở trạng thái sẵn sàng.

Theo dõi trạng thái của các Pod:

```shell
kubectl get pods --selector=app.kubernetes.io/name=immutable-configmap-volume
```

```
NAME                                          READY   STATUS        RESTARTS   AGE
immutable-configmap-volume-5fdb88fcc8-29v8n   1/1     Running       0          13s
immutable-configmap-volume-5fdb88fcc8-52ddd   1/1     Running       0          14s
immutable-configmap-volume-5fdb88fcc8-n5jx4   1/1     Running       0          15s
immutable-configmap-volume-78b6fbff95-5gsfh   1/1     Terminating   0          32m
immutable-configmap-volume-78b6fbff95-7vcj4   1/1     Terminating   0          32m
immutable-configmap-volume-78b6fbff95-vdslm   1/1     Terminating   0          32m
```

Cuối cùng bạn sẽ thấy kết quả đầu ra tương tự như sau:

```
NAME                                          READY   STATUS    RESTARTS   AGE
immutable-configmap-volume-5fdb88fcc8-29v8n   1/1     Running   0          43s
immutable-configmap-volume-5fdb88fcc8-52ddd   1/1     Running   0          44s
immutable-configmap-volume-5fdb88fcc8-n5jx4   1/1     Running   0          45s
```

Xem log của một Pod trong Deployment này:

```shell
# Chọn một Pod thuộc Deployment và xem log của nó
kubectl logs deployment/immutable-configmap-volume
```

Bạn sẽ thấy kết quả đầu ra tương tự như dưới đây:

```
Found 3 pods, using pod/immutable-configmap-volume-5fdb88fcc8-n5jx4
Wed Mar 20 04:24:17 UTC 2024 The name of the company is Fiktivesunternehmen GmbH
Wed Mar 20 04:24:27 UTC 2024 The name of the company is Fiktivesunternehmen GmbH
Wed Mar 20 04:24:37 UTC 2024 The name of the company is Fiktivesunternehmen GmbH
```

Khi tất cả các Deployment đã chuyển sang sử dụng ConfigMap bất biến mới, bạn nên xóa ConfigMap cũ.

```shell
kubectl delete configmap company-name-20150801
```

## Tóm tắt

Các thay đổi đối với một ConfigMap được gắn dưới dạng Volume trên Pod sẽ có hiệu lực mượt mà sau lần đồng bộ tiếp theo của kubelet.

Các thay đổi đối với một ConfigMap cấu hình biến môi trường cho Pod sẽ có hiệu lực sau lần rollout tiếp theo của Pod.

Một khi ConfigMap đã được đánh dấu là bất biến, bạn không thể hoàn tác thay đổi này
(bạn không thể biến một ConfigMap bất biến trở lại thành có thể thay đổi), và bạn cũng không thể thực hiện bất kỳ thay đổi nào
đối với nội dung của trường `data` hoặc `binaryData`. Bạn có thể xóa và tạo lại
ConfigMap, hoặc tạo một ConfigMap mới khác. Khi bạn xóa một ConfigMap,
các container đang chạy và Pod của chúng vẫn giữ nguyên điểm gắn (mount point) tới bất kỳ volume nào từng tham chiếu
đến ConfigMap hiện có đó.

## {{% heading "cleanup" %}}

Dừng các lệnh `kubectl port-forward` nếu chúng vẫn đang chạy.

Xóa các tài nguyên đã tạo trong quá trình thực hiện hướng dẫn:

```shell
kubectl delete deployment configmap-volume configmap-env-var configmap-two-containers configmap-sidecar-container immutable-configmap-volume
kubectl delete service configmap-service configmap-sidecar-service
kubectl delete configmap sport fruits color company-name-20240312

kubectl delete configmap company-name-20150801 # Trong trường hợp bước trên chưa xóa
```
