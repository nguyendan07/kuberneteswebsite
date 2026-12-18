---
title: Các Label được khuyến nghị
content_type: concept
weight: 100
---

<!-- overview -->
Bạn có thể trực quan hóa và quản lý các đối tượng Kubernetes bằng nhiều công cụ hơn ngoài kubectl và
dashboard. Một tập hợp label chung cho phép các công cụ hoạt động tương thích với nhau, mô tả
các đối tượng theo một cách thống nhất mà mọi công cụ đều có thể hiểu được.

Ngoài việc hỗ trợ các công cụ, các label được khuyến nghị còn mô tả ứng dụng
theo cách có thể truy vấn được.


<!-- body -->
Siêu dữ liệu được tổ chức xoay quanh khái niệm một _ứng dụng_. Kubernetes không phải là
một nền tảng dưới dạng dịch vụ (PaaS) và không có hay áp đặt một khái niệm chính thức về ứng dụng.
Thay vào đó, các ứng dụng mang tính không chính thức và được mô tả bằng siêu dữ liệu. Định nghĩa về
những gì một ứng dụng bao gồm là khá lỏng lẻo.

{{< note >}}
Đây là các label được khuyến nghị. Chúng giúp việc quản lý ứng dụng dễ dàng hơn
nhưng không bắt buộc đối với bất kỳ công cụ lõi nào.
{{< /note >}}

Các label và annotation dùng chung chia sẻ một tiền tố chung: `app.kubernetes.io`. Các label
không có tiền tố là riêng tư của người dùng. Tiền tố dùng chung đảm bảo rằng các label dùng chung
không xung đột với các label tùy chỉnh của người dùng.

## Các Label {#labels}

Để tận dụng tối đa việc sử dụng các label này, chúng nên được áp dụng
trên mọi đối tượng tài nguyên.

| Key                                 | Mô tả                 | Ví dụ    | Kiểu |
| ----------------------------------- | --------------------- | -------- | ---- |
| `app.kubernetes.io/name`            | Tên của ứng dụng | `mysql` | string |
| `app.kubernetes.io/instance`        | Một tên duy nhất định danh thực thể của một ứng dụng | `mysql-abcxyz` | string |
| `app.kubernetes.io/version`         | Phiên bản hiện tại của ứng dụng (ví dụ: [SemVer 1.0](https://semver.org/spec/v1.0.0.html), revision hash, v.v.) | `5.7.21` | string |
| `app.kubernetes.io/component`       | Thành phần trong kiến trúc | `database` | string |
| `app.kubernetes.io/part-of`         | Tên của ứng dụng cấp cao hơn mà ứng dụng này là một phần trong đó | `wordpress` | string |
| `app.kubernetes.io/managed-by`      | Công cụ đang được dùng để quản lý vận hành của một ứng dụng | `Helm` | string |

Để minh họa các label này trong thực tế, hãy xem xét đối tượng {{< glossary_tooltip text="StatefulSet" term_id="statefulset" >}} sau đây:

```yaml
# Đây là một đoạn trích
apiVersion: apps/v1
kind: StatefulSet
metadata:
  labels:
    app.kubernetes.io/name: mysql
    app.kubernetes.io/instance: mysql-abcxyz
    app.kubernetes.io/version: "5.7.21"
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: wordpress
    app.kubernetes.io/managed-by: Helm
```

## Ứng dụng và các thực thể của ứng dụng {#applications-and-instances-of-applications}

Một ứng dụng có thể được cài đặt một hoặc nhiều lần vào một cluster Kubernetes và,
trong một số trường hợp, vào cùng một namespace. Ví dụ, WordPress có thể được cài đặt nhiều
hơn một lần khi các trang web khác nhau là những bản cài đặt WordPress khác nhau.

Tên của một ứng dụng và tên thực thể được ghi lại riêng biệt. Ví dụ,
WordPress có `app.kubernetes.io/name` là `wordpress` trong khi nó có
tên thực thể được biểu diễn bằng `app.kubernetes.io/instance` với giá trị
`wordpress-abcxyz`. Điều này giúp định danh được cả ứng dụng lẫn thực thể của ứng dụng.
Mọi thực thể của một ứng dụng phải có một tên duy nhất.

## Các ví dụ {#examples}

Để minh họa các cách khác nhau sử dụng các label này, các ví dụ sau đây có mức độ phức tạp tăng dần.

### Một dịch vụ không trạng thái đơn giản {#a-simple-stateless-service}

Xét trường hợp một dịch vụ không trạng thái (stateless) đơn giản được triển khai bằng các đối tượng `Deployment` và `Service`. Hai đoạn cấu hình sau minh họa cách sử dụng các label ở dạng đơn giản nhất.

`Deployment` được dùng để quản lý các Pod chạy bản thân ứng dụng.
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app.kubernetes.io/name: myservice
    app.kubernetes.io/instance: myservice-abcxyz
...
```

`Service` được dùng để expose ứng dụng.
```yaml
apiVersion: v1
kind: Service
metadata:
  labels:
    app.kubernetes.io/name: myservice
    app.kubernetes.io/instance: myservice-abcxyz
...
```

### Ứng dụng web có cơ sở dữ liệu {#web-application-with-a-database}

Xét một ứng dụng phức tạp hơn một chút: một ứng dụng web (WordPress)
sử dụng một cơ sở dữ liệu (MySQL), được cài đặt bằng Helm. Các đoạn cấu hình sau minh họa
phần mở đầu của các đối tượng dùng để triển khai ứng dụng này.

Phần mở đầu của `Deployment` sau được dùng cho WordPress:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app.kubernetes.io/name: wordpress
    app.kubernetes.io/instance: wordpress-abcxyz
    app.kubernetes.io/version: "4.9.4"
    app.kubernetes.io/managed-by: Helm
    app.kubernetes.io/component: server
    app.kubernetes.io/part-of: wordpress
...
```

`Service` được dùng để expose WordPress:

```yaml
apiVersion: v1
kind: Service
metadata:
  labels:
    app.kubernetes.io/name: wordpress
    app.kubernetes.io/instance: wordpress-abcxyz
    app.kubernetes.io/version: "4.9.4"
    app.kubernetes.io/managed-by: Helm
    app.kubernetes.io/component: server
    app.kubernetes.io/part-of: wordpress
...
```

MySQL được cung cấp dưới dạng một `StatefulSet` với siêu dữ liệu cho cả bản thân nó lẫn ứng dụng lớn hơn mà nó thuộc về:

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  labels:
    app.kubernetes.io/name: mysql
    app.kubernetes.io/instance: mysql-abcxyz
    app.kubernetes.io/version: "5.7.21"
    app.kubernetes.io/managed-by: Helm
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: wordpress
...
```

`Service` được dùng để expose MySQL như một phần của WordPress:

```yaml
apiVersion: v1
kind: Service
metadata:
  labels:
    app.kubernetes.io/name: mysql
    app.kubernetes.io/instance: mysql-abcxyz
    app.kubernetes.io/version: "5.7.21"
    app.kubernetes.io/managed-by: Helm
    app.kubernetes.io/component: database
    app.kubernetes.io/part-of: wordpress
...
```

Với `StatefulSet` và `Service` của MySQL, bạn sẽ nhận thấy thông tin về cả MySQL lẫn WordPress — ứng dụng lớn hơn — đều được đưa vào.
