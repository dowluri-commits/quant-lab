"""EP01 sample — the cold open (~50s). Run: python3 youtube/ep01-dentist/sample.py"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from lib import *

FLOOR = 840
SIGN = "MILLER FAMILY DENTAL"

# ------------------------------------------------------------------ scenes
def s_jake(c, t, d, ev):
    rays(c, 960, 560, prog(t, 0, 0.5), col=ORANGE, spin=t * 0.25)
    p = prog(t, 0, 0.35)
    with pop(c, 960, FLOOR - 160, p):
        w = 150 + 22 * math.sin(t * 9)
        stick(c, 960, FLOOR, 2.3, arms=(-20, -10, 140, w), face="smile")
    pj = prog(t, ev.at("Jake"), 0.3)
    burst(c, 1330, 360, 90, 220, prog(t, ev.at("Jake"), 0.45), col=ORANGE)
    with pop(c, 1330, 360, pj):
        rrect(c, 1180, 310, 300, 100, 18); fill_stroke(c, ORANGE, 6)
        text(c, "JAKE", 1330, 360, 76, col=WHITE)
        poly(c, [(1200, 400), (1090, 480)]); stroke(c, 7, ORANGE)
    with pop(c, 1330, 450, prog(t, ev.at("Jake") + 0.25, 0.3)):
        text(c, "age 34 · makes $72K", 1330, 455, 40, "Patrick Hand", col=GREYT)

def s_walk_in(c, t, d, ev):
    door = storefront(c, 1300, FLOOR, 820, 560, SIGN)
    wp = ease_io(clamp(t / (d - 0.45)))
    x = lerp(220, door[0] - 10, wp)
    ph = t * 9
    alpha = 1 - prog(t, d - 0.6, 0.35)
    faded(c, alpha, lambda: stick(c, x, FLOOR, 1.6, arms=walk_arms(ph), legs=walk_legs(ph), face="smile", look=1))
    bubble(c, 470, 300, "Just a cleaning :)", size=48, p=prog(t, ev.at("simple"), 0.3) * (1 - prog(t, d - 0.5, 0.2)))

def s_receipt(c, t, d, ev):
    ts = ev.at("this")
    shock = t > ts
    rays(c, 1050, 600, prog(t, ts, 0.3), col=RED, spin=t * 0.4)
    _, eR = stick(c, 640, FLOOR, 1.9, arms=(-20, -10, 75, 80), face="o" if shock else "smile")
    hx, hy = eR
    L = 400 * ease_out(prog(t, 0.25, 1.2)) + (40 * math.sin(t * 3) if t > 1.5 else 0)
    if L > 2:
        c.rectangle(hx, hy - 10, 160, L)
        fill_stroke(c, WHITE, 5)
        for i in range(int(L // 36)):
            yy = hy + 18 + i * 36
            poly(c, [(hx + 18, yy), (hx + 18 + (60 + (i * 37) % 50), yy)]); stroke(c, 4, (0.6, 0.6, 0.6))
            text(c, "$", hx + 135, yy, 26, col=RED)
    if shock:
        for i, (sx, sy) in enumerate([(560, 300), (720, 290)]):
            with pop(c, sx, sy, prog(t, ts + 0.05 * i, 0.2)):
                text(c, "!", sx, sy - 6 * abs(math.sin(t * 12)), 90, col=RED)

def h_receipt(c, t, d, ev):
    ts = ev.at("this")
    v = 4200 * ease_out(prog(t, ts, 0.7))
    counter(c, v, prog(t, ts - 0.1, 0.3), slam=prog(t, ts + 0.7, 0.25))
    burst(c, 1680, 125, 150, 320, prog(t, ts + 0.7, 0.5), col=RED)

def h_bill(c, t, d, ev):
    counter(c, 4200)

def s_items(c, t, d, ev):
    x0, y0, w, h = 560, 70, 800, 700
    with pop(c, 960, 430, prog(t, 0, 0.3)):
        c.save(); c.translate(8, 10)
        rrect(c, x0, y0, w, h, 4); rgb(c, INK, 0.08); c.fill(); c.restore()
        c.move_to(x0, y0); c.line_to(x0 + w, y0); c.line_to(x0 + w, y0 + h)
        for i in range(16, -1, -1):
            c.line_to(x0 + w * i / 16, y0 + h + (0 if i % 2 else 20))
        c.close_path()
        fill_stroke(c, WHITE, 5)
        text(c, SIGN, 960, y0 + 62, 46, col=BLUE)
        text(c, "TREATMENT PLAN", 960, y0 + 118, 36, "Crimson Text", col=GREYT)
        poly(c, [(x0 + 40, y0 + 155), (x0 + w - 40, y0 + 155)]); stroke(c, 3, (0.75, 0.75, 0.75))
        items = [("crowns", "Crown  x2", "$2,600"), ("deep", "Deep cleaning", "$1,100"),
                 ("watch", "Filling  (URGENT)", "$500")]
        for i, (kw, name, price) in enumerate(items):
            p = prog(t, ev.at(kw), 0.3)
            if p <= 0:
                continue
            yy = y0 + 230 + i * 115
            c.save(); c.translate(lerp(-60, 0, ease_out(p)), 0)
            faded(c, p, lambda: text(c, name, x0 + 50, yy, 60, "Patrick Hand", anchor="l"))
            c.restore()
            with pop(c, x0 + w - 150, yy, p):
                tag(c, x0 + w - 150, yy, price, col=(1.0, 0.86, 0.84), tcol=RED, size=46)
        pt = prog(t, ev.at("today"), 0.3)
        if pt > 0:
            poly(c, [(x0 + 40, y0 + 575), (x0 + w - 40, y0 + 575)]); stroke(c, 3, (0.75, 0.75, 0.75))
            text(c, "TOTAL", x0 + 50, y0 + 635, 60, anchor="l")
            text(c, "$4,200", x0 + w - 50, y0 + 635, 76, col=RED, anchor="r")
    stamp(c, 1430, 700, "TODAY!", p=prog(t, ev.at("today"), 0.25), angle=-14, size=90)

def s_nothing(c, t, d, ev):
    tn = ev.at("Nothing")
    stick(c, 700, FLOOR, 2.0, arms=(-55, -130, 55, 130), face="flat")
    qy = 200 + 10 * math.sin(t * 5)
    with pop(c, 700, qy, prog(t, 0.2, 0.3)):
        text(c, "?", 700, qy, 170, col=RED)
    with pop(c, 1280, 500, prog(t, 0.1, 0.35)):
        tooth(c, 1280, 500, 3.0, face="smile")
        for i, (sx, sy) in enumerate([(1110, 300), (1460, 340), (1460, 660)]):
            k = 0.6 + 0.4 * math.sin(t * 6 + i * 2)
            c.save(); c.translate(sx, sy); c.scale(k, k)
            poly(c, [(0, -30), (7, -7), (30, 0), (7, 7), (0, 30), (-7, 7), (-30, 0), (-7, -7)], True)
            rgb(c, YELLOW); c.fill(); c.restore()
    burst(c, 1280, 790, 100, 260, prog(t, tn, 0.45), col=GREEN)
    with pop(c, 1280, 790, prog(t, tn, 0.3)):
        rrect(c, 1080, 745, 400, 92, 16); fill_stroke(c, WHITE, 6, GREEN)
        text(c, "PAIN: 0 / 10", 1280, 791, 58, col=GREEN)

def o_wait(c, t, d, ev):
    """Pattern interrupt: 'Here's the strange part' — red-tinted freeze + WAIT."""
    p = prog(t, 0, 0.15) * (1 - prog(t, ev.at("Nothing") - 0.15, 0.2))
    if p <= 0:
        return
    rgb(c, (0.1, 0.02, 0.02), 0.35 * p); c.paint()
    stamp(c, 960, 200, "WAIT.", col=WHITE, size=120, angle=-4, p=p)

