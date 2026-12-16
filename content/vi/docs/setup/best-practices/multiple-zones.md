---
title: Chạy trên nhiều zone
weight: 20
content_type: concept
---

<!-- overview -->

Trang này mô tả cách chạy Kubernetes trên nhiều zone.

<!-- body -->

## Bối cảnh

Kubernetes được thiết kế để một Kubernetes cluster duy nhất có thể chạy
trên nhiều vùng lỗi (failure zone), thường là khi các zone này nằm trong
một nhóm logic gọi là _region_. Các nhà cung cấp cloud lớn định nghĩa một region
là một tập các vùng lỗi (còn gọi là _availability zone_) cung cấp
một tập tính năng nhất quán: trong một region, mỗi zone cung cấp cùng các
API và dịch vụ.

Các kiến trúc cloud điển hình nhằm giảm thiểu khả năng một sự cố ở
một zone cũng làm suy giảm các dịch vụ ở zone khác.

## Hành vi của control plane

Tất cả [thành phần control plane](/docs/concepts/architecture/#control-plane-components)
đều hỗ trợ chạy như một nhóm tài nguyên có thể thay thế cho nhau, được nhân bản theo
từng thành phần.

Khi bạn triển khai control plane của cluster, hãy đặt các bản sao của
các thành phần control plane trên nhiều vùng lỗi. Nếu tính sẵn sàng là
một mối quan tâm quan trọng, hãy chọn ít nhất ba vùng lỗi và nhân bản
từng thành phần control plane (API server, scheduler, etcd,
cluster controller manager) trên ít nhất ba vùng lỗi.
Nếu bạn đang chạy cloud controller manager thì bạn cũng nên
nhân bản nó trên tất cả các vùng lỗi bạn đã chọn.

{{< note >}}
Kubernetes không cung cấp khả năng chịu lỗi xuyên zone cho các endpoint
của API server. Bạn có thể dùng nhiều kỹ thuật để cải thiện tính sẵn sàng của
API server của cluster, gồm DNS round-robin, bản ghi SRV, hoặc
một giải pháp cân bằng tải của bên thứ ba có kiểm tra tình trạng (health check).
{{< /note >}}

## Hành vi của node

Kubernetes tự động rải các Pod của
các tài nguyên workload (như {{< glossary_tooltip text="Deployment" term_id="deployment" >}}
hoặc {{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}})
trên các node khác nhau trong cluster. Việc rải này giúp
giảm tác động của sự cố.

Khi các node khởi động, kubelet trên mỗi node tự động thêm
{{< glossary_tooltip text="label" term_id="label" >}} vào đối tượng Node
đại diện cho kubelet cụ thể đó trong Kubernetes API.
Các label này có thể gồm
[thông tin zone](/docs/reference/labels-annotations-taints/#topologykubernetesiozone).

Nếu cluster của bạn trải rộng trên nhiều zone hoặc region, bạn có thể dùng label của node
kết hợp với
[Pod topology spread constraint](/docs/concepts/scheduling-eviction/topology-spread-constraints/)
để kiểm soát cách các Pod được rải trong cluster giữa các miền lỗi:
region, zone, và thậm chí từng node cụ thể.
Những gợi ý này cho phép
{{< glossary_tooltip text="scheduler" term_id="kube-scheduler" >}} đặt
các Pod để có tính sẵn sàng kỳ vọng tốt hơn, giảm nguy cơ một sự cố
có tương quan ảnh hưởng đến toàn bộ workload của bạn.

Ví dụ, bạn có thể đặt một constraint để đảm bảo 3
bản sao của một StatefulSet đều chạy ở các zone khác nhau, bất cứ khi nào
điều đó khả thi. Bạn có thể định nghĩa điều này theo cách khai báo
mà không cần chỉ rõ những availability zone nào đang được dùng cho
từng workload.

### Phân bổ node trên các zone

Phần lõi của Kubernetes không tạo node cho bạn; bạn cần tự làm việc đó,
hoặc dùng một công cụ như [Cluster API](https://cluster-api.sigs.k8s.io/) để
quản lý node thay bạn.

Với các công cụ như Cluster API, bạn có thể định nghĩa các tập máy chạy
như worker node cho cluster trên nhiều miền lỗi, cùng các quy tắc để
tự động phục hồi cluster khi dịch vụ của cả một zone bị gián đoạn.

## Gán zone thủ công cho Pod

Bạn có thể áp dụng [node selector constraint](/docs/concepts/scheduling-eviction/assign-pod-node/#nodeselector)
cho các Pod bạn tạo, cũng như cho các Pod template trong các tài nguyên workload
như Deployment, StatefulSet hoặc Job.

## Truy cập lưu trữ theo zone

Khi các persistent volume được tạo, Kubernetes tự động thêm label zone 
vào mọi PersistentVolume gắn với một zone cụ thể.
Sau đó {{< glossary_tooltip text="scheduler" term_id="kube-scheduler" >}} đảm bảo,
thông qua predicate `NoVolumeZoneConflict` của nó, rằng các Pod yêu cầu một PersistentVolume nhất định
chỉ được đặt vào cùng zone với volume đó.

Lưu ý rằng cách thêm label zone có thể phụ thuộc vào 
nhà cung cấp cloud và storage provisioner bạn đang dùng. Luôn tham khảo tài liệu 
cụ thể cho môi trường của bạn để đảm bảo cấu hình đúng.

Bạn có thể chỉ định một {{< glossary_tooltip text="StorageClass" term_id="storage-class" >}}
cho PersistentVolumeClaim để xác định các miền lỗi (zone) mà
bộ nhớ lưu trữ thuộc class đó được phép dùng.
Để tìm hiểu cách cấu hình StorageClass nhận biết miền lỗi hoặc zone,
xem [Allowed topologies](/docs/concepts/storage/storage-classes/#allowed-topologies).

## Mạng

Bản thân Kubernetes không có mạng nhận biết zone. Bạn có thể dùng một
[network plugin](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
để cấu hình mạng cho cluster, và giải pháp mạng đó có thể có các
thành phần riêng theo zone. Ví dụ, nếu nhà cung cấp cloud của bạn hỗ trợ Service
có `type=LoadBalancer`, load balancer có thể chỉ gửi lưu lượng tới các Pod chạy trong
cùng zone với thành phần load balancer đang xử lý một kết nối nhất định.
Hãy xem tài liệu của nhà cung cấp cloud để biết chi tiết.

Với các triển khai tùy chỉnh hoặc on-premises, các cân nhắc tương tự cũng áp dụng.
Hành vi của {{< glossary_tooltip text="Service" term_id="service" >}} và
{{< glossary_tooltip text="Ingress" term_id="ingress" >}}, gồm cả cách xử lý
các vùng lỗi khác nhau, sẽ khác nhau tùy theo chính xác cách cluster của bạn được thiết lập.

## Phục hồi sau sự cố

Khi thiết lập cluster, bạn cũng có thể cần cân nhắc liệu thiết lập của bạn có thể khôi phục dịch vụ không
và bằng cách nào, nếu tất cả các vùng lỗi trong một region cùng
ngoại tuyến cùng lúc. Ví dụ, bạn có dựa vào việc luôn có ít nhất
một node có thể chạy Pod trong một zone không?  
Hãy đảm bảo mọi công việc sửa chữa quan trọng đối với cluster không dựa vào
việc có ít nhất một node khỏe mạnh trong cluster. Ví dụ: nếu tất cả node
đều không khỏe, bạn có thể cần chạy một Job sửa chữa với một
{{< glossary_tooltip text="toleration" term_id="toleration" >}} đặc biệt để việc sửa chữa
có thể hoàn tất đủ để đưa ít nhất một node vào hoạt động.

Kubernetes không đi kèm câu trả lời cho thách thức này; tuy nhiên, đó là
điều đáng cân nhắc.

## {{% heading "whatsnext" %}}

Để tìm hiểu cách scheduler đặt các Pod trong cluster, tuân theo các constraint đã cấu hình,
xem [Scheduling và Eviction](/docs/concepts/scheduling-eviction/).
