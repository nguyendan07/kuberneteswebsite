---
title: API building block lập lịch và thư viện workloadbuilder
content_type: concept
description: >-
  Các primitive API lập lịch có thể tái sử dụng, được các workload controller trong cây mã nguồn
  và ngoài cây mã nguồn nhúng vào API của riêng chúng, cùng thư viện workloadbuilder dùng chung
  biên dịch chúng thành các đối tượng Workload, PodGroup và CompositePodGroup.
weight: 40
---

<!-- overview -->
{{< feature-state feature_gate_name="GenericWorkload" >}}

Workload-aware Scheduling định nghĩa một tập các *building block* API có thể tái sử dụng trong
{{< glossary_tooltip text="API group" term_id="api-group" >}} `scheduling.k8s.io`.
Tác giả controller nhúng các primitive này vào API của riêng họ để người dùng biểu đạt ý định lập lịch
(gang scheduling, topology, hành vi disruption) bằng một schema nhất quán trên toàn hệ sinh thái,
và thư viện `workloadbuilder` dùng chung biên dịch ý định đó thành các đối tượng
[Workload](/docs/concepts/workloads/workload-api/),
[PodGroup](/docs/concepts/workloads/podgroup-api/) và [CompositePodGroup](/docs/concepts/workloads/compositepodgroup-api/) mà scheduler sử dụng.

Bên dùng các building block này được tích hợp sẵn hiện nay là controller
[Job](/docs/concepts/workloads/controllers/job/), được kiểm soát bởi
[feature gate](/docs/reference/command-line-tools-reference/feature-gates/) `WorkloadWithJob`.

<!-- body -->

## Các building block có thể tái sử dụng

Các building block là những struct Go có kiểu chặt chẽ trong API group `scheduling.k8s.io/v1alpha3`.
Chúng dành cho *tác giả controller*: một controller nhúng các struct này vào kiểu API của riêng nó
dưới dạng các trường, và thư viện `workloadbuilder` biên dịch chúng. Tên kiểu
theo hai quy ước: các kiểu cấp lá có tiền tố `WorkloadPodGroup...` (ví dụ
`WorkloadPodGroupSchedulingPolicy`) còn các biến thể nhiều cấp có tiền tố `WorkloadCompositePodGroup...`.

Mỗi controller tự chọn tên trường và cấu trúc phù hợp với API của riêng nó, nên
các building block này không áp đặt hình dạng cấp cao nhất cố định. Dù không bắt buộc chặt chẽ,
nên tái sử dụng các tên trường và cấu trúc chuẩn, để người dùng đã cấu hình gang
scheduling trên tài nguyên của một controller nhận ra các tùy chọn tương tự ở controller khác.

Để dùng các building block, một controller thêm những building block mà nó muốn hỗ trợ làm trường trong
các kiểu của riêng nó. Ví dụ, API [Job](/docs/concepts/workloads/controllers/job/) gom
cả bốn building block vào một kiểu duy nhất, truy cập qua `spec.scheduling`:

```go
type JobSchedulingConfiguration struct {
    SchedulingPolicy      *schedulingv1alpha3.WorkloadPodGroupSchedulingPolicy
    SchedulingConstraints *schedulingv1alpha3.WorkloadPodGroupSchedulingConstraints
    DisruptionMode        *schedulingv1alpha3.WorkloadPodGroupDisruptionMode
    ResourceClaims        []schedulingv1alpha3.WorkloadPodGroupResourceClaim
}
```

Một controller khác có thể lồng cùng các building block này theo từng thành phần của một workload
nhiều phần, hoặc chỉ hỗ trợ một tập con.

### Chính sách lập lịch

Building block chính sách lập lịch mang các chính sách `basic` và `gang` giống như
`spec.schedulingPolicy` của PodGroup. Xem
[chính sách lập lịch PodGroup](/docs/concepts/workloads/workload-api/policies/)
để biết ý nghĩa của từng chính sách và cách scheduler áp dụng nó.

