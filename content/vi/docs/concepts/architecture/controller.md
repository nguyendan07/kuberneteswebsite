---
title: Controllers
content_type: concept
weight: 30
---

<!-- overview -->

Trong ngành robot và tự động hóa, một _vòng lặp điều khiển (control loop)_ là
một vòng lặp không kết thúc giúp điều tiết trạng thái của một hệ thống.

Đây là một ví dụ về vòng lặp điều khiển: bộ điều nhiệt (thermostat) trong một căn phòng.

Khi bạn đặt nhiệt độ, đó là bạn đang báo cho bộ điều nhiệt biết về
*trạng thái mong muốn (desired state)*. Nhiệt độ thực tế trong phòng là
*trạng thái hiện tại (current state)*. Bộ điều nhiệt hành động để đưa trạng thái hiện tại
tiến gần hơn tới trạng thái mong muốn bằng cách bật hoặc tắt thiết bị.

{{< glossary_definition term_id="controller" length="short">}}




<!-- body -->

## Mô hình controller {#controller-pattern}

Một controller theo dõi ít nhất một loại tài nguyên Kubernetes.
Các {{< glossary_tooltip text="đối tượng" term_id="object" >}} này
có một trường `spec` biểu diễn trạng thái mong muốn.
Controller (hoặc các controller) của tài nguyên đó chịu trách nhiệm đưa trạng thái hiện tại
tiến gần hơn tới trạng thái mong muốn đó.

Controller có thể tự thực hiện hành động; nhưng phổ biến hơn, trong Kubernetes,
một controller sẽ gửi các thông điệp tới
{{< glossary_tooltip text="API server" term_id="kube-apiserver" >}} để tạo ra các
tác động phụ hữu ích. Bạn sẽ thấy các ví dụ về điều này bên dưới.

{{< comment >}}
Some built-in controllers, such as the namespace controller, act on objects
that do not have a spec. For simplicity, this page omits explaining that
detail.
{{< /comment >}}

### Điều khiển thông qua API server {#control-via-api-server}

{{< glossary_tooltip term_id="job" >}} controller là một ví dụ về
controller tích hợp sẵn (built-in) của Kubernetes. Các controller tích hợp sẵn quản lý trạng thái bằng cách
tương tác với API server của cluster.

Job là một tài nguyên Kubernetes chạy một
{{< glossary_tooltip term_id="pod" >}}, hoặc có thể nhiều Pod, để thực hiện
một tác vụ rồi dừng lại.

(Khi đã được [lập lịch](/docs/concepts/scheduling-eviction/), các đối tượng Pod trở thành một phần của
trạng thái mong muốn đối với một kubelet).

Khi Job controller thấy một tác vụ mới, nó đảm bảo rằng ở đâu đó
trong cluster của bạn, các kubelet trên một tập các Node đang chạy đúng
số lượng Pod để hoàn thành công việc.
Bản thân Job controller không chạy bất kỳ Pod hay container nào.
Thay vào đó, Job controller yêu cầu API server tạo hoặc xóa
các Pod.
Các thành phần khác trong
{{< glossary_tooltip text="control plane" term_id="control-plane" >}}
hành động dựa trên thông tin mới đó (có các Pod mới cần được lập lịch và chạy),
và cuối cùng công việc được hoàn thành.

Sau khi bạn tạo một Job mới, trạng thái mong muốn là Job đó phải được hoàn thành.
Job controller đưa trạng thái hiện tại của Job đó tiến gần hơn tới
trạng thái mong muốn của bạn: tạo các Pod thực hiện công việc bạn muốn cho Job đó, sao cho
Job tiến gần hơn tới việc hoàn thành.

Các controller cũng cập nhật các đối tượng cấu hình cho chúng.
Ví dụ: khi công việc của một Job hoàn tất, Job controller
cập nhật đối tượng Job đó để đánh dấu nó là `Finished`.

(Điều này hơi giống cách một số bộ điều nhiệt tắt đèn báo để
cho biết căn phòng của bạn đã đạt tới nhiệt độ bạn đặt).

### Điều khiển trực tiếp {#direct-control}

Trái ngược với Job, một số controller cần thực hiện các thay đổi đối với
những thứ bên ngoài cluster của bạn.

Ví dụ, nếu bạn sử dụng một vòng lặp điều khiển để đảm bảo có
đủ {{< glossary_tooltip text="Node" term_id="node" >}}
trong cluster, thì controller đó cần thứ gì đó bên ngoài
cluster hiện tại để thiết lập các Node mới khi cần thiết.

Các controller tương tác với trạng thái bên ngoài sẽ lấy trạng thái mong muốn từ
API server, sau đó giao tiếp trực tiếp với hệ thống bên ngoài để đưa
trạng thái hiện tại khớp với trạng thái mong muốn.

