"""a skyline nobody else has: cakes, pencils, teapots, geese, rockets, stacked books... every building is a thing"""
import math, random
import numpy as np
from cel import *
from cel import _img
TAU = math.tau
def rgb_(c, k, a=1.): c.set_source_rgba(*(hexc(k) if isinstance(k, str) else k), a)
def hx_(t): return t if isinstance(t, str) else "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) * 255) for v in t)
def spin(prof, seg=16, c=(0, 0, 0), phase=0., twist=0., du=3.2, dv=6.4, lean=None):
    """turned shape with picture coordinates that keep every window the same size"""
    R = max(r for r, _ in prof); n = max(1, round(TAU * R * (.9 if seg > 4 else .9) / du / 2)); z0 = prof[0][1]; V, U = [], []
    for r, z in prof:
        t = (z - z0) / max(1e-6, prof[-1][1] - z0); ox, oy = lean(t) if lean else (0, 0)
        for j in range(seg + 1): a = phase + TAU * j / seg + twist * t; V.append((c[0] + ox + r * math.cos(a), c[1] + oy + r * math.sin(a), c[2] + z)); U.append((n * j / seg, (z - z0) / dv))
    m = seg + 1; F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(prof) - 1) for j in range(seg)]
    F.append(tuple((len(prof) - 1) * m + j for j in range(seg))); return np.array(V, float), F, U
class Kit:
    """night: glowing flat paint in three tones. day: lit paint."""
    def __init__(s, st, night=True, sky="#3b36b0", tag="n"): s.st, s.night, s.sky, s.tag, s.fade = st, night, sky, tag, 0.
    def tone(s, k, t): k = mix(hx_(mix(hx_(k), "#15105c", .16)), "#8fa0ff" if t > 0 else "#0b0c44", abs(t)); return hx_(mix(hx_(k), s.sky, s.fade))
    def col(s, k, t=0.):
        return flat(s.tone(k, t)) if s.night else soft(hx_(k))
    def win(s, k, style, t=0.):
        k = s.tone(k, t) if s.night else hx_(k); n = f"tw{s.tag}{k[1:]}{style}"; lit = ("#ffe27a", "#ffb52e", "#8ff0f2", "#ff9ec0") if s.night else ("#fff3d0", "#bff0ee", "#ffe08a", "#fff3d0"); dk = hx_(mix(k, "#0a0b3c" if s.night else "#5a1f48", .42)); f_ = s.fade
        def f(c, w, h):
            rgb_(c, k); c.paint(); r = random.Random(style * 31 + 7); nx, ny = 4, 6
            for a in range(nx):
                for b in range(ny):
                    q = r.random(); x, y, u = (a + .5) * w / nx, (b + .5) * h / ny, w / nx * .27; on = q < (.58 if s.night else .9); rgb_(c, mix(lit[int(q * 97) % 4], s.sky, f_ * .6) if on else dk); c.new_path()
                    if style == 0: c.arc(x, y, u * .95, 0, TAU)
                    elif style == 1: c.arc(x, y - u * .25, u * .85, math.pi, TAU); c.line_to(x + u * .85, y + u * 1.05); c.line_to(x - u * .85, y + u * 1.05); c.close_path()
                    elif style == 2: c.move_to(x, y - u * 1.35); c.line_to(x + u, y); c.line_to(x, y + u * 1.35); c.line_to(x - u, y); c.close_path()
                    elif style == 3: [(c.move_to if i == 0 else c.line_to)(x + math.cos(i * TAU / 10 - TAU / 4) * u * (1.25, .58)[i % 2], y + math.sin(i * TAU / 10 - TAU / 4) * u * (1.25, .58)[i % 2]) for i in range(10)]; c.close_path()
                    elif style == 4: c.save(); c.translate(x + (b % 2 - .5) * u * 1.2, y); c.scale(.42, 1.2); c.arc(0, 0, u, 0, TAU); c.restore()
                    else: c.arc(x, y + u * .1, u * .62, 0, TAU); c.new_sub_path(); [(c.arc(x + math.cos(i * TAU / 5 - TAU / 4) * u * .78, y + math.sin(i * TAU / 5 - TAU / 4) * u * .78, u * .36, 0, TAU), c.close_path(), c.new_sub_path()) for i in range(5)]
                    c.fill()
        return (flat if s.night else soft)("#ffffff", n, _img(n, 224, 448, f))
    def turn(s, prof, k, style=None, seg=16, c=(0, 0, 0), phase=0., twist=0., smooth=None, lean=None):
        V, F, U = spin(prof, seg, c, phase, twist, lean=lean); cen = lambda f: V[list(f)].mean(0)
        if not s.night: s.st.put((V, F[:-1]), s.win(k, style) if style is not None else s.col(k), seg > 8 if smooth is None else smooth, uv=U); s.st.put((V, F[-1:]), s.col(k), uv=U); return
        G_ = {-1: [], 0: [], 1: []}
        for i, f in enumerate(F[:-1]):
            a = phase + twist * .5 + TAU * (i % seg + .5) / seg; v = math.cos(a - 2.2 * (1 if c[1] < 0 else -1)); G_[1 if v > .5 else -1 if v < -.25 else 0].append(f)
        for t, fs in G_.items():
            if fs: tt = {-1: -.34, 0: 0., 1: .16}[t]; s.st.put((V, fs), s.win(k, style, tt) if style is not None else s.col(k, tt), uv=U)
        s.st.put((V, F[-1:]), s.col(k, .22), uv=U)
    def ball(s, r, c, k, t=0.): s.st.put(ellipsoid(r, c, 14, 9), s.col(k, t), not s.night)
    def pipe(s, P, r, k, n=8, t=0.): s.st.put(tube(P, r, n), s.col(k, t), not s.night)
