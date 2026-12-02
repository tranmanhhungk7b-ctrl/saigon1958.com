# OWNER_ACTIONS — việc chủ cửa hàng cần làm

Xếp theo thứ tự nên làm. Cột "Trong lúc chờ" là những gì website đang làm để không bịa số liệu.

| # | Việc | Đề xuất mặc định | Ảnh hưởng nếu chưa làm | Trong lúc chờ |
|---|---|---|---|---|
| 1 | **Deploy staging 1 lần** (đã duyệt 29/11, chưa dùng) bằng lệnh trong DEPLOYMENT_GUIDE | Làm ngay | Không kiểm được header, form thật | Kiểm thử cục bộ 55 PASS |
| 2 | Sau khi deploy: gửi 1 form thử, xem Netlify → Forms; bật email thông báo về hộp thư shop | Email: hộp Gmail riêng của shop | Không biết khi có khách gửi | — |
| 3 | Bật 2FA cho Netlify, GitHub, Google | Làm ngay | Rủi ro mất tài khoản | — |
| 4 | Giá thêu 5 bậc, phí logo, giá quần jeans | Theo bảng giá thử ChatGPT đề xuất, sau khi đo thời gian thật | Khách thấy 要見積もり, phải chờ báo giá | 要見積もり |
| 5 | Xác nhận ¥1,100, ¥430/¥600/¥660 đã gồm thuế chưa | Nếu là số tiền khách trả cuối cùng → đặt `taxStatus: 'included'` | Trang ghi "đang xác nhận thuế" | Ghi chú thuế |
| 6 | Thông tin 特定商取引法: tên người bán, địa chỉ, điện thoại (hoặc chọn công bố khi khách yêu cầu), thời gian giao, đổi trả, đồ khách gửi bị hỏng, phí ship 2 chiều | Hỏi 消費者庁 hoặc chuyên gia nếu muốn ẩn địa chỉ | **Chặn mở bán chính thức (B13)** | Trang 準備中, noindex |
| 7 | Chính sách bảo mật: thời gian lưu dữ liệu, ai được xem, cách xoá | Lưu 12 tháng sau khi giao xong; chỉ chủ xem | **Chặn mở form cho khách thật** | Khung 準備中 |
| 8 | Duyệt lên production | Sau khi 1, 2, 6, 7 xong | Website vẫn chạy V3 (có giá mẫu ¥500–¥2,500 không đúng) | V3 trên production |
| 9 | GA4 + Search Console | Bật sau khi có privacy; tạo property múi giờ Tokyo | Không có số liệu truy cập | Analytics tắt |
| 10 | Duyệt tạo Sheet đơn hàng (YC-003) ngoài AI Workspace | Theo DATA_SCHEMA | Quản lý đơn bằng tay | — |
| 11 | Ảnh phôi thật, số đo phôi | Theo ASSET_MANIFEST | Studio dùng hình minh hoạ, kích thước là 目安 | Nhãn イラスト・目安 |
| 12 | Gmail riêng cho shop, LINE公式アカウント | Gmail riêng ngay; LINE OA gói miễn phí | Thư khách lẫn thư cá nhân | mailto hiện tại |

**Lưu ý:** website đang chạy (V3) hiện giá thêu mẫu ¥500–¥2,500 và tổng 「参考概算」. Những số này chưa phải giá thật. Bản mới sửa việc này, nên việc 1 → 8 nên làm sớm.
