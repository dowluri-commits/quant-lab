"""Minimal stickman explainer engine: cairo drawing + piper TTS + ffmpeg.

Scenes are plain functions  scene(c, t, d, ev)  drawn at 1920x1080, where
t = local time in the beat, d = beat duration, ev = word-timing helper.
"""
import math, os, re, subprocess, wave, random
import cairo
import numpy as np

W, H, FPS, SR = 1920, 1080, 30, 44100

BG = (0.98, 0.973, 0.949)
INK = (0.13, 0.13, 0.13)
ORANGE = (0.95, 0.55, 0.16)
SKIN = (0.98, 0.86, 0.68)
BLUE = (0.17, 0.47, 0.87)
RED = (0.86, 0.18, 0.15)
GREEN = (0.16, 0.62, 0.32)
YELLOW = (0.99, 0.76, 0.16)
NAVY = (0.16, 0.21, 0.36)
WINDOW = (0.83, 0.91, 0.97)
WALL = (0.93, 0.93, 0.94)
GREYT = (0.45, 0.45, 0.47)
WHITE = (1, 1, 1)
PURPLE = (0.45, 0.33, 0.75)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x

def ease_back(x):
    x = clamp(x)
    c1 = 1.9
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2

def prog(t, start, dur=0.35):
    return clamp((t - start) / dur)

def lerp(a, b, p):
    return a + (b - a) * p

# ---------------------------------------------------------------- primitives
def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0], col[1], col[2], a)

def poly(c, pts, close=False):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()

def stroke(c, lw=5, col=INK):
    rgb(c, col)
    c.set_line_width(lw)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()

def fill_stroke(c, fill, lw=5, col=INK):
    rgb(c, fill)
    c.fill_preserve()
    stroke(c, lw, col)

def rrect(c, x, y, w, h, r=14):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)

def text(c, s, x, y, size, font="Anton", col=INK, anchor="c", alpha=1.0):
    """y is the visual vertical centre of the text."""
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    ext = c.text_extents(s)
    fe = c.font_extents()
    w = ext.x_advance
    if anchor == "c":
        x0 = x - w / 2
    elif anchor == "l":
        x0 = x
    else:
        x0 = x - w
    rgb(c, col, alpha)
    c.move_to(x0, y + (fe[0] - fe[1]) / 2)
    c.show_text(s)
    return w

def text_w(c, s, size, font="Anton"):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    return c.text_extents(s).x_advance

class pop:
    """with pop(c, cx, cy, p): ... scales content in with an overshoot. Skips when p<=0."""
    def __init__(self, c, cx, cy, p, alpha=None):
        self.c, self.cx, self.cy, self.p = c, cx, cy, p
    def __enter__(self):
        c = self.c
        c.save()
        s = max(0.06, ease_back(self.p)) if self.p > 0 else 0.06
        c.translate(self.cx, self.cy)
        c.scale(s, s)
        c.translate(-self.cx, -self.cy)
        return self.p > 0
    def __exit__(self, *a):
        self.c.restore()

def faded(c, alpha, fn):
    if alpha <= 0:
        return
    c.push_group()
    fn()
    c.pop_group_to_source()
    c.paint_with_alpha(clamp(alpha))

# ---------------------------------------------------------------- characters
NOW = [0.0]  # global clock (seconds) for idle animation

