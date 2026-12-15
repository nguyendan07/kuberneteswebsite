---
title: Mở rộng Kubernetes
weight: 999 # this section should come last
description: Các cách khác nhau để thay đổi hành vi của cluster Kubernetes của bạn.
feature:
  title: Được thiết kế để mở rộng
  description: >
    Thêm tính năng vào cluster Kubernetes của bạn mà không cần thay đổi mã nguồn upstream.
content_type: concept
no_list: true
---

<!-- overview -->

Kubernetes có khả năng cấu hình và mở rộng rất cao. Nhờ vậy, hiếm khi bạn cần fork hoặc
gửi bản vá cho mã nguồn của dự án Kubernetes.

Tài liệu này mô tả các lựa chọn để tùy biến một cluster Kubernetes. Tài liệu hướng tới
{{< glossary_tooltip text="người vận hành cluster" term_id="cluster-operator" >}} muốn hiểu
cách điều chỉnh cluster Kubernetes cho phù hợp với nhu cầu của môi trường làm việc. Các nhà phát triển
có ý định trở thành {{< glossary_tooltip text="nhà phát triển nền tảng" term_id="platform-developer" >}} hoặc
{{< glossary_tooltip text="người đóng góp" term_id="contributor" >}} cho dự án Kubernetes cũng sẽ
thấy tài liệu này hữu ích như phần giới thiệu về các điểm mở rộng và mẫu thiết kế hiện có, cùng
những đánh đổi và hạn chế của chúng.

