"""DOWLURI sample v03: Odysseus cold open with Google Flow art + engine polish (~28 s).
python3 sample_v03.py  -> ../final/odysseus_sample_v03.mp4"""
import math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from vox import *
import noir
noir.STYLE["vignette"] = 0.35

S = "/tmp/claude-0/s/176501027019/scratchpad"
F = f"{S}/flow"
WORK = f"{S}/ody_work3"
MODEL = f"{S}/tts/ryan/en-us-ryan-high.onnx"
OUT = os.path.join(HERE, "..", "final", "odysseus_sample_v03.mp4")

def C(name, start=0.0, speed=1.0, grade="eq=contrast=1.05:saturation=1.08"):
    return dict(path=f"{F}/{name}.mp4", grade=grade, start=start, speed=speed)

# ---------------------------------------------------------------- HUD
def crew_counter(c, v, p=1.0, slam=0.0):
    if p <= 0:
        return
    x, y, w, h = 1450, 40, 420, 160
    with pop(c, x + w / 2, y + h / 2, p):
        rrect(c, x, y, w, h, 16); rgb(c, (0.03, 0.05, 0.09), 0.8); c.fill_preserve(); st(c, 2, GOLD, 0.9)
        tx(c, "CREW LEFT ALIVE", x + w / 2, y + 32, 22, "Montserrat", col=GOLD_L, bold=True, track=6)
        hot = slam > 0 and slam < 1
        gtx(c, f"{int(round(v))}", x + w / 2, y + 98, 92, "Bebas Neue", col=CRIMSON if slam > 0 else CREAM,
            glow=1.0 + 2.5 * hot * (1 - slam), track=3)
        tx(c, "estimate", x + w / 2, y + 142, 15, "Montserrat", col=STEEL, track=4)

def H_crew(v0, v1=None, at=None, first=False):
    def h(c, t, d, ev):
        p = prog(t, 0.25, 0.4) if first else 1.0
        if v1 is None:
            crew_counter(c, v0, p)
        else:
            k = ev.at(at)
            crew_counter(c, lerp(v0, v1, ease_out(prog(t, k, 0.6))), p, slam=prog(t, k, 0.9) if t >= k else 0)
    return h

# ---------------------------------------------------------------- shared
def plate(c, ev, name, z, pan=(0, 0)):
    footage(c, getattr(ev, "clips", {}).get(name), 0, 0, W, H, zoom=z, pan=pan, style="rect", shadow=False)

def motes(c, t, n=40, col=(1, 0.9, 0.7), a=0.5, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(0, W) + t * rnd.uniform(-20, 20)) % W
        y = (rnd.uniform(0, H) - t * rnd.uniform(10, 40)) % H
        r = rnd.uniform(1.5, 4); tw_ = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + i)
        circle(c, x, y, r); rgb(c, col, a * tw_); c.fill()

def rain(c, t, a=0.35):
    rnd = random.Random(11)
    for i in range(120):
        x = (rnd.uniform(-200, W) + t * 900) % (W + 200) - 100
        y = (rnd.uniform(0, H) + t * 2200 + i * 37) % H
        c.move_to(x, y); c.line_to(x - 14, y - 46); st(c, 1.6, (0.8, 0.9, 1.0), a)

# ---------------------------------------------------------------- scenes
def s_ithaca(c, t, d, ev):
    e = ease_io(t / d)
    plate(c, ev, "a", lerp(1.04, 1.20, e), (lerp(0.02, -0.04, e), lerp(0.0, 0.02, e)))
    motes(c, t, 30, a=0.35)
    lower_third(c, "ITHACA", "A SMALL ROCKY ISLAND · WESTERN GREECE", prog(t, ev.at("Ithaca"), 0.45), x=90, y=820)

def s_fleet(c, t, d, ev):
    e = ease_io(t / d)
    plate(c, ev, "a", lerp(1.22, 1.06, e), (lerp(-0.03, 0.0, e), lerp(0.03, 0.0, e)))
    chip(c, 90, 150, "12 SHIPS · HOMER", prog(t, ev.at("twelve"), 0.4), size=32)
    p = prog(t, ev.at("six"), 0.4)
    if p > 0:
        chip(c, 90, 225, "~50 MEN PER SHIP (ESTIMATE)", p, size=24)

def s_hero(c, t, d, ev):
    plate(c, ev, "a", lerp(1.0, 1.08, t / d))
    p = prog(t, ev.at("king"), 0.45)
    lower_third(c, "ODYSSEUS", "KING OF ITHACA", p, x=90, y=820)
    for i, (k, label) in enumerate((("Clever", "CLEVER"), ("stubborn", "STUBBORN"), ("kill", "VERY HARD TO KILL"))):
        q = prog(t, ev.at(k), 0.3)
        if q > 0:
            chip(c, 90, 250 + i * 80, label, q, size=30)

def s_cave(c, t, d, ev):
    e = ease_io(t / d)
    plate(c, ev, "a", lerp(1.02, 1.22, e), (0, lerp(0.0, 0.03, e)))
    motes(c, t, 25, col=(0.7, 0.85, 1.0), a=0.3)

