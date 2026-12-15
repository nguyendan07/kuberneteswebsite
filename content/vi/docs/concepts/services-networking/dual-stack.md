---
title: IPv4/IPv6 dual-stack
description: >-
  Kubernetes cho phép bạn cấu hình mạng IPv4 đơn, mạng IPv6 đơn,
  hoặc mạng kép với cả hai họ mạng hoạt động. Trang này giải thích cách thức hoạt động.
feature:
  title: IPv4/IPv6 dual-stack
  description: >
    Phân bổ địa chỉ IPv4 và IPv6 cho Pods và Services
content_type: concept
weight: 90
---

<!-- overview -->

{{< feature-state for_k8s_version="v1.23" state="stable" >}}

Mạng IPv4/IPv6 dual-stack cho phép phân bổ cả địa chỉ IPv4 và IPv6 cho
{{< glossary_tooltip text="Pod" term_id="pod" >}} và {{< glossary_tooltip text="Service" term_id="service" >}}.

Mạng IPv4/IPv6 dual-stack được bật theo mặc định cho cluster Kubernetes của bạn kể từ
phiên bản 1.21, cho phép gán đồng thời cả địa chỉ IPv4 và IPv6.

<!-- body -->

## Các tính năng được hỗ trợ

IPv4/IPv6 dual-stack trên cluster Kubernetes của bạn cung cấp các tính năng sau:

* Mạng Pod dual-stack (mỗi Pod được gán một địa chỉ IPv4 và một địa chỉ IPv6)
* Service hỗ trợ IPv4 và IPv6
* Định tuyến egress của Pod ra ngoài cluster (ví dụ: Internet) qua cả giao diện IPv4 và IPv6

## Điều kiện tiên quyết

Cần có các điều kiện tiên quyết sau để sử dụng các cluster Kubernetes IPv4/IPv6 dual-stack:

* Kubernetes 1.20 trở lên

  Để biết thông tin về việc sử dụng Service dual-stack với các phiên bản
  Kubernetes cũ hơn, hãy tham khảo tài liệu của phiên bản Kubernetes đó.

* Nhà cung cấp hạ tầng hỗ trợ mạng dual-stack (nhà cung cấp đám mây hay đơn vị khác đều phải có khả năng cung cấp
  cho các node Kubernetes các giao diện mạng IPv4/IPv6 có thể định tuyến)
* Một [network plugin](/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/) hỗ trợ
  mạng dual-stack.

## Cấu hình IPv4/IPv6 dual-stack {#configure-ipv4-ipv6-dual-stack}

Để cấu hình IPv4/IPv6 dual-stack, hãy thiết lập việc gán mạng dual-stack cho cluster:

* kube-apiserver:
  * `--service-cluster-ip-range=<IPv4 CIDR>,<IPv6 CIDR>`
* kube-controller-manager:
  * `--cluster-cidr=<IPv4 CIDR>,<IPv6 CIDR>`
  * `--service-cluster-ip-range=<IPv4 CIDR>,<IPv6 CIDR>`
  * `--node-cidr-mask-size-ipv4|--node-cidr-mask-size-ipv6` mặc định là /24 cho IPv4 và /64 cho IPv6
* kube-proxy:
  * `--cluster-cidr=<IPv4 CIDR>,<IPv6 CIDR>`
* kubelet:
  * `--node-ip=<IPv4 IP>,<IPv6 IP>`
    * Tùy chọn này là bắt buộc đối với các node dual-stack bare metal (các node không xác định
      nhà cung cấp đám mây bằng cờ `--cloud-provider`). Nếu bạn đang dùng một nhà cung cấp đám mây
      và chọn ghi đè các IP của node do nhà cung cấp đám mây chọn, hãy đặt
      tùy chọn `--node-ip`.
    * (Các nhà cung cấp đám mây tích hợp sẵn kiểu cũ không hỗ trợ `--node-ip` dual-stack.)

{{< note >}}
Ví dụ về một IPv4 CIDR: `10.244.0.0/16` (tuy nhiên bạn sẽ cung cấp dải địa chỉ của riêng mình)