def stick(c, x, y, s=1.0, arms=(-18, -8, 18, 8), legs=(-10, -4, 10, 4),
          face="smile", kind="jake", look=0, brief=False):
    """x, y = feet centre. Limb angles are world degrees from straight-down,
    positive pointing toward +x. arms=(L_upper, L_lower, R_upper, R_lower)."""
    lw = 5.5 * s
    # ground shadow
    c.save(); c.translate(x, y + 4 * s); c.scale(1, 0.18)
    circle(c, 0, 0, 62 * s); rgb(c, INK, 0.10); c.fill(); c.restore()
    # idle breathing: tiny vertical squash around the feet
    br = 1 + 0.012 * math.sin(NOW[0] * 2.6 + x * 0.01)
    c.save(); c.translate(x, y); c.scale(1, br); c.translate(-x, -y)
    hip = (x, y - 112 * s)
    shL, shR = (x - 16 * s, y - 188 * s), (x + 16 * s, y - 188 * s)

    def limb(p0, a1, a2, L1, L2):
        k = (p0[0] + math.sin(math.radians(a1)) * L1, p0[1] + math.cos(math.radians(a1)) * L1)
        e = (k[0] + math.sin(math.radians(a2)) * L2, k[1] + math.cos(math.radians(a2)) * L2)
        poly(c, [p0, k, e])
        stroke(c, lw)
        return e

    limb(hip, legs[0], legs[1], 58 * s, 56 * s)
    limb(hip, legs[2], legs[3], 58 * s, 56 * s)
    # torso
    if kind == "doctor":
        poly(c, [(x - 26 * s, y - 196 * s), (x + 26 * s, y - 196 * s),
                 (x + 32 * s, y - 78 * s), (x - 32 * s, y - 78 * s)], True)
        fill_stroke(c, WHITE, lw)
        poly(c, [(x, y - 196 * s), (x, y - 80 * s)])
        stroke(c, 3 * s)
        poly(c, [(x - 12 * s, y - 196 * s), (x, y - 160 * s), (x + 12 * s, y - 196 * s)])
        stroke(c, 3 * s)
    elif kind == "suit":
        poly(c, [(x - 26 * s, y - 196 * s), (x + 26 * s, y - 196 * s),
                 (x + 24 * s, y - 104 * s), (x - 24 * s, y - 104 * s)], True)
        fill_stroke(c, NAVY, lw)
        poly(c, [(x - 6 * s, y - 196 * s), (x + 6 * s, y - 196 * s), (x + 4 * s, y - 150 * s),
                 (x, y - 140 * s), (x - 4 * s, y - 150 * s)], True)
        rgb(c, RED); c.fill()
    else:
        rrect(c, x - 24 * s, y - 198 * s, 48 * s, 92 * s, 12 * s)
        fill_stroke(c, ORANGE if kind == "jake" else kind, lw)
    eL = limb(shL, arms[0], arms[1], 50 * s, 48 * s)
    eR = limb(shR, arms[2], arms[3], 50 * s, 48 * s)
    if brief:
        bx, by = eR
        rrect(c, bx - 30 * s, by, 60 * s, 44 * s, 6 * s)
        fill_stroke(c, (0.45, 0.3, 0.18), lw * 0.8)
        text(c, "$", bx, by + 23 * s, 30 * s, col=YELLOW)
    # head
    hx, hy = x, y - 240 * s
    circle(c, hx, hy, 38 * s)
    fill_stroke(c, SKIN, lw)
    if kind == "doctor":
        c.new_sub_path()
        c.arc(hx, hy, 38 * s, math.radians(200), math.radians(340))
        rgb(c, (0.72, 0.72, 0.74)); c.set_line_width(10 * s); c.stroke()
    if kind == "suit":
        c.new_sub_path()
        c.arc(hx, hy, 38 * s, math.radians(195), math.radians(345))
        rgb(c, (0.12, 0.1, 0.1)); c.set_line_width(12 * s); c.stroke()
    ex = look * 6 * s
    blink = ((NOW[0] + x * 0.003) % 3.7) < 0.12
    for dx in (-13, 13):
        if blink:
            poly(c, [(hx + dx * s + ex - 5 * s, hy - 4 * s), (hx + dx * s + ex + 5 * s, hy - 4 * s)]); stroke(c, 3 * s)
        else:
            circle(c, hx + dx * s + ex, hy - 4 * s, 4.2 * s)
            rgb(c, INK); c.fill()
    my = hy + 14 * s
    if face == "smile":
        c.new_sub_path(); c.arc(hx + ex, my - 6 * s, 13 * s, math.radians(25), math.radians(155)); stroke(c, 3.5 * s)
    elif face == "frown":
        c.new_sub_path(); c.arc(hx + ex, my + 10 * s, 12 * s, math.radians(205), math.radians(335)); stroke(c, 3.5 * s)
    elif face == "o":
        circle(c, hx + ex, my + 2 * s, 6 * s); fill_stroke(c, INK, 2 * s)
    elif face == "smirk":
        poly(c, [(hx - 10 * s + ex, my + 2 * s), (hx + 6 * s + ex, my), (hx + 14 * s + ex, my - 6 * s)]); stroke(c, 3.5 * s)
    else:
        poly(c, [(hx - 10 * s + ex, my + 2 * s), (hx + 10 * s + ex, my + 2 * s)]); stroke(c, 3.5 * s)
    c.restore()
    return eL, eR