def rod(r, h, n=2, top=None): return [(r, h * i / (n - 1)) for i in range(n)] + ([(top, h + .01)] if top is not None else [])
KINDS = ("books", "pencil", "cake", "twist", "rocket", "teapot", "cactus", "goose", "light", "jar", "popcorn", "mush", "scoops", "onion", "wave", "donut", "cups", "banana", "crown", "cards")
NIGHT = ("#2f5fd0", "#0f8a94", "#7a3fc4", "#b0387f", "#3a48c8", "#c2503f", "#157f6a", "#5a3ab8"); DAY = ("#14808f", "#e8583f", "#b8324f", "#f29a3a", "#2f5f9f", "#8a3f9f", "#1f9f7a", "#ffcf6a")
def tower(k, kind, x, y, zb, w, h, i=0, pal=NIGHT):
    R = w * .5; c = (x, y, zb); a, b, d = pal[i % len(pal)], pal[(i + 3) % len(pal)], pal[(i + 5) % len(pal)]; gold, cream, r = "#ffb92e", "#cfc0f6" if k.night else "#fff1da", random.Random(i * 7 + 1); T = zb + h; sty = i % 6
    if kind == "books":
        z = 0; j = 0
        while z < h - 1: t = min(h - z, r.uniform(2.6, 4.6)); q = R * r.uniform(1.15, 1.42); ph = TAU / 8 + r.uniform(-.28, .28); cc = (a, b, d, "#e8a03a")[j % 4]; k.turn([(q, 0), (q, .45)], cc, None, 4, (x, y, zb + z), ph); k.turn([(q * .93, .45), (q * .93, t - .45)], cream if j % 3 == 1 else cc, 4 if j % 3 == 1 else sty, 4, (x, y, zb + z), ph); k.turn([(q, t - .45), (q, t)], cc, None, 4, (x, y, zb + z), ph); z += t; j += 1
    elif kind == "pencil": k.turn(rod(R, h - R * 2.2), ("#e8962e", b, a)[i % 3], sty, 6, c); k.turn([(R, 0), (R * .30, R * 1.5)], "#f2cf9a", None, 6, (x, y, T - R * 2.2)); k.turn([(R * .30, 0), (.02, R * .7)], "#3a2a6a", None, 6, (x, y, T - R * .7)); k.turn([(R * 1.05, 0), (R * 1.05, .7)], cream, None, 6, (x, y, T - R * 2.2 - 1.6))
    elif kind == "cake":
        n = 3 + i % 2; hh = h / n
        for j in range(n): q = R * (1.22 - .24 * j); k.turn(rod(q, hh), (a, cream, b, d)[j % 4], sty if j % 4 != 1 else 0, 18, (x, y, zb + j * hh)); k.turn([(q * 1.04, 0), (q * 1.10, .5), (q * 1.02, 1.0)], ("#ff9ec0", gold, cream)[j % 3], None, 18, (x, y, zb + (j + 1) * hh - .8)); [k.ball((.62, .62, 1.0), (x + math.cos(u) * q * 1.04, y + math.sin(u) * q * 1.04, zb + (j + 1) * hh - 1.1), ("#ff9ec0", gold, cream)[j % 3]) for u in np.arange(10) * TAU / 10]
        for u in np.arange(5) * TAU / 5: p = (x + math.cos(u) * R * .35, y + math.sin(u) * R * .35); k.pipe([(*p, T), (*p, T + 2.0)], .20, "#8ff0f2"); k.ball((.26, .26, .50), (*p, T + 2.7), "#fff0a0", .0)
    elif kind == "twist": k.turn([(R * (1.25 - .30 * q / 22), h * q / 22) for q in range(23)], a, sty, 4 + i % 3, c, TAU / 8, (1.9, -1.9)[i % 2]); k.turn([(R * .95, 0), (.05, R * 1.4)], gold, None, 4 + i % 3, (x, y, T), TAU / 8 + 1.9 * (1, -1)[i % 2])
    elif kind == "rocket":
        k.turn([(R * .72, 0), (R, h * .25), (R * 1.02, h * .55), (R * .80, h * .80)], cream if i % 2 else a, sty, 16, c); k.turn([(R * .80, 0), (R * .52, h * .11), (.05, h * .24)], "#e8503f", None, 16, (x, y, zb + h * .80)); k.turn([(R * 1.06, 0), (R * 1.06, .8)], gold, None, 16, (x, y, zb + h * .52))
        for u in (.3, .3 + TAU / 3, .3 + 2 * TAU / 3): cx, sx = math.cos(u), math.sin(u); k.pipe([(x + cx * R * .9, y + sx * R * .9, zb + h * .42), (x + cx * R * 1.55, y + sx * R * 1.55, zb + h * .28), (x + cx * R * 1.6, y + sx * R * 1.6, zb + h * .12)], [.5, .9, .5], "#e8503f")
    elif kind == "teapot":
        k.turn(rod(R * .82, h - R * 1.9), a, sty, 14, c); z = T - R * .95; k.turn([(R * .7, 0), (R * 1.15, R * .45), (R * 1.25, R * .95), (R * .95, R * 1.5), (R * .5, R * 1.75)], b, 5, 18, (x, y, z - R * .95)); k.turn([(R * .55, 0), (R * .35, R * .22), (.05, R * .30)], gold, None, 14, (x, y, z + R * .78)); k.ball(R * .16, (x, y, z + R * 1.18), gold); s_ = (1, -1)[i % 2]; k.pipe([(x + s_ * R * 1.0, y, z - R * .3), (x + s_ * R * 1.6, y, z + R * .05), (x + s_ * R * 1.95, y, z + R * .65)], [R * .24, R * .17, R * .13], b); k.pipe([(x - s_ * (R * 1.05 + R * .65 * math.sin(u)), y, z + R * .55 * math.cos(u)) for u in np.linspace(0, math.pi, 10)], R * .11, gold)
    elif kind == "cactus":
        g = ("#1f9a6a", "#14908a")[i % 2]; k.turn([(R * .8, 0), (R * .86, h * .5), (R * .80, h - R * .8), (R * .58, h - R * .25), (.1, h)], g, 5, 12, c)
        for s_, q in ((-1, .46), (1, .62)): k.pipe([(x + s_ * R * .7, y, zb + h * q), (x + s_ * R * 1.45, y, zb + h * q + .3), (x + s_ * R * 1.62, y, zb + h * q + R * .7), (x + s_ * R * 1.6, y, zb + h * q + R * 1.9)], R * .30, g, 10)
        [k.ball(.7, (x + math.cos(u) * .9, y + math.sin(u) * .9, T + .1), "#ff8fb4") for u in np.arange(5) * TAU / 5]; k.ball(.6, (x, y, T + .4), gold)
    elif kind == "goose":
        w_ = "#d2c4fa" if k.night else "#fff6ea"; k.turn([(R * 1.0, 0), (R * 1.18, h * .22), (R * 1.0, h * .46), (R * .42, h * .62)], w_, sty, 16, c); s_ = (1, -1)[i % 2]; z = zb + h * .60; k.pipe([(x, y, z - 1), (x - s_ * R * .18, y, z + h * .10), (x + s_ * R * .10, y, z + h * .22), (x + s_ * R * .05, y, z + h * .32)], [R * .44, R * .32, R * .28, R * .30], w_, 12); k.ball((R * .52, R * .46, R * .46), (x + s_ * R * .12, y, z + h * .36), w_, .12); k.pipe([(x + s_ * R * .5, y, z + h * .36), (x + s_ * R * 1.25, y, z + h * .345)], [R * .22, R * .06], "#ff8a2a"); [k.ball(R * .08, (x + s_ * R * .32, y + q * R * .40, z + h * .375), "#1a1550") for q in (-1, 1)]; k.turn([(R * .52, 0), (R * .55, .8)], "#e8503f", None, 14, (x, y, z - .6))
    elif kind == "light":
        n = 6
        for j in range(n): r0, r1 = R * (1 - .40 * j / n), R * (1 - .40 * (j + 1) / n); k.turn([(r0, 0), (r1, h * .78 / n)], (a, cream)[j % 2], (None, 0)[j % 2], 14, (x, y, zb + h * .78 * j / n))
        z = zb + h * .78; k.turn([(R * .85, 0), (R * .85, .6)], gold, None, 14, (x, y, z)); k.turn([(R * .48, 0), (R * .48, h * .10)], "#fff3a8", None, 12, (x, y, z + .6)); k.turn([(R * .72, 0), (.05, h * .12)], b, None, 14, (x, y, z + .6 + h * .10))
    elif kind == "jar": k.turn([(R * .9, 0), (R * 1.1, h * .06), (R * 1.1, h * .80), (R * .85, h * .90)], ("#2f9f6a", a)[i % 2], 4, 18, c); k.turn([(R * 1.13, 0), (R * 1.13, h * .24)], cream, 1, 18, (x, y, zb + h * .34)); k.turn([(R * .98, 0), (R * .98, h * .10)], ("#e8503f", gold)[i % 2], None, 18, (x, y, zb + h * .90))
    elif kind == "popcorn":
        V, F, U = spin([(R * .82, 0), (R * 1.22, h * .86)], 16, c); [k.st.put((V, F[j:-1:2]), k.col(("#e8503f", cream)[j], -.06), uv=U) for j in (0, 1)]; k.turn([(R * .55, 0), (R * .55, .01)], a, None, 12, (x, y, zb)); rr = random.Random(i); [k.ball(R * rr.uniform(.28, .40), (x + math.cos(u) * R * q, y + math.sin(u) * R * q, zb + h * .90 + rr.uniform(0, .5) * R + (R * .5 if q < .5 else 0)), ("#fff0c0", "#ffd98a")[j % 2], rr.uniform(-.05, .15)) for j, (u, q) in enumerate([(t_ * TAU / 9, .92) for t_ in range(9)] + [(t_ * TAU / 6, .48) for t_ in range(6)] + [(0, 0)])]; k.turn([(R * 1.10, 0), (R * 1.14, h * .16)], gold, 3, 16, (x, y, zb + h * .46))
    elif kind == "mush": k.turn([(R * .72, 0), (R * .55, h * .4), (R * .66, h * .72)], cream, sty, 14, c); cc = ("#e8503f", b, "#b0387f")[i % 3]; k.turn([(R * .9, -.6), (R * 1.60, .6), (R * 1.52, h * .07), (R * 1.15, h * .17), (R * .6, h * .24), (.1, h * .26)], cc, None, 18, (x, y, zb + h * .72)); [k.ball(R * .20, (x + math.cos(u + q) * R * q2, y + math.sin(u + q) * R * q2, zb + h * (.72 + e)), "#fff3da") for q, q2, e in ((0, 1.36, .11), (.5, .88, .215)) for u in np.arange(6) * TAU / 6]; k.ball(R * .2, (x, y, zb + h * .985), "#fff3da")
    elif kind == "scoops":
        k.turn([(R * .55, 0), (R * 1.0, h * .62)], "#d98a45", 2, 14, c); z = zb + h * .64
        for j, cc in enumerate((("#ff9ec0", "#8ff0d8", "#fff0c0"), ("#b78aff", "#ffcf6a", "#ff8a7a"))[i % 2]): q = R * (1.16 - .16 * j); k.ball((q, q, q * .82), (x, y, z + q * .55), cc, .04); k.turn([(q * 1.04, 0), (q * 1.12, .5), (q * .98, 1.1)], cc, None, 16, (x, y, z)); z += q * 1.02
        k.ball(R * .26, (x, y, z + R * .30), "#e8324a")
    elif kind == "onion":
        k.turn(rod(R * .95, h * .72), a, 1, 14, c); z = zb + h * .72; k.turn([(R * 1.1, 0), (R * 1.1, .8)], gold, None, 14, (x, y, z)); k.turn([(R * .80, 0), (R * 1.18, R * .5), (R * 1.10, R * 1.0), (R * .55, R * 1.6), (R * .16, R * 2.1), (.03, R * 2.9)], ("#14a08f", "#e8a03a", "#c2407f")[i % 3], 5 if i % 2 else 2, 16, (x, y, z + .8), 0, .9); [(k.turn(rod(R * .26, h * .80), b, 4, 8, (x + p * R * .95, y + q * R * .95, zb)), k.turn([(R * .28, 0), (R * .42, R * .25), (.03, R * 1.0)], gold, None, 8, (x + p * R * .95, y + q * R * .95, zb + h * .80))) for p in (-1, 1) for q in (-1, 1)]
    elif kind == "wave": k.turn([(R * (1.0 + .20 * math.sin(q * .62 + i)), h * q / 26) for q in range(27)], a, sty, 16, c, lean=lambda t: (R * .35 * math.sin(t * 5 + i), 0)); k.ball(R * .5, (x + R * .35 * math.sin(5 + i), y, T + R * .3), gold)
    elif kind == "donut":
        z = 0; j = 0
        while z < h - 1: t = R * .78; q = R * (1.18 - .10 * (j % 2)); k.turn([(q * .80, 0), (q, t * .28), (q, t * .62), (q * .80, t)], (a, "#ff8fb4", "#e8a03a", b)[j % 4], 0 if j % 2 == 0 else 4, 18, (x + R * .10 * math.sin(j * 2.1), y, zb + z)); z += t; j += 1
        k.turn([(R * .45, 0), (R * .5, .3)], "#2a1a5a", None, 14, (x, y, zb + z))
    elif kind == "cups":
        n = max(3, int(h / (w * .62))); hh = h / n
        for j in range(n): cc = (a, cream, b, "#e8a03a")[j % 4]; k.turn([(R * .66, 0), (R * .95, hh * .35), (R * 1.14, hh * .97), (R * 1.0, hh)], cc, (sty, 3, 1, 5)[j % 4], 16, (x + R * .09 * (-1) ** j, y, zb + hh * j)); s_ = (-1) ** j; k.pipe([(x + s_ * (R * .95 + R * .48 * math.sin(u)), y, zb + hh * (j + .55) + hh * .28 * math.cos(u)) for u in np.linspace(0, math.pi, 8)], R * .10, cc)
    elif kind == "banana": P = [(x + R * 1.1 * math.sin(t * 2.7 + .1) - R * .5, y, zb + h * t) for t in np.linspace(0, 1, 14)]; k.pipe(P, [R * .95 * math.sin(.55 + 2.25 * t) for t in np.linspace(0, 1, 14)], "#f2b92e", 10); k.pipe([P[-1], (P[-1][0] - R * .2, y, T + R * .6)], [R * .26, R * .22], "#7a4a2a"); [k.ball((.55, .55, .8), (P[q][0] + o_ * R * .30, y - R * .92 * (1 if y > 0 else -1), P[q][2]), ("#fff3b0", "#8a5a1a")[(q + o_) % 2]) for q in range(3, 11, 2) for o_ in (-1, 1)]
    elif kind == "crown": k.turn(rod(R * .92, h * .80), a, 2, 16, c); V, F, U = spin([(R * 1.05, 0), (R * 1.18, h * .10)], 16, (x, y, zb + h * .80)); k.st.put((V, F), k.col(gold), uv=U); [(k.turn([(R * .26, 0), (.03, R * .95)], gold, None, 6, (x + math.cos(u) * R * .98, y + math.sin(u) * R * .98, zb + h * .89)), k.ball(R * .15, (x + math.cos(u) * R * .98, y + math.sin(u) * R * .98, zb + h * .89 + R * 1.0), ("#ff5a7a", "#8ff0f2")[j % 2])) for j, u in enumerate(np.arange(8) * TAU / 8)]
    else:       # a wobbling stack of boxes, each one turned a little more than the last
        z = 0; j = 0
        while z < h - 1.5: t = min(h - z, r.uniform(4, 6.5)); q = R * (1.36 - .05 * j); k.turn(rod(q, t - .35), (a, b, d)[j % 3], (sty + j) % 6, 4, (x, y, zb + z), TAU / 8 + .30 * j); k.turn(rod(q * 1.05, .35), gold, None, 4, (x, y, zb + z + t - .35), TAU / 8 + .30 * j); z += t; j += 1
        k.ball(R * .35, (x, y, zb + z + R * .2), "#ff8fb4")