Ví dụ về một IPv6 CIDR: `fdXY:IJKL:MNOP:15::/64` (đây chỉ minh họa định dạng chứ không phải một
địa chỉ hợp lệ - xem [RFC 4193](https://tools.ietf.org/html/rfc4193))
{{< /note >}}

## Service

Bạn có thể tạo các {{< glossary_tooltip text="Service" term_id="service" >}} sử dụng IPv4, IPv6, hoặc cả hai.

Họ địa chỉ của một Service mặc định là họ địa chỉ của dải cluster IP của Service đầu tiên
(được cấu hình qua cờ `--service-cluster-ip-range` của kube-apiserver).

Khi định nghĩa một Service, bạn có thể tùy chọn cấu hình nó là dual-stack. Để chỉ định hành vi mong muốn, bạn
đặt trường `.spec.ipFamilyPolicy` thành một trong các giá trị sau:

* `SingleStack`: Service single-stack. Control plane cấp phát một cluster IP cho Service,
  dùng dải cluster IP của Service được cấu hình đầu tiên.
* `PreferDualStack`: Cấp phát cả cluster IP IPv4 và IPv6 cho Service khi dual-stack được bật. Nếu dual-stack không được bật hoặc không được hỗ trợ, nó quay về hành vi single-stack.
* `RequireDualStack`: Cấp phát `.spec.clusterIPs` của Service từ cả hai dải địa chỉ IPv4 và IPv6 khi dual-stack được bật. Nếu dual-stack không được bật hoặc không được hỗ trợ, việc tạo đối tượng API Service sẽ thất bại.
  * Chọn `.spec.clusterIP` từ danh sách `.spec.clusterIPs` dựa trên họ địa chỉ
    của phần tử đầu tiên trong mảng `.spec.ipFamilies`.

Nếu bạn muốn xác định họ IP nào được dùng cho single-stack hoặc xác định thứ tự các họ IP
cho dual-stack, bạn có thể chọn các họ địa chỉ bằng cách đặt một trường tùy chọn,
`.spec.ipFamilies`, trên Service.

{{< note >}}
Trường `.spec.ipFamilies` có thể thay đổi có điều kiện: bạn có thể thêm hoặc bớt một
họ địa chỉ IP phụ, nhưng không thể thay đổi họ địa chỉ IP chính của một Service đã tồn tại.
{{< /note >}}

Bạn có thể đặt `.spec.ipFamilies` thành bất kỳ giá trị mảng nào sau đây:

- `["IPv4"]`
- `["IPv6"]`
- `["IPv4","IPv6"]` (dual stack)
- `["IPv6","IPv4"]` (dual stack)

Họ đầu tiên mà bạn liệt kê được dùng cho trường `.spec.clusterIP` kiểu cũ.

### Các kịch bản cấu hình Service dual-stack {#dual-stack-service-configuration-scenarios}

Các ví dụ này minh họa hành vi của nhiều kịch bản cấu hình Service dual-stack khác nhau.

#### Các tùy chọn dual-stack trên Service mới

1. Đặc tả Service này không định nghĩa tường minh `.spec.ipFamilyPolicy`. Khi bạn tạo
   Service này, Kubernetes gán cho Service một cluster IP từ `service-cluster-ip-range`
   được cấu hình đầu tiên và đặt `.spec.ipFamilyPolicy` thành `SingleStack`. ([Service
   không có selector](/docs/concepts/services-networking/service/#services-without-selectors) và
   [headless Service](/docs/concepts/services-networking/service/#headless-services) có selector
   sẽ hoạt động theo cùng cách này.)

   {{% code_sample file="service/networking/dual-stack-default-svc.yaml" %}}

1. Đặc tả Service này định nghĩa tường minh `PreferDualStack` trong `.spec.ipFamilyPolicy`. Khi
   bạn tạo Service này trên một cluster dual-stack, Kubernetes gán cả địa chỉ IPv4 và IPv6
   cho Service. Control plane cập nhật `.spec` của Service để ghi lại việc gán
   địa chỉ IP. Trường `.spec.clusterIPs` là trường chính và chứa cả hai địa chỉ IP
   đã được gán; `.spec.clusterIP` là trường phụ có giá trị được tính từ
   `.spec.clusterIPs`.

   * Với trường `.spec.clusterIP`, control plane ghi lại địa chỉ IP thuộc
     cùng họ địa chỉ với dải cluster IP của Service đầu tiên.
   * Trên một cluster single-stack, các trường `.spec.clusterIPs` và `.spec.clusterIP` đều chỉ liệt kê
     một địa chỉ.
   * Trên một cluster đã bật dual-stack, việc chỉ định `RequireDualStack` trong `.spec.ipFamilyPolicy`
     hoạt động giống như `PreferDualStack`.

   {{% code_sample file="service/networking/dual-stack-preferred-svc.yaml" %}}

1. Đặc tả Service này định nghĩa tường minh `IPv6` và `IPv4` trong `.spec.ipFamilies` cũng
   như định nghĩa `PreferDualStack` trong `.spec.ipFamilyPolicy`. Khi Kubernetes gán một địa chỉ IPv6 và
   IPv4 trong `.spec.clusterIPs`, `.spec.clusterIP` được đặt thành địa chỉ IPv6 vì đó là
   phần tử đầu tiên trong mảng `.spec.clusterIPs`, ghi đè giá trị mặc định.

   {{% code_sample file="service/networking/dual-stack-preferred-ipfamilies-svc.yaml" %}}

#### Giá trị mặc định dual-stack trên các Service hiện có

Các ví dụ này minh họa hành vi mặc định khi dual-stack vừa được bật trên một cluster
đã có sẵn các Service. (Nâng cấp một cluster hiện có lên 1.21 trở lên sẽ bật
dual-stack.)

1. Khi dual-stack được bật trên một cluster, các Service hiện có (dù là `IPv4` hay `IPv6`) được
   control plane cấu hình để đặt `.spec.ipFamilyPolicy` thành `SingleStack` và đặt
   `.spec.ipFamilies` thành họ địa chỉ của Service hiện có. Cluster IP của Service hiện có
   sẽ được lưu trong `.spec.clusterIPs`.

   {{% code_sample file="service/networking/dual-stack-default-svc.yaml" %}}

   Bạn có thể xác nhận hành vi này bằng cách dùng kubectl để kiểm tra một Service hiện có.

   ```shell
   kubectl get svc my-service -o yaml
   ```

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     labels:
       app.kubernetes.io/name: MyApp
     name: my-service
   spec:
     clusterIP: 10.0.197.123
     clusterIPs:
     - 10.0.197.123
     ipFamilies:
     - IPv4
     ipFamilyPolicy: SingleStack
     ports:
     - port: 80
       protocol: TCP
       targetPort: 80
     selector:
       app.kubernetes.io/name: MyApp
     type: ClusterIP
   status:
     loadBalancer: {}
   ```

1. Khi dual-stack được bật trên một cluster, các
   [headless Service](/docs/concepts/services-networking/service/#headless-services) hiện có có selector được
   control plane cấu hình để đặt `.spec.ipFamilyPolicy` thành `SingleStack` và đặt
   `.spec.ipFamilies` thành họ địa chỉ của dải cluster IP của Service đầu tiên (được cấu hình qua cờ
   `--service-cluster-ip-range` của kube-apiserver) mặc dù `.spec.clusterIP` được đặt thành
   `None`.

   {{% code_sample file="service/networking/dual-stack-default-svc.yaml" %}}

   Bạn có thể xác nhận hành vi này bằng cách dùng kubectl để kiểm tra một headless Service hiện có có selector.

   ```shell
   kubectl get svc my-service -o yaml
   ```

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     labels:
       app.kubernetes.io/name: MyApp
     name: my-service
   spec:
     clusterIP: None
     clusterIPs:
     - None
     ipFamilies:
     - IPv4
     ipFamilyPolicy: SingleStack
     ports:
     - port: 80
       protocol: TCP
       targetPort: 80
     selector:
       app.kubernetes.io/name: MyApp
   ```

#### Chuyển Service giữa single-stack và dual-stack

Service có thể được chuyển từ single-stack sang dual-stack và từ dual-stack sang single-stack.

1. Để chuyển một Service từ single-stack sang dual-stack, hãy đổi `.spec.ipFamilyPolicy` từ
   `SingleStack` sang `PreferDualStack` hoặc `RequireDualStack` tùy ý. Khi bạn chuyển
   Service này từ single-stack sang dual-stack, Kubernetes gán họ địa chỉ còn thiếu để
   Service có cả địa chỉ IPv4 và IPv6.

   Chỉnh sửa đặc tả Service, cập nhật `.spec.ipFamilyPolicy` từ `SingleStack` sang `PreferDualStack`.

   Trước:

   ```yaml
   spec:
     ipFamilyPolicy: SingleStack
   ```

   Sau:

   ```yaml
   spec:
     ipFamilyPolicy: PreferDualStack
   ```

1. Để chuyển một Service từ dual-stack sang single-stack, hãy đổi `.spec.ipFamilyPolicy` từ
   `PreferDualStack` hoặc `RequireDualStack` sang `SingleStack`. Khi bạn chuyển Service này từ
   dual-stack sang single-stack, Kubernetes chỉ giữ lại phần tử đầu tiên trong mảng
   `.spec.clusterIPs`, đặt `.spec.clusterIP` thành địa chỉ IP đó và đặt `.spec.ipFamilies` thành họ địa chỉ
   của `.spec.clusterIPs`.

### Headless Service không có selector

Với [Headless Service không có selector](/docs/concepts/services-networking/service/#without-selectors)
và không đặt tường minh `.spec.ipFamilyPolicy`, trường `.spec.ipFamilyPolicy` mặc định là
`RequireDualStack`.

### Service loại LoadBalancer

Để cấp phát một load balancer dual-stack cho Service của bạn:

* Đặt trường `.spec.type` thành `LoadBalancer`
* Đặt trường `.spec.ipFamilyPolicy` thành `PreferDualStack` hoặc `RequireDualStack`

{{< note >}}
Để dùng Service loại `LoadBalancer` dual-stack, nhà cung cấp đám mây của bạn phải hỗ trợ load balancer
IPv4 và IPv6.
{{< /note >}}

## Lưu lượng egress

Nếu bạn muốn bật lưu lượng egress để truy cập các đích ngoài cluster (ví dụ: Internet
công cộng) từ một Pod dùng địa chỉ IPv6 không định tuyến công khai, bạn cần cho phép Pod
sử dụng một địa chỉ IPv6 định tuyến công khai thông qua một cơ chế như transparent proxy hoặc
IP masquerading. Dự án [ip-masq-agent](https://github.com/kubernetes-sigs/ip-masq-agent)
hỗ trợ IP masquerading trên các cluster dual-stack.

{{< note >}}
Hãy đảm bảo nhà cung cấp {{< glossary_tooltip text="CNI" term_id="cni" >}} của bạn hỗ trợ IPv6.
{{< /note >}}

## Hỗ trợ Windows {#windows-support}

Kubernetes trên Windows không hỗ trợ mạng single-stack "chỉ IPv6". Tuy nhiên,
mạng IPv4/IPv6 dual-stack cho Pod và node với các Service một họ địa chỉ
được hỗ trợ.

Bạn có thể dùng mạng IPv4/IPv6 dual-stack với các mạng `l2bridge`.

{{< note >}}
Các mạng Overlay (VXLAN) trên Windows **không** hỗ trợ mạng dual-stack.
{{< /note >}}

Bạn có thể đọc thêm về các chế độ mạng khác nhau cho Windows trong chủ đề
[Networking on Windows](/docs/concepts/services-networking/windows-networking#network-modes).

## {{% heading "whatsnext" %}}

* [Xác thực mạng IPv4/IPv6 dual-stack](/docs/tasks/network/validate-dual-stack)
* [Bật mạng dual-stack bằng kubeadm](/docs/setup/production-environment/tools/kubeadm/dual-stack-support/)
