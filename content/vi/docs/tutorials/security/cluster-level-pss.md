---
title: Áp dụng Pod Security Standards ở cấp độ Cluster
content_type: tutorial
weight: 10
---

{{% alert title="Lưu ý" %}}
Hướng dẫn này chỉ áp dụng cho các cluster mới.
{{% /alert %}}

Pod Security là một admission controller thực hiện kiểm tra dựa trên
[Pod Security Standards](/docs/concepts/security/pod-security-standards/) của Kubernetes khi các Pod mới được
tạo. Đây là tính năng đã đạt mức ổn định (GA) từ phiên bản v1.25.
Hướng dẫn này chỉ cho bạn cách thực thi (enforce) tiêu chuẩn `baseline` của Pod Security
Standards ở cấp độ cluster, áp dụng một cấu hình chuẩn
cho tất cả các namespace trong một cluster.

Để áp dụng Pod Security Standards cho các namespace cụ thể, hãy tham khảo
[Áp dụng Pod Security Standards ở cấp độ namespace](/docs/tutorials/security/ns-level-pss).

Nếu bạn đang chạy một phiên bản Kubernetes khác với v{{< skew currentVersion >}},
hãy kiểm tra tài liệu cho phiên bản đó.

## {{% heading "prerequisites" %}}

Cài đặt các công cụ sau trên máy trạm của bạn:

- [kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation)
- [kubectl](/docs/tasks/tools/)

Hướng dẫn này minh họa những gì bạn có thể cấu hình cho một cluster Kubernetes mà bạn toàn quyền
kiểm soát. Nếu bạn đang tìm hiểu cách cấu hình Pod Security Admission cho một cluster được quản lý (managed cluster)
nơi bạn không thể cấu hình control plane, hãy đọc
[Áp dụng Pod Security Standards ở cấp độ namespace](/docs/tutorials/security/ns-level-pss).

## Chọn Pod Security Standard phù hợp để áp dụng

[Pod Security Admission](/docs/concepts/security/pod-security-admission/)
cho phép bạn áp dụng các [Pod Security Standards](/docs/concepts/security/pod-security-standards/) tích hợp sẵn
với các chế độ sau: `enforce`, `audit`, và `warn`.

Để thu thập thông tin giúp bạn chọn các Pod Security Standards
phù hợp nhất với cấu hình của mình, hãy thực hiện các bước sau:

1. Tạo một cluster chưa áp dụng Pod Security Standards:

   ```shell
   kind create cluster --name psa-wo-cluster-pss
   ```
   Kết quả đầu ra tương tự như:
   ```
   Creating cluster "psa-wo-cluster-pss" ...
   ✓ Ensuring node image (kindest/node:v{{< skew currentPatchVersion >}}) 🖼
   ✓ Preparing nodes 📦
   ✓ Writing configuration 📜
   ✓ Starting control-plane 🕹️
   ✓ Installing CNI 🔌
   ✓ Installing StorageClass 💾
   Set kubectl context to "kind-psa-wo-cluster-pss"
   You can now use your cluster with:

   kubectl cluster-info --context kind-psa-wo-cluster-pss

   Thanks for using kind! 😊
   ```

1. Đặt context của kubectl sang cluster mới:

   ```shell
   kubectl cluster-info --context kind-psa-wo-cluster-pss
   ```
   Kết quả đầu ra tương tự như sau:

   ```
   Kubernetes control plane is running at https://127.0.0.1:61350

   CoreDNS is running at https://127.0.0.1:61350/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy

   To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.
   ```

1. Lấy danh sách các namespace trong cluster:

   ```shell
   kubectl get ns
   ```
   Kết quả đầu ra tương tự như sau:
   ```
   NAME                 STATUS   AGE
   default              Active   9m30s
   kube-node-lease      Active   9m32s
   kube-public          Active   9m32s
   kube-system          Active   9m32s
   local-path-storage   Active   9m26s
   ```

