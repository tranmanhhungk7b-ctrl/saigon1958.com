#!/usr/bin/env python3
"""Đăng bài Instagram theo hàng chờ (.github/instagram/queue.json).

Chỉ đăng mục có status "approved" và publish_at <= bây giờ, mỗi lần chạy tối đa
MAX_PER_RUN bài. Dùng Instagram API with Instagram Login (graph.instagram.com),
không cần Trang Facebook. Chỉ dùng thư viện chuẩn của Python.

Biến môi trường:
  IG_TOKEN        mã truy cập dài hạn (GitHub Secret)
  SITE_URL        mặc định https://saigon1975.com (ảnh phải có link công khai)
  IG_API_VERSION  ví dụ "v24.0"; để trống = bản mặc định của app
  DRY_RUN=1       chỉ in ra, không gọi API, không sửa hàng chờ
  MAX_PER_RUN     mặc định 1

Lệnh phụ:  python ig_post.py refresh   -> gia hạn token, in token mới ra stdout
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join(HERE, "queue.json")
SITE = os.environ.get("SITE_URL", "https://saigon1975.com").rstrip("/")
VER = os.environ.get("IG_API_VERSION", "").strip("/")
BASE = os.environ.get("IG_API_BASE", "https://graph.instagram.com") + (f"/{VER}" if VER else "")
TOKEN = os.environ.get("IG_TOKEN", "")
DRY = os.environ.get("DRY_RUN") == "1"
MAX_PER_RUN = int(os.environ.get("MAX_PER_RUN", "1"))
JST = dt.timezone(dt.timedelta(hours=9))


class IGError(Exception):
    pass


def api(method, path, **params):
    params["access_token"] = TOKEN
    url = f"{BASE}/{path.lstrip('/')}"
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    if DRY:
        shown = {k: v for k, v in params.items() if k != "access_token"}
        print(f"[DRY] {method} {url.split('?')[0]} {shown}")
        return {"id": "DRY_ID", "status_code": "FINISHED", "permalink": "https://instagram.com/p/DRY"}
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise IGError(f"{method} {path} -> HTTP {e.code}: {body}") from None


def media_url(rel):
    if rel.startswith("http"):
        return rel
    return f"{SITE}/{rel.lstrip('/')}"


def check_public(url):
    """Meta tải ảnh qua link công khai: kiểm tra trước để báo lỗi dễ hiểu
    (ví dụ Netlify chưa deploy xong)."""
    if DRY:
        print(f"[DRY] kiểm tra link {url}")
        return
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status != 200:
                raise IGError(f"Link media trả về {r.status}: {url}")
    except urllib.error.HTTPError as e:
        raise IGError(f"Link media không truy cập được ({e.code}): {url}") from None


def is_video(rel):
    return rel.lower().endswith((".mp4", ".mov"))


def wait_ready(container_id, timeout=600):
    """Video/Reels cần thời gian xử lý; ảnh thường xong ngay."""
    start = time.time()
    while True:
        st = api("GET", container_id, fields="status_code,status")
        code = st.get("status_code")
        if code in ("FINISHED", "PUBLISHED"):
            return
        if code in ("ERROR", "EXPIRED"):
            raise IGError(f"Container {container_id} lỗi: {st}")
        if time.time() - start > timeout:
            raise IGError(f"Container {container_id} quá {timeout}s chưa xong: {st}")
        time.sleep(10)


def create_container(uid, item):
    kind = item.get("type", "image")
    media = item["media"]
    cap = item.get("caption", "")
    for m in media:
        check_public(media_url(m))

    if kind == "carousel":
        if not 2 <= len(media) <= 10:
            raise IGError("Carousel cần 2–10 ảnh/video")
        children = []
        for m in media:
            p = {"is_carousel_item": "true"}
            if is_video(m):
                p.update(media_type="VIDEO", video_url=media_url(m))
            else:
                p["image_url"] = media_url(m)
            c = api("POST", f"{uid}/media", **p)["id"]
            wait_ready(c)
            children.append(c)
        return api("POST", f"{uid}/media", media_type="CAROUSEL",
                   children=",".join(children), caption=cap)["id"]

    if kind == "reel":
        p = {"media_type": "REELS", "video_url": media_url(media[0]), "caption": cap,
             "share_to_feed": "true"}
        if item.get("cover"):
            p["cover_url"] = media_url(item["cover"])
        return api("POST", f"{uid}/media", **p)["id"]

    if kind == "story":
        p = {"media_type": "STORIES"}
        if is_video(media[0]):
            p["video_url"] = media_url(media[0])
        else:
            p["image_url"] = media_url(media[0])
        return api("POST", f"{uid}/media", **p)["id"]

    # ảnh đơn
    return api("POST", f"{uid}/media", image_url=media_url(media[0]), caption=cap)["id"]


def publish(uid, item):
    cid = create_container(uid, item)
    wait_ready(cid)
    mid = api("POST", f"{uid}/media_publish", creation_id=cid)["id"]
    link = api("GET", mid, fields="permalink").get("permalink", "")
    return mid, link


def parse_time(s):
    t = dt.datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=JST)


def run():
    if not TOKEN and not DRY:
        sys.exit("Thiếu IG_TOKEN (GitHub Secret).")
    with open(QUEUE, encoding="utf-8") as f:
        queue = json.load(f)
    now = dt.datetime.now(dt.timezone.utc)
    due = [q for q in queue if q.get("status") == "approved"
           and parse_time(q["publish_at"]) <= now]
    due.sort(key=lambda q: parse_time(q["publish_at"]))
    if not due:
        print("Không có bài nào tới giờ đăng.")
        return 0

    uid = "me" if DRY else api("GET", "me", fields="user_id,username")["user_id"]
    failed = 0
    for item in due[:MAX_PER_RUN]:
        print(f"Đăng {item['id']} ({item.get('type', 'image')})…")
        try:
            mid, link = publish(uid, item)
            item.update(status="posted", media_id=mid, permalink=link,
                        posted_at=dt.datetime.now(JST).isoformat(timespec="minutes"))
            item.pop("error", None)
            print(f"  OK {link}")
        except IGError as e:
            failed += 1
            item["status"] = "failed"
            item["error"] = str(e)[:500]
            print(f"  LỖI {e}", file=sys.stderr)

    if not DRY:
        with open(QUEUE, "w", encoding="utf-8") as f:
            json.dump(queue, f, ensure_ascii=False, indent=2)
            f.write("\n")
    return 1 if failed else 0


def refresh():
    """Gia hạn token dài hạn thêm 60 ngày (token phải còn hạn và >24h tuổi)."""
    r = api("GET", "refresh_access_token", grant_type="ig_refresh_token")
    days = int(r.get("expires_in", 0)) // 86400
    print(f"Token mới còn {days} ngày", file=sys.stderr)
    print(r["access_token"])
    return 0


if __name__ == "__main__":
    sys.exit(refresh() if sys.argv[1:] == ["refresh"] else run())
