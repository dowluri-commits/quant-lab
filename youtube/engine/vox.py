"""VOX-COLLAGE layer on top of the noir engine: real footage + cut-out stickers.

- Clip: streams a video file through ffmpeg (graded, cropped, looped) one frame per render frame.
- footage(): paints the current clip frame into a card (full-screen, rounded, polaroid or torn paper)
  with Ken Burns zoom/pan. Camera keys with zoom < 1 reveal the card sitting on a dark desk.
- sticker(): draws any figure/prop as a die-cut sticker (white outline + drop shadow).
- Annotations: highlighter, hand-drawn circle, arrow, label chip, torn note.
"""
import math, os, random, subprocess, json, urllib.request
import cairo
import numpy as np
import noir
from noir import *

GRADES = {
    # dark documentary grade: lifted contrast, muted colour, cool shadows / warm highs
    "noir": "eq=contrast=1.12:saturation=0.72:brightness=-0.035,colorbalance=rs=-0.04:bs=0.05:rh=0.05:bh=-0.04",
    "warm": "eq=contrast=1.08:saturation=0.8,colorbalance=rm=0.06:bm=-0.05",
    "sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.06:brightness=-0.03",
    "mono": "hue=s=0,eq=contrast=1.2:brightness=-0.05",
    "xray": "hue=s=0,eq=contrast=1.35,colorchannelmixer=.2:.2:.2:0:.55:.55:.55:0:.65:.65:.65",
    "warmblur": "gblur=sigma=9,eq=contrast=1.08:saturation=0.8:brightness=-0.04,colorbalance=rm=0.06:bm=-0.05",
    "noirblur": "gblur=sigma=9,eq=contrast=1.12:saturation=0.72:brightness=-0.06",
    "red": "hue=s=0,eq=contrast=1.2:brightness=-0.06,colorchannelmixer=.9:.2:.1:0:.15:.15:.15:0:.15:.15:.15",
}

class Clip:
    """Streams frames of a video file at a fixed size (in output pixels)."""
    def __init__(self, path, w, h, start=0.0, grade="noir", fps=FPS, speed=1.0):
        self.w, self.h = int(w), int(h)
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                       capture_output=True, text=True).stdout.strip())
            start = start % max(dur - 0.3, 0.5)
        except ValueError:
            pass
        vf = [f"setpts=PTS/{speed}" if speed != 1 else None,
              f"scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos",
              f"crop={self.w}:{self.h}", f"fps={fps}", GRADES.get(grade, grade) if grade else None, "format=bgra"]
        vf = ",".join(v for v in vf if v)
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{start:.2f}", "-i", path,
                                   "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgra", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.n = self.w * self.h * 4
        self.surf = None
        self._arr = None

    def next(self):
        b = self.p.stdout.read(self.n)
        if len(b) == self.n:
            self._arr = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 4).copy()
            self.surf = cairo.ImageSurface.create_for_data(memoryview(self._arr).cast("B"), cairo.FORMAT_ARGB32,
                                                           self.w, self.h, self.w * 4)
        return self.surf

    def close(self):
        try:
            self.p.kill(); self.p.wait(timeout=2)
        except Exception:
            pass

# ---------------------------------------------------------------- card shapes
def _torn_path(c, x, y, w, h, seed=1, amp=7):
    rnd = random.Random(seed)
    c.new_path()
    step = 14
    pts = []
    for i in range(int(w / step) + 1):
        pts.append((x + i * step, y + rnd.uniform(-amp, amp)))
    for i in range(int(h / step) + 1):
        pts.append((x + w + rnd.uniform(-amp, amp), y + i * step))
    for i in range(int(w / step) + 1):
        pts.append((x + w - i * step, y + h + rnd.uniform(-amp, amp)))
    for i in range(int(h / step) + 1):
        pts.append((x + rnd.uniform(-amp, amp), y + h - i * step))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()

def _shape(c, x, y, w, h, style, seed):
    if style == "torn":
        _torn_path(c, x, y, w, h, seed)
    elif style == "round":
        c.new_path(); rrect(c, x, y, w, h, 18)
    else:
        c.new_path(); c.rectangle(x, y, w, h)

