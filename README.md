# saigon1958.com — SAIGON STITCH

Website thêu theo yêu cầu (JA mặc định, VI/EN). Một trang tĩnh, không cần build server.

## Cấu trúc
| Thư mục / tệp | Vai trò |
|---|---|
| `dist/` | **Thư mục duy nhất được publish.** `index.html` là mã nguồn chính (HTML + CSS + JS trong 1 tệp). |
| `dist/_headers` | Header bảo mật và CSP cho Netlify. Hash CSP tính bằng `tools/csp-hashes.py`. |
| `dist/quote-received.html` | Trang xác nhận của form báo giá (noindex). **Không xoá**: trang chủ dựa vào nó để biết Netlify đã nhận yêu cầu. |
| `tools/csp-hashes.py` | Tính lại hash CSP sau khi sửa `<script>`. |
| `tests/run_tests.py` | Bộ kiểm thử tự chứa (Playwright + Chromium) chạy trên `dist/`. |
| `docs/` | Tài liệu bàn giao: xem danh sách bên dưới. |

Mã nguồn chính là `dist/index.html`. Bản V3 nhiều tệp (`js/`, `css/`, `config/`) trong ZIP tham chiếu ngày 28/11 **không còn dùng**, để tránh sửa hai bản rồi lệch nhau.

## Sửa và kiểm tra
```bash
# 1. Sửa dist/index.html (giá, chữ, sản phẩm nằm trong khối window.SS_CONFIG và window.SS_I18N)
# 2. Nếu đã sửa <script>: cập nhật hash CSP
python3 tools/csp-hashes.py
# 3. Chạy kiểm thử
pip install playwright && python -m playwright install chromium
python3 tests/run_tests.py          # kết quả: tests/results/TEST_RESULTS.md
```

## Tài liệu
- `docs/CHANGELOG.md`: thay đổi theo phiên bản
- `docs/BUG_FIX_REPORT.md`: B01–B15
- `docs/TEST_REPORT.md`: kết quả kiểm thử, việc chưa kiểm
- `docs/DEPLOYMENT_GUIDE.md`: deploy staging, production, rollback
- `docs/SECURITY_PRIVACY.md`: header, CSP, form, dữ liệu cá nhân
- `docs/ANALYTICS_EVENT_MAP.md`: GA4, sự kiện, cách bật
- `docs/DATA_SCHEMA.md`: cấu trúc dữ liệu đơn hàng
- `docs/ASSET_MANIFEST.md`: ảnh cần có
- `docs/OWNER_ACTIONS.md`: việc chủ cửa hàng cần làm
- `docs/YC-007.md`: ghi chú vòng 1 (29/11)