def walk_legs(phase, amp=24):
    a = amp * math.sin(phase)
    return (a, a * 0.6, -a, -a * 0.6)

def walk_arms(phase, amp=18):
    a = amp * math.sin(phase)
    return (-a - 8, -a - 2, a + 8, a + 2)

# ---------------------------------------------------------------- props
def storefront(c, x, yb, w=640, h=420, sign="MILLER FAMILY DENTAL", signcol=BLUE, glow=0.0):
    x0, y0 = x - w / 2, yb - h
    c.rectangle(x0, y0 + 50, w, h - 50)
    fill_stroke(c, WALL, 5)
    if glow > 0:
        rrect(c, x0 - 24, y0 - 14, w + 48, 92, 16)
        rgb(c, YELLOW, 0.55 * glow); c.fill()
    rrect(c, x0 - 10, y0, w + 20, 66, 6)
    fill_stroke(c, signcol, 5)
    text(c, sign, x, y0 + 34, 40, col=WHITE)
    wx, wy, ww, wh = x0 + 40, y0 + 110, w * 0.55, h - 170
    c.rectangle(wx, wy, ww, wh)
    fill_stroke(c, WINDOW, 5)
    poly(c, [(wx + 30, wy + 40), (wx + 90, wy + 10)]); stroke(c, 3, WHITE)
    tooth(c, wx + ww / 2, wy + wh / 2 + 10, 0.9, face=None)
    dx = x0 + w * 0.68
    dw = w * 0.22
    c.rectangle(dx, y0 + 110, dw, h - 110)
    fill_stroke(c, WINDOW, 5)
    rrect(c, dx + 12, y0 + 128, dw - 24, 32, 4)
    fill_stroke(c, WHITE, 3)
    text(c, "OPEN", dx + dw / 2, y0 + 144, 22, col=GREEN)
    circle(c, dx + dw - 14, yb - (h - 110) / 2, 5); rgb(c, INK); c.fill()
    return (dx + dw / 2, yb)

def tooth(c, x, y, s=1.0, face="smile", fill=WHITE):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(-40, -30)
    c.curve_to(-48, -62, -8, -64, 0, -48)
    c.curve_to(8, -64, 48, -62, 40, -30)
    c.curve_to(36, 0, 30, 20, 26, 52)
    c.curve_to(22, 70, 8, 66, 6, 46)
    c.curve_to(4, 30, -4, 30, -6, 46)
    c.curve_to(-8, 66, -22, 70, -26, 52)
    c.curve_to(-30, 20, -36, 0, -40, -30)
    c.close_path()
    rgb(c, fill); c.fill_preserve()
    c.set_line_width(5 / s * s)
    stroke(c, 5)
    if face:
        for dx in (-12, 12):
            circle(c, dx, -24, 4); rgb(c, INK); c.fill()
        if face == "smile":
            c.new_sub_path(); c.arc(0, -16, 11, math.radians(25), math.radians(155)); stroke(c, 3.5)
        else:
            c.new_sub_path(); c.arc(0, -2, 10, math.radians(205), math.radians(335)); stroke(c, 3.5)
    c.restore()

def tag(c, x, y, label, col=YELLOW, size=46, tcol=INK):
    w = text_w(c, label, size) + 60
    h = size * 1.35
    x0, y0 = x - w / 2, y - h / 2
    poly(c, [(x0, y0), (x0 + w - 24, y0), (x0 + w, y), (x0 + w - 24, y0 + h), (x0, y0 + h)], True)
    fill_stroke(c, col, 4)
    circle(c, x0 + w - 26, y, 5); rgb(c, WHITE); c.fill()
    text(c, label, x - 10, y, size, col=tcol)

