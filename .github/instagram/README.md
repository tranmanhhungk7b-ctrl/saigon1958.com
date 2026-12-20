# Tự đăng Instagram

- `queue.json`: hàng chờ. Mỗi mục: `id`, `status` (draft → approved → posted / failed),
  `type` (image | carousel | reel | story), `publish_at` (giờ Nhật), `media` (đường dẫn trong `ig/`), `caption`.
- Chỉ mục **approved** mới được đăng. Claude thêm bài ở dạng draft, chủ duyệt caption rồi mới đổi sang approved.
- `ig/`: ảnh JPEG / video mp4 công khai trên saigon1975.com (Meta tải media qua link này).
- `prepare.py`: chuyển ảnh/video và thêm bài nháp. `ig_post.py`: đăng bài, `ig_post.py refresh`: gia hạn token.
- Workflow `instagram-post.yml` chạy 19:05 JST mỗi ngày, mỗi lần tối đa 1 bài. Chạy tay ở tab Actions (mặc định chạy thử).
- Secrets: `IG_TOKEN` (token Instagram), `GH_PAT` (để tự gia hạn token).
- Lỗi: mục chuyển `failed` kèm `error`; GitHub gửi email báo workflow lỗi. Đổi lại `approved` để thử lại.
- Gỡ toàn bộ: xoá `.github/workflows/instagram-*.yml` (hoặc Disable workflow trong tab Actions).
