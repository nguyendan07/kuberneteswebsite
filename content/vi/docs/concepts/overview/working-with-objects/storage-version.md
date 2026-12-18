---
title: Phiên bản lưu trữ (Storage Version)
content_type: concept
weight: 110
---

<!-- overview -->
Kubernetes API server lưu trữ các đối tượng dựa trên một kho lưu trữ nền tảng tương thích
etcd (thường thì kho lưu trữ nền tảng chính là etcd). Mỗi đối tượng được tuần tự hóa
bằng một phiên bản cụ thể của loại API đó; ví dụ, biểu diễn v1
của một ConfigMap. Kubernetes sử dụng thuật ngữ _phiên bản lưu trữ (storage version)_ để mô tả cách một
đối tượng được lưu trong cluster của bạn.

Kubernetes API cũng dựa vào chuyển đổi tự động; ví dụ, nếu bạn có
một HorizontalPodAutoscaler, bạn có thể tương tác với
HorizontalPodAutoscaler đó bằng bất kỳ sự kết hợp nào giữa phiên bản v1 và v2 của
HorizontalPodAutoscaler API. Kubernetes chịu trách nhiệm chuyển đổi từng lời gọi API
để các client không thấy phiên bản nào thực sự được tuần tự hóa.

Đối với quản trị viên cluster, storage version của đối tượng là một khái niệm quan trọng cần
hiểu vì nó là thứ liên kết biểu diễn API của đối tượng với
cách mã hóa thực tế trong backend lưu trữ. Điều này có thể rất quan trọng khi
các bản mã hóa nhị phân nền tảng của đối tượng có ý nghĩa thực tế, chẳng hạn khi mã hóa dữ liệu lúc nghỉ (encryption at rest)
hoặc khi API bị deprecated.

Cùng một API có thể có nhiều storage version mà API Server sau đó có thể
chuyển đổi sang một schema đối tượng. Một đối tượng đơn lẻ thuộc tài nguyên đó tại bất kỳ thời điểm nào
chỉ có thể có duy nhất một storage version. Điều này có nghĩa là API Server
nhận biết được các bản mã hóa nhị phân của đối tượng và có khả năng chuyển đổi linh hoạt giữa tất cả
các phiên bản được lưu trữ sang biểu diễn API của đối tượng.

Phiên bản của một đối tượng hoàn toàn tách biệt với storage version. Ví dụ,
một đối tượng API `v1alpha1` và `v1beta1` cho cùng một tài nguyên sẽ được
mã hóa giống nhau trong bộ lưu trữ miễn là storage version chưa được cập nhật
giữa hai đối tượng đó.

<!-- body -->

## Ánh xạ storage version tới tài nguyên {#storage-version-to-resource-mapping}

Mỗi tài nguyên sẽ có 1 storage version đang hoạt động tại bất kỳ thời điểm nào, nghĩa là
bất kỳ thao tác ghi nào lên một đối tượng sẽ lưu đối tượng ở storage version đó. Tuy nhiên,
storage version có thể được cập nhật, dẫn đến việc các đối tượng có thể được lưu trữ
ở các phiên bản khác nhau. Một đối tượng tại bất kỳ thời điểm nào chỉ được lưu ở duy nhất một storage version.

Các thao tác đọc từ API Server sẽ chuyển đổi dữ liệu đã lưu sang biểu diễn API
của đối tượng. Điều này khiến các storage version cũ có thể tồn tại vô thời hạn
miễn là không có cập nhật nào xảy ra với đối tượng. Ngược lại, các thao tác ghi sẽ
chuyển đổi đối tượng đã lưu sang biểu diễn mới khi cập nhật.

## Storage version cho custom resource {#CustomResourceDefinition-storage-version}

