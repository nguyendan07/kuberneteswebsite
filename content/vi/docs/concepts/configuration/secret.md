---
title: Secrets
api_metadata:
- apiVersion: "v1"
  kind: "Secret"
feature:
  title: Quản lý Secret và cấu hình
  description: >
    Triển khai và cập nhật Secrets, cấu hình ứng dụng mà không cần tạo lại container image
    và không để lộ Secrets trong cấu hình stack của bạn.
content_type: concept
weight: 30
---

<!-- overview -->

Secret là một đối tượng chứa một lượng nhỏ dữ liệu nhạy cảm như
mật khẩu, token hoặc khóa. Thông tin như vậy nếu không dùng Secret thì có thể được đặt trong
đặc tả của {{< glossary_tooltip term_id="pod" >}} hoặc trong một
{{< glossary_tooltip text="container image" term_id="image" >}}. Việc dùng
Secret có nghĩa là bạn không cần đưa dữ liệu bí mật vào
mã ứng dụng của mình.

Vì Secret có thể được tạo độc lập với các Pod sử dụng chúng, nên rủi ro
Secret (và dữ liệu của nó) bị lộ trong quá trình tạo, xem và chỉnh sửa Pod sẽ thấp hơn.
Kubernetes, và các ứng dụng chạy trong cluster của bạn, cũng có thể thực hiện thêm các biện pháp phòng ngừa với Secret, chẳng hạn tránh
ghi dữ liệu nhạy cảm vào bộ lưu trữ không bay hơi (nonvolatile storage).

Secret tương tự như {{< glossary_tooltip text="ConfigMap" term_id="configmap" >}}
nhưng được thiết kế riêng để chứa dữ liệu bí mật.

{{< caution >}}
Theo mặc định, Secret của Kubernetes được lưu trữ không mã hóa trong kho dữ liệu nền của API server
(etcd). Bất kỳ ai có quyền truy cập API đều có thể truy xuất hoặc sửa đổi Secret, và bất kỳ ai có quyền truy cập etcd cũng vậy.
Ngoài ra, bất kỳ ai được phép tạo Pod trong một namespace đều có thể dùng quyền đó để đọc
bất kỳ Secret nào trong namespace đó; điều này bao gồm cả quyền truy cập gián tiếp, chẳng hạn khả năng tạo
Deployment.

Để sử dụng Secret một cách an toàn, hãy thực hiện ít nhất các bước sau:

1. [Bật mã hóa dữ liệu lưu trữ (Encryption at Rest)](/docs/tasks/administer-cluster/encrypt-data/) cho Secret.
1. [Bật hoặc cấu hình các quy tắc RBAC](/docs/reference/access-authn-authz/authorization/) với
   quyền truy cập Secret theo nguyên tắc đặc quyền tối thiểu.