(Thực tế có một [controller](https://github.com/kubernetes/autoscaler/)
thực hiện scale ngang các node trong cluster của bạn.)

Điểm quan trọng ở đây là controller thực hiện một số thay đổi để đạt được
trạng thái mong muốn của bạn, rồi báo cáo trạng thái hiện tại trở lại API server của cluster.
Các vòng lặp điều khiển khác có thể quan sát dữ liệu được báo cáo đó và thực hiện hành động của riêng chúng.

Trong ví dụ bộ điều nhiệt, nếu căn phòng rất lạnh thì một controller khác
cũng có thể bật máy sưởi chống đóng băng. Với các cluster Kubernetes, control
plane làm việc gián tiếp với các công cụ quản lý địa chỉ IP, dịch vụ lưu trữ,
API của cloud provider và các dịch vụ khác bằng cách
[mở rộng Kubernetes](/docs/concepts/extend-kubernetes/) để triển khai điều đó.

## Trạng thái mong muốn so với trạng thái hiện tại {#desired-vs-current}

Kubernetes tiếp cận hệ thống theo tư duy cloud-native và có khả năng xử lý
sự thay đổi liên tục.

Cluster của bạn có thể đang thay đổi tại bất kỳ thời điểm nào khi công việc diễn ra và
các vòng lặp điều khiển tự động khắc phục sự cố. Điều này có nghĩa là,
về mặt tiềm năng, cluster của bạn không bao giờ đạt tới một trạng thái ổn định cố định.

Miễn là các controller của cluster đang chạy và có thể thực hiện
các thay đổi hữu ích, việc trạng thái tổng thể có ổn định hay không không quan trọng.

## Thiết kế {#design}

Là một nguyên lý trong thiết kế, Kubernetes sử dụng rất nhiều controller mà mỗi controller quản lý
một khía cạnh cụ thể của trạng thái cluster. Phổ biến nhất là một vòng lặp điều khiển cụ thể
(controller) sử dụng một loại tài nguyên làm trạng thái mong muốn và quản lý một
loại tài nguyên khác để hiện thực hóa trạng thái mong muốn đó. Ví dụ,
controller cho Job theo dõi các đối tượng Job (để phát hiện công việc mới) và các đối tượng Pod
(để chạy Job, rồi theo dõi khi nào công việc hoàn thành). Trong trường hợp này,
một thành phần khác tạo ra các Job, còn Job controller tạo ra các Pod.

Việc có nhiều controller đơn giản sẽ hữu ích hơn là một tập hợp nguyên khối các vòng lặp điều khiển
liên kết chặt chẽ với nhau. Các controller có thể gặp lỗi, vì vậy Kubernetes được thiết kế để
cho phép điều đó xảy ra.

{{< note >}}
Có thể có nhiều controller cùng tạo hoặc cập nhật cùng một loại đối tượng.
Ở phía sau, các controller của Kubernetes đảm bảo rằng chúng chỉ chú ý
tới các tài nguyên được liên kết với tài nguyên điều khiển của riêng chúng.

Ví dụ, bạn có thể có cả Deployment và Job; cả hai đều tạo ra Pod.
Job controller sẽ không xóa các Pod do Deployment của bạn tạo ra,
vì có thông tin ({{< glossary_tooltip term_id="label" text="label" >}})
mà các controller có thể dùng để phân biệt các Pod đó.
{{< /note >}}

## Các cách chạy controller {#running-controllers}

Kubernetes đi kèm một tập hợp các controller tích hợp sẵn chạy bên trong
{{< glossary_tooltip term_id="kube-controller-manager" >}}. Các
controller tích hợp sẵn này cung cấp các hành vi cốt lõi quan trọng.

Deployment controller và Job controller là các ví dụ về controller
đi kèm như một phần của chính Kubernetes (controller tích hợp sẵn).
Kubernetes cho phép bạn chạy một control plane có khả năng phục hồi cao, sao cho nếu bất kỳ
controller tích hợp sẵn nào gặp lỗi, một phần khác của control plane sẽ tiếp quản công việc.

Bạn có thể tìm thấy các controller chạy bên ngoài control plane để mở rộng Kubernetes.
Hoặc, nếu muốn, bạn có thể tự viết một controller mới.
Bạn có thể chạy controller của riêng mình dưới dạng một tập các Pod,
hoặc chạy bên ngoài Kubernetes. Cách nào phù hợp nhất sẽ tùy thuộc vào việc controller cụ thể đó làm gì.

## {{% heading "whatsnext" %}}

* Đọc về [control plane Kubernetes](/docs/concepts/architecture/#control-plane-components)
* Khám phá một số [đối tượng Kubernetes](/docs/concepts/overview/working-with-objects/) cơ bản
* Tìm hiểu thêm về [Kubernetes API](/docs/concepts/overview/kubernetes-api/)
* Nếu bạn muốn tự viết controller của riêng mình, hãy xem
  [các mẫu mở rộng Kubernetes](/docs/concepts/extend-kubernetes/#extension-patterns)
  và kho lưu trữ [sample-controller](https://github.com/kubernetes/sample-controller).
