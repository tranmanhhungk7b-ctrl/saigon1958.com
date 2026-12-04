# CHANGELOG

## V4 (đang nghiệm thu) — 2026-12-02, nhánh `ui/yc-007`
Chưa deploy staging hay production. "V4" là tên mục tiêu, chưa phải bản đã hoàn thiện.
- Form báo giá: gửi tới `/quote-received`; chỉ báo 「送信しました」 khi phản hồi có dấu `ss-quote-received`. HTTP 200 không có dấu → báo "chưa xác nhận được", không báo thành công.
- Phân loại lỗi gửi: mất mạng, 4xx, 5xx, không xác nhận, quá dung lượng. Dữ liệu khách vẫn giữ, cho thử lại.
- Thêm `form-name`, trang `quote-received.html` (noindex, không có trong sitemap).
- Ảnh tham khảo: kiểm tra chữ ký tệp thật PNG/JPEG/WebP, không tin đuôi tệp. Tổng tệp đính kèm ≤7 MB (Netlify giới hạn 8 MB/yêu cầu).
- Giá: thêm `prices.taxStatus = 'unconfirmed'`. Trang ghi "đang xác nhận giá đã gồm thuế hay chưa", bỏ khẳng định 税込 ở FAQ phí ship.
- Analytics: module tắt mặc định (`analytics.enabled = false`, không có Measurement ID). Có danh sách sự kiện và giá trị cho phép, banner đồng ý/từ chối/rút lại.
- `tests/run_tests.py` chạy trên `dist/` với CSP bắt buộc và mô phỏng Netlify Forms: 55 PASS / 0 FAIL / 3 NOT TESTED.

## YC-007 vòng 1 — 2026-11-29
- Bỏ Before/After trang chủ; sửa B08–B11; giá chưa chốt → 要見積もり; SEO cơ bản; chỉ publish `dist/`; khung trang pháp lý.
- Bảo mật: `dist/_headers`, CSP Report-Only theo hash, sửa lỗi `__proto__` khi nhập JSON.
- Form Netlify Forms 8 nhóm trường, tự đính kèm ảnh thiết kế.

## V3 — 2026-11-28
Bản Premium do Claude dựng; đang chạy trên production (deploy 6b0a784d, main fcb9b69).
