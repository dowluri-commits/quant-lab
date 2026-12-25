"""DOWLURI EP01: What If You Were Born as Odysseus?  (full episode)
python3 ody01.py prep                 # build 1920x1080 plates from picked images
python3 ody01.py audio [--vo]         # timeline + mix.wav
python3 ody01.py range A B [--vo]     # render frames [A,B) to a part file
python3 ody01.py mux [--vo]           # join parts + audio
python3 ody01.py beats A B            # quick test of beats A..B with preview frames
"""
import os, sys, math, random, re, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from vox import *
import noir, lib
import numpy as np
noir.STYLE["vignette"] = 0.4

S = "/tmp/claude-0/s/176501027019/scratchpad"
GEN = f"{S}/gen/shots"; SEL = f"{S}/ody_sel"; WORK = f"{S}/ody01"
MODEL = f"{S}/tts/ryan/en-us-ryan-high.onnx"
VO_DIR = f"{S}/ody_vo"
FINAL = os.path.join(HERE, "..", "final")

# ------------------------------------------------------------------ images
PICK = {}   # id -> seed; default 1
FLOW = {"fleet": f"{S}/flow/fleet.png", "cavef": f"{S}/flow/cave.png"}

def prep():
    os.makedirs(SEL, exist_ok=True)
    ids = sorted({f.rsplit("_", 1)[0] for f in os.listdir(GEN) if f.endswith(".png")})
    jobs = [(i, f"{GEN}/{i}_{PICK.get(i, 1)}.png") for i in ids] + list(FLOW.items())
    for i, src in jobs:
        dl = ",delogo=x=1188:y=594:w=68:h=68" if i in FLOW else ""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                        f"scale=1344:756{dl},scale=1920:1080:flags=lanczos,unsharp=5:5:0.5", f"{SEL}/{i}.png"], check=True)
    print("prepped", len(jobs))

_SURF = {}
def surf(i):
    if i not in _SURF:
        _SURF[i] = cairo.ImageSurface.create_from_png(f"{SEL}/{i}.png")
    return _SURF[i]

def plate(c, i, z=1.0, pan=(0, 0), alpha=1.0):
    s = surf(i)
    c.save()
    c.translate(W / 2 + pan[0] * W, H / 2 + pan[1] * H)
    k = max(W / s.get_width(), H / s.get_height()) * z
    c.scale(k, k)
    c.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(alpha)
    c.restore()

MOVES = {
    "in": (1.02, 1.16, (0, 0), (0, 0)), "out": (1.18, 1.03, (0, 0), (0, 0)),
    "left": (1.14, 1.14, (0.05, 0), (-0.05, 0)), "right": (1.14, 1.14, (-0.05, 0), (0.05, 0)),
    "up": (1.16, 1.16, (0, 0.05), (0, -0.05)), "down": (1.16, 1.16, (0, -0.05), (0, 0.05)),
    "punch": (1.30, 1.42, (0, 0), (0, 0)), "slow": (1.05, 1.10, (0, 0), (0, 0)),
}

# ------------------------------------------------------------------ fx
def fx_draw(c, t, kinds):
    for k in kinds:
        if k == "embers":
            rnd = random.Random(5)
            for i in range(60):
                x = (rnd.uniform(0, W) + 30 * math.sin(t * rnd.uniform(0.5, 1.5) + i)) % W
                y = H - ((t * rnd.uniform(40, 120) + rnd.uniform(0, H)) % (H + 50))
                r = rnd.uniform(1.5, 4.5)
                circle(c, x, y, r); rgb(c, (1, rnd.uniform(0.45, 0.7), 0.15), 0.75 * (0.5 + 0.5 * math.sin(t * 4 + i))); c.fill()
        elif k == "dust":
            rnd = random.Random(3)
            for i in range(45):
                x = (rnd.uniform(0, W) + t * rnd.uniform(-15, 15)) % W
                y = (rnd.uniform(0, H) - t * rnd.uniform(5, 25)) % H
                circle(c, x, y, rnd.uniform(1.2, 3.2)); rgb(c, (1, 0.92, 0.75), 0.35 * (0.5 + 0.5 * math.sin(t * 2 + i))); c.fill()
        elif k == "rain":
            rnd = random.Random(11)
            for i in range(150):
                x = (rnd.uniform(-200, W) + t * 700) % (W + 200) - 100
                y = (rnd.uniform(0, H) + t * 2100 + i * 37) % H
                c.move_to(x, y); c.line_to(x - 12, y - 44); st(c, 1.5, (0.8, 0.9, 1.0), 0.28)
        elif k == "fog":
            for i in range(5):
                x = (i * 520 + t * (25 + i * 8)) % (W + 800) - 400
                y = 620 + 90 * math.sin(i * 1.7)
                g = cairo.RadialGradient(x, y, 20, x, y, 520)
                g.add_color_stop_rgba(0, 0.85, 0.9, 1.0, 0.16); g.add_color_stop_rgba(1, 0.85, 0.9, 1.0, 0)
                c.set_source(g); c.paint()
        elif k == "lightning":
            ph = t % 3.7
            if ph < 0.07 or 0.16 < ph < 0.21:
                rgb(c, (0.85, 0.92, 1.0), 0.45); c.paint()
        elif k == "glow":
            g = cairo.RadialGradient(960, 540, 50, 960, 540, 1100)
            g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.10 + 0.06 * math.sin(t * 3)); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            c.set_source(g); c.paint()
        elif k == "magic":
            rnd = random.Random(9)
            for i in range(50):
                x = (rnd.uniform(0, W) + 40 * math.sin(t * 0.7 + i)) % W
                y = (rnd.uniform(0, H) - t * rnd.uniform(15, 45)) % H
                tw_ = 0.5 + 0.5 * math.sin(t * rnd.uniform(2, 5) + i)
                circle(c, x, y, rnd.uniform(1.5, 4)); rgb(c, (0.85, 0.6, 1.0), 0.6 * tw_); c.fill()
        elif k == "dark":
            rgb(c, (0.0, 0.02, 0.05), 0.35); c.paint()
        elif k == "sepia":
            c.set_operator(cairo.OPERATOR_HSL_SATURATION); rgb(c, (0.5, 0.5, 0.5)); c.paint()
            c.set_operator(cairo.OPERATOR_OVER); rgb(c, (0.45, 0.3, 0.12), 0.25); c.paint()

