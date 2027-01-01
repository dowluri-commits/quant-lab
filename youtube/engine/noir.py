"""NOIR theme — dark, cinematic 'investigative case file' look.

Black/gold luxury palette, neon, volumetric light, film grain, depth skyline,
chromatic-aberration hits, dark ambient score. Reuses timing/TTS from lib.
"""
import math, os, random, subprocess, wave
import cairo
import numpy as np
import lib
from lib import (clamp, ease_out, ease_io, ease_back, prog, lerp, rgb, poly, rrect, circle,
                 pop, faded, parse, Ev, time_words, chunks, us_points, US, walk_legs, walk_arms,
                 NOW, W, H, FPS, SR)

# ---------------------------------------------------------------- palette
VOID = (0.030, 0.034, 0.048)
NIGHT = (0.065, 0.075, 0.105)
SMOKE = (0.12, 0.13, 0.17)
CREAM = (0.94, 0.91, 0.85)
GOLD = (0.85, 0.68, 0.36)
GOLD_L = (1.0, 0.86, 0.55)
AMBER = (0.97, 0.58, 0.20)
NEON = (0.35, 0.92, 1.0)
CRIMSON = (0.93, 0.17, 0.22)
STEEL = (0.55, 0.60, 0.70)
PAPER = (0.93, 0.90, 0.83)
SKIN = (0.95, 0.86, 0.74)
DARKINK = (0.08, 0.08, 0.1)
LEATHER = (0.20, 0.12, 0.08)

STYLE = {"vignette": 0.75, "arrive": 0.22, "leave": 0.10, "leak": True, "dip": 0.55, "auto_swish": True}  # per-project look overrides
S_OUT = [1]  # output supersample factor (set by build)

# ---------------------------------------------------------------- text
def _face(c, font, size, bold=False, italic=False):
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def tw(c, s, size, font="Montserrat", bold=False, track=0, italic=False):
    _face(c, font, size, bold, italic)
    if not track:
        return c.text_extents(s).x_advance
    return sum(c.text_extents(ch).x_advance for ch in s) + track * (len(s) - 1)

def tpath(c, s, x, y, size, font="Montserrat", anchor="c", bold=False, track=0, italic=False):
    w = tw(c, s, size, font, bold, track, italic)
    x0 = x - w / 2 if anchor == "c" else (x if anchor == "l" else x - w)
    fe = c.font_extents()
    by = y + (fe[0] - fe[1]) / 2
    if not track:
        c.move_to(x0, by); c.text_path(s)
    else:
        for ch in s:
            c.move_to(x0, by); c.text_path(ch)
            x0 += c.text_extents(ch).x_advance + track
    return w

def tx(c, s, x, y, size, font="Montserrat", col=CREAM, anchor="c", alpha=1.0, bold=False, track=0,
       italic=False, shadow=0.0):
    if shadow:
        c.new_path(); tpath(c, s, x + 3, y + 4, size, font, anchor, bold, track, italic)
        rgb(c, (0, 0, 0), shadow * alpha); c.fill()
    c.new_path()
    w = tpath(c, s, x, y, size, font, anchor, bold, track, italic)
    rgb(c, col, alpha); c.fill()
    return w

def gtx(c, s, x, y, size, font="Bebas Neue", col=GOLD_L, anchor="c", alpha=1.0, glow=1.0, bold=False,
        track=0, italic=False):
    """Glowing text."""
    for k, a in ((14, 0.035), (8, 0.06), (4, 0.10)):
        c.new_path(); tpath(c, s, x, y, size, font, anchor, bold, track, italic)
        rgb(c, col, a * alpha * glow); c.set_line_width(size * k / 100 * 2.2)
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.new_path(); w = tpath(c, s, x, y, size, font, anchor, bold, track, italic)
    rgb(c, col, alpha); c.fill()
    return w

# ---------------------------------------------------------------- strokes
def st(c, lw=5, col=CREAM, a=1.0):
    rgb(c, col, a); c.set_line_width(lw)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def glow_path(c, path_fn, col, lw, strength=1.0):
    for k, a in ((7, 0.045), (4.2, 0.08), (2.4, 0.15)):
        path_fn(); rgb(c, col, a * strength); c.set_line_width(lw * k)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    path_fn(); st(c, lw, col)

# ---------------------------------------------------------------- cached layers
_CACHE = {}
def cached(key, w, h, draw):
    s = S_OUT[0]
    if key not in _CACHE:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * s), int(h * s))
        cc = cairo.Context(surf); cc.scale(s, s); draw(cc)
        _CACHE[key] = surf
    return _CACHE[key]

def blit(c, surf, x, y, alpha=1.0):
    s = S_OUT[0]
    c.save(); c.translate(x, y); c.scale(1 / s, 1 / s)
    c.set_source_surface(surf, 0, 0); c.paint_with_alpha(alpha); c.restore()

# ---------------------------------------------------------------- atmosphere
def bg_void(c, floor=820, horizon=0.5):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *NIGHT); g.add_color_stop_rgb(0.75, *VOID); g.add_color_stop_rgb(1, *VOID)
    c.set_source(g); c.rectangle(-300, -300, W + 600, H + 600); c.fill()
    if floor:
        g = cairo.LinearGradient(0, floor - 2, 0, floor + 260)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.05 * horizon); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.rectangle(-300, floor, W + 600, 300); c.fill()

def beam(c, x, y_floor, top_w=120, bot_w=620, col=(1, 0.95, 0.85), a=0.22, flicker=0.0):
    a *= 1 - flicker
    g = cairo.LinearGradient(0, -80, 0, y_floor)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], a * 0.25)
    c.set_source(g)
    poly(c, [(x - top_w / 2, -80), (x + top_w / 2, -80), (x + bot_w / 2, y_floor), (x - bot_w / 2, y_floor)], True)
    c.fill()
    c.save(); c.translate(x, y_floor); c.scale(1, 0.16)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, bot_w * 0.75)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a * 1.6); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g); circle(c, 0, 0, bot_w * 0.75); c.fill(); c.restore()

_DUST = [(random.Random(i).uniform(0, W), random.Random(i * 7).uniform(0, H),
          random.Random(i * 13).uniform(8, 30), random.Random(i * 3).uniform(0, 6.28),
          random.Random(i * 5).uniform(1.2, 3.4)) for i in range(90)]

