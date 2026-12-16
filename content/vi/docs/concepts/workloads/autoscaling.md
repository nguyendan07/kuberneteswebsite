---
title: Autoscaling các Workload
description: >-
  Với autoscaling, bạn có thể tự động cập nhật các workload của mình theo cách này hay cách khác. Điều này giúp cluster phản ứng linh hoạt và hiệu quả hơn trước các thay đổi về nhu cầu tài nguyên.
content_type: concept
weight: 50
---

<!-- overview -->

Trong Kubernetes, bạn có thể _scale_ một workload tùy theo nhu cầu tài nguyên hiện tại.
Điều này giúp cluster của bạn phản ứng linh hoạt và hiệu quả hơn trước các thay đổi về nhu cầu tài nguyên.

Khi scale một workload, bạn có thể tăng hoặc giảm số lượng bản sao do
workload quản lý, hoặc điều chỉnh tài nguyên dành cho các bản sao ngay tại chỗ (in-place).

Cách đầu tiên được gọi là _horizontal scaling_, còn cách thứ hai được gọi là
_vertical scaling_.

Có những cách scale workload thủ công và tự động, tùy theo trường hợp sử dụng của bạn.

<!-- body -->

## Scale workload thủ công

Kubernetes hỗ trợ _scale thủ công_ các workload. Bạn có thể horizontal scaling
bằng CLI `kubectl`.
Với vertical scaling, bạn cần _patch_ định nghĩa resource của workload.

Xem các ví dụ cho cả hai chiến lược bên dưới.

- **Horizontal scaling**: [Chạy nhiều instance của ứng dụng](/docs/tutorials/kubernetes-basics/scale/scale-intro/)
- **Vertical scaling**: [Thay đổi kích thước tài nguyên CPU và bộ nhớ gán cho container](/docs/tasks/configure-pod-container/resize-container-resources)

## Scale workload tự động

Kubernetes cũng hỗ trợ _scale tự động_ các workload, đây là trọng tâm của trang này.

Khái niệm _Autoscaling_ trong Kubernetes là khả năng tự động cập nhật một
đối tượng quản lý một tập hợp Pod (ví dụ một
{{< glossary_tooltip text="Deployment" term_id="deployment" >}}).

### Scale workload theo chiều ngang

Trong Kubernetes, bạn có thể tự động scale một workload theo chiều ngang bằng [HorizontalPodAutoscaler](/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) (HPA).

Nó được triển khai dưới dạng một API resource của Kubernetes và một {{< glossary_tooltip text="controller" term_id="controller" >}},
và định kỳ điều chỉnh số lượng {{< glossary_tooltip text="bản sao" term_id="replica" >}}
trong workload để khớp với mức sử dụng tài nguyên quan sát được, như CPU hoặc bộ nhớ.

Có một [bài hướng dẫn từng bước](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough) về cấu hình HorizontalPodAutoscaler cho một Deployment.

### Scale workload theo chiều dọc

{{< feature-state for_k8s_version="v1.25" state="stable" >}}

Bạn có thể tự động scale một workload theo chiều dọc bằng [VerticalPodAutoscaler](/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/) (VPA).
Không giống HPA, VPA không đi kèm Kubernetes theo mặc định mà là một add-on mà bạn hoặc quản trị viên cluster có thể cần triển khai trước khi dùng.

Sau khi cài đặt, nó cho phép bạn tạo các {{< glossary_tooltip text="CustomResourceDefinition" term_id="customresourcedefinition" >}}
(CRD) cho workload của mình, định nghĩa _cách thức_ và _thời điểm_ scale tài nguyên của các bản sao được quản lý.

