---
reviewers:
- huynguyennovem
title: "Tổng quan"
description: >
  Kubernetes là một nền tảng mã nguồn mở, di động và có thể mở rộng để quản lý các workload và dịch vụ được container hóa, hỗ trợ cả cấu hình khai báo lẫn tự động hóa. Kubernetes có hệ sinh thái lớn và phát triển nhanh. Các dịch vụ, hỗ trợ và công cụ cho Kubernetes được cung cấp rộng rãi.
content_type: concept
weight: 20
theme_lock: light
card:
  name: concepts
  weight: 10
  anchors:
  - anchor: "#why-you-need-kubernetes-and-what-can-it-do"
    title: Tại sao cần Kubernetes?
no_list: true
aliases:
- /vi/docs/concepts/overview/what-is-kubernetes/
---

<!-- overview -->
Trang này là phần tổng quan về Kubernetes.


<!-- body -->

Cái tên Kubernetes bắt nguồn từ tiếng Hy Lạp, nghĩa là người lái tàu hoặc hoa tiêu. K8s là cách viết tắt
có được bằng cách đếm tám chữ cái nằm giữa chữ "K" và chữ "s". Google mở mã nguồn dự án
Kubernetes vào năm 2014. Kubernetes kết hợp
[hơn 15 năm kinh nghiệm của Google](/blog/2015/04/borg-predecessor-to-kubernetes/) trong việc chạy
các workload production ở quy mô lớn với những ý tưởng và thực hành tốt nhất từ cộng đồng.

## Tại sao bạn cần Kubernetes và nó có thể làm gì {#why-you-need-kubernetes-and-what-can-it-do}

Container là một cách tốt để đóng gói và chạy các ứng dụng của bạn. Trong môi trường
production, bạn cần quản lý các container chạy ứng dụng và
đảm bảo không có thời gian ngừng hoạt động. Ví dụ, nếu một container bị sập, một
container khác cần được khởi động. Sẽ dễ dàng hơn nếu hành vi này được một hệ thống tự xử lý, phải không?

Đó là lúc Kubernetes xuất hiện để giúp bạn! Kubernetes cung cấp một framework
để chạy các hệ thống phân tán một cách bền vững. Nó lo việc mở rộng quy mô và chuyển đổi dự phòng (failover) cho
ứng dụng của bạn, cung cấp các mẫu triển khai, và nhiều hơn nữa. Ví dụ: Kubernetes
có thể dễ dàng quản lý một lần triển khai canary cho hệ thống của bạn.

Kubernetes cung cấp cho bạn:

* **Service discovery và cân bằng tải**
  Kubernetes có thể expose một container bằng tên DNS hoặc địa chỉ IP riêng của nó.
  Nếu lưu lượng tới một container cao, Kubernetes có thể cân bằng tải và phân phối
  lưu lượng mạng để việc triển khai ổn định.
* **Điều phối lưu trữ**
  Kubernetes cho phép bạn tự động mount một hệ thống lưu trữ mà bạn chọn, chẳng hạn
  lưu trữ cục bộ, các nhà cung cấp public cloud, và nhiều loại khác.
* **Tự động rollout và rollback**
  Bạn có thể mô tả trạng thái mong muốn cho các container đã triển khai bằng Kubernetes,
  và nó có thể thay đổi trạng thái thực tế sang trạng thái mong muốn với tốc độ được kiểm soát.
  Ví dụ, bạn có thể tự động hóa Kubernetes để tạo container mới cho
  deployment của bạn, xóa các container hiện có và chuyển toàn bộ tài nguyên của chúng sang container mới.
* **Tự động đóng gói (bin packing)**
  Bạn cung cấp cho Kubernetes một cluster các node để nó chạy các tác vụ được container hóa.
  Bạn cho Kubernetes biết mỗi container cần bao nhiêu CPU và bộ nhớ (RAM). Kubernetes có thể xếp
  các container vào các node của bạn để tận dụng tài nguyên tốt nhất.
* **Tự phục hồi**
  Kubernetes khởi động lại các container bị lỗi, thay thế container, diệt các container không
  phản hồi với health check do bạn định nghĩa, và không quảng bá chúng tới client cho đến khi
  chúng sẵn sàng phục vụ.
* **Quản lý Secret và cấu hình**
  Kubernetes cho phép bạn lưu trữ và quản lý thông tin nhạy cảm, như mật khẩu, token OAuth
  và khóa SSH. Bạn có thể triển khai và cập nhật secret cũng như cấu hình ứng dụng
  mà không cần build lại container image, và không để lộ secret trong cấu hình stack của bạn.
