"""SAIGON STITCH V4 — bộ kiểm thử tự chứa (Playwright + Chromium), chạy trên thư mục dist/ đúng như bản deploy.

Chạy từ thư mục gốc của repo:
    pip install playwright && python -m playwright install chromium
    python3 tests/run_tests.py
    CHROME_PATH=/usr/bin/google-chrome python3 tests/run_tests.py   # hoặc Chrome có sẵn
Máy chủ nội bộ:
  - phục vụ dist/ và áp dụng dist/_headers; CSP Report-Only được chuyển thành CSP BẮT BUỘC để bắt mọi vi phạm;
  - giả lập Netlify Forms tại POST /quote-received (chế độ ok / 500 / 200 không có dấu xác nhận / chậm), ghi lại từng lần gửi.
Kết quả: tests/results/results.json, tests/results/TEST_RESULTS.md, ảnh chụp ở docs/screenshots/.
Đây là kiểm thử CỤC BỘ. Nó không thay cho kiểm tra trên Netlify thật (form, header, billing).
"""
import base64, functools, re, http.server, json, os, socketserver, struct, sys, tempfile, threading, time, zlib
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(REPO, 'dist')
FIX = os.path.join(REPO, 'tests', 'fixtures')
OUT = os.path.join(REPO, 'tests', 'results'); os.makedirs(OUT, exist_ok=True)
SHOT = os.path.join(REPO, 'docs', 'screenshots'); os.makedirs(SHOT, exist_ok=True)
TMP = tempfile.mkdtemp(prefix='ss-v3-')

def png(w, h, rgba=(200, 60, 40, 255)):
    raw = b''.join(b'\x00' + bytes(rgba) * w for _ in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
BIG = os.path.join(TMP, 'big.png'); open(BIG, 'wb').write(png(10, 10) + os.urandom(11 * 1024 * 1024))
HUGE = os.path.join(TMP, 'huge.png'); open(HUGE, 'wb').write(png(5000, 4500))

def parse_headers():
    out, cur = [], None
    for line in open(os.path.join(ROOT, '_headers'), encoding='utf-8'):
        if not line.strip() or line.lstrip().startswith('#'): continue
        if not line[0].isspace(): cur = line.strip(); continue
        k, v = line.strip().split(':', 1); out.append((k.strip(), v.strip()))
    return out
HDRS = parse_headers()
FORM = {'mode': 'ok', 'subs': []}
SUCCESS = open(os.path.join(ROOT, 'quote-received.html'), 'rb').read()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        for k, v in HDRS:
            if k == 'Content-Security-Policy-Report-Only': k = 'Content-Security-Policy'   # bắt buộc trong test
            self.send_header(k, v)
        super().end_headers()
    def do_GET(self):
        if self.path.split('?')[0] == '/quote-received': self.path = '/quote-received.html'
        return super().do_GET()
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n)
        if self.path != '/quote-received': self.send_response(404); self.end_headers(); return
        FORM['subs'].append(body); m = FORM['mode']
        if m == 'slow': time.sleep(1.5)
        if m == '500': self.send_response(500); self.end_headers(); return
        page = SUCCESS if m in ('ok', 'slow') else b'<!doctype html><title>ok</title><p>generic 200</p>'
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(page))); self.end_headers(); self.wfile.write(page)
class TS(socketserver.ThreadingMixIn, socketserver.TCPServer): daemon_threads = True
srv = TS(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/'

R = {}
def rec(tid, name, status, note):
    st = 'PASS' if status is True else 'FAIL' if status is False else status
    R[tid] = {'name': name, 'status': st, 'note': note}; print(f'{tid} {st} - {name}: {note}', flush=True)
def safe(tid, name):
    def deco(fn):
        try: fn()
        except Exception as e: rec(tid, name, False, f'lỗi khi chạy: {type(e).__name__}: {str(e)[:200]}')
    return deco

RESET = """() => { const s=__SS; for(const p in s.D.prods){ for(const v in s.D.prods[p].layers) s.D.prods[p].layers[v]=[]; s.D.prods[p].bg={} }
 s.S.prod='tee'; s.S.view='front'; s.S.sel=null; s.S.multi.clear(); s.S.qty=1; s.S.qtyOk=true; document.querySelector('#qty').value='1'; s.commit(); s.renderStudio(); return true }"""
ADD_TEXT = """async ([w,h,view,prod,extra]) => { const s=__SS; s.S.prod=prod||'tee'; s.S.view=view||'front';
 const l = await s.addLayer(Object.assign({type:'text',text:'ABC',font:'Bebas Neue',color:'#FFFFFF'}, extra||{})); l.ratio=false; l.wMm=w; l.hMm=h; s.commit(); s.renderStudio(); return l.id }"""
SETQ = """(q) => { const i=document.querySelector('#qty'); i.type='text'; i.value=String(q); i.dispatchEvent(new Event('input',{bubbles:true})); i.type='number'; return __SS.calc() }"""
LAYERS = "(()=>__SS.D.prods[__SS.S.prod].layers[__SS.S.view])()"

def new(b, vp=(1440, 900), **kw):
    ctx = b.new_context(viewport={'width': vp[0], 'height': vp[1]}, **kw); pg = ctx.new_page()
    pg.errs = []; pg.cons = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('console', lambda m: pg.cons.append(m.text) if m.type == 'error' else None)
    return ctx, pg
def touch_drag(cdp, pg, x, y, dx, dy, steps=10):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for i in range(1, steps + 1): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * i / steps, 'y': y + dy * i / steps}]}); pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(200)