Các cách tùy biến có thể chia thành hai nhóm lớn: [cấu hình](#configuration), chỉ liên quan đến việc
thay đổi đối số dòng lệnh, tệp cấu hình cục bộ hoặc tài nguyên API; và [phần mở rộng](#extensions),
liên quan đến việc chạy thêm chương trình, thêm dịch vụ mạng, hoặc cả hai.
Tài liệu này chủ yếu nói về _phần mở rộng_.

<!-- body -->

## Cấu hình {#configuration}

*Tệp cấu hình* và *đối số dòng lệnh* được mô tả trong phần [Tham khảo](/docs/reference/) của tài liệu
trực tuyến, với một trang cho mỗi tệp thực thi:

* [`kube-apiserver`](/docs/reference/command-line-tools-reference/kube-apiserver/)
* [`kube-controller-manager`](/docs/reference/command-line-tools-reference/kube-controller-manager/)
* [`kube-scheduler`](/docs/reference/command-line-tools-reference/kube-scheduler/)
* [`kubelet`](/docs/reference/command-line-tools-reference/kubelet/)
* [`kube-proxy`](/docs/reference/command-line-tools-reference/kube-proxy/)

Đối số dòng lệnh và tệp cấu hình có thể không thay đổi được trong một dịch vụ Kubernetes được lưu trữ (hosted) hoặc
một bản phân phối có cài đặt được quản lý. Khi thay đổi được, thường chỉ người vận hành cluster mới
làm được. Ngoài ra, chúng có thể thay đổi trong các phiên bản Kubernetes tương lai, và
việc đặt chúng có thể yêu cầu khởi động lại các tiến trình. Vì những lý do đó, chỉ nên dùng chúng khi
không còn lựa chọn nào khác.

Các *policy API* có sẵn, như [ResourceQuota](/docs/concepts/policy/resource-quotas/),
[NetworkPolicy](/docs/concepts/services-networking/network-policies/) và kiểm soát truy cập dựa trên vai trò
([RBAC](/docs/reference/access-authn-authz/rbac/)), là các API Kubernetes tích hợp sẵn cung cấp các thiết lập chính sách được cấu hình theo cách khai báo.
Các API thường dùng được ngay cả với dịch vụ Kubernetes được lưu trữ và các bản cài đặt Kubernetes được quản lý.
Các policy API có sẵn tuân theo cùng quy ước với các tài nguyên Kubernetes khác như Pod.
Khi bạn dùng một policy API ở mức [stable](/docs/reference/using-api/#api-versioning), bạn được hưởng
[chính sách hỗ trợ đã được định nghĩa](/docs/reference/using-api/deprecation-policy/) như các API Kubernetes khác.
Vì những lý do này, nên ưu tiên policy API hơn *tệp cấu hình* và *đối số dòng lệnh* khi phù hợp.

## Phần mở rộng {#extensions}

Phần mở rộng là các thành phần phần mềm mở rộng và tích hợp sâu với Kubernetes.
Chúng điều chỉnh Kubernetes để hỗ trợ các kiểu mới và các loại phần cứng mới.

Nhiều quản trị viên cluster dùng một phiên bản Kubernetes được lưu trữ hoặc từ một bản phân phối.
Các cluster này đã được cài sẵn các phần mở rộng. Do đó, hầu hết người dùng Kubernetes
sẽ không cần cài đặt phần mở rộng, và càng ít người cần tự viết phần mở rộng mới.

### Các mẫu mở rộng

Kubernetes được thiết kế để tự động hóa bằng cách viết các chương trình client. Bất kỳ
chương trình nào đọc và/hoặc ghi vào Kubernetes API đều có thể cung cấp tự động hóa hữu ích.
*Tự động hóa* có thể chạy trên cluster hoặc bên ngoài cluster. Bằng cách làm theo
hướng dẫn trong tài liệu này, bạn có thể viết các chương trình tự động hóa có tính sẵn sàng cao và bền vững.
Tự động hóa nhìn chung hoạt động với mọi cluster Kubernetes, kể cả các cluster
được lưu trữ và các bản cài đặt được quản lý.

Có một mẫu thiết kế cụ thể để viết các chương trình client hoạt động tốt với
Kubernetes, gọi là mẫu {{< glossary_tooltip term_id="controller" text="controller" >}}.
Controller thường đọc `.spec` của một đối tượng, có thể thực hiện một số việc, rồi
cập nhật `.status` của đối tượng đó.

Controller là một client của Kubernetes API. Khi Kubernetes là client và gọi
ra một dịch vụ từ xa, Kubernetes gọi đó là *webhook*. Dịch vụ từ xa được gọi là
*webhook backend*. Cũng như các controller tùy chỉnh, webhook làm tăng thêm một điểm có thể gây lỗi.

{{< note >}}
Bên ngoài Kubernetes, thuật ngữ “webhook” thường chỉ một cơ chế thông báo bất đồng bộ,
trong đó lệnh gọi webhook đóng vai trò là thông báo một chiều tới một hệ thống hoặc
thành phần khác. Trong hệ sinh thái Kubernetes, ngay cả các lệnh gọi HTTP đồng bộ cũng thường được
gọi là “webhook”.
{{< /note >}}

Trong mô hình webhook, Kubernetes gửi một yêu cầu mạng tới một dịch vụ từ xa.
Với mô hình thay thế là *binary Plugin*, Kubernetes thực thi một tệp nhị phân (chương trình).
Binary plugin được kubelet sử dụng (ví dụ, [plugin lưu trữ CSI](https://kubernetes-csi.github.io/docs/)
và [plugin mạng CNI](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)),
cũng như kubectl (xem [Mở rộng kubectl bằng plugin](/docs/tasks/extend-kubectl/kubectl-plugins/)).

### Các điểm mở rộng

Sơ đồ này cho thấy các điểm mở rộng trong một cluster Kubernetes và các
client truy cập vào cluster đó.

<!-- image source: https://docs.google.com/drawings/d/1k2YdJgNTtNfW7_A8moIIkij-DmVgEhNrn3y2OODwqQQ/view -->

{{< figure src="/docs/concepts/extend-kubernetes/extension-points.png"
    alt="Biểu diễn minh họa bảy điểm mở rộng được đánh số của Kubernetes"
    class="diagram-large" caption="Các điểm mở rộng của Kubernetes" >}}

#### Chú giải cho sơ đồ

1. Người dùng thường tương tác với Kubernetes API bằng `kubectl`. [Plugin](#client-extensions)
   tùy biến hành vi của client. Có các phần mở rộng chung áp dụng được cho nhiều client khác nhau,
   cũng như các cách riêng để mở rộng `kubectl`.

1. API server xử lý mọi yêu cầu. Một số loại điểm mở rộng trong API server cho phép
   xác thực yêu cầu, hoặc chặn yêu cầu dựa trên nội dung, chỉnh sửa nội dung và xử lý
   việc xóa. Các điểm này được mô tả trong phần [Phần mở rộng truy cập API](#api-access-extensions).

1. API server phục vụ nhiều loại *tài nguyên*. *Các loại tài nguyên có sẵn*, như
   `pods`, do dự án Kubernetes định nghĩa và không thể thay đổi.
   Hãy đọc [Phần mở rộng API](#api-extensions) để tìm hiểu về cách mở rộng Kubernetes API.

1. Scheduler của Kubernetes [quyết định](/docs/concepts/scheduling-eviction/assign-pod-node/)
   đặt các pod lên những node nào. Có một số cách để mở rộng việc lập lịch, được
   mô tả trong phần [Phần mở rộng lập lịch](#scheduling-extensions).

1. Phần lớn hành vi của Kubernetes được hiện thực bằng các chương trình gọi là
   {{< glossary_tooltip term_id="controller" text="controller" >}}, là
   các client của API server. Controller thường được dùng cùng với custom resource.
   Hãy đọc [Kết hợp API mới với tự động hóa](#combining-new-apis-with-automation) và
   [Thay đổi các tài nguyên có sẵn](#changing-built-in-resources) để tìm hiểu thêm.

1. Kubelet chạy trên các máy chủ (node), và giúp các pod trông như những máy chủ ảo có IP riêng trên
   mạng của cluster. [Plugin mạng](#network-plugins) cho phép có các cách hiện thực khác nhau
   cho mạng của pod.

1. Bạn có thể dùng [Device Plugin](#device-plugins) để tích hợp phần cứng tùy chỉnh hoặc các tiện ích
   cục bộ đặc biệt khác của node, và cung cấp chúng cho các Pod chạy trong cluster của bạn. Kubelet
   hỗ trợ sẵn việc làm việc với device plugin.

   Kubelet cũng gắn (mount) và gỡ (unmount)
   {{< glossary_tooltip text="volume" term_id="volume" >}} cho các pod và container của chúng.
   Bạn có thể dùng [Plugin lưu trữ](#storage-plugins) để thêm hỗ trợ cho các loại
   lưu trữ mới và các kiểu volume khác.


#### Lưu đồ chọn điểm mở rộng {#extension-flowchart}

Nếu bạn chưa chắc nên bắt đầu từ đâu, lưu đồ này có thể giúp ích. Lưu ý rằng một số giải pháp có thể liên quan đến
nhiều loại phần mở rộng.

<!-- image source for flowchart: https://docs.google.com/drawings/d/1sdviU6lDz4BpnzJNHfNpQrqI9F19QZ07KnhnxVrp2yg/edit -->

{{< figure src="/docs/concepts/extend-kubernetes/flowchart.svg"
    alt="Lưu đồ gồm các câu hỏi về trường hợp sử dụng và hướng dẫn cho người triển khai. Vòng tròn xanh lá biểu thị có; vòng tròn đỏ biểu thị không."
    class="diagram-large" caption="Lưu đồ hướng dẫn chọn cách mở rộng" >}}

---

## Phần mở rộng phía client {#client-extensions}

Plugin cho kubectl là các tệp nhị phân riêng biệt, thêm hoặc thay thế hành vi của các lệnh con cụ thể.
Công cụ `kubectl` cũng có thể tích hợp với [credential plugin](/docs/reference/access-authn-authz/authentication/#client-go-credential-plugins)
Các phần mở rộng này chỉ ảnh hưởng đến môi trường cục bộ của từng người dùng, nên không thể áp đặt các chính sách trên toàn site.

Nếu bạn muốn mở rộng công cụ `kubectl`, hãy đọc [Mở rộng kubectl bằng plugin](/docs/tasks/extend-kubectl/kubectl-plugins/).

## Phần mở rộng API {#api-extensions}

### Custom resource definition

Hãy cân nhắc thêm một _Custom Resource_ vào Kubernetes nếu bạn muốn định nghĩa các controller mới, đối tượng cấu hình
ứng dụng hoặc các API khai báo khác, và quản lý chúng bằng các công cụ của Kubernetes, chẳng hạn
như `kubectl`.

Để biết thêm về Custom Resource, xem hướng dẫn khái niệm
[Custom Resources](/docs/concepts/extend-kubernetes/api-extension/custom-resources/).

### Lớp API aggregation

Bạn có thể dùng [API Aggregation Layer](/docs/concepts/extend-kubernetes/api-extension/apiserver-aggregation/) của Kubernetes
để tích hợp Kubernetes API với các dịch vụ bổ sung, chẳng hạn như
[Metrics API](/docs/concepts/cluster-administration/observability/#metrics-api).

### Kết hợp API mới với tự động hóa {#combining-new-apis-with-automation}

Sự kết hợp giữa một API custom resource và một vòng lặp điều khiển được gọi là mẫu
{{< glossary_tooltip term_id="controller" text="controller" >}}. Nếu controller của bạn thay thế
người vận hành triển khai hạ tầng dựa trên một trạng thái mong muốn, thì controller đó
cũng có thể đang tuân theo {{< glossary_tooltip text="mẫu operator" term_id="operator-pattern" >}}.
Mẫu Operator được dùng để quản lý các ứng dụng cụ thể; thường là các ứng dụng
duy trì trạng thái và đòi hỏi sự cẩn trọng trong cách quản lý.

Bạn cũng có thể tạo các API tùy chỉnh và vòng lặp điều khiển của riêng mình để quản lý các tài nguyên khác, chẳng hạn như lưu trữ,
hoặc để định nghĩa các chính sách (chẳng hạn như một hạn chế kiểm soát truy cập).

### Thay đổi các tài nguyên có sẵn {#changing-built-in-resources}

Khi bạn mở rộng Kubernetes API bằng cách thêm custom resource, các tài nguyên được thêm luôn
thuộc về một API Group mới. Bạn không thể thay thế hoặc thay đổi các API group hiện có.
Việc thêm một API không trực tiếp cho phép bạn tác động đến hành vi của các API hiện có (như Pod), trong khi
_phần mở rộng truy cập API_ thì làm được.

## Phần mở rộng truy cập API {#api-access-extensions}

Khi một yêu cầu đến Kubernetes API Server, trước tiên nó được _xác thực_ (authenticate), sau đó được _phân quyền_ (authorize),
rồi chịu nhiều loại _admission control_ (thực tế một số yêu cầu không được
xác thực và được xử lý đặc biệt). Xem
[Kiểm soát truy cập vào Kubernetes API](/docs/concepts/security/controlling-access/)
để biết thêm về luồng này.

Mỗi bước trong luồng xác thực / phân quyền của Kubernetes đều có các điểm mở rộng.

### Xác thực

[Xác thực](/docs/reference/access-authn-authz/authentication/) ánh xạ các header hoặc chứng chỉ
trong mọi yêu cầu thành tên người dùng của client gửi yêu cầu.

Kubernetes hỗ trợ sẵn một số phương thức xác thực. Kubernetes cũng có thể đứng sau một
proxy xác thực, và có thể gửi token từ header `Authorization:` tới một dịch vụ từ xa để
kiểm tra (một [authentication webhook](/docs/reference/access-authn-authz/authentication/#webhook-token-authentication))
nếu các phương thức đó không đáp ứng nhu cầu của bạn.

### Phân quyền

[Phân quyền](/docs/reference/access-authn-authz/authorization/) xác định liệu những
người dùng cụ thể có thể đọc, ghi và thực hiện các thao tác khác trên tài nguyên API hay không. Nó hoạt động ở mức của toàn bộ
tài nguyên -- không phân biệt dựa trên các trường tùy ý của đối tượng.

Nếu các tùy chọn phân quyền có sẵn không đáp ứng nhu cầu của bạn, một
[authorization webhook](/docs/reference/access-authn-authz/webhook/)
cho phép gọi ra mã tùy chỉnh để đưa ra quyết định phân quyền.

### Dynamic admission control

Sau khi một yêu cầu được phân quyền, nếu đó là thao tác ghi, nó cũng đi qua các bước
[Admission Control](/docs/reference/access-authn-authz/admission-controllers/).
Ngoài các bước có sẵn, còn có một số phần mở rộng:

* [Image Policy webhook](/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook)
  giới hạn những image nào được phép chạy trong container.
* Để đưa ra các quyết định admission control tùy ý, có thể dùng một
  [Admission webhook](/docs/reference/access-authn-authz/extensible-admission-controllers/#admission-webhooks)
  tổng quát. Admission webhook có thể từ chối việc tạo hoặc cập nhật.
  Một số admission webhook sửa đổi dữ liệu của yêu cầu đầu vào trước khi Kubernetes xử lý tiếp.

## Phần mở rộng hạ tầng

### Device plugin {#device-plugins}

_Device plugin_ cho phép một node phát hiện các tài nguyên Node mới (ngoài
các tài nguyên có sẵn như cpu và memory) thông qua
[Device Plugin](/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/).

### Plugin lưu trữ {#storage-plugins}

Các plugin {{< glossary_tooltip text="Container Storage Interface" term_id="csi" >}} (CSI) cung cấp
cách mở rộng Kubernetes để hỗ trợ các loại volume mới. Volume có thể được hỗ trợ bởi
lưu trữ ngoài bền vững, hoặc cung cấp lưu trữ tạm thời, hoặc có thể cung cấp giao diện chỉ đọc
tới thông tin theo mô hình hệ thống tệp.

Kubernetes cũng hỗ trợ các plugin [FlexVolume](/docs/concepts/storage/volumes/#flexvolume),
đã bị deprecated từ Kubernetes v1.23 (thay bằng CSI).

Plugin FlexVolume cho phép người dùng gắn các loại volume mà Kubernetes không hỗ trợ sẵn. Khi
bạn chạy một Pod dùng lưu trữ FlexVolume, kubelet gọi một binary plugin để gắn volume.
Đề xuất thiết kế [FlexVolume](https://git.k8s.io/design-proposals-archive/storage/flexvolume-deployment.md)
đã được lưu trữ có thêm chi tiết về cách tiếp cận này.

[Câu hỏi thường gặp về Kubernetes Volume Plugin dành cho nhà cung cấp lưu trữ](https://github.com/kubernetes/community/blob/main/sig-storage/volume-plugin-faq.md#kubernetes-volume-plugin-faq-for-storage-vendors)
có thông tin chung về các plugin lưu trữ.

### Plugin mạng {#network-plugins}

Cluster Kubernetes của bạn cần một _plugin mạng_ để có mạng Pod hoạt động được
và hỗ trợ các khía cạnh khác của mô hình mạng Kubernetes.

[Plugin mạng](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
cho phép Kubernetes làm việc với các cấu trúc liên kết và công nghệ mạng khác nhau.

### Plugin cung cấp thông tin xác thực image cho kubelet

{{< feature-state for_k8s_version="v1.26" state="stable" >}}
Kubelet image credential provider là các plugin cho kubelet để lấy động thông tin xác thực của image registry.
Thông tin xác thực sau đó được dùng khi kéo image từ các container image registry
khớp với cấu hình.

Các plugin có thể giao tiếp với dịch vụ bên ngoài hoặc dùng tệp cục bộ để lấy thông tin xác thực. Nhờ vậy,
kubelet không cần có thông tin xác thực tĩnh cho từng registry, và có thể hỗ trợ nhiều
phương thức và giao thức xác thực khác nhau.

Để biết chi tiết cấu hình plugin, xem
[Cấu hình kubelet image credential provider](/docs/tasks/administer-cluster/kubelet-credential-provider/).

## Phần mở rộng lập lịch {#scheduling-extensions}

Scheduler là một loại controller đặc biệt theo dõi các pod và gán
pod cho các node. Scheduler mặc định có thể được thay thế hoàn toàn, trong khi
vẫn tiếp tục dùng các thành phần Kubernetes khác, hoặc có thể chạy
[nhiều scheduler](/docs/tasks/extend-kubernetes/configure-multiple-schedulers/)
cùng lúc.

Đây là một công việc đáng kể, và hầu như mọi người dùng Kubernetes đều thấy
họ không cần sửa đổi scheduler.

Bạn có thể kiểm soát những [plugin lập lịch](/docs/reference/scheduling/config/#scheduling-plugins)
nào đang hoạt động, hoặc gắn các tập plugin với các [scheduler profile](/docs/reference/scheduling/config/#multiple-profiles) có tên khác nhau.
Bạn cũng có thể viết plugin riêng tích hợp với một hoặc nhiều
[điểm mở rộng](/docs/concepts/scheduling-eviction/scheduling-framework/#extension-points) của kube-scheduler.

Cuối cùng, thành phần `kube-scheduler` có sẵn hỗ trợ một
[webhook](https://git.k8s.io/design-proposals-archive/scheduling/scheduler_extender.md)
cho phép một HTTP backend từ xa (phần mở rộng scheduler) lọc và / hoặc ưu tiên
các node mà kube-scheduler chọn cho một pod.

{{< note >}}
Bạn chỉ có thể tác động đến việc lọc node
và ưu tiên node bằng webhook scheduler extender; các điểm mở rộng khác
không khả dụng thông qua tích hợp webhook.
{{< /note >}}

## {{% heading "whatsnext" %}}

* Tìm hiểu thêm về các phần mở rộng hạ tầng
  * [Device Plugin](/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/)
  * [Plugin mạng](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
  * [Plugin lưu trữ](https://kubernetes-csi.github.io/docs/) CSI
* Tìm hiểu về [plugin kubectl](/docs/tasks/extend-kubectl/kubectl-plugins/)
* Tìm hiểu thêm về [Custom Resources](/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
* Tìm hiểu thêm về [Extension API Server](/docs/concepts/extend-kubernetes/api-extension/apiserver-aggregation/)
* Tìm hiểu về [Dynamic admission control](/docs/reference/access-authn-authz/extensible-admission-controllers/)
* Tìm hiểu về [mẫu Operator](/docs/concepts/extend-kubernetes/operator/)