def s_miller(c, t, d, ev):
    yrs = int(clamp(t / 2.4) * 12)
    fl = (t / 2.4 * 12) % 1 if t < 2.4 else 0
    calendar(c, 360, 430, 1.5, "YEAR", str(2014 + yrs), flip=fl)
    with pop(c, 360, 690, prog(t, 1.0, 0.3)):
        text(c, "12 YEARS", 360, 690, 70, col=RED)
    pm = prog(t, ev.at("Miller"), 0.35)
    burst(c, 1000, 560, 120, 300, prog(t, ev.at("Miller"), 0.45), col=BLUE)
    with pop(c, 1000, FLOOR - 160, pm):
        stick(c, 1000, FLOOR, 1.85, kind="doctor", arms=(-20, -10, 30, 60), face="smile")
    with pop(c, 1000, 170, pm):
        rrect(c, 840, 128, 320, 84, 16); fill_stroke(c, BLUE, 5)
        text(c, "DR. MILLER", 1000, 170, 52, col=WHITE)
    with pop(c, 1380, FLOOR - 140, prog(t, ev.at("Jake"), 0.35)):
        stick(c, 1380, FLOOR, 1.6, face="smile", look=-1)
    with pop(c, 1190, 290, prog(t, ev.at("chair"), 0.3)):
        text(c, "same chair · same jokes", 1190, 290, 50, "Patrick Hand", col=GREYT)
    with pop(c, 1640, 420, prog(t, ev.at("eighty"), 0.3)):
        tag(c, 1640, 420, "$80", col=(0.85, 0.95, 0.87), tcol=GREEN, size=72)
    burst(c, 1640, 420, 80, 200, prog(t, ev.at("eighty"), 0.4), col=GREEN)

