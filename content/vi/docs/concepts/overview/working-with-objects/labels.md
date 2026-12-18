---
title: Label và Selector
content_type: concept
weight: 40
---

<!-- overview -->

_Label_ là các cặp key/value được gắn vào các
{{< glossary_tooltip text="đối tượng" term_id="object" >}} chẳng hạn như Pod.
Label được dùng để chỉ định các thuộc tính định danh của đối tượng
có ý nghĩa và liên quan đến người dùng, nhưng không trực tiếp mang ngữ nghĩa
đối với hệ thống lõi. Label có thể được dùng để tổ chức và chọn ra các tập con của
đối tượng. Label có thể được gắn vào đối tượng tại thời điểm tạo và sau đó được
thêm mới cũng như chỉnh sửa bất cứ lúc nào. Mỗi đối tượng có thể định nghĩa một tập các label key/value.
Mỗi Key phải là duy nhất đối với một đối tượng cụ thể.

```json
"metadata": {
  "labels": {
    "key1" : "value1",
    "key2" : "value2"
  }
}
```

Label cho phép truy vấn và theo dõi (watch) hiệu quả, đồng thời rất lý tưởng để sử dụng trong UI
và CLI. Các thông tin không mang tính định danh nên được ghi lại bằng
[annotation](/docs/concepts/overview/working-with-objects/annotations/).

<!-- body -->

## Động lực {#motivation}

Label cho phép người dùng ánh xạ các cấu trúc tổ chức của riêng họ lên các đối tượng hệ thống
theo cách liên kết lỏng, mà không yêu cầu client phải lưu trữ các ánh xạ này.

Các triển khai dịch vụ và pipeline xử lý theo lô thường là các thực thể đa chiều
(ví dụ: nhiều phân vùng hoặc triển khai, nhiều nhánh phát hành, nhiều tầng,
nhiều micro-service trong mỗi tầng). Việc quản lý thường đòi hỏi các thao tác cắt ngang nhiều chiều,
điều vốn phá vỡ tính đóng gói của các biểu diễn phân cấp chặt chẽ, đặc biệt là các cấu trúc phân cấp cứng nhắc
do hạ tầng quyết định thay vì do người dùng.

Ví dụ về label:

* `"release" : "stable"`, `"release" : "canary"`
* `"environment" : "dev"`, `"environment" : "qa"`, `"environment" : "production"`
* `"tier" : "frontend"`, `"tier" : "backend"`, `"tier" : "cache"`
* `"partition" : "customerA"`, `"partition" : "customerB"`
* `"track" : "daily"`, `"track" : "weekly"`

Đây là các ví dụ về
[label thường dùng](/docs/concepts/overview/working-with-objects/common-labels/);
bạn hoàn toàn tự do phát triển quy ước của riêng mình.
Hãy nhớ rằng Key của label phải là duy nhất đối với một đối tượng cụ thể.

## Cú pháp và tập ký tự {#syntax-and-character-set}

_Label_ là các cặp key/value. Key của label hợp lệ gồm hai phân đoạn: một
tiền tố (prefix) tùy chọn và tên (name), được phân tách bằng dấu gạch chéo (`/`). Phân đoạn tên là bắt buộc và
phải dài tối đa 63 ký tự, bắt đầu và kết thúc bằng một ký tự chữ hoặc số
(`[a-z0-9A-Z]`) với dấu gạch ngang (`-`), dấu gạch dưới (`_`), dấu chấm (`.`)
và ký tự chữ hoặc số ở giữa. Tiền tố là tùy chọn. Nếu được chỉ định, tiền tố
phải là một DNS subdomain: một chuỗi các nhãn DNS phân tách bằng dấu chấm (`.`),
tổng độ dài không quá 253 ký tự, theo sau là dấu gạch chéo (`/`).

