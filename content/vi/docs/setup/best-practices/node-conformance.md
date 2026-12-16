---
title: Xác thực thiết lập node
weight: 30
---

## Node Conformance Test

*Node conformance test* là một framework kiểm thử đóng gói trong container, cung cấp việc
xác minh hệ thống và kiểm thử chức năng cho một node. Bài kiểm thử xác nhận liệu
node có đáp ứng các yêu cầu tối thiểu của Kubernetes hay không; một node vượt qua bài kiểm thử
đủ điều kiện để tham gia một Kubernetes cluster.

## Điều kiện tiên quyết của node

Để chạy node conformance test, một node phải thỏa mãn cùng các điều kiện tiên quyết như một
node Kubernetes tiêu chuẩn. Tối thiểu, node nên cài đặt các
daemon sau:

* Một container runtime tương thích CRI như containerd hoặc CRI-O
* kubelet

## Chạy Node Conformance Test

Để chạy node conformance test, thực hiện các bước sau:

1. Tìm tệp kubeconfig mà kubelet dùng bằng cách kiểm tra lệnh khởi động của nó
   hoặc systemd unit để lấy đường dẫn được truyền qua cờ `--kubeconfig`. Tệp này
   khác với tệp cấu hình kubelet được chỉ định bằng `--config`.
   Đường dẫn kubeconfig phụ thuộc vào cách kubelet được cài đặt. Cấu hình
   trường `server` trong kubeconfig đó thành `https://127.0.0.1:6443`, là
   địa chỉ của API server nhúng do framework kiểm thử khởi động.

1. Chạy node conformance test bằng lệnh:

   ```shell
   # $CONFIG_DIR is the pod manifest path of your kubelet.
   # $LOG_DIR is the test output path.
   sudo docker run -it --rm --privileged --net=host \
     -v /:/rootfs -v $CONFIG_DIR:$CONFIG_DIR -v $LOG_DIR:/var/result \
     registry.k8s.io/node-test:0.2
   ```

## Chạy Node Conformance Test cho các kiến trúc khác

Kubernetes cũng cung cấp các docker image node conformance test cho các
kiến trúc khác:

|  Arch  |       Image       |
|--------|:-----------------:|
|  amd64 |  node-test-amd64  |
|  arm   |   node-test-arm   |
| arm64  |  node-test-arm64  |

## Chạy các bài kiểm thử được chọn

Để chạy các bài kiểm thử cụ thể, ghi đè biến môi trường `FOCUS` bằng
biểu thức chính quy của các bài kiểm thử bạn muốn chạy.

```shell
sudo docker run -it --rm --privileged --net=host \
  -v /:/rootfs:ro -v $CONFIG_DIR:$CONFIG_DIR -v $LOG_DIR:/var/result \
  -e FOCUS=MirrorPod \ # Only run MirrorPod test
  registry.k8s.io/node-test:0.2
```

Để bỏ qua các bài kiểm thử cụ thể, ghi đè biến môi trường `SKIP` bằng
biểu thức chính quy của các bài kiểm thử bạn muốn bỏ qua.

```shell
sudo docker run -it --rm --privileged --net=host \
  -v /:/rootfs:ro -v $CONFIG_DIR:$CONFIG_DIR -v $LOG_DIR:/var/result \
  -e SKIP=MirrorPod \ # Run all conformance tests but skip MirrorPod test
  registry.k8s.io/node-test:0.2
```

Node conformance test là phiên bản đóng gói trong container của
[node e2e test](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-node/e2e-node-tests.md).
Theo mặc định, nó chạy tất cả các conformance test.

Về lý thuyết, bạn có thể chạy bất kỳ node e2e test nào nếu bạn cấu hình container và
mount các volume cần thiết đúng cách. Nhưng **rất khuyến nghị chỉ chạy conformance
test**, vì chạy các bài kiểm thử không thuộc conformance cần cấu hình phức tạp hơn nhiều.

## Lưu ý

* Bài kiểm thử để lại một số docker image trên node, gồm image node conformance
  test và các image của container dùng trong bài kiểm thử
  chức năng.
* Bài kiểm thử để lại các container đã chết trên node. Các container này được tạo
  trong quá trình kiểm thử chức năng.
