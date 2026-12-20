// Netlify tự gọi hàm này mỗi khi có form hợp lệ (đã qua lọc spam).
// Với form "quote": tải các tệp khách gửi (PDF phiếu báo giá, SVG thiết kế, ảnh)
// và gửi email cho chủ tiệm qua Resend, có tệp đính kèm thật.
// Cần biến môi trường trên Netlify: QUOTE_TO (email nhận) và một trong hai cách gửi:
//  - GMAIL_USER + GMAIL_APP_PASSWORD: gửi từ Gmail của tiệm (hiện ảnh đại diện S&G). Ưu tiên.
//  - RESEND_API_KEY: dự phòng khi Gmail lỗi hoặc chưa cài.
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
  ['request-id', 'Mã yêu cầu'], ['name', 'Họ tên'], ['contact-method', 'Liên hệ qua'], ['contact-id', 'ID / SĐT'], ['email', 'Email'], ['zip', '〒'], ['address', 'Địa chỉ'],
  ['lang', 'Ngôn ngữ'], ['sample', 'Mẫu đã chọn'], ['garment-size', 'Size'], ['sample-qty', 'Số lượng (mẫu)'], ['wish', 'Mong muốn'],
  ['cart', 'Giỏ báo giá'], ['product', 'Sản phẩm'], ['qty', 'Số lượng'], ['content', 'Nội dung thêu'], ['position', 'Vị trí'], ['size', 'Kích thước'], ['note', 'Ghi chú'],
];

exports.handler = async event => {
  let payload;
  try { payload = JSON.parse(event.body || '{}').payload || {} } catch (e) { return { statusCode: 400, body: 'bad json' } }
  if (payload.form_name !== 'quote') return { statusCode: 200, body: 'skip' };
  const d = payload.data || {};
  const id = clean(d['request-id']) || payload.id || 'Q';

  // Lưu vào kho đơn hàng (Netlify Blobs) để xem ở trang /quan-ly. Lỗi ở đây không chặn việc gửi email.
  // Hàm kiểu cũ do form kích hoạt không có sẵn môi trường Blobs, nên gửi đơn sang /api/orders (hàm mới) để lưu.
  try {
    const files = {};
    for (const [k] of FILES) { const u = fileUrl(d[k]); if (u) files[k] = { url: u, name: fileName(d[k], k) } }
    const fields = {}; for (const [k] of LABELS) { const v = clean(d[k]); if (v) fields[k] = v }
    const created = payload.created_at || new Date().toISOString();
    const order = { sid: payload.id || '', id, created, fields, files, status: 'new', note: '', updated: created };
    const body = JSON.stringify(order), pw = process.env.ADMIN_PASSWORD || '';
    if (pw.length < 8) throw new Error('thiếu ADMIN_PASSWORD');
    const sig = require('crypto').createHmac('sha256', 'ss-ingest:' + pw).update(body).digest('base64url');
    const base = process.env.URL || 'https://saigon1975.com';
    const r = await fetch(`${base}/api/orders`, { method: 'POST', headers: { 'content-type': 'application/json', 'x-ingest-sig': sig }, body: JSON.stringify({ action: 'ingest', order }) });
    if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + (await r.text()).slice(0, 200));
    console.log('quote store ok', id);
  } catch (e) { console.log('quote store lỗi', id, e.message) }

  const key = process.env.RESEND_API_KEY, to = process.env.QUOTE_TO;
  const gUser = process.env.GMAIL_USER, gPass = (process.env.GMAIL_APP_PASSWORD || '').replace(/\s+/g, '');
  if (!to || (!key && !(gUser && gPass))) { console.log('quote mail: thiếu QUOTE_TO hoặc cách gửi, bỏ qua'); return { statusCode: 200, body: 'not configured' } }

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

  const hasPdf = attachments.some(a => a.filename.endsWith('.pdf')), sum = clean(d.summary).trim();
  const lines = LABELS.map(([k, l]) => [l, clean(d[k])]).filter(x => x[1]).map(([l, v]) => `${l}: ${v}`);
  const how = { email: 'Email', line: 'LINE', zalo: 'Zalo', phone: 'ĐT' }[d['contact-method']] || clean(d['contact-method']);
  // Bản ngắn: chỉ ý chính; chi tiết đầy đủ + hình ảnh nằm trong PDF.
  const short = sum && hasPdf ? [
    `Báo giá ${id}`,
    `Khách: ${[clean(d.name), [how, clean(d['contact-id'])].filter(Boolean).join(' ')].filter(Boolean).join(' · ')}`,
    clean(d.email) && d['contact-method'] !== 'email' ? `Email: ${clean(d.email)}` : '',
    clean(d.address) ? `Địa chỉ: ${clean(d.zip) ? '〒' + clean(d.zip) + ' ' : ''}${clean(d.address)}` : '',
    '', sum,
    clean(d.wish) ? `Mong muốn: ${clean(d.wish)}` : '',
    clean(d.note) ? `Ghi chú: ${clean(d.note)}` : '',
    '', 'Chi tiết + hình ảnh: xem PDF đính kèm.',
    missing.length ? `Không đính kèm được: ${missing.join(', ')} (xem trong Netlify > Forms).` : '',
  ].filter((x, i, a) => x !== '' || (a[i - 1] !== '' && i > 0)).join('\n').trim() : '';
  const text = short || [
    `Yêu cầu báo giá mới ${id}`,
    hasPdf ? 'Phiếu đầy đủ (thông tin + hình ảnh) trong tệp PDF đính kèm.' : 'Không có PDF, xem thông tin bên dưới.',
    '', ...lines,
    missing.length ? `\nKhông đính kèm được: ${missing.join(', ')} (xem trong Netlify > Forms).` : '',
  ].join('\n');

  const email = clean(d.email), replyTo = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? email : undefined;
  const subject = `[SAIGON STITCH] Báo giá ${id}${d.name ? ' – ' + clean(d.name).slice(0, 40) : ''}`;
  const toList = to.split(',').map(s => s.trim()).filter(Boolean);

  if (gUser && gPass) {
    try {
      const nodemailer = require('nodemailer');
      const tr = nodemailer.createTransport({ host: 'smtp.gmail.com', port: 465, secure: true, auth: { user: gUser, pass: gPass } });
      const info = await tr.sendMail({
        from: `"SAIGON STITCH" <${gUser}>`, to: toList, subject, text, ...(replyTo ? { replyTo } : {}),
        attachments: attachments.map(a => ({ filename: a.filename, content: Buffer.from(a.content, 'base64'), ...(a.content_type ? { contentType: a.content_type } : {}) })),
      });
      console.log('quote mail gmail', id, info.messageId);
      return { statusCode: 200, body: 'ok' };
    } catch (e) { console.log('quote mail gmail lỗi, thử Resend', id, e.message) }
  }
  if (!key) return { statusCode: 200, body: 'gmail failed' };
  const body = {
    from: process.env.QUOTE_FROM || 'SAIGON STITCH <onboarding@resend.dev>',
    to: toList, subject, text, attachments,
    ...(replyTo ? { reply_to: replyTo } : {}),
  };
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const out = await r.text();
  console.log('quote mail resend', id, r.status, out.slice(0, 300));
  return { statusCode: 200, body: 'ok' };
};