def impact(c, t, seed=0):
    c.set_operator(cairo.OPERATOR_HSL_SATURATION); rgb(c, (0.5, 0.5, 0.5)); c.paint()
    c.set_operator(cairo.OPERATOR_OVERLAY); rgb(c, (0.5, 0.5, 0.5)); c.paint(); c.paint()
    c.set_operator(cairo.OPERATOR_OVER)
    rnd = random.Random(int(t * 24) + seed)
    for i in range(80):
        a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(330, 500)
        c.move_to(960 + r0 * math.cos(a), 540 + r0 * math.sin(a)); c.line_to(960 + 1500 * math.cos(a), 540 + 1500 * math.sin(a))
        st(c, rnd.uniform(2, 9), (0, 0, 0), 0.8)

# ------------------------------------------------------------------ annotations
def ann_draw(c, t, ev, anns):
    for a in anns:
        kind = a[0]
        p = prog(t, ev.at(a[1]) if isinstance(a[1], str) else a[1], 0.4)
        if p <= 0:
            continue
        if kind == "chip":
            chip(c, a[2], a[3], a[4], p, size=a[5] if len(a) > 5 else 30)
        elif kind == "lt":
            lower_third(c, a[2], a[3], p, x=90, y=820)
        elif kind == "big":
            _, _, txt, y, col, size = a
            with pop(c, 960, y, p):
                gtx(c, txt, 960, y, size, "Bebas Neue", col=col, track=8, glow=1.0, shadow=0.9)
        elif kind == "src":    # source tag, bottom-left above captions
            chip(c, 90, 150, a[2], p, size=22, accent=STEEL)
        elif kind == "year":
            with pop(c, 1660, 210, p):
                rrect(c, 1470, 150, 380, 120, 14); rgb(c, (0.03, 0.05, 0.09), 0.8); c.fill_preserve(); st(c, 2, GOLD, 0.8)
                gtx(c, a[2], 1660, 212, 64, "Bebas Neue", col=CREAM, track=4, glow=0.5)

def SHOT(*shots, fx=(), ann=(), bw=None, shake=None, flash_cuts=True):
    """shots: (key, img, move) — key 0 or a word; move name from MOVES or (z0,z1,p0,p1)."""
    def sc(c, t, d, ev):
        starts = [0.0 if s[0] == 0 else ev.at(s[0]) for s in shots]
        idx = max(i for i in range(len(shots)) if starts[i] <= t + 1e-6)
        s0 = starts[idx]; s1 = starts[idx + 1] if idx + 1 < len(shots) else d
        e = ease_io(clamp((t - s0) / max(s1 - s0, 0.1)))
        mv = shots[idx][2]; z0, z1, p0, p1 = MOVES[mv] if isinstance(mv, str) else mv
        c.save()
        if shake:
            k = ev.at(shake); amt = 22 * max(0.0, 1 - (t - k) / 0.6) if t >= k else 0
            if amt > 0:
                c.translate(amt * math.sin(t * 90), amt * math.cos(t * 77))
        plate(c, shots[idx][1], lerp(z0, z1, e), (lerp(p0[0], p1[0], e), lerp(p0[1], p1[1], e)))
        c.restore()
        fx_draw(c, t, fx)
        if bw:
            k = ev.at(bw)
            if 0 <= t - k < 0.45:
                impact(c, t)
        if flash_cuts and idx > 0 and t - s0 < 0.12:
            rgb(c, (1, 1, 1), 0.35 * (1 - (t - s0) / 0.12)); c.paint()
        ann_draw(c, t, ev, ann)
    return sc

def CLIPSHOT(fx=(), ann=(), bw=None, z=(1.0, 1.08)):
    def sc(c, t, d, ev):
        footage(c, ev.clips.get("a"), 0, 0, W, H, zoom=lerp(z[0], z[1], t / d), style="rect", shadow=False)
        fx_draw(c, t, fx)
        if bw:
            k = ev.at(bw)
            if 0 <= t - k < 0.45:
                impact(c, t)
        ann_draw(c, t, ev, ann)
    return sc

def C(path, start=0.0, speed=1.0):
    return dict(path=path, grade="eq=contrast=1.05:saturation=1.08", start=start, speed=speed)
HERO = f"{S}/flow/hero_clean.mp4"; FIST = f"{S}/fistR/fist.mp4"

# ------------------------------------------------------------------ HUD: crew counter
def crew(c, v, p=1.0, hot=0.0):
    if p <= 0:
        return
    x, y, w, h = 1450, 40, 420, 160
    with pop(c, x + w / 2, y + h / 2, p):
        rrect(c, x, y, w, h, 16); rgb(c, (0.03, 0.05, 0.09), 0.82); c.fill_preserve(); st(c, 2, GOLD, 0.9)
        tx(c, "CREW LEFT ALIVE", x + w / 2, y + 32, 22, "Montserrat", col=GOLD_L, bold=True, track=6)
        gtx(c, f"{int(round(v))}", x + w / 2, y + 98, 92, "Bebas Neue", col=CRIMSON if hot > 0 else CREAM, glow=1 + 2 * hot, track=3)
        tx(c, "estimate", x + w / 2, y + 142, 15, "Montserrat", col=STEEL, track=4)

def H(v0, v1=None, kw=None, first=False, dur=0.8):
    def h(c, t, d, ev):
        p = prog(t, 0.2, 0.4) if first else 1.0
        if v1 is None:
            crew(c, v0, p)
        else:
            k = ev.at(kw) if isinstance(kw, str) else (kw or 0.0)
            e = ease_out(prog(t, k, dur))
            crew(c, lerp(v0, v1, e), p, hot=max(0.0, 1 - (t - k) / 1.5) if t >= k else 0.0)
    return h

# ------------------------------------------------------------------ map
STOPS = [("TROY", 26.24, 39.96), ("ISMARUS", 25.6, 40.9), ("LOTUS-EATERS", 10.9, 33.8), ("CYCLOPS", 15.1, 37.6),
         ("AEOLUS", 14.95, 38.5), ("NEAR ITHACA", 20.3, 38.2), ("AEOLUS", 14.95, 38.5), ("GIANTS", 12.4, 38.1),
         ("CIRCE", 13.05, 41.23), ("SIRENS", 14.4, 40.55), ("SCYLLA", 15.62, 38.25), ("SUN GOD", 14.0, 37.1),
         ("CALYPSO", 14.25, 36.05), ("PHAEACIANS", 19.9, 39.6), ("ITHACA", 20.7, 38.4)]
