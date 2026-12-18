---
title: Về cgroup v2
content_type: concept
weight: 50
---

<!-- overview -->

Trên Linux, {{< glossary_tooltip text="control groups" term_id="cgroup" >}}
giới hạn các tài nguyên được cấp phát cho tiến trình.

{{< glossary_tooltip text="kubelet" term_id="kubelet" >}} và
container runtime bên dưới cần giao tiếp với cgroup để thực thi
[quản lý tài nguyên cho pod và container](/docs/concepts/configuration/manage-resources-containers/),
bao gồm yêu cầu tài nguyên và giới hạn tài nguyên CPU/bộ nhớ cho các workload container hóa.

Có hai phiên bản cgroup trên Linux: cgroup v1 và cgroup v2. cgroup v2 là
thế hệ mới của API `cgroup`.

<!-- body -->


## cgroup v2 là gì? {#cgroup-v2}
{{< feature-state for_k8s_version="v1.25" state="stable" >}}

cgroup v2 là phiên bản tiếp theo của API `cgroup` trên Linux. cgroup v2 cung cấp một
hệ thống điều khiển thống nhất với khả năng quản lý tài nguyên
được nâng cao.

cgroup v2 mang lại nhiều cải tiến so với cgroup v1, chẳng hạn như sau:

- Thiết kế cây phân cấp thống nhất duy nhất trong API
- Ủy quyền nhánh con (sub-tree delegation) cho container an toàn hơn
- Các tính năng mới hơn như [Pressure Stall Information](https://www.kernel.org/doc/html/latest/accounting/psi.html)
- Nâng cao khả năng quản lý phân bổ và cô lập tài nguyên trên nhiều loại tài nguyên
  - Hạch toán thống nhất cho các loại cấp phát bộ nhớ khác nhau (bộ nhớ mạng, bộ nhớ kernel, v.v.)
  - Hạch toán các thay đổi tài nguyên không tức thời như ghi trả page cache (page cache write backs)

Một số tính năng của Kubernetes chỉ sử dụng cgroup v2 để tăng cường quản lý
và cô lập tài nguyên. Ví dụ, tính năng
[MemoryQoS](/docs/concepts/workloads/pods/pod-qos/#memory-qos-with-cgroup-v2) cải thiện chất lượng dịch vụ (QoS) cho bộ nhớ
và dựa vào các thành phần cơ bản của cgroup v2.


## Sử dụng cgroup v2 {#using-cgroupv2}

Cách được khuyến nghị để sử dụng cgroup v2 là dùng một bản phân phối Linux
bật và sử dụng cgroup v2 theo mặc định.

Để kiểm tra xem bản phân phối của bạn có sử dụng cgroup v2 hay không, hãy tham khảo [Xác định phiên bản cgroup trên các node Linux](#check-cgroup-version).

### Yêu cầu {#requirements}

cgroup v2 có các yêu cầu sau:

* Bản phân phối hệ điều hành bật cgroup v2
* Phiên bản Linux Kernel từ 5.8 trở lên
* Container runtime hỗ trợ cgroup v2. Ví dụ:
  * [containerd](https://containerd.io/) v1.4 trở lên
  * [cri-o](https://cri-o.io/) v1.20 trở lên
* kubelet và container runtime được cấu hình để sử dụng [systemd cgroup driver](/docs/setup/production-environment/container-runtimes#systemd-cgroup-driver)

### Các bản phân phối Linux hỗ trợ cgroup v2 {#linux-distribution-cgroup-v2-support}

Để xem danh sách các bản phân phối Linux sử dụng cgroup v2, tham khảo [tài liệu cgroup v2](https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md)

<!-- the list should be kept in sync with https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md -->
* Container Optimized OS (từ M97)
* Ubuntu (từ 21.10, khuyến nghị 22.04+)
* Debian GNU/Linux (từ Debian 11 bullseye)
* Fedora (từ 31)
* Arch Linux (từ tháng 4 năm 2021)
* RHEL và các bản phân phối tương tự RHEL (từ bản 9)

Để kiểm tra xem bản phân phối của bạn có đang dùng cgroup v2 hay không, hãy tham khảo
tài liệu của bản phân phối hoặc làm theo hướng dẫn trong [Xác định phiên bản cgroup trên các node Linux](#check-cgroup-version).

Bạn cũng có thể bật cgroup v2 thủ công trên bản phân phối Linux bằng cách sửa đổi
các tham số khởi động kernel cmdline. Nếu bản phân phối của bạn dùng GRUB,
cần thêm `systemd.unified_cgroup_hierarchy=1` vào `GRUB_CMDLINE_LINUX`
trong `/etc/default/grub`, sau đó chạy `sudo update-grub`. Tuy nhiên, cách tiếp cận
được khuyến nghị là sử dụng một bản phân phối đã bật sẵn cgroup v2 theo
mặc định.

### Chuyển đổi sang cgroup v2 {#migrating-cgroupv2}

Để chuyển đổi sang cgroup v2, hãy đảm bảo bạn đáp ứng các [yêu cầu](#requirements), sau đó nâng cấp
lên phiên bản kernel bật cgroup v2 theo mặc định.

kubelet tự động phát hiện hệ điều hành đang chạy trên cgroup v2 và
hoạt động tương ứng mà không cần thêm cấu hình nào.

Sẽ không có sự khác biệt đáng kể nào trong trải nghiệm người dùng khi
chuyển sang cgroup v2, trừ khi người dùng truy cập trực tiếp vào hệ thống tệp cgroup,
trên node hoặc từ bên trong các container.

cgroup v2 sử dụng API khác với cgroup v1, vì vậy nếu có bất kỳ
ứng dụng nào truy cập trực tiếp vào hệ thống tệp cgroup, chúng cần được
cập nhật lên các phiên bản mới hơn hỗ trợ cgroup v2. Ví dụ:

* Một số agent giám sát và bảo mật của bên thứ ba có thể phụ thuộc vào hệ thống tệp cgroup.
  Hãy cập nhật các agent này lên phiên bản hỗ trợ cgroup v2.
* Nếu bạn chạy [cAdvisor](https://github.com/google/cadvisor) dưới dạng một
  DaemonSet độc lập để giám sát pod và container, hãy cập nhật nó lên v0.43.0 trở lên.
* Nếu bạn triển khai các ứng dụng Java, nên sử dụng các phiên bản hỗ trợ đầy đủ cgroup v2:
    * [OpenJDK / HotSpot](https://bugs.openjdk.org/browse/JDK-8230305): jdk8u372, 11.0.16, 15 trở lên
    * [IBM Semeru Runtimes](https://www.ibm.com/support/pages/apar/IJ46681): 8.0.382.0, 11.0.20.0, 17.0.8.0 trở lên
    * [IBM Java](https://www.ibm.com/support/pages/apar/IJ46681): 8.0.8.6 trở lên
* Nếu bạn đang sử dụng gói [uber-go/automaxprocs](https://github.com/uber-go/automaxprocs), hãy đảm bảo
  phiên bản bạn dùng là v1.5.1 trở lên.
* Nếu bạn triển khai các ứng dụng [Node.js](https://nodejs.org/), nên sử dụng các phiên bản phát hiện được
  giới hạn bộ nhớ của cgroup v2. Node.js đọc giới hạn bộ nhớ cgroup v2 (thông qua [libuv](https://libuv.org/))
  bắt đầu từ Node.js v20.3.0. Nhánh phát hành v18 không phát hiện ổn định giới hạn bộ nhớ của cgroup v2.
  Các phiên bản không có hỗ trợ này có thể đọc tổng bộ nhớ của máy chủ (host) thay vì
  giới hạn áp dụng cho pod, điều này có thể dẫn đến kích thước heap sai lệch và bị chấm dứt do hết bộ nhớ (OOM).
  Trên các phiên bản bị ảnh hưởng, hãy thiết lập kích thước heap tường minh, ví dụ bằng
  cờ `--max-old-space-size`.

## Xác định phiên bản cgroup trên các Node Linux {#check-cgroup-version}

Phiên bản cgroup phụ thuộc vào bản phân phối Linux đang sử dụng và
phiên bản cgroup mặc định được cấu hình trên hệ điều hành. Để kiểm tra bản phân phối của bạn
đang dùng phiên bản cgroup nào, chạy lệnh `stat -fc %T /sys/fs/cgroup/` trên
node:

```shell
stat -fc %T /sys/fs/cgroup/
```

Với cgroup v2, đầu ra là `cgroup2fs`.

Với cgroup v1, đầu ra là `tmpfs.`

## Ngừng hỗ trợ (Deprecation) cgroup v1 {#deprecation-of-cgroup-v1}

{{< feature-state for_k8s_version="v1.35" state="deprecated" >}}

Kubernetes đã đánh dấu cgroup v1 là deprecated.
Việc loại bỏ sẽ tuân theo [chính sách deprecation của Kubernetes](/docs/reference/using-api/deprecation-policy/).

Kubelet sẽ không còn khởi chạy trên một node dùng cgroup v1 theo mặc định.
Để tắt thiết lập này, quản trị viên cluster nên đặt `failCgroupV1` thành false trong [tệp cấu hình kubelet](/docs/tasks/administer-cluster/kubelet-config-file/).

## {{% heading "whatsnext" %}}

- Tìm hiểu thêm về [cgroups](https://man7.org/linux/man-pages/man7/cgroups.7.html)
- Tìm hiểu thêm về [container runtime](/docs/concepts/containers/cri/)
- Tìm hiểu thêm về [cgroup drivers](/docs/setup/production-environment/container-runtimes#cgroup-drivers)
