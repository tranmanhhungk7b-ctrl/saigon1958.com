#!/usr/bin/env python3
"""Thêm một bài NHÁP vào hàng chờ Instagram.

  python prepare.py REPO_DIR caption.txt "2026-12-23T19:00" ảnh1 [ảnh2 ...] [--type reel|story]

- Ảnh: chuyển sang JPEG (Instagram API chỉ nhận JPEG), cạnh dài ≤1440px,
  tỉ lệ được ép về khoảng 4:5 … 1.91:1 bằng cách thêm viền trắng (không cắt mất hình).
- Video: chuyển H.264/AAC mp4, rộng ≤1080 (dùng cho Reels/Story).
- Lưu vào ig/<id>-N.jpg|mp4 (thư mục public trên web) và thêm mục status "draft".
  Chủ duyệt caption xong mới đổi sang "approved" thì bài mới được đăng.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageOps

MIN_RATIO, MAX_RATIO = 4 / 5, 1.91


def fit_ratio(im):
    w, h = im.size
    r = w / h
    if r < MIN_RATIO:            # quá dọc -> thêm viền hai bên
        nw = round(h * MIN_RATIO)
        canvas = Image.new("RGB", (nw, h), "white")
        canvas.paste(im, ((nw - w) // 2, 0))
        return canvas
    if r > MAX_RATIO:            # quá ngang -> thêm viền trên dưới
        nh = round(w / MAX_RATIO)
        canvas = Image.new("RGB", (w, nh), "white")
        canvas.paste(im, (0, (nh - h) // 2))
        return canvas
    return im


def to_jpeg(src, dst):
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    im = fit_ratio(im.convert("RGB"))
    im.thumbnail((1440, 1440), Image.LANCZOS)
    im.save(dst, "JPEG", quality=88, optimize=True, progressive=True)


def to_mp4(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                    "-vf", "scale='min(1080,iw)':-2", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", dst], check=True)


def main(argv):
    kind = None
    if "--type" in argv:
        i = argv.index("--type")
        kind = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    repo, cap_file, when, *files = argv
    qpath = os.path.join(repo, ".github/instagram/queue.json")
    with open(qpath, encoding="utf-8") as f:
        queue = json.load(f)
    n = max([int(q["id"][2:]) for q in queue] + [0]) + 1
    pid = f"ig{n:03d}"
    os.makedirs(os.path.join(repo, "ig"), exist_ok=True)
    media = []
    for k, src in enumerate(files, 1):
        video = src.lower().endswith((".mp4", ".mov", ".m4v"))
        rel = f"ig/{pid}-{k}.{'mp4' if video else 'jpg'}"
        (to_mp4 if video else to_jpeg)(src, os.path.join(repo, rel))
        media.append(rel)
    if kind is None:
        kind = "carousel" if len(media) > 1 else ("reel" if media[0].endswith(".mp4") else "image")
    with open(cap_file, encoding="utf-8") as f:
        caption = f.read().strip()
    if len(caption) > 2200 or caption.count("#") > 30:
        sys.exit("Caption vượt giới hạn Instagram (2200 ký tự / 30 hashtag)")
    queue.append({"id": pid, "status": "draft", "type": kind,
                  "publish_at": when if "+" in when else when + "+09:00",
                  "media": media, "caption": caption})
    with open(qpath, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(pid, media)


if __name__ == "__main__":
    main(sys.argv[1:])
