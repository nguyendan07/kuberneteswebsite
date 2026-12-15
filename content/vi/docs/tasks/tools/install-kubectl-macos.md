---
reviewers:
- truongnh1992
title: Cài đặt và cấu hình kubectl trên macOS
content_type: task
weight: 10
---

## {{% heading "prerequisites" %}}

Bạn cần sử dụng phiên bản kubectl chênh lệch không quá một phiên bản minor so với cluster của bạn.
Ví dụ, một client v{{< skew currentVersion >}} có thể giao tiếp với các control plane
v{{< skew currentVersionAddMinor -1 >}}, v{{< skew currentVersionAddMinor 0 >}}
và v{{< skew currentVersionAddMinor 1 >}}.
Sử dụng phiên bản kubectl mới nhất tương thích giúp tránh các sự cố không lường trước.

## Cài đặt kubectl trên macOS

### Cài đặt kubectl binary với curl trên macOS

1. Tải về phiên bản mới nhất:

    ```		 
    curl -LO "https://dl.k8s.io/release/$(curl -LS https://dl.k8s.io/release/stable.txt)/bin/darwin/amd64/kubectl"
    ```

    Để tải về phiên bản cụ thể, hãy thay thế phần `$(curl -LS https://dl.k8s.io/release/stable.txt)` trong câu lệnh với phiên bản cụ thể. 

    Ví dụ, để tải về phiên bản {{< skew currentPatchVersion >}} trên macOS, gõ:
		  
    ```
    curl -LO https://dl.k8s.io/release/v{{< skew currentPatchVersion >}}/bin/darwin/amd64/kubectl
    ```

2. Tạo kubectl binary thực thi.

    ```
    chmod +x ./kubectl
    ```

3. Đưa bản binary vào biến môi trường PATH của bạn.

    ```
    sudo mv ./kubectl /usr/local/bin/kubectl
    ```
4. Kiểm tra chắc chắn rằng phiên bản bạn cài là mới nhất:

    ```
    kubectl version
    ```

### Cài đặt với Homebrew trên macOS

Nếu bạn đang trên macOS và sử dụng trình quản lý gói [Homebrew](https://brew.sh/), bạn có thể cài đặt kubectl với Homebrew.

1. Chạy câu lệnh cài đặt:

    ```
    brew install kubectl 
    ```
    hoặc 
    
    ```
    brew install kubernetes-cli
    ```

2. Kiểm tra chắc chắn rằng phiên bản bạn cài là mới nhất:

    ```
    kubectl version
    ```

### Cài đặt với Macports trên macOS

Nếu bạn đang trên macOS và sử dụng trình quản lý gói [Macports](https://macports.org/), bạn có thể cài đặt kubectl với Macports.

1. Chạy câu lệnh cài đặt:

    ```
    sudo port selfupdate
    sudo port install kubectl
    ```
    
2. Kiểm tra chắc chắn rằng phiên bản bạn cài là mới nhất:

    ```
    kubectl version
    ```

## Xác minh cấu hình kubectl

{{< include "included/verify-kubectl.md" >}}

## Các tùy chọn cấu hình và plugin kubectl

### Kích hoạt shell autocompletion

kubectl hỗ trợ autocompletion cho Bash, Zsh, Fish và PowerShell, giúp bạn giảm thiểu việc phải gõ nhiều câu lệnh.

Bên dưới là các bước để thiết lập autocompletion cho Bash, Fish và Zsh.

{{< tabs name="kubectl_autocompletion" >}}
{{< tab name="Bash" include="included/optional-kubectl-configs-bash-mac.md" />}}
{{< tab name="Fish" include="included/optional-kubectl-configs-fish.md" />}}
{{< tab name="Zsh" include="included/optional-kubectl-configs-zsh.md" />}}
{{< /tabs >}}

## {{% heading "whatsnext" %}}

{{< include "included/kubectl-whats-next.md" >}}