def dust(c, t, a=0.5, col=(1, 0.93, 0.8), xmin=0, xmax=W):
    for x0, y0, sp, ph, r in _DUST:
        x = x0 + 40 * math.sin(t * 0.35 + ph)
        if not (xmin <= x <= xmax):
            continue
        y = (y0 - t * sp) % H
        tw_ = 0.5 + 0.5 * math.sin(t * 1.7 + ph * 3)
        circle(c, x, y, r); rgb(c, col, a * 0.35 * tw_); c.fill()

def _sky(cc, seed, w, h, base, col, win_a, minh, maxh, bw):
    rnd = random.Random(seed)
    x = -40
    while x < w + 40:
        b = rnd.uniform(bw * 0.6, bw * 1.4)
        bh = rnd.uniform(minh, maxh)
        cc.rectangle(x, base - bh, b, bh + 400); rgb(cc, col); cc.fill()
        if rnd.random() < 0.3:  # antenna / spire
            cc.rectangle(x + b / 2 - 2, base - bh - rnd.uniform(20, 70), 4, 80); rgb(cc, col); cc.fill()
        for wy in np.arange(base - bh + 14, base - 10, 22):
            for wx in np.arange(x + 8, x + b - 10, 16):
                if rnd.random() < 0.28:
                    cc.rectangle(wx, wy, 7, 10)
                    k = rnd.uniform(0.4, 1)
                    rgb(cc, (1, 0.8, 0.45), win_a * k); cc.fill()
        x += b + rnd.uniform(2, 14)

def skyline(c, t, floor=820, drift=6, near=True):
    far = cached("sky_far", W + 400, H, lambda cc: _sky(cc, 3, W + 400, H, floor - 40, (0.09, 0.1, 0.15), 0.35, 180, 520, 90))
    blit(c, far, -200 - t * drift * 0.5, 0)
    if near:
        nr = cached("sky_near", W + 400, H, lambda cc: _sky(cc, 9, W + 400, H, floor, (0.05, 0.055, 0.08), 0.55, 80, 330, 130))
        blit(c, nr, -200 - t * drift, 0)
    g = cairo.LinearGradient(0, floor - 260, 0, floor)  # haze
    g.add_color_stop_rgba(0, 0.4, 0.45, 0.6, 0); g.add_color_stop_rgba(1, 0.4, 0.45, 0.6, 0.10)
    c.set_source(g); c.rectangle(-300, floor - 260, W + 600, 260); c.fill()

def street(c, floor=820):
    c.rectangle(-300, floor, W + 600, H - floor + 300); rgb(c, (0.04, 0.045, 0.06)); c.fill()
    poly(c, [(-300, floor), (W + 300, floor)]); st(c, 2, STEEL, 0.25)
    for i in range(6):  # wet reflections
        y = floor + 30 + i * 34
        poly(c, [(-300, y), (W + 300, y)]); st(c, 1, STEEL, 0.05)

