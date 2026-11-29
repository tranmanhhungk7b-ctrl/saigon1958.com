#!/usr/bin/env python3
"""Tính lại hash CSP cho các khối <script> trong dist/*.html và cập nhật dist/_headers.
Chạy:  python3 tools/csp-hashes.py        (ghi đè dòng script-src trong dist/_headers)
       python3 tools/csp-hashes.py --check (chỉ kiểm tra, trả mã lỗi 1 nếu hash đã cũ)
Bỏ qua <script type="application/ld+json"> (không phải mã chạy, CSP không áp dụng)."""
import base64, glob, hashlib, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist')
HEADERS = os.path.join(ROOT, '_headers')

def hashes():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r'<script(\s[^>]*)?>(.*?)</script>', s, re.S):
            attrs = m.group(1) or ''
            if 'application/ld+json' in attrs or re.search(r'\ssrc=', attrs):
                continue
            h = "'sha256-%s'" % base64.b64encode(hashlib.sha256(m.group(2).encode('utf-8')).digest()).decode()
            if h not in out:
                out.append(h)
    return out

def main():
    want = "script-src 'self' " + ' '.join(hashes())
    txt = open(HEADERS, encoding='utf-8').read()
    new = re.sub(r"script-src 'self'[^;]*", want, txt, count=1)
    if '--check' in sys.argv:
        ok = new == txt
        print('OK: hash CSP khớp' if ok else 'CŨ: chạy lại không có --check để cập nhật dist/_headers')
        sys.exit(0 if ok else 1)
    open(HEADERS, 'w', encoding='utf-8').write(new)
    print('Đã cập nhật', HEADERS, '-', len(hashes()), 'hash')

if __name__ == '__main__':
    main()
