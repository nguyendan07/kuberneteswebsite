---
title: Những điều cần cân nhắc với cluster lớn
weight: 10
---

Một cluster là tập hợp các {{< glossary_tooltip text="node" term_id="node" >}} (máy vật lý
hoặc máy ảo) chạy các agent của Kubernetes, được quản lý bởi
{{< glossary_tooltip text="control plane" term_id="control-plane" >}}.
Kubernetes {{< param "version" >}} hỗ trợ cluster có tối đa 5.000 node. Cụ thể hơn,
Kubernetes được thiết kế để đáp ứng các cấu hình thỏa mãn *tất cả* tiêu chí sau:

* Không quá 110 Pod trên mỗi node
* Không quá 5.000 node
* Không quá 150.000 Pod tổng cộng
* Không quá 300.000 container tổng cộng

Bạn có thể mở rộng cluster bằng cách thêm hoặc bớt node. Cách thực hiện phụ thuộc
vào việc cluster của bạn được triển khai như thế nào.

## Hạn mức tài nguyên của nhà cung cấp cloud {#quota-issues}

Để tránh gặp vấn đề về hạn mức (quota) của nhà cung cấp cloud khi tạo cluster có nhiều node,
hãy cân nhắc:
* Yêu cầu tăng hạn mức cho các tài nguyên cloud như:
    * Instance máy tính
    * CPU
    * Volume lưu trữ
    * Địa chỉ IP đang dùng
    * Tập quy tắc lọc gói tin
    * Số lượng load balancer
    * Subnet mạng
    * Log stream
* Giới hạn các thao tác mở rộng cluster để đưa node mới lên theo từng đợt, có khoảng nghỉ
  giữa các đợt, vì một số nhà cung cấp cloud giới hạn tốc độ tạo instance mới.

## Các thành phần control plane

Với một cluster lớn, bạn cần một control plane có đủ tài nguyên tính toán và các tài nguyên khác.

Thông thường bạn sẽ chạy một hoặc hai instance control plane trên mỗi vùng lỗi (failure zone),
mở rộng các instance đó theo chiều dọc trước, rồi mở rộng theo chiều ngang sau khi đạt
điểm mà mở rộng (theo chiều dọc) không còn mang lại hiệu quả tương xứng.

Bạn nên chạy ít nhất một instance trên mỗi vùng lỗi để có khả năng chịu lỗi. Các node của
Kubernetes không tự động điều hướng lưu lượng tới các endpoint của control plane nằm trong
cùng vùng lỗi; tuy nhiên, nhà cung cấp cloud của bạn có thể có cơ chế riêng để làm việc này.

Ví dụ, khi dùng load balancer được quản lý, bạn cấu hình load balancer để lưu lượng
xuất phát từ kubelet và các Pod trong vùng lỗi _A_ chỉ được chuyển tới
các host control plane cũng nằm trong vùng _A_. Nếu một host control plane hoặc
endpoint duy nhất trong vùng lỗi _A_ ngừng hoạt động, điều đó có nghĩa là toàn bộ lưu lượng control plane của
các node trong vùng _A_ giờ phải đi qua lại giữa các vùng. Chạy nhiều host control plane trong
mỗi vùng giúp giảm khả năng xảy ra kết quả đó.

### Lưu trữ etcd

Để cải thiện hiệu năng của cluster lớn, bạn có thể lưu các đối tượng Event trong một
instance etcd riêng biệt, chuyên dụng.

Khi tạo cluster, bạn có thể (dùng công cụ tùy chỉnh):

* khởi động và cấu hình thêm một instance etcd
* cấu hình {{< glossary_tooltip term_id="kube-apiserver" text="API server" >}} dùng nó để lưu các event

Xem [Vận hành các etcd cluster cho Kubernetes](/docs/tasks/administer-cluster/configure-upgrade-etcd/) và
[Thiết lập etcd cluster có tính sẵn sàng cao bằng kubeadm](/docs/setup/production-environment/tools/kubeadm/setup-ha-etcd-with-kubeadm/)
để biết chi tiết về cấu hình và quản lý etcd cho một cluster lớn.

