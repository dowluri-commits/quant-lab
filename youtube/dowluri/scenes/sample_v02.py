"""DOWLURI sample: 'What If You Were Born as Odysseus?' cold open (~25 s).
python3 sample_v01.py   -> ../final/odysseus_sample_v02.mp4 (1080p)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from vox import *
import noir
noir.STYLE["vignette"] = 0.3

def sky(c, stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for pos, col in stops: g.add_color_stop_rgb(pos, *col)
    c.set_source(g); c.rectangle(-300, -300, W + 600, H + 600); c.fill()

S = "/tmp/claude-0/s/176501027019/scratchpad"
WORK = f"{S}/ody_work2"
MODEL = f"{S}/tts/ryan/en-us-ryan-high.onnx"
CAVE = f"{S}/cave2/cave.mp4"
OUT = os.path.join(HERE, "..", "final", "odysseus_sample_v02.mp4")
SEA = (0.02, 0.05, 0.10)

def crew_counter(c, v, p=1.0, slam=0.0):
    if p <= 0:
        return
    x, y, w, h = 1430, 44, 440, 170
    with pop(c, x + w / 2, y + h / 2, p):
        rrect(c, x, y, w, h, 14); rgb(c, (0.02, 0.03, 0.05), 0.85); c.fill_preserve(); st(c, 2, GOLD, 0.9)
        tx(c, "CREW LEFT ALIVE", x + w / 2, y + 34, 22, "Montserrat", col=GOLD, bold=True, track=6)
        col = CRIMSON if slam > 0 else CREAM
        gtx(c, f"{int(round(v))}", x + w / 2, y + 104, 96, "Bebas Neue", col=col, glow=1.0 + 2.5 * (slam > 0) * (1 - clamp(slam)), track=3)
        tx(c, "estimate", x + w / 2, y + 150, 16, "Montserrat", col=STEEL, track=4)

def H_crew(v0, v1=None, at=None, first=False):
    def h(c, t, d, ev):
        p = prog(t, 0.3, 0.4) if first else 1.0
        if v1 is None:
            crew_counter(c, v0, p)
        else:
            k = ev.at(at) if isinstance(at, str) else at
            crew_counter(c, lerp(v0, v1, ease_out(prog(t, k, 0.6))), p, slam=prog(t, k, 0.8) if t >= k else 0)
    return h

def s_ithaca(c, t, d, ev):
    sky(c, [(0, (0.06, 0.10, 0.24)), (1, (0.13, 0.17, 0.36))]); noir.starfield(c, t, drift=t * 5)
    z = ease_io(prog(t, 0.2, d - 0.6))
    R = lerp(380, 9000, z ** 2.2)
    noir.globe(c, 960, 520, R, lerp(-10, 20.7, ease_out(prog(t, 0, 1.2))), lerp(20, 38.4, ease_out(prog(t, 0, 1.2))), t, hl="GRC", hl_a=1.0)
    p = prog(t, ev.at("Ithaca"), 0.4)
    if p > 0:
        r = 14 + 40 * (1 - ease_out(p))
        circle(c, 960, 520, r); st(c, 4, GOLD_L, p)
        circle(c, 960, 520, 8); rgb(c, GOLD_L, p); c.fill()
        chip(c, 1000, 450, "ITHACA", p, size=34)

def ship(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    poly(c, [(-60, 0), (60, 0), (42, 26), (-42, 26)], close=True); rgb(c, (0.05, 0.05, 0.07), a); c.fill_preserve(); st(c, 3, CREAM, a)
    c.move_to(0, 0); c.line_to(0, -90); st(c, 3, CREAM, a)
    poly(c, [(4, -84), (46, -40), (4, -12)], close=True); rgb(c, GOLD, 0.85 * a); c.fill_preserve(); st(c, 2.5, CREAM, a)
    c.restore()

def s_fleet(c, t, d, ev):
    sky(c, [(0, (0.18, 0.30, 0.58)), (0.42, (0.62, 0.50, 0.62)), (0.5, (0.98, 0.66, 0.42)), (0.501, (0.12, 0.34, 0.55)), (1, (0.05, 0.18, 0.34))])
    circle(c, 1700, 500, 60); rgb(c, (1.0, 0.86, 0.55)); c.fill()
    c.rectangle(0, 540, W, 4); rgb(c, (1, 0.8, 0.5), 0.5); c.fill()
    for i in range(12):
        row, col = divmod(i, 6)
        x = 300 + col * 240 + row * 110 + 25 * math.sin(t * 1.3 + i)
        y = 560 + row * 170 + 6 * math.sin(t * 2 + i)
        p = prog(t, ev.at("twelve") - 0.1 + i * 0.06, 0.3)
        if p > 0:
            with pop(c, x, y, p):
                ship(c, x, y, 0.9 + 0.25 * row)
    for k in range(5):
        y = 640 + k * 90
        c.move_to(0, y + 8 * math.sin(t * 1.5 + k)); c.curve_to(640, y - 18, 1280, y + 18, W, y)
        st(c, 2, (0.6, 0.8, 1.0), 0.3)
    chip(c, 90, 380, "12 SHIPS (HOMER)", prog(t, ev.at("twelve"), 0.4), size=30)

def s_cave(c, t, d, ev):
    cl = getattr(ev, "clips", {}).get("a")
    footage(c, cl, 0, 0, W, H, zoom=1.0, style="rect", shadow=False)

def s_eye(c, t, d, ev):
    s_cave(c, t, d, ev)
    p = prog(t, ev.at("eye"), 0.5)
    if p > 0:
        g = cairo.RadialGradient(960, 470, 20, 960, 470, 700)
        g.add_color_stop_rgba(0, 1, 0.5, 0.1, 0.35 * p); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.paint()

def s_impact(c, t, d, ev):
    k = ev.at("Two")
    inv = 0 <= t - k < 0.45
    bg, ink = ((0.97, 0.96, 0.93), (0.02, 0.02, 0.03)) if inv else ((0.10, 0.15, 0.32), (0.9, 0.5, 0.15))
    rgb(c, bg); c.paint()
    import random
    rnd = random.Random(int(t * 12))
    for i in range(70):  # manga speed lines
        a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(260, 420)
        c.move_to(960 + r0 * math.cos(a), 470 + r0 * math.sin(a)); c.line_to(960 + 1400 * math.cos(a), 470 + 1400 * math.sin(a))
        st(c, rnd.uniform(2, 9), ink if inv else (0.25, 0.35, 0.6), 0.9 if inv else 0.35)
    # giant eye
    c.save(); c.translate(960, 470); c.scale(1.0, 0.62)
    circle(c, 0, 0, 230); rgb(c, ink if inv else (0.95, 0.55, 0.15)); c.fill()
    c.restore()
    c.save(); c.translate(960, 470); c.scale(0.42, 1.0)
    circle(c, 0, 0, 120); rgb(c, bg if inv else (0.02, 0.02, 0.03)); c.fill()
    c.restore()
    with pop(c, 960, 790, prog(t, k, 0.25)):
        gtx(c, "TWO AT A TIME.", 960, 790, 96, "Bebas Neue", col=ink if inv else CRIMSON, track=6, glow=0 if inv else 1.2)

def s_title(c, t, d, ev):
    sky(c, [(0, (0.10, 0.17, 0.36)), (1, (0.22, 0.16, 0.34))])
    g = cairo.RadialGradient(960, 470, 50, 960, 470, 800); g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint(); noir.dust(c, t, 0.7, col=GOLD_L)
    tx(c, "WHAT IF YOU WERE BORN AS", 960, 330, 40, "Montserrat", col=CREAM, bold=True, track=12, alpha=prog(t, 0.1, 0.5))
    with pop(c, 960, 470, prog(t, ev.at("Odysseus"), 0.5)):
        gtx(c, "ODYSSEUS", 960, 470, 230, "Bebas Neue", col=GOLD_L, track=14, glow=1.6)
    p = prog(t, ev.at("twenty"), 0.4)
    if p > 0:
        c.rectangle(560, 640, 800 * ease_out(p), 4); rgb(c, CRIMSON); c.fill()
        tx(c, "20 YEARS TO GET HOME", 960, 710, 56, "Bebas Neue", col=CRIMSON, track=10, alpha=p)

def clip(start, speed=1.0):
    return {"a": dict(path=CAVE, grade="eq=brightness=0.07:saturation=1.3:contrast=1.08", start=start, speed=speed)}

BEATS = [
    dict(text="You are born a prince, on a rocky island called [Ithaca].", scene=s_ithaca, lead=0.3,
         sfx=[(0.0, "riser"), ("Ithaca", "chime")]),
    dict(text="Thirty years later, you sail to war, with [twelve] ships, and around [six hundred] men.", scene=s_fleet,
         hud=H_crew(600, first=True), sfx=[("twelve", "hit"), ("six", "tick")]),
    dict(text="On the way home, you walk into the wrong cave.", scene=s_cave, clips=clip(0.0, 1.0), hud=H_crew(600),
         sfx=[(0.0, "heart")]),
    dict(text="And inside, something opens one giant {eye}.", scene=s_eye, clips=clip(3.0, 0.45), hud=H_crew(600),
         sfx=[("eye", "braam")]),
    dict(text="He eats your men. {Two} at a time.", scene=s_impact, cut=True, hud=H_crew(600, 594, "Two"),
         sfx=[("Two", "hit"), ("Two", "braam")], pause=0.6),
    dict(text="This is your life, as [Odysseus]. And it takes {twenty} years, to get home.", scene=s_title,
         sfx=[("Odysseus", "hit"), ("twenty", "braam")], pause=1.5),
]

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    noir.build(BEATS, OUT, WORK, MODEL, scale=1, crf=19, length_scale=1.05, preview=45 if "--pv" in sys.argv else None)
    print("wrote", OUT)
