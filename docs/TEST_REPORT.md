# TEST_REPORT — YC-007 V4

Ngày: 2026-12-02 (JST). Nhánh `ui/yc-007`. Môi trường: chromium 153.0.8010.12 headless trên Linux, máy chủ nội bộ do `tests/run_tests.py` bật.

## Kết quả cục bộ: 55 PASS / 0 FAIL / 3 NOT TESTED
Chi tiết từng mục, bằng chứng: `tests/results/TEST_RESULTS.md` và `results.json`.

Điều kiện đặc biệt của lần chạy này:
- Header đọc từ `dist/_headers`; **CSP Report-Only được chuyển thành CSP bắt buộc** để mọi vi phạm đều làm hỏng trang và lộ ra trong test. Trang chạy không vi phạm.
- Netlify Forms được **mô phỏng**: máy chủ test trả trang xác nhận, lỗi 500, HTTP 200 không có dấu xác nhận, hoặc phản hồi chậm.

| Nhóm | ID | Nội dung |
|---|---|---|
| Regression B01–B15 | B01–B08, P01, S20, S21, S19, Q01 | Xem BUG_FIX_REPORT |
| Studio | S01–S31, S33 | 4 mặt quần, xoay/đổi cỡ, zoom/pan, căn, lưới, undo/redo 20 bước, ẩn/khoá, kiểu mũi, chữ vòm, thư viện, màu chỉ, kính lúp, mô phỏng, xuất PNG/JPEG/JSON, nháp, upload sai, XSS |
| Form | F01–F07 | Thành công có xác nhận, bấm 2 lần, 500, 200 không xác nhận, mất mạng, ảnh giả, email sai/thiếu nội dung |
| Analytics | A01–A03 | Tắt mặc định, danh sách cho phép, consent bật/từ chối/rút lại (ID thử chỉ có trong test) |
| Giao diện | L01, M01–M04, R01–R02 | 7 cỡ × JA/VI/EN, điện thoại chạm/pinch, giảm chuyển động, font bị chặn |
| Bảo mật/SEO | H01, Q01, S33 | Header, CSP hash, robots/sitemap/canonical, chỉ 11 tệp trong dist |

## Chưa kiểm (NOT TESTED / BLOCKED)
| Mục | Trạng thái | Lý do | Cần gì |
|---|---|---|---|
| Header, CSP, TLS trên Netlify thật | NOT TESTED | Chưa deploy staging; môi trường của Claude bị proxy chặn truy cập saigon1958.com | Deploy staging 1 lần (DEPLOYMENT_GUIDE) rồi kiểm theo checklist trong đó |
| Form gửi thật vào Netlify, tệp đính kèm, email thông báo | NOT TESTED | Như trên. Netlify hiện chưa ghi nhận form nào (chưa deploy bản có form) | Như trên + chủ cài email thông báo |
| Chống trùng phía máy chủ | BLOCKED | Netlify Forms không có khoá duy nhất. Hiện chỉ chống trùng phía trình duyệt + mã `request-id` để lọc trùng khi nhập vào Sheet | Nếu cần chặn tuyệt đối: thêm Netlify Function (cần duyệt) |
| Firefox, Safari, iOS, Android thật | NOT TESTED (X01) | Môi trường chỉ có Chromium | Chủ mở staging trên iPhone/Android |
| Lighthouse | NOT TESTED (X02) | Không có Lighthouse; số đo cục bộ không đại diện production | Chạy PageSpeed Insights trên staging |
| Gõ IME tiếng Nhật | NOT TESTED (X03) | Headless không mô phỏng IME | Thử tay |
| Search Console, GA4 thật | BLOCKED | Chưa có quyền, chưa có Measurement ID | OWNER_ACTIONS |
| Trang pháp lý (B13) | BLOCKED | Thiếu thông tin người bán | OWNER_ACTIONS |