def stamp(c, x, y, label, col=RED, size=70, angle=-10, p=1.0):
    if p <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(angle))
    s = lerp(2.2, 1.0, ease_out(p))
    c.scale(s, s)
    w = text_w(c, label, size) + 40
    h = size * 1.4
    rrect(c, -w / 2, -h / 2, w, h, 10)
    rgb(c, col, clamp(p * 1.5)); c.set_line_width(7); c.stroke()
    text(c, label, 0, 0, size, col=col, alpha=clamp(p * 1.5))
    c.restore()

def bubble(c, x, y, label, size=40, p=1.0):
    if p <= 0:
        return
    with pop(c, x, y, p):
        w = text_w(c, label, size, "Patrick Hand") + 50
        h = size * 1.6
        rrect(c, x - w / 2, y - h / 2, w, h, 20)
        fill_stroke(c, WHITE, 4)
        circle(c, x - w / 2 + 30, y + h / 2 + 16, 9); fill_stroke(c, WHITE, 3)
        circle(c, x - w / 2 + 16, y + h / 2 + 36, 5); fill_stroke(c, WHITE, 3)
        text(c, label, x, y, size, "Patrick Hand")

def counter(c, value, p=1.0, slam=0.0, label="JAKE'S BILL", col=RED):
    if p <= 0:
        return
    x, y, w, h = 1480, 40, 400, 170
    with pop(c, x + w / 2, y + h / 2, p):
        c.save()
        k = 1 + 0.18 * math.sin(math.pi * clamp(slam)) if 0 < slam < 1 else 1
        c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-x - w / 2, -y - h / 2)
        rrect(c, x, y, w, h, 18)
        fill_stroke(c, WHITE, 5, col)
        text(c, label, x + w / 2, y + 36, 30, col=GREYT)
        text(c, "${:,.0f}".format(value), x + w / 2, y + 108, 84, col=col)
        c.restore()

def calendar(c, x, y, s, top, big, flip=0.0):
    w, h = 240 * s, 230 * s
    rrect(c, x - w / 2, y - h / 2, w, h, 14 * s)
    fill_stroke(c, WHITE, 5)
    c.rectangle(x - w / 2, y - h / 2, w, 60 * s)
    rgb(c, RED); c.fill()
    rrect(c, x - w / 2, y - h / 2, w, h, 14 * s)
    stroke(c, 5)
    text(c, top, x, y - h / 2 + 31 * s, 32 * s, col=WHITE)
    text(c, big, x, y + 35 * s, 90 * s)
    if flip > 0:  # page flying off
        c.save()
        c.translate(x, y - h / 2 + 60 * s)
        c.rotate(-flip * 0.9)
        rgb(c, WHITE, 1 - flip)
        c.rectangle(-w / 2, 0, w, h - 60 * s)
        c.fill()
        c.restore()

US = [(-124.7, 48.4), (-123.8, 46.2), (-124.2, 42.0), (-124.2, 40.4), (-122.4, 37.8), (-120.6, 34.6),
      (-117.1, 32.5), (-114.7, 32.7), (-111.0, 31.3), (-108.2, 31.3), (-106.5, 31.8), (-104.5, 29.6),
      (-103.0, 29.0), (-101.4, 29.8), (-99.5, 27.5), (-97.4, 25.9), (-97.4, 27.8), (-94.7, 29.4),
      (-91.0, 29.3), (-89.4, 29.0), (-89.6, 30.2), (-86.5, 30.4), (-84.0, 30.0), (-82.7, 27.5),
      (-81.0, 25.1), (-80.0, 26.7), (-81.3, 30.5), (-79.0, 33.5), (-75.5, 35.2), (-76.0, 37.0),
      (-75.2, 38.8), (-74.0, 40.6), (-71.0, 41.5), (-70.0, 41.8), (-70.6, 43.0), (-67.0, 44.8),
      (-67.8, 47.1), (-69.2, 47.4), (-71.5, 45.0), (-75.0, 45.0), (-76.5, 43.6), (-79.2, 43.4),
      (-79.0, 42.8), (-83.0, 42.0), (-82.5, 45.3), (-84.5, 46.5), (-88.0, 48.0), (-89.6, 48.0),
      (-95.2, 49.0), (-123.0, 49.0)]