def order(n, seed=4):
    """no two neighbours alike"""
    r = random.Random(seed); out = []
    for _ in range(n): L = [q for q in KINDS if q not in out[-9:]]; out.append(r.choice(L))
    return out

# ------------------------------------------------------------------ houses nobody has seen before
def door_(st, x, f, col, k=1.):
    st.box((1.10 * k, .30, 1.55 * k), (x, f + .06, .78 * k), soft("#fff3dc"), .05); st.put(ellipsoid((.55 * k, .15, .46 * k), (x, f + .06, 1.55 * k)), soft("#fff3dc"), True); st.box((.84 * k, .12, 1.45 * k), (x, f - .09, .74 * k), soft(col), .04); st.put(ellipsoid((.42 * k, .06, .36 * k), (x, f - .09, 1.46 * k)), soft(col), True); st.put(ellipsoid(.055, (x + .28 * k, f - .17, .78 * k)), soft("#ffd23a"), True); st.put(ellipsoid((.16 * k, .03, .16 * k), (x, f - .145, 1.42 * k)), flat("#bfeaff"), True); st.box((1.5, .7, .12), (x, f - .35, .06), soft("#e7cdb4"), .02)
def rwin(st, x, y, z, r, col, yaw=0.):
    n = (math.sin(yaw), -math.cos(yaw)); u = (math.cos(yaw), math.sin(yaw))
    for q, c, e in ((1.22, soft(col), 0.), (1., flat("#c6f0ff"), .05)): V, F = lathe([(r * q, -.10), (r * q, .03 + e), (r * q * .9, .06 + e)], 18); st.put((np.array([(x + a * u[0] + c_ * n[0], y + a * u[1] + c_ * n[1], z + b) for a, b, c_ in V]), F), c)
    for d in ((1, 0), (0, 1)): st.put(tube([(x + s_ * d[0] * r * u[0] + .13 * n[0], y + s_ * d[0] * r * u[1] + .13 * n[1], z + s_ * d[1] * r) for s_ in (-1, 1)], .035, 6), soft(col))