1. Giới hạn quyền truy cập Secret cho các container cụ thể.
1. [Cân nhắc sử dụng các nhà cung cấp kho Secret bên ngoài](https://secrets-store-csi-driver.sigs.k8s.io/concepts.html#provider-for-the-secrets-store-csi-driver).

Để biết thêm các hướng dẫn quản lý và cải thiện bảo mật cho Secret của bạn, hãy tham khảo
[Các thực hành tốt cho Secret của Kubernetes](/docs/concepts/security/secrets-good-practices).

{{< /caution >}}

Xem [Bảo mật thông tin đối với Secret](#information-security-for-secrets) để biết thêm chi tiết.

<!-- body -->

## Các cách sử dụng Secret

Bạn có thể dùng Secret cho các mục đích như sau:

- [Đặt biến môi trường cho một container](/docs/tasks/inject-data-application/distribute-credentials-secure/#define-container-environment-variables-using-secret-data).
- [Cung cấp thông tin xác thực như khóa SSH hoặc mật khẩu cho Pod](/docs/tasks/inject-data-application/distribute-credentials-secure/#provide-prod-test-creds).
- [Cho phép kubelet kéo container image từ các registry riêng tư](/docs/tasks/configure-pod-container/pull-image-private-registry/).

Control plane của Kubernetes cũng sử dụng Secret; ví dụ,
[Secret bootstrap token](#bootstrap-token-secrets) là một cơ chế giúp
tự động hóa việc đăng ký node.

### Trường hợp sử dụng: dotfile trong secret volume

Bạn có thể làm cho dữ liệu của mình "ẩn" bằng cách định nghĩa một khóa bắt đầu bằng dấu chấm.
Khóa này đại diện cho một dotfile hay tệp "ẩn". Ví dụ, khi Secret sau đây
được mount vào một volume, `secret-volume`, volume sẽ chứa một tệp duy nhất,
tên là `.secret-file`, và `dotfile-test-container` sẽ có tệp này
tại đường dẫn `/etc/secret-volume/.secret-file`.

{{< note >}}
Các tệp bắt đầu bằng dấu chấm bị ẩn khỏi đầu ra của `ls -l`;
bạn phải dùng `ls -la` để thấy chúng khi liệt kê nội dung thư mục.
{{< /note >}}

{{% code_sample language="yaml" file="secret/dotfile-secret.yaml" %}}

### Trường hợp sử dụng: Secret chỉ hiển thị với một container trong Pod

Hãy xét một chương trình cần xử lý các yêu cầu HTTP, thực hiện một số
logic nghiệp vụ phức tạp, rồi ký một số thông điệp bằng HMAC. Vì có logic
ứng dụng phức tạp, có thể tồn tại một lỗ hổng đọc tệp từ xa mà không ai nhận ra trong
server, và lỗ hổng đó có thể làm lộ khóa riêng cho kẻ tấn công.

Chương trình này có thể được chia thành hai tiến trình trong hai container: một container frontend
xử lý tương tác với người dùng và logic nghiệp vụ nhưng không thể thấy
khóa riêng; và một container signer có thể thấy khóa riêng và phản hồi
các yêu cầu ký đơn giản từ frontend (ví dụ, qua mạng localhost).

Với cách tiếp cận phân tách này, kẻ tấn công giờ đây phải lừa máy chủ
ứng dụng làm một việc khá tùy ý, điều này có thể khó hơn việc khiến
nó đọc một tệp.

### Các lựa chọn thay thế cho Secret

Thay vì dùng Secret để bảo vệ dữ liệu bí mật, bạn có thể chọn các giải pháp thay thế.

Dưới đây là một số lựa chọn:

- Nếu thành phần cloud-native của bạn cần xác thực với một ứng dụng khác mà bạn
  biết đang chạy trong cùng cluster Kubernetes, bạn có thể dùng
  [ServiceAccount](/docs/reference/access-authn-authz/authentication/#service-account-tokens)
  và các token của nó để định danh client của bạn.
- Có các công cụ của bên thứ ba mà bạn có thể chạy, bên trong hoặc bên ngoài cluster,
  để quản lý dữ liệu nhạy cảm. Ví dụ, một dịch vụ mà Pod truy cập qua HTTPS,
  dịch vụ này tiết lộ Secret nếu client xác thực đúng (ví dụ, bằng token của
  ServiceAccount).
- Đối với xác thực, bạn có thể triển khai một signer tùy chỉnh cho chứng chỉ X.509, và dùng
  [CertificateSigningRequest](/docs/reference/access-authn-authz/certificate-signing-requests/)
  để signer tùy chỉnh đó cấp chứng chỉ cho các Pod cần chúng.
- Bạn có thể dùng một [device plugin](/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/)
  để cung cấp phần cứng mã hóa cục bộ của node cho một Pod cụ thể. Ví dụ, bạn có thể lên lịch
  các Pod đáng tin cậy vào các node có Trusted Platform Module, được cấu hình ngoài luồng (out-of-band).

Bạn cũng có thể kết hợp hai hoặc nhiều lựa chọn trên, bao gồm cả lựa chọn dùng chính các đối tượng Secret.

Ví dụ: triển khai (hoặc cài đặt) một {{< glossary_tooltip text="operator" term_id="operator-pattern" >}}
lấy các session token ngắn hạn từ một dịch vụ bên ngoài, rồi tạo các Secret dựa trên
những session token ngắn hạn đó. Các Pod chạy trong cluster của bạn có thể sử dụng các session token,
và operator đảm bảo chúng còn hợp lệ. Sự tách biệt này có nghĩa là bạn có thể chạy các Pod mà không cần biết
cơ chế chính xác để cấp và làm mới các session token đó.

## Các loại Secret {#secret-types}

Khi tạo Secret, bạn có thể chỉ định loại của nó bằng trường `type` của
tài nguyên [Secret](/docs/reference/kubernetes-api/core/secret-v1/),
hoặc một số cờ dòng lệnh `kubectl` tương đương (nếu có).
Loại Secret được dùng để hỗ trợ việc xử lý dữ liệu Secret theo chương trình.

Kubernetes cung cấp một số loại dựng sẵn cho các tình huống sử dụng phổ biến.
Các loại này khác nhau về các bước kiểm tra hợp lệ được thực hiện và các ràng buộc
mà Kubernetes áp đặt lên chúng.

| Loại dựng sẵn                         | Cách dùng                                   |
| ------------------------------------- |---------------------------------------- |
| `Opaque`                              | dữ liệu tùy ý do người dùng định nghĩa            |
| `kubernetes.io/service-account-token` | token của ServiceAccount                    |
| `kubernetes.io/dockercfg`             | tệp `~/.dockercfg` đã được tuần tự hóa          |
| `kubernetes.io/dockerconfigjson`      | tệp `~/.docker/config.json` đã được tuần tự hóa |
| `kubernetes.io/basic-auth`            | thông tin xác thực cho basic authentication    |
| `kubernetes.io/ssh-auth`              | thông tin xác thực cho xác thực SSH      |
| `kubernetes.io/tls`                   | dữ liệu cho TLS client hoặc server         |
| `bootstrap.kubernetes.io/token`       | dữ liệu bootstrap token                    |

Bạn có thể định nghĩa và dùng loại Secret của riêng mình bằng cách gán một chuỗi không rỗng làm
giá trị `type` cho đối tượng Secret (chuỗi rỗng được coi là loại `Opaque`).

Kubernetes không áp đặt bất kỳ ràng buộc nào lên tên loại. Tuy nhiên, nếu bạn
đang dùng một trong các loại dựng sẵn, bạn phải đáp ứng mọi yêu cầu được định nghĩa
cho loại đó.

Nếu bạn định nghĩa một loại Secret dành cho sử dụng công khai, hãy tuân theo quy ước
và cấu trúc loại Secret sao cho có tên miền của bạn đứng trước tên, phân tách bằng
dấu `/`. Ví dụ: `cloud-hosting.example.net/cloud-api-credentials`.

### Opaque Secret

`Opaque` là loại Secret mặc định nếu bạn không chỉ định rõ loại trong
manifest của Secret. Khi tạo Secret bằng `kubectl`, bạn phải dùng
lệnh con `generic` để chỉ ra loại Secret `Opaque`. Ví dụ, lệnh
sau tạo một Secret rỗng thuộc loại `Opaque`:

```shell
kubectl create secret generic empty-secret
kubectl get secret empty-secret
```

Đầu ra trông như sau:

```
NAME           TYPE     DATA   AGE
empty-secret   Opaque   0      2m6s
```

Cột `DATA` hiển thị số lượng mục dữ liệu được lưu trong Secret.
Trong trường hợp này, `0` nghĩa là bạn đã tạo một Secret rỗng.

### Secret token của ServiceAccount

Secret loại `kubernetes.io/service-account-token` được dùng để lưu một
thông tin xác thực dạng token định danh một
{{< glossary_tooltip text="ServiceAccount" term_id="service-account" >}}. Đây
là một cơ chế cũ (legacy) cung cấp thông tin xác thực ServiceAccount tồn tại lâu dài cho
Pod.

Trong Kubernetes v1.22 trở lên, cách tiếp cận được khuyến nghị là lấy một
token ServiceAccount ngắn hạn, tự động xoay vòng bằng cách dùng API
[`TokenRequest`](/docs/reference/kubernetes-api/authentication-resources/token-request-v1/).
Bạn có thể lấy các token ngắn hạn này bằng các phương pháp sau:

* Gọi API `TokenRequest` trực tiếp hoặc thông qua một API client như
  `kubectl`. Ví dụ, bạn có thể dùng lệnh
  [`kubectl create token`](/docs/reference/generated/kubectl/kubectl-commands#-em-token-em-).
* Yêu cầu một token được mount trong
  [projected volume](/docs/reference/access-authn-authz/service-accounts-admin/#bound-service-account-token-volume)
  trong manifest Pod của bạn. Kubernetes tạo token và mount nó vào Pod.
  Token sẽ tự động bị vô hiệu hóa khi Pod mà nó được mount vào bị
  xóa. Để biết chi tiết, xem
  [Khởi chạy một Pod bằng projected service account token](/docs/tasks/configure-pod-container/configure-service-account/#launch-a-pod-using-service-account-token-projection).

{{< note >}}
Bạn chỉ nên tạo Secret token của ServiceAccount
nếu không thể dùng API `TokenRequest` để lấy token,
và rủi ro bảo mật khi lưu giữ một thông tin xác thực token không hết hạn
trong một đối tượng API có thể đọc được là chấp nhận được đối với bạn. Để xem hướng dẫn, xem
[Tạo thủ công một API token tồn tại lâu dài cho ServiceAccount](/docs/tasks/configure-pod-container/configure-service-account/#manually-create-an-api-token-for-a-serviceaccount).
{{< /note >}}

Khi dùng loại Secret này, bạn cần đảm bảo rằng annotation
`kubernetes.io/service-account.name` được đặt thành tên của một
ServiceAccount đã tồn tại. Nếu bạn tạo cả đối tượng ServiceAccount và
đối tượng Secret, bạn nên tạo đối tượng ServiceAccount trước.

Sau khi Secret được tạo, một {{< glossary_tooltip text="controller" term_id="controller" >}} của Kubernetes
sẽ điền một số trường khác như annotation `kubernetes.io/service-account.uid`, và
khóa `token` trong trường `data`, khóa này được điền bằng một token xác thực.

Cấu hình ví dụ sau khai báo một Secret token của ServiceAccount:

{{% code_sample language="yaml" file="secret/serviceaccount-token-secret.yaml" %}}

Sau khi tạo Secret, hãy chờ Kubernetes điền khóa `token` trong trường `data`.

Xem tài liệu [ServiceAccount](/docs/concepts/security/service-accounts/)
để biết thêm thông tin về cách ServiceAccount hoạt động.
Bạn cũng có thể xem trường `automountServiceAccountToken` và trường
`serviceAccountName` của
[`Pod`](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#pod-v1-core)
để biết thông tin về việc tham chiếu thông tin xác thực ServiceAccount từ bên trong Pod.

### Docker config Secret

Nếu bạn đang tạo một Secret để lưu thông tin xác thực truy cập một container image registry,
bạn phải dùng một trong các giá trị `type` sau cho Secret đó:

- `kubernetes.io/dockercfg`: lưu một tệp `~/.dockercfg` đã tuần tự hóa, là
  định dạng cũ để cấu hình dòng lệnh Docker. Trường
  `data` của Secret chứa một khóa `.dockercfg` có giá trị là nội dung của một
  tệp `~/.dockercfg` được mã hóa base64.
- `kubernetes.io/dockerconfigjson`: lưu một JSON đã tuần tự hóa tuân theo
  cùng quy tắc định dạng với tệp `~/.docker/config.json`, là định dạng mới
  thay cho `~/.dockercfg`. Trường `data` của Secret phải chứa một khóa
  `.dockerconfigjson` có giá trị là nội dung của một tệp `~/.docker/config.json`
  được mã hóa base64.

Dưới đây là một ví dụ cho Secret loại `kubernetes.io/dockercfg`:

{{% code_sample language="yaml" file="secret/dockercfg-secret.yaml" %}}

{{< note >}}
Nếu bạn không muốn thực hiện mã hóa base64, bạn có thể chọn dùng
trường `stringData` thay thế.
{{< /note >}}

Khi bạn tạo Docker config Secret bằng manifest, API
server kiểm tra xem khóa mong đợi có tồn tại trong trường `data` hay không, và
xác minh giá trị được cung cấp có thể được phân tích thành JSON hợp lệ hay không. API
server không kiểm tra xem JSON đó có thực sự là một tệp cấu hình Docker hay không.

Bạn cũng có thể dùng `kubectl` để tạo một Secret truy cập container
registry, chẳng hạn khi bạn không có tệp cấu hình Docker:

```shell
kubectl create secret docker-registry secret-tiger-docker \
  --docker-email=tiger@acme.example \
  --docker-username=tiger \
  --docker-password=pass1234 \
  --docker-server=my-registry.example:5000
```

Lệnh này tạo một Secret loại `kubernetes.io/dockerconfigjson`.

Truy xuất trường `.data.dockerconfigjson` từ Secret mới đó và giải mã
dữ liệu:

```shell
kubectl get secret secret-tiger-docker -o jsonpath='{.data.*}' | base64 -d
```

Đầu ra tương đương với tài liệu JSON sau (cũng là một tệp
cấu hình Docker hợp lệ):

```json
{
  "auths": {
    "my-registry.example:5000": {
      "username": "tiger",
      "password": "pass1234",
      "email": "tiger@acme.example",
      "auth": "dGlnZXI6cGFzczEyMzQ="
    }
  }
}
```

{{< caution >}}
Giá trị `auth` ở đó được mã hóa base64; nó chỉ bị che đi chứ không phải bí mật.
Bất kỳ ai có thể đọc Secret đó đều có thể biết được bearer token truy cập registry.

Nên dùng [credential provider](/docs/tasks/administer-cluster/kubelet-credential-provider/) để cung cấp pull secret một cách động và an toàn theo yêu cầu.
{{< /caution >}}

### Basic authentication Secret

Loại `kubernetes.io/basic-auth` được cung cấp để lưu thông tin xác thực cần thiết
cho basic authentication. Khi dùng loại Secret này, trường `data` của
Secret phải chứa một trong hai khóa sau:

- `username`: tên người dùng để xác thực
- `password`: mật khẩu hoặc token để xác thực

Giá trị của cả hai khóa trên đều là chuỗi được mã hóa base64. Bạn cũng có thể
cung cấp nội dung dạng văn bản thuần bằng trường `stringData` trong
manifest của Secret.

Manifest sau là một ví dụ về Secret basic authentication:

{{% code_sample language="yaml" file="secret/basicauth-secret.yaml" %}}

{{< note >}}
Trường `stringData` của Secret không hoạt động tốt với server-side apply.
{{< /note >}}

Loại Secret basic authentication chỉ được cung cấp để thuận tiện.
Bạn có thể tạo loại `Opaque` cho thông tin xác thực dùng cho basic authentication.
Tuy nhiên, việc dùng loại Secret công khai đã được định nghĩa (`kubernetes.io/basic-auth`) giúp những
người khác hiểu mục đích của Secret của bạn, và đặt ra một quy ước về tên các khóa
cần mong đợi.

### SSH authentication Secret

Loại dựng sẵn `kubernetes.io/ssh-auth` được cung cấp để lưu dữ liệu dùng trong
xác thực SSH. Khi dùng loại Secret này, bạn sẽ phải chỉ định một cặp khóa-giá trị
`ssh-privatekey` trong trường `data` (hoặc `stringData`)
làm thông tin xác thực SSH sẽ được sử dụng.

Manifest sau là một ví dụ về Secret dùng cho xác thực SSH bằng
cặp khóa công khai/riêng tư:

{{% code_sample language="yaml" file="secret/ssh-auth-secret.yaml" %}}

Loại Secret SSH authentication chỉ được cung cấp để thuận tiện.
Bạn có thể tạo loại `Opaque` cho thông tin xác thực dùng cho xác thực SSH.
Tuy nhiên, việc dùng loại Secret công khai đã được định nghĩa (`kubernetes.io/ssh-auth`) giúp những
người khác hiểu mục đích của Secret của bạn, và đặt ra một quy ước về tên các khóa
cần mong đợi.
Kubernetes API xác minh rằng các khóa bắt buộc đã được đặt đối với Secret loại này.

{{< caution >}}
Bản thân khóa riêng SSH không thiết lập được kênh giao tiếp đáng tin cậy giữa SSH client và
host server. Cần có một phương tiện thứ hai để thiết lập sự tin cậy nhằm
giảm thiểu các cuộc tấn công "man in the middle", chẳng hạn một tệp `known_hosts` được thêm vào ConfigMap.
{{< /caution >}}

### TLS Secret

Loại Secret `kubernetes.io/tls` dùng để lưu
một chứng chỉ và khóa đi kèm của nó, thường được dùng cho TLS.

Một cách dùng phổ biến của TLS Secret là cấu hình mã hóa khi truyền (encryption in transit) cho
một [Ingress](/docs/concepts/services-networking/ingress/), nhưng bạn cũng có thể dùng nó
với các tài nguyên khác hoặc trực tiếp trong workload của bạn.
Khi dùng loại Secret này, khóa `tls.key` và khóa `tls.crt` phải được cung cấp
trong trường `data` (hoặc `stringData`) của cấu hình Secret, mặc dù API
server không thực sự kiểm tra giá trị của từng khóa.

Thay vì dùng `stringData`, bạn có thể dùng trường `data` để cung cấp
chứng chỉ và khóa riêng đã được mã hóa base64. Để biết chi tiết, xem
[Các ràng buộc đối với tên và dữ liệu của Secret](#restriction-names-data).

YAML sau chứa một cấu hình ví dụ cho TLS Secret:

{{% code_sample language="yaml" file="secret/tls-auth-secret.yaml" %}}

Loại TLS Secret chỉ được cung cấp để thuận tiện.
Bạn có thể tạo loại `Opaque` cho thông tin xác thực dùng cho xác thực TLS.
Tuy nhiên, việc dùng loại Secret công khai đã được định nghĩa (`kubernetes.io/tls`)
giúp đảm bảo tính nhất quán của định dạng Secret trong dự án của bạn. API server
xác minh rằng các khóa bắt buộc đã được đặt đối với Secret loại này.

Để tạo TLS Secret bằng `kubectl`, hãy dùng lệnh con `tls`:

```shell
kubectl create secret tls my-tls-secret \
  --cert=path/to/cert/file \
  --key=path/to/key/file
```

Cặp khóa công khai/riêng tư phải tồn tại từ trước. Chứng chỉ khóa công khai cho `--cert` phải được mã hóa .PEM
và phải khớp với khóa riêng được cung cấp cho `--key`.

### Bootstrap token Secret {#bootstrap-token-secrets}

Loại Secret `bootstrap.kubernetes.io/token` dành cho
các token được dùng trong quá trình bootstrap node. Nó lưu các token dùng để ký
các ConfigMap nổi tiếng (well-known).

Bootstrap token Secret thường được tạo trong namespace `kube-system` và
được đặt tên theo dạng `bootstrap-token-<token-id>` trong đó `<token-id>` là một
chuỗi 6 ký tự là ID của token.

Dưới dạng manifest Kubernetes, một bootstrap token Secret có thể trông như
sau:

{{% code_sample language="yaml" file="secret/bootstrap-token-secret-base64.yaml" %}}

Bootstrap token Secret có các khóa sau được chỉ định trong `data`:

- `token-id`: Một chuỗi ngẫu nhiên 6 ký tự làm định danh của token. Bắt buộc.
- `token-secret`: Một chuỗi ngẫu nhiên 16 ký tự làm Secret token thực sự. Bắt buộc.
- `description`: Một chuỗi dễ đọc cho con người mô tả token được dùng
  để làm gì. Tùy chọn.
- `expiration`: Một thời điểm UTC tuyệt đối theo định dạng [RFC3339](https://datatracker.ietf.org/doc/html/rfc3339) chỉ định thời điểm token
  hết hạn. Tùy chọn.
- `usage-bootstrap-<usage>`: Một cờ boolean cho biết mục đích sử dụng bổ sung của
  bootstrap token.
- `auth-extra-groups`: Một danh sách tên nhóm phân tách bằng dấu phẩy mà token sẽ
  được xác thực là thuộc về, ngoài nhóm `system:bootstrappers`.

Bạn cũng có thể cung cấp các giá trị trong trường `stringData` của Secret
mà không cần mã hóa base64 chúng:

{{% code_sample language="yaml" file="secret/bootstrap-token-secret-literal.yaml" %}}

{{< note >}}
Trường `stringData` của Secret không hoạt động tốt với server-side apply.
{{< /note >}}

## Làm việc với Secret

### Tạo một Secret

Có nhiều cách để tạo một Secret:

- [Dùng `kubectl`](/docs/tasks/configmap-secret/managing-secret-using-kubectl/)
- [Dùng tệp cấu hình](/docs/tasks/configmap-secret/managing-secret-using-config-file/)
- [Dùng công cụ Kustomize](/docs/tasks/configmap-secret/managing-secret-using-kustomize/)

#### Các ràng buộc đối với tên và dữ liệu của Secret {#restriction-names-data}

Tên của một đối tượng Secret phải là một
[tên DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names) hợp lệ.

Bạn có thể chỉ định trường `data` và/hoặc `stringData` khi tạo một
tệp cấu hình cho Secret. Các trường `data` và `stringData` là tùy chọn.
Giá trị của tất cả các khóa trong trường `data` phải là chuỗi được mã hóa base64.
Nếu việc chuyển đổi sang chuỗi base64 là không mong muốn, bạn có thể chọn chỉ định
trường `stringData` thay thế, trường này chấp nhận các chuỗi tùy ý làm giá trị.

Các khóa của `data` và `stringData` phải bao gồm các ký tự chữ-số,
`-`, `_` hoặc `.`. Tất cả các cặp khóa-giá trị trong trường `stringData` được
gộp nội bộ vào trường `data`. Nếu một khóa xuất hiện ở cả trường `data` lẫn
trường `stringData`, giá trị được chỉ định trong trường `stringData` sẽ được
ưu tiên.

#### Giới hạn kích thước {#restriction-data-size}

Mỗi Secret riêng lẻ bị giới hạn kích thước ở mức 1MiB. Điều này nhằm hạn chế việc tạo
các Secret rất lớn có thể làm cạn kiệt bộ nhớ của API server và kubelet.
Tuy nhiên, việc tạo nhiều Secret nhỏ hơn cũng có thể làm cạn kiệt bộ nhớ. Bạn có thể
dùng [resource quota](/docs/concepts/policy/resource-quotas/) để giới hạn
số lượng Secret (hoặc các tài nguyên khác) trong một namespace.

### Chỉnh sửa một Secret

Bạn có thể chỉnh sửa một Secret hiện có trừ khi nó là [bất biến (immutable)](#secret-immutable). Để
chỉnh sửa một Secret, hãy dùng một trong các phương pháp sau:

- [Dùng `kubectl`](/docs/tasks/configmap-secret/managing-secret-using-kubectl/#edit-secret)
- [Dùng tệp cấu hình](/docs/tasks/configmap-secret/managing-secret-using-config-file/#edit-secret)

Bạn cũng có thể chỉnh sửa dữ liệu trong một Secret bằng [công cụ Kustomize](/docs/tasks/configmap-secret/managing-secret-using-kustomize/#edit-secret). Tuy nhiên, phương pháp
này tạo ra một đối tượng `Secret` mới với dữ liệu đã chỉnh sửa.

Tùy thuộc vào cách bạn tạo Secret, cũng như cách Secret được sử dụng trong
các Pod của bạn, các cập nhật đối với đối tượng `Secret` hiện có sẽ được lan truyền tự động tới
các Pod sử dụng dữ liệu đó. Để biết thêm thông tin, hãy tham khảo phần [Dùng Secret như tệp từ một Pod](#using-secrets-as-files-from-a-pod).

### Sử dụng một Secret

Secret có thể được mount làm data volume hoặc được cung cấp dưới dạng
{{< glossary_tooltip text="biến môi trường" term_id="container-env-variables" >}}
để một container trong Pod sử dụng. Secret cũng có thể được các phần khác của
hệ thống sử dụng mà không cần cung cấp trực tiếp cho Pod. Ví dụ, Secret có thể chứa
thông tin xác thực mà các phần khác của hệ thống nên dùng để tương tác với các
hệ thống bên ngoài thay mặt bạn.

Các nguồn volume Secret được kiểm tra hợp lệ để đảm bảo rằng tham chiếu đối tượng
được chỉ định thực sự trỏ tới một đối tượng thuộc loại Secret. Do đó, một Secret
cần được tạo trước bất kỳ Pod nào phụ thuộc vào nó.

Nếu không thể lấy được Secret (có thể vì nó không tồn tại, hoặc
do tạm thời mất kết nối tới API server), kubelet
sẽ định kỳ thử chạy lại Pod đó. Kubelet cũng báo cáo một Event
cho Pod đó, kèm chi tiết về sự cố khi lấy Secret.

#### Secret tùy chọn {#restriction-secret-must-exist}

Khi bạn tham chiếu một Secret trong Pod, bạn có thể đánh dấu Secret đó là _tùy chọn (optional)_,
như trong ví dụ sau. Nếu một Secret tùy chọn không tồn tại,
Kubernetes sẽ bỏ qua nó.

{{% code_sample language="yaml" file="secret/optional-secret.yaml" %}}

Theo mặc định, Secret là bắt buộc. Không container nào của Pod sẽ khởi động cho đến khi
tất cả các Secret không tùy chọn đều sẵn sàng.

Nếu một Pod tham chiếu đến một khóa cụ thể trong một Secret không tùy chọn và Secret đó
có tồn tại nhưng thiếu khóa được nêu tên, Pod sẽ thất bại trong quá trình khởi động.

### Dùng Secret như tệp từ một Pod {#using-secrets-as-files-from-a-pod}

Nếu bạn muốn truy cập dữ liệu từ một Secret trong một Pod, một cách để làm điều đó là
để Kubernetes làm cho giá trị của Secret đó có sẵn dưới dạng một tệp bên trong
hệ thống tệp của một hoặc nhiều container của Pod.

Để xem hướng dẫn, hãy tham khảo
[Tạo một Pod có quyền truy cập dữ liệu secret thông qua Volume](/docs/tasks/inject-data-application/distribute-credentials-secure/#create-a-pod-that-has-access-to-the-secret-data-through-a-volume).

Khi một volume chứa dữ liệu từ một Secret, và Secret đó được cập nhật, Kubernetes theo dõi
điều này và cập nhật dữ liệu trong volume, theo cách tiếp cận nhất quán cuối cùng (eventually-consistent).

{{< note >}}
Một container dùng Secret làm volume mount kiểu
[subPath](/docs/concepts/storage/volumes#using-subpath) sẽ không nhận được
các cập nhật Secret tự động.
{{< /note >}}

Kubelet duy trì một bộ nhớ đệm chứa các khóa và giá trị hiện tại của các Secret được dùng trong
volume cho các Pod trên node đó.
Bạn có thể cấu hình cách kubelet phát hiện thay đổi so với các giá trị trong bộ nhớ đệm. Trường
`configMapAndSecretChangeDetectionStrategy` trong
[cấu hình kubelet](/docs/reference/config-api/kubelet-config.v1beta1/) kiểm soát
chiến lược mà kubelet sử dụng. Chiến lược mặc định là `Watch`.

Các cập nhật đối với Secret có thể được lan truyền bằng cơ chế API watch (mặc định), dựa trên
một bộ nhớ đệm có thời gian sống (time-to-live) xác định, hoặc được thăm dò (poll) từ API server của cluster trong mỗi
vòng lặp đồng bộ của kubelet.

Do đó, tổng độ trễ từ thời điểm Secret được cập nhật đến thời điểm
các khóa mới được chiếu vào Pod có thể lên tới chu kỳ đồng bộ của kubelet + độ trễ lan truyền
của bộ nhớ đệm, trong đó độ trễ lan truyền của bộ nhớ đệm phụ thuộc vào loại bộ nhớ đệm được chọn
(theo cùng thứ tự đã liệt kê ở đoạn trước, đó là:
độ trễ lan truyền của watch, TTL của bộ nhớ đệm đã cấu hình, hoặc bằng không đối với thăm dò trực tiếp).

### Dùng Secret làm biến môi trường

Để dùng một Secret trong một {{< glossary_tooltip text="biến môi trường" term_id="container-env-variables" >}}
của Pod:

1. Với mỗi container trong đặc tả Pod của bạn, thêm một biến môi trường
   cho mỗi khóa Secret mà bạn muốn dùng vào trường
   `env[].valueFrom.secretKeyRef`.
1. Chỉnh sửa image và/hoặc dòng lệnh của bạn để chương trình tìm các giá trị
   trong các biến môi trường đã chỉ định.

Để xem hướng dẫn, hãy tham khảo
[Định nghĩa biến môi trường cho container bằng dữ liệu Secret](/docs/tasks/inject-data-application/distribute-credentials-secure/#define-container-environment-variables-using-secret-data).

Điều quan trọng cần lưu ý là phạm vi ký tự được phép cho tên biến môi trường
trong Pod bị [hạn chế](/docs/tasks/inject-data-application/define-environment-variable-container/#using-environment-variables-inside-of-your-config).
Nếu có khóa nào không đáp ứng các quy tắc, các khóa đó sẽ không được cung cấp cho container của bạn, mặc dù
Pod vẫn được phép khởi động.

### Secret kéo container image (image pull Secret) {#using-imagepullsecrets}

Nếu bạn muốn lấy container image từ một kho riêng tư, bạn cần một cách để
kubelet trên mỗi node xác thực với kho đó. Bạn có thể cấu hình
_image pull Secret_ để làm được điều này. Các Secret này được cấu hình ở cấp
Pod.

#### Dùng imagePullSecrets

Trường `imagePullSecrets` là một danh sách các tham chiếu tới Secret trong cùng namespace.
Bạn có thể dùng `imagePullSecrets` để truyền cho kubelet một Secret chứa mật khẩu của registry image Docker (hoặc loại khác).
Kubelet dùng thông tin này để kéo một image riêng tư thay mặt cho Pod của bạn.
Xem [PodSpec API](/docs/reference/generated/kubernetes-api/{{< param "version" >}}/#podspec-v1-core)
để biết thêm thông tin về trường `imagePullSecrets`.

##### Chỉ định imagePullSecret thủ công

Bạn có thể tìm hiểu cách chỉ định `imagePullSecrets` từ tài liệu
[container image](/docs/concepts/containers/images/#specifying-imagepullsecrets-on-a-pod).

##### Sắp xếp để imagePullSecrets được tự động gắn vào

Bạn có thể tạo `imagePullSecrets` thủ công, và tham chiếu chúng từ một ServiceAccount. Bất kỳ Pod nào
được tạo với ServiceAccount đó hoặc được tạo với ServiceAccount đó theo mặc định, sẽ có trường
`imagePullSecrets` được đặt giống với của service account.
Xem [Thêm ImagePullSecrets vào service account](/docs/tasks/configure-pod-container/configure-service-account/#add-imagepullsecrets-to-a-service-account)
để biết giải thích chi tiết về quy trình đó.

### Dùng Secret với static Pod {#restriction-static-pod}

Bạn không thể dùng ConfigMap hoặc Secret với {{< glossary_tooltip text="static Pod" term_id="static-pod" >}}.

## Secret bất biến (Immutable Secret) {#secret-immutable}

{{< feature-state for_k8s_version="v1.21" state="stable" >}}

Kubernetes cho phép bạn đánh dấu các Secret (và ConfigMap) cụ thể là _bất biến (immutable)_.
Việc ngăn chặn thay đổi dữ liệu của một Secret hiện có mang lại các lợi ích sau:

- bảo vệ bạn khỏi các cập nhật vô tình (hoặc không mong muốn) có thể gây ngừng hoạt động ứng dụng
- (đối với các cluster dùng Secret rất nhiều - ít nhất hàng chục nghìn lượt mount Secret
  vào Pod khác nhau), việc chuyển sang Secret bất biến giúp cải thiện hiệu năng của cluster
  bằng cách giảm đáng kể tải lên kube-apiserver. Kubelet không cần duy trì
  một [watch] trên bất kỳ Secret nào được đánh dấu là bất biến.

### Đánh dấu một Secret là bất biến {#secret-immutable-create}

Bạn có thể tạo một Secret bất biến bằng cách đặt trường `immutable` thành `true`. Ví dụ,

```yaml
apiVersion: v1
kind: Secret
metadata: ...
data: ...
immutable: true
```

Bạn cũng có thể cập nhật bất kỳ Secret khả biến (mutable) hiện có nào để biến nó thành bất biến.

{{< note >}}
Một khi Secret hoặc ConfigMap đã được đánh dấu là bất biến, bạn _không_ thể hoàn tác thay đổi này
cũng như không thể thay đổi nội dung của trường `data`. Bạn chỉ có thể xóa và tạo lại Secret.
Các Pod hiện có vẫn duy trì một điểm mount tới Secret đã bị xóa - nên tạo lại
các Pod này.
{{< /note >}}

## Bảo mật thông tin đối với Secret {#information-security-for-secrets}

Mặc dù ConfigMap và Secret hoạt động tương tự nhau, Kubernetes áp dụng thêm một số
biện pháp bảo vệ cho các đối tượng Secret.

Secret thường chứa các giá trị có mức độ quan trọng trải rộng, nhiều giá trị trong số đó có thể
gây leo thang đặc quyền bên trong Kubernetes (ví dụ token của service account) và tới
các hệ thống bên ngoài. Ngay cả khi một ứng dụng riêng lẻ có thể đánh giá được sức mạnh của các
Secret mà nó dự kiến tương tác, các ứng dụng khác trong cùng namespace có thể
làm cho những giả định đó trở nên không còn đúng.

Cấu hình phân quyền (authorization) ảnh hưởng đến cách dữ liệu Secret có thể được truy cập trong một namespace.
Ví dụ, việc cấp quyền **list** hoặc **watch** trên Secret cho phép một chủ thể
đọc toàn bộ dữ liệu Secret trong namespace đó, chứ không chỉ các Secret được
các Pod của chủ thể đó tham chiếu rõ ràng. Hãy giới hạn quyền truy cập ở tập quyền tối thiểu
cần thiết để một workload hoạt động, và tránh cấp các vai trò rộng như
`cluster-admin` trừ khi cần cho mục đích quản trị.

Xem thêm [tài liệu về Authorization](/docs/reference/access-authn-authz/rbac/).

Một Secret chỉ được gửi tới một node nếu có Pod trên node đó cần đến nó.
Khi mount Secret vào Pod, kubelet lưu một bản sao dữ liệu vào `tmpfs`
để dữ liệu bí mật không bị ghi vào bộ lưu trữ bền vững.
Sau khi Pod phụ thuộc vào Secret bị xóa, kubelet xóa bản sao cục bộ
của dữ liệu bí mật từ Secret đó.

Một Pod có thể có nhiều container. Theo mặc định, các container bạn định nghĩa
chỉ có quyền truy cập vào ServiceAccount mặc định và Secret liên quan của nó.
Bạn phải định nghĩa rõ ràng biến môi trường hoặc ánh xạ một volume vào
container để cấp quyền truy cập vào bất kỳ Secret nào khác.

Có thể có Secret của nhiều Pod trên cùng một node. Tuy nhiên, chỉ những
Secret mà một Pod yêu cầu mới có khả năng hiển thị trong các container của Pod đó.
Do đó, một Pod không có quyền truy cập vào Secret của Pod khác.

### Cấu hình quyền truy cập đặc quyền tối thiểu cho Secret

Để tăng cường các biện pháp bảo mật xung quanh Secret, hãy dùng các namespace riêng biệt để cô lập quyền truy cập vào các secret được mount.

{{< warning >}}
Bất kỳ container nào chạy với `privileged: true` trên một node đều có thể truy cập tất cả
Secret được dùng trên node đó.
{{< /warning >}}

## {{% heading "whatsnext" %}}

- Để biết các hướng dẫn quản lý và cải thiện bảo mật cho Secret của bạn, hãy tham khảo
  [Các thực hành tốt cho Secret của Kubernetes](/docs/concepts/security/secrets-good-practices).
- Tìm hiểu cách [quản lý Secret bằng `kubectl`](/docs/tasks/configmap-secret/managing-secret-using-kubectl/)
- Tìm hiểu cách [quản lý Secret bằng tệp cấu hình](/docs/tasks/configmap-secret/managing-secret-using-config-file/)
- Tìm hiểu cách [quản lý Secret bằng kustomize](/docs/tasks/configmap-secret/managing-secret-using-kustomize/)
- Đọc [tài liệu tham chiếu API](/docs/reference/kubernetes-api/core/secret-v1/) của `Secret`