def _inside(pt, polyg):
    x, y = pt
    n, ins = len(polyg), False
    for i in range(n):
        x1, y1 = polyg[i]
        x2, y2 = polyg[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            ins = not ins
    return ins

def us_points(n, seed=7):
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        p = (rnd.uniform(-123, -69), rnd.uniform(27, 48))
        if _inside(p, US):
            out.append(p)
    out.sort(key=lambda p: p[0])
    return out

def us_map(c, x0, y0, k, fill=(0.93, 0.95, 0.98)):
    tr = lambda lo, la: (x0 + (lo + 125) * k, y0 + (49.5 - la) * k * 1.25)
    poly(c, [tr(*p) for p in US], True)
    fill_stroke(c, fill, 5)
    return tr

def pin(c, x, y, p, col=RED):
    if p <= 0:
        return
    dy = -120 * (1 - ease_out(p))
    a = clamp(p * 3)
    c.save(); c.translate(x, y + dy)
    c.move_to(0, 0)
    c.curve_to(-18, -22, -18, -44, 0, -44)
    c.curve_to(18, -44, 18, -22, 0, 0)
    rgb(c, col, a); c.fill_preserve(); rgb(c, INK, a); c.set_line_width(3); c.stroke()
    circle(c, 0, -30, 6); rgb(c, WHITE, a); c.fill()
    c.restore()

# ---------------------------------------------------------------- effects
def check(c, x, y, size, col=GREEN, lw=8):
    poly(c, [(x - size * 0.5, y), (x - size * 0.15, y + size * 0.35), (x + size * 0.5, y - size * 0.4)])
    stroke(c, lw, col)

def burst(c, x, y, r0, r1, p, col=YELLOW, n=16, lw=10, spin=0.0):
    """Radiating emphasis lines (comic 'impact')."""
    if p <= 0 or p >= 1:
        return
    e = ease_out(p)
    a = 1 - p
    for i in range(n):
        ang = 2 * math.pi * i / n + spin
        ra = lerp(r0, r1, e)
        rb = ra + (r1 - r0) * 0.35 * (1 - e)
        poly(c, [(x + math.cos(ang) * ra, y + math.sin(ang) * ra), (x + math.cos(ang) * rb, y + math.sin(ang) * rb)])
        rgb(c, col, a); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def rays(c, x, y, p, col=YELLOW, n=18, r=1400, spin=0.0):
    """Rotating sunburst behind a hero object."""
    if p <= 0:
        return
    for i in range(n):
        a0 = 2 * math.pi * i / n + spin
        c.move_to(x, y)
        c.line_to(x + math.cos(a0) * r, y + math.sin(a0) * r)
        c.line_to(x + math.cos(a0 + math.pi / n) * r, y + math.sin(a0 + math.pi / n) * r)
        c.close_path()
        rgb(c, col, 0.16 * clamp(p)); c.fill()

def spotlight(c, x, y, r, p):
    """Darken everything except a soft circle (dramatic reveal)."""
    if p <= 0:
        return
    g = cairo.RadialGradient(x, y, r * 0.75, x, y, r * 1.25)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.04, 0.04, 0.08, 0.78 * clamp(p))
    c.set_source(g)
    c.rectangle(-200, -200, W + 400, H + 400)
    c.fill()

def lock(c, x, y, s=1.0, col=YELLOW):
    c.new_sub_path()
    c.arc(x, y - 20 * s, 24 * s, math.pi, 0)
    stroke(c, 9 * s, INK)
    rrect(c, x - 36 * s, y - 22 * s, 72 * s, 60 * s, 8 * s)
    fill_stroke(c, col, 5 * s)
    circle(c, x, y + 4 * s, 7 * s); rgb(c, INK); c.fill()

