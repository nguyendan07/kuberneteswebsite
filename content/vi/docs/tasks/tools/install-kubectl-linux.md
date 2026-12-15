---
reviewers:
- truongnh1992
title: Cài đặt và cấu hình kubectl trên Linux
content_type: task
weight: 10
---

## {{% heading "prerequisites" %}}

Bạn cần sử dụng phiên bản kubectl chênh lệch không quá một phiên bản minor so với cluster của bạn.
Ví dụ, một client v{{< skew currentVersion >}} có thể giao tiếp với các control plane
v{{< skew currentVersionAddMinor -1 >}}, v{{< skew currentVersionAddMinor 0 >}}
và v{{< skew currentVersionAddMinor 1 >}}.
Sử dụng phiên bản kubectl mới nhất tương thích giúp tránh các sự cố không lường trước.

## Cài đặt kubectl trên Linux

### Cài đặt kubectl binary với curl trên Linux

1. Tải về phiên bản mới nhất với câu lệnh:

    ```
    curl -LO https://dl.k8s.io/release/`curl -LS https://dl.k8s.io/release/stable.txt`/bin/linux/amd64/kubectl
    ```

    Để tải về phiên bản cụ thể, hãy thay thế phần `$(curl -LS https://dl.k8s.io/release/stable.txt)` trong câu lệnh với một phiên bản cụ thể.

    Ví dụ như, để tải về phiên bản {{< skew currentPatchVersion >}} trên Linux, hãy nhập như sau:
    
    ```
    curl -LO https://dl.k8s.io/release/v{{< skew currentPatchVersion >}}/bin/linux/amd64/kubectl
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

### Cài đặt kubectl sử dụng trình quản lý gói

{{< tabs name="kubectl_install" >}}
{{< tab name="Ubuntu, Debian or HypriotOS" codelang="bash" >}}
sudo apt-get update && sudo apt-get install -y apt-transport-https ca-certificates curl gnupg
sudo mkdir -p -m 755 /etc/apt/keyrings
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.33/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
sudo chmod 644 /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.33/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo chmod 644 /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-get install -y kubectl
{{< /tab >}}
{{< tab name="CentOS, RHEL or Fedora" codelang="bash" >}}cat <<EOF | sudo tee /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.33/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.33/rpm/repodata/repomd.xml.key
EOF
sudo yum install -y kubectl
{{< /tab >}}
{{< /tabs >}}


### Cài đặt với snap

Nếu bạn đang sử dụng Ubuntu hoặc distro Linux khác hỗ trợ trình quản lý gói [snap](https://snapcraft.io/docs/core/install), thì kubectl đã có sẵn trong [snap](https://snapcraft.io/). 

1. Chuyển sang user snap và thực thi câu lệnh cài đặt:

    ```
    sudo snap install kubectl --classic
    ```

2. Kiểm tra phiên bản bạn vừa cài là mới nhất:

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
{{< tab name="Bash" include="included/optional-kubectl-configs-bash-linux.md" />}}
{{< tab name="Fish" include="included/optional-kubectl-configs-fish.md" />}}
{{< tab name="Zsh" include="included/optional-kubectl-configs-zsh.md" />}}
{{< /tabs >}}

## {{% heading "whatsnext" %}}

{{< include "included/kubectl-whats-next.md" >}}