LON0, LON1, LAT0, LAT1 = 5.0, 31.0, 31.0, 45.6
def mp(lon, lat):
    return (lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H

def _land(c):
    for lo, la, _ in noir._world():
        lo = np.degrees(lo); la = np.degrees(la)
        if lo.max() < LON0 - 5 or lo.min() > LON1 + 5 or la.max() < LAT0 - 5 or la.min() > LAT1 + 5:
            continue
        for j, (a, b) in enumerate(zip(lo, la)):
            x, y = mp(a, b)
            (c.move_to if j == 0 else c.line_to)(x, y)
        c.close_path()

def map_bg(c):
    def draw(cc):
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.16, 0.24); g.add_color_stop_rgb(1, 0.03, 0.09, 0.15)
        cc.set_source(g); cc.paint()
        _land(cc); rgb(cc, (0.62, 0.52, 0.36)); cc.fill_preserve(); st(cc, 2.2, (0.2, 0.14, 0.08), 0.9)
        rnd = random.Random(4)
        for i in range(260):
            cc.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 3), 1); rgb(cc, (1, 1, 1), 0.05); cc.fill()
    blit(c, cached(("odymap",), draw))

def MAP(k, label=None, ann=(), route=True):
    """Route up to stop k; the leg k-1 -> k animates."""
    def sc(c, t, d, ev):
        z = lerp(1.0, 1.10, ease_io(t / d))
        x_, y_ = mp(*STOPS[k][1:])
        c.save(); c.translate(x_, y_); c.scale(z, z); c.translate(-x_, -y_)
        map_bg(c)
        p = ease_io(prog(t, 0.3, 1.6))
        pts = [mp(lo, la) for _, lo, la in STOPS[:k + 1]] if route else []
        c.set_dash([18, 12])
        for j in range(1, len(pts)):
            a, b = pts[j - 1], pts[j]
            f = 1.0 if j < k else p
            if f <= 0:
                continue
            c.move_to(*a); c.line_to(lerp(a[0], b[0], f), lerp(a[1], b[1], f)); st(c, 5, CRIMSON, 0.95)
        c.set_dash([])
        for j, (nm, lo, la) in (enumerate(STOPS[:k + 1]) if route else [(k, STOPS[k])]):
            x, y = mp(lo, la); last = j == k
            q = 1.0 if not last else prog(t, 1.8, 0.4)
            if q <= 0:
                continue
            circle(c, x, y, 13 if last else 8); rgb(c, GOLD if last else CREAM); c.fill_preserve(); st(c, 3, (0.1, 0.05, 0.02))
            if last or j == 0:
                with pop(c, x, y - 40, q):
                    gtx(c, nm, x, y - 40, 40 if last else 30, "Bebas Neue", col=GOLD_L if last else CREAM, track=4, glow=0.6, shadow=0.9)
        # ship marker
        if route and k > 0 and p < 1:
            a, b = pts[k - 1], pts[k]; sx, sy = lerp(a[0], b[0], p), lerp(a[1], b[1], p)
            circle(c, sx, sy, 16); rgb(c, CRIMSON); c.fill()
        c.restore()
        chip(c, 90, 150, label or "ONE TRADITIONAL GUESS · HOMER'S MAP ISN'T REAL GEOGRAPHY", 1.0, size=20, accent=STEEL)
        ann_draw(c, t, ev, ann)
    return sc

# ------------------------------------------------------------------ special cards
def TITLE(c, t, d, ev):
    footage(c, ev.clips.get("a"), 0, 0, W, H, zoom=1.12, style="rect", shadow=False)
    rgb(c, (0.02, 0.04, 0.08), 0.55); c.paint(); fx_draw(c, t, ["rain"])
    tx(c, "WHAT IF YOU WERE BORN AS", 960, 330, 40, "Montserrat", col=CREAM, bold=True, track=12, alpha=prog(t, 0.1, 0.5), shadow=0.8)
    with pop(c, 960, 470, prog(t, ev.at("Odysseus"), 0.5)):
        gtx(c, "ODYSSEUS", 960, 470, 230, "Bebas Neue", col=GOLD_L, track=14, glow=1.6)
    p = prog(t, ev.at("boar"), 0.4)
    if p > 0:
        c.rectangle(560, 640, 800 * ease_out(p), 5); rgb(c, CRIMSON); c.fill()
        gtx(c, "20 YEARS TO GET HOME", 960, 710, 60, "Bebas Neue", col=(1, 0.35, 0.35), track=10, alpha=p, glow=0.8)

def CHOICE(img, a_txt, b_txt, q="WHAT WOULD YOU DO?", tkw="What"):
    def sc(c, t, d, ev):
        plate(c, img, lerp(1.1, 1.2, t / d)); rgb(c, (0.0, 0.0, 0.03), 0.62); c.paint()
        k = ev.at(tkw)
        tx(c, "YOUR CHOICE", 960, 190, 34, "Montserrat", col=GOLD_L, bold=True, track=14, alpha=prog(t, 0.1, 0.4))
        for j, (txt, x) in enumerate(((a_txt, 520), (b_txt, 1400))):
            p = prog(t, 0.3 + 0.35 * j, 0.45)
            if p <= 0:
                continue
            with pop(c, x, 500, p):
                rrect(c, x - 360, 330, 720, 340, 26); rgb(c, (0.05, 0.07, 0.12), 0.92); c.fill_preserve(); st(c, 3, GOLD if j == 0 else CRIMSON)
                gtx(c, "A" if j == 0 else "B", x, 410, 80, "Bebas Neue", col=GOLD_L if j == 0 else CRIMSON, glow=0.8)
                for li, line in enumerate(txt.split("|")):
                    tx(c, line, x, 520 + li * 58, 44, "Montserrat", col=CREAM, bold=True)
        q_ = prog(t, k, 0.4)
        if q_ > 0:
            with pop(c, 960, 790, q_):
                gtx(c, q, 960, 790, 96, "Bebas Neue", col=(1, 1, 1), track=8, glow=1.0)
            tx(c, "TELL ME IN THE COMMENTS", 960, 870, 30, "Montserrat", col=GOLD_L, bold=True, track=8, alpha=q_)
    return sc