def footage(c, clip, x=0, y=0, w=W, h=H, zoom=1.0, pan=(0.0, 0.0), style="full", border=0, seed=3,
            angle=0.0, alpha=1.0, shadow=True):
    """Paint the clip's current frame into a card with Ken Burns zoom/pan.
    pan is in fractions of the card (−0.5..0.5)."""
    surf = clip.surf if clip else None
    S = noir.S_OUT[0]
    c.save()
    cx, cy = x + w / 2, y + h / 2
    c.translate(cx, cy); c.rotate(math.radians(angle)); c.translate(-cx, -cy)
    if style != "full" and shadow:
        c.save(); c.translate(16, 22); _shape(c, x - border, y - border, w + 2 * border, h + 2 * border + (border * 3 if style == "polaroid" else 0), style, seed)
        rgb(c, (0, 0, 0), 0.55 * alpha); c.fill(); c.restore()
    if border:
        _shape(c, x - border, y - border, w + 2 * border, h + 2 * border + (border * 3 if style == "polaroid" else 0), style, seed)
        rgb(c, (0.95, 0.93, 0.88), alpha); c.fill()
    _shape(c, x, y, w, h, "rect" if style in ("polaroid",) else style, seed)
    c.clip()
    if surf is not None:
        sw, sh = surf.get_width() / S, surf.get_height() / S
        k = max(w / sw, h / sh) * zoom
        c.translate(cx + pan[0] * w, cy + pan[1] * h)
        c.scale(k / S, k / S)
        c.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2)
        c.get_source().set_filter(cairo.FILTER_GOOD)
        c.paint_with_alpha(alpha)
    else:
        rgb(c, (0.1, 0.1, 0.12)); c.paint()
    c.restore()

def kenburns(t, d, z0=1.0, z1=1.12, p0=(0, 0), p1=(0, 0)):
    e = ease_io(clamp(t / max(d, 0.01)))
    return lerp(z0, z1, e), (lerp(p0[0], p1[0], e), lerp(p0[1], p1[1], e))