* **Thực thi theo lô**
  Ngoài các dịch vụ, Kubernetes có thể quản lý các workload batch và CI của bạn, thay thế các container bị lỗi nếu muốn.
* **Mở rộng theo chiều ngang**
  Tăng giảm quy mô ứng dụng bằng một lệnh đơn giản, bằng giao diện UI, hoặc tự động dựa trên mức sử dụng CPU.
* **IPv4/IPv6 dual-stack**
  Cấp phát địa chỉ IPv4 và IPv6 cho Pod và Service.
* **Được thiết kế để mở rộng**
  Thêm tính năng vào cluster Kubernetes của bạn mà không cần thay đổi mã nguồn upstream.

## Những gì Kubernetes không phải

Kubernetes không phải là một hệ thống PaaS (Platform as a Service) truyền thống, trọn gói.
Vì Kubernetes hoạt động ở mức container thay vì mức phần cứng,
nó cung cấp một số tính năng áp dụng chung thường có ở các dịch vụ PaaS, như
triển khai, mở rộng quy mô, cân bằng tải, và cho phép người dùng tích hợp các giải pháp ghi log, giám sát
và cảnh báo của riêng họ. Tuy nhiên, Kubernetes không phải là một khối nguyên khối, và các giải pháp mặc định này
là tùy chọn và có thể cắm vào. Kubernetes cung cấp các khối xây dựng để tạo ra các nền tảng
cho nhà phát triển, nhưng vẫn giữ quyền lựa chọn và sự linh hoạt của người dùng ở những chỗ quan trọng.

Kubernetes:

* Không giới hạn các loại ứng dụng được hỗ trợ. Kubernetes hướng tới việc hỗ trợ một
  loạt workload cực kỳ đa dạng, gồm cả workload không trạng thái (stateless), có trạng thái (stateful) và xử lý dữ liệu.
  Nếu một ứng dụng có thể chạy trong container, nó sẽ chạy rất tốt trên Kubernetes.
* Không triển khai mã nguồn và không build ứng dụng của bạn. Các quy trình Continuous Integration,
  Delivery và Deployment (CI/CD) được quyết định bởi văn hóa và sở thích của tổ chức
  cũng như các yêu cầu kỹ thuật.