1. Sử dụng `--dry-run=server` để hiểu điều gì xảy ra khi các Pod Security Standards khác nhau
   được áp dụng:

   1. Privileged
      ```shell
      kubectl label --dry-run=server --overwrite ns --all \
      pod-security.kubernetes.io/enforce=privileged
      ```

      Kết quả đầu ra tương tự như:
      ```
      namespace/default labeled
      namespace/kube-node-lease labeled
      namespace/kube-public labeled
      namespace/kube-system labeled
      namespace/local-path-storage labeled
      ```
   2. Baseline
      ```shell
      kubectl label --dry-run=server --overwrite ns --all \
      pod-security.kubernetes.io/enforce=baseline
      ```

      Kết quả đầu ra tương tự như:
      ```
      namespace/default labeled
      namespace/kube-node-lease labeled
      namespace/kube-public labeled
      Warning: existing pods in namespace "kube-system" violate the new PodSecurity enforce level "baseline:latest"
      Warning: etcd-psa-wo-cluster-pss-control-plane (and 3 other pods): host namespaces, hostPath volumes
      Warning: kindnet-vzj42: non-default capabilities, host namespaces, hostPath volumes
      Warning: kube-proxy-m6hwf: host namespaces, hostPath volumes, privileged
      namespace/kube-system labeled
      namespace/local-path-storage labeled
      ```

   3. Restricted
      ```shell
      kubectl label --dry-run=server --overwrite ns --all \
      pod-security.kubernetes.io/enforce=restricted
      ```

      Kết quả đầu ra tương tự như:
      ```
      namespace/default labeled
      namespace/kube-node-lease labeled
      namespace/kube-public labeled
      Warning: existing pods in namespace "kube-system" violate the new PodSecurity enforce level "restricted:latest"
      Warning: coredns-7bb9c7b568-hsptc (and 1 other pod): unrestricted capabilities, runAsNonRoot != true, seccompProfile
      Warning: etcd-psa-wo-cluster-pss-control-plane (and 3 other pods): host namespaces, hostPath volumes, allowPrivilegeEscalation != false, unrestricted capabilities, restricted volume types, runAsNonRoot != true
      Warning: kindnet-vzj42: non-default capabilities, host namespaces, hostPath volumes, allowPrivilegeEscalation != false, unrestricted capabilities, restricted volume types, runAsNonRoot != true, seccompProfile
      Warning: kube-proxy-m6hwf: host namespaces, hostPath volumes, privileged, allowPrivilegeEscalation != false, unrestricted capabilities, restricted volume types, runAsNonRoot != true, seccompProfile
      namespace/kube-system labeled
      Warning: existing pods in namespace "local-path-storage" violate the new PodSecurity enforce level "restricted:latest"
      Warning: local-path-provisioner-d6d9f7ffc-lw9lh: allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
      namespace/local-path-storage labeled
      ```

Từ kết quả đầu ra trước đó, bạn sẽ thấy rằng việc áp dụng Pod Security Standard `privileged` không hiển thị cảnh báo nào
cho bất kỳ namespace nào. Tuy nhiên, cả hai tiêu chuẩn `baseline` và `restricted` đều có
cảnh báo, cụ thể là trong namespace `kube-system`.

## Thiết lập chế độ, phiên bản và tiêu chuẩn

Trong phần này, bạn áp dụng các Pod Security Standards sau với phiên bản `latest`:

* Tiêu chuẩn `baseline` ở chế độ `enforce`.
* Tiêu chuẩn `restricted` ở chế độ `warn` và `audit`.

Pod Security Standard `baseline` cung cấp một điểm cân bằng
thuận tiện giúp giữ danh sách ngoại lệ ngắn gọn và ngăn chặn các hành vi
leo thang đặc quyền đã biết.

Ngoài ra, để ngăn các Pod bị lỗi trong `kube-system`, bạn sẽ miễn trừ namespace này
khỏi việc áp dụng Pod Security Standards.

Khi bạn triển khai Pod Security Admission trong môi trường của riêng mình, hãy cân nhắc các
điểm sau:

1. Dựa trên mức độ chấp nhận rủi ro áp dụng cho cluster, một Pod Security Standard
   nghiêm ngặt hơn như `restricted` có thể là lựa chọn tốt hơn.
1. Việc miễn trừ namespace `kube-system` cho phép các Pod chạy với quyền
   `privileged` trong namespace này. Đối với môi trường thực tế, dự án Kubernetes
   khuyến nghị mạnh mẽ rằng bạn nên áp dụng các chính sách RBAC
   nghiêm ngặt để giới hạn quyền truy cập vào `kube-system`, tuân theo nguyên tắc đặc quyền
   tối thiểu (principle of least privilege).
   Để triển khai các tiêu chuẩn trên, hãy thực hiện các bước sau:
