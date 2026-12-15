# vi-pages

Nhánh này **chỉ** chứa workflow triển khai GitHub Pages cho bản dịch tiếng Việt của kubernetes.io. Nó không chứa mã nguồn của site, nên không có file nào trùng với `kubernetes/website` và đồng bộ với upstream không bao giờ gây conflict ở nhánh này.

Mỗi lần chạy, workflow (`.github/workflows/pages.yml`):

1. clone `kubernetes/website` (nhánh `main`, luôn mới nhất);
2. merge các nhánh của fork nêu trong `MERGE_BRANCHES` lên trên (`tools/merge_branches.sh`). Nhánh nào conflict hoặc không còn tồn tại thì bị bỏ qua và báo bằng cảnh báo, site vẫn được triển khai;
3. build riêng segment `vi` bằng đúng phiên bản Hugo và Node mà upstream ghim trong `netlify.toml`;
4. viết lại link để chạy được dưới đường dẫn con `/<repo>/` (`tools/rewrite_links.py`);
5. triển khai lên Pages.

## Chọn nội dung để triển khai

Actions → "Deploy Vietnamese site to GitHub Pages" → Run workflow, điền (để trống = mặc định):

| Muốn triển khai | base_repo | base_branch | merge_branches |
|---|---|---|---|
| Upstream `main` mới nhất kèm thay đổi của bạn (mặc định) | (trống) | (trống) | (trống) |
| Upstream `main` thuần, không kèm gì | (trống) | (trống) | `none` |
| `main` của fork | `nguyendan07/kuberneteswebsite` | `main` | `none` |
| Đúng nhánh `001-clean-orphan-vi-pages` như hiện có | `nguyendan07/kuberneteswebsite` | `001-clean-orphan-vi-pages` | `none` |

Lần chạy do push lên `vi-pages` luôn dùng mặc định.

## Thiết lập một lần

Settings → Pages → Source: **GitHub Actions**.

## Dùng hằng ngày

- Build lại: Actions → "Deploy Vietnamese site to GitHub Pages" → Run workflow (có thể nhập danh sách nhánh khác), hoặc push lên `vi-pages`.
- Thêm hoặc bỏ nhánh công việc: sửa `MERGE_BRANCHES` trong `pages.yml`. Khi PR đã được upstream merge thì có thể bỏ nhánh khỏi danh sách.
- Lịch chạy tự động (`schedule`) chỉ hoạt động trên nhánh mặc định. Muốn dùng, đặt `vi-pages` làm nhánh mặc định của fork và thêm `schedule:` vào workflow.

## Giới hạn

- Chỉ build tiếng Việt. Link tới trang chưa dịch, các ngôn ngữ khác và trang tiếng Anh được trỏ sang `https://kubernetes.io`.
- Tìm kiếm của site không hoạt động (upstream tạo chỉ mục bằng bước Pagefind riêng, workflow này không chạy bước đó).
- Build dùng môi trường `nonprod` (có `noindex`), để bản sao này không cạnh tranh với kubernetes.io trên công cụ tìm kiếm.
- Giới hạn kích thước của GitHub Pages là 1 GB. Bản build hiện tại khoảng 350 MB.
