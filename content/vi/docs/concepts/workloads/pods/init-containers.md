---
title: Init Container
content_type: concept
weight: 40
---

<!-- overview -->
Trang này cung cấp tổng quan về init container: các container chuyên biệt chạy
trước các app container trong một {{< glossary_tooltip text="Pod" term_id="pod" >}}.
Init container có thể chứa các tiện ích hoặc script thiết lập không có sẵn trong image của ứng dụng.

Bạn có thể chỉ định init container trong đặc tả Pod, bên cạnh mảng `containers`
(mô tả các app container).

Trong Kubernetes, [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/) là một container
khởi động trước container ứng dụng chính và _tiếp tục chạy_. Tài liệu này nói về init container:
các container chạy đến khi hoàn thành trong quá trình khởi tạo Pod.

<!-- body -->

## Tìm hiểu về init container

Một {{< glossary_tooltip text="Pod" term_id="pod" >}} có thể có nhiều container
chạy ứng dụng bên trong, nhưng nó cũng có thể có một hoặc nhiều init container, được chạy
trước khi các app container khởi động.

Init container giống hệt container thông thường, ngoại trừ:

* Init container luôn chạy đến khi hoàn thành.
* Mỗi init container phải hoàn thành thành công trước khi init container tiếp theo bắt đầu.

Nếu init container của Pod bị lỗi, kubelet sẽ liên tục khởi động lại init container đó cho đến khi thành công.
Tuy nhiên, nếu Pod có `restartPolicy` là Never, và một init container bị lỗi trong lúc khởi động Pod đó, Kubernetes coi toàn bộ Pod là thất bại.

