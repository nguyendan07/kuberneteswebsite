---
title: Thực thi Pod Security Standards
weight: 40
---

<!-- overview -->

Trang này cung cấp tổng quan về các thực hành tốt nhất khi thực thi
[Pod Security Standards](/docs/concepts/security/pod-security-standards).

<!-- body -->

## Dùng Pod Security Admission Controller tích hợp sẵn

{{< feature-state for_k8s_version="v1.25" state="stable" >}}

[Pod Security Admission Controller](/docs/reference/access-authn-authz/admission-controllers/#podsecurity)
nhằm thay thế PodSecurityPolicy đã bị deprecated. 

### Cấu hình tất cả namespace của cluster

Các namespace không có bất kỳ cấu hình nào nên được coi là lỗ hổng đáng kể trong mô hình bảo mật
của cluster. Chúng tôi khuyến nghị bạn dành thời gian phân tích các loại workload chạy trong từng
namespace, và dựa vào Pod Security Standards để quyết định mức phù hợp cho
từng namespace. Namespace chưa gắn label chỉ cho thấy rằng chúng chưa được đánh giá.

Trong trường hợp mọi workload ở mọi namespace có cùng yêu cầu bảo mật,
chúng tôi cung cấp một [ví dụ](/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/#applying-to-all-namespaces)
minh họa cách áp dụng hàng loạt các label PodSecurity.

### Áp dụng nguyên tắc đặc quyền tối thiểu

Trong một thế giới lý tưởng, mọi Pod trong mọi namespace đều đáp ứng yêu cầu của chính sách
`restricted`. Tuy nhiên, điều này không khả thi cũng như không thực tế, vì một số workload sẽ cần
đặc quyền cao hơn vì những lý do chính đáng.

- Các namespace cho phép workload `privileged` nên thiết lập và thực thi các biện pháp kiểm soát truy cập phù hợp.
- Với các workload chạy trong những namespace nới lỏng đó, hãy duy trì tài liệu về các yêu cầu
  bảo mật riêng của chúng. Nếu có thể, hãy cân nhắc cách để siết chặt thêm các yêu cầu đó.

### Áp dụng chiến lược đa chế độ

Các chế độ `audit` và `warn` của Pod Security Standards admission controller giúp dễ dàng
thu thập những thông tin bảo mật quan trọng về các Pod của bạn mà không làm hỏng các workload hiện có.

Nên bật các chế độ này cho tất cả namespace, đặt chúng ở mức và phiên bản
_mong muốn_ mà cuối cùng bạn muốn `enforce`. Các cảnh báo và audit annotation được tạo ra trong
giai đoạn này có thể dẫn dắt bạn tới trạng thái đó. Nếu bạn kỳ vọng người viết workload sẽ thay đổi để phù hợp
với mức mong muốn, hãy bật chế độ `warn`. Nếu bạn kỳ vọng dùng audit log để theo dõi/thúc đẩy
các thay đổi nhằm phù hợp với mức mong muốn, hãy bật chế độ `audit`.

Khi bạn đã đặt chế độ `enforce` ở giá trị mong muốn, các chế độ này vẫn hữu ích theo
một vài cách:

- Bằng cách đặt `warn` cùng mức với `enforce`, client sẽ nhận được cảnh báo khi cố
  tạo Pod (hoặc các tài nguyên có Pod template) không vượt qua kiểm tra hợp lệ. Điều này giúp
  họ cập nhật các tài nguyên đó để tuân thủ.
- Trong các Namespace ghim `enforce` vào một phiên bản cụ thể không phải latest, đặt các chế độ `audit` và `warn`
  cùng mức với `enforce` nhưng ở phiên bản `latest` sẽ cho thấy những thiết lập
  được các phiên bản trước cho phép nhưng không được phép theo thực hành tốt nhất hiện tại.

## Các giải pháp thay thế của bên thứ ba

{{% thirdparty-content %}}

Các giải pháp thay thế khác để thực thi security profile đang được phát triển trong hệ sinh thái
Kubernetes:

- [Kubewarden](https://github.com/kubewarden).
- [Kyverno](https://kyverno.io/policies/).
- [OPA Gatekeeper](https://github.com/open-policy-agent/gatekeeper).

Quyết định chọn giải pháp _tích hợp sẵn_ (ví dụ: PodSecurity admission controller) hay
công cụ của bên thứ ba hoàn toàn phụ thuộc vào hoàn cảnh của bạn. Khi đánh giá bất kỳ giải pháp nào,
độ tin cậy của chuỗi cung ứng của bạn là rất quan trọng. Suy cho cùng, dùng _bất kỳ_ cách tiếp cận nào ở trên
cũng tốt hơn là không làm gì.
