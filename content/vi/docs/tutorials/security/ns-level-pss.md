---
title: Áp dụng Pod Security Standards ở cấp độ Namespace
content_type: tutorial
weight: 20
---

{{% alert title="Lưu ý" %}}
Hướng dẫn này chỉ áp dụng cho các cluster mới.
{{% /alert %}}

Pod Security Admission là một admission controller áp dụng
[Pod Security Standards](/docs/concepts/security/pod-security-standards/)
khi các Pod được tạo. Đây là tính năng đã đạt mức ổn định (GA) từ phiên bản v1.25.
Trong hướng dẫn này, bạn sẽ thực thi (enforce) tiêu chuẩn `baseline` của Pod Security Standards,
trên từng namespace một.

Bạn cũng có thể áp dụng Pod Security Standards cho nhiều namespace cùng lúc ở cấp độ
cluster. Để xem hướng dẫn, hãy tham khảo
[Áp dụng Pod Security Standards ở cấp độ cluster](/docs/tutorials/security/cluster-level-pss/).

## {{% heading "prerequisites" %}}

Cài đặt các công cụ sau trên máy trạm của bạn:

- [kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation)
- [kubectl](/docs/tasks/tools/)

## Tạo cluster

1. Tạo một cluster `kind` như sau:

   ```shell
   kind create cluster --name psa-ns-level
   ```

   Kết quả đầu ra tương tự như sau:

   ```
   Creating cluster "psa-ns-level" ...
    ✓ Ensuring node image (kindest/node:v{{< skew currentPatchVersion >}}) 🖼 
    ✓ Preparing nodes 📦  
    ✓ Writing configuration 📜 
    ✓ Starting control-plane 🕹️ 
    ✓ Installing CNI 🔌 
    ✓ Installing StorageClass 💾 
   Set kubectl context to "kind-psa-ns-level"
   You can now use your cluster with:
    
   kubectl cluster-info --context kind-psa-ns-level
    
   Not sure what to do next? 😅  Check out https://kind.sigs.k8s.io/docs/user/quick-start/
   ```

1. Đặt context của kubectl sang cluster mới:

   ```shell
   kubectl cluster-info --context kind-psa-ns-level
   ```
   Kết quả đầu ra tương tự như sau:

   ```
   Kubernetes control plane is running at https://127.0.0.1:50996
   CoreDNS is running at https://127.0.0.1:50996/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
    
   To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.
   ```

## Tạo một namespace

Tạo một namespace mới có tên là `example`:

```shell
kubectl create ns example
```

Kết quả đầu ra tương tự như sau:

```
namespace/example created
```

## Bật kiểm tra Pod Security Standards cho namespace đó

1. Bật Pod Security Standards trên namespace này bằng các label được hỗ trợ bởi
   Pod Security Admission tích hợp sẵn. Trong bước này, bạn sẽ cấu hình một bước kiểm tra để
   cảnh báo (warn) về các Pod không đáp ứng phiên bản mới nhất của tiêu chuẩn _baseline_
   trong Pod Security Standards.

   ```shell
   kubectl label --overwrite ns example \
      pod-security.kubernetes.io/warn=baseline \
      pod-security.kubernetes.io/warn-version=latest
   ```

2. Bạn có thể cấu hình nhiều bước kiểm tra Pod Security Standards trên bất kỳ namespace nào bằng cách sử dụng các label.
   Lệnh sau sẽ `enforce` tiêu chuẩn `baseline` của Pod Security Standards, đồng thời
   `warn` và `audit` đối với tiêu chuẩn `restricted` của Pod Security Standards theo phiên bản mới nhất
   (giá trị mặc định)

   ```shell
   kubectl label --overwrite ns example \
     pod-security.kubernetes.io/enforce=baseline \
     pod-security.kubernetes.io/enforce-version=latest \
     pod-security.kubernetes.io/warn=restricted \
     pod-security.kubernetes.io/warn-version=latest \
     pod-security.kubernetes.io/audit=restricted \
     pod-security.kubernetes.io/audit-version=latest
   ```

## Xác minh việc thực thi Pod Security Standard

1. Tạo một Pod `baseline` trong namespace `example`:

   ```shell
   kubectl apply -n example -f https://k8s.io/examples/security/example-baseline-pod.yaml
   ```
   Pod khởi chạy thành công; kết quả đầu ra có kèm theo một cảnh báo. Ví dụ:

   ```
   Warning: would violate PodSecurity "restricted:latest": allowPrivilegeEscalation != false (container "nginx" must set securityContext.allowPrivilegeEscalation=false), unrestricted capabilities (container "nginx" must set securityContext.capabilities.drop=["ALL"]), runAsNonRoot != true (pod or container "nginx" must set securityContext.runAsNonRoot=true), seccompProfile (pod or container "nginx" must set securityContext.seccompProfile.type to "RuntimeDefault" or "Localhost")
   pod/nginx created
   ```

1. Tạo một Pod `baseline` trong namespace `default`:

   ```shell
   kubectl apply -n default -f https://k8s.io/examples/security/example-baseline-pod.yaml
   ```
   Kết quả đầu ra tương tự như sau:

   ```
   pod/nginx created
   ```

Các thiết lập thực thi và cảnh báo của Pod Security Standards chỉ được áp dụng
cho namespace `example`. Bạn có thể tạo cùng một Pod đó trong namespace `default`
mà không có cảnh báo nào.

## Dọn dẹp

Bây giờ hãy xóa cluster mà bạn đã tạo ở trên bằng cách chạy lệnh sau:

```shell
kind delete cluster --name psa-ns-level
```

## {{% heading "whatsnext" %}}

- Chạy một
  [shell script](/examples/security/kind-with-namespace-level-baseline-pod-security.sh)
  để thực hiện tất cả các bước trên cùng một lúc.

  1. Tạo cluster kind
  2. Tạo namespace mới
  3. Áp dụng tiêu chuẩn `baseline` của Pod Security Standards ở chế độ `enforce` đồng thời áp dụng
     tiêu chuẩn `restricted` của Pod Security Standards ở chế độ `warn` và `audit`.
  4. Tạo một Pod mới với các Pod Security Standards trên được áp dụng

- [Pod Security Admission](/docs/concepts/security/pod-security-admission/)
- [Pod Security Standards](/docs/concepts/security/pod-security-standards/)
- [Áp dụng Pod Security Standards ở cấp độ cluster](/docs/tutorials/security/cluster-level-pss/)