Nếu tiền tố bị bỏ qua, Key của label được mặc định là riêng tư của người dùng.
Các thành phần hệ thống tự động (ví dụ `kube-scheduler`, `kube-controller-manager`,
`kube-apiserver`, `kubectl` hoặc các công cụ tự động hóa bên thứ ba khác) khi thêm label
vào đối tượng của người dùng cuối bắt buộc phải chỉ định tiền tố.

Các tiền tố `kubernetes.io/` và `k8s.io/` được
[dành riêng](/docs/reference/labels-annotations-taints/) cho các thành phần lõi của Kubernetes.

Giá trị label hợp lệ:

* phải dài tối đa 63 ký tự (có thể rỗng),
* trừ khi rỗng, phải bắt đầu và kết thúc bằng một ký tự chữ hoặc số (`[a-z0-9A-Z]`),
* có thể chứa dấu gạch ngang (`-`), dấu gạch dưới (`_`), dấu chấm (`.`) và ký tự chữ hoặc số ở giữa.

Ví dụ, dưới đây là manifest cho một Pod có hai label
`environment: production` và `app: nginx`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: label-demo
  labels:
    environment: production
    app: nginx
spec:
  containers:
  - name: nginx
    image: nginx:1.14.2
    ports:
    - containerPort: 80
```

## Label selector {#label-selectors}

Khác với [tên và UID](/docs/concepts/overview/working-with-objects/names/), label
không cung cấp tính duy nhất. Nhìn chung, nhiều đối tượng sẽ mang (các) label giống nhau.

Thông qua _label selector_, client/người dùng có thể xác định một tập các đối tượng.
Label selector là cơ chế nhóm cốt lõi trong Kubernetes.

API hiện hỗ trợ hai loại selector: _dựa trên so sánh bằng (equality-based)_ và _dựa trên tập hợp (set-based)_.
Một label selector có thể gồm nhiều _điều kiện yêu cầu (requirement)_ được phân tách bằng dấu phẩy.
Trong trường hợp có nhiều điều kiện, tất cả đều phải được thỏa mãn nên dấu phẩy đóng vai trò
như toán tử logic _AND_ (`&&`).

Ngữ nghĩa của selector rỗng hoặc không được chỉ định phụ thuộc vào ngữ cảnh,
và các loại API sử dụng selector cần ghi rõ tính hợp lệ cũng như ý nghĩa của
chúng.

{{< note >}}
Đối với một số loại API, chẳng hạn ReplicaSet, label selector của hai thực thể không được
chồng chéo nhau trong cùng một namespace, nếu không controller có thể coi đó là các chỉ thị
xung đột và không xác định được số lượng bản sao cần có.
{{< /note >}}

{{< caution >}}
Đối với cả điều kiện equality-based và set-based, không có toán tử logic _OR_ (`||`).
Hãy đảm bảo các câu lệnh lọc của bạn được cấu trúc phù hợp.
{{< /caution >}}

### Điều kiện _Equality-based_ {#equality-based-requirement}

Các điều kiện dựa trên _bằng (equality)_ hoặc _không bằng (inequality)_ cho phép lọc theo key và value của label.
Các đối tượng khớp phải thỏa mãn tất cả các ràng buộc label được chỉ định, mặc dù chúng cũng có thể
có thêm các label khác. Ba loại toán tử được chấp nhận là `=`, `==`, `!=`.
Hai toán tử đầu tiên biểu diễn _bằng_ (và đồng nghĩa nhau), trong khi toán tử cuối biểu diễn _không bằng_.
Ví dụ:

```
environment = production
tier != frontend
```

Điều kiện đầu tiên chọn tất cả các tài nguyên có key bằng `environment` và value bằng `production`.
Điều kiện thứ hai chọn tất cả các tài nguyên có key bằng `tier` và value khác `frontend`,
cùng với tất cả các tài nguyên không có label nào mang key `tier`. Bạn có thể lọc các tài nguyên thuộc `production`
nhưng loại trừ `frontend` bằng toán tử dấu phẩy: `environment=production,tier!=frontend`

Một trường hợp sử dụng cho điều kiện label equality-based là để Pod chỉ định
tiêu chí chọn node. Ví dụ, Pod mẫu dưới đây chọn các node nơi
label `accelerator` tồn tại và được gán giá trị `nvidia-tesla-p100`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: cuda-test
spec:
  containers:
    - name: cuda-test
      image: "registry.k8s.io/cuda-vector-add:v0.1"
      resources:
        limits:
          nvidia.com/gpu: 1
  nodeSelector:
    accelerator: nvidia-tesla-p100
```

