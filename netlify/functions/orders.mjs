// API cho trang /quan-ly: đăng nhập bằng mật khẩu, xem danh sách yêu cầu báo giá, đổi trạng thái/ghi chú.
// Cần biến môi trường ADMIN_PASSWORD trên Netlify. Dữ liệu nằm trong Netlify Blobs (kho "orders"),
// do hàm submission-created ghi vào mỗi khi khách gửi form.
import { getStore } from '@netlify/blobs';
import { createHmac, timingSafeEqual } from 'node:crypto';

const STATUSES = ['new', 'quoted', 'confirmed', 'paid', 'making', 'shipped', 'done', 'cancelled'];
const DAY = 86400000;
const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' },
});
const pw = () => process.env.ADMIN_PASSWORD || '';
const sign = exp => createHmac('sha256', 'ss-admin:' + pw()).update(String(exp)).digest('base64url');
const eq = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && timingSafeEqual(x, y) };
const makeToken = () => { const exp = Date.now() + 30 * DAY; return `${exp}.${sign(exp)}` };
const okToken = t => { const [exp, sig] = String(t || '').split('.'); return !!exp && !!sig && Number(exp) > Date.now() && eq(sig, sign(exp)) };
const ingestSig = body => createHmac('sha256', 'ss-ingest:' + pw()).update(body).digest('base64url');
const store = () => getStore({ name: 'orders', consistency: 'strong' });

export default async req => {
  if (pw().length < 8) return json({ error: 'not_configured' }, 503);
  const auth = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');

  if (req.method === 'POST') {
    let b = {}; try { b = await req.json() } catch (e) { return json({ error: 'bad_json' }, 400) }
    if (b.action === 'login') {
      if (typeof b.password === 'string' && eq(b.password, pw())) return json({ token: makeToken() });
      await new Promise(r => setTimeout(r, 1200)); // làm chậm dò mật khẩu
      return json({ error: 'wrong_password' }, 401);
    }
    if (b.action === 'ingest') {
      // Hàm submission-created (kiểu cũ, không có sẵn Blobs) gửi đơn sang đây để lưu. Xác thực bằng HMAC.
      const o = b.order || {}, sig = req.headers.get('x-ingest-sig') || '';
      if (!eq(sig, ingestSig(JSON.stringify(o)))) return json({ error: 'auth' }, 401);
      const key = `o/${String(o.created || new Date().toISOString())}_${String(o.sid || o.id || 'Q')}`.replace(/[^\w\-.:\/]/g, '_').slice(0, 200);
      await store().setJSON(key, o);
      return json({ ok: true, key });
    }
    if (!okToken(auth)) return json({ error: 'auth' }, 401);
    if (b.action === 'update') {
      const key = String(b.key || '');
      if (!key.startsWith('o/')) return json({ error: 'bad_key' }, 400);
      const s = store(), o = await s.get(key, { type: 'json' });
      if (!o) return json({ error: 'not_found' }, 404);
      if (b.status != null) { if (!STATUSES.includes(b.status)) return json({ error: 'bad_status' }, 400); o.status = b.status }
      if (b.note != null) o.note = String(b.note).slice(0, 2000);
      if (b.price != null) o.price = String(b.price).replace(/[^\d]/g, '').slice(0, 9);
      if (b.due != null) { const d = String(b.due); if (d && !/^\d{4}-\d{2}-\d{2}$/.test(d)) return json({ error: 'bad_due' }, 400); o.due = d }
      if (b.tracking != null) o.tracking = String(b.tracking).slice(0, 60);
      o.updated = new Date().toISOString();
      await s.setJSON(key, o);
      return json({ ok: true, order: { key, ...o } });
    }
    return json({ error: 'bad_action' }, 400);
  }

  if (req.method === 'GET') {
    if (!okToken(auth)) return json({ error: 'auth' }, 401);
    const s = store(), { blobs } = await s.list({ prefix: 'o/' });
    const keys = blobs.map(b => b.key).sort().reverse().slice(0, 500);
    const orders = (await Promise.all(keys.map(async key => { const o = await s.get(key, { type: 'json' }); return o ? { key, ...o } : null }))).filter(Boolean);
    // Thông tin người gửi mặc định (in nhãn レターパック) – để trong biến môi trường SS_SENDER (JSON), không ghi vào repo công khai.
    let sender = {}; try { sender = JSON.parse(process.env.SS_SENDER || '{}') } catch (e) {}
    return json({ orders, statuses: STATUSES, sender });
  }
  return json({ error: 'method' }, 405);
};

export const config = { path: '/api/orders' };
