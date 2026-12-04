# SECURITY_PRIVACY

## Header (dist/_headers)
| Header | Giá trị | Ghi chú |
|---|---|---|
| X-Content-Type-Options | nosniff | |
| X-Frame-Options + CSP frame-ancestors | DENY / 'none' | Chống nhúng trang vào iframe |
| Referrer-Policy | strict-origin-when-cross-origin | |
| Permissions-Policy | tắt camera, micro, vị trí, thanh toán… | |
| Cross-Origin-Opener-Policy | same-origin | |
| CSP bắt buộc | frame-ancestors, object-src 'none', base-uri 'self' | Không thể làm hỏng trang |
| CSP Report-Only | script-src theo hash, không 'unsafe-inline' | Test chạy ở chế độ BẮT BUỘC: 0 vi phạm |
| HSTS | Netlify tự gửi max-age=31536000 | Chưa dùng includeSubDomains/preload |

**Đề xuất chuyển CSP sang bắt buộc:** sau khi staging chạy ổn 1–2 tuần không có báo vi phạm, đổi tên dòng `Content-Security-Policy-Report-Only` thành `Content-Security-Policy` (gộp với dòng hiện có). Sau mỗi lần sửa `<script>` phải chạy `tools/csp-hashes.py`, nếu không trang sẽ hỏng khi CSP bắt buộc.
`style-src` vẫn cần `'unsafe-inline'` vì giao diện dùng nhiều `style=""`. Rủi ro thấp (không chạy được mã), giữ nguyên.

## Dữ liệu khách nhập
- Chữ thêu, tên lớp, ghi chú: luôn hiển thị qua `textContent` hoặc `esc()`; test S33 chèn `<img onerror>` không chạy.
- Nhập JSON: kiểm tra phiên bản, tối đa 40 lớp/mặt, toạ độ và kích thước bị kẹp trong giới hạn, bỏ khoá `__proto__`/`constructor`, ảnh chỉ nhận `data:image/png|jpeg|webp` ≤15 MB, tệp JSON ≤40 MB.
- Upload trong Studio: PNG/JPEG/WebP, ≤10 MB, ≤20 triệu điểm ảnh, giải mã thử trước khi dùng (SVG bị từ chối).
- Ảnh tham khảo trong form: ≤4 MB, kiểm tra **chữ ký tệp thật**; tổng đính kèm ≤7 MB.

## Form báo giá (Netlify Forms)
- Chỉ hỏi: email, sản phẩm/phôi, số lượng, nội dung, vị trí, kích thước, ảnh tham khảo, ghi chú. **Không hỏi địa chỉ, điện thoại.**
- Chống spam: honeypot `bot-field` + Akismet của Netlify.
- Chống trùng: khoá nút khi đang gửi và sau khi gửi; mã `request-id` duy nhất. Netlify **không** chặn trùng phía máy chủ.
- Chỉ báo thành công khi Netlify trả trang `/quote-received` (dấu `ss-quote-received`).
- Tệp khách gửi lưu trên Netlify, xem trong trang quản trị Forms (cần đăng nhập). Link tệp **không** công khai trên website, nhưng ai có link vẫn mở được: không chuyển tiếp link ra ngoài.

## Dữ liệu cá nhân (APPI)
- Dữ liệu cá nhân thu: email, nội dung thiết kế, ảnh khách gửi. Bên xử lý: Netlify (Mỹ), Google (nếu bật GA4).
- **Chưa quyết**: thời gian lưu, người được xem, cách xoá. Đề xuất mặc định: giữ submission 12 tháng sau khi giao hàng xong rồi xoá; chỉ chủ cửa hàng xem; khách yêu cầu xoá thì xoá trong Netlify Forms và Sheet.
- `privacy.html` đang là khung 準備中 (noindex). Phải có nội dung thật trước khi mở form cho khách thật.
- Không lưu dữ liệu khách trong repo, ZIP bàn giao, AI Workspace hay analytics.

## Tài khoản
Bật xác thực 2 bước (2FA) cho Netlify, GitHub và Google. Team Netlify hiện chưa bắt buộc 2FA.
Repo đang để **public**: không đưa khoá, mật khẩu, dữ liệu khách vào repo.