_GRAIN = []
def grain(c, f):
    if not _GRAIN:
        rng = np.random.default_rng(11)
        for _ in range(8):
            n = rng.integers(0, 255, (540, 960), dtype=np.uint8)
            arr = np.zeros((540, 960, 4), np.uint8)
            a = (np.abs(n.astype(np.int16) - 128) // 7).astype(np.uint8)  # alpha 0..18
            v = np.where(n > 128, 255, 0).astype(np.uint8)
            for k in range(3):
                arr[..., k] = (v.astype(np.uint16) * a // 255).astype(np.uint8)
            arr[..., 3] = a
            s = cairo.ImageSurface.create_for_data(memoryview(arr).cast("B"), cairo.FORMAT_ARGB32, 960, 540, 960 * 4)
            _GRAIN.append((s, arr))
    s, _ = _GRAIN[f % len(_GRAIN)]
    c.save(); c.scale(2, 2); c.set_source_surface(s, 0, 0); c.paint_with_alpha(0.55); c.restore()

def vignette(c, a=0.75):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.set_source(g); c.paint()

def flash(c, p, col=(1, 1, 1), a=0.6):
    if 0 < p < 1:
        rgb(c, col, a * (1 - p) ** 2); c.paint()

def light_leak(c, p):
    if not (0 <= p < 1):
        return
    a = 0.35 * (1 - p) ** 1.5
    g = cairo.RadialGradient(-100 + 400 * p, 200, 0, -100 + 400 * p, 200, 900)
    g.add_color_stop_rgba(0, 1, 0.6, 0.25, a); g.add_color_stop_rgba(1, 1, 0.4, 0.1, 0)
    c.set_source(g); c.paint()

# ---------------------------------------------------------------- characters
def figure(c, x, y, s=1.0, arms=(-18, -8, 18, 8), legs=(-10, -4, 10, 4), face="smile",
           kind="jake", look=0, brief=False, eyes_glow=0.0, rim=1.0):
    """Stickman for dark backgrounds: cream line-work, amber shirt, soft rim glow."""
    lw = 5.5 * s
    c.save(); c.translate(x, y + 4 * s); c.scale(1, 0.16)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 80 * s)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.55); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); circle(c, 0, 0, 80 * s); c.fill(); c.restore()
    br = 1 + 0.012 * math.sin(NOW[0] * 2.6 + x * 0.01)
    c.save(); c.translate(x, y); c.scale(1, br); c.translate(-x, -y)
    LINE = CREAM if kind != "suit" else (0.55, 0.5, 0.42)
    hip = (x, y - 112 * s)
    shL, shR = (x - 16 * s, y - 188 * s), (x + 16 * s, y - 188 * s)

    def limb(p0, a1, a2, L1, L2):
        k = (p0[0] + math.sin(math.radians(a1)) * L1, p0[1] + math.cos(math.radians(a1)) * L1)
        e = (k[0] + math.sin(math.radians(a2)) * L2, k[1] + math.cos(math.radians(a2)) * L2)
        poly(c, [p0, k, e]); st(c, lw, LINE)
        return e

    limb(hip, legs[0], legs[1], 58 * s, 56 * s)
    limb(hip, legs[2], legs[3], 58 * s, 56 * s)
    if kind == "doctor":
        poly(c, [(x - 26 * s, y - 196 * s), (x + 26 * s, y - 196 * s), (x + 32 * s, y - 78 * s), (x - 32 * s, y - 78 * s)], True)
        rgb(c, (0.96, 0.96, 0.97)); c.fill_preserve(); st(c, lw, LINE)
        poly(c, [(x, y - 196 * s), (x, y - 80 * s)]); st(c, 3 * s, (0.6, 0.6, 0.65))
    elif kind == "suit":
        poly(c, [(x - 28 * s, y - 198 * s), (x + 28 * s, y - 198 * s), (x + 25 * s, y - 100 * s), (x - 25 * s, y - 100 * s)], True)
        rgb(c, (0.02, 0.02, 0.03)); c.fill_preserve(); st(c, lw * 0.6, (0.4, 0.36, 0.3))
        poly(c, [(x - 6 * s, y - 196 * s), (x + 6 * s, y - 196 * s), (x + 4 * s, y - 150 * s), (x, y - 138 * s), (x - 4 * s, y - 150 * s)], True)
        rgb(c, GOLD); c.fill()
    else:
        rrect(c, x - 24 * s, y - 198 * s, 48 * s, 92 * s, 12 * s)
        g = cairo.LinearGradient(x - 24 * s, 0, x + 24 * s, 0)
        g.add_color_stop_rgb(0, 1.0, 0.68, 0.3); g.add_color_stop_rgb(1, 0.78, 0.38, 0.1)
        c.set_source(g); c.fill_preserve(); st(c, lw, LINE)
    eL = limb(shL, arms[0], arms[1], 50 * s, 48 * s)
    eR = limb(shR, arms[2], arms[3], 50 * s, 48 * s)
    if brief:
        bx, by = eR
        rrect(c, bx - 30 * s, by, 60 * s, 44 * s, 6 * s)
        rgb(c, (0.12, 0.08, 0.05)); c.fill_preserve(); st(c, lw * 0.6, GOLD)
        c.rectangle(bx - 8 * s, by + 18 * s, 16 * s, 8 * s); rgb(c, GOLD); c.fill()
    hx, hy = x, y - 240 * s
    if kind == "suit":
        circle(c, hx, hy, 38 * s); rgb(c, (0.02, 0.02, 0.03)); c.fill_preserve(); st(c, lw * 0.6, (0.4, 0.36, 0.3))
        c.new_sub_path(); c.arc(hx, hy, 38 * s, math.radians(195), math.radians(345)); st(c, 10 * s, (0.02, 0.02, 0.03))
        if eyes_glow > 0:
            for dx in (-13, 13):
                for r, a in ((16, 0.12), (9, 0.3), (4.5, 1.0)):
                    circle(c, hx + dx * s, hy - 2 * s, r * s); rgb(c, GOLD_L, a * eyes_glow); c.fill()
        c.restore()
        return eL, eR
    circle(c, hx, hy, 38 * s)
    g = cairo.RadialGradient(hx - 12 * s, hy - 14 * s, 4 * s, hx, hy, 40 * s)
    g.add_color_stop_rgb(0, 1, 0.94, 0.84); g.add_color_stop_rgb(1, *[v * 0.85 for v in SKIN])
    c.set_source(g); c.fill_preserve(); st(c, lw, LINE)
    if kind == "doctor":
        c.new_sub_path(); c.arc(hx, hy, 38 * s, math.radians(200), math.radians(340)); st(c, 10 * s, (0.75, 0.75, 0.78))
    ex = look * 6 * s
    blink = ((NOW[0] + x * 0.003) % 3.7) < 0.12
    for dx in (-13, 13):
        if blink:
            poly(c, [(hx + dx * s + ex - 5 * s, hy - 4 * s), (hx + dx * s + ex + 5 * s, hy - 4 * s)]); st(c, 3 * s, DARKINK)
        else:
            circle(c, hx + dx * s + ex, hy - 4 * s, 4.2 * s); rgb(c, DARKINK); c.fill()
    my = hy + 14 * s
    if face == "smile":
        c.new_sub_path(); c.arc(hx + ex, my - 6 * s, 13 * s, math.radians(25), math.radians(155)); st(c, 3.5 * s, DARKINK)
    elif face == "frown":
        c.new_sub_path(); c.arc(hx + ex, my + 10 * s, 12 * s, math.radians(205), math.radians(335)); st(c, 3.5 * s, DARKINK)
    elif face == "o":
        circle(c, hx + ex, my + 2 * s, 6 * s); rgb(c, DARKINK); c.fill()
    else:
        poly(c, [(hx - 10 * s + ex, my + 2 * s), (hx + 10 * s + ex, my + 2 * s)]); st(c, 3.5 * s, DARKINK)
    c.restore()
    return eL, eR

# ---------------------------------------------------------------- props
def neon_sign(c, x, y, label, size=46, col=NEON, on=1.0, t=0.0):
    w = tw(c, label, size, "Bebas Neue", track=4) + 70
    rrect(c, x - w / 2, y - size * 0.85, w, size * 1.7, 10)
    rgb(c, (0.03, 0.04, 0.06)); c.fill_preserve(); st(c, 3, (0.25, 0.28, 0.34))
    fl = on * (0.85 + 0.15 * math.sin(t * 37) * math.sin(t * 13))
    if fl > 0.05:
        g = cairo.RadialGradient(x, y, 10, x, y, w * 0.8)
        g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.18 * fl); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        c.set_source(g); circle(c, x, y, w * 0.8); c.fill()
        gtx(c, label, x, y, size, "Bebas Neue", col=col, alpha=fl, glow=1.3, track=4)
    else:
        tx(c, label, x, y, size, "Bebas Neue", col=(0.2, 0.22, 0.26), track=4)

