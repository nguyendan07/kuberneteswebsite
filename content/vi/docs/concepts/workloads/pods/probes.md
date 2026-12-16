---
title: Liveness, Readiness và Startup Probe
content_type: concept
weight: 65
math: true
---

<!-- overview -->

Kubernetes cho phép bạn định nghĩa các _probe_ để liên tục giám sát tình trạng
của các container trong một Pod. Một probe là một chẩn đoán được
{{< glossary_tooltip text="kubelet" term_id="kubelet" >}} thực hiện định kỳ trên một container.
Để thực hiện chẩn đoán, kubelet hoặc thực thi mã bên trong
container, hoặc gửi một yêu cầu mạng.

Dựa trên kết quả probe, Kubernetes có thể khởi động lại các container không khỏe
hoặc ngừng gửi traffic đến các container chưa sẵn sàng.

<!-- body -->

## Các loại probe {#types-of-probe}

kubelet có thể tùy chọn thực hiện và phản ứng với ba loại probe trên các container
đang chạy, mỗi loại phục vụ một mục đích khác nhau:

- [Startup probe](#startup-probe)
- [Liveness probe](#liveness-probe)
- [Readiness probe](#readiness-probe)

### Startup probe {#startup-probe}

Startup probe kiểm tra xem ứng dụng bên trong một container đã khởi động hay chưa.
Nếu có cấu hình startup probe, Kubernetes không thực thi liveness probe hay
readiness probe cho đến khi startup probe thành công, giúp ứng dụng
có thời gian hoàn tất quá trình khởi tạo.

Loại probe này chỉ được thực thi lúc khởi động, khác với liveness probe và readiness
probe được chạy định kỳ.
Nếu startup probe thất bại, kubelet kill container, và container
chịu sự điều chỉnh của [chính sách khởi động lại](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) của nó.

### Liveness probe {#liveness-probe}

Liveness probe xác định khi nào cần khởi động lại một container.
Ví dụ, liveness probe có thể phát hiện tình trạng deadlock, khi một ứng dụng đang
chạy nhưng không thể tiến triển. Khởi động lại một container ở trạng thái như vậy
có thể giúp ứng dụng sẵn sàng hơn dù có lỗi.

Nếu một container thất bại liveness probe nhiều lần hơn mức dung sai đã cấu hình,
kubelet khởi động lại container đó.
Liveness probe không chờ readiness probe thành công. Nếu bạn muốn
chờ trước khi thực thi liveness probe, bạn có thể định nghĩa
`initialDelaySeconds` hoặc dùng một [startup probe](#startup-probe).

{{< caution >}}
Liveness probe có thể là cách hiệu quả để phục hồi sau các lỗi ứng dụng,
nhưng cần dùng một cách thận trọng.
Liveness probe phải được cấu hình cẩn thận để đảm bảo chúng thực sự cho biết
ứng dụng gặp lỗi không thể phục hồi, ví dụ như deadlock.

Triển khai liveness probe không đúng có thể dẫn đến lỗi dây chuyền.
Điều này gây ra việc container bị khởi động lại khi tải cao; các yêu cầu của client thất bại
vì ứng dụng của bạn trở nên kém khả năng scale; và tăng tải lên các
Pod còn lại do một số Pod bị lỗi. Hãy hiểu sự khác biệt giữa liveness probe và
readiness probe và khi nào nên áp dụng chúng cho ứng dụng của bạn.
{{< /caution >}}

### Readiness probe {#readiness-probe}

Readiness probe xác định khi nào một container sẵn sàng nhận traffic.
Điều này hữu ích khi chờ một ứng dụng thực hiện các tác vụ khởi tạo tốn thời gian,
chẳng hạn thiết lập kết nối mạng, tải tệp và làm nóng
cache.
Readiness probe cũng có thể hữu ích ở giai đoạn sau trong vòng đời của container,
ví dụ khi phục hồi sau các sự cố tạm thời hoặc quá tải.

Nếu readiness probe trả về trạng thái thất bại, controller
{{< glossary_tooltip text="EndpointSlice" term_id="endpoint-slice" >}}
sẽ xóa địa chỉ IP của Pod khỏi các EndpointSlice của mọi Service
khớp với Pod đó.

Readiness probe chạy trên container trong suốt vòng đời của nó.

{{< note >}}
Nếu bạn muốn có thể xả hết các yêu cầu (drain) khi Pod bị xóa, bạn không
nhất thiết cần một readiness probe; khi Pod bị xóa, endpoint tương ứng
trong EndpointSlice sẽ cập nhật các [condition](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/#conditions) của nó: condition ready của endpoint
sẽ được đặt thành false, nên các load balancer sẽ không dùng Pod cho
traffic thông thường. Xem [Pod termination](/docs/concepts/workloads/pods/pod-termination/)
để biết thêm thông tin về cách kubelet xử lý việc xóa Pod.
{{< /note >}}

## Khi nào dùng từng loại probe {#when-to-use-each-probe}

### Khi nào nên dùng startup probe? {#when-should-you-use-a-startup-probe}

Startup probe hữu ích cho các Pod có container mất nhiều thời gian để
đi vào hoạt động. Thay vì đặt khoảng liveness dài, bạn có thể cấu hình một
cấu hình riêng để probe container trong lúc khởi động, cho phép một
khoảng thời gian dài hơn mức khoảng liveness cho phép.

<!-- ensure front matter contains math: true -->
Nếu container của bạn thường khởi động mất hơn
\\( initialDelaySeconds + failureThreshold \times  periodSeconds \\), bạn nên chỉ định một
startup probe kiểm tra cùng endpoint với liveness probe. Giá trị mặc định
của `periodSeconds` là 10s. Sau đó bạn nên đặt `failureThreshold` của nó đủ cao
để container có thể khởi động, mà không thay đổi các giá trị mặc định của
liveness probe. Điều này giúp bảo vệ trước deadlock.

### Khi nào nên dùng liveness probe? {#when-should-you-use-a-liveness-probe}

Nếu tiến trình trong container của bạn có thể tự crash mỗi khi nó
gặp vấn đề hoặc trở nên không khỏe, bạn không nhất thiết cần liveness
probe; kubelet sẽ tự động thực hiện hành động đúng theo
`restartPolicy` của Pod.

Nếu bạn muốn container bị kill và khởi động lại khi một probe thất bại, thì
hãy chỉ định một liveness probe, và chỉ định `restartPolicy` là `Always` hoặc
`OnFailure`.

Một mẫu thường gặp cho liveness probe là dùng cùng một endpoint HTTP chi phí thấp
như readiness probe, nhưng với `failureThreshold` cao hơn. Điều này đảm bảo
Pod được ghi nhận là not-ready trong một khoảng thời gian trước khi nó bị kill
cứng.

### Khi nào nên dùng readiness probe? {#when-should-you-use-a-readiness-probe}

Để chỉ bắt đầu gửi traffic đến một Pod khi probe thành công, hãy chỉ định một
readiness probe. Readiness probe có thể giống với liveness probe,
nhưng việc có readiness probe trong spec có nghĩa là Pod sẽ
khởi động mà không nhận traffic nào và chỉ bắt đầu nhận traffic sau khi
probe bắt đầu thành công.

Bạn cũng có thể dùng readiness probe để cho một container tự tạm ngừng
phục vụ để bảo trì, bằng cách kiểm tra một endpoint dành riêng cho readiness khác
với endpoint của liveness probe.

Khi ứng dụng của bạn phụ thuộc chặt vào các dịch vụ back-end, bạn có thể triển khai
cả liveness probe và readiness probe. Liveness probe thành công khi bản thân ứng dụng
khỏe, còn readiness probe kiểm tra thêm rằng từng dịch vụ back-end
cần thiết đều khả dụng. Điều này giúp bạn tránh hướng traffic
đến các Pod chỉ có thể phản hồi bằng thông báo lỗi.

Với các container cần xử lý việc tải dữ liệu lớn, tệp cấu hình hoặc
migration trong lúc khởi động, hãy cân nhắc dùng một [startup probe](#startup-probe).
Tuy nhiên, nếu bạn muốn phát hiện sự khác biệt giữa một ứng dụng đã thất bại
và một ứng dụng vẫn đang xử lý dữ liệu khởi động, bạn có thể thích dùng readiness probe hơn.

## Cơ chế kiểm tra {#check-mechanisms}

Có bốn cách khác nhau để kiểm tra một container bằng probe. Mỗi probe
phải định nghĩa đúng một trong bốn cơ chế này:

`exec`
: Thực thi một lệnh chỉ định bên trong container. Chẩn đoán được
  coi là thành công nếu lệnh thoát với mã trạng thái 0.

`grpc`
: Thực hiện một remote procedure call bằng [gRPC](https://grpc.io/). Đích
  cần triển khai [gRPC health checks](https://grpc.io/grpc/core/md_doc_health-checking.html).
  Chẩn đoán được coi là thành công nếu `status` của phản hồi là
  `SERVING`. Để biết thêm chi tiết, xem [gRPC probe](#grpc-probes).

`httpGet`
: Thực hiện một yêu cầu HTTP `GET` tới địa chỉ IP của Pod trên một
  cổng và đường dẫn chỉ định. Chẩn đoán được coi là thành công nếu phản hồi có
  mã trạng thái lớn hơn hoặc bằng 200 và nhỏ hơn 400.
  Để biết thêm chi tiết, xem [HTTP probe](#http-probes).

`tcpSocket`
: Thực hiện một kiểm tra TCP tới địa chỉ IP của Pod trên một cổng chỉ định.
  Chẩn đoán được coi là thành công nếu cổng đang mở. Nếu hệ thống từ xa
  (container) đóng kết nối ngay sau khi mở, trường hợp này
  được tính là khỏe.
  Để biết thêm chi tiết, xem [TCP probe](#tcp-probes).

{{< caution >}}
Khác với các cơ chế khác, việc triển khai `exec` probe liên quan đến
việc tạo/fork nhiều tiến trình mỗi khi được thực thi. Do đó, với
các cluster có mật độ Pod cao và các khoảng
`initialDelaySeconds`, `periodSeconds` thấp, việc cấu hình bất kỳ probe nào bằng cơ chế exec
có thể gây thêm tải cho mức sử dụng CPU của node. Trong những
trường hợp như vậy, hãy cân nhắc dùng các cơ chế probe thay thế để tránh tải thêm này.
{{< /caution >}}

## Kết quả probe {#probe-results}

kubelet đánh giá kết quả của mỗi lần thực thi probe và thực hiện hành động
tương ứng. Mỗi probe có một trong ba kết quả:

`Success`
: Container đã vượt qua chẩn đoán.

`Failure`
: Container thất bại chẩn đoán. Với liveness probe và startup probe,
  kubelet kill container, và container chịu sự điều chỉnh của
  [chính sách khởi động lại](/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy) của nó.
  Với readiness probe, kubelet đánh dấu container là not ready, và
  Pod ngừng nhận traffic từ các Service khớp.

`Unknown`
: Chẩn đoán thất bại (không cần thực hiện hành động nào, và kubelet sẽ kiểm tra
  tiếp).

Nếu một container không cung cấp một loại probe cụ thể, kubelet luôn
coi kết quả là `Success`. Riêng với readiness probe,
kết quả được coi là `Failure` trước khoảng trễ ban đầu.

## Các trường cấu hình {#configure-probes}

[Probe](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#probe-v1-core)
có một số trường mà bạn có thể dùng để kiểm soát chính xác hơn hành vi của các kiểm tra startup,
liveness và readiness. Ví dụ:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: probe-example
spec:
  containers:
  - name: app
    image: registry.k8s.io/e2e-test-images/agnhost:2.66.1
    args: ["netexec", "--http-port=8080"]
    ports:
    - containerPort: 8080
    startupProbe:
      httpGet:
        path: /healthz
        port: 8080
      failureThreshold: 30
      periodSeconds: 10
    livenessProbe:
      httpGet:
        path: /healthz
        port: 8080
      initialDelaySeconds: 10
      periodSeconds: 5
      timeoutSeconds: 3
      failureThreshold: 3
    readinessProbe:
      httpGet:
        path: /readyz
        port: 8080
      periodSeconds: 5
```

`initialDelaySeconds`
: Số giây sau khi container đã khởi động trước khi các startup, liveness hoặc readiness probe được bắt đầu. Nếu có định nghĩa startup probe, khoảng trễ của liveness và readiness probe không bắt đầu cho đến khi startup probe thành công. Trong một số phiên bản Kubernetes cũ hơn, initialDelaySeconds có thể bị bỏ qua nếu periodSeconds được đặt cao hơn initialDelaySeconds. Tuy nhiên, trong các phiên bản hiện tại, initialDelaySeconds luôn được tuân thủ và probe sẽ không bắt đầu cho đến sau khoảng trễ ban đầu này. Mặc định là 0 giây. Giá trị tối thiểu là 0.

`periodSeconds`
: Tần suất (tính bằng giây) thực hiện probe. Mặc định là 10 giây. Giá trị tối thiểu là 1. Trong khi một container chưa Ready, readiness probe có thể được thực thi vào những thời điểm khác với khoảng `periodSeconds` đã cấu hình. Điều này nhằm giúp Pod sẵn sàng nhanh hơn.

`timeoutSeconds`
: Số giây sau đó probe hết thời gian chờ. Mặc định là 1 giây. Giá trị tối thiểu là 1.

`successThreshold`
: Số lần thành công liên tiếp tối thiểu để probe được coi là thành công sau khi đã thất bại. Mặc định là 1. Phải là 1 đối với liveness và startup probe. Giá trị tối thiểu là 1.

`failureThreshold`
: Sau khi một probe thất bại `failureThreshold` lần liên tiếp, Kubernetes coi toàn bộ kiểm tra là thất bại: container _không_ ready/khỏe/live. Mặc định là 3. Giá trị tối thiểu là 1. Với startup hoặc liveness probe, nếu có ít nhất `failureThreshold` probe thất bại, Kubernetes coi container là không khỏe và kích hoạt khởi động lại cho chính container đó. kubelet tuân thủ giá trị đặt cho `terminationGracePeriodSeconds` của container đó. Với readiness probe thất bại, kubelet tiếp tục chạy container thất bại kiểm tra, và cũng tiếp tục chạy thêm các probe; vì kiểm tra thất bại, kubelet đặt [condition](/docs/concepts/workloads/pods/pod-lifecycle/#pod-conditions) `Ready` của Pod thành `false`.

`terminationGracePeriodSeconds`
: cấu hình một grace period để kubelet chờ giữa lúc kích hoạt việc tắt container thất bại, rồi buộc container runtime dừng container đó. Mặc định là kế thừa giá trị `terminationGracePeriodSeconds` ở cấp Pod (30 giây nếu không chỉ định), và giá trị tối thiểu là 1. Xem [`terminationGracePeriodSeconds` ở cấp probe](#probe-level-terminationgraceperiodseconds) để biết thêm chi tiết.

{{< caution >}}
Triển khai readiness probe không đúng có thể làm số tiến trình trong container
tăng không ngừng, và dẫn đến cạn kiệt tài nguyên nếu không được kiểm soát.
{{< /caution >}}

### `terminationGracePeriodSeconds` ở cấp probe {#probe-level-terminationgraceperiodseconds}

{{< feature-state for_k8s_version="v1.28" state="stable" >}}

Từ phiên bản 1.25 trở lên, người dùng có thể chỉ định `terminationGracePeriodSeconds` ở cấp probe
như một phần của đặc tả probe. Khi cả `terminationGracePeriodSeconds` ở cấp Pod và cấp probe
đều được đặt, kubelet sẽ dùng giá trị ở cấp probe.

Khi đặt `terminationGracePeriodSeconds`, hãy lưu ý những điều sau:

* kubelet luôn tuân thủ trường `terminationGracePeriodSeconds` ở cấp probe
  nếu nó có trên một Pod.
* Nếu bạn có các Pod hiện có đã đặt trường `terminationGracePeriodSeconds`
  và bạn không còn muốn dùng grace period kết thúc theo từng probe nữa, bạn
  phải xóa các Pod hiện có đó.

Ví dụ:

```yaml
spec:
  terminationGracePeriodSeconds: 3600  # pod-level
  containers:
  - name: test
    image: ...

    ports:
    - name: liveness-port
      containerPort: 8080

    livenessProbe:
      httpGet:
        path: /healthz
        port: liveness-port
      failureThreshold: 1
      periodSeconds: 60
      # Override pod-level terminationGracePeriodSeconds
      terminationGracePeriodSeconds: 60
```

`terminationGracePeriodSeconds` ở cấp probe **không thể** được đặt cho readiness probe.
API server sẽ từ chối.

## Chi tiết về cơ chế probe {#probe-mechanism-details}

### HTTP probe {#http-probes}

[HTTP probe](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#httpgetaction-v1-core)
có thêm các trường có thể đặt trên `httpGet`:

* `host`: Tên host để kết nối, mặc định là IP của Pod. Có thể bạn muốn
  đặt "Host" trong `httpHeaders` thay thế.
* `scheme`: Scheme dùng để kết nối tới host (HTTP hoặc HTTPS). Mặc định
  là "HTTP".
* `path`: Đường dẫn để truy cập trên HTTP server. Mặc định là "/".
* `httpHeaders`: Các header tùy chỉnh để đặt trong yêu cầu. HTTP cho phép lặp lại
  header.
* `port`: Tên hoặc số cổng để truy cập trên container. Số phải nằm
  trong khoảng 1 đến 65535.
* `protocol`: Giao thức dùng cho yêu cầu probe. Mặc định là `HTTP1`.
  Đặt thành `HTTP2` để probe qua HTTP/2 cleartext (h2c). Yêu cầu bật
  [feature gate](/docs/reference/command-line-tools-reference/feature-gates/)
  `H2CContainerProbe`.

Với HTTP probe, kubelet gửi một yêu cầu HTTP tới cổng và
đường dẫn chỉ định để thực hiện kiểm tra. kubelet gửi probe tới địa chỉ IP của Pod,
trừ khi địa chỉ bị ghi đè bởi trường `host` tùy chọn trong `httpGet`. Nếu
trường `scheme` được đặt là `HTTPS`, kubelet gửi một yêu cầu HTTPS và bỏ qua
việc xác minh chứng chỉ. Trong hầu hết các tình huống, bạn không muốn đặt trường
`host`. Sau đây là một tình huống bạn sẽ đặt nó. Giả sử container
lắng nghe trên 127.0.0.1 và trường `hostNetwork` của Pod là true. Khi đó `host`,
dưới `httpGet`, nên được đặt là 127.0.0.1. Nếu Pod của bạn dựa vào virtual
host, đây có lẽ là trường hợp phổ biến hơn, bạn không nên dùng `host`, mà
hãy đặt header `Host` trong `httpHeaders`.

Với HTTP probe, kubelet gửi hai header yêu cầu bên cạnh header
`Host` bắt buộc:

- `User-Agent`, mặc định là `kube-probe/{{< skew currentVersion >}}`
  trong đó `{{< skew currentVersion >}}` là phiên bản của kubelet.
- `Accept`, mặc định là `*/*`.

Bạn có thể ghi đè các header này bằng cách định nghĩa `httpHeaders` cho probe.
Ví dụ:

```yaml
livenessProbe:
  httpGet:
    httpHeaders:
      - name: Accept
        value: application/json

startupProbe:
  httpGet:
    httpHeaders:
      - name: User-Agent
        value: MyUserAgent
```

Bạn cũng có thể xóa hai header này bằng cách định nghĩa chúng với giá trị rỗng.

```yaml
livenessProbe:
  httpGet:
    httpHeaders:
      - name: Accept
        value: ""

startupProbe:
  httpGet:
    httpHeaders:
      - name: User-Agent
        value: ""
```

{{< feature-state feature_gate_name="H2CContainerProbe" >}}

Bạn có thể cấu hình một HTTP probe dùng HTTP/2 cleartext (h2c) bằng cách đặt
trường `protocol` thành `HTTP2`. Khi `protocol` được đặt là `HTTP2`, kubelet
dùng h2c (HTTP/2 trên TCP thuần) thay vì HTTP/1.1. `protocol` mặc định
là `HTTP1`. Đặt `protocol: HTTP2` yêu cầu `scheme: HTTP` (mặc định);
API server từ chối tổ hợp `protocol: HTTP2` với
`scheme: HTTPS`. Để biết thêm chi tiết, xem
[Dùng HTTP/2 cleartext (h2c) với HTTP probe](/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/#use-h2c-with-http-probes).

#### Xử lý chuyển hướng {#http-probes-redirects}

Khi kubelet probe một container bằng HTTP, nó chỉ đi theo chuyển hướng (redirect) nếu
chuyển hướng đó tới cùng một host. Điều này bao gồm cả các chuyển hướng đổi
giao thức từ HTTP sang HTTPS, ngay cả khi probe được cấu hình với
`scheme: HTTP`.

Nếu chuyển hướng tới một hostname khác, kubelet không đi theo.
Thay vào đó, kubelet coi probe là thành công và ghi lại một event
`ProbeWarning`.

Nếu kubelet đi theo một chuyển hướng và nhận tổng cộng từ 11 chuyển hướng trở lên, probe
được coi là thành công và ghi lại một event `ProbeWarning`. Ví dụ:

```none
Events:
  Type     Reason        Age                     From               Message
  ----     ------        ----                    ----               -------
  Normal   Scheduled     29m                     default-scheduler  Successfully assigned default/httpbin-7b8bc9cb85-bjzwn to daocloud
  Normal   Pulling       29m                     kubelet            Pulling image "docker.io/kennethreitz/httpbin"
  Normal   Pulled        24m                     kubelet            Successfully pulled image "docker.io/kennethreitz/httpbin" in 5m12.402735213s
  Normal   Created       24m                     kubelet            Created container httpbin
  Normal   Started       24m                     kubelet            Started container httpbin
 Warning  ProbeWarning  4m11s (x1197 over 24m)  kubelet            Readiness probe warning: Probe terminated redirects
```

{{< caution >}}
Khi xử lý một `httpGet` probe, kubelet ngừng đọc phần thân phản hồi sau 10KiB.
Thành công của probe chỉ được xác định bởi mã trạng thái của phản hồi, nằm trong các header phản hồi.

Nếu bạn probe một endpoint trả về phần thân phản hồi lớn hơn **10KiB**,
kubelet vẫn đánh dấu probe là thành công dựa trên mã trạng thái,
nhưng sẽ đóng kết nối sau khi đạt giới hạn 10KiB.
Việc đóng đột ngột này có thể khiến các lỗi **connection reset by peer** hoặc **broken pipe** xuất hiện trong log của ứng dụng,
và rất khó phân biệt với các sự cố mạng thực sự.

Để các `httpGet` probe đáng tin cậy, rất khuyến nghị dùng các endpoint kiểm tra sức khỏe chuyên dụng
trả về phần thân phản hồi tối thiểu. Nếu bạn buộc phải dùng một endpoint hiện có với payload lớn,
hãy cân nhắc dùng một `exec` probe để thực hiện yêu cầu HEAD thay thế.
{{< /caution >}}

### TCP probe {#tcp-probes}

Với TCP probe, kubelet thực hiện kết nối probe tại node, không phải trong
Pod, nghĩa là bạn không thể dùng tên service trong tham số `host`
vì kubelet không thể phân giải nó.

### gRPC probe {#grpc-probes}

{{< feature-state for_k8s_version="v1.27" state="stable" >}}

Nếu ứng dụng của bạn triển khai
[gRPC Health Checking Protocol](https://github.com/grpc/grpc/blob/master/doc/health-checking.md),
bạn có thể cấu hình Kubernetes dùng nó cho các kiểm tra khởi động, liveness hoặc readiness của ứng dụng.

Sau đây là một manifest ví dụ:

{{% code_sample file="pods/probe/grpc-liveness.yaml" %}}

Để dùng gRPC probe, phải cấu hình `port`. Nếu bạn muốn
phân biệt các probe thuộc các loại khác nhau và các probe cho các tính năng khác nhau, bạn có thể
dùng trường `service`. Bạn có thể đặt `service` là giá trị `liveness` và làm cho
endpoint gRPC Health Checking của bạn phản hồi yêu cầu này khác với khi bạn
đặt `service` là `readiness`. Điều này cho phép bạn dùng cùng một endpoint cho
các loại kiểm tra sức khỏe container khác nhau thay vì lắng nghe trên hai
cổng khác nhau. Nếu bạn muốn chỉ định tên service tùy chỉnh của riêng mình và đồng thời chỉ định
loại probe, dự án Kubernetes khuyến nghị bạn dùng một tên
ghép cả hai. Ví dụ: `myservice-liveness` (dùng `-` làm dấu phân cách).

{{< note >}}
Khác với HTTP hoặc TCP probe, bạn không thể chỉ định cổng kiểm tra sức khỏe theo tên,
và không thể cấu hình hostname tùy chỉnh.
{{< /note >}}

Các vấn đề cấu hình (ví dụ: port hoặc service không đúng, giao thức
health checking chưa được triển khai) được coi là probe thất bại, tương tự HTTP và
TCP probe.

{{< feature-state feature_gate_name="GRPCContainerProbeTLS" >}}

Bạn có thể cấu hình một gRPC probe kết nối qua TLS bằng cách đặt trường `mode`
thành `TLS`. Khi `mode` được đặt là `TLS`, kubelet dùng TLS với
`InsecureSkipVerify` (nó không xác minh chứng chỉ của server). `mode`
mặc định là `Plaintext`. Để biết thêm chi tiết, xem
[Dùng TLS với gRPC probe](/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/#grpc-probe-tls).

## {{% heading "whatsnext" %}}

* Tìm hiểu cách
  [Cấu hình Liveness, Readiness và Startup Probe](/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).
* Để xem đặc tả đầy đủ của các trường liên quan đến probe, xem tài liệu tham chiếu API:
  [Pod](/docs/reference/kubernetes-api/workload-resources/pod-v1/),
  [Container](/docs/reference/kubernetes-api/workload-resources/pod-v1/#Container),
  [Probe](/docs/reference/kubernetes-api/workload-resources/pod-v1/#Probe)