_TEX = None
def paper():
    """Off-white paper texture + soft vignette, built once."""
    global _TEX
    if _TEX is not None:
        return _TEX
    rng = np.random.default_rng(3)
    n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = np.kron(n, np.ones((4, 4), np.float32))[:H, :W]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W / 1.6)) ** 2 + ((yy - H / 2) / (H / 1.4)) ** 2
    shade = 1 - 0.10 * np.clip(v, 0, 1) + 0.006 * n
    base = np.array(BG, np.float32)
    img = np.clip(base[None, None, :] * shade[..., None], 0, 1)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0] = (img[..., 2] * 255).astype(np.uint8)
    arr[..., 1] = (img[..., 1] * 255).astype(np.uint8)
    arr[..., 2] = (img[..., 0] * 255).astype(np.uint8)
    arr[..., 3] = 255
    _TEX = cairo.ImageSurface.create_for_data(memoryview(arr).cast("B"), cairo.FORMAT_ARGB32, W, H, W * 4)
    paper.keep = arr
    return _TEX

# ---------------------------------------------------------------- captions / timing
TOK = re.compile(r"(\[[^\]]+\]\S*|\{[^}]+\}\S*|\S+)")

def parse(markup):
    words = []
    for tkn in TOK.findall(markup):
        col = INK
        if tkn.startswith("["):
            col, tkn = BLUE, tkn[1:].replace("]", "", 1)
        elif tkn.startswith("{"):
            col, tkn = RED, tkn[1:].replace("}", "", 1)
        if col is INK:
            for w in tkn.split():
                words.append({"w": w, "col": col})
        else:
            words.append({"w": tkn, "col": col})
    return words

class Ev:
    def __init__(self, words):
        self.words = words
    def at(self, kw, after=0.0, default=0.0):
        k = kw.lower()
        for w in self.words:
            if k in w["w"].lower() and w["t0"] >= after - 1e-6:
                return w["t0"]
        return default

def time_words(words, dur, lead=0.08, trail=0.12):
    weights = []
    for w in words:
        wt = len(w["w"]) + 2.5
        if w["w"][-1] in ".?!":
            wt += 7
        elif w["w"][-1] in ",;:":
            wt += 3.5
        weights.append(wt)
    tot = sum(weights)
    span = max(0.1, dur - lead - trail)
    t = lead
    for w, wt in zip(words, weights):
        w["t0"] = t
        t += span * wt / tot
        w["t1"] = t

def chunks(words, maxw=5):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w["w"][-1] in ".?!,;:":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

def draw_caption(c, words, t, y=1000, size=66):
    if not words:
        return
    cur = None
    for ch in chunks(words):
        if t >= ch[0]["t0"] - 0.02:
            cur = ch
    if cur is None or t > cur[-1]["t1"] + 0.6:
        return
    sp = text_w(c, " ", size, "Patrick Hand")
    ws = [text_w(c, w["w"], size, "Patrick Hand") for w in cur]
    total = sum(ws) + sp * (len(ws) - 1)
    x = W / 2 - total / 2
    shown = [ww for w, ww in zip(cur, ws) if t >= w["t0"] - 0.02]
    sw = sum(shown) + sp * max(0, len(shown) - 1)
    if shown:
        rrect(c, x - 34, y - size * 0.72, sw + 68, size * 1.44, size * 0.72)
        rgb(c, BG, 0.92); c.fill()
    for w, ww in zip(cur, ws):
        if t >= w["t0"] - 0.02:
            p = prog(t, w["t0"] - 0.02, 0.14)
            c.save()
            c.translate(x + ww / 2, y); k = lerp(0.7, 1.0, ease_back(p)); c.scale(k, k); c.translate(-x - ww / 2, -y)
            if w["col"] != INK:
                rrect(c, x - 12, y - size * 0.55, ww + 24, size * 1.1, 14)
                rgb(c, w["col"]); c.fill()
                text(c, w["w"], x, y, size, "Patrick Hand", col=WHITE, anchor="l")
            else:
                # white halo keeps captions readable over any art
                c.select_font_face("Patrick Hand"); c.set_font_size(size)
                fe = c.font_extents()
                c.move_to(x, y + (fe[0] - fe[1]) / 2); c.text_path(w["w"])
                rgb(c, BG); c.set_line_width(10); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
                text(c, w["w"], x, y, size, "Patrick Hand", col=INK, anchor="l")
            c.restore()
        x += ww + sp