def shop(c, x, yb, w=820, h=540, sign="MILLER FAMILY DENTAL", lit=1.0, neon_on=1.0, t=0.0, red_back=0.0):
    x0, y0 = x - w / 2, yb - h
    if red_back > 0:
        g = cairo.RadialGradient(x, y0 + 40, 20, x, y0 + 40, w)
        g.add_color_stop_rgba(0, 0.95, 0.12, 0.15, 0.55 * red_back); g.add_color_stop_rgba(1, 0.6, 0.05, 0.08, 0)
        c.set_source(g); circle(c, x, y0 + 40, w); c.fill()
    c.rectangle(x0, y0 + 60, w, h - 60)
    g = cairo.LinearGradient(0, y0, 0, yb)
    g.add_color_stop_rgb(0, 0.12, 0.13, 0.17); g.add_color_stop_rgb(1, 0.07, 0.075, 0.1)
    c.set_source(g); c.fill_preserve(); st(c, 3, (0.28, 0.3, 0.36))
    neon_sign(c, x, y0 + 34, sign, 44, on=neon_on, t=t)
    wx, wy, ww, wh = x0 + 40, y0 + 120, w * 0.56, h - 190
    c.rectangle(wx, wy, ww, wh)
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgb(0, lerp(0.06, 1.0, lit) * 0.95, lerp(0.07, 0.82, lit) * 0.95, lerp(0.09, 0.55, lit) * 0.95)
    g.add_color_stop_rgb(1, lerp(0.05, 0.9, lit) * 0.8, lerp(0.06, 0.6, lit) * 0.8, lerp(0.08, 0.35, lit) * 0.8)
    c.set_source(g); c.fill_preserve(); st(c, 4, (0.3, 0.32, 0.38))
    if lit > 0:  # light spill on the street
        g = cairo.LinearGradient(0, yb, 0, yb + 220)
        g.add_color_stop_rgba(0, 1, 0.78, 0.45, 0.22 * lit); g.add_color_stop_rgba(1, 1, 0.7, 0.4, 0)
        c.set_source(g)
        poly(c, [(wx, yb), (wx + ww, yb), (wx + ww + 140, yb + 220), (wx - 140, yb + 220)], True); c.fill()
    # dental chair silhouette inside
    c.save(); c.translate(wx + ww * 0.5, wy + wh - 30)
    poly(c, [(-90, 0), (-40, -10), (40, -10), (70, -70), (90, -64), (60, 6), (-90, 10)], True)
    rgb(c, (0.15, 0.1, 0.08), 0.75 * lit + 0.1); c.fill(); c.restore()
    dx, dw = x0 + w * 0.68, w * 0.22
    c.rectangle(dx, y0 + 120, dw, h - 120)
    rgb(c, (0.05, 0.06, 0.08)); c.fill_preserve(); st(c, 4, (0.3, 0.32, 0.38))
    circle(c, dx + dw - 16, yb - (h - 120) / 2, 5); rgb(c, GOLD); c.fill()
    return (dx + dw / 2, yb)

def hud_counter(c, value, p=1.0, slam=0.0, label="JAKE'S BILL"):
    if p <= 0:
        return
    x, y, w, h = 1450, 44, 420, 160
    with pop(c, x + w / 2, y + h / 2, p):
        rrect(c, x, y, w, h, 14)
        rgb(c, (0.03, 0.035, 0.05), 0.82); c.fill_preserve(); st(c, 2, GOLD, 0.9)
        for cx_, cy_ in ((x + 10, y + 10), (x + w - 10, y + 10), (x + 10, y + h - 10), (x + w - 10, y + h - 10)):
            circle(c, cx_, cy_, 3); rgb(c, GOLD); c.fill()
        tx(c, label, x + w / 2, y + 34, 22, "Montserrat", col=GOLD, bold=True, track=6)
        g = 1.0 + 2.5 * (1 - clamp(slam)) * (slam > 0)
        gtx(c, "${:,.0f}".format(value), x + w / 2, y + 102, 92, "Bebas Neue", col=CRIMSON, glow=g, track=2)

def evidence_tag(c, x, y, lines, p=1.0, angle=-4):
    if p <= 0:
        return
    with pop(c, x, y, p):
        c.save(); c.translate(x, y); c.rotate(math.radians(angle))
        w, h = 380, 60 + 50 * len(lines)
        c.save(); c.translate(8, 10); rrect(c, -w / 2, -h / 2, w, h, 6); rgb(c, (0, 0, 0), 0.45); c.fill(); c.restore()
        poly(c, [(-w / 2 + 40, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2 + 40)], True)
        rgb(c, PAPER); c.fill()
        circle(c, -w / 2 + 30, -h / 2 + 30, 9); rgb(c, VOID); c.fill()
        for i, ln in enumerate(lines):
            tx(c, ln, -w / 2 + 60, -h / 2 + 62 + i * 50, 34 if i == 0 else 28, "Special Elite", col=DARKINK, anchor="l")
        c.restore()

def typed(s, p):
    n = int(len(s) * clamp(p))
    return s[:n]

def marker_ellipse(c, x, y, rx, ry, p, col=CRIMSON, lw=6):
    if p <= 0:
        return
    c.save(); c.translate(x, y); c.scale(rx, ry)
    c.new_sub_path(); c.arc(0, 0, 1, math.radians(-200), math.radians(-200 + 380 * ease_out(p)))
    c.restore(); st(c, lw, col, 0.9)

def stamp(c, x, y, label, col=CRIMSON, size=80, angle=-10, p=1.0, font="Bebas Neue"):
    if p <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(math.radians(angle))
    s = lerp(2.4, 1.0, ease_out(p)); c.scale(s, s)
    w = tw(c, label, size, font, track=6) + 50; h = size * 1.3
    a = clamp(p * 1.6)
    rrect(c, -w / 2, -h / 2, w, h, 8); rgb(c, col, a); c.set_line_width(6); c.stroke()
    rrect(c, -w / 2 + 9, -h / 2 + 9, w - 18, h - 18, 5); rgb(c, col, a * 0.6); c.set_line_width(2); c.stroke()
    tx(c, label, 0, 2, size, font, col=col, alpha=a, track=6)
    c.restore()

def padlock(c, x, y, s=1.0, col=GOLD):
    c.new_sub_path(); c.arc(x, y - 20 * s, 22 * s, math.pi, 0); st(c, 8 * s, col)
    rrect(c, x - 34 * s, y - 22 * s, 68 * s, 56 * s, 8 * s)
    g = cairo.LinearGradient(0, y - 22 * s, 0, y + 34 * s)
    g.add_color_stop_rgb(0, *GOLD_L); g.add_color_stop_rgb(1, 0.6, 0.45, 0.2)
    c.set_source(g); c.fill()
    circle(c, x, y + 2 * s, 6 * s); rgb(c, VOID); c.fill()
    c.rectangle(x - 2.5 * s, y + 4 * s, 5 * s, 14 * s); c.fill()