def s_retire(c, t, d, ev):
    tsg = ev.at("sign")
    storefront(c, 760, FLOOR, 820, 560, SIGN, glow=prog(t, tsg, 0.4) * (0.6 + 0.4 * math.sin(t * 8)))
    tr = ev.at("retired")
    wp = ease_io(prog(t, tr - 0.2, 2.6))
    x = lerp(1300, 2150, wp)
    ph = t * 9
    stick(c, x, FLOOR, 1.6, kind="doctor", arms=(-20, -10, 150, 150 + 25 * math.sin(t * 9)),
          legs=walk_legs(ph) if 0 < wp < 1 else (-10, -4, 10, 4), face="smile")
    stamp(c, 1500, 330, "RETIRED", p=prog(t, tr, 0.25), angle=8, size=84)
    ps = prog(t, ev.at("same", after=tsg), 0.3)
    with pop(c, 760, 180, ps):
        rrect(c, 560, 130, 400, 100, 18); fill_stroke(c, WHITE, 6, GREEN)
        text(c, "SAME SIGN", 730, 180, 60, col=GREEN)
        check(c, 905, 180, 50)

def s_owner(c, t, d, ev):
    to = ev.at("owned")
    sl = ease_io(prog(t, 0.2, 1.2))
    with pop(c, 1380, FLOOR - 160, prog(t, to - 0.1, 0.4)):
        stick(c, 1380, FLOOR, 1.9, kind="suit", brief=True, arms=(-15, -5, 25, 15), face="smirk", look=-1)
    storefront(c, lerp(960, 640, sl), FLOOR, 820, 560, SIGN)
    stick(c, 160, FLOOR, 1.3, arms=(-50, -130, 50, 130), face="o", look=1)
    spotlight(c, 1380, 620, 290, prog(t, to - 0.1, 0.4))
    with pop(c, 1380, 250, prog(t, to + 0.2, 0.3)):
        text(c, "???", 1380, 250 + 6 * math.sin(t * 6), 130, col=YELLOW)