# ---------------------------------------------------------------- audio
def tts(text_, path, model, length_scale=1.0):
    subprocess.run(["python3", "-m", "piper", "-m", model, "-f", path,
                    "--length-scale", str(length_scale), "--sentence-silence", "0.22"],
                   input=text_.encode(), check=True, capture_output=True)
    rs = path.replace(".wav", "_44k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af",
                    "aresample=44100:resampler=soxr,highpass=f=70,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-2",
                    "-ar", "44100", "-ac", "1", rs], check=True)
    with wave.open(rs) as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a, wf.getframerate()

def sfx(kind):
    t = lambda d: np.arange(int(SR * d)) / SR
    if kind == "pop":
        x = t(0.09); f = 900 * np.exp(-x * 25) + 250
        return 0.22 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 40)
    if kind == "whoosh":
        x = t(0.4); n = np.random.default_rng(1).standard_normal(len(x))
        n = np.convolve(n, np.ones(30) / 30, mode="same")
        return 0.35 * n * np.sin(np.pi * x / 0.4) ** 2
    if kind == "ding":
        x = t(0.8)
        return 0.13 * (np.sin(2 * np.pi * 1319 * x) + 0.6 * np.sin(2 * np.pi * 1760 * x)) * np.exp(-x * 6)
    if kind == "thud":
        x = t(0.3)
        return 0.5 * np.sin(2 * np.pi * 70 * x) * np.exp(-x * 14)
    if kind == "swish":
        x = t(0.22); n = np.random.default_rng(2).standard_normal(len(x))
        n = np.diff(n, prepend=0)
        return 0.10 * n * np.sin(np.pi * x / 0.22) ** 3
    if kind == "boom":
        x = t(1.2)
        return 0.6 * np.sin(2 * np.pi * (55 - 15 * x) * x) * np.exp(-x * 3.5)
    if kind == "riser":
        x = t(1.2); f = 200 + 900 * (x / 1.2) ** 2
        n = np.random.default_rng(4).standard_normal(len(x)) * 0.3
        return 0.10 * (np.sin(2 * np.pi * np.cumsum(f) / SR) + n) * (x / 1.2) ** 2
    if kind == "scratch":
        x = t(0.35); f = 600 * np.sin(2 * np.pi * 9 * x) + 700
        n = np.random.default_rng(5).standard_normal(len(x))
        return 0.18 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + 0.4 * n) * np.exp(-x * 6)
    if kind == "tick":
        x = t(0.03)
        return 0.15 * np.sin(2 * np.pi * 2200 * x) * np.exp(-x * 120)
    raise ValueError(kind)