HOUSES = ("mush", "teapot", "cupcake", "boot", "pumpkin", "hive", "goose")
def house2(st, x, y, kind, door="#ff8a1f", k=1.):
    c = (x, y, 0); L = lambda p, col, seg=28, cc=c: st.put(lathe([(r * k, z * k) for r, z in p], seg, c=cc), soft(col), True); B = lambda r, p, col: st.put(ellipsoid(tuple(q * k for q in r) if isinstance(r, tuple) else r * k, (x + p[0] * k, y + p[1] * k, p[2] * k), 22, 14), soft(col), True); P = lambda Q_, r, col, n=12: st.put(tube([(x + a * k, y + b * k, d * k) for a, b, d in Q_], [q * k for q in r] if isinstance(r, list) else r * k, n), soft(col), True); W_ = lambda a, z, r, col, R_: rwin(st, x + math.sin(a) * R_ * k, y - math.cos(a) * R_ * k, z * k, r * k, col, a)
    if kind == "mush":
        L([(1.9, 0), (1.75, .6), (1.6, 1.8), (1.8, 2.7)], "#fff0d4"); L([(2.1, 2.45), (3.2, 2.7), (3.1, 3.4), (2.4, 4.4), (1.3, 5.0), (.01, 5.2)], "#e8453a", 36); L([(3.05, 2.55), (3.28, 2.66), (3.22, 2.86)], "#ffd6b0", 36); [B((.42, .42, .30), (math.sin(a) * q, -math.cos(a) * q, z), "#fff6ea") for q, z, off in ((2.85, 3.55, 0), (1.95, 4.55, .5)) for a in np.arange(7) * TAU / 7 + off]; [W_(a, 1.55, .36, "#14a89a", 1.66) for a in (-.85, .85)]; P([(1.5, .4, 4.2), (1.55, .4, 5.4), (1.9, .4, 5.7)], [.22, .22, .26], "#8a4a6a"); f = y - 1.78 * k
    elif kind == "teapot":
        L([(1.3, 0), (2.3, .5), (2.75, 1.5), (2.5, 2.6), (1.7, 3.3), (1.45, 3.45)], "#3fb8c9", 36); L([(1.62, 3.38), (1.5, 3.7), (.8, 4.1), (.01, 4.2)], "#ffd45a", 30); B(.30, (0, 0, 4.42), "#e8453a"); P([(2.2, 0, 1.1), (3.2, 0, 1.6), (3.5, 0, 2.5), (3.9, 0, 2.9)], [.55, .42, .34, .30], "#3fb8c9", 16); P([(-2.3 - .95 * math.sin(u), 0, 1.75 + .85 * math.cos(u)) for u in np.linspace(0, math.pi, 12)], .20, "#ffd45a"); [W_(a, 2.05, .40, "#ffd45a", 2.62) for a in (-.72, .72)]; L([(2.72, 1.05), (2.84, 1.12), (2.80, 1.28)], "#fff3dc", 36); f = y - 2.45 * k
    elif kind == "cupcake":
        V, F, U = spin([(1.75 * k, 0), (2.5 * k, 2.3 * k)], 28, c); [st.put((V, F[j:-1:2]), soft(("#ff7a9f", "#fff3dc")[j]), True) for j in (0, 1)]; z = 2.2
        for q, cc in ((2.75, "#fff0d4"), (2.15, "#ffdfe8"), (1.5, "#fff0d4"), (.85, "#ffdfe8")): st.put(ellipsoid((q * k, q * k, .70 * k), (x, y, (z + .35) * k), 30, 14), soft(cc), True); z += .72
        B(.42, (0, 0, z + .30), "#e8324a"); r = random.Random(2); [B((.07, .07, .16), (math.sin(a) * q, -math.cos(a) * q, zz), cc) for a, q, zz, cc in [(r.uniform(-1.6, 1.6), q, zz, r.choice(("#14a89a", "#ffb31a", "#7a5ae0", "#ff5a3a"))) for q, zz in ((2.45, 2.98), (1.95, 3.66), (1.35, 4.35)) for _ in range(8)]]; [W_(a, 1.45, .36, "#7a5ae0", 2.24) for a in (-.75, .75)]; f = y - 2.05 * k
    elif kind == "boot":
        L([(1.55, 0), (1.55, 1.2), (1.35, 2.6), (1.5, 4.3)], "#c9652f"); P([(.4, -.1, .95), (1.7, -.2, .9), (2.6, -.2, .75)], [1.05, 1.05, .78], "#c9652f", 20); st.box((5.3 * k, 2.6 * k, .32 * k), (x + .9 * k, y - .1 * k, .16 * k), soft("#5a2f4a"), .12); L([(1.62, 4.15), (1.72, 4.3), (1.62, 4.55)], "#ffe0b0"); L([(1.5, 4.5), (.9, 5.3), (.02, 6.1)], "#14808f"); [P([(-.55, -1.46 + .05 * j, 2.2 + .5 * j), (.55, -1.46 + .05 * j, 2.45 + .5 * j)], .075, "#ffe9b0") for j in range(4)]; W_(.95, 3.3, .32, "#ffd45a", 1.46); rwin(st, x + 2.0 * k, y - 1.20 * k, 1.05 * k, .32 * k, "#ffd45a"); f = y - 1.52 * k
    elif kind == "pumpkin":
        for a in np.arange(9) * TAU / 9: B((1.25, 1.25, 1.65), (1.35 * math.cos(a), 1.35 * math.sin(a), 1.60), ("#ff8a2a", "#f27a1f")[int(a * 9 / TAU + .5) % 2])
        P([(0, 0, 2.9), (.05, 0, 3.7), (.5, 0, 4.2)], [.42, .30, .24], "#2f8f4a"); P([(.1, -.3, 3.2), (-.9, -.9, 3.5), (-1.6, -1.1, 3.0), (-2.1, -1.0, 3.3)], .09, "#2f8f4a", 8); [W_(a, 2.0, .42, "#fff3dc", 2.52) for a in (-.70, .70)]; f = y - 2.5 * k
    elif kind == "hive":
        for j, q in enumerate((2.2, 2.55, 2.55, 2.25, 1.75, 1.05)): st.put(ellipsoid((q * k, q * k, .62 * k), (x, y, (.5 + .80 * j) * k), 30, 14), soft(("#ffc53a", "#f2a92a")[j % 2]), True)
        B(.28, (0, 0, 5.1), "#8a4a2a"); [W_(a, 2.1, .36, "#8a4a2a", 2.52) for a in (-.75, .75)]; W_(0, 3.15, .32, "#8a4a2a", 2.10); [(B((.24, .16, .16), (p, -2.9, z), "#ffd23a"), B((.07, .17, .17), (p + .02, -2.9, z), "#2a1f4a"), B((.10, .16, .04), (p, -2.9, z + .20), "#e9f8ff")) for p, z in ((2.4, 3.9), (-2.6, 3.2))]; f = y - 2.45 * k
    else:
        L([(1.6, 0), (2.5, .7), (2.7, 1.7), (2.2, 2.8), (1.0, 3.5)], "#fff6ea", 32); P([(-.9, 0, 3.0), (-1.3, 0, 4.0), (-1.0, 0, 5.0)], [.85, .55, .55], "#fff6ea", 16); B((.82, .72, .72), (-1.15, 0, 5.35), "#fff6ea"); P([(-1.8, 0, 5.3), (-2.8, 0, 5.15)], [.32, .08], "#ff7a1f"); [B(.11, (-1.45, q * .62, 5.55), "#20264a") for q in (-1, 1)]; L([(.66, 0), (.78, .14), (.66, .28)], "#e8453a", 24, (x - 1.02 * k, y, 4.55 * k)); P([(2.2, 0, 2.2), (3.2, 0, 2.9)], [.8, .1], "#fff6ea"); [W_(a, 1.95, .38, "#3d6fe0", 2.62) for a in (-.70, .70)]; f = y - 2.52 * k
    door_(st, x, f, door, k)