## Tài nguyên của addon

[Giới hạn tài nguyên](/docs/concepts/configuration/manage-resources-containers/) của Kubernetes
giúp giảm thiểu tác động của rò rỉ bộ nhớ và các cách khác mà Pod và container có thể
ảnh hưởng đến các thành phần khác. Các giới hạn tài nguyên này áp dụng cho tài nguyên của
{{< glossary_tooltip text="addon" term_id="addons" >}} giống như áp dụng cho các workload ứng dụng.

Ví dụ, bạn có thể đặt giới hạn CPU và bộ nhớ cho một thành phần ghi log:

```yaml
  ...
  containers:
  - name: fluentd-cloud-logging
    image: fluent/fluentd-kubernetes-daemonset:v1
    resources:
      limits:
        cpu: 100m
        memory: 200Mi
```

Giới hạn mặc định của addon thường dựa trên dữ liệu thu thập được từ kinh nghiệm chạy
từng addon trên các Kubernetes cluster cỡ nhỏ hoặc vừa. Khi chạy trên cluster
lớn, addon thường dùng nhiều hơn giới hạn mặc định của chúng đối với một số tài nguyên.
Nếu một cluster lớn được triển khai mà không điều chỉnh các giá trị này, addon
có thể liên tục bị kill vì liên tục chạm giới hạn bộ nhớ.
Hoặc addon có thể chạy nhưng với hiệu năng kém do giới hạn về
lát thời gian CPU.

Để tránh gặp vấn đề về tài nguyên của addon trong cluster, khi tạo cluster có
nhiều node, hãy cân nhắc những điều sau:

* Một số addon mở rộng theo chiều dọc - chỉ có một bản sao của addon cho cả cluster
  hoặc phục vụ cả một vùng lỗi. Với các addon này, hãy tăng request và limit
  khi bạn mở rộng cluster.
* Nhiều addon mở rộng theo chiều ngang - bạn thêm năng lực bằng cách chạy thêm Pod - nhưng với
  một cluster rất lớn, bạn cũng có thể cần tăng nhẹ giới hạn CPU hoặc bộ nhớ.
  [Vertical Pod Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler#readme) có thể chạy ở chế độ _recommender_ để đưa ra
  các con số gợi ý cho request và limit.
* Một số addon chạy mỗi node một bản sao, được điều khiển bởi một {{< glossary_tooltip text="DaemonSet"
  term_id="daemonset" >}}: ví dụ, một bộ tổng hợp log cấp node. Tương tự
  trường hợp các addon mở rộng theo chiều ngang, bạn cũng có thể cần tăng nhẹ giới hạn
  CPU hoặc bộ nhớ.

## Ưu tiên các thành phần thiết yếu của cluster

Để đảm bảo các thành phần thiết yếu của cluster (như CoreDNS, metrics-server và các add-on quan trọng khác) được lập lịch trước các workload khác và không bị preempt bởi các Pod có mức ưu tiên thấp hơn, hãy chạy chúng với một [PriorityClass](/docs/concepts/scheduling-eviction/pod-priority-preemption/) của hệ thống, chẳng hạn `system-cluster-critical` hoặc `system-node-critical`.

## {{% heading "whatsnext" %}}

* `VerticalPodAutoscaler` là một custom resource mà bạn có thể triển khai vào cluster
để giúp quản lý request và limit tài nguyên cho các Pod.  
Tìm hiểu thêm về [Vertical Pod Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler#readme) 
và cách bạn có thể dùng nó để mở rộng các thành phần
của cluster, gồm cả các addon quan trọng của cluster.

* Đọc về [Node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)

* [addon resizer](https://github.com/kubernetes/autoscaler/tree/master/addon-resizer#readme)
giúp bạn tự động thay đổi kích thước các addon khi quy mô cluster thay đổi.
