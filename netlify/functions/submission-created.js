// Netlify tự gọi hàm này mỗi khi có form hợp lệ (đã qua lọc spam).
// Với form "quote": tải các tệp khách gửi (PDF phiếu báo giá, SVG thiết kế, ảnh)
// và gửi email cho chủ tiệm qua Resend, có tệp đính kèm thật.
// Cần biến môi trường trên Netlify: RESEND_API_KEY, QUOTE_TO (email nhận).
// Tuỳ chọn: QUOTE_FROM (mặc định onboarding@resend.dev – chỉ gửi được tới email của tài khoản Resend).
const FILES = [
  ['quote-pdf', 'application/pdf'],
  ['design-svg', 'image/svg+xml'],
  ['design-preview', 'image/jpeg'],
  ['reference', null],
];
const MAX_ATTACH = 25 * 1024 * 1024;

const fileUrl = v => (v && typeof v === 'object' ? v.url : typeof v === 'string' && /^https:\/\//.test(v) ? v : null);
const fileName = (v, k) => (v && typeof v === 'object' && v.filename ? String(v.filename) : k).replace(/[^\w.\-]+/g, '_').slice(0, 80);
const clean = v => (typeof v === 'string' ? v : '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').slice(0, 4000);

const LABELS = [
  ['request-id', 'Mã yêu cầu'], ['name', 'Họ tên'], ['contact-method', 'Liên hệ qua'], ['contact-id', 'ID / SĐT'], ['email', 'Email'],
  ['lang', 'Ngôn ngữ'], ['sample', 'Mẫu đã chọn'], ['garment-size', 'Size'], ['sample-qty', 'Số lượng (mẫu)'], ['wish', 'Mong muốn'],
  ['cart', 'Giỏ báo giá'], ['product', 'Sản phẩm'], ['qty', 'Số lượng'], ['content', 'Nội dung thêu'], ['position', 'Vị trí'], ['size', 'Kích thước'], ['note', 'Ghi chú'],
];

exports.handler = async event => {
  let payload;
  try { payload = JSON.parse(event.body || '{}').payload || {} } catch (e) { return { statusCode: 400, body: 'bad json' } }
  if (payload.form_name !== 'quote') return { statusCode: 200, body: 'skip' };
  const key = process.env.RESEND_API_KEY, to = process.env.QUOTE_TO;
  if (!key || !to) { console.log('quote mail: RESEND_API_KEY/QUOTE_TO chưa cài, bỏ qua'); return { statusCode: 200, body: 'not configured' } }
  const d = payload.data || {};
  const id = clean(d['request-id']) || payload.id || 'Q';

  const attachments = []; let total = 0; const missing = [];
  for (const [k, type] of FILES) {
    const url = fileUrl(d[k]);
    if (!url) continue;
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      if (total + buf.length > MAX_ATTACH) { missing.push(k + ' (quá lớn)'); continue }
      total += buf.length;
      attachments.push({ filename: fileName(d[k], k), content: buf.toString('base64'), ...(type ? { content_type: type } : {}) });
    } catch (e) { missing.push(k); console.log('quote mail: không tải được', k, e.message) }
  }

  const lines = LABELS.map(([k, l]) => [l, clean(d[k])]).filter(x => x[1]).map(([l, v]) => `${l}: ${v}`);
  const text = [
    `Yêu cầu báo giá mới ${id}`,
    attachments.some(a => a.filename.endsWith('.pdf')) ? 'Phiếu đầy đủ (thông tin + hình ảnh) trong tệp PDF đính kèm.' : 'Không có PDF, xem thông tin bên dưới.',
    '', ...lines,
    missing.length ? `\nKhông đính kèm được: ${missing.join(', ')} (xem trong Netlify > Forms).` : '',
  ].join('\n');

  const email = clean(d.email);
  const body = {
    from: process.env.QUOTE_FROM || 'SAIGON STITCH <onboarding@resend.dev>',
    to: to.split(',').map(s => s.trim()).filter(Boolean),
    subject: `[SAIGON STITCH] Báo giá ${id}${d.name ? ' – ' + clean(d.name).slice(0, 40) : ''}`,
    text,
    attachments,
    ...(/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? { reply_to: email } : {}),
  };
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const out = await r.text();
  console.log('quote mail', id, r.status, out.slice(0, 300));
  return { statusCode: 200, body: 'ok' };
};
