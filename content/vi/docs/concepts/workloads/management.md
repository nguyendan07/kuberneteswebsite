---
title: Quản lý Workload
content_type: concept
weight: 40
---

<!-- overview -->

Quản lý workload trong Kubernetes bao gồm cách bạn tổ chức, triển khai, cập nhật,
scale và duy trì các ứng dụng của mình. Sau khi triển khai một ứng dụng và
công khai nó qua một Service, bạn cần các chiến lược để giữ nó chạy
ổn định: cập nhật lên phiên bản mới mà không làm gián đoạn người dùng, scale để
đáp ứng nhu cầu thay đổi, và phục hồi sau sự cố. Trang này giải thích
các khái niệm và chiến lược chính đằng sau những hoạt động này, đồng thời liên kết tới
các trang tác vụ có quy trình từng bước.

<!-- body -->

## Tổ chức cấu hình resource

Hầu hết ứng dụng cần nhiều resource Kubernetes phối hợp với nhau.
Một ứng dụng web điển hình có thể cần một Deployment, một Service, một ConfigMap,
một PersistentVolumeClaim và một Gateway (dùng add-on Gateway API). Tổ chức các resource này một cách hiệu quả giúp
ứng dụng của bạn dễ triển khai, cập nhật và khắc phục sự cố hơn.

Kubernetes hỗ trợ một số cách tiếp cận để tổ chức resource:

- **Gom vào một tệp**: kết hợp các resource liên quan trong một _manifest_ (YAML),
  phân tách bằng `---`. Bạn có thể định nghĩa các resource theo thứ tự bất kỳ.
- **Tổ chức theo thư mục**: gom tất cả manifest của một ứng dụng
  vào cùng một thư mục, sắp xếp theo microservice hoặc tầng ứng dụng.
- **Cấu hình theo URL**: triển khai trực tiếp từ các manifest được lưu trữ trong
  hệ thống quản lý mã nguồn.

Để biết chi tiết về các lệnh `kubectl` hỗ trợ những cách tiếp cận này, xem
[Công cụ dòng lệnh (kubectl)](/docs/reference/kubectl/).

### Công cụ bên ngoài

Một số công cụ mở rộng việc quản lý đối tượng Kubernetes vượt ra ngoài những gì `kubectl`
cung cấp sẵn.

#### Helm {#external-tool-helm}

{{% thirdparty-content single="true" %}}