Một điểm khác là số lượng tối thiểu `gang` của building block là tùy chọn. Người dùng có thể để trống
`minCount`, khi đó controller cung cấp giá trị mặc định hợp lý với miền của riêng nó;
ví dụ controller Job dùng parallelism của Job.

### Ràng buộc lập lịch

Building block ràng buộc lập lịch mang các ràng buộc topology được mô tả trong
[Lập lịch workload nhận biết topology](/docs/concepts/workloads/workload-api/topology-aware-scheduling/):
một node label key đặt tên cho domain (chẳng hạn một rack hoặc một zone) mà mọi Pod trong nhóm
phải cùng thuộc về, với tối đa một ràng buộc topology cho mỗi nhóm. Controller nên đóng băng
trường này sau khi tạo, vì các ràng buộc là bất biến trong Workload đã biên dịch.

### Chế độ disruption

Building block chế độ disruption chọn việc các Pod của nhóm có thể bị disruption riêng lẻ
(`single`) hay chỉ theo cả đơn vị (`all`), tương ứng với các chế độ disruption `Pod` và `PodGroup`
được mô tả trong
[Disruption và độ ưu tiên của Pod group](/docs/concepts/workloads/workload-api/disruption-and-priority/).

Thư viện từ chối các tổ hợp không có ý nghĩa. Ví dụ, không cho phép chế độ disruption `all`
với các PodGroup dùng BasicSchedulingPolicy, vì đơn vị preemption không được lớn hơn
đơn vị lập lịch - một nhóm được lập lịch từng Pod một thì không có đơn vị cấp nhóm nào để preempt hay disrupt.

### Resource claim

Building block resource claim biểu đạt những
[claim cấp phát tài nguyên động](/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)
nào được chia sẻ bởi mọi Pod trong nhóm thay vì được cấp phát cho từng Pod. Mỗi mục đặt tên
claim trong nhóm và trỏ tới một
{{< glossary_tooltip text="ResourceClaim" term_id="resourceclaim" >}} có sẵn hoặc một
{{< glossary_tooltip text="ResourceClaimTemplate" term_id="resourceclaimtemplate" >}}
dùng để sinh ra claim. Một nhóm có thể khai báo tối đa bốn claim.

Các Pod dùng thiết bị được cấp phát cho nhóm bằng cách khai báo một claim khớp trong spec của chính chúng,
dùng cùng tên và tham chiếu tới cùng đối tượng.

### Các building block composite

Các controller nhiều cấp điều phối các controller khác (ví dụ JobSet
tạo các Job) quản lý một *nhóm của các nhóm*. Cho tầng đó, API cung cấp một tập
primitive tương tự với tiền tố `WorkloadCompositePodGroup...`
(ví dụ `WorkloadCompositePodGroupSchedulingPolicy`). Chúng có cùng hình dạng với
các building block cấp lá, ngoại trừ chính sách gang composite dùng `minGroupCount` (số lượng
tối thiểu các nhóm con phải có thể được lập lịch cùng nhau) thay cho `minCount` của cấp lá.
Việc tách biệt các kiểu cấp lá và composite cho phép mỗi cấp của phân cấp
phát triển độc lập.

### Ví dụ: tích hợp với Job