EYE = (0.565, 0.33)
def s_eye(c, t, d, ev):
    k = ev.at("eye")
    z = lerp(1.22, 1.55, ease_out(clamp(t / max(k, 0.1)))) if t < k else lerp(1.55, 2.6, ease_out(prog(t, k, 0.35)))
    plate(c, ev, "a", z, (-(EYE[0] - 0.5) * z, -(EYE[1] - 0.5) * z))
    p = prog(t, k, 0.3)
    if p > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 9)
        g = cairo.RadialGradient(960, 540, 30, 960, 540, 900)
        g.add_color_stop_rgba(0, 1, 0.55, 0.15, 0.45 * p * pulse); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.paint()

def s_impact(c, t, d, ev):
    k = ev.at("Two")
    bw = 0 <= t - k < 0.5
    if bw:
        z = 1.9 + 0.3 * prog(t, k, 0.5)
        plate(c, ev, "b", z, (-(EYE[0] - 0.5) * z, -(EYE[1] - 0.5) * z))
        rnd = random.Random(int(t * 24))
        for i in range(80):
            a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(300, 480)
            c.move_to(960 + r0 * math.cos(a), 540 + r0 * math.sin(a)); c.line_to(960 + 1500 * math.cos(a), 540 + 1500 * math.sin(a))
            st(c, rnd.uniform(2, 10), (0, 0, 0), 0.85)
    else:
        z = 1.5 + 0.05 * math.sin(t * 3)
        plate(c, ev, "a", z, (-(EYE[0] - 0.5) * z, -(EYE[1] - 0.5) * z))
        rgb(c, (0.05, 0.0, 0.0), 0.35); c.paint()
    q = prog(t, k, 0.25)
    if q > 0:
        with pop(c, 960, 800, q):
            c.rectangle(-300, 735, W + 600, 130); rgb(c, (0, 0, 0), 0.55); c.fill()
            gtx(c, "TWO AT A TIME.", 960, 800, 100, "Bebas Neue", col=(1, 1, 1) if bw else CRIMSON, track=6, glow=0 if bw else 1.2)

def s_title(c, t, d, ev):
    plate(c, ev, "a", 1.12, (0, 0))
    rgb(c, (0.02, 0.04, 0.08), 0.55); c.paint()
    rain(c, t, 0.25)
    tx(c, "WHAT IF YOU WERE BORN AS", 960, 330, 40, "Montserrat", col=CREAM, bold=True, track=12, alpha=prog(t, 0.1, 0.5), shadow=0.8)
    with pop(c, 960, 470, prog(t, ev.at("Odysseus"), 0.5)):
        gtx(c, "ODYSSEUS", 960, 470, 230, "Bebas Neue", col=GOLD_L, track=14, glow=1.6)
    p = prog(t, ev.at("twenty"), 0.4)
    if p > 0:
        c.rectangle(560, 640, 800 * ease_out(p), 5); rgb(c, CRIMSON); c.fill()
        gtx(c, "20 YEARS TO GET HOME", 960, 710, 60, "Bebas Neue", col=(1, 0.35, 0.35), track=10, alpha=p, glow=0.8)

# ---------------------------------------------------------------- beats
BEATS = [
    dict(text="You are born a prince, on a rocky little island called [Ithaca].", scene=s_ithaca, clips={"a": C("ithaca")},
         lead=0.3, sfx=[(0.0, "riser"), ("Ithaca", "chime")]),
    dict(text="Thirty years later, you sail to war, with [twelve] ships, and around [six hundred] men.", scene=s_fleet,
         clips={"a": C("fleet")}, hud=H_crew(600, first=True), sfx=[("twelve", "hit"), ("six", "tick")]),
    dict(text="You are their [king]. Clever. Stubborn. And very hard to kill.", scene=s_hero, clips={"a": C("hero_clean")},
         hud=H_crew(600), sfx=[("king", "braam"), ("Clever", "tick"), ("Stubborn", "tick"), ("kill", "hit")]),
    dict(text="On the way home, you sail into the wrong cave.", scene=s_cave, clips={"a": C("cave")}, hud=H_crew(600),
         sfx=[(0.0, "heart")]),
    dict(text="And inside, something opens one giant {eye}.", scene=s_eye, clips={"a": C("cave")}, cut=True, hud=H_crew(600),
         sfx=[("eye", "braam")]),
    dict(text="He eats your men. {Two} at a time.", scene=s_impact, cut=True,
         clips={"a": C("cave"), "b": C("cave_bw", grade=None)}, hud=H_crew(600, 594, "Two"),
         sfx=[("Two", "hit"), ("Two", "braam")], pause=0.6),
    dict(text="This is your life, as [Odysseus]. And it takes {twenty} years, to get home.", scene=s_title,
         clips={"a": C("hero_clean", start=4.0, speed=0.5)}, sfx=[("Odysseus", "hit"), ("twenty", "braam")], pause=1.5),
]

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    noir.build(BEATS, OUT, WORK, MODEL, scale=1, crf=19, length_scale=1.05, preview=40 if "--pv" in sys.argv else None)
    print("wrote", OUT)
