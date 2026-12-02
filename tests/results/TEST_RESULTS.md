# Kết quả kiểm thử tự động

Trình duyệt: chromium 153.0.8010.12 (headless). Thời điểm: 2026-12-02 10:20

| ID | Kiểm thử | Kết quả | Bằng chứng |
|---|---|---|---|
| A01 | Analytics tắt mặc định: không banner, không tải Google, không gtag | PASS | yêu cầu tới Google=0; banner=False; gtag=undefined; sự kiện ghi trong bộ nhớ (không gửi đi)=[["design_start",{"product_id":"tee","view":"front"}],["quote_submit_attempt",{"product_id":"tee","language":"ja"}],["quote_submit_success",{"product_id":"tee","language":"ja"}]]; dữ liệu cá nhân trong sự kiện=[] |
| A02 | Analytics: chỉ nhận tên sự kiện và giá trị tham số trong danh sách cho phép | PASS | [["view_item",{"product_id":"tee","category":"shop"}],["contact_click",{}],["quote_submit_error",{}]] |
| A03 | Analytics bật (ID thử): banner đồng ý; từ chối → không tải; đồng ý → tải; rút lại được | PASS | banner lần đầu=True; từ chối → tải Google=0; tải lại không hỏi lại=True; mở lại từ chân trang=True; đồng ý → tải gtag.js=1 lần; rút lại → ga-disable=True. ID G-TEST123456 chỉ dùng trong test, không có trong mã. |
| B01 | Báo giá cũ bị vô hiệu khi đổi thiết kế/số lượng | PASS | mới tạo=[False, True, False]; sau đổi số lượng: cảnh báo hiện, nút sao chép bị khoá; tạo lại → hết cảnh báo, nội dung có "× 2"; thêm lớp → cảnh báo lại=True |
| B02 | Kiểm tra liên hệ theo kênh | PASS | [('email', 'abc@', True), ('email', 'a@b.jp', True), ('phone', '12345', True), ('phone', '090-1234-5678', True), ('line', 'ab', True), ('line', 'saigon.stitch', True), ('zalo', 'abc', True), ('zalo', '+84 90 123 4567', True)] |
| B03 | Nhập JSON giữ toạ độ X/Y = 0 (và chuyển đổi từ V2) | PASS | x,y=[0, 0]; file V2 được bổ sung mặc định stitch=satin, shape=straight |
| B04 | Kiểm thử chạy độc lập từ gói | PASS | fixture trong tests/fixtures, file lớn tạo tạm ở /tmp/ss-v3-8h_db_vj, máy chủ HTTP nội bộ cổng 46379 |
| B05 | Kích thước chưa hiệu chuẩn được ghi là tham khảo | PASS | badge="イラスト表示・サイズは目安（未校正）"; nội dung báo giá có ghi chú 目安. Chưa có số đo phôi thật để hiệu chuẩn (cần chủ tiệm). |
| B06 | Giá chưa xác nhận không hiện như giá chính thức; thuế ghi đang xác nhận | PASS | bảng bậc: 5×要見積もり, có ¥=False; ghi chú thuế ở ước tính=True, ở bảng giá=True; FAQ không còn khẳng định 税込=True |
| B07 | Cách gửi dự phòng (LINE/email) trung thực | PASS | nút mailto: và LINE (line.me/R/msg/text) chỉ mở ứng dụng; có ghi "まだ送信されていません"; không có thông báo đã gửi. Không có backend. |
| B08 | Đổi tên/liên hệ/size/khu vực → báo giá cũ bị khoá | PASS | {'#qName': [True, True], '#qContact': [True, True], '#qSizes': [True, True], '#qPref': [True, True]} |
| F01 | Form báo giá: chỉ báo thành công khi máy chủ trả trang xác nhận | PASS | gửi 1 lần; mã=Q-261202-N2GV; trường có trong yêu cầu=['form-name', 'email', 'product', 'qty', 'content', 'position', 'size', 'note', 'request-id', 'design-preview', 'bot-field']; ảnh thiết kế đính kèm=True; nút sau gửi="送信済み" |
| F02 | Form: bấm 2 lần nhanh chỉ gửi 1 lần | PASS | số lần máy chủ nhận=1 (máy chủ chậm 1,5 giây) |
| F03 | Form: máy chủ lỗi 500 → báo lỗi, giữ dữ liệu, không báo thành công | PASS | [True, '送信できませんでした。通信状況を確認して、もう一度お試しください。入力内容は残っています。', 'test.customer@example.jp', 'ghi chú thử', False] |
| F04 | Form: HTTP 200 nhưng không có dấu xác nhận → KHÔNG báo đã gửi | PASS | [True, '送信を確認できませんでした。お手数ですが、少し時間をおいて再度お試しいただくか、メール・LINEでご連絡ください。入力内容は残っています。'] |
| F05 | Form: mất mạng → báo lỗi, cho thử lại | PASS | sau lỗi: chưa báo thành công=True, nút vẫn bấm được=True; thử lại thành công |
| F06 | Form: ảnh tham khảo giả (đuôi .png nhưng không phải ảnh) bị chặn | PASS | báo lỗi=True, gửi đi=0; ảnh PNG thật → gửi được (1) |
| F07 | Form: email sai / thiếu nội dung bị chặn, không gửi | PASS | email sai báo lỗi=True, thiếu nội dung báo lỗi=True, gửi đi=0 |
| H01 | Header bảo mật và CSP bắt buộc (cục bộ, đọc từ dist/_headers) | PASS | nosniff=nosniff, XFO=DENY, script-src không unsafe-inline, hash: OK: hash CSP khớp; trang chạy với CSP BẮT BUỘC không vi phạm. Header trên Netlify thật: chưa kiểm (chưa deploy staging). |
| L01 | 7 cỡ màn hình × JA/VI/EN: không tràn ngang, không lỗi JS/CSP | PASS | 21 tổ hợp; lỗi={} |
| M01 | Điện thoại: chạm kéo, pinch zoom, bottom sheet (360/390/430) | PASS | {"360": {"sheet": "open", "layer_visible_above_sheet": true, "drag": true, "pinch": 2.3, "errors": 0, "scrollW": 360}, "390": {"sheet": "open", "layer_visible_above_sheet": true, "drag": true, "pinch": 2.3, "errors": 0, "scrollW": 390}, "430": {"sheet": "open", "layer_visible_above_sheet": true, "drag": true, "pinch": 2.3, "errors": 0, "scrollW": 430}} |
| M02 | Không tràn ngang ở 7 cỡ màn hình | PASS | {360: 360, 390: 390, 430: 430, 768: 768, 1024: 1024, 1440: 1440, 1920: 1920} |
| M03 | Giảm chuyển động | PASS | phần tử ẩn=0, scroll=auto, hero hiện ngay (width=440) |
| M04 | Font mạng bị chặn vẫn dùng được | PASS | thêm chữ được=True, lỗi=0 |
| P01 | Giá chưa chốt không bị tính: chỉ cộng phôi + ship, phần thêu vào 要見積もり | PASS | T03=1530, T04=2800, T05=3960, jeans=430+['ボディ代：お見積りが必要です'], bậc=[None, None, None, None, None, None, None, None, None, None, None, None], đồ gửi=[430, 430, 430] |
| Q01 | B12/B14/SEO: robots, sitemap, canonical, trang xác nhận noindex, chỉ publish dist | PASS | tệp trong dist=['404.html', '_headers', 'apple-touch-icon.png', 'favicon.svg', 'index.html', 'og-image.png', 'privacy.html', 'quote-received.html', 'robots.txt', 'sitemap.xml', 'tokushoho.html']; YOUR-DOMAIN=False; robots=200; sitemap có URL thật=True; canonical=https://saigon1958.com/; số h1=1 |
| R01 | Mở trang, JA mặc định, không có mẫu tự tính tiền | PASS | pageerror=0, console error=0, lang=ja |
| R02 | Đổi ngôn ngữ JA→VI→EN, giữ thiết kế, nhớ lựa chọn | PASS | [('vi', 'vi', 0, 1), ('en', 'en', 0, 1), ('ja', 'ja', 0, 1)]; sau tải lại=vi |
| S01 | Quần 4 mặt, lớp độc lập theo mặt | PASS | ['front', 'back', 'left', 'right'] → {'front': 1, 'back': 2, 'left': 3, 'right': 4} (hình minh họa, chưa có ảnh thật) |
| S02 | Kéo/đổi cỡ khi xoay 45°, giữ tỉ lệ | PASS | [360, 175, 60, 20] → [360, 175, 193, 20] (rộng tăng theo trục đã xoay, tâm giữ nguyên) |
| S03 | Zoom/pan/fit không đổi mm, vị trí, giá | PASS | viewBox pan=65.6 83.6 384.6 384.6, vừa vùng thêu=62.0 84.5 476.0 476.0; dữ liệu [193,360,1530] |
| S07 | Chọn nhiều lớp và căn trái | PASS | thông tin="2個を選択中", mép trái=[216, 216] |
| S08 | Hít vào trục giữa vùng thêu | PASS | x sau khi thả=300 (trục giữa=300), đường căn hiện=True |
| S09 | Lưới & thước (nút và phím G) | PASS | số đường lưới khi bật=232, sau phím G=0 |
| S10 | Hoàn tác/làm lại 20 bước (1 lần kéo = 1 bước) | PASS | 20 bước; y 251 → hoàn tác 175 → làm lại 251 |
| S11 | Ẩn/khoá/đổi thứ tự/xoá lớp | PASS | ẩn → tính giá 1 lớp; đổi thứ tự OK; khoá=True; còn 1 lớp sau khi xoá |
| S12 | Mô phỏng Satin/Tatami/Running khác nhau | PASS | (satin, tatami, running) → {'satin': (True, False, False), 'tatami': (False, True, False), 'running': (False, False, True)} |
| S13 | Chữ vòm/vòng tròn (SVG + xuất ảnh) | PASS | textPath vòm=True, vòng tròn=True; xuất canvas 600px |
| S14 | Nhiều dòng (tối đa 3), khoảng cách chữ | PASS | nhập 4 dòng → giữ 'A\nB\nC'; độ rộng chữ 209→329 khi tăng khoảng cách |
| S15 | Thư viện: tìm, lọc, yêu thích | PASS | tìm "桜"=1, lọc gothic=3, yêu thích=['cat'], lưu=["cat"] |
| S16 | Bảng màu chỉ có tên, 8 nhóm | PASS | 44 màu, 8 nhóm, chọn vàng kim → "ゴールド #D4AF37"; ghi chú màu mô phỏng có hiển thị |
| S17 | Kính lúp 2×/3×/5× | PASS | hiện=True, viewBox=276.53 176.53 46.95 46.95, đổi mức → 5× |
| S18 | Phát mô phỏng thêu | PASS | đang phát=True, xong sau 0.7s, canvas trở lại bình thường (1 lớp) |
| S19 | Xuất PNG 2K/4K, JPEG, gộp mọi mặt | PASS | {'#exPng-2048': [2048, 2048, 'image/png;'], '#exJpg-2048': [2048, 2048, 'image/jpeg'], '#exPng-4096': [4096, 4096, 'image/png;'], '#exAll-2048': [2048, 2048, 'image/png;']} |
| S20 | JSON xuất → nhập (ảnh logo, kiểu mũi, chữ cong) | PASS | khớp=True, logo=True, phiên bản lạ → t_import_ver |
| S21 | Lưu nháp, tải lại, mở nháp | PASS | sau tải lại trống (0 lớp), mở nháp khớp=True |
| S22 | Upload: hợp lệ / sai định dạng / >10MB / >20MP | PASS | {'not-an-image.png': '画像を読み込めませんでした。別のファイルをお試しください', 'big.png': 'ファイルが10MBを超えています。小さくしてから選んでください', 'huge.png': '画像が大きすぎます（2000万画素まで）。縮小してください'}; PNG hợp lệ 2→3 |
| S23 | Upload rồi đổi mặt ngay | PASS | {'front': 1, 'back': 0, 'sl': 0, 'sr': 0} |
| S24 | Số lượng không hợp lệ | PASS | {'0': True, '-1': True, '1.5': True, 'abc': True, '99999': True, '': True, '3': False} |
| S28 | Bàn phím: thêm chữ, mũi tên, Ctrl+D | PASS | dịch 15 đơn vị; Ctrl+D → 2 lớp |
| S29 | 20 lớp, kéo liên tục, không dựng lại panel | PASS | 60 lần di chuyển 1078ms (headless, gồm độ trễ Playwright); panel giữ nguyên=True |
| S30 | Hộp thoại có màu cố định | PASS | ['rgb(255, 255, 255)', 'rgb(18, 18, 18)', 'rgb(180, 35, 24)'] |
| S31 | Phong cách mẫu → studio | PASS | ['tee', 'back', 2, False] |
| S32 | Không còn Before/After trang chủ, không có anchor chết | PASS | phần tử ba=0, anchor chết=[] |
| S33 | Chống XSS ở nội dung chữ | PASS | thẻ img chèn vào trang=0; lệnh mạng khác=[]; fetch duy nhất là gửi form tới /quote-received=True |
| X01 | Chrome/Edge/Firefox/Safari/iOS/Android thật | NOT TESTED | Chỉ chạy chromium 153.0.8010.12 (headless, Linux). Chế độ điện thoại là giả lập Chromium (is_mobile, touch qua CDP), không phải Safari iOS hay Android thật. |
| X02 | Lighthouse / Core Web Vitals production | NOT TESTED | Không có Lighthouse trong môi trường. Đo cục bộ (máy chủ nội bộ, không giới hạn mạng): LCP≈168ms, CLS=0 — không đại diện cho production. |
| X03 | Gõ IME tiếng Nhật thật | NOT TESTED | Headless không mô phỏng được composition IME; mã đã xử lý compositionstart/compositionend. |