def SOURCES(c, t, d, ev):
    plate(c, "ruins", lerp(1.05, 1.15, t / d)); rgb(c, (0.0, 0.02, 0.05), 0.7); c.paint()
    cols = [("HOMER", "Cyclops · Circe · Sirens|Scylla · the bow", GOLD, "Cyclops"),
            ("LATER WRITERS", "The fake madness", (0.6, 0.75, 1.0), "madness"),
            ("CAN'T BE PROVEN", "Odysseus himself|Where Ithaca was", CRIMSON, "proof")]
    for j, (h_, body, col, kw) in enumerate(cols):
        x = 360 + j * 600; p = prog(t, ev.at(kw), 0.45)
        if p <= 0:
            continue
        with pop(c, x, 480, p):
            rrect(c, x - 270, 300, 540, 380, 22); rgb(c, (0.04, 0.06, 0.1), 0.92); c.fill_preserve(); st(c, 3, col)
            gtx(c, h_, x, 380, 64, "Bebas Neue", col=col, track=6, glow=0.6)
            for li, line in enumerate(body.split("|")):
                tx(c, line, x, 480 + li * 52, 34, "Montserrat", col=CREAM, bold=True)
    p = prog(t, ev.at("1180"), 0.4)
    if p > 0:
        chip(c, 90, 760, "TROY: REAL CITY · HISARLIK, TURKEY · DESTROYED c. 1180 BC", p, size=26)

def END(c, t, d, ev):
    footage(c, ev.clips.get("a"), 0, 0, W, H, zoom=1.12, style="rect", shadow=False)
    rgb(c, (0.02, 0.03, 0.06), 0.6); c.paint()
    p = prog(t, ev.at("Spartan"), 0.5)
    tx(c, "NEXT LIFE", 960, 380, 40, "Montserrat", col=GOLD_L, bold=True, track=14, alpha=p)
    with pop(c, 960, 500, p):
        gtx(c, "BORN AS A SPARTAN", 960, 500, 150, "Bebas Neue", col=CRIMSON, track=10, glow=1.2)
    q = prog(t, ev.at("comments"), 0.4)
    if q > 0:
        chip(c, 960, 680, "WOULD YOU HAVE GONE HOME?  COMMENT BELOW", q, size=30, anchor="c")

# ------------------------------------------------------------------ beats
B = []
def add(text, scene, **kw):
    B.append(dict(text=text, scene=scene, **kw))

# HOOK
add("Six hundred men are going to follow you to war.", SHOT((0, "troywalls", "in"), fx=["dust"]),
    hud=H(600, first=True), lead=0.3, sfx=[(0.0, "riser")])
add("Twenty years from now, exactly {one} of you will make it home.", SHOT((0, "hero_alone", "in"), fx=["rain", "lightning"]),
    hud=H(600, 1, "one", dur=1.2), sfx=[("one", "braam")])
add("And it's you.", SHOT((0, "hero_ship", "punch")), hud=H(1), sfx=[(0.0, "hit")])
add("Everyone else? [Eaten], [drowned], or turned into a {pig}.",
    SHOT((0, "cyclops", "in"), ("drowned", "thunder", "punch"), ("pig", "pigs", "in"), fx=[]), hud=H(1),
    sfx=[("Eaten", "hit"), ("drowned", "hit"), ("pig", "chime")])
add("This is your life as [Odysseus]. And it starts with a {boar}.", TITLE, clips={"a": C(HERO, 4.0, 0.5)}, cut=True,
    sfx=[("Odysseus", "braam"), ("boar", "hit")], pause=0.6)

# BIRTH
add("You're born on [Ithaca], a small rocky island off the west coast of Greece.", MAP(14, "ITHACA · WESTERN GREECE", route=False),
    sfx=[(0.0, "swish"), ("Ithaca", "chime")])
add("Your father [Laertes] is king. Mostly goats, cliffs, and olive trees. But it's yours.",
    SHOT((0, "ithaca", "right"), fx=["dust"], ann=[("lt", "Laertes", "LAERTES", "YOUR FATHER · KING OF ITHACA")]))
add("As a teenager, you visit your grandfather and go hunting on Mount [Parnassus].", SHOT((0, "boar", "slow"), fx=["dust"],
    ann=[("chip", "Parnassus", 90, 150, "MOUNT PARNASSUS")]), sfx=[(0.0, "heart")])
add("A wild boar bursts out of the bushes and drives its {tusk} into your leg, just above the knee.",
    SHOT((0, "boar", "punch")), bw="tusk", shake="tusk", sfx=[("tusk", "hit"), ("tusk", "braam")])
add("You kill it with your spear. The wound heals, but it leaves a long white [scar].", SHOT((0, "scar", "in"), fx=["glow"]),
    sfx=[("scar", "chime")])
add("Remember that scar. Twenty years from now, it will {save your life}.", SHOT((0, "scar", "punch")),
    ann=[("big", "save", "REMEMBER THE SCAR", 300, GOLD_L, 110)], sfx=[("save", "braam")])

# GROWING UP
add("You grow up to be the smartest man in Greece. Not the strongest. The [smartest].",
    SHOT((0, "hero_ship", "in")), ann=[("chip", "strongest", 90, 150, "STRONGEST ✗"), ("chip", "smartest", 90, 230, "SMARTEST ✓")],
    sfx=[("strongest", "tick"), ("smartest", "chime")])
add("You marry [Penelope], who is just as clever as you, and you have a son, [Telemachus].", SHOT((0, "family", "in"), fx=["dust"],
    ann=[("chip", "Penelope", 90, 150, "PENELOPE · WIFE"), ("chip", "Telemachus", 90, 230, "TELEMACHUS · SON")]))
add("Then a messenger arrives.", SHOT((0, "messenger", "in")), sfx=[(0.0, "heart")])
add("A prince of Troy has run off with [Helen], the wife of a Spartan king.", SHOT((0, "messenger", "punch")),
    ann=[("chip", "Helen", 90, 150, "HELEN OF SPARTA")])
add("And every Greek king who swore an oath to protect that marriage, including {you}, now has to go to war.",
    SHOT((0, "troywalls", "out")), ann=[("big", "you", "INCLUDING YOU", 300, CRIMSON, 120)], sfx=[("you", "braam")])

# MADNESS
add("You don't want to go. So, according to later Greek writers, you try something desperate.", SHOT((0, "plough", "slow")),
    ann=[("src", "later", "SOURCE: LATER WRITERS, NOT HOMER")])
add("You pretend to be [insane].", SHOT((0, "plough", "punch")), sfx=[("insane", "swish")])
add("You tie an ox and a horse to a plough, and start sowing your fields with [salt].", SHOT((0, "plough", "left")),
    ann=[("chip", "salt", 1400, 150, "SALT. ON PURPOSE.")])