[Custom
resource](/docs/concepts/extend-kubernetes/api-extension/custom-resources/#storage) được
định nghĩa động, và do đó khác với các loại tích hợp sẵn của Kubernetes ở
storage version của chúng. Các đối tượng tích hợp sẵn thường có mã hóa lưu trữ được
định nghĩa tách biệt với các kiểu API của chúng, nơi đối tượng được lưu đóng vai trò làm trung tâm (hub)
và phiên bản cụ thể của tài nguyên không quan trọng ngoài việc là một
trường trong schema đối tượng.

Tuy nhiên, đối với custom resource, một phiên bản nhất định của tài nguyên bắt buộc phải được đặt làm
storage version. Schema được định nghĩa bởi phiên bản cụ thể đó của custom
resource sẽ được dùng làm mã hóa của tài nguyên ở tầng lưu trữ. Xem
[bộ tính năng CRD nâng cao](/docs/concepts/extend-kubernetes/api-extension/custom-resources/#advanced-features-and-flexibility)
để biết thông tin chi tiết hơn về thiết lập API và đánh phiên bản.

Ví dụ, hãy xem CustomResourceDefinition sau cho _crontabs_:

```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: crontabs.example.com
spec:
  group: example.com
  # danh sách các phiên bản được CustomResourceDefinition này hỗ trợ
  versions:
  - name: v1beta1
    # Mỗi phiên bản có thể được bật/tắt bằng cờ Served.
    served: true
    # Một và chỉ một phiên bản phải được đánh dấu là storage version.
    storage: true
    schema:
      openAPIV3Schema:
        type: object
        properties:
          host:
            type: string
          port:
            type: string
  - name: v1
    served: true
    storage: false
    schema:
      openAPIV3Schema:
        type: object
        properties:
          host:
            type: string
          port:
            type: string
          time:
            type: string
  conversion:
    strategy: None
  scope: Namespaced
  names:
    plural: crontabs
    singular: crontab
    kind: CronTab
    shortNames:
    - ct
```

Định nghĩa API `v1beta1` được dùng làm storage version, nghĩa là mọi
thao tác cập nhật hoặc tạo mới `crontabs` sẽ được lưu trữ với schema đối tượng của
API `v1beta1`. Trong trường hợp này, điều đó thực tế có nghĩa là đối tượng API `v1`
sẽ không bao giờ có thể lưu trường `time` vì nó không nằm trong
định nghĩa lưu trữ. Schema này được dùng ở tầng lưu trữ làm bản mã hóa nhị phân
của chính đối tượng đó. Việc cố gắng đặt hai phiên bản cùng làm phiên bản lưu trữ
tại cùng một thời điểm bị coi là không hợp lệ, vì điều đó có nghĩa là hai lược đồ dữ liệu
sẽ cùng được coi là các cách hợp lệ để lưu trữ đối tượng tại cùng một thời điểm.

Khi chỉnh sửa phiên bản được dùng để lưu trữ, phiên bản API đó
sẽ được dùng để lưu bất kỳ CR nào được tạo mới hoặc cập nhật. Việc watch hoặc get đối tượng
chỉ chuyển đổi đối tượng từ storage version cũ sang chứ không làm thay đổi đối tượng.
Chỉ có thao tác cập nhật hoặc tạo mới mới có tác dụng và sử dụng storage version vừa được định nghĩa.

## Storage version liên quan thế nào tới mã hóa dữ liệu lúc nghỉ {#how-storage-versions-are-relevant-to-encryption-at-rest}

Có các công cụ để [mã hóa bộ lưu trữ lúc nghỉ (encryption at rest)](/docs/tasks/administer-cluster/kms-provider/) của một cluster, đặc biệt
cho các secret của cluster. Điều này bổ sung thêm một lớp bảo vệ chống rò rỉ dữ liệu
vì dữ liệu thực tế được lưu trong cluster đã được mã hóa. Điều này
có nghĩa là API Server thực sự đang giải mã dữ liệu khi truy xuất chúng
từ bộ lưu trữ. APIServer bắt buộc phải có khóa cho
storage version đó để có thể giải mã đối tượng một cách chính xác.

Trong trường hợp này, storage version còn nhiều hơn chỉ là bản mã hóa nhị phân của
đối tượng. Miễn là những gì được lưu có thể được chuyển đổi bằng cách nào đó sang đối tượng API,
nó có thể được dùng làm một storage version.

## Di chuyển sang một storage version khác {#migrating-to-a-different-storage-version}

Nhiều storage version cho cùng một tài nguyên có thể gây ra vấn đề cho quản trị viên
cluster. Quản trị viên cluster không thể gỡ bỏ các phiên bản API cũ
của CRD có thể không còn được hỗ trợ cho đến khi chắc chắn rằng tất cả các đối tượng không
còn sử dụng storage version gắn với phiên bản đó nữa. Với số lượng lớn
đối tượng và góc nhìn không minh bạch về việc đối tượng nào đã mới và đối tượng nào vẫn đang
được lưu bằng storage version cũ, rất khó biết khi nào một phiên bản có thể
được gỡ bỏ an toàn. Nếu một phiên bản bị gỡ bỏ quá sớm, điều đó có thể dẫn đến việc không thể
đọc đối tượng đó hoàn toàn.

Một vấn đề quan trọng khác là việc sử dụng các khóa mã hóa như đã nêu ở phần
trên. Vì một tài nguyên phải được ghi hoạt động để cập nhật storage version,
khi thực hiện luân chuyển khóa (key rotation), cả khóa mã hóa cũ lẫn khóa mã hóa mới
đều phải tiếp tục được sử dụng cho đến khi quản trị viên chắc chắn rằng tất cả các đối tượng đã được
ghi lại ít nhất một lần. Điều này vừa gây rủi ro bảo mật vừa gây bất tiện khi vận hành,
vì một khóa không thể bị gỡ bỏ hoàn toàn khỏi việc sử dụng cho đến lúc đó.

Xem [di chuyển storage version](/docs/tasks/manage-kubernetes-objects/storage-version-migration) để biết
các ví dụ về cách chạy di chuyển nhằm đảm bảo tất cả các đối tượng đều sử dụng
storage version mới hơn mà không cần can thiệp thủ công.
