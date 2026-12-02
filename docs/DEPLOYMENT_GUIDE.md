# DEPLOYMENT_GUIDE

## Hiện trạng (kiểm tra 2026-12-02 qua Netlify)
- Project `charming-faun-29d7b9` (site id `513a664c-a5ae-4e73-b9b0-21ce7f909787`), plan `nf_team_dev`.
- Production: deploy `6b0a784d36694df1e5a18af9` (bản V3, kéo-thả thủ công). **Chưa đổi.**
- Repo GitHub **không** nối deploy tự động. Push lên GitHub không làm đổi website.
- Form detection: đã bật. Chưa có form nào được ghi nhận, vì chưa deploy bản có form.
- Deploy không phải production yêu cầu đăng nhập Netlify (SSO team login). Chỉ thành viên team xem được staging.
- Chủ đã duyệt **1 lần deploy staging** (29/11). Đến 02/12 lượt này **chưa dùng**.

## Deploy staging (bản nháp, KHÔNG phải production)
Không kéo-thả thư mục vào trang Deploys của Netlify: cách đó publish thẳng lên **production**.
Dùng Netlify CLI. Mặc định CLI tạo bản nháp (draft), chỉ lên production khi có `--prod`.

Cần Node.js (nếu chưa có: `winget install OpenJS.NodeJS.LTS`).

```powershell
# Windows PowerShell, trong thư mục repo (nhánh ui/yc-007)
npx netlify-cli login
npx netlify-cli deploy --dir=dist --site=513a664c-a5ae-4e73-b9b0-21ce7f909787 --message "YC-007 V4 staging"
# KHÔNG thêm --prod
```
CLI in ra "Website draft URL" dạng `https://<id>--charming-faun-29d7b9.netlify.app`. Mỗi lần deploy tốn credit Netlify, nên gom thay đổi lại rồi mới deploy.

## Kiểm tra trên staging (sau khi deploy)
1. Mở draft URL (đăng nhập Netlify). Trang chạy, không có ô báo lỗi.
2. Header: Chrome → F12 → Network → chọn tài liệu đầu tiên → Response Headers phải có `x-content-type-options: nosniff`, `x-frame-options: DENY`, `content-security-policy-report-only`. Tab Console không có dòng "Content Security Policy".
3. `/robots.txt`, `/sitemap.xml`, `/quote-received`, `/tokushoho`, `/privacy` mở được.
4. Form: gửi **1 yêu cầu thử bằng dữ liệu giả** (email của chính chủ, nội dung "TEST"). Trang phải hiện 受付番号. Netlify → Forms → `quote` phải có bản ghi cùng mã, mở được tệp `design-preview`. Nếu bản ghi nằm trong Spam: bấm "Mark as verified". Xoá bản ghi thử sau khi kiểm.
5. Điện thoại thật (iPhone/Android): mở Studio, thêm chữ, kéo, gửi form thử.
6. PageSpeed Insights cho draft URL (nếu SSO chặn, chạy sau khi lên production).

## Lên production (chỉ khi chủ duyệt cuối)
Hai cách, chọn một:
- Netlify → Deploys → chọn bản draft đã kiểm → **Publish deploy** (không tốn thêm build).
- Hoặc `npx netlify-cli deploy --dir=dist --site=... --prod`.
Sau đó merge nhánh `ui/yc-007` vào `main` trên GitHub để repo khớp với website.

## Quay lại bản cũ (rollback)
- Netlify → Deploys → `6b0a784d36694df1e5a18af9` (V3) → **Publish deploy**. Mất khoảng 1 phút, không cần build.
- Mã cũ: `main` commit `fcb9b69`.
- Nếu chỉ header gây lỗi: xoá `dist/_headers`, deploy lại.

## Sửa giá khi chủ chốt
Trong `dist/index.html`, khối `prices`:
- `tierYen: [5cm, 10cm, 15cm, 20cm, 25cm]` (JPY), `logoDesignYen`.
- `taxStatus: 'included'` khi mọi số là tổng tiền khách trả.
Khối cấu hình nằm trong `<script>`, nên sau khi sửa giá **luôn chạy** `python3 tools/csp-hashes.py`, rồi `python3 tests/run_tests.py`.
