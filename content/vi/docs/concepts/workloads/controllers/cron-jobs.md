---
title: CronJob
api_metadata:
- apiVersion: "batch/v1"
  kind: "CronJob"
content_type: concept
description: >-
  CronJob khởi chạy các Job một lần theo lịch lặp lại.
weight: 80
hide_summary: true # Listed separately in section index
---

<!-- overview -->

{{< feature-state for_k8s_version="v1.21" state="stable" >}}

Một _CronJob_ tạo các {{< glossary_tooltip term_id="job" text="Job" >}} theo lịch lặp lại.

CronJob dùng để thực hiện các tác vụ định kỳ theo lịch như sao lưu, tạo báo cáo,
và những việc tương tự. Một đối tượng CronJob giống như một dòng trong tệp _crontab_ (cron table) trên
hệ thống Unix. Nó chạy một Job định kỳ theo lịch được cho, viết theo định dạng
[Cron](https://en.wikipedia.org/wiki/Cron).

CronJob có một số giới hạn và đặc điểm riêng.
Ví dụ, trong một số trường hợp, một CronJob có thể tạo ra nhiều Job chạy đồng thời. Xem phần [giới hạn](#cron-job-limitations) bên dưới.

Khi control plane tạo các Job mới và (gián tiếp) các Pod cho một CronJob, `.metadata.name`
của CronJob là một phần cơ sở để đặt tên cho các Pod đó. Tên của CronJob phải là một giá trị
[DNS subdomain](/docs/concepts/overview/working-with-objects/names#dns-subdomain-names)
hợp lệ, nhưng điều này có thể cho kết quả không mong muốn với hostname của Pod. Để tương thích tốt nhất,
tên nên tuân theo các quy tắc chặt chẽ hơn của
[DNS label](/docs/concepts/overview/working-with-objects/names#dns-label-names).
Ngay cả khi tên là một DNS subdomain, tên đó cũng không được dài quá 52
ký tự. Lý do là CronJob controller sẽ tự động thêm
11 ký tự vào tên bạn cung cấp, trong khi độ dài tên của một Job bị giới hạn tối đa 63 ký tự.

<!-- body -->
## Ví dụ

Manifest CronJob ví dụ này in ra thời gian hiện tại và một lời chào mỗi phút:

{{% code_sample file="application/job/cronjob.yaml" %}}

([Chạy các tác vụ tự động với CronJob](/docs/tasks/job/automated-tasks-with-cron-jobs/)
hướng dẫn chi tiết hơn về ví dụ này).

## Viết spec cho CronJob
### Cú pháp lịch
Trường `.spec.schedule` là bắt buộc. Giá trị của trường này theo cú pháp [Cron](https://en.wikipedia.org/wiki/Cron):

```
# ┌───────────── minute (0 - 59)
# │ ┌───────────── hour (0 - 23)
# │ │ ┌───────────── day of the month (1 - 31)
# │ │ │ ┌───────────── month (1 - 12)
# │ │ │ │ ┌───────────── day of the week (0 - 6) (Sunday to Saturday)
# │ │ │ │ │                                   OR sun, mon, tue, wed, thu, fri, sat
# │ │ │ │ │
# │ │ │ │ │
# * * * * *
```

Ví dụ, `0 3 * * 1` nghĩa là tác vụ được lên lịch chạy hằng tuần vào thứ Hai lúc 3 giờ sáng.

Định dạng này cũng bao gồm các giá trị bước mở rộng của "Vixie cron". Như được giải thích trong
[tài liệu FreeBSD](https://www.freebsd.org/cgi/man.cgi?crontab%285%29):

> Step values can be used in conjunction with ranges. Following a range
> with `/<number>` specifies skips of the number's value through the
> range. For example, `0-23/2` can be used in the hours field to specify
> command execution every other hour (the alternative in the V7 standard is
> `0,2,4,6,8,10,12,14,16,18,20,22`). Steps are also permitted after an
> asterisk, so if you want to say "every two hours", just use `*/2`.

{{< note >}}
Dấu chấm hỏi (`?`) trong lịch có cùng ý nghĩa với dấu sao `*`, tức là
đại diện cho bất kỳ giá trị khả dụng nào của trường tương ứng.
{{< /note >}}

Ngoài cú pháp chuẩn, bạn cũng có thể dùng một số macro như `@monthly`:

| Mục 										| Mô tả																									| Tương đương với |
| ------------- 						| ------------- 																							|-------------  |
| @yearly (hoặc @annually)		| Chạy mỗi năm một lần vào nửa đêm ngày 1 tháng 1										| 0 0 1 1 * 		|
| @monthly 									| Chạy mỗi tháng một lần vào nửa đêm của ngày đầu tháng	| 0 0 1 * * 		|
| @weekly 									| Chạy mỗi tuần một lần vào nửa đêm sáng Chủ nhật								| 0 0 * * 0 		|
| @daily (hoặc @midnight)			| Chạy mỗi ngày một lần vào nửa đêm																	| 0 0 * * * 		|
| @hourly 									| Chạy mỗi giờ một lần vào đầu giờ								| 0 * * * * 		|

Để tạo các biểu thức lịch cho CronJob, bạn cũng có thể dùng các công cụ web như [crontab.guru](https://crontab.guru/).

### Job template

`.spec.jobTemplate` định nghĩa template cho các Job mà CronJob tạo ra, và là trường bắt buộc.
Nó có schema giống hệt một [Job](/docs/concepts/workloads/controllers/job/), ngoại trừ việc
nó được lồng vào trong và không có `apiVersion` hay `kind`.
Bạn có thể chỉ định metadata chung cho các Job được tạo từ template, chẳng hạn
{{< glossary_tooltip text="label" term_id="label" >}} hoặc
{{< glossary_tooltip text="annotation" term_id="annotation" >}}.
Để biết cách viết `.spec` của Job, xem [Viết Job Spec](/docs/concepts/workloads/controllers/job/#writing-a-job-spec).

### Thời hạn khi Job bắt đầu muộn {#starting-deadline}

Trường `.spec.startingDeadlineSeconds` là tùy chọn.
Trường này định nghĩa thời hạn (tính bằng số giây nguyên) để bắt đầu Job, trong trường hợp Job đó bỏ lỡ thời điểm theo lịch
vì bất kỳ lý do nào.

Sau khi quá thời hạn, CronJob bỏ qua lần chạy đó của Job (các lần chạy trong tương lai vẫn được lên lịch).
Ví dụ, nếu bạn có một Job sao lưu chạy hai lần mỗi ngày, bạn có thể cho phép nó bắt đầu muộn tối đa 8 giờ,
nhưng không muộn hơn, vì một bản sao lưu được tạo muộn hơn nữa sẽ không còn hữu ích: bạn sẽ muốn đợi
lần chạy theo lịch tiếp theo.

Với các Job bỏ lỡ thời hạn đã cấu hình, Kubernetes coi chúng là các Job thất bại.
Nếu bạn không chỉ định `startingDeadlineSeconds` cho CronJob, các lần chạy Job sẽ không có thời hạn.

Nếu trường `.spec.startingDeadlineSeconds` được đặt (không null), CronJob
controller sẽ đo khoảng thời gian từ lúc Job được kỳ vọng sẽ được tạo đến
hiện tại. Nếu chênh lệch lớn hơn giới hạn đó, nó sẽ bỏ qua lần thực thi này.

Ví dụ, nếu đặt là `200`, Job được phép tạo muộn tối đa 200
giây so với lịch thực tế.

### Chính sách đồng thời

Trường `.spec.concurrencyPolicy` cũng là tùy chọn.
Nó chỉ định cách xử lý các lần thực thi đồng thời của một Job do CronJob này tạo ra.
Spec chỉ được chỉ định một trong các chính sách đồng thời sau:

* `Allow` (mặc định): CronJob cho phép các Job chạy đồng thời
* `Forbid`: CronJob không cho phép chạy đồng thời; nếu đến lúc chạy Job mới mà
  lần chạy Job trước chưa kết thúc, CronJob sẽ bỏ qua lần chạy Job mới. Cũng lưu ý rằng khi
  lần chạy Job trước kết thúc, `.spec.startingDeadlineSeconds` vẫn được xem xét và có thể
  dẫn đến một lần chạy Job mới.
* `Replace`: Nếu đến lúc chạy Job mới mà lần chạy Job trước chưa kết thúc,
  CronJob sẽ thay lần chạy Job đang chạy bằng một lần chạy Job mới

Lưu ý rằng chính sách đồng thời chỉ áp dụng cho các Job do cùng một CronJob tạo ra.
Nếu có nhiều CronJob, các Job của chúng luôn được phép chạy đồng thời.

### Tạm ngưng lịch

Bạn có thể tạm ngưng việc thực thi các Job của một CronJob bằng cách đặt trường tùy chọn `.spec.suspend`
thành true. Giá trị mặc định của trường là false.

Cài đặt này _không_ ảnh hưởng đến các Job mà CronJob đã bắt đầu.

Nếu bạn đặt trường đó thành true, mọi lần thực thi tiếp theo đều bị tạm ngưng (chúng vẫn
nằm trong lịch, nhưng CronJob controller không khởi chạy các Job để thực hiện tác vụ) cho đến khi
bạn bỏ tạm ngưng CronJob.

{{< caution >}}
Các lần thực thi bị tạm ngưng vào thời điểm theo lịch được tính là các Job bị bỏ lỡ.
Khi `.spec.suspend` chuyển từ `true` sang `false` trên một CronJob đang tồn tại mà không có
[thời hạn bắt đầu](#starting-deadline), một Job cho lần lịch bị bỏ lỡ gần nhất sẽ được
khởi chạy ngay lập tức. Các Job cho những lần lịch bị bỏ lỡ trước đó không được khởi chạy.
{{< /caution >}}

### Giới hạn lịch sử Job

Các trường `.spec.successfulJobsHistoryLimit` và `.spec.failedJobsHistoryLimit` chỉ định
số lượng Job đã hoàn thành và Job đã thất bại cần được giữ lại. Cả hai trường đều là tùy chọn.

* `.spec.successfulJobsHistoryLimit`: Trường này chỉ định số lượng Job kết thúc thành công
cần giữ lại. Giá trị mặc định là `3`. Đặt trường này thành `0` sẽ không giữ lại Job thành công nào.

* `.spec.failedJobsHistoryLimit`: Trường này chỉ định số lượng Job kết thúc thất bại cần giữ lại.
Giá trị mặc định là `1`. Đặt trường này thành `0` sẽ không giữ lại Job thất bại nào.

Để biết một cách khác để tự động dọn dẹp Job, xem
[Tự động dọn dẹp các Job đã kết thúc](/docs/concepts/workloads/controllers/job/#clean-up-finished-jobs-automatically).

### Múi giờ {#time-zones}

{{< feature-state for_k8s_version="v1.27" state="stable" >}}

Với các CronJob không chỉ định múi giờ, {{< glossary_tooltip term_id="kube-controller-manager" text="kube-controller-manager" >}}
diễn giải lịch theo múi giờ cục bộ của nó.

Bạn có thể chỉ định múi giờ cho CronJob bằng cách đặt `.spec.timeZone` thành tên
của một [múi giờ](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones) hợp lệ.
Ví dụ, đặt `.spec.timeZone: "Etc/UTC"` sẽ chỉ thị Kubernetes diễn giải
lịch theo Giờ phối hợp quốc tế (UTC).

Cơ sở dữ liệu múi giờ từ thư viện chuẩn của Go được tích hợp sẵn trong các binary và được dùng làm phương án dự phòng khi hệ thống không có cơ sở dữ liệu bên ngoài.

## Giới hạn của CronJob {#cron-job-limitations}

### Chỉ định TimeZone không được hỗ trợ

Việc chỉ định múi giờ bằng biến `CRON_TZ` hoặc `TZ` bên trong `.spec.schedule`
**không được hỗ trợ chính thức** (và chưa bao giờ được hỗ trợ). Nếu bạn thử đặt một lịch
có chỉ định múi giờ `TZ` hoặc `CRON_TZ`, Kubernetes sẽ không tạo hoặc cập nhật
resource và báo lỗi xác thực. Thay vào đó, bạn nên chỉ định múi giờ
bằng [trường múi giờ](#time-zones).

### Sửa đổi CronJob

Theo thiết kế, một CronJob chứa template cho các Job _mới_.
Nếu bạn sửa đổi một CronJob đang tồn tại, các thay đổi sẽ áp dụng cho những Job mới
bắt đầu chạy sau khi việc sửa đổi hoàn tất. Các Job (và Pod của chúng) đã
bắt đầu chạy sẽ tiếp tục chạy mà không thay đổi.
Nghĩa là CronJob _không_ cập nhật các Job đang tồn tại, kể cả khi chúng vẫn đang chạy.

### Tạo Job

Một CronJob tạo một đối tượng Job xấp xỉ một lần cho mỗi thời điểm thực thi theo lịch của nó.
Việc lập lịch chỉ xấp xỉ vì trong một số trường hợp
có thể có hai Job được tạo, hoặc không có Job nào được tạo.
Kubernetes cố gắng tránh các tình huống đó, nhưng không ngăn chặn hoàn toàn. Do đó,
các Job mà bạn định nghĩa nên có tính _idempotent_.

Từ Kubernetes v1.32, CronJob áp dụng annotation
`batch.kubernetes.io/cronjob-scheduled-timestamp` cho các Job mà nó tạo ra. Annotation này
cho biết thời điểm tạo Job theo lịch ban đầu và có định dạng RFC3339.

Nếu `startingDeadlineSeconds` được đặt thành giá trị lớn hoặc để trống (mặc định)
và nếu `concurrencyPolicy` được đặt thành `Allow`, các Job sẽ luôn chạy
ít nhất một lần.

{{< caution >}}
Nếu `startingDeadlineSeconds` được đặt thành giá trị nhỏ hơn 10 giây, CronJob có thể không được lập lịch. Lý do là CronJob controller kiểm tra mỗi 10 giây một lần.
{{< /caution >}}


Với mỗi CronJob, {{< glossary_tooltip term_id="controller" text="controller" >}} của CronJob kiểm tra xem nó đã bỏ lỡ bao nhiêu lần lịch trong khoảng thời gian từ lần lập lịch gần nhất đến hiện tại. Nếu có hơn 100 lần lịch bị bỏ lỡ, nó ghi lại một Event cảnh báo `TooManyMissedTimes` với thông báo dưới đây, và vẫn khởi chạy một Job cho lần lịch bị bỏ lỡ gần nhất. Các Job cho những lần lịch bị bỏ lỡ trước đó sẽ không bao giờ được khởi chạy, dù có bao nhiêu lần đi nữa.

```
too many missed start times. Set or decrease .spec.startingDeadlineSeconds or check clock skew
```
Hành vi này áp dụng cho việc lập lịch bù (catch-up) và không có nghĩa là CronJob sẽ ngừng chạy.  

Ví dụ, khi dùng `concurrencyPolicy: Forbid`, các Job chạy lâu có thể khiến một số thời điểm theo lịch bị bỏ qua, nhưng một Job mới vẫn có thể được tạo khi Job trước hoàn thành.

Cần lưu ý rằng nếu trường `startingDeadlineSeconds` được đặt (không phải `nil`), controller sẽ đếm số Job bị bỏ lỡ tính từ giá trị `startingDeadlineSeconds` đến hiện tại thay vì từ lần lập lịch gần nhất đến hiện tại. Ví dụ, nếu `startingDeadlineSeconds` là `200`, controller đếm số Job bị bỏ lỡ trong 200 giây gần nhất.

Một CronJob được tính là bị bỏ lỡ nếu nó không được tạo vào thời điểm theo lịch. Ví dụ, nếu `concurrencyPolicy` được đặt thành `Forbid` và CronJob được thử lập lịch trong khi lần lập lịch trước vẫn đang chạy, thì nó sẽ được tính là bị bỏ lỡ.

Ví dụ, giả sử một CronJob được đặt để lập lịch một Job mới mỗi phút bắt đầu từ `08:30:00`, và trường
`startingDeadlineSeconds` của nó không được đặt. Nếu CronJob controller tình cờ
ngừng hoạt động từ `08:29:00` đến `10:21:00`, sẽ có hơn 100 lần lịch bị bỏ lỡ. Khi controller hoạt động trở lại, nó ghi lại cảnh báo trên và khởi chạy một Job, cho lần lịch gần nhất. Các lần lịch bị bỏ lỡ trước đó không chạy.

Để minh họa thêm khái niệm này, giả sử một CronJob được đặt để lập lịch một Job mới mỗi phút bắt đầu từ `08:30:00`, và
`startingDeadlineSeconds` của nó được đặt là 200 giây. Nếu CronJob controller tình cờ
ngừng hoạt động trong cùng khoảng thời gian như ví dụ trước (`08:29:00` đến `10:21:00`,) Job vẫn sẽ bắt đầu lúc 10:22:00. Điều này xảy ra vì controller lúc này kiểm tra số lần lịch bị bỏ lỡ trong 200 giây gần nhất (tức là 3 lần lịch bị bỏ lỡ), thay vì tính từ lần lập lịch gần nhất đến hiện tại.

CronJob chỉ chịu trách nhiệm tạo các Job khớp với lịch của nó, còn
Job lại chịu trách nhiệm quản lý các Pod mà nó đại diện.

## {{% heading "whatsnext" %}}

* Tìm hiểu về [Pod](/docs/concepts/workloads/pods/) và
  [Job](/docs/concepts/workloads/controllers/job/), hai khái niệm
  mà CronJob dựa vào.
* Đọc về [định dạng](https://pkg.go.dev/github.com/robfig/cron/v3#hdr-CRON_Expression_Format)
  chi tiết của các trường `.spec.schedule` trong CronJob.
* Để biết hướng dẫn tạo và làm việc với CronJob, cũng như một ví dụ
  về manifest CronJob,
  xem [Chạy các tác vụ tự động với CronJob](/docs/tasks/job/automated-tasks-with-cron-jobs/).
* `CronJob` là một phần của Kubernetes REST API.
  Đọc tài liệu tham chiếu API {{< api-reference page="batch/cron-job-v1" >}}
  để biết thêm chi tiết.