* Không cung cấp các dịch vụ ở tầng ứng dụng như dịch vụ tích hợp sẵn, chẳng hạn middleware (ví dụ, message bus),
  framework xử lý dữ liệu (ví dụ, Spark), cơ sở dữ liệu (ví dụ, MySQL), cache, hay
  hệ thống lưu trữ cluster (ví dụ, Ceph). Các thành phần như vậy có thể chạy trên
  Kubernetes, và/hoặc có thể được các ứng dụng chạy trên Kubernetes truy cập thông qua các
  cơ chế di động, chẳng hạn [Open Service Broker](https://openservicebrokerapi.org/).
* Không quy định giải pháp ghi log, giám sát hay cảnh báo. Nó cung cấp một số tích hợp
  làm bản chứng minh khái niệm, và các cơ chế để thu thập và xuất metric.
* Không cung cấp cũng như không bắt buộc một ngôn ngữ/hệ thống cấu hình (ví dụ, Jsonnet). Nó cung cấp
  một API khai báo mà các dạng đặc tả khai báo tùy ý có thể nhắm tới.
* Không cung cấp cũng như không áp dụng bất kỳ hệ thống cấu hình, bảo trì, quản lý
  hay tự phục hồi máy móc toàn diện nào.
* Ngoài ra, Kubernetes không chỉ là một hệ thống điều phối (orchestration). Thực tế, nó loại bỏ nhu cầu
  điều phối. Định nghĩa kỹ thuật của orchestration là thực thi một quy trình đã định nghĩa:
  trước tiên làm A, rồi B, rồi C. Ngược lại, Kubernetes gồm một tập các tiến trình điều khiển
  độc lập, có thể kết hợp với nhau, liên tục đưa trạng thái hiện tại về phía trạng thái mong muốn đã cho.
  Việc bạn đi từ A đến C bằng cách nào không quan trọng. Cũng không cần điều khiển tập trung. Điều này
  tạo ra một hệ thống dễ sử dụng hơn, mạnh mẽ hơn, bền vững, linh hoạt và dễ mở rộng hơn.

## Bối cảnh lịch sử của Kubernetes {#going-back-in-time}

Hãy cùng xem vì sao Kubernetes lại hữu ích đến vậy bằng cách nhìn ngược về quá khứ.

![Sự tiến hóa của việc triển khai](/images/docs/Container_Evolution.svg)

**Kỷ nguyên triển khai truyền thống:**

Thuở ban đầu, các tổ chức chạy ứng dụng trên máy chủ vật lý. Không có cách nào để định nghĩa
ranh giới tài nguyên cho ứng dụng trên một máy chủ vật lý, và điều này gây ra các vấn đề về phân bổ
tài nguyên. Ví dụ, nếu nhiều ứng dụng chạy trên một máy chủ vật lý, có thể có trường hợp
một ứng dụng chiếm phần lớn tài nguyên, và hậu quả là
các ứng dụng khác hoạt động kém đi. Một giải pháp là chạy mỗi ứng dụng
trên một máy chủ vật lý khác nhau. Nhưng cách này không mở rộng được vì tài nguyên bị dùng không hết, và
các tổ chức tốn kém để duy trì nhiều máy chủ vật lý.

**Kỷ nguyên triển khai ảo hóa:**

Như một giải pháp, ảo hóa được giới thiệu. Nó cho phép bạn
chạy nhiều máy ảo (VM) trên CPU của một máy chủ vật lý. Ảo hóa
cho phép cô lập các ứng dụng giữa các VM và cung cấp một mức độ bảo mật vì
thông tin của một ứng dụng không thể bị ứng dụng khác truy cập tự do.

Ảo hóa giúp tận dụng tài nguyên tốt hơn trên một máy chủ vật lý và cho phép
mở rộng tốt hơn vì một ứng dụng có thể được thêm hoặc cập nhật dễ dàng, giảm
chi phí phần cứng, và nhiều lợi ích khác. Với ảo hóa, bạn có thể trình bày một tập tài nguyên
vật lý như một cluster các máy ảo dùng một lần.

Mỗi VM là một máy hoàn chỉnh chạy tất cả các thành phần, bao gồm cả hệ điều hành
riêng của nó, trên nền phần cứng ảo hóa.

**Kỷ nguyên triển khai container:**

Container tương tự VM, nhưng chúng có các thuộc tính cô lập được nới lỏng hơn để chia sẻ hệ điều hành (OS)
giữa các ứng dụng.
Do đó, container được xem là nhẹ. Tương tự VM, một container
có hệ thống tệp riêng, phần CPU, bộ nhớ, không gian tiến trình, và nhiều thứ khác. Vì chúng
được tách khỏi hạ tầng bên dưới, chúng có thể di động giữa các cloud
và các bản phân phối OS.

Container trở nên phổ biến vì chúng mang lại các lợi ích bổ sung, chẳng hạn:

* Tạo và triển khai ứng dụng linh hoạt: việc tạo container image dễ dàng và hiệu quả hơn
  so với dùng VM image.
* Phát triển, tích hợp và triển khai liên tục: cho phép build và triển khai container image
  đáng tin cậy, thường xuyên với khả năng rollback nhanh và hiệu quả
  (nhờ tính bất biến của image).
* Tách biệt mối quan tâm giữa Dev và Ops: tạo container image của ứng dụng tại thời điểm
  build/release thay vì thời điểm triển khai, qua đó tách ứng dụng
  khỏi hạ tầng.
* Khả năng quan sát (observability): không chỉ hiển thị thông tin và metric ở mức OS, mà còn
  tình trạng ứng dụng và các tín hiệu khác.
* Nhất quán môi trường giữa phát triển, kiểm thử và production: chạy
  giống nhau trên laptop cũng như trên cloud.
* Di động giữa cloud và bản phân phối OS: chạy trên Ubuntu, RHEL, CoreOS, on-premises,
  trên các public cloud lớn, và bất cứ nơi nào khác.
* Quản lý lấy ứng dụng làm trung tâm: nâng mức trừu tượng từ chạy một
  OS trên phần cứng ảo lên chạy một ứng dụng trên OS bằng các tài nguyên logic.
* Micro-service liên kết lỏng, phân tán, co giãn, tự do: ứng dụng được
  chia thành các phần nhỏ hơn, độc lập và có thể được triển khai và quản lý một cách linh động –
  không phải một stack nguyên khối chạy trên một máy lớn duy nhất chuyên dụng.
* Cô lập tài nguyên: hiệu năng ứng dụng có thể dự đoán được.
* Sử dụng tài nguyên: hiệu quả và mật độ cao.


## {{% heading "whatsnext" %}}

* Xem [Các thành phần của Kubernetes](/docs/concepts/overview/components/)
* Xem [Kubernetes API](/docs/concepts/overview/kubernetes-api/)
* Xem [kubectl](/docs/concepts/overview/kubectl/): công cụ dòng lệnh chính của Kubernetes
* Xem [Kiến trúc Cluster](/docs/concepts/architecture/)
* Sẵn sàng [bắt đầu](/docs/setup/)?