### Điều kiện _Set-based_ {#set-based-requirement}

Các điều kiện label _set-based_ cho phép lọc các key theo một tập giá trị.
Ba loại toán tử được hỗ trợ: `in`, `notin` và `exists` (chỉ kiểm tra định danh key).
Ví dụ:

```
environment in (production, qa)
tier notin (frontend, backend)
partition
!partition
```

- Ví dụ đầu tiên chọn tất cả các tài nguyên có key bằng `environment` và value
  bằng `production` hoặc `qa`.
- Ví dụ thứ hai chọn tất cả các tài nguyên có key bằng `tier` và value khác
  `frontend` và `backend`, cùng với tất cả các tài nguyên không có label nào mang key `tier`.
- Ví dụ thứ ba chọn tất cả các tài nguyên có chứa label với key `partition`;
  không kiểm tra giá trị.
- Ví dụ thứ tư chọn tất cả các tài nguyên không có label với key `partition`;
  không kiểm tra giá trị.

Tương tự, dấu phẩy đóng vai trò là toán tử _AND_. Vì vậy việc lọc các tài nguyên
có key `partition` (bất kể giá trị) và có `environment` khác
`qa` có thể thực hiện bằng `partition,environment notin (qa)`.
Label selector _set-based_ là dạng tổng quát của equality-based vì
`environment=production` tương đương với `environment in (production)`;
tương tự đối với `!=` và `notin`.

Các điều kiện _set-based_ có thể kết hợp với các điều kiện _equality-based_.
Ví dụ: `partition in (customerA, customerB),environment!=qa`.

## API {#api}

### Lọc khi LIST và WATCH {#list-and-watch-filtering}