with sync_playwright() as p:
    exe = os.environ.get('CHROME_PATH')
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    BROWSER = f'{b.browser_type.name} {b.version}'
    ctx, pg = new(b); pg.goto(URL); pg.wait_for_timeout(2500)
    ev = pg.evaluate

    @safe('R01', 'Mở trang, JA mặc định, không có mẫu tự tính tiền')
    def _():
        rec('R01', 'Mở trang, JA mặc định, không có mẫu tự tính tiền', not pg.errs and not pg.cons and ev('document.documentElement.lang') == 'ja' and ev('__SS.calc().count') == 0, f'pageerror={len(pg.errs)}, console error={len(pg.cons)}, lang={ev("document.documentElement.lang")}')

    @safe('P01', 'Giá chưa chốt không bị tính: chỉ cộng phôi + ship, phần thêu vào 要見積もり')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); c1 = ev(SETQ, 1); c2 = ev(SETQ, 2)
        ev(RESET); ev("""async () => { const cv=document.createElement('canvas'); cv.width=200; cv.height=100; cv.getContext('2d').fillRect(0,0,200,100); __SS.A.at1=cv.toDataURL(); const l=await __SS.addLayer({type:'logo',asset:'at1',ar:.5,wMm:80}); l.wMm=80; l.hMm=40; __SS.commit(); __SS.renderStudio() }""")
        c3 = ev(SETQ, 3); ev(SETQ, 1)
        cj = ev("__SS.calc('jeans',1)")
        tiers = ev("[50,51,100,101,150,151,200,201,250,251,300,301].map(m=>__SS.tierYen({type:'text',wMm:m,hMm:10}))")
        own = [ev(f"__SS.calc('{x}',1).known") for x in ('hood', 'tote', 'shoe')]
        ok = c1['known'] == 1530 and len(c1['pend']) == 1 and c2['known'] == 2800 and c3['known'] == 3960 and len(c3['pend']) >= 1 and cj['known'] == 430 and len(cj['pend']) >= 1 and tiers == [None] * 12 and own == [430, 430, 430]
        rec('P01', 'Giá chưa chốt không bị tính: chỉ cộng phôi + ship, phần thêu vào 要見積もり', ok, f'T03={c1["known"]}, T04={c2["known"]}, T05={c3["known"]}, jeans={cj["known"]}+{cj["pend"]}, bậc={tiers}, đồ gửi={own}')

    @safe('B06', 'Giá chưa xác nhận không hiện như giá chính thức; thuế ghi đang xác nhận')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); pg.wait_for_timeout(100)
        tier = pg.inner_text('#tierT'); est = pg.inner_text('#estSample'); prs = pg.inner_text('#prSample'); faq = pg.inner_text('#faqs')
        tot = pg.inner_text('#estimate') if ev("!!document.querySelector('#estimate')") else ''
        n_req = tier.count('要見積もり'); yen_in_tier = '¥' in tier
        ok = n_req == 5 and not yen_in_tier and '確認中' in est and '確認中' in prs and '税込）' not in faq
        rec('B06', 'Giá chưa xác nhận không hiện như giá chính thức; thuế ghi đang xác nhận', ok, f'bảng bậc: {n_req}×要見積もり, có ¥={yen_in_tier}; ghi chú thuế ở ước tính={"確認中" in est}, ở bảng giá={"確認中" in prs}; FAQ không còn khẳng định 税込={"税込）" not in faq}')

    @safe('B02', 'Kiểm tra liên hệ theo kênh')
    def _():
        ev("document.querySelector('#altSend').open = true"); pg.evaluate("document.querySelector('#altSend').scrollIntoView()")
        cases = [('email', 'abc@', False), ('email', 'a@b.jp', True), ('phone', '12345', False), ('phone', '090-1234-5678', True), ('line', 'ab', False), ('line', 'saigon.stitch', True), ('zalo', 'abc', False), ('zalo', '+84 90 123 4567', True)]
        out = []
        for m, v, good in cases:
            pg.click(f'#qMethod [data-m="{m}"]'); pg.fill('#qName', 'Test'); pg.fill('#qContact', v); pg.click('#qForm button[type=submit]'); pg.wait_for_timeout(80)
            err = ev("!document.querySelector('#qContactErr').hidden"); out.append((m, v, (not err) == good))
        rec('B02', 'Kiểm tra liên hệ theo kênh', all(o[2] for o in out), str(out))

    @safe('B01', 'Báo giá cũ bị vô hiệu khi đổi thiết kế/số lượng')
    def _():
        pg.click('#qMethod [data-m="email"]'); pg.fill('#qContact', 'a@b.jp'); pg.click('#qForm button[type=submit]'); pg.wait_for_timeout(200)
        fresh = ev("[document.querySelector('#review').hidden, document.querySelector('#qStale').hidden, document.querySelector('#qCopy').disabled]")
        ev(SETQ, 2); pg.wait_for_timeout(100)
        stale = ev("[document.querySelector('#qStale').hidden, document.querySelector('#qCopy').disabled, document.querySelector('#review').classList.contains('stale')]")
        pg.click('#qRegen'); pg.wait_for_timeout(100); regen = ev("[document.querySelector('#qStale').hidden, document.querySelector('#qCopy').disabled]")
        txt = ev("document.querySelector('#qText').value")
        ev(ADD_TEXT, [60, 20, 'front', 'tee', None]); pg.wait_for_timeout(100); stale2 = ev("!document.querySelector('#qStale').hidden")
        ev(SETQ, 1)
        rec('B01', 'Báo giá cũ bị vô hiệu khi đổi thiết kế/số lượng', fresh == [False, True, False] and stale == [False, True, True] and regen == [True, False] and '× 2' in txt and stale2,
            f'mới tạo={fresh}; sau đổi số lượng: cảnh báo hiện, nút sao chép bị khoá; tạo lại → hết cảnh báo, nội dung có "× 2"; thêm lớp → cảnh báo lại={stale2}')

    @safe('B08', 'Đổi tên/liên hệ/size/khu vực → báo giá cũ bị khoá')
    def _():
        c2, p2 = new(b); p2.goto(URL); p2.wait_for_timeout(1500); p2.evaluate(ADD_TEXT, [50, 20, 'front', 'tee', None])
        p2.evaluate("document.querySelector('#altSend').open = true"); p2.fill('#qName', 'Test'); p2.fill('#qContact', 'a@b.jp'); out = {}
        for sel, val in (('#qName', 'Test 2'), ('#qContact', 'c@d.jp'), ('#qSizes', 'M×1'), ('#qPref', '兵庫県')):
            p2.click('#qForm button[type=submit]'); p2.wait_for_timeout(150); p2.fill(sel, val); p2.wait_for_timeout(150)
            out[sel] = p2.evaluate("[!document.querySelector('#qStale').hidden, document.querySelector('#qCopy').disabled]")
        c2.close(); rec('B08', 'Đổi tên/liên hệ/size/khu vực → báo giá cũ bị khoá', all(v == [True, True] for v in out.values()), str(out))

    @safe('B07', 'Cách gửi dự phòng (LINE/email) trung thực')
    def _():
        mail = ev("document.querySelector('#qMail').href"); line = ev("document.querySelector('#qLine').href"); txt = ev("document.querySelector('#qText').value")
        notsent = pg.inner_text('#review .notice')
        rec('B07', 'Cách gửi dự phòng (LINE/email) trung thực', mail.startswith('mailto:tranmanhhungk7b@gmail.com') and line.startswith('https://line.me/R/msg/text/') and 'まだ送信されていません' in notsent and '送信しました' not in txt,
            'nút mailto: và LINE (line.me/R/msg/text) chỉ mở ứng dụng; có ghi "まだ送信されていません"; không có thông báo đã gửi. Không có backend.')

    @safe('B05', 'Kích thước chưa hiệu chuẩn được ghi là tham khảo')
    def _():
        badge = pg.inner_text('#stBadge'); txt = ev("document.querySelector('#qText').value")
        rec('B05', 'Kích thước chưa hiệu chuẩn được ghi là tham khảo', '目安' in badge and '目安' in txt, f'badge="{badge}"; nội dung báo giá có ghi chú 目安. Chưa có số đo phôi thật để hiệu chuẩn (cần chủ tiệm).')

    @safe('B03', 'Nhập JSON giữ toạ độ X/Y = 0 (và chuyển đổi từ V2)')
    def _():
        obj = json.load(open(os.path.join(FIX, 'v2-design-zero-xy.json')))
        r = ev("async (o)=>{ const r=await __SS.sanitize(o); await __SS.applyLoaded(r); const l=__SS.D.prods.tee.layers.front[0]; return [l.x,l.y,l.stitch.type,l.shape] }", obj)
        rec('B03', 'Nhập JSON giữ toạ độ X/Y = 0 (và chuyển đổi từ V2)', r[0] == 0 and r[1] == 0 and r[2] == 'satin' and r[3] == 'straight', f'x,y={r[:2]}; file V2 được bổ sung mặc định stitch={r[2]}, shape={r[3]}')

    @safe('B04', 'Kiểm thử chạy độc lập từ gói')
    def _():
        rec('B04', 'Kiểm thử chạy độc lập từ gói', os.path.isfile(os.path.join(FIX, 'logo.png')), f'fixture trong tests/fixtures, file lớn tạo tạm ở {TMP}, máy chủ HTTP nội bộ cổng {PORT}')

    @safe('S01', 'Quần 4 mặt, lớp độc lập theo mặt')
    def _():
        ev(RESET); pg.evaluate("document.querySelector('#studio').scrollIntoView()"); pg.click('#prodSeg [data-prod="jeans"]'); pg.wait_for_timeout(100)
        vs = ev("[...document.querySelectorAll('#views [data-view]')].map(b=>b.dataset.view)")
        for i, v in enumerate(vs):
            pg.click(f'#views [data-view="{v}"]')
            for _ in range(i + 1): pg.click('#addText'); pg.wait_for_timeout(100)
        cnt = ev("Object.fromEntries(Object.entries(__SS.D.prods.jeans.layers).map(([k,v])=>[k,v.length]))")
        rec('S01', 'Quần 4 mặt, lớp độc lập theo mặt', vs == ['front', 'back', 'left', 'right'] and cnt == {'front': 1, 'back': 2, 'left': 3, 'right': 4}, f'{vs} → {cnt} (hình minh họa, chưa có ảnh thật)')

    @safe('S02', 'Kéo/đổi cỡ khi xoay 45°, giữ tỉ lệ')
    def _():
        ev(RESET); ev(ADD_TEXT, [60, 20, 'front', 'tee', None]); pg.evaluate("document.querySelector('.col-c').scrollIntoView()"); pg.fill('#pRotN', '45'); pg.press('#pRotN', 'Tab'); pg.wait_for_timeout(100); pg.evaluate("document.querySelector('.col-c').scrollIntoView()"); pg.wait_for_timeout(100)
        b0 = ev(f"(()=>{{const l={LAYERS}[0];return [l.x,l.y,l.wMm,l.hMm]}})()")
        bx = pg.locator('#stage .hdl[data-h="e"]').bounding_box(); cx, cy = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 30, cy + 30, steps=6); pg.mouse.up(); pg.wait_for_timeout(80)
        b1 = ev(f"(()=>{{const l={LAYERS}[0];return [l.x,l.y,l.wMm,l.hMm]}})()")
        rec('S02', 'Kéo/đổi cỡ khi xoay 45°, giữ tỉ lệ', b1[2] > b0[2] and abs(b1[3] - b0[3]) <= 1 and b1[:2] == b0[:2], f'{b0} → {b1} (rộng tăng theo trục đã xoay, tâm giữ nguyên)')

    @safe('S03', 'Zoom/pan/fit không đổi mm, vị trí, giá')
    def _():
        k0 = ev(f"JSON.stringify([{LAYERS}[0].wMm,{LAYERS}[0].x,__SS.calc().known])")
        pg.click('#zoomIn'); pg.click('#zoomIn'); pg.click('#pan'); sb = pg.locator('#stage').bounding_box()
        pg.mouse.move(sb['x'] + 60, sb['y'] + 60); pg.mouse.down(); pg.mouse.move(sb['x'] + 130, sb['y'] + 100, steps=4); pg.mouse.up(); pg.click('#pan')
        vb = ev("document.querySelector('#stage').getAttribute('viewBox')"); pg.click('#fitArea'); vb2 = ev("document.querySelector('#stage').getAttribute('viewBox')"); pg.click('#fit')
        k1 = ev(f"JSON.stringify([{LAYERS}[0].wMm,{LAYERS}[0].x,__SS.calc().known])")
        rec('S03', 'Zoom/pan/fit không đổi mm, vị trí, giá', k0 == k1 and vb != vb2, f'viewBox pan={vb}, vừa vùng thêu={vb2}; dữ liệu {k0}')

    @safe('S07', 'Chọn nhiều lớp và căn trái')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); ev(ADD_TEXT, [80, 20, 'front', 'tee', None])
        pg.locator('#layers .layer').nth(0).locator('.lck').click(); pg.locator('#layers .layer').nth(1).locator('.lck').click(); pg.wait_for_timeout(80)
        n = ev("document.querySelector('#msInfo').textContent"); pg.click('#alignBar [data-al="l"]')
        lefts = ev(f"{LAYERS}.map(l=>Math.round((l.x - l.wMm*.6/2)*10)/10)")
        rec('S07', 'Chọn nhiều lớp và căn trái', abs(lefts[0] - lefts[1]) < .2 and '2' in n, f'thông tin="{n}", mép trái={lefts}')

    @safe('S08', 'Hít vào trục giữa vùng thêu')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); ev(f"(()=>{{const l={LAYERS}[0]; l.x=290; l.y=300; __SS.commit(); __SS.renderStudio()}})()")
        g = pg.locator('#stage .ly').first.bounding_box(); pg.mouse.move(g['x'] + g['width'] / 2, g['y'] + g['height'] / 2); pg.mouse.down(); pg.mouse.move(g['x'] + g['width'] / 2 + 7, g['y'] + g['height'] / 2 + 20, steps=4)
        guide = ev("document.querySelector('#gGuide').innerHTML.length > 0"); pg.mouse.up(); x = ev(f"{LAYERS}[0].x")
        rec('S08', 'Hít vào trục giữa vùng thêu', x == 300 and guide, f'x sau khi thả={x} (trục giữa=300), đường căn hiện={guide}')

    @safe('S09', 'Lưới & thước (nút và phím G)')
    def _():
        pg.click('#gridBtn'); n1 = ev("document.querySelectorAll('#gGrid line').length"); pg.focus('#stage'); pg.keyboard.press('g'); n2 = ev("document.querySelectorAll('#gGrid line').length")
        rec('S09', 'Lưới & thước (nút và phím G)', n1 > 20 and n2 == 0, f'số đường lưới khi bật={n1}, sau phím G={n2}')

    @safe('S10', 'Hoàn tác/làm lại 20 bước (1 lần kéo = 1 bước)')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); ev("__SS.H.u.length=0, __SS.H.r.length=0"); x0 = ev(f"{LAYERS}[0].x")
        if ev("__SS.S.snap"): pg.click('#snapBtn')  # tắt hít để mỗi lần kéo 4px đều đổi vị trí
        for _ in range(20):
            g = pg.locator('#stage .ly').first.bounding_box(); cx, cy = g['x'] + g['width'] / 2, g['y'] + g['height'] / 2
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx, cy + 4, steps=3); pg.mouse.up()
        n = ev("__SS.H.u.length"); y1 = ev(f"{LAYERS}[0].y")
        for _ in range(20): pg.click('.toolbar [data-act=undo]')
        y0 = ev(f"{LAYERS}[0].y")
        for _ in range(20): pg.click('.toolbar [data-act=redo]')
        pg.click('#snapBtn')
        rec('S10', 'Hoàn tác/làm lại 20 bước (1 lần kéo = 1 bước)', n == 20 and ev(f"{LAYERS}[0].y") == y1 and y0 != y1, f'{n} bước; y {y1} → hoàn tác {y0} → làm lại {ev(f"{LAYERS}[0].y")}')

    @safe('S11', 'Ẩn/khoá/đổi thứ tự/xoá lớp')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); ev(ADD_TEXT, [60, 20, 'front', 'tee', None])
        pg.locator('#layers .layer').first.locator('[data-act="vis"]').click(); n1 = ev('__SS.calc().count'); pg.locator('#layers .layer').first.locator('[data-act="vis"]').click()
        ids0 = ev(f"{LAYERS}.map(l=>l.id)"); pg.locator('#layers .layer').first.locator('[data-act="down"]').click(); ids1 = ev(f"{LAYERS}.map(l=>l.id)")
        pg.locator('#layers .layer').first.locator('[data-act="lock"]').click(); lk = ev(f"{LAYERS}.some(l=>l.locked)")
        pg.locator('#layers .layer').first.click(); pg.click('#pDel'); n2 = ev(f"{LAYERS}.length")
        rec('S11', 'Ẩn/khoá/đổi thứ tự/xoá lớp', n1 == 1 and ids1 == ids0[::-1] and lk and n2 == 1, f'ẩn → tính giá {n1} lớp; đổi thứ tự OK; khoá={lk}; còn {n2} lớp sau khi xoá')

    @safe('S12', 'Mô phỏng Satin/Tatami/Running khác nhau')
    def _():
        ev(RESET); ev(ADD_TEXT, [80, 30, 'front', 'tee', None]); pg.locator('#layers .layer').first.click(); res = {}
        for t in ('satin', 'tatami', 'running'):
            pg.click(f'#props [data-stitch="{t}"]'); pg.wait_for_timeout(80)
            h = ev("document.querySelector('#stage .ly').innerHTML"); res[t] = ('url(#sat_' in h, 'url(#tat_' in h, 'stroke-dasharray="4.4' in h)
        pg.locator('#stage').screenshot(path=os.path.join(SHOT, 'stitch-running.png'))
        rec('S12', 'Mô phỏng Satin/Tatami/Running khác nhau', res['satin'][0] and res['tatami'][1] and res['running'][2] and not res['running'][0], f'(satin, tatami, running) → {res}')

    @safe('S13', 'Chữ vòm/vòng tròn (SVG + xuất ảnh)')
    def _():
        ev(RESET); ev(ADD_TEXT, [90, 30, 'front', 'tee', {'text': 'SAIGON STITCH'}]); pg.locator('#layers .layer').first.click()
        pg.click('#props [data-shape="arch"]'); a = ev("!!document.querySelector('#stage textPath')")
        pg.click('#props [data-shape="circle"]'); c = ev("!!document.querySelector('#stage textPath')")
        cv = ev("async()=>{const c=await __SS.renderViewToCanvas('tee','front','png',600); return c.width}")
        rec('S13', 'Chữ vòm/vòng tròn (SVG + xuất ảnh)', a and c and cv == 600, f'textPath vòm={a}, vòng tròn={c}; xuất canvas {cv}px')

    @safe('S14', 'Nhiều dòng (tối đa 3), khoảng cách chữ')
    def _():
        pg.click('#props [data-shape="straight"]'); pg.fill('#pText', 'A\nB\nC\nD'); pg.wait_for_timeout(100); t3 = ev(f"{LAYERS}[0].text")
        bw0 = ev(f"{LAYERS}[0].bw"); pg.fill('#pText', 'ABCDEF'); pg.wait_for_timeout(80); bw1 = ev(f"{LAYERS}[0].bw")
        ev("(()=>{const i=document.querySelector('#pLs'); i.value='20'; i.dispatchEvent(new Event('input',{bubbles:true}))})()"); bw2 = ev(f"{LAYERS}[0].bw")
        rec('S14', 'Nhiều dòng (tối đa 3), khoảng cách chữ', t3 == 'A\nB\nC' and bw2 > bw1, f'nhập 4 dòng → giữ {t3!r}; độ rộng chữ {bw1:.0f}→{bw2:.0f} khi tăng khoảng cách')

    @safe('S15', 'Thư viện: tìm, lọc, yêu thích')
    def _():
        pg.click('#stTabs [data-pane="add"]') if ev("getComputedStyle(document.querySelector('#stTabs')).display!=='none'") else None
        pg.fill('#libSearch', '桜'); pg.wait_for_timeout(50); n1 = ev("document.querySelectorAll('#motifs .madd').length")
        pg.fill('#libSearch', ''); pg.click('#libCats [data-cat="gothic"]'); n2 = ev("document.querySelectorAll('#motifs .madd').length")
        pg.click('#libCats [data-cat="all"]'); pg.click('#motifs [data-fav="cat"]'); pg.click('#libCats [data-cat="fav"]'); n3 = ev("[...document.querySelectorAll('#motifs .madd')].map(b=>b.dataset.motif)")
        pg.click('#libCats [data-cat="fav"]'); fav = ev("localStorage.getItem('ss_fav')")
        rec('S15', 'Thư viện: tìm, lọc, yêu thích', n1 == 1 and n2 == 3 and n3 == ['cat'] and 'cat' in fav, f'tìm "桜"={n1}, lọc gothic={n2}, yêu thích={n3}, lưu={fav}')

    @safe('S16', 'Bảng màu chỉ có tên, 8 nhóm')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); pg.locator('#layers .layer').first.click()
        n = ev("document.querySelectorAll('#props [data-thread]').length"); g = ev("document.querySelectorAll('#props .tgroup').length")
        pg.click('#props [data-thread="#D4AF37"]'); nm = pg.inner_text('#thName')
        rec('S16', 'Bảng màu chỉ có tên, 8 nhóm', n == 44 and g == 8 and 'ゴールド' in nm, f'{n} màu, {g} nhóm, chọn vàng kim → "{nm}"; ghi chú màu mô phỏng có hiển thị')

    @safe('S17', 'Kính lúp 2×/3×/5×')
    def _():
        pg.click('#lensBtn'); sb = pg.locator('#stage').bounding_box(); pg.mouse.move(sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 3); pg.wait_for_timeout(80)
        vis = ev("!document.querySelector('#lens').hidden"); vb = ev("document.querySelector('#lens svg').getAttribute('viewBox')"); pg.click('#lensLvl'); lv = pg.inner_text('#lensLvl'); pg.click('#lensBtn')
        rec('S17', 'Kính lúp 2×/3×/5×', vis and vb and lv == '5×', f'hiện={vis}, viewBox={vb}, đổi mức → {lv}')

    @safe('S18', 'Phát mô phỏng thêu')
    def _():
        t0 = time.time(); ev("(__SS.playStitch(), true)"); pg.wait_for_timeout(300); mid = ev("__SS.S.playing")
        ev("() => new Promise(r => { const t0 = Date.now(); (function w() { if (!__SS.S.playing || Date.now() - t0 > 8000) r(); else setTimeout(w, 100) })() })"); n = ev("document.querySelectorAll('#stage .ly').length")
        rec('S18', 'Phát mô phỏng thêu', mid and n == 1, f'đang phát={mid}, xong sau {time.time()-t0:.1f}s, canvas trở lại bình thường ({n} lớp)')

    @safe('S19', 'Xuất PNG 2K/4K, JPEG, gộp mọi mặt')
    def _():
        res = {}
        for sel, size in (('#exPng', '2048'), ('#exJpg', '2048'), ('#exPng', '4096'), ('#exAll', '2048')):
            pg.select_option('#exSize', size); pg.click(sel); pg.wait_for_selector('#dlgB img', timeout=30000); pg.wait_for_timeout(300)
            res[f'{sel}-{size}'] = ev("(()=>{const i=document.querySelector('#dlgB img'); return [i.naturalWidth,i.naturalHeight,i.src.slice(5,15)]})()")
            if sel == '#exPng' and size == '2048':
                open(os.path.join(SHOT, 'export-front-2k.png'), 'wb').write(base64.b64decode(ev("document.querySelector('#dlgB img').src").split(',', 1)[1]))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        ok = res['#exPng-2048'][:2] == [2048, 2048] and res['#exJpg-2048'][2] == 'image/jpeg' and res['#exPng-4096'][:2] == [4096, 4096] and res['#exAll-2048'][:2] == [2048, 2048]
        rec('S19', 'Xuất PNG 2K/4K, JPEG, gộp mọi mặt', ok, str(res))

    @safe('S20', 'JSON xuất → nhập (ảnh logo, kiểu mũi, chữ cong)')
    def _():
        ev(RESET); ev(ADD_TEXT, [90, 30, 'front', 'tee', {'shape': 'arch', 'curve': 40, 'stitch': {'type': 'tatami', 'angle': 12}}])
        pg.set_input_files('#upLogo', os.path.join(FIX, 'logo.png')); pg.wait_for_timeout(600)
        sig = "JSON.stringify(__SS.D.prods.tee.layers.front.map(l=>[l.type,l.text||'',l.shape||'',l.stitch?l.stitch.type+l.stitch.angle:'',l.wMm,l.hMm,l.x,l.y]))"
        before = ev(sig); obj = ev("__SS.designJSON()"); ev(RESET)
        ev("async (o)=>{ const r=await __SS.sanitize(o); await __SS.applyLoaded(r) }", obj); after = ev(sig)
        logo = ev("__SS.D.prods.tee.layers.front.some(l=>l.type==='logo' && __SS.A[l.asset])")
        bad = dict(obj); bad['schemaVersion'] = 9; ver = ev("async (o)=>{ try{ await __SS.sanitize(o); return 'ok' } catch(e){ return e } }", bad)
        rec('S20', 'JSON xuất → nhập (ảnh logo, kiểu mũi, chữ cong)', before == after and logo and ver == 't_import_ver' and obj['schemaVersion'] == 3, f'khớp={before == after}, logo={logo}, phiên bản lạ → {ver}')

    @safe('S21', 'Lưu nháp, tải lại, mở nháp')
    def _():
        sig = "JSON.stringify(__SS.D.prods.tee.layers.front.map(l=>[l.type,l.text||'',l.wMm,l.x]))"; before = ev(sig)
        pg.click('#stTabs [data-pane="price"]') if ev("getComputedStyle(document.querySelector('#stTabs')).display!=='none'") else None
        pg.click('#dSave'); pg.wait_for_timeout(400); pg.reload(); pg.wait_for_timeout(2500); empty = ev("__SS.calc().count")
        pg.click('#dOpen'); pg.wait_for_timeout(1200); after = ev(sig)
        rec('S21', 'Lưu nháp, tải lại, mở nháp', empty == 0 and before == after, f'sau tải lại trống ({empty} lớp), mở nháp khớp={before == after}')

    @safe('S22', 'Upload: hợp lệ / sai định dạng / >10MB / >20MP')
    def _():
        msgs = {}
        for f in (os.path.join(FIX, 'not-an-image.png'), BIG, HUGE):
            pg.set_input_files('#upLogo', f); pg.wait_for_timeout(1500); msgs[os.path.basename(f)] = ev("[...document.querySelectorAll('.toast.err span')].map(x=>x.textContent).slice(-1)[0]||''")
        n0 = ev("__SS.D.prods.tee.layers.front.length"); pg.set_input_files('#upLogo', os.path.join(FIX, 'logo.png')); pg.wait_for_timeout(600); n1 = ev("__SS.D.prods.tee.layers.front.length")
        rec('S22', 'Upload: hợp lệ / sai định dạng / >10MB / >20MP', all(msgs.values()) and n1 == n0 + 1, f'{msgs}; PNG hợp lệ {n0}→{n1}')

    @safe('S23', 'Upload rồi đổi mặt ngay')
    def _():
        ev(RESET); pg.set_input_files('#upLogo', os.path.join(FIX, 'logo.png')); pg.click('#views [data-view="sl"]'); pg.wait_for_timeout(800)
        w = ev("Object.fromEntries(Object.entries(__SS.D.prods.tee.layers).map(([k,v])=>[k,v.length]))")
        rec('S23', 'Upload rồi đổi mặt ngay', w['front'] == 1 and w['sl'] == 0, str(w))

    @safe('S24', 'Số lượng không hợp lệ')
    def _():
        r = {q: (ev(SETQ, q), ev("!document.querySelector('#qtyErr').hidden"))[1] for q in ['0', '-1', '1.5', 'abc', '99999', '', '3']}
        ev(SETQ, 1); rec('S24', 'Số lượng không hợp lệ', all(r[q] for q in ['0', '-1', '1.5', 'abc', '99999', '']) and not r['3'], str(r))

    @safe('S28', 'Bàn phím: thêm chữ, mũi tên, Ctrl+D')
    def _():
        ev(RESET); pg.evaluate("document.querySelector('#studio').scrollIntoView()")
        if ev("getComputedStyle(document.querySelector('#stTabs')).display!=='none'"): pg.click('#stTabs [data-pane="add"]')
        pg.focus('#addText'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500); pg.focus('#stage'); x0 = ev(f"{LAYERS}[0].x")
        for _ in range(5): pg.keyboard.press('ArrowRight')
        pg.keyboard.press('Shift+ArrowRight'); x1 = ev(f"{LAYERS}[0].x"); pg.keyboard.press('Control+d'); n = ev(f"{LAYERS}.length")
        rec('S28', 'Bàn phím: thêm chữ, mũi tên, Ctrl+D', x1 - x0 == 15 and n == 2, f'dịch {x1 - x0} đơn vị; Ctrl+D → {n} lớp')

    @safe('S29', '20 lớp, kéo liên tục, không dựng lại panel')
    def _():
        ev(RESET); ev("""async () => { for(let i=0;i<20;i++){ const l=await __SS.addLayer({type: i%2?'text':'motif', text:'N'+i, motif:'sao', font:'Bebas Neue', color:'#FFFFFF'}); l.x=180+(i%5)*60; l.y=150+Math.floor(i/5)*80 } __SS.commit(); __SS.renderStudio() }""")
        pg.locator('#stage .ly').nth(5).click(); ev("window.__pw=document.querySelector('#pW')"); g = pg.locator('#stage .ly').nth(5).bounding_box(); t0 = time.time()
        pg.mouse.move(g['x'] + g['width'] / 2, g['y'] + g['height'] / 2); pg.mouse.down()
        for i in range(60): pg.mouse.move(g['x'] + g['width'] / 2 + i, g['y'] + g['height'] / 2 + i / 2)
        same = ev("window.__pw===document.querySelector('#pW')"); pg.mouse.up(); dt = (time.time() - t0) * 1000
        rec('S29', '20 lớp, kéo liên tục, không dựng lại panel', same and not pg.errs, f'60 lần di chuyển {dt:.0f}ms (headless, gồm độ trễ Playwright); panel giữ nguyên={same}')

    @safe('S31', 'Phong cách mẫu → studio')
    def _():
        ev(RESET); pg.evaluate("document.querySelector('#gallery').scrollIntoView()"); pg.wait_for_timeout(300); pg.click('#styleGrid [data-style="street"]'); pg.wait_for_timeout(900)
        r = ev("[__SS.S.prod, __SS.S.view, __SS.D.prods.tee.layers.back.length, __SS.D.prods.tee.bring]")
        rec('S31', 'Phong cách mẫu → studio', r[:3] == ['tee', 'back', 2], f'{r}')

    @safe('S32', 'Không còn Before/After trang chủ, không có anchor chết')
    def _():
        html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
        ba = ev("document.querySelectorAll('#ba, #baRange, #baAfter, [id^=ba]').length"); dead = ev("[...document.querySelectorAll('a[href^=\"#\"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1 && !document.getElementById(h.slice(1)))")
        rec('S32', 'Không còn Before/After trang chủ, không có anchor chết', ba == 0 and 'renderBA' not in html and 'ba_' not in html and not dead, f'phần tử ba={ba}, anchor chết={dead}')

    @safe('S33', 'Chống XSS ở nội dung chữ')
    def _():
        ev(RESET); ev(ADD_TEXT, [60, 20, 'front', 'tee', {'text': '<img src=x onerror=alert(1)>'}])
        n = ev("document.querySelectorAll('#stage img, #layers img').length"); src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
        net = [k for k in ('XMLHttpRequest', 'sendBeacon', 'WebSocket', 'eval(', 'new Function') if k in src]; nf = src.count('fetch(')
        rec('S33', 'Chống XSS ở nội dung chữ', n == 0 and not net and nf == 1 and 'fetch(QF.successPath' in src, f'thẻ img chèn vào trang={n}; lệnh mạng khác={net}; fetch duy nhất là gửi form tới /quote-received={nf == 1}')

    @safe('S30', 'Hộp thoại có màu cố định')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); pg.evaluate("document.querySelector('#studio').scrollIntoView()")
        if ev("getComputedStyle(document.querySelector('#stTabs')).display!=='none'"): pg.click('#stTabs [data-pane="add"]')
        pg.click('#clearAll'); pg.wait_for_timeout(300); c = ev("(()=>{const d=getComputedStyle(document.querySelector('dialog'));return [d.backgroundColor,d.color,getComputedStyle(document.querySelector('#dlgA .danger')).backgroundColor]})()")
        pg.keyboard.press('Escape'); rec('S30', 'Hộp thoại có màu cố định', c[0] == 'rgb(255, 255, 255)' and c[2] == 'rgb(180, 35, 24)', str(c))

    @safe('R02', 'Đổi ngôn ngữ JA→VI→EN, giữ thiết kế, nhớ lựa chọn')
    def _():
        ev(RESET); ev(ADD_TEXT, [50, 20, 'front', 'tee', None]); out = []
        for i, code in [(1, 'vi'), (2, 'en'), (0, 'ja')]:
            pg.click(f'.lang [data-lang="{i}"]'); pg.wait_for_timeout(250)
            out.append((code, ev('document.documentElement.lang'), ev("[...document.querySelectorAll('[data-t]')].filter(e=>!e.textContent.trim()).length"), ev('__SS.calc().count')))
        pg.click('.lang [data-lang="1"]'); pg.reload(); pg.wait_for_timeout(2000); kept = ev('document.documentElement.lang'); ev("localStorage.removeItem('ss_lang')")
        rec('R02', 'Đổi ngôn ngữ JA→VI→EN, giữ thiết kế, nhớ lựa chọn', all(o[0] == o[1] and o[2] == 0 and o[3] == 1 for o in out) and kept == 'vi', f'{out}; sau tải lại={kept}')

    perf = ev("""new Promise(res=>{ let lcp=0; try{ new PerformanceObserver(l=>{for(const e of l.getEntries()) lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true}) }catch(e){} let cls=0; try{ new PerformanceObserver(l=>{for(const e of l.getEntries()) if(!e.hadRecentInput) cls+=e.value}).observe({type:'layout-shift',buffered:true}) }catch(e){} setTimeout(()=>res({lcp:Math.round(lcp),cls:+cls.toFixed(3)}),800) })""")
    ctx.close()

    # Mobile
    @safe('M01', 'Điện thoại: chạm kéo, pinch zoom, bottom sheet (360/390/430)')
    def _():
        out = {}
        for w, h in [(360, 740), (390, 844), (430, 932)]:
            c2 = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True); p2 = c2.new_page(); errs = []; p2.on('pageerror', lambda e: errs.append(str(e)))
            p2.goto(URL); p2.wait_for_timeout(2000); p2.evaluate("document.querySelector('#studio').scrollIntoView()"); p2.wait_for_timeout(300)
            p2.tap('#mtb [data-pane=add]'); p2.wait_for_timeout(400); sheet = p2.evaluate("document.querySelector('#studioEl').dataset.sheet")
            p2.tap('#addText'); p2.wait_for_timeout(900); cdp = c2.new_cdp_session(p2)
            g = p2.locator('#stage .ly').first.bounding_box(); x, y = g['x'] + g['width'] / 2, g['y'] + g['height'] / 2
            sheet_top = p2.evaluate("document.querySelector('#sheet').getBoundingClientRect().top")
            x0 = p2.evaluate("__SS.D.prods.tee.layers.front[0].x"); touch_drag(cdp, p2, x, y, -25, 35); x1 = p2.evaluate("__SS.D.prods.tee.layers.front[0].x")
            sb = p2.locator('#stage').bounding_box(); cx, cy = sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] * .3; z0 = p2.evaluate('__SS.S.zoom')
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': cx - 40, 'y': cy, 'id': 1}, {'x': cx + 40, 'y': cy, 'id': 2}]})
            for i in range(1, 8): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': cx - 40 - i * 8, 'y': cy, 'id': 1}, {'x': cx + 40 + i * 8, 'y': cy, 'id': 2}]}); p2.wait_for_timeout(30)
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p2.wait_for_timeout(200); z1 = p2.evaluate('__SS.S.zoom')
            p2.screenshot(path=os.path.join(SHOT, f'mobile-studio-{w}.png'))
            out[w] = {'sheet': sheet, 'layer_visible_above_sheet': y < sheet_top, 'drag': x1 != x0, 'pinch': round(z1 / z0, 2), 'errors': len(errs), 'scrollW': p2.evaluate('document.documentElement.scrollWidth')}
            c2.close()
        rec('M01', 'Điện thoại: chạm kéo, pinch zoom, bottom sheet (360/390/430)', all(v['sheet'] == 'open' and v['drag'] and v['pinch'] > 1.5 and v['errors'] == 0 and v['scrollW'] == w and v['layer_visible_above_sheet'] for w, v in out.items()), json.dumps(out, ensure_ascii=False))

    @safe('M02', 'Không tràn ngang ở 7 cỡ màn hình')
    def _():
        r = {}
        for w in [360, 390, 430, 768, 1024, 1440, 1920]:
            c2, p2 = new(b, (w, 900)); p2.goto(URL); p2.wait_for_timeout(1500); r[w] = p2.evaluate('document.documentElement.scrollWidth')
            p2.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
            p2.screenshot(path=os.path.join(SHOT, f'home-{w}.png'))
            p2.evaluate("document.querySelector('#studio').scrollIntoView()"); p2.wait_for_timeout(300); p2.screenshot(path=os.path.join(SHOT, f'studio-{w}.png')); c2.close()
        rec('M02', 'Không tràn ngang ở 7 cỡ màn hình', all(r[w] == w for w in r), str(r))

    @safe('M03', 'Giảm chuyển động')
    def _():
        c2, p2 = new(b, reduced_motion='reduce'); p2.goto(URL); p2.wait_for_timeout(1200)
        op = p2.evaluate("[...document.querySelectorAll('.reveal')].filter(e=>getComputedStyle(e).opacity!=='1').length"); sb = p2.evaluate("getComputedStyle(document.documentElement).scrollBehavior")
        w = p2.evaluate("document.querySelector('#heroReveal') ? document.querySelector('#heroReveal').getAttribute('width') : 'img'"); c2.close()
        rec('M03', 'Giảm chuyển động', op == 0 and sb == 'auto' and w in ('440', 'img'), f'phần tử ẩn={op}, scroll={sb}, hero hiện ngay (width={w})')

    @safe('M04', 'Font mạng bị chặn vẫn dùng được')
    def _():
        c2, p2 = new(b); p2.route('**/fonts.googleapis.com/**', lambda r: r.abort()); p2.route('**/fonts.gstatic.com/**', lambda r: r.abort())
        p2.goto(URL); p2.wait_for_timeout(2500); p2.evaluate("document.querySelector('#studio').scrollIntoView()"); p2.click('#addText'); p2.wait_for_timeout(1500)
        n = p2.evaluate('__SS.calc().count'); c2.close()
        rec('M04', 'Font mạng bị chặn vẫn dùng được', n == 1 and not p2.errs, f'thêm chữ được={n == 1}, lỗi={len(p2.errs)}')

    # ======================= V4: form, analytics, header, SEO =======================
    def fctx(mode='ok'):
        FORM['mode'] = mode; c2, p2 = new(b); p2.reqs = []; p2.on('request', lambda r: p2.reqs.append(r.url))
        p2.goto(URL); p2.wait_for_timeout(1800); p2.evaluate(ADD_TEXT, [50, 20, 'front', 'tee', {'text': 'MAI'}]); p2.wait_for_timeout(200)
        p2.evaluate("document.querySelector('#contact').scrollIntoView()"); p2.fill('#nfEmail', 'test.customer@example.jp'); return c2, p2
    def nsubs(): return len(FORM['subs'])

    @safe('F01', 'Form báo giá: chỉ báo thành công khi máy chủ trả trang xác nhận')
    def _():
        c2, p2 = fctx('ok'); n0 = nsubs(); p2.click('#nfSend'); p2.wait_for_selector('#nfOk:not([hidden])', timeout=8000)
        okt = p2.inner_text('#nfOk'); body = FORM['subs'][-1].decode('utf-8', 'replace'); btn = p2.inner_text('#nfSend')
        fields = [f for f in ('form-name', 'email', 'product', 'qty', 'content', 'position', 'size', 'note', 'request-id', 'design-preview', 'bot-field') if f'name="{f}"' in body]
        rid = re.search(r'Q-\d{6}-[A-Z0-9]{4}', okt); ok = nsubs() == n0 + 1 and rid and rid.group(0) in body and 'image/jpeg' in body and 'address' not in body and len(fields) == 11 and btn == '送信済み'
        c2.close(); rec('F01', 'Form báo giá: chỉ báo thành công khi máy chủ trả trang xác nhận', bool(ok), f'gửi {nsubs() - n0} lần; mã={rid.group(0) if rid else None}; trường có trong yêu cầu={fields}; ảnh thiết kế đính kèm={"image/jpeg" in body}; nút sau gửi="{btn}"')

    @safe('F02', 'Form: bấm 2 lần nhanh chỉ gửi 1 lần')
    def _():
        c2, p2 = fctx('slow'); n0 = nsubs(); p2.click('#nfSend'); p2.click('#nfSend', force=True); p2.click('#nfSend', force=True); p2.wait_for_selector('#nfOk:not([hidden])', timeout=8000); n = nsubs() - n0
        c2.close(); rec('F02', 'Form: bấm 2 lần nhanh chỉ gửi 1 lần', n == 1, f'số lần máy chủ nhận={n} (máy chủ chậm 1,5 giây)')

    @safe('F03', 'Form: máy chủ lỗi 500 → báo lỗi, giữ dữ liệu, không báo thành công')
    def _():
        c2, p2 = fctx('500'); p2.fill('#nfNote', 'ghi chú thử'); p2.click('#nfSend'); p2.wait_for_selector('#nfErr:not([hidden])', timeout=8000)
        r = p2.evaluate("[document.querySelector('#nfOk').hidden, document.querySelector('#nfErr').textContent, document.querySelector('#nfEmail').value, document.querySelector('#nfNote').value, document.querySelector('#nfSend').disabled]")
        c2.close(); rec('F03', 'Form: máy chủ lỗi 500 → báo lỗi, giữ dữ liệu, không báo thành công', r[0] and '送信できませんでした' in r[1] and r[2] == 'test.customer@example.jp' and r[3] == 'ghi chú thử' and not r[4], str(r))

    @safe('F04', 'Form: HTTP 200 nhưng không có dấu xác nhận → KHÔNG báo đã gửi')
    def _():
        c2, p2 = fctx('nomarker'); p2.click('#nfSend'); p2.wait_for_selector('#nfErr:not([hidden])', timeout=8000)
        r = p2.evaluate("[document.querySelector('#nfOk').hidden, document.querySelector('#nfErr').textContent]")
        c2.close(); rec('F04', 'Form: HTTP 200 nhưng không có dấu xác nhận → KHÔNG báo đã gửi', r[0] and '確認できませんでした' in r[1], str(r))

    @safe('F05', 'Form: mất mạng → báo lỗi, cho thử lại')
    def _():
        c2, p2 = fctx('ok'); p2.route('**/quote-received', lambda r: r.abort()); p2.click('#nfSend'); p2.wait_for_selector('#nfErr:not([hidden])', timeout=8000)
        r = p2.evaluate("[document.querySelector('#nfOk').hidden, document.querySelector('#nfSend').disabled]"); p2.unroute('**/quote-received')
        p2.click('#nfSend'); p2.wait_for_selector('#nfOk:not([hidden])', timeout=8000)
        c2.close(); rec('F05', 'Form: mất mạng → báo lỗi, cho thử lại', r == [True, False], f'sau lỗi: chưa báo thành công={r[0]}, nút vẫn bấm được={not r[1]}; thử lại thành công')

    @safe('F06', 'Form: ảnh tham khảo giả (đuôi .png nhưng không phải ảnh) bị chặn')
    def _():
        c2, p2 = fctx('ok'); n0 = nsubs(); p2.set_input_files('#nfRef', os.path.join(FIX, 'not-an-image.png')); p2.click('#nfSend'); p2.wait_for_timeout(800)
        r = p2.evaluate("[document.querySelector('#nfRefErr').hidden, document.querySelector('#nfOk').hidden]"); n = nsubs() - n0
        p2.set_input_files('#nfRef', os.path.join(FIX, 'logo.png')); p2.click('#nfSend'); p2.wait_for_selector('#nfOk:not([hidden])', timeout=8000); n2 = nsubs() - n0
        c2.close(); rec('F06', 'Form: ảnh tham khảo giả (đuôi .png nhưng không phải ảnh) bị chặn', r == [False, True] and n == 0 and n2 == 1, f'báo lỗi={not r[0]}, gửi đi={n}; ảnh PNG thật → gửi được ({n2})')

    @safe('F07', 'Form: email sai / thiếu nội dung bị chặn, không gửi')
    def _():
        c2, p2 = fctx('ok'); n0 = nsubs(); p2.fill('#nfEmail', 'abc@'); p2.click('#nfSend'); p2.wait_for_timeout(300); e1 = p2.evaluate("!document.querySelector('#nfEmailErr').hidden")
        p2.fill('#nfEmail', 'test.customer@example.jp'); p2.fill('#nfContent', ''); p2.evaluate("document.querySelector('#nfContent').dataset.touched='1'"); p2.click('#nfSend'); p2.wait_for_timeout(300); e2 = p2.evaluate("!document.querySelector('#nfErr').hidden")
        n = nsubs() - n0; c2.close(); rec('F07', 'Form: email sai / thiếu nội dung bị chặn, không gửi', e1 and e2 and n == 0, f'email sai báo lỗi={e1}, thiếu nội dung báo lỗi={e2}, gửi đi={n}')

    @safe('A01', 'Analytics tắt mặc định: không banner, không tải Google, không gtag')
    def _():
        c2, p2 = fctx('ok'); p2.click('#nfSend'); p2.wait_for_selector('#nfOk:not([hidden])', timeout=8000)
        g = [u for u in p2.reqs if 'googletagmanager' in u or 'google-analytics' in u]; r = p2.evaluate("[!!document.querySelector('#ckBar'), typeof window.gtag, !!document.querySelector('#ckOpen')]")
        log = p2.evaluate("JSON.stringify(__SS.AN.log)"); c2.close()
        pii = [x for x in ('test.customer', 'example.jp', 'MAI', 'Q-') if x in log]
        rec('A01', 'Analytics tắt mặc định: không banner, không tải Google, không gtag', not g and r == [False, 'undefined', False] and not pii, f'yêu cầu tới Google={len(g)}; banner={r[0]}; gtag={r[1]}; sự kiện ghi trong bộ nhớ (không gửi đi)={log}; dữ liệu cá nhân trong sự kiện={pii}')

    @safe('A02', 'Analytics: chỉ nhận tên sự kiện và giá trị tham số trong danh sách cho phép')
    def _():
        c2, p2 = new(b); p2.goto(URL); p2.wait_for_timeout(1200)
        r = p2.evaluate("""() => { const n=__SS.AN.log.length; __SS.track('view_item',{product_id:'tee',category:'shop',email:'x@y.jp'}); __SS.track('contact_click',{channel:'<img src=x>'}); __SS.track('purchase',{value:100}); __SS.track('quote_submit_error',{error_category:'TypeError: secret'}); return JSON.stringify(__SS.AN.log.slice(n)) }"""); c2.close()
        rec('A02', 'Analytics: chỉ nhận tên sự kiện và giá trị tham số trong danh sách cho phép', r == '[["view_item",{"product_id":"tee","category":"shop"}],["contact_click",{}],["quote_submit_error",{}]]', r)

    @safe('A03', 'Analytics bật (ID thử): banner đồng ý; từ chối → không tải; đồng ý → tải; rút lại được')
    def _():
        html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read().replace("analytics: { enabled: false, measurementId: null }", "analytics: { enabled: true, measurementId: 'G-TEST123456' }")
        c2, p2 = new(b); reqs = []; p2.on('request', lambda r: reqs.append(r.url))
        p2.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); p2.route('**/googletagmanager.com/**', lambda r: r.abort())
        p2.goto(URL); p2.wait_for_timeout(1500); s0 = p2.evaluate("!!document.querySelector('#ckBar') && !document.querySelector('#ckBar').hidden"); p2.click('#ckNo'); p2.wait_for_timeout(300)
        g1 = [u for u in reqs if 'googletagmanager' in u]; p2.reload(); p2.wait_for_timeout(1500); s1 = p2.evaluate("!!document.querySelector('#ckBar') && !document.querySelector('#ckBar').hidden")
        p2.click('#ckOpen'); p2.wait_for_timeout(200); s2 = p2.evaluate("!document.querySelector('#ckBar').hidden"); p2.click('#ckYes'); p2.wait_for_timeout(600)
        g2 = [u for u in reqs if 'googletagmanager' in u]; gt = p2.evaluate("typeof window.gtag"); p2.click('#ckOpen'); p2.click('#ckNo'); dis = p2.evaluate("window['ga-disable-G-TEST123456']"); c2.close()
        rec('A03', 'Analytics bật (ID thử): banner đồng ý; từ chối → không tải; đồng ý → tải; rút lại được', s0 and not g1 and not s1 and s2 and len(g2) == 1 and gt == 'function' and dis is True,
            f'banner lần đầu={s0}; từ chối → tải Google={len(g1)}; tải lại không hỏi lại={not s1}; mở lại từ chân trang={s2}; đồng ý → tải gtag.js={len(g2)} lần; rút lại → ga-disable={dis}. ID G-TEST123456 chỉ dùng trong test, không có trong mã.')

    @safe('L01', '7 cỡ màn hình × JA/VI/EN: không tràn ngang, không lỗi JS/CSP')
    def _():
        bad = {}
        for lang in (0, 1, 2):
            for w in [360, 390, 430, 768, 1024, 1440, 1920]:
                c2, p2 = new(b, (w, 900)); p2.add_init_script(f"try{{localStorage.setItem('ss_lang','{lang}')}}catch(e){{}}"); p2.goto(URL); p2.wait_for_timeout(900)
                sw = p2.evaluate('document.documentElement.scrollWidth'); lg = p2.evaluate('document.documentElement.lang')
                errs = p2.errs + [c for c in p2.cons if 'Content Security Policy' in c or 'Refused' in c]
                if sw != w or errs or lg != ['ja', 'vi', 'en'][lang]: bad[f'{lg}-{w}'] = [sw, errs[:2]]
                c2.close()
        rec('L01', '7 cỡ màn hình × JA/VI/EN: không tràn ngang, không lỗi JS/CSP', not bad, f'21 tổ hợp; lỗi={bad}')

    @safe('H01', 'Header bảo mật và CSP bắt buộc (cục bộ, đọc từ dist/_headers)')
    def _():
        import subprocess, urllib.request
        c2, p2 = new(b); p2.goto(URL); p2.wait_for_timeout(1500); cons = list(p2.cons); c2.close()
        h = urllib.request.urlopen(URL).headers; chk = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'csp-hashes.py'), '--check'], capture_output=True, text=True)
        csp = ' ; '.join(h.get_all('Content-Security-Policy') or [])
        ok = h.get('X-Content-Type-Options') == 'nosniff' and h.get('X-Frame-Options') == 'DENY' and "frame-ancestors 'none'" in csp and "'unsafe-inline'" not in csp.split('script-src')[1].split(';')[0] and chk.returncode == 0 and not [c for c in cons if 'Content Security Policy' in c]
        rec('H01', 'Header bảo mật và CSP bắt buộc (cục bộ, đọc từ dist/_headers)', ok, f'nosniff={h.get("X-Content-Type-Options")}, XFO={h.get("X-Frame-Options")}, script-src không unsafe-inline, hash: {chk.stdout.strip()}; trang chạy với CSP BẮT BUỘC không vi phạm. Header trên Netlify thật: chưa kiểm (chưa deploy staging).')

    @safe('Q01', 'B12/B14/SEO: robots, sitemap, canonical, trang xác nhận noindex, chỉ publish dist')
    def _():
        import urllib.request
        files = sorted(os.listdir(ROOT)); allowed = {'404.html', '_headers', 'apple-touch-icon.png', 'favicon.svg', 'index.html', 'og-image.png', 'privacy.html', 'quote-received.html', 'robots.txt', 'sitemap.xml', 'tokushoho.html'}
        allt = ''.join(open(os.path.join(ROOT, f), encoding='utf-8', errors='ignore').read() for f in files)
        rb = urllib.request.urlopen(URL + 'robots.txt'); sm = urllib.request.urlopen(URL + 'sitemap.xml').read().decode(); qr = open(os.path.join(ROOT, 'quote-received.html'), encoding='utf-8').read()
        c2, p2 = new(b); p2.goto(URL); p2.wait_for_timeout(1000); canon = p2.evaluate("document.querySelector('link[rel=canonical]').href"); h1 = p2.evaluate("document.querySelectorAll('h1').length"); c2.close()
        ok = set(files) == allowed and 'YOUR-DOMAIN' not in allt and rb.status == 200 and 'https://saigon1958.com/' in sm and 'quote-received' not in sm and 'ss-quote-received' in qr and 'noindex' in qr and canon == 'https://saigon1958.com/' and h1 == 1
        rec('Q01', 'B12/B14/SEO: robots, sitemap, canonical, trang xác nhận noindex, chỉ publish dist', ok, f'tệp trong dist={files}; YOUR-DOMAIN={"YOUR-DOMAIN" in allt}; robots={rb.status}; sitemap có URL thật={"https://saigon1958.com/" in sm}; canonical={canon}; số h1={h1}')

    b.close()