add("It almost works.", SHOT((0, "plough", "in")))
add("Then one of the recruiters grabs your baby son and puts him in front of the {plough}.", SHOT((0, "baby", "in")),
    sfx=[(0.0, "heart"), ("plough", "hit")])
add("You {swerve}. And just like that, everyone knows you're perfectly sane.", SHOT((0, "baby", "punch")), bw="swerve", shake="swerve",
    sfx=[("swerve", "hit")])
add("Homer never tells this story, by the way. It comes from later sources. But it fits you a little too well.",
    SHOT((0, "plough", "out")), ann=[("src", "Homer", "NOT IN HOMER · LATER SOURCES")])

# TROY
add("So you sail to Troy, with [twelve] ships and, by a rough estimate, around [six hundred] men.", SHOT((0, "fleet", "out"), fx=["dust"]),
    hud=H(600, first=True), ann=[("chip", "twelve", 90, 150, "12 SHIPS · HOMER"), ("chip", "estimate", 90, 230, "~600 MEN · ESTIMATE")],
    sfx=[("twelve", "hit")])
add("The war lasts [ten years].", SHOT((0, "troywalls", "left")), hud=H(600), ann=[("year", "ten", "10 YEARS")], sfx=[("ten", "braam")])
add("And when brute force can't break the walls, it's your trick that ends it.", SHOT((0, "troywalls", "in")), hud=H(600))
add("A giant hollow {wooden horse}.", SHOT((0, "horse", "out")), hud=H(600), sfx=[("wooden", "braam")])
add("You and your best fighters hide inside. The Trojans drag it into their city as a trophy.", SHOT((0, "horse", "in"), ("drag", "horse", "left")),
    hud=H(600))
add("That night, you climb out, open the gates, and Troy {burns}.", SHOT((0, "horsenight", "in"), ("burns", "troyburn", "out"), fx=["embers"]),
    hud=H(600), sfx=[("burns", "braam")])
add("You've just won the most famous war in history.", SHOT((0, "troyburn", "slow"), fx=["embers"]), hud=H(600))
add("Now you just have to get home. How hard can that be?", SHOT((0, "hero_ship", "in")), hud=H(600), pause=0.5)

# ISMARUS
add("[Very]. Your first stop is a city called [Ismarus].", MAP(1), hud=H(600), sfx=[(0.0, "swish")])
add("You raid it, which goes well, until your men refuse to leave. They stay on the beach to drink and feast.",
    SHOT((0, "party", "in"), ("stay", "party", "right"), fx=["embers"]), hud=H(600))
add("By morning, the neighbours arrive with an [army].", SHOT((0, "attack", "in")), hud=H(600), sfx=[("army", "braam")])
add("You lose six men from every ship. {Seventy-two} men, gone, because nobody wanted to leave a party.",
    SHOT((0, "attack", "punch")), hud=H(600, 528, "Seventy"), bw="Seventy", sfx=[("Seventy", "hit")])

# LOTUS
add("Next, you land on an island where the locals offer your scouts a sweet plant called the [lotus].", MAP(2), hud=H(528),
    sfx=[(0.0, "swish")])
add("One bite, and they forget about home completely.", SHOT((0, "lotus", "in"), fx=["magic"]), hud=H(528))
add("You have to drag them back to the ships, crying, and tie them to the benches.", SHOT((0, "lotus", "left"), fx=["magic"]), hud=H(528))

# CYCLOPS
add("Then you reach the land of the [Cyclopes].", MAP(3), hud=H(528), sfx=[(0.0, "swish"), ("Cyclopes", "braam")])
add("You find a huge cave full of cheese and lambs, and you take twelve men inside to look around.", SHOT((0, "caveentry", "in")), hud=H(528))
add("Your men beg you to grab the food and leave. You say no. [Bad idea].", SHOT((0, "hero_cave", "in")), hud=H(528),
    ann=[("big", "Bad", "BAD IDEA.", 300, CRIMSON, 120)], sfx=[("Bad", "hit")])
add("The owner comes home.", SHOT((0, "cavef", "in"), fx=["dark"]), hud=H(528), sfx=[(0.0, "heart")])
add("He's a giant with one eye in the middle of his forehead, and his name is [Polyphemus].", SHOT((0, "cavef", "punch"), fx=["glow"]),
    hud=H(528), ann=[("lt", "Polyphemus", "POLYPHEMUS", "CYCLOPS · SON OF POSEIDON")], sfx=[("Polyphemus", "braam")])
add("He rolls a boulder across the entrance, a rock so heavy that [twenty-two] wagons couldn't move it.", SHOT((0, "cyclops", "in")),
    hud=H(528), ann=[("chip", "twenty", 90, 150, "22 WAGONS COULDN'T MOVE IT")], sfx=[("boulder", "hit")])
add("Then he grabs two of your men, {smashes} them against the floor, and eats them.", CLIPSHOT(bw="smashes", z=(1.0, 1.05)),
    clips={"a": C(FIST, 2.6)}, hud=H(528, 526, "smashes"), sfx=[("smashes", "hit"), ("smashes", "braam")])
add("{Two at a time.} For dinner. And then two more for [breakfast].", SHOT((0, "cavef", "punch"), fx=["glow"]),
    hud=H(526, 524, "breakfast"), ann=[("big", "Two", "TWO AT A TIME.", 800, CRIMSON, 100)], sfx=[("Two", "hit"), ("breakfast", "hit")])

# CHOICE
add("So here's your choice. You're trapped in a cave with a giant who eats people.", SHOT((0, "cyclops", "slow"), fx=["dark"]), hud=H(524),
    sfx=[(0.0, "riser")])
add("You could kill him in his sleep with your sword. But then nobody can move the boulder, and you all die in here anyway. What would you do?",
    CHOICE("cyclops", "KILL HIM|IN HIS SLEEP", "SOMETHING|SMARTER?"), hud=H(524), sfx=[("What", "braam")], pause=1.0)
add("Because you have a better idea.", SHOT((0, "hero_cave", "punch")), hud=H(524))

# NOBODY
add("You offer the giant some very strong [wine]. He loves it.", SHOT((0, "wine", "in"), fx=["glow"]), hud=H(524))
add("He asks your name. You tell him, my name is [Nobody].", SHOT((0, "wine", "punch")), hud=H(524),
    ann=[("big", "Nobody", "\u201cNOBODY\u201d", 300, GOLD_L, 140)], sfx=[("Nobody", "chime")])