Để chỉ định init container cho Pod, hãy thêm trường `initContainers` vào
[đặc tả Pod](/docs/reference/kubernetes-api/workload-resources/pod-v1/#PodSpec),
dưới dạng một mảng các phần tử `container` (tương tự trường `containers` của app container và nội dung của nó).
Xem [Container](/docs/reference/kubernetes-api/workload-resources/pod-v1/#Container) trong
tài liệu tham chiếu API để biết thêm chi tiết.

Trạng thái của các init container được trả về trong trường `.status.initContainerStatuses`
dưới dạng một mảng trạng thái container (tương tự trường `.status.containerStatuses`).

### Khác biệt so với container thông thường

Init container hỗ trợ tất cả các trường và tính năng của app container,
bao gồm giới hạn tài nguyên, [volume](/docs/concepts/storage/volumes/) và các thiết lập bảo mật. Tuy nhiên,
yêu cầu và giới hạn tài nguyên của init container được xử lý khác đi,
như được nêu trong [Yêu cầu và giới hạn tài nguyên](#resource-sharing-within-containers).

Init container thông thường (nói cách khác: không bao gồm sidecar container) không hỗ trợ các trường
`lifecycle`, `livenessProbe`, `readinessProbe` hay `startupProbe`. Init container
phải chạy đến khi hoàn thành thì Pod mới có thể sẵn sàng; sidecar container tiếp tục chạy
trong suốt vòng đời của Pod, và _có_ hỗ trợ một số probe. Xem [sidecar container](/docs/concepts/workloads/pods/sidecar-containers/)
để biết thêm chi tiết về sidecar container.

Nếu bạn chỉ định nhiều init container cho một Pod, kubelet chạy lần lượt từng init
container. Mỗi init container phải thành công thì init container tiếp theo mới được chạy.
Khi tất cả init container đã chạy đến khi hoàn thành, kubelet khởi tạo
các container ứng dụng của Pod và chạy chúng như bình thường.

### Khác biệt so với sidecar container

Init container chạy và hoàn thành tác vụ của chúng trước khi container ứng dụng chính khởi động.
Không giống [sidecar container](/docs/concepts/workloads/pods/sidecar-containers),
init container không chạy liên tục song song với các container chính.

Init container chạy tuần tự đến khi hoàn thành, và container chính không khởi động
cho đến khi tất cả init container đã hoàn thành thành công.

Init container không hỗ trợ `lifecycle`, `livenessProbe`, `readinessProbe` hay
`startupProbe`, trong khi sidecar container hỗ trợ tất cả các [probe](/docs/concepts/workloads/pods/probes/#types-of-probe) này để kiểm soát vòng đời của chúng.

Init container dùng chung tài nguyên (CPU, bộ nhớ, mạng) với các container ứng dụng
chính nhưng không tương tác trực tiếp với chúng. Tuy nhiên, chúng có thể dùng các volume
chia sẻ để trao đổi dữ liệu.

## Sử dụng init container

Vì init container có image tách biệt với app container, chúng
có một số lợi thế đối với mã liên quan đến khởi động:

* Init container có thể chứa các tiện ích hoặc mã tùy chỉnh phục vụ thiết lập mà không có sẵn trong image
  của ứng dụng. Ví dụ, không cần tạo image `FROM` một image khác chỉ để dùng một công cụ như
  `sed`, `awk`, `python` hay `dig` trong lúc thiết lập.
* Vai trò xây dựng image ứng dụng và vai trò triển khai có thể làm việc độc lập mà
  không cần cùng nhau xây dựng một app image duy nhất.
* Init container có thể chạy với góc nhìn khác về hệ thống tệp so với app container trong
  cùng Pod. Do đó, chúng có thể được cấp quyền truy cập vào
  {{< glossary_tooltip text="Secret" term_id="secret" >}} mà app container không truy cập được.
* Vì init container chạy đến khi hoàn thành trước khi bất kỳ app container nào khởi động, init container cung cấp
  một cơ chế để chặn hoặc trì hoãn việc khởi động app container cho đến khi một tập điều kiện tiên quyết được đáp ứng. Khi
  các điều kiện tiên quyết được đáp ứng, tất cả app container trong Pod có thể khởi động song song.
* Init container có thể chạy an toàn các tiện ích hoặc mã tùy chỉnh mà nếu không sẽ khiến image của
  app container kém an toàn hơn. Bằng cách tách riêng các công cụ không cần thiết, bạn có thể hạn chế bề mặt
  tấn công của image app container.


### Ví dụ
Dưới đây là một số ý tưởng về cách dùng init container:

* Chờ một {{< glossary_tooltip text="Service" term_id="service">}} được
  tạo, bằng một lệnh shell một dòng như:
  ```shell
  for i in {1..100}; do sleep 1; if nslookup myservice; then exit 0; fi; done; exit 1
  ```

* Đăng ký Pod này với một máy chủ từ xa từ downward API bằng một lệnh như:
  ```shell
  curl -X POST http://$MANAGEMENT_SERVICE_HOST:$MANAGEMENT_SERVICE_PORT/register -d 'instance=$(<POD_NAME>)&ip=$(<POD_IP>)'
  ```

* Chờ một khoảng thời gian trước khi khởi động app container bằng một lệnh như
  ```shell
  sleep 60
  ```

* Clone một Git repository vào một {{< glossary_tooltip text="Volume" term_id="volume" >}}

* Đặt các giá trị vào một tệp cấu hình và chạy một công cụ template để tự động
  tạo tệp cấu hình cho app container chính. Ví dụ,
  đặt giá trị `POD_IP` vào một cấu hình và tạo tệp
  cấu hình của ứng dụng chính bằng Jinja.

#### Init container trong thực tế

Ví dụ này định nghĩa một Pod đơn giản có hai init container.
Init container đầu tiên chờ `myservice`, và init container thứ hai chờ `mydb`. Khi cả hai
init container hoàn thành, Pod chạy app container từ phần `spec` của nó.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: myapp-pod
  labels:
    app.kubernetes.io/name: MyApp
spec:
  containers:
  - name: myapp-container
    image: busybox:1.28
    command: ['sh', '-c', 'echo The app is running! && sleep 3600']
  initContainers:
  - name: init-myservice
    image: busybox:1.28
    command: ['sh', '-c', "until nslookup myservice.$(cat /var/run/secrets/kubernetes.io/serviceaccount/namespace).svc.cluster.local; do echo waiting for myservice; sleep 2; done"]
  - name: init-mydb
    image: busybox:1.28
    command: ['sh', '-c', "until nslookup mydb.$(cat /var/run/secrets/kubernetes.io/serviceaccount/namespace).svc.cluster.local; do echo waiting for mydb; sleep 2; done"]
```

Bạn có thể khởi động Pod này bằng cách chạy:

```shell
kubectl apply -f myapp.yaml
```
Đầu ra tương tự như sau:
```
pod/myapp-pod created
```

Và kiểm tra trạng thái của nó bằng:
```shell
kubectl get -f myapp.yaml
```
Đầu ra tương tự như sau:
```
NAME        READY     STATUS     RESTARTS   AGE
myapp-pod   0/1       Init:0/2   0          6m
```

hoặc để xem chi tiết hơn:
```shell
kubectl describe -f myapp.yaml
```
Đầu ra tương tự như sau:
```
Name:          myapp-pod
Namespace:     default
[...]
Labels:        app.kubernetes.io/name=MyApp
Status:        Pending
[...]
Init Containers:
  init-myservice:
[...]
    State:         Running
[...]
  init-mydb:
[...]
    State:         Waiting
      Reason:      PodInitializing
    Ready:         False
[...]
Containers:
  myapp-container:
[...]
    State:         Waiting
      Reason:      PodInitializing
    Ready:         False
[...]
Events:
  FirstSeen    LastSeen    Count    From                      SubObjectPath                           Type          Reason        Message
  ---------    --------    -----    ----                      -------------                           --------      ------        -------
  16s          16s         1        {default-scheduler }                                              Normal        Scheduled     Successfully assigned myapp-pod to 172.17.4.201
  16s          16s         1        {kubelet 172.17.4.201}    spec.initContainers{init-myservice}     Normal        Pulling       pulling image "busybox"
  13s          13s         1        {kubelet 172.17.4.201}    spec.initContainers{init-myservice}     Normal        Pulled        Successfully pulled image "busybox"
  13s          13s         1        {kubelet 172.17.4.201}    spec.initContainers{init-myservice}     Normal        Created       Created container init-myservice
  13s          13s         1        {kubelet 172.17.4.201}    spec.initContainers{init-myservice}     Normal        Started       Started container init-myservice
```

Để xem log của các init container trong Pod này, chạy:
```shell
kubectl logs myapp-pod -c init-myservice # Inspect the first init container
kubectl logs myapp-pod -c init-mydb      # Inspect the second init container
```

Tại thời điểm này, các init container đó sẽ đang chờ để tìm thấy các {{< glossary_tooltip text="Service" term_id="service" >}} có tên
`mydb` và `myservice`.

Dưới đây là một cấu hình bạn có thể dùng để làm cho các Service đó xuất hiện:

```yaml
---
apiVersion: v1
kind: Service
metadata:
  name: myservice
spec:
  ports:
  - protocol: TCP
    port: 80
    targetPort: 9376
---
apiVersion: v1
kind: Service
metadata:
  name: mydb
spec:
  ports:
  - protocol: TCP
    port: 80
    targetPort: 9377
```

Để tạo các service `mydb` và `myservice`:

```shell
kubectl apply -f services.yaml
```
Đầu ra tương tự như sau:
```
service/myservice created
service/mydb created
```

Sau đó bạn sẽ thấy các init container đó hoàn thành, và Pod `myapp-pod`
chuyển sang trạng thái Running:

```shell
kubectl get -f myapp.yaml
```
Đầu ra tương tự như sau:
```
NAME        READY     STATUS    RESTARTS   AGE
myapp-pod   1/1       Running   0          9m
```

Ví dụ đơn giản này sẽ gợi ý cho bạn cách tạo các init container của riêng mình.
Phần [Tiếp theo](#what-s-next) có liên kết tới một ví dụ chi tiết hơn.

## Hành vi chi tiết {#detailed-behavior}

Trong quá trình khởi động Pod, kubelet trì hoãn việc chạy init container cho đến khi mạng
và lưu trữ sẵn sàng. Sau đó kubelet chạy các init container của Pod theo thứ tự
chúng xuất hiện trong spec của Pod.

Mỗi init container phải thoát thành công trước khi
container tiếp theo bắt đầu. Nếu một container không khởi động được do runtime hoặc
thoát với lỗi, nó được thử lại theo `restartPolicy` của Pod. Tuy nhiên,
nếu `restartPolicy` của Pod được đặt là Always, các init container dùng
`restartPolicy` là OnFailure.

Một Pod không thể `Ready` cho đến khi tất cả init container đã thành công. Các cổng trên
init container không được gộp vào một Service. Một Pod đang khởi tạo
ở trạng thái `Pending` nhưng nên có condition `Initialized` được đặt là false.

Nếu Pod [khởi động lại](#pod-restart-reasons), hoặc bị khởi động lại, tất cả init container
phải thực thi lại.

Các thay đổi đối với spec của init container bị giới hạn ở trường image của container.
Việc sửa trực tiếp trường `image` của một init container _không_ khởi động lại
Pod hay kích hoạt việc tạo lại nó. Nếu Pod chưa khởi động, thay đổi đó có thể
ảnh hưởng đến cách Pod khởi động.

Với [pod template](/docs/concepts/workloads/pods/#pod-templates)
bạn thường có thể thay đổi bất kỳ trường nào của init container; tác động của việc thay đổi
đó phụ thuộc vào nơi pod template được sử dụng.

Vì init container có thể bị khởi động lại, thử lại hoặc thực thi lại, mã của init container
phải có tính idempotent. Đặc biệt, mã ghi vào bất kỳ volume `emptyDir` nào
nên sẵn sàng cho khả năng tệp đầu ra đã tồn tại.

Init container có tất cả các trường của app container. Tuy nhiên, Kubernetes
cấm dùng `readinessProbe` vì init container không thể
định nghĩa trạng thái sẵn sàng tách biệt với việc hoàn thành. Điều này được thực thi trong bước validation.

Hãy dùng `activeDeadlineSeconds` trên Pod để ngăn init container bị lỗi mãi mãi.
Thời hạn hoạt động (active deadline) bao gồm cả init container.
Tuy nhiên, chỉ nên dùng `activeDeadlineSeconds` nếu các nhóm triển khai ứng dụng của họ dưới dạng Job, vì `activeDeadlineSeconds` có hiệu lực ngay cả sau khi initContainer đã kết thúc.
Nếu bạn đặt nó, một Pod đang chạy đúng cách vẫn sẽ bị `activeDeadlineSeconds` kill.

Tên của mỗi app container và init container trong một Pod phải là duy nhất; một
lỗi validation sẽ được báo cho bất kỳ container nào trùng tên với container khác.

### Yêu cầu và giới hạn tài nguyên {#resource-sharing-within-containers}

Scheduler đặt Pod lên một node dựa trên lượng mỗi loại tài nguyên mà Pod
yêu cầu tính chung, nên các yêu cầu bạn đặt trên init container có thể ảnh hưởng đến
việc Pod có thể được lập lịch hay không và lập lịch ở đâu.

Init container chạy lần lượt từng cái một và kết thúc trước khi app container khởi động,
nên Kubernetes không cộng dồn yêu cầu của chúng với nhau hay với yêu cầu của các app container.
Thay vào đó, Pod yêu cầu đủ tài nguyên để chạy init container lớn nhất của nó.
Nếu yêu cầu của init container lớn nhất vượt quá tổng yêu cầu của các
container chạy sau khi khởi tạo, yêu cầu của Pod được tính dựa trên
yêu cầu của init container đó.
Node giữ chỗ yêu cầu lớn hơn này cho Pod ngay cả sau khi quá trình khởi tạo kết thúc.

Xem [Yêu cầu và giới hạn hiệu dụng của Pod](/docs/concepts/resource-management/effective-pod-requests-limits/)
để biết cách Kubernetes tính yêu cầu và giới hạn của một Pod, kèm các ví dụ.

### Lý do Pod khởi động lại {#pod-restart-reasons}

Một Pod có thể khởi động lại, khiến các init container được thực thi lại, vì các
lý do sau:

* Container hạ tầng của Pod được khởi động lại. Điều này hiếm gặp và phải
  do người có quyền root trên node thực hiện.
* Tất cả container trong Pod bị kết thúc trong khi `restartPolicy` được đặt là Always,
  buộc phải khởi động lại, và bản ghi hoàn thành của init container đã bị mất do
  {{< glossary_tooltip text="garbage collection" term_id="garbage-collection" >}}.

Pod sẽ không bị khởi động lại khi image của init container thay đổi, hoặc bản ghi
hoàn thành của init container bị mất do garbage collection. Điều này
áp dụng cho Kubernetes v1.20 trở lên. Nếu bạn đang dùng phiên bản Kubernetes cũ hơn,
hãy tham khảo tài liệu của phiên bản bạn đang dùng.

## {{% heading "whatsnext" %}} {#what-s-next}

Tìm hiểu thêm về các nội dung sau:
* [Tạo Pod có init container](/docs/tasks/configure-pod-container/configure-pod-initialization/#create-a-pod-that-has-an-init-container).
* [Gỡ lỗi init container](/docs/tasks/debug/debug-application/debug-init-containers/).
* Tổng quan về [kubelet](/docs/reference/command-line-tools-reference/kubelet/) và [kubectl](/docs/reference/kubectl/).
* [Các loại probe](/docs/concepts/workloads/pods/probes/#types-of-probe): liveness, readiness, startup probe.
* [Sidecar container](/docs/concepts/workloads/pods/sidecar-containers).
