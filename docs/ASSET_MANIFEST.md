# ASSET_MANIFEST

Hiện **không có ảnh sản phẩm thật**. Mọi hình sản phẩm là hình vẽ SVG, trang ghi rõ 「サイト内の商品画像はイラストです」 và nhãn 「イラスト表示・サイズは目安（未校正）」 trong Studio.
`og-image.png`, `favicon.svg`, `apple-touch-icon.png`: đồ hoạ thương hiệu do Claude vẽ (không phải ảnh sản phẩm), quyền sử dụng thuộc chủ cửa hàng.

## Ảnh cần có
Quy tắc chung: ảnh phẳng 2D chụp thẳng, không người mẫu, không nhăn, nền sạch #ECE8E1, cùng ánh sáng và tỉ lệ giữa các mặt. Bản gốc ≥2048 px; website dùng bản WebP đã tối ưu. Ảnh AI phải ghi "イメージ" và nguồn trong bảng này.

| product_id | Mặt | Tệp | Định dạng | Kích thước gốc | Mục đích | Quyền | Trạng thái |
|---|---|---|---|---|---|---|---|
| tee | front | assets/products/tshirt/front.webp | WebP | 2048×2048 | Studio + catalog | Ảnh chụp phôi thật của shop (ưu tiên) | Thiếu |
| tee | back | assets/products/tshirt/back.webp | WebP | 2048×2048 | Studio | như trên | Thiếu |
| tee | sl / sr | assets/products/tshirt/sleeve-left.webp, sleeve-right.webp | WebP | 2048×2048 | Studio | như trên | Thiếu |
| jeans | front | assets/products/baggy/front.webp | WebP | 2048×2732 (dọc) | Studio + catalog | Cùng 1 quần xám, 4 mặt đồng bộ | Thiếu |
| jeans | back | assets/products/baggy/back.webp | WebP | 2048×2732 | Studio | như trên | Thiếu |
| jeans | left / right | assets/products/baggy/left-side.webp, right-side.webp | WebP | 2048×2732 | Studio | như trên | Thiếu |
| hood | front/back/sl/sr | assets/products/hoodie/front, back, sleeve-left, sleeve-right .webp | WebP | 2048×2048 | Minh hoạ (đồ khách gửi) | Ảnh AI được, ghi イメージ | Thiếu |
| tote | front | assets/products/bags/tote-front.webp | WebP | 2048×2048 | Minh hoạ (đồ khách gửi) | Ảnh AI được | Thiếu |
| shoe | side | assets/products/shoes/side.webp | WebP | 2048×1536 | Minh hoạ (đồ khách gửi) | Ảnh AI được | Thiếu |
| gallery | — | assets/gallery/*.webp | WebP | ≥1600 | Mẫu đã thêu | **Chỉ ảnh thật** của shop | Thiếu |

Prompt gợi ý cho ChatGPT: xem `docs/YC-007.md` mục P2.
Đường dẫn khớp với `imgPath` trong `views` của `dist/index.html`. Sau khi có ảnh: đặt vào `dist/` theo đúng đường dẫn, gán `img` bằng `imgPath`, rồi **đo phôi thật** để hiệu chỉnh `pxPerMm` và đặt `calibrated: true`. Nhãn kích thước vẫn ghi 目安 cho đến khi sửa chữ `real_badge`; chỉ bỏ 目安 khi đã đo thật.
