# Tự đăng Instagram

- `queue.json`: hàng chờ. Mỗi mục: `id`, `status` (draft → approved → posted / failed),
  `type` (image | carousel | reel | story), `publish_at` (giờ Nhật), `media` (đường dẫn trong `ig/`), `caption`.
- Chỉ mục **approved** mới được đăng. Claude thêm bài ở dạng draft, chủ duyệt caption rồi mới đổi sang approved.
- `ig/`: ảnh JPEG / video mp4. Meta tải media qua CDN jsDelivr của repo (ghim commit), không cần Netlify deploy.
- `prepare.py`: chuyển ảnh/video và thêm bài nháp. `ig_post.py`: đăng bài, `ig_post.py whoami`: kiểm tra token.
- API: Instagram API with Unified Login (graph.facebook.com v26.0). App mới không dùng được Instagram Login (graph.instagram.com).
- Workflow `instagram-post.yml` chạy 19:05 JST mỗi ngày, mỗi lần tối đa 1 bài. Chạy tay ở tab Actions (mặc định chạy thử).
- Secret: `IG_TOKEN` (token system user tạo trong App Dashboard, nên chọn không hết hạn). Tuỳ chọn biến `IG_USER_ID`.
- Token hết hạn: workflow lỗi, GitHub email báo; tạo token mới và cập nhật secret.
- Lỗi: mục chuyển `failed` kèm `error`; GitHub gửi email báo workflow lỗi. Đổi lại `approved` để thử lại.
- Gỡ toàn bộ: xoá `.github/workflows/instagram-*.yml` (hoặc Disable workflow trong tab Actions).
