# ANALYTICS_EVENT_MAP

**Trạng thái: TẮT.** `analytics: { enabled: false, measurementId: null }` trong `dist/index.html`. Không có mã giả, không gọi Google.
Sự kiện vẫn được ghi trong bộ nhớ trình duyệt (`__SS.AN.log`) để kiểm thử, **không gửi đi đâu**.

## Sự kiện
| Sự kiện | Khi nào | Tham số (chỉ nhận giá trị trong danh sách) |
|---|---|---|
| page_view | GA4 tự gửi khi tải trang | (mặc định GA4) |
| view_item | Chọn sản phẩm | product_id, category (shop/own) |
| studio_open | Studio hiện trên màn hình lần đầu | product_id, language |
| design_start | Thêm lớp đầu tiên | product_id, view |
| design_export | Xuất PNG/JPEG/JSON | product_id, format, resolution |
| quote_created | Tạo văn bản báo giá (cách gửi dự phòng) | product_id, quote_status (pending/estimated) |
| quote_submit_attempt | Bấm gửi form | product_id, language |
| quote_submit_success | **Chỉ khi Netlify xác nhận** | product_id, language |
| quote_submit_error | Gửi lỗi | error_category (network/http_4xx/http_5xx/unverified/too_big/other) |
| contact_click | Bấm email/LINE | channel |

- Tên sự kiện ngoài danh sách bị bỏ (ví dụ `purchase`). Giá trị lạ bị bỏ (test A02).
- Không bao giờ gửi: tên, email, điện thoại, địa chỉ, chữ thêu, ảnh, JSON, mã yêu cầu.
- Lead = `quote_submit_success`. Trong GA4 đánh dấu sự kiện này là "Key event". Không dùng thêm `generate_lead` để tránh đếm 2 lần.

## Cách bật (khi chủ duyệt)
1. Chủ tạo GA4 property, múi giờ **Asia/Tokyo**, tiền tệ JPY; tắt Google signals; lấy Measurement ID `G-XXXXXXXXXX`.
2. Cập nhật `privacy.html`: ghi rõ dùng Google Analytics, mục đích, cách từ chối.
3. Sửa `dist/index.html`: `analytics: { enabled: true, measurementId: 'G-...' }`.
4. Sửa `dist/_headers` (cả hai dòng CSP nếu đã bắt buộc):
   - `script-src` thêm `https://www.googletagmanager.com`
   - `connect-src` thêm `https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com`
   - `img-src` thêm `https://*.google-analytics.com https://www.googletagmanager.com`
5. `python3 tools/csp-hashes.py` → `python3 tests/run_tests.py` → deploy staging → GA4 DebugView kiểm từng sự kiện.

Khách chỉ bị theo dõi sau khi bấm 「許可する」. Có thể rút lại ở chân trang 「アクセス解析の設定」 (test A03).
Microsoft Clarity: hoãn. Nếu dùng, phải che Studio, form và ảnh khách.

## Search Console
Chủ xác minh quyền sở hữu domain (bản ghi DNS TXT hoặc tệp HTML do Google cấp), gửi `https://saigon1958.com/sitemap.xml`, kiểm tra URL. Hiện **BLOCKED** (chưa có quyền).