1. Tạo một tệp cấu hình có thể được Pod Security Admission Controller sử dụng
   để thực thi các Pod Security Standards này:

   ```
   mkdir -p /tmp/pss
   cat <<EOF > /tmp/pss/cluster-level-pss.yaml
   apiVersion: apiserver.config.k8s.io/v1
   kind: AdmissionConfiguration
   plugins:
   - name: PodSecurity
     configuration:
       apiVersion: pod-security.admission.config.k8s.io/v1
       kind: PodSecurityConfiguration
       defaults:
         enforce: "baseline"
         enforce-version: "latest"
         audit: "restricted"
         audit-version: "latest"
         warn: "restricted"
         warn-version: "latest"
       exemptions:
         usernames: []
         runtimeClasses: []
         namespaces: [kube-system]
   EOF
   ```

   {{< alert color="info" title="Lưu ý" >}}
   Cấu hình `pod-security.admission.config.k8s.io/v1` yêu cầu phiên bản v1.25 trở lên.
   Đối với v1.23 và v1.24, hãy sử dụng [v1beta1](https://v1-24.docs.kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/).
   Đối với v1.22, hãy sử dụng [v1alpha1](https://v1-22.docs.kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/).
   {{< /alert >}}


1. Cấu hình API server để sử dụng tệp này trong quá trình tạo cluster:

   ```
   cat <<EOF > /tmp/pss/cluster-config.yaml
   kind: Cluster
   apiVersion: kind.x-k8s.io/v1alpha4
   nodes:
   - role: control-plane
     kubeadmConfigPatches:
     - |
       kind: ClusterConfiguration
       apiServer:
           extraArgs:
             admission-control-config-file: /etc/config/cluster-level-pss.yaml
           extraVolumes:
             - name: accf
               hostPath: /etc/config
               mountPath: /etc/config
               readOnly: false
               pathType: "DirectoryOrCreate"
     extraMounts:
     - hostPath: /tmp/pss
       containerPath: /etc/config
       # tùy chọn: nếu đặt là true, mount sẽ ở chế độ chỉ đọc.
       # mặc định là false
       readOnly: false
       # tùy chọn: nếu đặt là true, mount cần gán lại nhãn SELinux.
       # mặc định là false
       selinuxRelabel: false
       # tùy chọn: đặt chế độ truyền bá (None, HostToContainer hoặc Bidirectional)
       # xem https://kubernetes.io/docs/concepts/storage/volumes/#mount-propagation
       # mặc định là None
       propagation: None
   EOF
   ```

   {{< alert color="info" title="Lưu ý" >}}
   Nếu bạn sử dụng Docker Desktop với *kind* trên macOS, bạn có thể
   thêm `/tmp` làm Shared Directory trong mục menu
   **Preferences > Resources > File Sharing**.
   {{< /alert >}}

1. Tạo một cluster sử dụng Pod Security Admission để áp dụng
   các Pod Security Standards này:

   ```shell
   kind create cluster --name psa-with-cluster-pss --config /tmp/pss/cluster-config.yaml
   ```
   Kết quả đầu ra tương tự như sau:
   ```
   Creating cluster "psa-with-cluster-pss" ...
    ✓ Ensuring node image (kindest/node:v{{< skew currentPatchVersion >}}) 🖼
    ✓ Preparing nodes 📦
    ✓ Writing configuration 📜
    ✓ Starting control-plane 🕹️
    ✓ Installing CNI 🔌
    ✓ Installing StorageClass 💾
   Set kubectl context to "kind-psa-with-cluster-pss"
   You can now use your cluster with:

   kubectl cluster-info --context kind-psa-with-cluster-pss

   Have a question, bug, or feature request? Let us know! https://kind.sigs.k8s.io/#community 🙂
   ```

1. Trỏ kubectl đến cluster:
   ```shell
   kubectl cluster-info --context kind-psa-with-cluster-pss
   ```
   Kết quả đầu ra tương tự như sau:
   ```
   Kubernetes control plane is running at https://127.0.0.1:63855
   CoreDNS is running at https://127.0.0.1:63855/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy

   To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.
   ```

1. Tạo một Pod trong namespace `default`:

    {{% code_sample file="security/example-baseline-pod.yaml" %}}

   ```shell
   kubectl apply -f https://k8s.io/examples/security/example-baseline-pod.yaml
   ```

   Pod khởi chạy bình thường, nhưng kết quả đầu ra có kèm theo một cảnh báo:
   ```
   Warning: would violate PodSecurity "restricted:latest": allowPrivilegeEscalation != false (container "nginx" must set securityContext.allowPrivilegeEscalation=false), unrestricted capabilities (container "nginx" must set securityContext.capabilities.drop=["ALL"]), runAsNonRoot != true (pod or container "nginx" must set securityContext.runAsNonRoot=true), seccompProfile (pod or container "nginx" must set securityContext.seccompProfile.type to "RuntimeDefault" or "Localhost")
   pod/nginx created
   ```

## Dọn dẹp

Bây giờ hãy xóa các cluster mà bạn đã tạo ở trên bằng cách chạy lệnh sau:

```shell
kind delete cluster --name psa-with-cluster-pss
```
```shell
kind delete cluster --name psa-wo-cluster-pss
```

## {{% heading "whatsnext" %}}

- Chạy một
  [shell script](/examples/security/kind-with-cluster-level-baseline-pod-security.sh)
  để thực hiện tất cả các bước trên cùng một lúc:
  1. Tạo tệp cấu hình cấp độ cluster dựa trên Pod Security Standards
  2. Tạo tệp để API server sử dụng cấu hình này
  3. Tạo một cluster khởi tạo API server với cấu hình này
  4. Đặt context của kubectl sang cluster mới này
  5. Tạo một tệp yaml Pod tối giản
  6. Áp dụng tệp này để tạo một Pod trong cluster mới
- [Pod Security Admission](/docs/concepts/security/pod-security-admission/)
- [Pod Security Standards](/docs/concepts/security/pod-security-standards/)
- [Áp dụng Pod Security Standards ở cấp độ namespace](/docs/tutorials/security/ns-level-pss/)
