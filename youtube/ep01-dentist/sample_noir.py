"""EP01 cold open — NOIR edition. Run: python3 youtube/ep01-dentist/sample_noir.py [--4k]"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from noir import *
from noir import _DUST

FLOOR = 830
SIGN = "MILLER FAMILY DENTAL"

# ------------------------------------------------------------------ scenes
def s_open(c, t, d, ev):
    bg_void(c, FLOOR)
    beam(c, 960, FLOOR, 140, 640, a=0.24 * ease_out(prog(t, 0.0, 0.5)), flicker=0.3 * (t < 0.35) * (math.sin(t * 60) > 0))
    dust(c, t, 0.9, xmin=640, xmax=1280)
    w = 150 + 22 * math.sin(t * 8)
    figure(c, 960, FLOOR, 2.2, arms=(-20, -10, 140, w) if t > 0.6 else (-20, -10, 20, 10), face="smile")
    pj = prog(t, ev.at("Jake"), 0.35)
    evidence_tag(c, 1430, 430, ["SUBJECT: JAKE", "AGE 34  ·  $72K / YR", "STATUS: PATIENT"], p=pj, angle=-5)
    if pj > 0:
        poly(c, [(1250, 450), (1060, 520)]); st(c, 2, CRIMSON, 0.8 * pj)

def o_casefile(c, t, d, ev):
    a = prog(t, 0.2, 0.3)
    tx(c, typed("CASE FILE  Nº 01", prog(t, 0.2, 0.8)), 80, 70, 30, "Special Elite", col=GOLD, anchor="l", alpha=a)
    tx(c, typed("THE DENTIST PLAYBOOK", prog(t, 0.6, 0.9)), 80, 112, 22, "Montserrat", col=STEEL, anchor="l",
       alpha=a, bold=True, track=5)

def s_street(c, t, d, ev):
    bg_void(c, FLOOR, 0)
    skyline(c, t, FLOOR)
    street(c, FLOOR)
    door = shop(c, 1280, FLOOR, 820, 560, SIGN, t=t)
    wp = ease_io(clamp(t / (d - 0.4)))
    x = lerp(200, door[0] - 10, wp)
    ph = t * 9
    alpha = 1 - prog(t, d - 0.55, 0.35)
    faded(c, alpha, lambda: figure(c, x, FLOOR, 1.55, arms=walk_arms(ph), legs=walk_legs(ph), face="smile", look=1))
    pb = prog(t, ev.at("simple"), 0.3) * (1 - prog(t, d - 0.5, 0.2))
    if pb > 0:
        with pop(c, 470, 330, pb):
            rrect(c, 300, 290, 340, 80, 40); rgb(c, (0.03, 0.035, 0.05), 0.85); c.fill_preserve(); st(c, 2, CREAM, 0.6)
            tx(c, "\u201cJust a cleaning.\u201d", 470, 330, 34, "Playfair Display", col=CREAM, italic=True)

def s_receipt(c, t, d, ev):
    ts = ev.at("this")
    bg_void(c, FLOOR)
    shock = t > ts
    beam(c, 700, FLOOR, 140, 700, a=0.2, col=(1, 0.95, 0.85) if not shock else (1, 0.55, 0.5))
    dust(c, t, 0.6, xmin=380, xmax=1020)
    _, eR = figure(c, 600, FLOOR, 1.9, arms=(-20, -10, 75, 80), face="o" if shock else "smile")
    hx, hy = eR
    L = 420 * ease_out(prog(t, 0.25, 1.3))
    if L > 2:
        g = cairo.RadialGradient(hx + 80, hy + L / 2, 10, hx + 80, hy + L / 2, 380)
        g.add_color_stop_rgba(0, 1, 0.97, 0.9, 0.18); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); circle(c, hx + 80, hy + L / 2, 380); c.fill()
        c.rectangle(hx, hy - 10, 165, L); rgb(c, PAPER); c.fill()
        for i in range(int(L // 36)):
            yy = hy + 18 + i * 36
            poly(c, [(hx + 18, yy), (hx + 18 + (60 + (i * 37) % 50), yy)]); st(c, 4, (0.55, 0.53, 0.5))
            tx(c, "$", hx + 138, yy, 26, "Bebas Neue", col=CRIMSON)
    if shock:
        g = cairo.RadialGradient(960, 500, 50, 960, 500, 1100)
        g.add_color_stop_rgba(0, 0.9, 0.1, 0.12, 0.0); g.add_color_stop_rgba(1, 0.6, 0.02, 0.05, 0.35 * prog(t, ts, 0.4))
        c.set_source(g); c.rectangle(-300, -300, W + 600, H + 600); c.fill()

def h_receipt(c, t, d, ev):
    ts = ev.at("this")
    hud_counter(c, 4200 * ease_out(prog(t, ts, 0.8)), prog(t, ts - 0.1, 0.3), slam=prog(t, ts + 0.8, 0.5))

def h_bill(c, t, d, ev):
    hud_counter(c, 4200)

def s_document(c, t, d, ev):
    bg_void(c, 0)
    g = cairo.RadialGradient(960, 380, 50, 960, 420, 900)  # desk lamp pool
    g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.20); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.paint()
    x0, y0, w, h = 570, 60, 780, 720
    c.save(); c.translate(960, 420); c.rotate(math.radians(-1.5)); c.translate(-960, -420)
    c.save(); c.translate(14, 18); c.rectangle(x0, y0, w, h); rgb(c, (0, 0, 0), 0.6); c.fill(); c.restore()
    c.rectangle(x0, y0, w, h)
    g = cairo.LinearGradient(x0, y0, x0 + w, y0 + h)
    g.add_color_stop_rgb(0, 0.95, 0.92, 0.85); g.add_color_stop_rgb(1, 0.85, 0.81, 0.73)
    c.set_source(g); c.fill()
    tx(c, SIGN, 960, y0 + 64, 44, "Bebas Neue", col=DARKINK, track=6)
    tx(c, "TREATMENT PLAN  —  PATIENT: JAKE", 960, y0 + 112, 24, "Special Elite", col=(0.35, 0.33, 0.3))
    poly(c, [(x0 + 40, y0 + 145), (x0 + w - 40, y0 + 145)]); st(c, 2, (0.5, 0.48, 0.45))
    items = [("crowns", "CROWN  x2", "$2,600"), ("deep", "DEEP CLEANING", "$1,100"), ("watch", "FILLING (URGENT)", "$500")]
    for i, (kw, name, price) in enumerate(items):
        k0 = ev.at(kw)
        p = prog(t, k0, 0.5)
        if p <= 0:
            continue
        yy = y0 + 220 + i * 110
        tx(c, typed(name, p), x0 + 50, yy, 40, "Special Elite", col=DARKINK, anchor="l")
        if p >= 1:
            tx(c, price, x0 + w - 60, yy, 52, "Bebas Neue", col=DARKINK, anchor="r")
            marker_ellipse(c, x0 + w - 110, yy, 92, 38, prog(t, k0 + 0.45, 0.4))
    pt = prog(t, ev.at("today"), 0.3)
    if pt > 0:
        poly(c, [(x0 + 40, y0 + 575), (x0 + w - 40, y0 + 575)]); st(c, 2, (0.5, 0.48, 0.45))
        tx(c, "TOTAL DUE TODAY", x0 + 50, y0 + 635, 34, "Special Elite", col=DARKINK, anchor="l")
        tx(c, "$4,200", x0 + w - 60, y0 + 635, 70, "Bebas Neue", col=CRIMSON, anchor="r")
    c.restore()
    stamp(c, 1420, 690, "DUE TODAY", p=prog(t, ev.at("today"), 0.25), angle=-12, size=78)

def s_strange(c, t, d, ev):
    bg_void(c, 0)
    tn = ev.at("Nothing")
    a = prog(t, 0.1, 0.4) * (1 - prog(t, tn - 0.3, 0.25))
    tx(c, "Here\u2019s the strange part.", 960, 470, 76, "Playfair Display", col=CREAM, alpha=a, italic=True)
    if t > tn - 0.1:
        xa = prog(t, tn - 0.1, 0.4)
        xray_tooth(c, 960, 430, 3.2, t, a=xa)
        for i in range(0, H, 6):
            c.rectangle(0, i, W, 2); rgb(c, NEON, 0.015 * xa); c.fill()
        with pop(c, 960, 720, prog(t, tn, 0.3)):
            gtx(c, "PAIN LEVEL  0 / 10", 960, 720, 54, "Bebas Neue", col=NEON, track=8)
        tx(c, "SCAN · UPPER LEFT MOLAR", 960, 790, 20, "Montserrat", col=NEON, alpha=0.7 * xa, bold=True, track=6)

def _inner_memory(c, w, h):
    g = cairo.RadialGradient(w * 0.5, h * 0.3, 20, w * 0.5, h * 0.4, w)
    g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.55); g.add_color_stop_rgba(1, 0.3, 0.18, 0.1, 0)
    c.set_source(g); c.paint()
    figure(c, w * 0.36, h - 20, 1.15, kind="doctor", arms=(-20, -10, 30, 60), face="smile")
    figure(c, w * 0.7, h - 20, 1.0, face="smile", look=-1)

def s_flashback(c, t, d, ev):
    bg_void(c, 0)
    g = cairo.RadialGradient(960, 450, 100, 960, 450, 1100)
    g.add_color_stop_rgba(0, 0.45, 0.3, 0.15, 0.35); g.add_color_stop_rgba(1, 0.2, 0.1, 0.05, 0)
    c.set_source(g); c.paint()
    dust(c, t, 0.7, col=(1, 0.8, 0.55))
    yrs = int(clamp(t / 2.4) * 12)
    for i in range(min(yrs, 12)):
        polaroid(c, 330 + (i % 3) * 6, 420 - i * 2, 230, 270, -8 + (i * 5) % 14,
                 lambda cc, w, h: None, caption=str(2014 + i), p=1)
    tx(c, str(2014 + min(yrs, 12)), 330, 720, 64, "Bebas Neue", col=GOLD_L, track=4)
    tx(c, "12 YEARS", 330, 780, 26, "Montserrat", col=GOLD, bold=True, track=8, alpha=prog(t, 1.2, 0.4))
    pm = prog(t, ev.at("dentist"), 0.45)
    polaroid(c, 1120, 430, 620, 640, 3, _inner_memory, caption="Dr. Miller & me", p=pm)
    if pm > 0:
        pe = prog(t, ev.at("eighty"), 0.5)
        if pe > 0:
            c.save(); c.translate(1340, 150); c.rotate(math.radians(8))
            gtx(c, typed("$80", pe * 1.5), 0, 0, 96, "Bebas Neue", col=GOLD_L, glow=1.2)
            c.restore()
        pc = prog(t, ev.at("chair"), 0.4)
        tx(c, "same chair · same jokes", 1120, 800, 30, "Playfair Display", col=CREAM, alpha=pc, italic=True)
    # sepia grade
    rgb(c, (0.55, 0.38, 0.2), 0.12); c.paint()

def s_retire(c, t, d, ev):
    bg_void(c, FLOOR, 0)
    skyline(c, t, FLOOR)
    street(c, FLOOR)
    tsg = ev.at("sign")
    sig = prog(t, tsg, 0.3)
    shop(c, 760, FLOOR, 820, 560, SIGN, t=t, neon_on=1.0)
    tr = ev.at("retired")
    wp = ease_io(prog(t, tr - 0.2, 2.8))
    x = lerp(1240, 2150, wp)
    ph = t * 9
    figure(c, x, FLOOR, 1.55, kind="doctor", arms=(-20, -10, 150, 150 + 25 * math.sin(t * 9)),
           legs=walk_legs(ph) if 0 < wp < 1 else (-10, -4, 10, 4), face="smile")
    stamp(c, 1480, 300, "RETIRED", p=prog(t, tr, 0.25), angle=7, size=80, col=CREAM)
    if sig > 0:
        poly(c, [(760, 170), (760, 230)]); st(c, 4, GOLD_L, sig)
        poly(c, [(745, 214), (760, 232), (775, 214)]); st(c, 4, GOLD_L, sig)
        gtx(c, "SAME NAME. NEW OWNER?", 760, 130, 52, "Bebas Neue", col=GOLD_L, alpha=sig, track=4)

def s_owner(c, t, d, ev):
    to = ev.at("owned")
    bg_void(c, FLOOR, 0)
    skyline(c, t, FLOOR, near=False)
    street(c, FLOOR)
    off = prog(t, 0.5, 0.6)  # lights die
    flick = 1 if t < 0.5 else (0 if off >= 1 else (1 if math.sin(t * 90) > 0.3 else 0))
    red = prog(t, to - 0.15, 0.5)
    with pop(c, 1340, 560, prog(t, to - 0.15, 0.45)):
        figure(c, 1340, FLOOR - 10, 2.15, kind="suit", brief=False, arms=(-12, -4, 12, 4), eyes_glow=prog(t, to, 0.4))
    shop(c, 760, FLOOR, 820, 560, SIGN, lit=flick * 1.0, neon_on=flick, t=t, red_back=red)
    figure(c, 230, FLOOR, 1.2, arms=(-50, -130, 50, 130), face="o", look=1)
    if red > 0:
        g = cairo.RadialGradient(1320, 300, 50, 1320, 300, 900)
        g.add_color_stop_rgba(0, 0.9, 0.1, 0.12, 0.18 * red); g.add_color_stop_rgba(1, 0.5, 0, 0, 0)
        c.set_source(g); c.paint()

def s_wallst(c, t, d, ev):
    tw_ = ev.at("Wall")
    bg_void(c, FLOOR, 0)
    skyline(c, t * 2, FLOOR)
    rgb(c, (0, 0, 0), 0.35); c.paint()
    beam(c, 760, FLOOR, 110, 560, a=0.22)
    dust(c, t, 0.8, xmin=480, xmax=1040)
    figure(c, 760, FLOOR, 2.0, kind="suit", brief=True, arms=(-15, -5, 25, 15), eyes_glow=1.0)
    if t < tw_:
        tx(c, "NOT A DENTIST.", 1330, 470, 92, "Bebas Neue", col=CREAM, alpha=prog(t, 0.05, 0.3), track=8)
    else:
        with pop(c, 1330, 470, prog(t, tw_, 0.3)):
            rrect(c, 1040, 405, 580, 130, 6); rgb(c, (0.02, 0.02, 0.03), 0.9); c.fill_preserve(); st(c, 2, GOLD)
            gtx(c, "WALL STREET FIRM", 1330, 470, 80, "Bebas Neue", col=GOLD_L, track=8, glow=0.9)
        tx(c, "PRIVATE EQUITY", 1330, 580, 26, "Montserrat", col=GOLD, bold=True, track=12, alpha=prog(t, tw_ + 0.3, 0.4))

def s_globe(c, t, d, ev):
    bg_void(c, 0)
    starfield(c, t, drift=t * 6)
    tb, ta = ev.at("buying"), ev.at("America")
    z = ease_io(prog(t, 0.6, max(1.0, tb + 0.4 - 0.6)))
    lon0 = lerp(-20 - t * 6, -97, ease_io(prog(t, 0.0, tb + 0.2)))
    lat0 = lerp(15, 38.5, ease_io(prog(t, 0.0, tb + 0.2)))
    R = lerp(360, 2250, z ** 1.6)
    cy = lerp(480, 570, z)
    pts = us_points(80, seed=5)
    te = d - 0.5
    ps = [prog(t, lerp(tb + 0.2, te, (i / len(pts)) ** 0.85), 0.4) for i in range(len(pts))]
    globe(c, 960, cy, R, lon0, lat0, t, hl="USA", hl_a=ease_out(prog(t, tb - 0.5, 0.8)),
          nodes=pts, node_p=ps, hub=(-74.0, 40.7))
    pa = prog(t, ta, 0.4)
    if pa > 0:
        rrect(c, 1270, 720, 560, 120, 8); rgb(c, (0.02, 0.02, 0.03), 0.8 * pa); c.fill()
        tx(c, "ACROSS AMERICA", 1550, 752, 22, "Montserrat", col=GOLD, bold=True, track=8, alpha=pa)
        gtx(c, "THOUSANDS OF OFFICES", 1550, 800, 54, "Bebas Neue", col=GOLD_L, track=4, alpha=pa)

def s_dossier(c, t, d, ev):
    bg_void(c, 0)
    g = cairo.RadialGradient(960, 420, 50, 960, 450, 900)
    g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.16); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    ys = lerp(900, 0, ease_out(prog(t, 0, 0.7)))
    c.save(); c.translate(0, ys)
    x0, y0, w, h = 330, 110, 1260, 700
    c.save(); c.translate(16, 22); rrect(c, x0, y0, w, h, 14); rgb(c, (0, 0, 0), 0.6); c.fill(); c.restore()
    rrect(c, x0, y0, w, h, 14)
    g = cairo.LinearGradient(x0, y0, x0 + w, y0 + h)
    g.add_color_stop_rgb(0, 0.26, 0.16, 0.1); g.add_color_stop_rgb(1, 0.13, 0.08, 0.05)
    c.set_source(g); c.fill()
    rrect(c, x0 + 18, y0 + 18, w - 36, h - 36, 8); st(c, 2, GOLD, 0.7)
    gtx(c, "THE PLAYBOOK", 960, y0 + 90, 88, "Playfair Display", col=GOLD_L, glow=0.7, bold=True, track=10)
    tx(c, "PRIVATE EQUITY  ·  DENTAL ROLL-UP STRATEGY", 960, y0 + 150, 22, "Montserrat", col=GOLD, bold=True, track=7)
    ts = ev.at("step")
    for i in range(5):
        yy = y0 + 225 + i * 86
        p = prog(t, min(ts, 0.9) + i * 0.22, 0.3)
        if p <= 0:
            continue
        a = ease_out(p)
        tx(c, f"STEP {i + 1}", x0 + 110, yy, 40, "Bebas Neue", col=CREAM, anchor="l", alpha=a, track=4)
        c.rectangle(x0 + 280, yy - 20, lerp(0, 720, a), 40); rgb(c, (0.02, 0.02, 0.02), 0.95); c.fill()
        padlock(c, x0 + 1080, yy + 4, 0.7)
    c.restore()
    stamp(c, 1480, 200, "CLASSIFIED", p=prog(t, ev.at("playbook"), 0.25), angle=10, size=64)

def s_cards(c, t, d, ev):
    bg_void(c, 0)
    g = cairo.RadialGradient(960, 470, 30, 960, 470, 800)
    g.add_color_stop_rgba(0, 0.85, 0.65, 0.3, 0.16); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    dust(c, t, 1.0, col=GOLD_L)
    for i, x in enumerate((560, 960, 1360)):
        p = prog(t, 0.05 + i * 0.2, 0.5)
        if p <= 0:
            continue
        k = max(0.02, ease_back(p))
        bob = 10 * math.sin(t * 2.2 + i)
        c.save(); c.translate(x, 450 + bob); c.scale(k, k); c.rotate(math.radians((i - 1) * 4))
        c.save(); c.translate(14, 20); rrect(c, -150, -215, 300, 430, 18); rgb(c, (0, 0, 0), 0.6); c.fill(); c.restore()
        rrect(c, -150, -215, 300, 430, 18)
        g = cairo.LinearGradient(-150, -215, 150, 215)
        g.add_color_stop_rgb(0, 0.09, 0.09, 0.11); g.add_color_stop_rgb(1, 0.03, 0.03, 0.04)
        c.set_source(g); c.fill()
        rrect(c, -150, -215, 300, 430, 18); st(c, 3, GOLD)
        rrect(c, -128, -193, 256, 386, 10); st(c, 1.2, GOLD, 0.6)
        gtx(c, "?", 0, -40, 230, "Playfair Display", col=GOLD_L, glow=0.9, bold=True)
        padlock(c, 0, 130, 0.9)
        tx(c, f"QUESTION {i + 1}", 0, -170, 18, "Montserrat", col=GOLD, bold=True, track=6)
        # sheen sweep
        sx = -400 + ((t * 0.5 + i * 0.3) % 1.6) * 800
        g = cairo.LinearGradient(sx - 60, -215, sx + 60, 215)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 0.95, 0.8, 0.10); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); rrect(c, -150, -215, 300, 430, 18); c.fill()
        c.restore()
    ps = prog(t, ev.at("stop"), 0.4)
    tx(c, typed("UNLOCKS AT THE END", ps * 1.2), 960, 775, 30, "Montserrat", col=GOLD_L, bold=True, track=12)

# ------------------------------------------------------------------ beats
TYPE = lambda kw, n=8, gap=0.05: [(kw, "type")] + []

BEATS = [
    dict(text="This is [Jake].", scene=s_open, overlay=o_casefile, lead=0.5,
         sfx=[(0.0, "buzz"), (0.15, "hit"), ("Jake", "shutter")] + [(0.2 + i * 0.05, "type") for i in range(16)],
         cam=[(0.0, 1.06, 960, 520), ("Jake", 1.0, 1080, 470)]),
    dict(text="Jake went to the dentist for a simple [cleaning].", scene=s_street,
         sfx=[(0.1, "buzz")]),
    dict(text="Thirty minutes later, he walked out with {this}.", scene=s_receipt, hud=h_receipt,
         sfx=[(0.3, "riser"), ("this", "hit"), ("this", "chime")],
         cam=[(0.0, 1.0, 960, 470), ("this", 1.12, 820, 520)]),
    dict(text="Two [crowns]. A [deep] cleaning. And a watch spot that suddenly needed treatment {today}.",
         scene=s_document, hud=h_bill,
         sfx=[(k, "type") for k in ("crowns", "deep", "watch")] + [("today", "hit")],
         cam=[("crowns", 1.06, 960, 400), ("today", 1.1, 1150, 560)]),
    dict(text="Here's the strange part. {Nothing} hurt.", scene=s_strange, cut=True, pause=0.5,
         sfx=[(0.0, "rewind"), ("Nothing", "heart"), ("Nothing", "chime")]),
    dict(text="For twelve years, Jake saw the same dentist. Doctor [Miller]. Same chair, same jokes, same [eighty] dollar bill.",
         scene=s_flashback, sfx=[(i * 0.2, "shutter") for i in range(0, 12, 2)] + [("Miller", "shutter"), ("eighty", "chime")],
         cam=[("Miller", 1.06, 1100, 450)]),
    dict(text="But Doctor Miller {retired}. And the name on the [sign] stayed exactly the same.",
         scene=s_retire, sfx=[("retired", "hit"), ("sign", "buzz")], cam=[("sign", 1.1, 760, 380)]),
    dict(text="What Jake didn't know, is who {owned} it now.", scene=s_owner, pause=0.8,
         sfx=[(0.5, "buzz"), (0.2, "riser"), ("owned", "braam")], cam=[("owned", 1.14, 1250, 460)]),
    dict(text="Not a dentist. A [Wall Street] firm.", scene=s_wallst, pause=0.2,
         sfx=[("Wall", "hit")], cam=[(0.0, 1.1, 900, 520), ("Wall", 1.0, 960, 470)]),
    dict(text="One of the investment funds that has quietly been buying up dental offices all across {America}.",
         scene=s_globe, sfx=[(0.2, "riser"), ("buying", "swish"), ("America", "braam")]),
    dict(text="Today, I'm going to show you their exact [playbook], step by step.", scene=s_dossier,
         sfx=[(0.0, "swish"), ("step", "type"), ("playbook", "hit")], cam=[("step", 1.05, 960, 480)]),
    dict(text="And at the end, the three questions that make it {stop} working on you.", scene=s_cards, pause=1.4,
         sfx=[(0.05, "chime"), ("stop", "braam")], cam=[("stop", 1.06, 960, 470)]),
]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    work = "/tmp/claude-0/s/176501027019/scratchpad/ep01n"
    model = "/tmp/claude-0/s/176501027019/scratchpad/tts/ryan/en-us-ryan-high.onnx"
    k4 = "--4k" in sys.argv
    out = os.path.join(here, "ep01_noir_4k.mp4" if k4 else "ep01_noir_preview.mp4")
    dur = build(BEATS, out, work, model, scale=2 if k4 else 1, crf=16 if k4 else 20,
                preview=None if k4 else 36, length_scale=1.02)
    print(f"done {dur:.1f}s -> {out}")