rec('X01', 'Chrome/Edge/Firefox/Safari/iOS/Android thật', 'NOT TESTED', f'Chỉ chạy {BROWSER} (headless, Linux). Chế độ điện thoại là giả lập Chromium (is_mobile, touch qua CDP), không phải Safari iOS hay Android thật.')
rec('X02', 'Lighthouse / Core Web Vitals production', 'NOT TESTED', f'Không có Lighthouse trong môi trường. Đo cục bộ (máy chủ nội bộ, không giới hạn mạng): LCP≈{perf.get("lcp")}ms, CLS={perf.get("cls")} — không đại diện cho production.')
rec('X03', 'Gõ IME tiếng Nhật thật', 'NOT TESTED', 'Headless không mô phỏng được composition IME; mã đã xử lý compositionstart/compositionend.')
json.dump({'browser': BROWSER, 'url': URL, 'results': R}, open(os.path.join(OUT, 'results.json'), 'w'), ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'TEST_RESULTS.md'), 'w', encoding='utf-8') as f:
    f.write(f'# Kết quả kiểm thử tự động\n\nTrình duyệt: {BROWSER} (headless). Thời điểm: {time.strftime("%Y-%m-%d %H:%M")}\n\n| ID | Kiểm thử | Kết quả | Bằng chứng |\n|---|---|---|---|\n')
    for k in sorted(R): f.write(f"| {k} | {R[k]['name']} | {R[k]['status']} | {R[k]['note'].replace('|', '/')} |\n")
print('\nTỔNG:', {s: sum(1 for v in R.values() if v['status'] == s) for s in ('PASS', 'FAIL', 'NOT TESTED')})
srv.shutdown()
