# BUG_FIX_REPORT — B01–B15

Bằng chứng: ID kiểm thử trong `tests/results/TEST_RESULTS.md` (chạy cục bộ, Chromium headless, CSP bắt buộc).
"Live" = phải kiểm trên Netlify thật; hiện chưa có staging.

| ID | Yêu cầu | Trạng thái | Cách sửa / lý do | Bằng chứng |
|---|---|---|---|---|
| B01 | Quote cập nhật hoặc vô hiệu khi đổi thiết kế/số lượng | PASS | Chữ ký thiết kế + số lượng; khi đổi: cảnh báo, khoá nút gửi, nút 作り直す | B01 |
| B02 | Validate email/điện thoại theo kênh | PASS | Kiểm tra riêng email, số Nhật, LINE ID, Zalo | B02, F07 |
| B03 | JSON giữ X/Y = 0 | PASS | `fin()` thay cho `||` | B03 |
| B04 | Test/fixture chạy từ gói bàn giao | PASS | `tests/run_tests.py` + `tests/fixtures/`, tự bật máy chủ | B04 |
| B05 | mm chưa hiệu chuẩn ghi 目安 | PASS (hiển thị) | Nhãn 目安（未校正） trên canvas và trong nội dung báo giá. Hiệu chuẩn thật cần số đo phôi của chủ | B05 |
| B06 | Giá chưa xác nhận không hiện như giá chính thức | PASS | Giá thêu, phí logo = null → 要見積もり. Thêm ghi chú thuế đang xác nhận | P01, B06 |
| B07 | Gửi yêu cầu có xác nhận lưu, fallback trung thực | PASS cục bộ / NOT TESTED live | Chỉ báo thành công khi có trang xác nhận; fallback LINE/email ghi rõ まだ送信されていません | F01–F05, B07 |
| B08 | Đổi tên/liên hệ/size/khu vực không dùng quote cũ | PASS | Thông tin khách nằm trong chữ ký quote | B08 |
| B09 | Import/draft khôi phục số lượng, sản phẩm, mặt | PASS | `quoteSnapshot.qty`, `current.product/view` | S20, S21 |
| B10 | Nội dung dài không bị cắt | PASS | Form là cách gửi chính (không giới hạn 1800 ký tự). Fallback: app nhận lời nhắn ngắn, toàn văn tự chép; lỗi clipboard có thông báo | F01, B07 |
| B11 | Export gộp mọi mặt đúng 2048/4096 | PASS | Ô lưới tính theo kích thước đã chọn | S19 |
| B12 | Không YOUR-DOMAIN; robots/sitemap 200 | PASS cục bộ / NOT TESTED live | URL thật https://saigon1958.com/ | Q01 |
| B13 | Pháp lý, privacy đầy đủ trước launch | **BLOCKED** | Khung `tokushoho.html`, `privacy.html` (noindex, 準備中). Chủ phải cung cấp thông tin thật | — |
| B14 | Chỉ publish dist, không lộ source cũ/docs/test/secret | PASS | `netlify.toml` publish = dist; test liệt kê đúng 11 tệp | Q01 |
| B15 | Form tự gửi ảnh thiết kế; kiểm tra tệp ở storage | PASS cục bộ / NOT TESTED live | Ảnh JPEG các mặt tự đính kèm. Chưa kiểm tệp trên Netlify thật | F01 |

## Thay đổi V4 theo phản biện của ChatGPT
1. **Clipboard không thay form.** Form là CTA chính; clipboard chỉ trong mục gập 「LINE・メールで送る場合」, có báo lỗi khi chép không được.
2. **総額表示.** Không tự thêm hay bỏ 税込. Thêm cờ `prices.taxStatus`: khi chủ xác nhận mọi số là tổng tiền khách trả, đặt `'included'`, trang sẽ ghi 「表示金額はすべて税込です」.
3. **HTTP 200 không chứng minh đã lưu.** Xem B07.