def s_wallst(c, t, d, ev):
    tw = ev.at("Wall")
    spotlight(c, 300, 620, 300, 1 - prog(t, 0.1, 0.6))
    stick(c, 300, FLOOR, 1.6, kind="suit", brief=True, arms=(-15, -5, 25, 15), face="smirk")
    if t < tw:
        with pop(c, 300, 270, prog(t, 0.05, 0.3)):
            tooth(c, 300, 270, 1.3, face=None)
            poly(c, [(230, 200), (370, 340)]); stroke(c, 14, RED)
            poly(c, [(370, 200), (230, 340)]); stroke(c, 14, RED)
    else:
        burst(c, 300, 270, 120, 280, prog(t, tw, 0.45), col=NAVY)
        with pop(c, 300, 270, prog(t, tw, 0.3)):
            rrect(c, 90, 222, 420, 96, 16); fill_stroke(c, NAVY, 5)
            text(c, "WALL STREET FIRM", 300, 270, 48, col=WHITE)
    pm = ease_out(prog(t, 0.2, 0.6))
    c.save(); c.translate(lerp(300, 0, pm), 0)
    tr = us_map(c, 600, 160, 21.5)
    c.restore()
    tb, te = ev.at("buying"), d - 0.5
    pts = us_points(60)
    for i, (lo, la) in enumerate(pts):
        x, y = tr(lo, la)
        pin(c, x, y, prog(t, lerp(tb, te, (i / len(pts)) ** 0.8), 0.35))
    with pop(c, 1260, 820, prog(t, ev.at("America"), 0.3)):
        rrect(c, 900, 780, 720, 84, 14); fill_stroke(c, RED, 5)
        text(c, "THOUSANDS OF DENTAL OFFICES", 1260, 822, 48, col=WHITE)

def s_playbook(c, t, d, ev):
    ys = lerp(1200, 0, ease_out(prog(t, 0, 0.6)))
    c.save(); c.translate(0, ys)
    c.save(); c.translate(10, 12); rrect(c, 210, 140, 1500, 640, 28); rgb(c, INK, 0.1); c.fill(); c.restore()
    rrect(c, 210, 140, 1500, 640, 28); fill_stroke(c, WHITE, 6)
    text(c, "The Playbook", 960, 225, 92, "Crimson Text")
    ts = ev.at("step")
    for i in range(5):
        bx = 280 + i * 280
        p = prog(t, ts + i * 0.16, 0.3) if t > 0.4 else 0
        with pop(c, bx + 120, 520, p):
            rrect(c, bx, 330, 240, 380, 20); fill_stroke(c, (0.95, 0.95, 0.97), 5)
            text(c, f"STEP {i + 1}", bx + 120, 385, 46, col=RED)
            lock(c, bx + 120, 560 + 6 * math.sin(t * 4 + i), 1.4)
    c.restore()

def s_questions(c, t, d, ev):
    tt = ev.at("three")
    rays(c, 960, 470, prog(t, 0, 0.6), col=BLUE, spin=t * 0.3)
    for i, x in enumerate((560, 960, 1360)):
        p = prog(t, 0.05 + i * 0.2, 0.4)
        if p <= 0:
            continue
        k = max(0.02, ease_back(p))
        bob = 8 * math.sin(t * 3 + i)
        c.save(); c.translate(x, 470 + bob); c.scale(k, k)
        c.save(); c.translate(10, 12); rrect(c, -150, -210, 300, 420, 24); rgb(c, INK, 0.12); c.fill(); c.restore()
        rrect(c, -150, -210, 300, 420, 24); fill_stroke(c, BLUE, 6)
        rrect(c, -124, -184, 248, 368, 14); stroke(c, 3, WHITE)
        text(c, "?", 0, -20, 220, col=WHITE)
        lock(c, 0, 140, 1.0)
        c.restore()
    stamp(c, 960, 800, "3 QUESTIONS", col=RED, size=90, angle=0, p=prog(t, ev.at("stop"), 0.3))
    with pop(c, 960, 140, prog(t, ev.at("stop") + 0.4, 0.3)):
        rrect(c, 700, 100, 520, 80, 40); fill_stroke(c, INK, 4)
        text(c, "UNLOCKS AT THE END", 960, 140, 44, col=YELLOW)

