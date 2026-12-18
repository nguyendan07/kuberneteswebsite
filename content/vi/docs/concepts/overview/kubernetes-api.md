---
title: Kubernetes API
content_type: concept
weight: 40
description: >
  Kubernetes API cho phép bạn truy vấn và thao tác trạng thái của các đối tượng trong Kubernetes.
  Cốt lõi của control plane Kubernetes là API server và HTTP API mà nó expose. Người dùng, các thành phần khác nhau trong cluster của bạn và các thành phần bên ngoài đều giao tiếp với nhau thông qua API server.
card:
  name: concepts
  weight: 30
---

<!-- overview -->

Cốt lõi của {{< glossary_tooltip text="control plane" term_id="control-plane" >}} Kubernetes
là {{< glossary_tooltip text="API server" term_id="kube-apiserver" >}}. API server
expose một HTTP API cho phép người dùng cuối, các thành phần khác nhau trong cluster của bạn và
các thành phần bên ngoài giao tiếp với nhau.

Kubernetes API cho phép bạn truy vấn và thao tác trạng thái của các đối tượng API trong Kubernetes
(ví dụ: Pod, Namespace, ConfigMap và Event).

Hầu hết các thao tác có thể được thực hiện thông qua giao diện dòng lệnh [kubectl](/docs/reference/kubectl/)
hoặc các công cụ dòng lệnh khác, chẳng hạn như
[kubeadm](/docs/reference/setup-tools/kubeadm/), vốn cũng sử dụng API này ở bên dưới.
Tuy nhiên, bạn cũng có thể truy cập API trực tiếp bằng các lời gọi REST. Kubernetes
cung cấp một bộ [thư viện client](/docs/reference/using-api/client-libraries/)
cho những ai muốn viết ứng dụng sử dụng Kubernetes API.

Mỗi cluster Kubernetes công bố đặc tả của các API mà cluster đó phục vụ.
Có hai cơ chế mà Kubernetes sử dụng để công bố các đặc tả API này; cả hai đều hữu ích
để hỗ trợ khả năng tương tác tự động. Ví dụ, công cụ `kubectl` tải về và lưu đệm (cache) đặc tả API
để bật tính năng tự động hoàn thành dòng lệnh và các tính năng khác.
Hai cơ chế được hỗ trợ bao gồm:

- [Discovery API](#discovery-api) cung cấp thông tin về các Kubernetes API:
  tên API, tài nguyên, phiên bản và các thao tác được hỗ trợ. Đây là một thuật ngữ
  riêng của Kubernetes vì đây là một API tách biệt với Kubernetes OpenAPI.
  Nó nhằm cung cấp một bản tóm tắt ngắn gọn về các tài nguyên hiện có và không
  mô tả chi tiết schema cụ thể của từng tài nguyên. Để tham khảo về schema tài nguyên,
  vui lòng xem tài liệu OpenAPI.

- [Tài liệu Kubernetes OpenAPI](#openapi-interface-definition) cung cấp (đầy đủ)
  [schema OpenAPI v2.0 và 3.0](https://www.openapis.org/) cho tất cả các endpoint
  của Kubernetes API.
  OpenAPI v3 là phương thức được ưu tiên để truy cập OpenAPI vì nó
  cung cấp cái nhìn toàn diện và chính xác hơn về API. Nó bao gồm tất cả các đường dẫn API
  hiện có, cũng như toàn bộ tài nguyên được tiêu thụ và tạo ra cho mọi thao tác
  trên mọi endpoint. Nó cũng bao gồm bất kỳ thành phần mở rộng nào mà cluster hỗ trợ.
  Dữ liệu này là một đặc tả hoàn chỉnh và lớn hơn đáng kể so với dữ liệu từ
  Discovery API.

## Discovery API {#discovery-api}

Kubernetes công bố danh sách tất cả các group version và tài nguyên được hỗ trợ thông qua
Discovery API. Thông tin này bao gồm các mục sau cho mỗi tài nguyên:

- Tên (Name)
- Phạm vi cluster hoặc namespace
- URL endpoint và các verb được hỗ trợ
- Các tên thay thế (Alternative names)
- Group, version, kind

API này khả dụng ở cả dạng tổng hợp (aggregated) và không tổng hợp (unaggregated). Aggregated
discovery phục vụ qua hai endpoint, trong khi unaggregated discovery phục vụ một
endpoint riêng cho từng group version.

### Aggregated discovery {#aggregated-discovery}

{{< feature-state feature_gate_name="AggregatedDiscoveryEndpoint" >}}

Kubernetes cung cấp hỗ trợ ổn định (stable) cho _aggregated discovery_, công bố
tất cả các tài nguyên được cluster hỗ trợ thông qua hai endpoint (`/api` và
`/apis`). Gửi yêu cầu tới endpoint này giúp giảm đáng kể số lượng yêu cầu cần gửi
để lấy dữ liệu discovery từ cluster. Bạn có thể truy cập dữ liệu bằng cách
gửi yêu cầu tới các endpoint tương ứng kèm header `Accept` chỉ định
tài nguyên aggregated discovery:
`Accept: application/json;v=v2;g=apidiscovery.k8s.io;as=APIGroupDiscoveryList`.

Nếu không chỉ định loại tài nguyên bằng header `Accept`, phản hồi mặc định
cho các endpoint `/api` và `/apis` sẽ là tài liệu unaggregated discovery.

[Tài liệu discovery](https://github.com/kubernetes/kubernetes/blob/release-{{< skew currentVersion >}}/api/discovery/aggregated_v2.json)
cho các tài nguyên tích hợp sẵn có thể được tìm thấy trong kho mã nguồn Kubernetes trên GitHub.
Tài liệu GitHub này có thể được dùng làm tài liệu tham khảo cho tập tài nguyên cơ bản hiện có
khi không có cluster Kubernetes nào sẵn sàng để truy vấn.

Endpoint này cũng hỗ trợ ETag và mã hóa protobuf.

### Unaggregated discovery {#unaggregated-discovery}

Khi không dùng discovery aggregation, discovery được công bố theo từng cấp, trong đó các
endpoint gốc công bố thông tin discovery cho các tài liệu cấp dưới.

Danh sách tất cả các group version được cluster hỗ trợ được công bố tại
các endpoint `/api` và `/apis`. Ví dụ:

```
{
  "kind": "APIGroupList",
  "apiVersion": "v1",
  "groups": [
    {
      "name": "apiregistration.k8s.io",
      "versions": [
        {
          "groupVersion": "apiregistration.k8s.io/v1",
          "version": "v1"
        }
      ],
      "preferredVersion": {
        "groupVersion": "apiregistration.k8s.io/v1",
        "version": "v1"
      }
    },
    {
      "name": "apps",
      "versions": [
        {
          "groupVersion": "apps/v1",
          "version": "v1"
        }
      ],
      "preferredVersion": {
        "groupVersion": "apps/v1",
        "version": "v1"
      }
    },
    ...
}
```

Cần thêm các yêu cầu bổ sung để lấy tài liệu discovery cho từng group version tại
`/apis/<group>/<version>` (ví dụ:
`/apis/rbac.authorization.k8s.io/v1alpha1`), nơi công bố danh sách
các tài nguyên được phục vụ trong một group version cụ thể. Các endpoint này được
kubectl sử dụng để lấy danh sách tài nguyên mà cluster hỗ trợ.

<!-- body -->

<a id="#api-specification" />

## Định nghĩa giao diện OpenAPI {#openapi-interface-definition}

Để biết chi tiết về các đặc tả OpenAPI, xem [tài liệu OpenAPI](https://www.openapis.org/).

Kubernetes phục vụ cả OpenAPI v2.0 và OpenAPI v3.0. OpenAPI v3 là
phương thức được ưu tiên khi truy cập OpenAPI vì nó cung cấp biểu diễn toàn diện hơn
(không mất thông tin) của các tài nguyên Kubernetes. Do giới hạn của OpenAPI
phiên bản 2, một số trường nhất định bị lược bỏ khỏi bản OpenAPI được công bố, bao gồm nhưng không
giới hạn ở `default`, `nullable`, `oneOf`.
### OpenAPI V2 {#openapi-v2}

Kubernetes API server phục vụ đặc tả OpenAPI v2 tổng hợp thông qua
endpoint `/openapi/v2`. Bạn có thể yêu cầu định dạng phản hồi bằng
các request header như sau:

<table>
  <caption style="display:none">Các giá trị request header hợp lệ cho truy vấn OpenAPI v2</caption>
  <thead>
     <tr>
        <th>Header</th>
        <th style="min-width: 50%;">Các giá trị có thể</th>
        <th>Ghi chú</th>
     </tr>
  </thead>
  <tbody>
     <tr>
        <td><code>Accept-Encoding</code></td>
        <td><code>gzip</code></td>
        <td><em>không cung cấp header này cũng được chấp nhận</em></td>
     </tr>
     <tr>
        <td rowspan="3"><code>Accept</code></td>
        <td><code>application/com.github.proto-openapi.spec.v2@v1.0+protobuf</code></td>
        <td><em>chủ yếu dùng cho giao tiếp nội bộ cluster</em></td>
     </tr>
     <tr>
        <td><code>application/json</code></td>
        <td><em>mặc định</em></td>
     </tr>
     <tr>
        <td><code>*</code></td>
        <td><em>phục vụ </em><code>application/json</code></td>
     </tr>
  </tbody>
</table>

{{< warning >}}
Các quy tắc xác thực được công bố trong schema OpenAPI có thể không đầy đủ, và thường là không đầy đủ.
Quá trình xác thực bổ sung diễn ra bên trong API server. Nếu bạn muốn xác minh chính xác và đầy đủ,
lệnh `kubectl apply --dry-run=server` sẽ chạy toàn bộ các bước xác thực áp dụng (và cũng kích hoạt các bước kiểm tra
tại thời điểm admission).
{{< /warning >}}

### OpenAPI V3 {#openapi-v3}

{{< feature-state feature_gate_name="OpenAPIV3" >}}

Kubernetes hỗ trợ công bố mô tả các API của nó dưới dạng OpenAPI v3.

Một endpoint discovery `/openapi/v3` được cung cấp để xem danh sách tất cả các
group/version hiện có. Endpoint này chỉ trả về JSON. Các
group/version này được cung cấp theo định dạng sau:

```yaml
{
    "paths": {
        ...,
        "api/v1": {
            "serverRelativeURL": "/openapi/v3/api/v1?hash=CC0E9BFD992D8C59AEC98A1E2336F899E8318D3CF4C68944C3DEC640AF5AB52D864AC50DAA8D145B3494F75FA3CFF939FCBDDA431DAD3CA79738B297795818CF"
        },
        "apis/admissionregistration.k8s.io/v1": {
            "serverRelativeURL": "/openapi/v3/apis/admissionregistration.k8s.io/v1?hash=E19CC93A116982CE5422FC42B590A8AFAD92CDE9AE4D59B5CAAD568F083AD07946E6CB5817531680BCE6E215C16973CD39003B0425F3477CFD854E89A9DB6597"
        },
        ....
    }
}
```
<!-- for editors: intentionally use yaml instead of json here, to prevent syntax highlight error. -->

Các URL tương đối trỏ đến các mô tả OpenAPI bất biến, nhằm
cải thiện việc lưu đệm ở phía client. Các HTTP caching header phù hợp
cũng được API server thiết lập cho mục đích này (`Expires` là 1 năm trong
tương lai và `Cache-Control` là `immutable`). Khi một URL cũ lỗi thời được
sử dụng, API server sẽ trả về một chuyển hướng tới URL mới nhất.

Kubernetes API server công bố đặc tả OpenAPI v3 cho từng
group version của Kubernetes tại endpoint `/openapi/v3/apis/<group>/<version>?hash=<hash>`.

Tham khảo bảng dưới đây để biết các request header được chấp nhận.

<table>
  <caption style="display:none">Các giá trị request header hợp lệ cho truy vấn OpenAPI v3</caption>
  <thead>
     <tr>
        <th>Header</th>
        <th style="min-width: 50%;">Các giá trị có thể</th>
        <th>Ghi chú</th>
     </tr>
  </thead>
  <tbody>
     <tr>
        <td><code>Accept-Encoding</code></td>
        <td><code>gzip</code></td>
        <td><em>không cung cấp header này cũng được chấp nhận</em></td>
     </tr>
     <tr>
        <td rowspan="3"><code>Accept</code></td>
        <td><code>application/com.github.proto-openapi.spec.v3@v1.0+protobuf</code></td>
        <td><em>chủ yếu dùng cho giao tiếp nội bộ cluster</em></td>
     </tr>
     <tr>
        <td><code>application/json</code></td>
        <td><em>mặc định</em></td>
     </tr>
     <tr>
        <td><code>*</code></td>
        <td><em>phục vụ </em><code>application/json</code></td>
     </tr>
  </tbody>
</table>

Một triển khai Golang để tải OpenAPI V3 được cung cấp trong gói
[`k8s.io/client-go/openapi3`](https://pkg.go.dev/k8s.io/client-go/openapi3).

Kubernetes {{< skew currentVersion >}} công bố
OpenAPI v2.0 và v3.0; hiện không có kế hoạch hỗ trợ 3.1 trong tương lai gần.

### Tuần tự hóa Protobuf {#protobuf-serialization}

Kubernetes triển khai một định dạng tuần tự hóa thay thế dựa trên Protobuf,
chủ yếu dành cho giao tiếp nội bộ trong cluster. Để biết thêm thông tin
về định dạng này, xem đề xuất thiết kế [Kubernetes Protobuf serialization](https://git.k8s.io/design-proposals-archive/api-machinery/protobuf.md)
và các tệp
Interface Definition Language (IDL) cho từng schema nằm trong các gói Go
định nghĩa các đối tượng API.

## Lưu trữ bền vững {#persistence}

Kubernetes lưu trữ trạng thái đã tuần tự hóa của các đối tượng bằng cách ghi chúng vào
{{< glossary_tooltip term_id="etcd" >}}.

## API group và phiên bản {#api-groups-and-versioning}

Để dễ dàng loại bỏ các trường hoặc tái cấu trúc cách biểu diễn tài nguyên,
Kubernetes hỗ trợ nhiều phiên bản API, mỗi phiên bản ở một đường dẫn API khác nhau, chẳng hạn
như `/api/v1` hoặc `/apis/rbac.authorization.k8s.io/v1alpha1`.

Việc đánh phiên bản được thực hiện ở cấp độ API thay vì ở cấp độ tài nguyên hay trường
nhằm đảm bảo API trình bày một góc nhìn rõ ràng, nhất quán về các tài nguyên hệ thống
và hành vi, đồng thời cho phép kiểm soát quyền truy cập vào các API sắp kết thúc vòng đời và/hoặc
thử nghiệm.

Để dễ dàng phát triển và mở rộng API của mình, Kubernetes triển khai
các [API group](/docs/reference/using-api/#api-groups) có thể được
[bật hoặc tắt](/docs/reference/using-api/#enabling-or-disabling).

Các tài nguyên API được phân biệt bởi API group, loại tài nguyên, namespace
(đối với tài nguyên có phạm vi namespace) và tên. API server xử lý việc chuyển đổi giữa
các phiên bản API một cách trong suốt: tất cả các phiên bản khác nhau thực chất đều là các biểu diễn
của cùng một dữ liệu được lưu trữ bền vững. API server có thể phục vụ cùng một dữ liệu nền tảng
thông qua nhiều phiên bản API.

Ví dụ, giả sử có hai phiên bản API, `v1` và `v1beta1`, cho cùng một
tài nguyên. Nếu ban đầu bạn tạo một đối tượng bằng phiên bản `v1beta1` của
API, sau đó bạn có thể đọc, cập nhật hoặc xóa đối tượng đó bằng phiên bản API `v1beta1`
hoặc `v1`, cho đến khi phiên bản `v1beta1` bị deprecated và gỡ bỏ.
Tại thời điểm đó, bạn có thể tiếp tục truy cập và chỉnh sửa đối tượng bằng API `v1`.

### Các thay đổi API {#api-changes}

Bất kỳ hệ thống thành công nào cũng cần phát triển và thay đổi khi các trường hợp sử dụng mới xuất hiện hoặc các trường hợp hiện có thay đổi.
Do đó, Kubernetes đã thiết kế Kubernetes API để liên tục thay đổi và mở rộng.
Dự án Kubernetes đặt mục tiêu _không_ phá vỡ khả năng tương thích với các client hiện có, và duy trì khả năng
tương thích đó trong một khoảng thời gian để các dự án khác có cơ hội thích ứng.

Nhìn chung, các tài nguyên API mới và các trường tài nguyên mới có thể được thêm vào thường xuyên.
Việc loại bỏ tài nguyên hoặc trường đòi hỏi tuân theo
[chính sách deprecation của API](/docs/reference/using-api/deprecation-policy/).

Kubernetes đưa ra cam kết mạnh mẽ trong việc duy trì khả năng tương thích cho các Kubernetes API chính thức
khi chúng đạt mức sẵn sàng chung (GA), thường ở phiên bản API `v1`. Ngoài ra,
Kubernetes duy trì khả năng tương thích với dữ liệu được lưu trữ thông qua các phiên bản API _beta_ của các Kubernetes API chính thức,
và đảm bảo dữ liệu đó có thể được chuyển đổi và truy cập qua các phiên bản API GA khi tính năng chuyển sang trạng thái ổn định.

Nếu bạn sử dụng một phiên bản API beta, bạn sẽ cần chuyển sang một phiên bản API beta kế tiếp hoặc phiên bản ổn định
khi API đó thăng hạng. Thời điểm tốt nhất để thực hiện điều này là trong giai đoạn deprecation của API beta,
vì các đối tượng có thể truy cập đồng thời qua cả hai phiên bản API. Khi API beta kết thúc
giai đoạn deprecation và không còn được phục vụ nữa, phiên bản API thay thế bắt buộc phải được sử dụng.

{{< note >}}
Mặc dù Kubernetes cũng đặt mục tiêu duy trì khả năng tương thích cho các phiên bản API _alpha_, trong một số
trường hợp điều này là không thể. Nếu bạn sử dụng bất kỳ phiên bản API alpha nào, hãy kiểm tra ghi chú phát hành (release notes)
của Kubernetes khi nâng cấp cluster, đề phòng trường hợp API thay đổi theo cách không tương thích
và yêu cầu xóa toàn bộ các đối tượng alpha hiện có trước khi nâng cấp.
{{< /note >}}

Tham khảo [tài liệu tham chiếu phiên bản API](/docs/reference/using-api/#api-versioning)
để biết thêm chi tiết về định nghĩa các cấp độ phiên bản API.

## Mở rộng API {#api-extension}

Kubernetes API có thể được mở rộng theo một trong hai cách:

1. [Custom resource](/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
   cho phép bạn định nghĩa theo kiểu khai báo cách API server cung cấp API tài nguyên mà bạn chọn.
1. Bạn cũng có thể mở rộng Kubernetes API bằng cách triển khai một
   [aggregation layer](/docs/concepts/extend-kubernetes/api-extension/apiserver-aggregation/).

## {{% heading "whatsnext" %}}

- Tìm hiểu cách mở rộng Kubernetes API bằng cách thêm
  [CustomResourceDefinition](/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/) của riêng bạn.
- [Kiểm soát quyền truy cập vào Kubernetes API](/docs/concepts/security/controlling-access/) mô tả
  cách cluster quản lý xác thực và phân quyền cho truy cập API.
- Tìm hiểu về các API endpoint, loại tài nguyên và ví dụ bằng cách đọc
  [Tài liệu tham chiếu API](/docs/reference/kubernetes-api/).
- Tìm hiểu thế nào là một thay đổi tương thích và cách thay đổi API từ
  [API changes](https://git.k8s.io/community/contributors/devel/sig-architecture/api_changes.md#readme).