Đối với các thao tác **list** và **watch**, bạn có thể chỉ định label selector để lọc tập đối tượng
trả về; bạn chỉ định bộ lọc thông qua tham số truy vấn (query parameter).
(Để tìm hiểu chi tiết về watch trong Kubernetes, đọc
[phát hiện thay đổi hiệu quả](/docs/reference/using-api/api-concepts/#efficient-detection-of-changes)).
Cả hai loại điều kiện đều được phép
(trình bày ở đây theo đúng dạng xuất hiện trong chuỗi truy vấn URL):

* Điều kiện _equality-based_: `?labelSelector=environment%3Dproduction,tier%3Dfrontend`
* Điều kiện _set-based_: `?labelSelector=environment+in+%28production%2Cqa%29%2Ctier+in+%28frontend%29`

Cả hai kiểu label selector đều có thể dùng để list hoặc watch tài nguyên qua một REST client.
Ví dụ, khi gửi yêu cầu tới `apiserver` bằng `kubectl` và dùng kiểu _equality-based_, bạn có thể viết:

```shell
kubectl get pods -l environment=production,tier=frontend
```

hoặc dùng các điều kiện _set-based_:

```shell
kubectl get pods -l 'environment in (production),tier in (frontend)'
```

Như đã đề cập, các điều kiện _set-based_ có khả năng biểu đạt mạnh hơn.
Ví dụ, chúng có thể thực hiện toán tử _OR_ trên các giá trị:

```shell
kubectl get pods -l 'environment in (production, qa)'
```

hoặc giới hạn khớp phủ định thông qua toán tử _notin_:

```shell
kubectl get pods -l 'environment,environment notin (frontend)'
```

### Tham chiếu tập hợp trong các đối tượng API {#set-references-in-api-objects}

Một số đối tượng Kubernetes, chẳng hạn [`Service`](/docs/concepts/services-networking/service/)
và [`ReplicationController`](/docs/concepts/workloads/controllers/replicationcontroller/),
cũng sử dụng label selector để chỉ định tập các tài nguyên khác, chẳng hạn
[Pod](/docs/concepts/workloads/pods/).

#### Service và ReplicationController {#service-and-replicationcontroller}

Tập các Pod mà một `Service` nhắm tới được định nghĩa bằng một label selector.
Tương tự, tập các Pod mà một `ReplicationController` cần
quản lý cũng được định nghĩa bằng một label selector.

Label selector cho cả hai đối tượng này được định nghĩa trong tệp `json` hoặc `yaml` bằng map,
và chỉ hỗ trợ selector điều kiện _equality-based_:

```json
"selector": {
    "component" : "redis",
}
```

hoặc

```yaml
selector:
  component: redis
```

Selector này (tương ứng ở định dạng `json` hoặc `yaml`) tương đương với
`component=redis` hoặc `component in (redis)`.

#### Các tài nguyên hỗ trợ điều kiện set-based {#resources-that-support-set-based-requirements}

Các tài nguyên mới hơn, chẳng hạn [`Job`](/docs/concepts/workloads/controllers/job/),
[`Deployment`](/docs/concepts/workloads/controllers/deployment/),
[`ReplicaSet`](/docs/concepts/workloads/controllers/replicaset/) và
[`DaemonSet`](/docs/concepts/workloads/controllers/daemonset/),
hỗ trợ cả các điều kiện _set-based_.

```yaml
selector:
  matchLabels:
    component: redis
  matchExpressions:
    - { key: tier, operator: In, values: [cache] }
    - { key: environment, operator: NotIn, values: [dev] }
```

`matchLabels` là một map gồm các cặp `{key,value}`. Một cặp `{key,value}` duy nhất trong
map `matchLabels` tương đương với một phần tử của `matchExpressions` có trường `key`
là "key", `operator` là "In" và mảng `values` chỉ chứa "value".
`matchExpressions` là một danh sách các điều kiện pod selector. Các toán tử hợp lệ bao gồm
In, NotIn, Exists và DoesNotExist. Tập `values` phải không rỗng đối với
In và NotIn. Tất cả các điều kiện từ cả `matchLabels` và `matchExpressions`
đều được kết hợp bằng phép AND -- tất cả phải được thỏa mãn để khớp.

#### Chọn tập các node {#selecting-sets-of-nodes}

Một trường hợp sử dụng của việc chọn theo label là giới hạn tập các node mà
một Pod có thể được lập lịch lên đó. Xem tài liệu về
[chọn node](/docs/concepts/scheduling-eviction/assign-pod-node/) để biết thêm thông tin.

## Sử dụng label hiệu quả {#using-labels-effectively}

Bạn có thể gắn một label duy nhất vào bất kỳ tài nguyên nào, nhưng đây không phải lúc nào cũng là
thực hành tốt nhất. Có nhiều tình huống cần sử dụng nhiều label để
phân biệt các tập tài nguyên với nhau.

Ví dụ, các ứng dụng khác nhau sẽ dùng các giá trị khác nhau cho label `app`, nhưng một
ứng dụng nhiều tầng, chẳng hạn [ví dụ guestbook](https://github.com/kubernetes/examples/tree/master/web/guestbook/),
còn cần phân biệt thêm từng tầng.

Trong các ví dụ dưới đây, label `app` được đưa vào để thuận tiện cho các truy vấn thủ công
và cách dùng CLI đơn giản. Label `app.kubernetes.io/name` tuân theo quy ước gắn label khuyến nghị của Kubernetes
và phù hợp hơn cho công cụ và tự động hóa.

Tầng frontend có thể mang các label sau:

```yaml
labels:
  app: guestbook
  app.kubernetes.io/name: guestbook
  tier: frontend
```

trong khi Redis master và replica sẽ có các label `tier` khác nhau, và thậm chí có thể có thêm
một label `role`:

```yaml
labels:
  app: guestbook
  app.kubernetes.io/name: guestbook
  tier: backend
  role: master
```

và

```yaml
labels:
  app: guestbook
  app.kubernetes.io/name: guestbook
  tier: backend
  role: replica
```

Các label cho phép cắt lớp và phân loại tài nguyên theo bất kỳ chiều nào được chỉ định bởi một label:

```shell
kubectl apply -f examples/guestbook/all-in-one/guestbook-all-in-one.yaml
kubectl get pods -Lapp -Ltier -Lrole
```

```none
NAME                           READY  STATUS    RESTARTS   AGE   APP         TIER       ROLE
guestbook-fe-4nlpb             1/1    Running   0          1m    guestbook   frontend   <none>
guestbook-fe-ght6d             1/1    Running   0          1m    guestbook   frontend   <none>
guestbook-fe-jpy62             1/1    Running   0          1m    guestbook   frontend   <none>
guestbook-redis-master-5pg3b   1/1    Running   0          1m    guestbook   backend    master
guestbook-redis-replica-2q2yf  1/1    Running   0          1m    guestbook   backend    replica
guestbook-redis-replica-qgazl  1/1    Running   0          1m    guestbook   backend    replica
my-nginx-divi2                 1/1    Running   0          29m   nginx       <none>     <none>
my-nginx-o0ef1                 1/1    Running   0          29m   nginx       <none>     <none>
```

```shell
kubectl get pods -lapp=guestbook,role=replica
```

```none
NAME                           READY  STATUS   RESTARTS  AGE
guestbook-redis-replica-2q2yf  1/1    Running  0         3m
guestbook-redis-replica-qgazl  1/1    Running  0         3m
```

## Cập nhật label {#updating-labels}

Đôi khi bạn có thể muốn gắn lại label cho các Pod và tài nguyên hiện có trước khi tạo
tài nguyên mới. Việc này có thể thực hiện bằng `kubectl label`.
Ví dụ, nếu bạn muốn gắn label cho tất cả các Pod NGINX của mình là tầng frontend, hãy chạy:

```shell
kubectl label pods -l app=nginx tier=fe
```

```none
pod/my-nginx-2035384211-j5fhi labeled
pod/my-nginx-2035384211-u2c7e labeled
pod/my-nginx-2035384211-u3t6x labeled
```

Lệnh này trước tiên lọc tất cả các Pod có label "app=nginx", sau đó gắn cho chúng label "tier=fe".
Để xem các Pod bạn đã gắn label, chạy:

```shell
kubectl get pods -l app=nginx -L tier
```

```none
NAME                        READY     STATUS    RESTARTS   AGE       TIER
my-nginx-2035384211-j5fhi   1/1       Running   0          23m       fe
my-nginx-2035384211-u2c7e   1/1       Running   0          23m       fe
my-nginx-2035384211-u3t6x   1/1       Running   0          23m       fe
```

Lệnh này xuất ra tất cả các Pod "app=nginx", kèm thêm một cột label hiển thị `tier` của các Pod
(được chỉ định bằng `-L` hoặc `--label-columns`).

Để biết thêm thông tin, vui lòng xem [kubectl label](/docs/reference/generated/kubectl/kubectl-commands/#label).

## {{% heading "whatsnext" %}}

- Tìm hiểu cách [thêm label vào một node](/docs/tasks/configure-pod-container/assign-pods-nodes/#add-a-label-to-a-node)
- Tra cứu [Các Label, Annotation và Taint phổ biến](/docs/reference/labels-annotations-taints/)
- Xem [Các label được khuyến nghị](/docs/concepts/overview/working-with-objects/common-labels/)
- [Thực thi Pod Security Standards bằng Namespace Label](/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/)
- Đọc bài blog về [Viết một Controller cho Pod Label](/blog/2021/06/21/writing-a-controller-for-pod-labels/)