[Helm](https://helm.sh/) là công cụ quản lý các gói resource Kubernetes
được cấu hình sẵn. Các gói này được gọi là _Helm chart_.

#### Kustomize {#external-tool-kustomize}

[Kustomize](https://kustomize.io/) duyệt qua một manifest Kubernetes để thêm,
xóa hoặc cập nhật các tùy chọn cấu hình. Nó có sẵn cả dưới dạng binary độc lập
và dưới dạng
[tính năng gốc](/docs/tasks/manage-kubernetes-objects/kustomization/) của
`kubectl`.

## Chiến lược cập nhật

Khi bạn phát hành một phiên bản mới của ứng dụng, cách Kubernetes chuyển
từ phiên bản cũ sang phiên bản mới quyết định người dùng có gặp
downtime hay không và mức rủi ro của bản cập nhật. Kubernetes hỗ trợ nhiều
chiến lược cập nhật, mỗi chiến lược phù hợp với các tình huống khác nhau.

### Rolling update

Rolling update thay thế dần các Pod cũ bằng Pod mới. Tại mọi thời điểm
trong quá trình cập nhật, một hỗn hợp Pod cũ và mới phục vụ lưu lượng, nhờ đó
ứng dụng luôn sẵn sàng suốt quá trình. Đây là chiến lược mặc định cho
Deployment.

Hai tham số kiểm soát tốc độ của một rolling update:

- **`maxUnavailable`**: số Pod tối đa có thể không khả dụng
  trong quá trình cập nhật (mặc định: 25%).
- **`maxSurge`**: số Pod bổ sung tối đa có thể tồn tại vượt quá số lượng
  mong muốn trong quá trình cập nhật (mặc định: 25%).

Rolling update cũng hỗ trợ tạm dừng và tiếp tục, cho phép bạn
kiểm tra một bản cập nhật dở dang hoặc gộp nhiều thay đổi vào một rollout duy nhất.
Nếu phiên bản mới gây ra vấn đề, bạn có thể rollback về một
revision trước đó.

Để xem hướng dẫn từng bước, xem
[Cập nhật Deployment không gây downtime](/docs/tasks/run-application/update-deployment-rolling/).
Để biết chi tiết cấu hình, xem trang khái niệm
[Deployment](/docs/concepts/workloads/controllers/deployment/#strategy).

### Recreate

Chiến lược Recreate dừng tất cả Pod hiện có trước khi tạo Pod mới.
Điều này gây ra một khoảng downtime ngắn nhưng đảm bảo tại một thời điểm chỉ có một phiên bản của
ứng dụng chạy.

Hãy dùng chiến lược Recreate khi:

- Ứng dụng của bạn không thể chạy đồng thời hai phiên bản
  (ví dụ do schema cơ sở dữ liệu không tương thích).
- Bạn cần chuyển đổi dứt khoát, không có khoảng chồng lấn giữa Pod cũ và mới.

Để biết chi tiết, xem tài liệu
[chiến lược của Deployment](/docs/concepts/workloads/controllers/deployment/#strategy).

Bạn cũng có thể áp dụng chiến lược Recreate cho một StatefulSet. Vì các workload này
(hoặc các thành phần của workload) rất thường quản lý một số trạng thái bền vững, bạn cần
tự bổ sung cơ chế để đảm bảo ứng dụng vẫn bền vững ngay cả khi
bạn thay thế toàn bộ Pod.

### Triển khai canary {#canary-deployments}

Triển khai canary chạy một phiên bản mới của ứng dụng song song với phiên bản
ổn định hiện có, chỉ định tuyến một phần nhỏ lưu lượng tới phiên bản
mới. Điều này cho phép bạn theo dõi phiên bản mới trong điều kiện production thực tế
trước khi cam kết rollout toàn bộ.

Mẫu canary trong Kubernetes dùng label để phân biệt giữa Pod ổn định
và Pod canary. Cả hai Deployment dùng chung một label (ví dụ,
`app: my-app`) để một Service duy nhất có thể định tuyến lưu lượng tới cả hai tập
Pod. Một label `track` (`stable` hoặc `canary`) phân biệt hai
bản phát hành. Bằng cách điều chỉnh số bản sao, bạn kiểm soát tỉ lệ lưu lượng
giữa Pod ổn định và Pod canary.

Để xem hướng dẫn thực hành, xem
[Triển khai một bản phát hành bằng Canary Deployment](/docs/tutorials/stateless-application/canary-deployment/).

Nếu bạn muốn dùng canary với StatefulSet, thường bạn sẽ cần tự thêm
cơ chế để làm việc đó. Một chi tiết liên quan là StatefulSet không
bắt buộc phải có ordinal (số thứ tự Pod) bắt đầu từ 0.
Ví dụ, bạn có một StatefulSet chính với ordinal bắt đầu từ 0 và 7 bản sao (Pod số 0 đến Pod số 6), và một StatefulSet canary với ordinal bắt đầu từ 7 (Pod số 7). Bằng cách quản lý lượng lưu lượng hoặc công việc mà Pod canary đảm nhận,
bạn có thể dần dần tăng độ tin cậy rằng mã hoặc cấu hình mới
là đúng.

Phát triển đầy đủ mẫu này cho một ứng dụng stateful nằm ngoài phạm vi của Kubernetes lõi.

### So sánh các chiến lược cập nhật

| Chiến lược | Downtime | Mức rủi ro | Phù hợp nhất cho |
|----------|----------|------------|----------|
| Rolling update | Không | Thấp — rollout dần dần | Hầu hết workload |
| Recreate | Có | Thấp — chuyển đổi dứt khoát | Các phiên bản không tương thích |
| Canary | Không | Thấp nhất — một tỉ lệ nhỏ lưu lượng | Các thay đổi rủi ro cao cần xác thực trên production |

## Scale workload

Scale điều chỉnh số lượng bản sao Pod chạy ứng dụng của bạn để khớp với
nhu cầu. Kubernetes hỗ trợ hai cách tiếp cận:

- **Scale thủ công**: bạn đặt trực tiếp số lượng bản sao. Cách này phù hợp với
  các thay đổi dung lượng có thể dự đoán, theo lịch hoặc chỉ một lần, khi bạn biết trước
  số bản sao cần thiết.
- **Scale tự động**: một HorizontalPodAutoscaler (HPA) theo dõi các chỉ số
  như mức sử dụng CPU, mức sử dụng bộ nhớ hoặc các chỉ số tùy chỉnh, và tự động điều chỉnh
  số bản sao. Cách này phù hợp với các workload có nhu cầu biến động hoặc
  khó dự đoán.

{{< caution title="Thận trọng" >}}
Nếu một HorizontalPodAutoscaler quản lý một Deployment hoặc StatefulSet, đừng đặt
trường `replicas`
thủ công. HPA liên tục điều hòa (reconcile) số bản sao và ghi đè
mọi thay đổi thủ công.
{{< /caution >}}

Để xem hướng dẫn từng bước về scale thủ công, xem
[Scale một Deployment thủ công](/docs/tasks/run-application/scale-deployment/).
Với scale tự động, xem
[hướng dẫn HorizontalPodAutoscaler](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/).

## Cập nhật resource tại chỗ

Sau khi triển khai resource, bạn thường cần thay đổi mà không thay thế
toàn bộ đối tượng. Kubernetes cung cấp một số cách tiếp cận cho việc cập nhật
tại chỗ, mỗi cách phù hợp với một quy trình làm việc khác nhau:

- **Quản lý khai báo** (`kubectl apply`): so sánh tệp cấu hình của bạn
  với trạng thái đang chạy và chỉ áp dụng các khác biệt. Cách này
  phù hợp khi bạn quản lý cấu hình dưới dạng mã trong hệ thống quản lý mã nguồn. Để biết
  chi tiết, xem
  [server-side apply](/docs/reference/using-api/server-side-apply/).
- **Chỉnh sửa tương tác** (`kubectl edit`): mở resource đang chạy trong một trình
  soạn thảo văn bản, cho phép bạn thay đổi trực tiếp. Hữu ích cho các
  điều chỉnh một lần hoặc để khám phá.
- **Thao tác patch** (`kubectl patch`): cập nhật các trường cụ thể bằng JSON
  patch, JSON merge patch hoặc strategic merge patch. Phù hợp nhất cho các thay đổi bằng script hoặc
  tự động. Để biết chi tiết, xem
  [Cập nhật đối tượng API tại chỗ bằng kubectl patch](/docs/tasks/manage-kubernetes-objects/update-api-object-kubectl-patch/).

## Cập nhật gây gián đoạn

Một số trường của resource là bất biến sau khi tạo (ví dụ, tên
container của Pod hoặc `clusterIP` của Service). Khi cần thay đổi một
trường bất biến, bạn phải xóa và tạo lại resource. Lệnh
`kubectl replace --force` thực hiện thao tác này trong một bước.

{{< caution title="Thận trọng" >}}
Cập nhật gây gián đoạn gây ra downtime vì Kubernetes xóa
resource hiện có trước khi tạo bản thay thế. Chỉ dùng cách này khi
không thể cập nhật tại chỗ.
{{< /caution >}}

## Lưu ý dành cho quản trị viên cluster

Là quản trị viên cluster, bạn có thể đặt các rào chắn ảnh hưởng đến cách
các nhóm phát triển ứng dụng quản lý workload của họ:

- [**ResourceQuota**](/docs/concepts/policy/resource-quotas/): giới hạn
  tổng tài nguyên tính toán mà một namespace có thể sử dụng, ngăn một nhóm
  nào đó dùng quá dung lượng của cluster.
- [**PodDisruptionBudget**](/docs/concepts/workloads/pods/disruptions/):
  đảm bảo một số lượng Pod tối thiểu luôn khả dụng trong các
  disruption tự nguyện như bảo trì node hoặc rollout Deployment. Xem thêm
  [Chỉ định một PodDisruptionBudget](/docs/tasks/run-application/configure-pdb/).
- [**Topology spread constraint**](/docs/concepts/scheduling-eviction/topology-spread-constraints/):
  khuyến khích hoặc bắt buộc Pod phân tán qua các miền lỗi (zone, node)
  để có tính khả dụng cao hơn.
- [**Taint và toleration**](/docs/concepts/scheduling-eviction/taint-and-toleration/):
  kiểm soát Pod nào có thể được lập lịch lên các node cụ thể, hữu ích để dành riêng
  phần cứng hoặc cô lập workload.

## {{% heading "whatsnext" %}}

- [Scale một Deployment thủ công](/docs/tasks/run-application/scale-deployment/)
- [Cập nhật Deployment không gây downtime](/docs/tasks/run-application/update-deployment-rolling/)
- [Triển khai một bản phát hành bằng Canary Deployment](/docs/tutorials/stateless-application/canary-deployment/)
- [Horizontal Pod Autoscaling](/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)
- [Deployment](/docs/concepts/workloads/controllers/deployment/)
- [Xem xét và gỡ lỗi ứng dụng](/docs/tasks/debug/debug-application/debug-running-pod/)