def music_bed(dur, bpm=96, vol=0.045):
    """Soft, neutral ukulele-ish pluck loop so the sample isn't dry. Replace in final."""
    n = int(SR * dur)
    out = np.zeros(n, np.float32)
    beat = 60 / bpm
    prog_ = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    i = 0
    tt = 0.0
    while tt < dur:
        chord = prog_[(i // 8) % 4]
        f = chord[i % 3] * (2 if i % 4 == 3 else 1)
        L = int(SR * 0.6)
        x = np.arange(L) / SR
        note = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7)
        s = int(tt * SR)
        e = min(n, s + L)
        out[s:e] += note[: e - s]
        tt += beat / 2
        i += 1
    fade = np.minimum(1, np.minimum(np.arange(n) / (SR * 1.0), (n - np.arange(n)) / (SR * 1.5)))
    return vol * out * fade

# ---------------------------------------------------------------- build
def build(beats, out, work, model, tail=1.2, preview_every=None, music=True, length_scale=0.97, scale=1, crf=20):
    os.makedirs(work, exist_ok=True)
    timeline, voice = [], []
    t = 0.0
    for i, b in enumerate(beats):
        words = parse(b["text"])
        clean = " ".join(w["w"] for w in words)
        a, sr = tts(clean, f"{work}/b{i:02d}.wav", model, length_scale)
        assert sr == SR, sr
        sp = len(a) / SR
        d = sp + b.get("pause", 0.3)
        time_words(words, sp)
        timeline.append({"t": t, "d": d, "words": words, "ev": Ev(words), "beat": b})
        voice.append((t, a))
        t += d
    total = t + tail
    n = int(total * SR)
    mix = np.zeros(n + SR, np.float32)
    for t0, a in voice:
        s = int(t0 * SR); mix[s:s + len(a)] += a
    for i, tl in enumerate(timeline):
        ev_ = tl["ev"]
        tl["shake"] = []
        sl = list(tl["beat"].get("sfx", []))
        if i > 0 and not tl["beat"].get("cut"):
            sl.append((0.0, "swish"))
        for when, kind in sl:
            tt = ev_.at(when) if isinstance(when, str) else when
            if kind in ("thud", "boom"):
                tl["shake"].append(tt)
            x = sfx(kind); s = int((tl["t"] + tt) * SR); mix[s:s + len(x)] += x
        tl["cam"] = [((ev_.at(k) if isinstance(k, str) else k), z, cx, cy)
                     for k, z, cx, cy in tl["beat"].get("cam", [])]
    if music:
        mix[:n] += music_bed(total)
    mix = np.clip(mix[:n], -1, 1)
    with wave.open(f"{work}/mix.wav", "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())

    nf = int(total * FPS)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * scale, H * scale)
    c = cairo.Context(surf)
    c.scale(scale, scale)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W * scale}x{H * scale}", "-r", str(FPS), "-i", "-", "-i", f"{work}/mix.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                           "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-shortest", out], stdin=subprocess.PIPE)
    for f in range(nf):
        gt = f / FPS
        tl = timeline[-1]
        for x in timeline:
            if x["t"] <= gt < x["t"] + x["d"]:
                tl = x
                break
        lt = gt - tl["t"]
        NOW[0] = gt
        c.set_source_surface(paper(), 0, 0); c.paint()
        c.save()
        # camera: slow drift + keyword punch-ins
        z, cx, cy = 1 + 0.03 * clamp(lt / tl["d"]), W / 2, 470
        for (k0, kz, kx, ky) in tl["cam"]:
            if lt >= k0:
                e = ease_io(prog(lt, k0, 0.3))
                z, cx, cy = lerp(z, kz, e), lerp(cx, kx, e), lerp(cy, ky, e)
        ox = oy = 0.0
        for st in tl["shake"]:
            if lt >= st:
                a = 16 * math.exp(-(lt - st) * 11)
                ox += a * math.sin(lt * 97); oy += a * math.cos(lt * 83)
        if not tl["beat"].get("cut") and tl is not timeline[0]:
            ox += 260 * (1 - ease_out(prog(lt, 0, 0.24)))
        c.translate(W / 2 + ox, 470 + oy); c.scale(z, z); c.translate(-cx, -cy)
        tl["beat"]["scene"](c, lt, tl["d"], tl["ev"])
        c.restore()
        if tl["beat"].get("hud"):
            c.save(); c.translate(ox * 0.3, oy * 0.3)
            tl["beat"]["hud"](c, lt, tl["d"], tl["ev"])
            c.restore()
        if tl["beat"].get("overlay"):
            tl["beat"]["overlay"](c, lt, tl["d"], tl["ev"])
        draw_caption(c, tl["words"], lt)
        ff.stdin.write(bytes(surf.get_data()))
        if preview_every and f % preview_every == 0:
            surf.write_to_png(f"{work}/prev_{f:05d}.png")
    ff.stdin.close()
    ff.wait()
    return total