# ---------------------------------------------------------------- desk background
_DESK = {}
def desk(c):
    S = noir.S_OUT[0]
    if "d" not in _DESK:
        rng = np.random.default_rng(21)
        h2, w2 = H // 2, W // 2
        n = rng.normal(0, 1, (h2 // 6 + 1, w2 // 6 + 1))
        n = np.kron(n, np.ones((6, 6)))[:h2, :w2]
        fine = rng.normal(0, 1, (h2, w2))
        v = 0.085 + 0.012 * n + 0.01 * fine
        arr = np.zeros((h2, w2, 4), np.uint8)
        arr[..., 0] = np.clip(v * 1.15 * 255, 0, 255)
        arr[..., 1] = np.clip(v * 1.0 * 255, 0, 255)
        arr[..., 2] = np.clip(v * 0.95 * 255, 0, 255)
        arr[..., 3] = 255
        _DESK["arr"] = arr
        _DESK["d"] = cairo.ImageSurface.create_for_data(memoryview(arr).cast("B"), cairo.FORMAT_ARGB32, w2, h2, w2 * 4)
    c.save(); c.translate(-400, -300); c.scale((W + 800) / (W / 2), (H + 600) / (H / 2))
    c.set_source_surface(_DESK["d"], 0, 0); c.paint(); c.restore()

# ---------------------------------------------------------------- stickers
def sticker(c, draw, outline=9, shadow=(10, 14), alpha=1.0):
    """Render draw(c) as a die-cut sticker: white outline + soft drop shadow."""
    c.push_group(); draw(c); pat = c.pop_group()
    if shadow:
        c.save(); c.translate(*shadow); rgb(c, (0, 0, 0), 0.45 * alpha)
        for a in range(0, 360, 45):
            c.save(); c.translate(outline * math.cos(math.radians(a)), outline * math.sin(math.radians(a)))
            c.mask(pat); c.restore()
        c.restore()
    rgb(c, (0.97, 0.96, 0.93), alpha)
    for a in range(0, 360, 30):
        c.save(); c.translate(outline * math.cos(math.radians(a)), outline * math.sin(math.radians(a)))
        c.mask(pat); c.restore()
    c.set_source(pat); c.paint_with_alpha(alpha)

# ---------------------------------------------------------------- annotations
def highlight(c, x, y, w, h, p, col=(1.0, 0.86, 0.2), a=0.55):
    if p <= 0:
        return
    c.rectangle(x, y, w * ease_out(p), h); rgb(c, col, a); c.fill()

def scribble_circle(c, x, y, rx, ry, p, col=CRIMSON, lw=7, seed=2):
    if p <= 0:
        return
    rnd = random.Random(seed)
    n = 90
    end = int(n * 1.15 * ease_out(p))
    c.new_path()
    for i in range(end):
        a = -2.2 + 2 * math.pi * i / n
        wob = 1 + 0.05 * math.sin(i * 0.4 + seed) + rnd.uniform(-0.01, 0.01)
        px, py = x + rx * wob * math.cos(a), y + ry * wob * math.sin(a) + i * 0.15
        (c.line_to if i else c.move_to)(px, py)
    st(c, lw, col)

def hand_arrow(c, x0, y0, x1, y1, p, col=GOLD_L, lw=6, bend=0.25):
    if p <= 0:
        return
    e = ease_out(p)
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    n = 40
    pts = []
    for i in range(int(n * e) + 1):
        u = i / n
        pts.append(((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1))
    if len(pts) > 1:
        poly(c, pts); st(c, lw, col)
    if e > 0.95:
        ang = math.atan2(y1 - my, x1 - mx)
        for s_ in (-1, 1):
            poly(c, [(x1, y1), (x1 - 26 * math.cos(ang + s_ * 0.5), y1 - 26 * math.sin(ang + s_ * 0.5))]); st(c, lw, col)

def chip(c, x, y, label, p=1.0, size=30, bg=(0.04, 0.04, 0.05), fg=CREAM, accent=GOLD, anchor="l"):
    if p <= 0:
        return
    w = tw(c, label, size, "Montserrat", bold=True, track=3) + 44
    h = size * 1.7
    x0 = x if anchor == "l" else x - w / 2
    c.save(); c.translate(lerp(-30, 0, ease_out(p)), 0)
    c.rectangle(x0, y - h / 2, w, h); rgb(c, bg, 0.92 * clamp(p * 2)); c.fill()
    c.rectangle(x0, y - h / 2, 8, h); rgb(c, accent, clamp(p * 2)); c.fill()
    tx(c, label, x0 + 26, y, size, "Montserrat", col=fg, anchor="l", bold=True, track=3, alpha=clamp(p * 2))
    c.restore()

def lower_third(c, title, sub, p, x=90, y=840, flag=None):
    if p <= 0:
        return
    e = ease_out(p)
    w = max(tw(c, title, 44, "Bebas Neue", track=4), tw(c, sub, 18, "Montserrat", bold=True, track=5)) + 70
    c.save(); c.rectangle(x, y - 50, w * e, 112); c.clip()
    c.rectangle(x, y - 50, w, 70); rgb(c, (0.03, 0.03, 0.04), 0.92); c.fill()
    c.rectangle(x, y + 20, w, 42); rgb(c, GOLD, 0.95); c.fill()
    tx(c, title, x + 30, y - 14, 44, "Bebas Neue", col=CREAM, anchor="l", track=4)
    tx(c, sub, x + 30, y + 41, 18, "Montserrat", col=VOID, anchor="l", bold=True, track=5)
    c.restore()

def torn_note(c, x, y, lines, p, angle=-3, size=34, seed=5):
    if p <= 0:
        return
    with pop(c, x, y, p):
        c.save(); c.translate(x, y); c.rotate(math.radians(angle))
        w = max(tw(c, l, size, "Special Elite") for l in lines) + 80
        h = len(lines) * size * 1.5 + 50
        c.save(); c.translate(10, 14); _torn_path(c, -w / 2, -h / 2, w, h, seed, 5); rgb(c, (0, 0, 0), 0.5); c.fill(); c.restore()
        _torn_path(c, -w / 2, -h / 2, w, h, seed, 5); rgb(c, PAPER); c.fill()
        for i, l in enumerate(lines):
            tx(c, l, -w / 2 + 40, -h / 2 + 25 + size * 0.75 + i * size * 1.5, size, "Special Elite", col=DARKINK, anchor="l")
        c.restore()

def tape(c, x, y, w=150, angle=-20):
    c.save(); c.translate(x, y); c.rotate(math.radians(angle))
    c.rectangle(-w / 2, -20, w, 40); rgb(c, (0.92, 0.88, 0.7), 0.55); c.fill(); c.restore()

# ---------------------------------------------------------------- Pexels
PEXELS = "https://api.pexels.com/videos/search"

def pexels_fetch(query, dest_dir, n=1, min_w=1920, orientation="landscape", pick=0):
    """Download the best HD/4K landscape file for a query. Key is injected by the network proxy."""
    os.makedirs(dest_dir, exist_ok=True)
    safe = "".join(ch if ch.isalnum() else "_" for ch in query)[:60]
    out = os.path.join(dest_dir, f"{safe}_{pick}.mp4")
    meta = out.replace(".mp4", ".json")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        return out
    url = f"{PEXELS}?query={urllib.parse.quote(query)}&orientation={orientation}&size=large&per_page=10"
    req = urllib.request.Request(url, headers={"Authorization": "proxy-injected", "User-Agent": "ytlab/1.0"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    vids = data.get("videos", [])
    if not vids:
        raise RuntimeError(f"no results for {query}")
    v = vids[min(pick, len(vids) - 1)]
    files = [f for f in v["video_files"] if f.get("width") and f["width"] >= min_w and f.get("file_type") == "video/mp4"]
    files = sorted(files or v["video_files"], key=lambda f: (f.get("width") or 0))
    f = files[0] if files[0].get("width", 0) >= min_w else files[-1]
    urllib.request.urlretrieve(f["link"], out)
    json.dump({"query": query, "id": v["id"], "url": v["url"], "user": v["user"]["name"], "duration": v["duration"],
               "width": f.get("width")}, open(meta, "w"))
    return out

import urllib.parse  # noqa: E402
