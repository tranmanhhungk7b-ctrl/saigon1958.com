// Tra địa chỉ Nhật từ mã bưu điện (〒) cho form báo giá: GET /api/zip?z=6640001
// Gọi dịch vụ miễn phí zipcloud (dữ liệu Japan Post) từ phía máy chủ để tránh lỗi CORS trên trình duyệt.
export const config = { path: '/api/zip' };

const json = (o, status = 200, cache = 'public, max-age=86400') =>
  new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache } });

export default async req => {
  const z = (new URL(req.url).searchParams.get('z') || '').normalize('NFKC').replace(/[^0-9]/g, '');
  if (z.length !== 7) return json({ ok: false, error: 'bad_zip' }, 400, 'no-store');
  try {
    const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 5000);
    const r = await fetch(`https://zipcloud.ibsnet.co.jp/api/search?zipcode=${z}`, { signal: ac.signal });
    clearTimeout(tm);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const d = await r.json();
    const results = (d.results || []).slice(0, 20).map(x => ({ pref: String(x.address1 || ''), city: String(x.address2 || ''), town: String(x.address3 || '') }));
    return json({ ok: true, zip: z.slice(0, 3) + '-' + z.slice(3), results });
  } catch (e) {
    console.log('zip lookup lỗi', z, e.message);
    return json({ ok: false, error: 'lookup_failed' }, 502, 'no-store');
  }
};
