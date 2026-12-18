---
title: Field Selector
content_type: concept
weight: 70
---

_Field selector_ cho phép bạn chọn các {{< glossary_tooltip text="đối tượng" term_id="object" >}} Kubernetes dựa trên
giá trị của một hoặc nhiều trường tài nguyên. Dưới đây là một số ví dụ về truy vấn field selector:

* `metadata.name=my-service`
* `metadata.namespace!=default`
* `status.phase=Pending`

Lệnh `kubectl` này chọn tất cả các Pod có giá trị trường [`status.phase`](/docs/concepts/workloads/pods/pod-lifecycle/#pod-phase) là `Running`:

```shell
kubectl get pods --field-selector status.phase=Running
```

{{< note >}}
Về bản chất, field selector là các *bộ lọc* tài nguyên. Theo mặc định, không có selector/bộ lọc nào được áp dụng, nghĩa là tất cả tài nguyên thuộc loại được chỉ định đều được chọn. Điều này khiến hai truy vấn `kubectl` là `kubectl get pods` và `kubectl get pods --field-selector ""` tương đương nhau.
{{< /note >}}

## Các trường được hỗ trợ {#supported-fields}

Các field selector được hỗ trợ khác nhau tùy theo loại tài nguyên Kubernetes. Mọi loại tài nguyên đều hỗ trợ hai trường `metadata.name` và `metadata.namespace`. Sử dụng các field selector không được hỗ trợ sẽ gây ra lỗi. Ví dụ:

```shell
kubectl get ingress --field-selector foo.bar=baz
```
```
Error from server (BadRequest): Unable to find "ingresses" that match label selector "", field selector "foo.bar=baz": "foo.bar" is not a known field selector: only "metadata.name", "metadata.namespace"
```

### Danh sách các trường được hỗ trợ {#list-of-supported-fields}

| Kind                      | Các trường                                                                                                                                                                                                                                                      |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Pod                       | `spec.nodeName`<br>`spec.restartPolicy`<br>`spec.schedulerName`<br>`spec.serviceAccountName`<br>`spec.hostNetwork`<br>`status.phase`<br>`status.podIP`<br>`status.podIPs`<br>`status.nominatedNodeName`                                                         |
| Event                     | `involvedObject.kind`<br>`involvedObject.namespace`<br>`involvedObject.name`<br>`involvedObject.uid`<br>`involvedObject.apiVersion`<br>`involvedObject.resourceVersion`<br>`involvedObject.fieldPath`<br>`reason`<br>`reportingComponent`<br>`source`<br>`type` |
| Secret                    | `type`                                                                                                                                                                                                                                                          |
| Service                   | `spec.clusterIP`<br>`spec.type`                                                                                                                                                                                                                                 |
| Namespace                 | `status.phase`                                                                                                                                                                                                                                                  |
| ReplicaSet                | `status.replicas`                                                                                                                                                                                                                                               |
| ReplicationController     | `status.replicas`                                                                                                                                                                                                                                               |
| Job                       | `status.successful`                                                                                                                                                                                                                                             |
| Node                      | `spec.unschedulable`                                                                                                                                                                                                                                            |
| CertificateSigningRequest | `spec.signerName`                                                                                                                                                                                                                                               |

### Các trường của custom resource {#custom-resources-fields}

Tất cả các loại custom resource đều hỗ trợ hai trường `metadata.name` và `metadata.namespace`.

Ngoài ra, trường `spec.versions[*].selectableFields` của một {{< glossary_tooltip term_id="CustomResourceDefinition" text="CustomResourceDefinition" >}}
khai báo những trường khác nào trong một custom resource có thể được dùng trong field selector. Xem [các trường có thể chọn cho custom resource](/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#crd-selectable-fields)
để biết thêm thông tin về cách sử dụng field selector với CustomResourceDefinition.

## Các toán tử được hỗ trợ {#supported-operators}

Bạn có thể sử dụng các toán tử `=`, `==` và `!=` với field selector (`=` và `==` có nghĩa giống nhau). Ví dụ, lệnh `kubectl` này chọn tất cả các Kubernetes Service không nằm trong namespace `default`:

```shell
kubectl get services  --all-namespaces --field-selector metadata.namespace!=default
```
{{< note >}}
[Các toán tử set-based](/docs/concepts/overview/working-with-objects/labels/#set-based-requirement)
(`in`, `notin`, `exists`) không được hỗ trợ cho field selector.
{{< /note >}}

## Chuỗi selector {#chained-selectors}

Giống như [label](/docs/concepts/overview/working-with-objects/labels) và các selector khác, field selector có thể được nối chuỗi với nhau thành một danh sách phân tách bằng dấu phẩy. Lệnh `kubectl` này chọn tất cả các Pod có `status.phase` khác `Running` và trường `spec.restartPolicy` bằng `Always`:

```shell
kubectl get pods --field-selector=status.phase!=Running,spec.restartPolicy=Always
```

## Nhiều loại tài nguyên {#multiple-resource-types}

Bạn có thể dùng field selector trên nhiều loại tài nguyên cùng lúc. Lệnh `kubectl` này chọn tất cả các StatefulSet và Service không nằm trong namespace `default`:

```shell
kubectl get statefulsets,services --all-namespaces --field-selector metadata.namespace!=default
```