add("He drinks until he passes out.", SHOT((0, "wine", "out")), hud=H(524, 522, 0.3))
add("Then you and your men take a huge olive wood stake, heat the tip in the fire, and drive it straight into his {eye}.",
    SHOT((0, "stake", "in"), ("eye", "cavef", "punch"), fx=["embers"]), hud=H(522), bw="eye", shake="eye", sfx=[("eye", "hit"), ("eye", "braam")])
add("He screams for help. His neighbours shout, is someone hurting you?", SHOT((0, "cyclops", "in")), hud=H(522))
add("And he yells back, [Nobody is hurting me]! So they go back to bed.", SHOT((0, "cyclops", "punch")), hud=H(522),
    ann=[("big", "Nobody", "\u201cNOBODY IS HURTING ME!\u201d", 300, GOLD_L, 96)], sfx=[("Nobody", "hit")])
add("In the morning, the blind giant lets his sheep out to graze, feeling each one's back as it walks past.", SHOT((0, "sheep", "in")), hud=H(522))
add("But you and your men are clinging underneath their bellies. You're out. Six men are dead, but you're out.",
    SHOT((0, "sheep", "punch")), hud=H(522))

# CURSE
add("And then, you make the worst mistake of your life.", SHOT((0, "hero_ship", "slow")), hud=H(522), sfx=[(0.0, "heart")])
add("As your ship pulls away, you can't resist. You shout back, if anyone asks who blinded you, tell them it was [Odysseus], king of Ithaca.",
    SHOT((0, "boulder", "in"), ("Odysseus", "boulder", "punch")), hud=H(522), sfx=[("Odysseus", "braam")])
add("Turns out, the giant's father is [Poseidon], god of the sea. And you are a sailor.", SHOT((0, "poseidon", "in"), fx=["lightning", "rain"]),
    hud=H(522), ann=[("lt", "Poseidon", "POSEIDON", "GOD OF THE SEA")], sfx=[("Poseidon", "braam")])
add("Polyphemus prays to his father that you never get home. Or if you do, that you arrive [late], [alone], and find [trouble in your house].",
    SHOT((0, "poseidon", "punch"), fx=["lightning"]), hud=H(522),
    ann=[("chip", "late", 90, 150, "LATE"), ("chip", "alone", 90, 230, "ALONE"), ("chip", "trouble", 90, 310, "TROUBLE AT HOME")],
    sfx=[("late", "tick"), ("alone", "tick"), ("trouble", "hit")])
add("Every word of that curse is about to {come true}.", SHOT((0, "poseidon", "out"), fx=["rain"]), hud=H(522), sfx=[("come", "braam")])

# AEOLUS
add("Next, the king of the winds gives you a gift.", MAP(4), hud=H(522), sfx=[(0.0, "swish")])
add("A leather bag with every storm wind tied up inside it, leaving only a gentle breeze to carry you home.", SHOT((0, "aeolus", "in"), fx=["dust"]),
    hud=H(522))
add("For [nine days] and nine nights you sail. On the tenth day, you can see [Ithaca].", MAP(5, "SO CLOSE"), hud=H(522))
add("You can see the fires on the shore.", SHOT((0, "nightisle", "in")), hud=H(522))
add("And then, for the first time in nine days, you fall asleep.", SHOT((0, "nightisle", "slow")), hud=H(522))
add("Your crew thinks it's full of gold. So they {open it}.", SHOT((0, "windbag", "in")), hud=H(522), sfx=[("open", "hit")])
add("Every wind in the world bursts out at once, and blows you all the way {back} to where you started.",
    SHOT((0, "windbag", "punch"), ("back", "windbag", "out"), fx=["rain", "lightning"]), hud=H(522), shake="bursts",
    sfx=[("bursts", "braam"), ("back", "swish")])
add("You were close enough to see home.", MAP(6, "BLOWN ALL THE WAY BACK"), hud=H(522))

# GIANTS
add("It gets worse. You reach a harbour surrounded by cliffs.", MAP(7), hud=H(522), sfx=[(0.0, "swish")])
add("Eleven of your ships sail inside. Yours waits outside. The locals are giants too, and they're hungry.", SHOT((0, "giants", "in")), hud=H(522))
add("They throw boulders down from the cliffs, smash every ship in the harbour, and spear your men like {fish}.",
    SHOT((0, "giants", "punch")), hud=H(522), bw="smash", shake="smash", sfx=[("smash", "hit"), ("fish", "hit")])
add("You cut your rope and row for your life.", SHOT((0, "hero_ship", "in"), fx=["rain"]), hud=H(522))
add("In one afternoon, you lose {eleven ships}. You started with twelve. Now you have one ship, and roughly [forty-five] men.",
    SHOT((0, "giants", "out")), hud=H(522, 45, "eleven", dur=1.4),
    ann=[("big", "eleven", "11 SHIPS. GONE.", 300, CRIMSON, 120)], sfx=[("eleven", "braam")])

# CIRCE
add("On the next island lives [Circe], a goddess and a witch.", SHOT((0, "circe", "in"), fx=["magic"]), hud=H(45),
    ann=[("lt", "Circe", "CIRCE", "GODDESS · WITCH")], sfx=[("Circe", "chime")])
add("She invites half your crew in for dinner, and turns them into {pigs}. Actual pigs.", SHOT((0, "circe", "punch"), ("pigs", "pigs", "in"), fx=["magic"]),
    hud=H(45), sfx=[("pigs", "hit")])
add("You march in to save them, but on the way the god [Hermes] stops you and hands you a magic herb that protects you from her spells.",
    SHOT((0, "hermes", "in"), fx=["magic"]), hud=H(45), ann=[("lt", "Hermes", "HERMES", "MESSENGER OF THE GODS")])
add("Her potion doesn't work on you. She's so impressed that she turns your men back, younger and better looking than before.",
    SHOT((0, "circe", "left"), fx=["magic"]), hud=H(45))
add("And then you stay with her for a [whole year]. Your crew finally has to remind you that you have a wife.",
    SHOT((0, "circe", "out")), hud=H(45), ann=[("year", "whole", "1 YEAR")], sfx=[("whole", "tick")])

# UNDERWORLD
add("To find your way home, Circe says you must do something no living man does. Sail to the edge of the world, and talk to the {dead}.",
    SHOT((0, "underworld", "in"), fx=["fog"]), hud=H(45), sfx=[("dead", "braam")])