def xray_tooth(c, x, y, s, t, a=1.0):
    def path():
        c.save(); c.translate(x, y); c.scale(s, s)
        c.new_path()
        c.move_to(-40, -30); c.curve_to(-48, -62, -8, -64, 0, -48); c.curve_to(8, -64, 48, -62, 40, -30)
        c.curve_to(36, 0, 30, 20, 26, 52); c.curve_to(22, 70, 8, 66, 6, 46); c.curve_to(4, 30, -4, 30, -6, 46)
        c.curve_to(-8, 66, -22, 70, -26, 52); c.curve_to(-30, 20, -36, 0, -40, -30); c.close_path()
        c.restore()
    path(); rgb(c, NEON, 0.08 * a); c.fill()
    glow_path(c, path, NEON, 3.5, strength=a)
    # scanline sweeping
    sy = y - 70 * s + ((t * 0.6) % 1) * 150 * s
    g = cairo.LinearGradient(0, sy - 20, 0, sy + 20)
    g.add_color_stop_rgba(0, *NEON, 0); g.add_color_stop_rgba(0.5, *NEON, 0.35 * a); g.add_color_stop_rgba(1, *NEON, 0)
    c.set_source(g); c.rectangle(x - 60 * s, sy - 20, 120 * s, 40); c.fill()

def polaroid(c, x, y, w, h, angle, inner, caption="", p=1.0):
    if p <= 0:
        return
    c.save(); c.translate(x, y + 40 * (1 - ease_out(p))); c.rotate(math.radians(angle))
    c.save(); c.translate(10, 14); c.rectangle(-w / 2, -h / 2, w, h); rgb(c, (0, 0, 0), 0.5); c.fill(); c.restore()
    c.rectangle(-w / 2, -h / 2, w, h); rgb(c, (0.95, 0.93, 0.88)); c.fill()
    m = 22
    iw, ih = w - 2 * m, h - m - 90
    c.save(); c.rectangle(-w / 2 + m, -h / 2 + m, iw, ih); c.clip()
    g = cairo.LinearGradient(0, -h / 2, 0, -h / 2 + ih)
    g.add_color_stop_rgb(0, 0.55, 0.42, 0.28); g.add_color_stop_rgb(1, 0.3, 0.2, 0.12)
    c.set_source(g); c.paint()
    c.translate(-w / 2 + m, -h / 2 + m); inner(c, iw, ih)
    c.restore()
    if caption:
        tx(c, caption, 0, h / 2 - 46, 44, "Special Elite", col=DARKINK)
    c.restore()

def us_network(c, x0, y0, k, t, nodes, hub, p_nodes, glow_a=1.0):
    tr = lambda lo, la: (x0 + (lo + 125) * k, y0 + (49.5 - la) * k * 1.25)
    def outline():
        c.new_path(); poly(c, [tr(*q) for q in US], True)
    outline(); rgb(c, (0.07, 0.08, 0.11)); c.fill()
    glow_path(c, outline, GOLD, 2.2, strength=0.6 * glow_a)
    hx, hy = tr(*hub)
    for (lo, la), p in zip(nodes, p_nodes):
        if p <= 0:
            continue
        x, y = tr(lo, la)
        e = ease_out(p)
        poly(c, [(hx, hy), (lerp(hx, x, e), lerp(hy, y, e))]); st(c, 1.4, GOLD, 0.35)
        if p >= 1:
            for r, a in ((14, 0.12), (7, 0.3), (3.5, 1.0)):
                circle(c, x, y, r); rgb(c, GOLD_L, a); c.fill()
    for r, a in ((40, 0.1), (20, 0.25), (8, 1.0)):
        circle(c, hx, hy, r * (1 + 0.1 * math.sin(t * 4))); rgb(c, CRIMSON, a); c.fill()
    return tr

# ---------------------------------------------------------------- captions
def caption(c, words, t, y=990, size=44):
    if not words:
        return
    cur = None
    for ch in chunks(words, 6):
        if t >= ch[0]["t0"] - 0.02:
            cur = ch
    if cur is None or t > cur[-1]["t1"] + 0.6:
        return
    sp = tw(c, " ", size, "Montserrat", bold=True)
    ws = [tw(c, w["w"], size, "Montserrat", bold=True) for w in cur]
    total = sum(ws) + sp * (len(ws) - 1)
    x = W / 2 - total / 2
    for w, ww in zip(cur, ws):
        if t >= w["t0"] - 0.02:
            p = ease_out(prog(t, w["t0"] - 0.02, 0.16))
            yy = y + 14 * (1 - p)
            col = {lib.BLUE: GOLD_L, lib.RED: CRIMSON}.get(w["col"], CREAM)
            if col != CREAM:
                gtx(c, w["w"], x, yy, size, "Montserrat", col=col, anchor="l", alpha=p, glow=0.8, bold=True)
            else:
                tx(c, w["w"], x, yy, size, "Montserrat", col=CREAM, anchor="l", alpha=p, bold=True, shadow=0.8)
        x += ww + sp