def tree2(st, x, y, k=1.):
    """puffs on twisted stems, spinning-top trees, umbrella trees"""
    i = int(abs(x * 3 + y * 5)); q = i % 4; cols = (("#1f9f6a", "#3fbf6f"), ("#ff7fa8", "#ffa5bf"), ("#14958a", "#2fb5a0"), ("#8fc93a", "#b5dc4a"))[(i // 2) % 4]; tr = soft("#8a4a5a"); S = lambda c_: soft(c_)
    st.put(tube([(x + .16 * k * math.sin(z * 2.4), y, z * k) for z in np.linspace(0, 2.0, 9)], [.17 * k] * 3 + [.12 * k] * 6, 12), tr, True)
    if q == 0: [st.put(ellipsoid((r_ * k, r_ * k, r_ * .92 * k), (x + .1 * k * (-1) ** j, y, z * k), 20, 14), S(cols[j % 2]), True) for j, (r_, z) in enumerate(((.95, 1.9), (.70, 3.05), (.44, 3.95)))]
    elif q == 1: st.put(lathe([((.25 + .95 * math.sin(math.pi * (t * .92 + .04)) ** .8 * (1 - .45 * t) + .10 * math.sin(t * 34)) * k, 2.9 * t * k) for t in np.linspace(0, 1, 30)], 26, c=(x, y, 1.3 * k)), S(cols[0]), True)
    elif q == 2: [st.put(lathe([(.1 * k, .1 * k), (r_ * k, 0), (r_ * .96 * k, .22 * k), (r_ * .5 * k, .62 * k), (.02, .74 * k)], 26, c=(x, y, z * k)), S(cols[j % 2]), True) for j, (r_, z) in enumerate(((1.3, 1.5), (1.0, 2.2), (.66, 2.85)))]
    else:
        for a in np.arange(7) * TAU / 7: P_ = [(x + math.cos(a) * r_ * k, y + math.sin(a) * r_ * k, z * k) for r_, z in ((.05, 2.0), (.55, 2.6), (1.05, 2.5), (1.25, 2.0))]; st.put(tube(P_, [.20 * k, .28 * k, .24 * k, .10 * k], 10), S(cols[int(a * 7 / TAU + .5) % 2]), True)
        st.put(ellipsoid(.34 * k, (x, y, 2.72 * k)), S(cols[1]), True)