add("There, the prophet [Tiresias] warns you about the cattle of the sun god. {Do not touch them}.", SHOT((0, "underworld", "punch"), fx=["fog"]),
    hud=H(45), ann=[("lt", "Tiresias", "TIRESIAS", "BLIND PROPHET"), ("big", "touch", "DO NOT TOUCH THEM", 300, CRIMSON, 100)])
add("And then you see your mother. You didn't even know she had died.", SHOT((0, "mother", "in"), fx=["fog"]), hud=H(45), sfx=[(0.0, "heart")])
add("She tells you she died of grief, waiting for you to come home.", SHOT((0, "mother", "slow"), fx=["fog", "sepia"]), hud=H(45))
add("You try to hug her three times. Three times, she slips through your arms like smoke.", SHOT((0, "mother", "punch"), fx=["fog"]), hud=H(45))

# SIRENS
add("Next come the [Sirens].", MAP(9), hud=H(45), sfx=[(0.0, "swish")])
add("Their song is so beautiful that sailors steer straight into the rocks just to hear more.", SHOT((0, "sirens", "in"), fx=["magic"]), hud=H(45))
add("So you plug your crew's ears with beeswax and have them tie you to the mast.", SHOT((0, "hero_mast", "in")), hud=H(45))
add("You tell them, no matter what I say, {do not untie me}.", SHOT((0, "hero_mast", "punch")), hud=H(45),
    ann=[("big", "untie", "DO NOT UNTIE ME", 300, GOLD_L, 100)])
add("When the song starts, you beg. You scream. You order them to let you go. They just tie the ropes [tighter].",
    SHOT((0, "sirens", "punch"), ("tighter", "hero_mast", "in"), fx=["magic"]), hud=H(45), shake="scream", sfx=[("scream", "hit")])
add("You become one of the only men to ever hear the Sirens and [live].", SHOT((0, "sirens", "out")), hud=H(45), sfx=[("live", "chime")])

# SCYLLA
add("Then you have to choose between two monsters.", MAP(10), hud=H(45), sfx=[(0.0, "swish")])
add("On one side, [Charybdis], a whirlpool that swallows entire ships. On the other side, [Scylla], a monster with six heads on long necks.",
    SHOT((0, "scylla", "right"), ("Scylla", "scylla", "punch")), hud=H(45),
    ann=[("chip", "Charybdis", 1300, 150, "CHARYBDIS · LOSE EVERYONE"), ("chip", "Scylla", 90, 150, "SCYLLA · LOSE SIX")])
add("You choose [Scylla]. Lose six men instead of everyone. You keep this plan to yourself.",
    CHOICE("scylla", "SCYLLA|LOSE 6 MEN", "CHARYBDIS|RISK EVERYONE", q="WOULD YOU TELL YOUR CREW?", tkw="keep"), hud=H(45))
add("As you row past, six heads drop down, and six of your men are lifted into the air, screaming your {name}.",
    SHOT((0, "scylla", "punch")), hud=H(45, 39, "lifted"), bw="lifted", shake="lifted", sfx=[("lifted", "hit"), ("name", "braam")])

# SUN CATTLE
add("Finally, you land on the island of the sun god. The cattle Tiresias warned you about are right there.", SHOT((0, "cattle", "in"), fx=["dust"]),
    hud=H(39))
add("You make your men swear not to touch them. Then the wind dies, and you're stuck there for [a month].", SHOT((0, "cattle", "left")), hud=H(39),
    ann=[("year", "month", "1 MONTH")])
add("The food runs out. And while you're asleep, your crew kills the cattle and eats them.", SHOT((0, "cattle", "punch")), hud=H(39),
    sfx=[("eats", "hit")])
add("When you sail away, Zeus sends a {thunderbolt}. The ship is torn apart.", SHOT((0, "thunder", "in"), fx=["rain", "lightning"]),
    hud=H(39), bw="thunderbolt", shake="thunderbolt", sfx=[("thunderbolt", "hit"), ("thunderbolt", "braam")])
add("Every single man {drowns}. Except [you].", SHOT((0, "hero_alone", "in"), fx=["rain"]), hud=H(39, 0, "drowns", dur=1.6),
    sfx=[("drowns", "braam")], pause=0.6)

# CALYPSO
add("You wash up on the island of [Calypso], a nymph who falls in love with you.", MAP(12), hud=H(0), sfx=[(0.0, "swish")])
add("She keeps you there for [seven years]. And she offers you something no human would turn down.", SHOT((0, "calypso", "in")), hud=H(0),
    ann=[("year", "seven", "7 YEARS")])
add("Stay with me, and you will never grow old, and {never die}.", CHOICE("calypso", "LIVE FOREVER|WITH A GODDESS", "GO HOME|AND GROW OLD",
    q="WHICH WOULD YOU PICK?", tkw="never die"), hud=H(0), sfx=[("never die", "braam")], pause=0.8)
add("You say [no]. Every day, you sit on the beach and cry, looking out at the sea, toward home.", SHOT((0, "calypso", "slow")), hud=H(0))
add("Finally, the gods order her to let you go. You build a raft. Poseidon {smashes} it.", SHOT((0, "raft", "in"), fx=["rain", "lightning"]),
    hud=H(0), shake="smashes", sfx=[("smashes", "hit")])
add("You swim for two days until you wash up, half dead, on an island of friendly sailors, who finally take you home.", MAP(14, "HOME"),
    hud=H(0))

# HOME
add("Twenty years after you left, you wake up on a beach in [Ithaca].", SHOT((0, "ithaca", "in"), fx=["dust"]), hud=H(0),
    ann=[("year", "Twenty", "20 YEARS")], sfx=[("Ithaca", "chime")])
add("And the curse comes true. Your house is full of men.", SHOT((0, "suitors", "in")), hud=H(0), sfx=[("curse", "braam")])
add("[One hundred and eight] suitors, eating your food, drinking your wine, and demanding that your wife marry one of them, because surely you must be dead by now.",
    SHOT((0, "suitors", "left")), ann=[("big", "hundred", "108 SUITORS", 300, CRIMSON, 120)], sfx=[("hundred", "hit")])