# ---------------------------------------------------------------- sound
def nsfx(kind):
    t = lambda d: np.arange(int(SR * d)) / SR
    rng = np.random.default_rng(abs(hash(kind)) % 1000)
    if kind == "braam":
        x = t(2.6); f0 = 55
        sig = sum(np.sin(2 * np.pi * f0 * h * x + h) / h for h in range(1, 14))
        sig += 0.5 * sum(np.sin(2 * np.pi * f0 * 1.498 * h * x) / h for h in range(1, 8))
        env = np.minimum(1, x / 0.06) * np.exp(-x * 1.3)
        return 0.22 * np.tanh(1.8 * sig) * env
    if kind == "hit":
        x = t(1.8)
        sub = np.sin(2 * np.pi * (48 - 18 * x) * x) * np.exp(-x * 2.8)
        n = rng.standard_normal(len(x)); n = np.convolve(n, np.ones(40) / 40, "same") * np.exp(-x * 9)
        return 0.75 * sub + 0.35 * n
    if kind == "type":
        x = t(0.05); n = rng.standard_normal(len(x))
        return 0.18 * n * np.exp(-x * 160)
    if kind == "shutter":
        x = t(0.18); n = rng.standard_normal(len(x))
        return 0.3 * n * (np.exp(-x * 80) + 0.6 * np.exp(-np.maximum(0, x - 0.07) * 80) * (x > 0.07))
    if kind == "buzz":
        x = t(0.6)
        return 0.05 * np.sign(np.sin(2 * np.pi * 120 * x)) * (rng.random(len(x)) > 0.3) * np.exp(-x * 3)
    if kind == "tick":
        x = t(0.04)
        return 0.16 * np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 110)
    if kind == "heart":
        x = t(0.5)
        k = lambda d: np.sin(2 * np.pi * 50 * (x - d)) * np.exp(-np.maximum(0, x - d) * 18) * (x >= d)
        return 0.45 * (k(0) + 0.7 * k(0.18))
    if kind == "chime":
        x = t(1.6)
        return 0.10 * sum(np.sin(2 * np.pi * f * x) * np.exp(-x * (2 + i)) for i, f in enumerate((880, 1318.5, 1760)))
    if kind == "riser":
        x = t(1.4); f = 150 + 1200 * (x / 1.4) ** 2.2
        n = rng.standard_normal(len(x)); n = np.convolve(n, np.ones(8) / 8, "same")
        return 0.09 * (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * n) * (x / 1.4) ** 2.5
    if kind == "swish":
        x = t(0.3); n = rng.standard_normal(len(x)); n = np.diff(n, prepend=0)
        return 0.09 * n * np.sin(np.pi * x / 0.3) ** 3
    if kind == "rewind":
        x = t(0.7); f = 1200 * np.exp(-x * 3) + 100
        return 0.07 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.7)
    return lib.sfx(kind)

def score(dur, tension_points=()):
    """Dark ambient bed: C-minor drone, slow pad chords, filtered air, soft pulse."""
    n = int(SR * dur)
    x = np.arange(n) / SR
    out = 0.5 * np.sin(2 * np.pi * 65.41 * x) + 0.25 * np.sin(2 * np.pi * 98.0 * x)
    out *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * x)
    chords = [(130.8, 155.6, 196.0), (103.8, 130.8, 155.6), (155.6, 196.0, 233.1), (116.5, 146.8, 174.6)]
    seg = 6.0
    for i in range(int(dur / seg) + 1):
        s0 = int(i * seg * SR); L = min(n - s0, int((seg + 2) * SR))
        if L <= 0:
            break
        xx = np.arange(L) / SR
        env = np.minimum(1, xx / 2.0) * np.minimum(1, (seg + 2 - xx) / 2.0)
        ch = chords[i % 4]
        pad = sum(np.sin(2 * np.pi * f * xx + 0.3 * np.sin(2 * np.pi * 0.3 * xx)) + 0.3 * np.sin(4 * np.pi * f * xx) for f in ch)
        out[s0:s0 + L] += 0.18 * pad * env
    rng = np.random.default_rng(0)
    air = rng.standard_normal(n); air = np.convolve(air, np.ones(200) / 200, "same")
    out += 1.2 * air
    beat = 60 / 72
    k = 0
    while k * beat < dur:
        s0 = int(k * beat * SR); L = min(n - s0, int(0.4 * SR)); xx = np.arange(L) / SR
        out[s0:s0 + L] += 0.5 * np.sin(2 * np.pi * 45 * xx) * np.exp(-xx * 14)
        k += 1
    fade = np.minimum(1, np.minimum(x / 1.5, (dur - x) / 2.0))
    return 0.05 * out / np.max(np.abs(out) + 1e-9) * 3 * fade

def voice(text_, path, model, length_scale=1.0):
    rs = path.replace(".wav", "_44k.wav")
    key = path.replace(".wav", ".txt")
    if os.path.exists(rs) and os.path.exists(key) and open(key).read() == text_ + f"|{length_scale}|{model}":
        with wave.open(rs) as wf:
            return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    subprocess.run(["python3", "-m", "piper", "-m", model, "-f", path, "--length-scale", str(length_scale),
                    "--sentence-silence", "0.28"], input=text_.encode(), check=True, capture_output=True)
    rs = path.replace(".wav", "_44k.wav")
    af = ("aresample=44100:resampler=soxr,highpass=f=60,equalizer=f=180:t=q:w=1:g=3,"
          "equalizer=f=3500:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=3.5:attack=5:release=80,"
          "aecho=0.85:0.6:45|70:0.12|0.07,loudnorm=I=-15:TP=-1.5")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", af, "-ar", "44100", "-ac", "1", rs], check=True)
    open(key, "w").write(text_ + f"|{length_scale}|{model}")
    with wave.open(rs) as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768

