# DATA_SCHEMA — dữ liệu đơn hàng

Một nguồn đơn chính: Google Sheet riêng **ngoài** AI Workspace, chỉ chủ có quyền. **Chưa tạo** (chờ chủ duyệt YC-003).
Netlify Forms là nơi nhận yêu cầu; Sheet là nơi quản lý. Không tạo thêm database thứ hai.

## Orders (1 dòng / yêu cầu)
| Cột | Ví dụ | Ghi chú |
|---|---|---|
| Order_ID | SS-261202-01 | Khoá chính, không dùng lại |
| Submission_ID | Q-261202-AB12 | `request-id` từ form; **dùng để lọc trùng** khi nhập |
| Received_at_JST | 2026-12-02 10:15 | |
| Source | form / email / line | |
| Source_ref | id submission Netlify / id chuỗi Gmail | Không ghi email khách ở đây |
| Quote_status | Mới / Chờ thông tin / Đã báo giá / Khách duyệt / Hủy | |
| Order_status | Chưa / Đã xác nhận / Đang sản xuất / Chờ giao / Đã giao | Tách khỏi thanh toán |
| Quote_JPY | 4,500 | Báo giá **không phải** doanh thu |
| Payment_status | Chưa / Đã nhận | |
| Paid_JPY | | Chỉ ghi khi đã nhận tiền |
| Due_date_confirmed | | |
| Shipping_status | | |
| Next_action | | |
| Updated_at_JST | | |

## Order_Items (1 dòng / mẫu thêu)
Item_ID, Order_ID, Product, Supply_type (shop/own), Size_color, Quantity, Design_ref (link riêng tư), Position, Width_mm, Height_mm, Size_tier, Thread_color, Font, Proof_status, Production_status, Stitch_count, Design_minutes, Item_price_JPY.

## Log
Event_ID (submission id / message id / webhookEventId), Processed_at_JST, Outcome, Error (đã lọc, không chứa dữ liệu khách).

## FAQ
FAQ_ID, Topic, Question_JP, Answer_JP, Answer_VI, Answer_EN, Policy_source, Approved (TRUE/FALSE). Chỉ dòng Approved được dùng trả lời khách.

## Quy tắc
- Thông tin liên hệ chỉ nằm trong Netlify Forms / Gmail. Địa chỉ chỉ hỏi khi giao hàng.
- Báo cáo 19:00 JST chỉ dùng mã, số lượng, trạng thái; không dùng tên, email.
- Sao lưu: File → Tải xuống .xlsx hằng tháng; thử khôi phục 1 lần bằng dữ liệu giả.
