---
reviewers:
- truongnh1992
title: Cài đặt và cấu hình kubectl trên Windows
content_type: task
weight: 10
---

## {{% heading "prerequisites" %}}

Bạn cần sử dụng phiên bản kubectl chênh lệch không quá một phiên bản minor so với cluster của bạn.
Ví dụ, một client v{{< skew currentVersion >}} có thể giao tiếp với các control plane
v{{< skew currentVersionAddMinor -1 >}}, v{{< skew currentVersionAddMinor 0 >}}
và v{{< skew currentVersionAddMinor 1 >}}.
Sử dụng phiên bản kubectl mới nhất tương thích giúp tránh các sự cố không lường trước.

## Cài đặt kubectl trên Windows

### Cài đặt kubectl binary với curl trên Windows

1. Tải về phiên bản mới nhất {{< skew currentPatchVersion >}} từ [đường dẫn này](https://dl.k8s.io/release/v{{< skew currentPatchVersion >}}/bin/windows/amd64/kubectl.exe).

    Hoặc nếu bạn đã cài đặt `curl`, hãy sử dụng câu lệnh sau:

    ```
    curl -LO https://dl.k8s.io/release/v{{< skew currentPatchVersion >}}/bin/windows/amd64/kubectl.exe
    ```

    Để tìm ra phiên bản ổn định mới nhất, hãy xem [https://dl.k8s.io/release/stable.txt](https://dl.k8s.io/release/stable.txt).

2. Đưa bản binary vào biến môi trường PATH của bạn.
3. Kiểm tra chắn chắn phiên bản `kubectl` giống với bản đã tải về:

    ```
    kubectl version
    ```
{{< note >}}
[Docker Desktop cho Windows](https://docs.docker.com/docker-for-windows/#kubernetes) thêm phiên bản `kubectl` riêng của nó vào PATH.
Nếu bạn đã cài đặt Docker Desktop trước đây, bạn có thể cần đặt đường dẫn PATH của bạn trước khi bản cài đặt Docker Desktop thêm 1 PATH vào hoặc loại bỏ `kubectl` của Docker Desktop.
{{< /note >}}

### Cài đặt với Powershell từ PSGallery

Nếu bạn đang ở trên Windows và sử dụng trình quản lý gói [Powershell Gallery](https://www.powershellgallery.com/), bạn có thể cài đặt và cập nhật kubectl với Powershell.

1. Thực thi các câu lệnh cài đặt sau (hãy đảm bảo bạn tự định nghĩa `DownloadLocation`):

    ```
    Install-Script -Name install-kubectl -Scope CurrentUser -Force
    install-kubectl.ps1 [-DownloadLocation <path>]
    ```
    
    {{< note >}}Nếu bạn không định nghĩa `DownloadLocation`, `kubectl` sẽ được cài đặt ở thư mục temp của user.{{< /note >}} 
    
    Bản cài đặt sẽ tạo ra `$HOME/.kube` và hướng dẫn để tạo ra file cấu hình

2. Kiểm tra chắc chắn rằng phiên bản bạn cài là mới nhất:

    ```
    kubectl version
    ```

    {{< note >}}Cập nhật của bản cài đặt sẽ được thực hiện khi chạy lại các câu lệnh từ bước 1.{{< /note >}}

### Cài đặt trên Windows sử dụng Chocolatey hoặc Scoop

Để cài đặt kubectl trên Windows bạn có thể sử dụng trình quản lý gói [Chocolatey](https://chocolatey.org) hoặc bộ cài đặt câu lệnh [Scoop](https://scoop.sh).
{{< tabs name="kubectl_win_install" >}}
{{% tab name="choco" %}}

    choco install kubernetes-cli

{{% /tab %}}
{{% tab name="scoop" %}}

    scoop install kubectl

{{% /tab %}}
{{< /tabs >}}
2. Kiểm tra chắc chắn rằng phiên bản bạn cài là mới nhất:

    ```
    kubectl version
    ```

3. Di chuyển tới thư mục home của bạn:

    ```
    cd %USERPROFILE%
    ```
4. Tạo thư mục `.kube`:

    ```
    mkdir .kube
    ```

5. Di chuyển tới thư mục `.kube` bạn vừa mới tạo:

    ```
    cd .kube
    ```

6. Cấu hình kubectl để sử dụng Kubernetes cluster từ xa:

    ```
    New-Item config -type file
    ```
    
    {{< note >}}Chỉnh sửa file cấu hình với trình soạn thảo văn bản, như là Notepad.{{< /note >}}

## Xác minh cấu hình kubectl

{{< include "included/verify-kubectl.md" >}}

## Các tùy chọn cấu hình và plugin kubectl

### Kích hoạt shell autocompletion

kubectl hỗ trợ autocompletion cho Bash, Zsh, Fish và PowerShell, giúp bạn giảm thiểu việc phải gõ nhiều câu lệnh.

Bên dưới là các bước để thiết lập autocompletion cho PowerShell.

{{< include "included/optional-kubectl-configs-pwsh.md" >}}

## {{% heading "whatsnext" %}}

{{< include "included/kubectl-whats-next.md" >}}