# ---------------------------------------------------------------- build
def build(beats, out, work, model, tail=1.6, scale=1, crf=18, length_scale=1.0, preview=None,
          frames=None, video_only=False, audio_only=False):
    S_OUT[0] = scale
    _CACHE.clear()
    os.makedirs(work, exist_ok=True)
    timeline, vo = [], []
    t = 0.0
    for i, b in enumerate(beats):
        words = parse(b["text"])
        if b.get("audio") is not None:      # recorded voiceover slice
            a = b["audio"]
        else:
            a = voice(" ".join(w["w"] for w in words), f"{work}/n{i:02d}.wav", model, length_scale)
        sp = len(a) / SR
        d = b.get("lead", 0.0) + sp + b.get("pause", 0.32)
        time_words(words, sp)
        if b.get("wt"):
            for w, (t0_, t1_) in zip(words, b["wt"]):
                w["t0"], w["t1"] = t0_, t1_
        for w in words:
            w["t0"] += b.get("lead", 0.0); w["t1"] += b.get("lead", 0.0)
        timeline.append({"t": t, "d": d, "words": words, "ev": Ev(words), "beat": b})
        vo.append((t + b.get("lead", 0.0), a))
        t += d
    total = t + tail
    n = int(total * SR)
    mix = np.zeros(n + SR * 3, np.float32)
    for t0, a in vo:
        s = int(t0 * SR); mix[s:s + len(a)] += a
    for i, tl in enumerate(timeline):
        ev_ = tl["ev"]
        tl["shake"], tl["ca"] = [], []
        sl = list(tl["beat"].get("sfx", []))
        if i > 0 and not tl["beat"].get("cut") and STYLE["auto_swish"]:
            sl.append((0.0, "swish"))
        for when, kind in sl:
            tt = ev_.at(when) if isinstance(when, str) else when
            if kind in ("hit", "braam", "thud", "boom"):
                tl["shake"].append(tt); tl["ca"].append(tt)
            x = nsfx(kind); s = int((tl["t"] + tt) * SR); mix[s:s + len(x)] += x
        tl["cam"] = [((ev_.at(k) if isinstance(k, str) else k), z, cx, cy) for k, z, cx, cy in tl["beat"].get("cam", [])]
    sc = score(total)
    # duck the score under the voice
    env = np.zeros(n);
    for t0, a in vo:
        s = int(t0 * SR); env[s:s + len(a)] = 1
    k_ = SR // 4; cs = np.concatenate([[0.0], np.cumsum(env)])
    i_ = np.arange(n); lo = np.clip(i_ - k_ // 2, 0, n); hi = np.clip(i_ + k_ // 2, 0, n)
    env = (cs[hi] - cs[lo]) / k_
    mix[:n] += sc * (1 - 0.45 * env)
    mix = np.tanh(mix[:n] * 1.1) * 0.95
    st_ = np.stack([mix, mix], 1)
    if frames is None or not os.path.exists(f"{work}/mix.wav"):
      with wave.open(f"{work}/mix.wav", "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st_ * 32767).astype(np.int16).tobytes())

    nf = int(total * FPS)
    if audio_only:
        return total, nf
    f0, f1 = frames if frames else (0, nf)
    f1 = min(f1, nf)
    Wp, Hp = W * scale, H * scale
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(surf); c.scale(scale, scale)
    buf = np.ndarray((Hp, Wp, 4), np.uint8, buffer=surf.get_data())
    vin = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{Wp}x{Hp}", "-r", str(FPS), "-i", "-"]
    venc = ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-threads", "2", "-x264-params", "rc-lookahead=12"]
    if video_only:
        cmd = vin + venc + [out]
    else:
        cmd = vin + ["-i", f"{work}/mix.wav"] + venc + ["-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-shortest", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    open_idx, clips = -1, {}
    for f in range(f0, f1):
        gt = f / FPS
        idx = len(timeline) - 1
        for j, x in enumerate(timeline):
            if x["t"] <= gt < x["t"] + x["d"]:
                idx = j; break
        tl = timeline[idx]
        lt = gt - tl["t"]
        NOW[0] = gt
        if idx != open_idx:  # stream this beat's footage
            for cl in clips.values():
                cl.close()
            clips = {}
            for name, spec in tl["beat"].get("clips", {}).items():
                from vox import Clip
                clips[name] = Clip(spec["path"], Wp, Hp, start=spec.get("start", 0) + lt * spec.get("speed", 1.0),
                                   grade=spec.get("grade", "noir"), speed=spec.get("speed", 1.0))
            tl["ev"].clips = clips
            open_idx = idx
        for cl in clips.values():
            cl.next()
        rgb(c, VOID); c.paint()
        c.save()
        z, cx, cy = 1 + 0.035 * clamp(lt / tl["d"]), W / 2, 470
        for (k0, kz, kx, ky) in tl["cam"]:
            if lt >= k0:
                e = ease_io(prog(lt, k0, 0.35))
                z, cx, cy = lerp(z, kz, e), lerp(cx, kx, e), lerp(cy, ky, e)
        ox = oy = 0.0
        for s_ in tl["shake"]:
            if lt >= s_:
                a = 18 * math.exp(-(lt - s_) * 9)
                ox += a * math.sin(lt * 97); oy += a * math.cos(lt * 83)
        if not tl["beat"].get("cut") and idx > 0:   # arrive: zoom-through from 1.22x
            z *= 1 + STYLE["arrive"] * (1 - ease_out(prog(lt, 0, 0.45)))
        if idx < len(timeline) - 1 and not timeline[idx + 1]["beat"].get("cut"):  # leave: accelerate in
            z *= 1 + STYLE["leave"] * prog(lt, tl["d"] - 0.22, 0.22) ** 2
        c.translate(W / 2 + ox, 470 + oy); c.scale(z, z); c.translate(-cx, -cy)
        tl["beat"]["scene"](c, lt, tl["d"], tl["ev"])
        c.restore()
        if tl["beat"].get("hud"):
            tl["beat"]["hud"](c, lt, tl["d"], tl["ev"])
        vignette(c, STYLE["vignette"])
        if not tl["beat"].get("cut") and idx > 0:
            if STYLE["leak"]:
                light_leak(c, prog(lt, 0, 0.5))
            fi = 1 - prog(lt, 0, 0.18)
            if fi > 0 and STYLE["dip"] > 0:
                rgb(c, (0, 0, 0), STYLE["dip"] * fi); c.paint()
        for s_ in tl["ca"]:
            flash(c, prog(lt, s_, 0.25), col=(1, 0.95, 0.9), a=0.25)
        g = cairo.LinearGradient(0, H - 230, 0, H)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7)
        c.set_source(g); c.rectangle(0, H - 230, W, 230); c.fill()
        caption(c, tl["words"], lt)
        if tl["beat"].get("overlay"):
            tl["beat"]["overlay"](c, lt, tl["d"], tl["ev"])
        grain(c, f)
        # chromatic aberration on impacts
        k = 0.0
        for s_ in tl["ca"]:
            if 0 <= lt - s_ < 0.35:
                k = max(k, 1 - (lt - s_) / 0.35)
        if k > 0.05:
            surf.flush()
            sh = max(1, int(10 * k * scale))
            buf[:, :, 2] = np.roll(buf[:, :, 2], sh, axis=1)
            buf[:, :, 0] = np.roll(buf[:, :, 0], -sh, axis=1)
            surf.mark_dirty()
        ff.stdin.write(bytes(surf.get_data()))
        if preview and f % preview == 0:
            surf.write_to_png(f"{work}/pv_{f:05d}.png")
    for cl in clips.values():
        cl.close()
    ff.stdin.close(); ff.wait()
    return total

# ---------------------------------------------------------------- 3D globe
_WORLD = []
def _world():
    if not _WORLD:
        z = np.load(os.path.join(os.path.dirname(__file__), "data", "world50.npz"))
        pts, lens, iso = z["pts"], z["lens"], z["iso"]
        i = 0
        for L, code in zip(lens, iso):
            p = np.radians(pts[i:i + L].astype(np.float64)); i += L
            _WORLD.append((p[:, 0], p[:, 1], str(code)))
    return _WORLD

def ortho(lon, lat, lon0, lat0):
    """Orthographic projection on a unit sphere (radians). Returns x, y (y down), cos(c)."""
    dl = lon - lon0
    cl = np.cos(lat)
    x = cl * np.sin(dl)
    y = np.cos(lat0) * np.sin(lat) - np.sin(lat0) * cl * np.cos(dl)
    cc = np.sin(lat0) * np.sin(lat) + np.cos(lat0) * cl * np.cos(dl)
    return x, -y, cc

_STARS = [(random.Random(i).uniform(0, W), random.Random(i * 3 + 1).uniform(0, H),
           random.Random(i * 5 + 2).uniform(0.6, 2.2), random.Random(i * 7 + 3).uniform(0, 6.28)) for i in range(260)]

def starfield(c, t, a=1.0, drift=0.0):
    for x, y, r, ph in _STARS:
        tw_ = 0.55 + 0.45 * math.sin(t * 1.3 + ph)
        circle(c, (x - drift) % W, y, r); rgb(c, (0.85, 0.88, 1.0), 0.55 * tw_ * a); c.fill()

def globe(c, cx, cy, R, lon0_deg, lat0_deg, t, hl="USA", hl_a=0.0, nodes=(), node_p=(), hub=None):
    lon0, lat0 = math.radians(lon0_deg), math.radians(lat0_deg)
    # atmosphere
    g = cairo.RadialGradient(cx, cy, R * 0.96, cx, cy, R * 1.22)
    g.add_color_stop_rgba(0, 0.45, 0.65, 1.0, 0.35); g.add_color_stop_rgba(0.35, 0.35, 0.5, 0.9, 0.12)
    g.add_color_stop_rgba(1, 0.2, 0.3, 0.6, 0)
    c.set_source(g); circle(c, cx, cy, R * 1.22); c.fill()
    # ocean
    g = cairo.RadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.05, cx, cy, R)
    g.add_color_stop_rgb(0, 0.10, 0.16, 0.28); g.add_color_stop_rgb(0.7, 0.05, 0.08, 0.15); g.add_color_stop_rgb(1, 0.02, 0.03, 0.06)
    c.set_source(g); circle(c, cx, cy, R); c.fill()
    c.save(); circle(c, cx, cy, R); c.clip()
    # graticule
    for lo in range(-180, 180, 15):
        la = np.radians(np.linspace(-90, 90, 60)); x, y, cc = ortho(np.full(60, math.radians(lo)), la, lon0, lat0)
        _vis_line(c, cx, cy, R, x, y, cc); st(c, 1, GOLD, 0.06)
    for la_ in range(-75, 90, 15):
        lo = np.radians(np.linspace(-180, 180, 120)); x, y, cc = ortho(lo, np.full(120, math.radians(la_)), lon0, lat0)
        _vis_line(c, cx, cy, R, x, y, cc); st(c, 1, GOLD, 0.06)
    # land
    lw = max(0.8, min(2.2, R / 900))
    for lo, la, code in _world():
        x, y, cc = ortho(lo, la, lon0, lat0)
        if cc.max() <= 0:
            continue
        sx, sy = cx + x * R, cy + y * R
        if sx.max() < -50 or sx.min() > W + 50 or sy.max() < -50 or sy.min() > H + 50:
            continue
        hid = cc < 0
        if hid.any():  # clamp hidden vertices onto the horizon
            n = np.hypot(x[hid], y[hid]) + 1e-9
            sx = sx.copy(); sy = sy.copy()
            sx[hid] = cx + x[hid] / n * R; sy[hid] = cy + y[hid] / n * R
        c.new_path(); c.move_to(sx[0], sy[0])
        for a_, b_ in zip(sx[1:], sy[1:]):
            c.line_to(a_, b_)
        c.close_path()
        is_hl = code == hl and hl_a > 0
        if is_hl:
            rgb(c, (0.13, 0.145, 0.18)); c.fill_preserve()
            rgb(c, (0.42, 0.32, 0.14), 0.75 * hl_a); c.fill_preserve()
            for k, a in ((6, 0.06), (3, 0.12)):
                rgb(c, GOLD_L, a * hl_a); c.set_line_width(lw * k); c.stroke_preserve()
            rgb(c, GOLD_L, 0.9 * hl_a); c.set_line_width(lw * 1.4); c.stroke()
        else:
            rgb(c, (0.13, 0.145, 0.18)); c.fill_preserve()
            rgb(c, (0.75, 0.68, 0.5), 0.28); c.set_line_width(lw); c.stroke()
    # acquisition network
    if hub is not None and len(nodes):
        hx, hy, hc = ortho(np.radians([hub[0]]), np.radians([hub[1]]), lon0, lat0)
        HX, HY = cx + hx[0] * R, cy + hy[0] * R
        lo = np.radians([p[0] for p in nodes]); la = np.radians([p[1] for p in nodes])
        x, y, cc = ortho(lo, la, lon0, lat0)
        for xi, yi, ci, p in zip(x, y, cc, node_p):
            if p <= 0 or ci <= 0:
                continue
            X, Y = cx + xi * R, cy + yi * R
            e = ease_out(p)
            poly(c, [(HX, HY), (lerp(HX, X, e), lerp(HY, Y, e))]); st(c, 1.3, GOLD, 0.3)
            if p >= 1:
                for r, a in ((13, 0.12), (6.5, 0.3), (3.2, 1.0)):
                    circle(c, X, Y, r); rgb(c, GOLD_L, a); c.fill()
        if hc[0] > 0:
            for r, a in ((40, 0.1), (20, 0.25), (8, 1.0)):
                circle(c, HX, HY, r * (1 + 0.12 * math.sin(t * 4))); rgb(c, CRIMSON, a); c.fill()
    # day/night shading
    g = cairo.LinearGradient(cx - R, cy - R, cx + R, cy + R)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.55, 0, 0, 0, 0.05); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.6)
    c.set_source(g); c.paint()
    c.restore()
    circle(c, cx, cy, R); st(c, 1.5, (0.6, 0.75, 1.0), 0.35)

def _vis_line(c, cx, cy, R, x, y, cc):
    c.new_path(); pen = False
    for xi, yi, ci in zip(x, y, cc):
        if ci > 0:
            (c.line_to if pen else c.move_to)(cx + xi * R, cy + yi * R); pen = True
        else:
            pen = False