add("So the goddess Athena disguises you as an old [beggar]. Nobody recognises you.", SHOT((0, "beggar", "in"), fx=["dust"]))
add("Except your dog, [Argos].", SHOT((0, "argos", "in")), ann=[("lt", "Argos", "ARGOS", "YOUR DOG")])
add("Old and lying on a pile of dung, he hears your voice, wags his tail, and dies.", SHOT((0, "argos", "punch"), fx=["sepia"]), pause=0.6)
add("Then your old nurse washes your feet, and sees the {scar}.", SHOT((0, "nurse", "in"), ("scar", "scar", "punch")), sfx=[("scar", "braam")])
add("The boar scar from when you were a boy.", SHOT((0, "boar", "slow"), fx=["sepia"]), ann=[("chip", 0.2, 90, 150, "FLASHBACK")])
add("She almost shouts. You grab her by the throat and tell her to keep [quiet].", SHOT((0, "nurse", "punch")), shake="grab", sfx=[("grab", "hit")])

# BOW
add("The next day, Penelope announces a contest.", SHOT((0, "suitors", "out")))
add("Whoever can string your old bow and shoot an arrow through [twelve axe heads], she will marry.", SHOT((0, "axes", "in")),
    ann=[("chip", "twelve", 90, 150, "STRING THE BOW + 12 AXE HEADS")])
add("One by one, the suitors try. None of them can even bend it.", SHOT((0, "suitors", "punch")))
add("Then the old beggar asks for a turn. They laugh at him.", SHOT((0, "bow", "slow")))
add("He strings the bow like it's {nothing}.", SHOT((0, "bow", "punch")), sfx=[("nothing", "hit")])
add("He shoots an arrow clean through all {twelve axes}.", SHOT((0, "axes", "punch")), bw="twelve", sfx=[("twelve", "hit"), ("twelve", "braam")])
add("And then he turns the bow on {them}.", SHOT((0, "hallfight", "in")), shake="them", sfx=[("them", "braam")])
add("With your son and two loyal servants beside you, you kill all one hundred and eight.", SHOT((0, "hallfight", "punch")))
add("You are [home].", SHOT((0, "reunion", "in"), fx=["glow"]), sfx=[("home", "chime")], pause=1.0)

# SOURCES + END
add("So, how much of this actually happened?", SHOT((0, "ruins", "in")), sfx=[(0.0, "swish")])
add("The Cyclops, the witch, and the six-headed monster all come from Homer's poem, the Odyssey, composed around two thousand seven hundred years ago. The fake madness comes from later writers.",
    SOURCES)
add("Troy was a real city. Archaeologists found it in modern Turkey, and it was destroyed around 1180 BC. But there is no proof that Odysseus ever lived. Even Ithaca is debated.",
    SOURCES)
add("But maybe that's not the point. Six hundred men followed you to war. Every one of them died along the way.", SHOT((0, "fleet", "slow")),
    hud=H(600, 0, 2.0, dur=2.5))
add("And you still chose home over a goddess, over living forever, over everything.", SHOT((0, "calypso", "slow")))
add("Twenty years, for one house, on one rocky island.", SHOT((0, "ithaca", "out"), fx=["dust"]))
add("So, would you have done the same? Tell me in the [comments]. And next time, you'll be born as a [Spartan], where childhood ends at age seven.",
    END, clips={"a": C(HERO, 0.0, 0.6)}, pause=2.5, sfx=[("Spartan", "braam")])

# ------------------------------------------------------------------ voiceover alignment
def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def apply_vo():
    import json, wave, difflib
    global WORK
    WORK = WORK + "_vo"
    tw_ = json.load(open(f"{VO_DIR}/words.json"))
    with wave.open(f"{VO_DIR}/vo44.wav") as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    sw, owner = [], []
    for i, b in enumerate(B):
        for w in lib.parse(b["text"]):
            sw.append(w["w"]); owner.append(i)
    a_ = [_norm(w) for w in sw]; b_ = [_norm(w[0]) for w in tw_]
    t = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            t[blk.a + k] = (tw_[blk.b + k][1], tw_[blk.b + k][2])
    known = [k for k in range(len(t)) if t[k]]
    print(f"aligned {len(known)}/{len(sw)} words")
    end_audio = len(audio) / lib.SR
    for k in range(len(t)):
        if t[k] is None:
            prv = max([j for j in known if j < k], default=None); nxt = min([j for j in known if j > k], default=None)
            t0 = t[prv][1] if prv is not None else 0.0
            t1 = t[nxt][0] if nxt is not None else end_audio
            n = (nxt if nxt is not None else len(t)) - (prv if prv is not None else -1)
            pos = k - (prv if prv is not None else -1)
            t[k] = (t0 + (t1 - t0) * (pos - 1) / n, t0 + (t1 - t0) * pos / n)
    starts = [max(0.0, t[[k for k in range(len(sw)) if owner[k] == i][0]][0] - 0.12) for i in range(len(B))]
    starts[0] = 0.0
    for i, b in enumerate(B):
        s0 = starts[i]; s1 = starts[i + 1] if i + 1 < len(B) else end_audio
        b["audio"] = audio[int(s0 * lib.SR):int(s1 * lib.SR)].copy()
        b["wt"] = [(t[k][0] - s0, t[k][1] - s0) for k in range(len(sw)) if owner[k] == i]
        b["lead"] = 0.0
        b["pause"] = 2.5 if i == len(B) - 1 else 0.0

# ------------------------------------------------------------------ CLI
def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "audio"
    if mode == "prep":
        return prep()
    if "--vo" in sys.argv:
        apply_vo()
    os.makedirs(WORK, exist_ok=True)
    if mode == "audio":
        total, nf = noir.build(B, None, WORK, MODEL, audio_only=True, length_scale=1.05)
        print(f"total {total:.1f}s frames {nf} beats {len(B)}")
    elif mode == "range":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        noir.build(B, f"{WORK}/part_{a:05d}.mp4", WORK, MODEL, scale=1, crf=19, frames=(a, b), video_only=True, length_scale=1.05)
        print("part done", a, b)
    elif mode == "mux":
        files = sorted(glob.glob(f"{WORK}/part_*.mp4"))
        lst = f"{WORK}/list.txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
        out = os.path.join(FINAL, "Odysseus_EP01_" + ("VO" if "--vo" in sys.argv else "placeholder") + "_1080p.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{WORK}/mix.wav",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("muxed", out)
    elif mode == "beats":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        noir.build(B[a:b], f"{WORK}/test_{a}_{b}.mp4", WORK + "_t", MODEL, preview=int(sys.argv[4]) if len(sys.argv) > 4 else 24,
                   length_scale=1.05)

if __name__ == "__main__":
    main()