# ------------------------------------------------------------------ beats
BEATS = [
    dict(text="This is [Jake].", scene=s_jake, sfx=[(0.0, "pop"), ("Jake", "pop")],
         cam=[("Jake", 1.06, 1100, 500)]),
    dict(text="Jake went to the dentist for a simple [cleaning].", scene=s_walk_in,
         sfx=[("simple", "pop")]),
    dict(text="Thirty minutes later, he walked out with {this}.", scene=s_receipt, hud=h_receipt,
         sfx=[(0.25, "riser"), ("this", "ding"), ("this", "boom")],
         cam=[(0.0, 1.0, 960, 470), ("this", 1.12, 900, 520)]),
    dict(text="Two [crowns]. A [deep] cleaning. And a watch spot that suddenly needed treatment {today}.",
         scene=s_items, hud=h_bill, sfx=[("crowns", "pop"), ("deep", "pop"), ("watch", "pop"), ("today", "thud")],
         cam=[("crowns", 1.05, 960, 420), ("today", 1.12, 1100, 560)]),
    dict(text="Here's the strange part. {Nothing} hurt.", scene=s_nothing, hud=h_bill, overlay=o_wait,
         sfx=[(0.0, "scratch"), ("Nothing", "ding")], pause=0.45, cut=True,
         cam=[(0.0, 1.15, 760, 500), ("Nothing", 1.0, 960, 470)]),
    dict(text="For twelve years, Jake saw the same dentist. Doctor [Miller]. Same chair, same jokes, same [eighty] dollar bill.",
         scene=s_miller, sfx=[(i * 0.2, "tick") for i in range(12)] + [("Miller", "pop"), ("eighty", "ding")],
         cam=[("Miller", 1.08, 1100, 520), ("eighty", 1.1, 1300, 480)]),
    dict(text="But Doctor Miller {retired}. And the name on the [sign] stayed exactly the same.",
         scene=s_retire, sfx=[("retired", "thud"), ("sign", "ding")],
         cam=[("sign", 1.08, 760, 420)]),
    dict(text="What Jake didn't know, is who {owned} it now.", scene=s_owner,
         sfx=[(0.1, "riser"), ("owned", "boom")], pause=0.6,
         cam=[("owned", 1.15, 1300, 520)]),
    dict(text="Not a dentist. A [Wall Street] firm. One of the investment funds that has quietly been buying up dental offices all across {America}.",
         scene=s_wallst, sfx=[("Wall", "thud")] + [("buying", "pop")],
         cam=[(0.0, 1.12, 500, 520), ("Wall", 1.0, 960, 470)]),
    dict(text="Today, I'm going to show you their exact [playbook], step by step.", scene=s_playbook,
         sfx=[(0.0, "whoosh"), ("step", "pop")], cam=[("step", 1.04, 960, 500)]),
    dict(text="And at the end, the three questions that make it {stop} working on you.", scene=s_questions,
         sfx=[("three", "pop"), ("stop", "boom")], pause=1.0,
         cam=[("stop", 1.06, 960, 520)]),
]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    work = "/tmp/claude-0/s/176501027019/scratchpad/ep01"
    model = "/tmp/claude-0/s/176501027019/scratchpad/tts/en-us-lessac-medium.onnx"
    k4 = "--4k" in sys.argv
    out = os.path.join(here, "ep01_sample_4k.mp4" if k4 else "ep01_sample.mp4")
    dur = build(BEATS, out, work, model, preview_every=None if k4 else 40,
                scale=2 if k4 else 1, crf=17 if k4 else 20)
    print(f"done {dur:.1f}s -> {out}")