Controller Job là ví dụ tích hợp sẵn về việc dùng các building block này. Người dùng điền
`spec.scheduling` của Job, và controller biên dịch nó thành Workload và PodGroup. Xem
[Tích hợp với các Workload API](/docs/concepts/workloads/controllers/job/#integrate-with-workload-apis)
để có manifest Job đầy đủ, các giá trị mặc định áp dụng khi bỏ qua `spec.scheduling`, và
những trường bạn có thể thay đổi sau khi tạo.

## Thư viện workloadbuilder

`workloadbuilder` là thư viện Go dùng chung, biến ý định lập lịch của controller thành
Workload mà scheduler sử dụng cùng các đối tượng PodGroup/CompositePodGroup lúc chạy, để mỗi
controller không phải tự cài đặt lại việc đặt giá trị mặc định, xác thực và biên dịch template. Thư viện được thiết kế cho cả
các controller trong cây mã nguồn (như controller Job) lẫn ngoài cây mã nguồn (như
JobSet hay Kubeflow TrainJob), vốn vendor nó như mọi dependency Go khác. Thư viện được phát hành từ
`k8s.io/component-helpers/scheduling/schedulingv1/workloadbuilder`.

Thư viện dùng các building block `scheduling.k8s.io/v1alpha3` và biên dịch chúng thành các đối tượng
Workload và PodGroup `scheduling.k8s.io/v1beta1`, trong khi các đối tượng CompositePodGroup
vẫn là `scheduling.k8s.io/v1alpha3`.

### Cách controller sử dụng

Một controller mô tả workload của nó dưới dạng một cây các nút `WorkloadItem`, mỗi nút ứng với một
thành phần logic. Một nút không có con trở thành một `PodGroupTemplate` đơn lẻ, còn một nút có
con trở thành một `CompositePodGroupTemplate` bao quanh các con, đó là cách một
controller nhiều cấp biểu diễn một nhóm của các nhóm. Mỗi nút mang theo:

* một *default config*, các giá trị mặc định của chính controller cho mọi thứ người dùng để trống. Đây
  là nơi controller quyết định, chẳng hạn, rằng một Job chưa cấu hình vẫn giữ lập lịch `basic`.
* một *input*, ý định của người dùng lấy từ API của controller. Controller ghi lại từng
  building block cùng đường dẫn trường nơi nó nằm, để các lỗi xác thực trỏ đúng
  trường mà người dùng đã đặt.
* các *callback* tùy chọn, điều chỉnh cấu hình sau khi gộp. Đây là cách một controller
  cung cấp giá trị mặc định theo ngữ cảnh, chẳng hạn điền số lượng gang tối thiểu chưa đặt từ
  parallelism của Job.

Sau đó controller chuyển cây đó cho một `Builder` và thực hiện bốn lời gọi:

1. `NewBuilder` dựng builder từ cây, cùng với tên, namespace và
   owner reference cho đối tượng sẽ được tạo ra. Owner trở thành controller reference của Workload,
   dùng cho việc khám phá và garbage collection.
1. `Validate` phân giải cây và báo cáo mọi vấn đề dưới dạng danh sách lỗi trường, mà
   controller trả về từ bước xác thực API của riêng nó.
1. `BuildWorkload` biên dịch cây thành một Workload. Kết quả được cache, nên nhiều
   PodGroup có thể được tạo từ một kết quả biên dịch.
1. `NewPodGroup` tạo một PodGroup lúc chạy từ một trong các template đã biên dịch, chỉ rõ
   template mà nó cần được dựng từ đó.

```go
builder := workloadbuilder.NewBuilder(item, opts)
if errs := builder.Validate(ctx, workloadbuilder.ValidationInput{}); len(errs) > 0 {
    // reject the request
}
workload, err := builder.BuildWorkload()
podGroup, err := builder.NewPodGroup("trainer-pg", item.Name)
```

Để xem các phiên bản đầy đủ, chạy được của luồng này, bao gồm cách controller Job nối các phần lại với nhau,
hãy xem các ví dụ trong
[tài liệu tham khảo package](https://pkg.go.dev/k8s.io/component-helpers/scheduling/schedulingv1/workloadbuilder).

### Xác thực cấu hình lập lịch

`Validate` kiểm tra một cấu hình theo hai lớp:

* **Xác thực cấu trúc** của chính các building block: trường bắt buộc, khoảng giá trị,
  quy tắc chính xác một thành viên của union được đặt, và tính bất biến. Các kiểm tra này đến từ các quy tắc
  [declarative validation](/docs/reference/using-api/declarative-validation/) được sinh
  từ các kiểu API.
* **Kiểm tra chính sách của controller** mà declarative validation không thể biểu đạt: các allow-list
  được mô tả bên dưới, và các quy tắc liên trường, chẳng hạn từ chối chế độ disruption `all` kèm
  chính sách `basic`.

Việc xác thực cũng khác nhau giữa tạo và cập nhật một đối tượng. Khi cập nhật, thư viện
thực thi thêm các trường bị đóng băng sau khi tạo, nghĩa là controller
phải cung cấp cấu hình đã lưu trước đó cùng với cấu hình mới. Khi tạo thì
không có gì để so sánh, nên các kiểm tra đó không áp dụng.

#### Tắt declarative validation

Việc bạn có muốn lớp thứ nhất hay không phụ thuộc vào nơi controller của bạn chạy, và một tùy chọn
kiểm soát điều đó:

* **Controller ngoài cây mã nguồn** để declarative validation được bật, đây là mặc định.
  Không có gì khác áp dụng các quy tắc cấu trúc đó cho một custom resource, nên một lời gọi `Validate`
  duy nhất bao phủ cả hai lớp.
* **Controller trong cây mã nguồn** đặt `DisableDeclarativeValidation`, vì API server đã
  chạy declarative validation trên các building block được nhúng khi xác thực đối tượng cha.
  Bỏ qua lớp thứ nhất tránh việc kiểm tra cùng các trường hai lần, để `Validate` chỉ
  chạy các kiểm tra chính sách của controller.

#### Chọn tham gia các tùy chọn lập lịch

Vì các kiểu building block được chia sẻ giữa các controller, các bản phát hành tương lai có thể thêm
các tùy chọn lập lịch không phù hợp với mọi controller. Để các tùy chọn mới không
âm thầm lọt vào, `workloadbuilder` dùng mô hình allow-list: controller khai báo các
chính sách và chế độ disruption mà nó hỗ trợ, và `Validate` từ chối mọi thứ nằm ngoài tập đó,
báo lỗi tại đường dẫn trường của building block vi phạm.

Do đó các tùy chọn bị từ chối theo mặc định. Khi một chính sách mới được đưa vào, một controller
hiện có tiếp tục từ chối nó cho đến khi người bảo trì mở rộng allow-list, và với một
controller ngoài cây mã nguồn thì điều đó cũng có nghĩa là cập nhật bản vendor của thư viện.

```go
builder := workloadbuilder.NewBuilder(item, workloadbuilder.BuildOptions{
    Owner:                  owner,
    AllowedPolicies:        []workloadbuilder.SchedulingPolicyOption{workloadbuilder.BasicPolicy, workloadbuilder.GangPolicy},
    AllowedDisruptionModes: []workloadbuilder.DisruptionModeOption{workloadbuilder.SingleMode, workloadbuilder.AllMode},
})
allErrs := builder.Validate(ctx, workloadbuilder.ValidationInput{})
```

### Tạo PodGroup từ một Workload có sẵn

Khi Workload đã tồn tại, dù được biên dịch bởi controller cha hay tạo thủ công,
một controller con chỉ quản lý PodGroup lúc chạy sẽ dùng `NewBuilderFromExistingWorkload`
thay thế. Builder đó tạo các đối tượng PodGroup từ Workload được cung cấp bằng owner
reference của riêng nó. Nó không xác thực hay biên dịch gì cả, nên Workload có sẵn không bao giờ
bị biên dịch lại.

```go
builder := workloadbuilder.NewBuilderFromExistingWorkload(parentWorkload, workloadbuilder.BuildOptions{Owner: owner})
podGroup, err := builder.NewPodGroup("trainer-pg", "trainer-pgt-0")
```

## {{% heading "whatsnext" %}}

* Tìm hiểu về [chính sách lập lịch PodGroup](/docs/concepts/workloads/workload-api/policies/).
* Tìm hiểu về [Disruption và độ ưu tiên của Pod group](/docs/concepts/workloads/workload-api/disruption-and-priority/).
* Tìm hiểu về [Lập lịch workload nhận biết topology](/docs/concepts/workloads/workload-api/topology-aware-scheduling/).
* Xem tổng quan [Workload API](/docs/concepts/workloads/workload-api/).
* Xem cách controller Job [tích hợp với các Workload API](/docs/concepts/workloads/controllers/job/#integrate-with-workload-apis).
* Đọc [tài liệu tham khảo package `workloadbuilder`](https://pkg.go.dev/k8s.io/component-helpers/scheduling/schedulingv1/workloadbuilder).