{{< note title="Lưu ý" >}}
Bạn cần cài [Metrics Server](https://github.com/kubernetes-sigs/metrics-server)
vào cluster để VPA hoạt động.
{{< /note >}}

#### Vertical scaling Pod tại chỗ (in-place)

{{< feature-state feature_gate_name="InPlacePodVerticalScaling" >}}

Tính đến Kubernetes {{< skew currentVersion >}}, VPA chưa hỗ trợ thay đổi kích thước Pod tại chỗ,
nhưng việc tích hợp này đang được thực hiện.
Để thay đổi kích thước Pod tại chỗ theo cách thủ công, xem [Thay đổi tài nguyên của container tại chỗ](/docs/tasks/configure-pod-container/resize-container-resources/).

### Autoscaling dựa trên kích thước cluster

Với các workload cần được scale dựa trên kích thước của cluster (ví dụ
`cluster-dns` hoặc các thành phần hệ thống khác), bạn có thể dùng
[_Cluster Proportional Autoscaler_](https://github.com/kubernetes-sigs/cluster-proportional-autoscaler).
Giống VPA, nó không thuộc lõi Kubernetes mà được lưu trữ như một
dự án riêng trên GitHub.

Cluster Proportional Autoscaler theo dõi số lượng {{< glossary_tooltip text="node" term_id="node" >}} có thể lập lịch
và số core, rồi scale số lượng bản sao của workload đích tương ứng.

Nếu số lượng bản sao cần giữ nguyên, bạn có thể scale workload theo chiều dọc dựa trên kích thước cluster bằng
[_Cluster Proportional Vertical Autoscaler_](https://github.com/kubernetes-sigs/cluster-proportional-vertical-autoscaler).
Dự án này **hiện ở mức beta** và có thể tìm thấy trên GitHub.

Trong khi Cluster Proportional Autoscaler scale số lượng bản sao của một workload,
Cluster Proportional Vertical Autoscaler điều chỉnh yêu cầu tài nguyên (resource requests) của một workload
(ví dụ một Deployment hoặc DaemonSet) dựa trên số node và/hoặc số core trong cluster.

### Autoscaling theo sự kiện (event driven)

Bạn cũng có thể scale workload dựa trên sự kiện, ví dụ bằng
[_Kubernetes Event Driven Autoscaler_ (**KEDA**)](https://keda.sh/).

KEDA là một dự án đã tốt nghiệp (graduated) của CNCF, cho phép bạn scale workload dựa trên số lượng
sự kiện cần xử lý, ví dụ số thông điệp trong một hàng đợi. Có nhiều
adapter cho các nguồn sự kiện khác nhau để bạn lựa chọn.

### Autoscaling theo lịch

Một chiến lược khác để scale workload là **lên lịch** các thao tác scale, ví dụ để
giảm tiêu thụ tài nguyên trong giờ thấp điểm.

Tương tự autoscaling theo sự kiện, hành vi này có thể đạt được bằng KEDA kết hợp với
[`Cron` scaler](https://keda.sh/docs/latest/scalers/cron/) của nó.
`Cron` scaler cho phép bạn định nghĩa lịch (và múi giờ) để scale in hoặc scale out workload.

## Scale hạ tầng cluster

Nếu scale workload chưa đủ đáp ứng nhu cầu, bạn cũng có thể scale chính hạ tầng cluster.

Scale hạ tầng cluster thường có nghĩa là thêm hoặc bớt {{< glossary_tooltip text="node" term_id="node" >}}.
Đọc [Node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)
để biết thêm thông tin.

## {{% heading "whatsnext" %}}

- Tìm hiểu thêm về scale theo chiều ngang
  - [Scale một StatefulSet](/docs/tasks/run-application/scale-stateful-set/)
  - [Hướng dẫn HorizontalPodAutoscaler](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)
- [Thay đổi tài nguyên của container tại chỗ](/docs/tasks/configure-pod-container/resize-container-resources/)
- [Autoscale dịch vụ DNS trong cluster](/docs/tasks/administer-cluster/dns-horizontal-autoscaling/)
- Tìm hiểu về [Node autoscaling](/docs/concepts/cluster-administration/node-autoscaling/)
