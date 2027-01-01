"""EP01 — Why Your Dentist Suddenly Wants $4,000 (full episode, noir + real footage).

python3 youtube/ep01-dentist/ep01.py audio            # voice + mix only, prints duration/frames
python3 youtube/ep01-dentist/ep01.py chunk i n [--4k] # render chunk i of n (video only)
python3 youtube/ep01-dentist/ep01.py mux n [--4k]     # concat chunks + mux audio
python3 youtube/ep01-dentist/ep01.py beats a b        # 1080p test render of beats a..b
"""
import math, os, re, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.dirname(__file__))
import lib
from vox import *
import noir
import sample_noir as SN

CLIPS = "/tmp/claude-0/s/176501027019/scratchpad/clips"
WORK = "/tmp/claude-0/s/176501027019/scratchpad/ep01full"
MODEL = "/tmp/claude-0/s/176501027019/scratchpad/tts/ryan/en-us-ryan-high.onnx"
HERE = os.path.dirname(os.path.abspath(__file__))
FLOOR = 830

def C(name, grade="noir", start=0.0, speed=1.0):
    return dict(path=f"{CLIPS}/{name}.mp4", grade=grade, start=start, speed=speed)

# ------------------------------------------------------------------ sticker characters (ink style)
def char(kind, x, y, s=1.0, pose="idle", face="smile", look=0, t=0.0):
    arms = {"idle": (-18, -8, 18, 8), "wave": (-20, -10, 140, 150 + 22 * math.sin(t * 8)),
            "point": (-20, -10, 80, 85), "shrug": (-55, -130, 55, 130), "fist": (-20, -10, 150, 175),
            "think": (-20, -10, 40, 160), "hold": (-15, -5, 25, 15), "walk": (-18, -8, 18, 8)}[pose]
    legs = (-10, -4, 10, 4)
    if pose == "walk":
        arms, legs = lib.walk_arms(t * 9), lib.walk_legs(t * 9)
    k = {"jake": "jake", "miller": "doctor", "suit": "suit", "dentist": "doctor", "manager": "suit"}[kind]
    def draw(cc):
        lib.stick(cc, x, y, s, arms=arms, legs=legs, face=face, kind=k, look=look,
                  brief=(kind in ("suit", "manager") and pose == "hold"))
    sticker(c_ref[0], draw, outline=8 * s, shadow=(8 * s, 12 * s))

c_ref = [None]

# ------------------------------------------------------------------ annotations
def kwt(ev, k):
    if k is None:
        return 0.0
    if isinstance(k, (int, float)):
        return float(k)
    return ev.at(k, default=0.0)

def headline(c, x, y, kicker, title, sub, p):
    if p <= 0:
        return
    w = max(tw(c, title, 64, "Bebas Neue", track=3), tw(c, sub, 22, "Montserrat", bold=True)) + 90
    h = 210
    with pop(c, x, y, p):
        c.save(); c.translate(12, 16); c.rectangle(x - w / 2, y - h / 2, w, h); rgb(c, (0, 0, 0), 0.5); c.fill(); c.restore()
        c.rectangle(x - w / 2, y - h / 2, w, h); rgb(c, PAPER); c.fill()
        c.rectangle(x - w / 2, y - h / 2, w, 46); rgb(c, DARKINK); c.fill()
        tx(c, kicker, x - w / 2 + 24, y - h / 2 + 23, 20, "Montserrat", col=GOLD_L, anchor="l", bold=True, track=6)
        tx(c, title, x, y + 10, 64, "Bebas Neue", col=DARKINK, track=3)
        tx(c, sub, x, y + 70, 22, "Montserrat", col=(0.35, 0.33, 0.3), bold=True)

def draw_ann(c, t, d, ev, a):
    kind, k = a[0], a[1]
    p = prog(t, kwt(ev, k), 0.4)
    if p <= 0:
        return
    if kind == "chip":
        chip(c, a[2], a[3], a[4], p, size=a[5] if len(a) > 5 else 30)
    elif kind == "lt":
        lower_third(c, a[2], a[3], p, *(a[4:6] if len(a) > 4 else ()))
    elif kind == "circle":
        scribble_circle(c, a[2], a[3], a[4], a[5], prog(t, kwt(ev, k), 0.6))
    elif kind == "arrow":
        hand_arrow(c, a[2], a[3], a[4], a[5], prog(t, kwt(ev, k), 0.5))
    elif kind == "note":
        torn_note(c, a[2], a[3], a[4], p, angle=a[5] if len(a) > 5 else -3)
    elif kind == "stamp":
        noir.stamp(c, a[2], a[3], a[4], col=a[5] if len(a) > 5 else CRIMSON, size=a[6] if len(a) > 6 else 80,
                   angle=a[7] if len(a) > 7 else -8, p=prog(t, kwt(ev, k), 0.25))
    elif kind == "big":
        y = a[3] if len(a) > 3 else 470
        col = a[4] if len(a) > 4 else GOLD_L
        size = a[5] if len(a) > 5 else 130
        g = cairo.LinearGradient(0, y - size, 0, y + size)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.55 * p); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.rectangle(-300, y - size, W + 600, size * 2); c.fill()
        with pop(c, 960, y, p):
            gtx(c, a[2], 960, y, size, "Bebas Neue", col=col, track=6, glow=1.0)
    elif kind == "quote":
        y = a[3] if len(a) > 3 else 470
        c.rectangle(-300, y - 90, W + 600, 180); rgb(c, (0, 0, 0), 0.6 * p); c.fill()
        tx(c, a[2], 960, y, 68, "Playfair Display", col=CREAM, alpha=p, italic=True)
    elif kind == "tag":
        with pop(c, a[2], a[3], p):
            lib.tag(c, a[2], a[3], a[4], col=a[5] if len(a) > 5 else (1.0, 0.86, 0.84), tcol=a[6] if len(a) > 6 else CRIMSON, size=46)
    elif kind == "hl":
        highlight(c, a[2], a[3], a[4], a[5], prog(t, kwt(ev, k), 0.35))
    elif kind == "src":
        tx(c, a[2], 70, 905, 20, "Montserrat", col=STEEL, anchor="l", bold=True, track=2, alpha=0.85 * p)
    elif kind == "headline":
        headline(c, a[2], a[3], a[4], a[5], a[6], p)
    elif kind == "check":
        x, y = a[2], a[3]
        rrect(c, x - 26, y - 26, 52, 52, 8); rgb(c, (0.02, 0.02, 0.03), 0.85 * p); c.fill_preserve(); st(c, 3, GOLD, p)
        poly(c, [(x - 13, y), (x - 3, y + 11), (x + 15, y - 12)]); st(c, 6, GOLD_L, prog(t, kwt(ev, k) + 0.15, 0.2))
        tx(c, a[4], x + 50, y, 40, "Montserrat", col=CREAM, anchor="l", bold=True, alpha=p, shadow=0.8)
    elif kind == "sticker":
        _, _, who, x, y, s_, pose, face = a[:8]
        c_ref[0] = c
        with pop(c, x, y - 120 * s_, p):
            char(who, x, y, s_, pose, face, t=t)
    elif kind == "walker":
        _, _, who, x0, x1, y, s_ = a[:7]
        c_ref[0] = c
        e = ease_io(prog(t, kwt(ev, k), max(0.5, d - kwt(ev, k) - 0.3)))
        char(who, lerp(x0, x1, e), y, s_, "walk" if e < 1 else "idle", "smile", look=1 if x1 > x0 else -1, t=t)

# ------------------------------------------------------------------ shot template
CARD = (230, 100, 1460, 720)

def SHOT(clip="a", style="full", kb=(1.0, 1.12, (0, 0), (0.02, -0.01)), ann=(), dark=0.0, angle=0.0,
         rect=None, desk_bg=True, second=None):
    def scene(c, t, d, ev):
        c_ref[0] = c
        if desk_bg:
            desk(c)
        k = tuple(kb) + ((0, 0), (0.02, -0.01))[len(kb) - 2:] if len(kb) < 4 else kb
        z, pan = kenburns(t, d, k[0], k[1], k[2], k[3])
        cl = getattr(ev, "clips", {}).get(clip)
        if style == "full":
            footage(c, cl, 0, 0, W, H, zoom=z, pan=pan, style="rect", shadow=True)
        else:
            x, y, w, h = rect or CARD
            footage(c, cl, x, y, w, h, zoom=z, pan=pan, style=style, border=14 if style == "polaroid" else 0,
                    angle=angle, seed=hash(clip) % 97)
            if style in ("torn", "rect"):
                tape(c, x + 120, y + 6, angle=-18); tape(c, x + w - 120, y + h - 6, angle=14)
        if second:
            nm, (x, y, w, h), ang, sty = second
            footage(c, ev.clips.get(nm), x, y, w, h, zoom=1.05, style=sty, angle=ang, border=12 if sty == "polaroid" else 0)
        if dark:
            rgb(c, (0, 0, 0), dark); c.paint()
        for a in ann:
            draw_ann(c, t, d, ev, a)
    return scene

def BLACK(ann=()):
    def scene(c, t, d, ev):
        noir.bg_void(c, 0)
        noir.dust(c, t, 0.6)
        for a in ann:
            draw_ann(c, t, d, ev, a)
    return scene

def HUD(v0, v1=None, kw=None, label="JAKE'S BILL"):
    def hud(c, t, d, ev):
        if v1 is None:
            noir.hud_counter(c, v0, label=label)
        else:
            k = kwt(ev, kw)
            v = lerp(v0, v1, ease_out(prog(t, k, 0.9)))
            noir.hud_counter(c, v, slam=prog(t, k + 0.9, 0.5), label=label)
    return hud

def HUD_GREEN(v0, v1, kw):
    def hud(c, t, d, ev):
        k = kwt(ev, kw)
        p = ease_out(prog(t, k, 1.4))
        v = lerp(v0, v1, p)
        x, y, w, h = 1450, 44, 420, 160
        rrect(c, x, y, w, h, 14); rgb(c, (0.03, 0.035, 0.05), 0.82); c.fill_preserve(); st(c, 2, GOLD, 0.9)
        tx(c, "JAKE'S BILL", x + w / 2, y + 34, 22, "Montserrat", col=GOLD, bold=True, track=6)
        col = CRIMSON if p < 0.95 else (0.3, 0.95, 0.5)
        gtx(c, "${:,.0f}".format(v), x + w / 2, y + 102, 92, "Bebas Neue", col=col, glow=1.0 + 2 * (p >= 0.95), track=2)
    return hud

# ------------------------------------------------------------------ special scenes
STEPS = ["BUY", "BORROW", "SQUEEZE", "FINANCE", "FLIP"]

def STEP(n):
    """Dossier with step n unlocking."""
    def scene(c, t, d, ev):
        noir.bg_void(c, 0)
        g = cairo.RadialGradient(960, 420, 50, 960, 450, 900)
        g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.16); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.paint()
        noir.dust(c, t, 0.7, col=GOLD_L)
        x0, y0, w, h = 330, 110, 1260, 700
        c.save(); c.translate(16, 22); rrect(c, x0, y0, w, h, 14); rgb(c, (0, 0, 0), 0.6); c.fill(); c.restore()
        rrect(c, x0, y0, w, h, 14)
        g = cairo.LinearGradient(x0, y0, x0 + w, y0 + h)
        g.add_color_stop_rgb(0, 0.26, 0.16, 0.1); g.add_color_stop_rgb(1, 0.13, 0.08, 0.05)
        c.set_source(g); c.fill()
        rrect(c, x0 + 18, y0 + 18, w - 36, h - 36, 8); st(c, 2, GOLD, 0.7)
        gtx(c, "THE PLAYBOOK", 960, y0 + 90, 88, "Playfair Display", col=GOLD_L, glow=0.7, bold=True, track=10)
        un = 0.35
        for i in range(5):
            yy = y0 + 225 + i * 86
            active = i == n - 1
            done = i < n - 1
            a = 1.0 if (done or active) else 0.45
            tx(c, f"STEP {i + 1}", x0 + 110, yy, 40, "Bebas Neue", col=GOLD_L if active else CREAM, anchor="l", alpha=a, track=4)
            if done:
                tx(c, STEPS[i], x0 + 290, yy, 52, "Bebas Neue", col=CREAM, anchor="l", track=8, alpha=0.75)
            elif active:
                p = prog(t, un, 0.6)
                c.rectangle(x0 + 280 + 720 * ease_out(p), yy - 20, 720 * (1 - ease_out(p)), 40); rgb(c, (0.02, 0.02, 0.02), 0.95); c.fill()
                if p > 0.3:
                    gtx(c, STEPS[i], x0 + 290, yy, 62, "Bebas Neue", col=GOLD_L, anchor="l", track=10, alpha=prog(t, un + 0.2, 0.4), glow=1.4)
            else:
                c.rectangle(x0 + 280, yy - 20, 720, 40); rgb(c, (0.02, 0.02, 0.02), 0.95); c.fill()
            if not done:
                lift = 18 * ease_out(prog(t, un, 0.3)) if active else 0
                c.save(); c.translate(0, -lift); noir.padlock(c, x0 + 1080, yy + 4, 0.7); c.restore()
        # camera-feel: active row glow sweep
        yy = y0 + 225 + (n - 1) * 86
        g = cairo.LinearGradient(x0, yy, x0 + w, yy)
        sx = prog(t, un + 0.3, 0.9)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0); g.add_color_stop_rgba(clamp(sx), 1, 0.85, 0.5, 0.18); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        c.set_source(g); c.rectangle(x0 + 30, yy - 34, w - 60, 68); c.fill()
    return scene

def PLAYBOOK_DONE(c, t, d, ev):
    STEP(6)(c, t, d, ev)

def FIFTY(c, t, d, ev):
    noir.bg_void(c, 0)
    cols, rows = 10, 5
    for i in range(50):
        x = 330 + (i % cols) * 140
        y = 190 + (i // cols) * 120
        p = prog(t, 0.2 + i * 0.03, 0.3)
        if p <= 0:
            continue
        with pop(c, x, y, p):
            noir.xray_tooth(c, x, y, 0.55, t + i * 0.3, a=0.8)
    pr = prog(t, ev.at("ranged", default=99), 0.3)
    if pr > 0:
        v = [500 + (29850 - 500) * ((i * 37) % 50) / 49 for i in range(50)]
        for i in range(50):
            x = 330 + (i % cols) * 140
            y = 190 + (i // cols) * 120 + 52
            q = prog(t, ev.at("ranged") + 0.02 * i, 0.25)
            if q > 0:
                col = (0.3, 0.9, 0.5) if v[i] < 3000 else (GOLD_L if v[i] < 15000 else CRIMSON)
                tx(c, "${:,.0f}".format(v[i]), x, y, 22, "Bebas Neue", col=col, alpha=q, track=1)
    ps = prog(t, ev.at("five", default=99), 0.4)
    if ps > 0:
        c.rectangle(330, 830, 1260 * ease_out(ps), 14)
        g = cairo.LinearGradient(330, 0, 1590, 0); g.add_color_stop_rgb(0, 0.3, 0.9, 0.5); g.add_color_stop_rgb(1, *CRIMSON)
        c.set_source(g); c.fill()
        tx(c, "$500", 330, 790, 46, "Bebas Neue", col=(0.3, 0.9, 0.5), anchor="l", alpha=ps)
    pt = prog(t, ev.at("thirty", default=99), 0.4)
    if pt > 0:
        gtx(c, "$29,850", 1590, 790, 46, "Bebas Neue", col=CRIMSON, anchor="r", alpha=pt)
    tx(c, "Source: Reader's Digest, \u201cHow Honest Are Dentists?\u201d (Feb 1997)", 70, 905, 20, "Montserrat",
       col=STEEL, anchor="l", bold=True, alpha=0.85)

def QUESTION(n, text, clip=None):
    def scene(c, t, d, ev):
        noir.bg_void(c, 0)
        cl = getattr(ev, "clips", {}).get("a")
        if cl:
            footage(c, cl, 0, 0, W, H, zoom=lerp(1.05, 1.15, t / d), style="rect")
            rgb(c, (0, 0, 0), 0.62); c.paint()
        noir.dust(c, t, 0.8, col=GOLD_L)
        p = prog(t, 0.0, 0.6)
        x = 960
        c.save(); c.translate(x, 400)
        k = ease_back(p)
        c.scale(k, k)
        rrect(c, -150, -215, 300, 430, 18)
        g = cairo.LinearGradient(-150, -215, 150, 215); g.add_color_stop_rgb(0, 0.09, 0.09, 0.11); g.add_color_stop_rgb(1, 0.03, 0.03, 0.04)
        c.set_source(g); c.fill()
        rrect(c, -150, -215, 300, 430, 18); st(c, 3, GOLD)
        tx(c, f"QUESTION {n}", 0, -170, 20, "Montserrat", col=GOLD, bold=True, track=6)
        gtx(c, str(n), 0, -10, 220, "Playfair Display", col=GOLD_L, glow=1.0, bold=True)
        u = prog(t, 0.5, 0.4)
        c.save(); c.translate(0, -40 * ease_out(u)); c.rotate(-0.6 * ease_out(u))
        noir.padlock(c, 0, 140, 0.9, col=GOLD); c.restore()
        c.restore()
        pq = prog(t, 0.9, 0.5)
        if pq > 0:
            gtx(c, text, 960, 760, 64, "Playfair Display", col=CREAM, alpha=pq, glow=0.4, italic=True)
    return scene

def FAN(c, t, d, ev):
    """Three locked question cards (reprise of the cold-open cards)."""
    SN.s_cards(c, t, d, ev)

def SIGN(c, t, d, ev):
    noir.bg_void(c, FLOOR, 0); noir.skyline(c, t, FLOOR); noir.street(c, FLOOR)
    noir.shop(c, 960, FLOOR, 820, 560, "MILLER FAMILY DENTAL", t=t)
    p = prog(t, ev.at("Still", default=1.0), 0.4)
    if p > 0:
        gtx(c, "STILL ON THE SIGN.", 960, 150, 70, "Bebas Neue", col=GOLD_L, alpha=p, track=6)

def NETWORK(chips):
    def scene(c, t, d, ev):
        noir.bg_void(c, 0)
        noir.starfield(c, t, drift=t * 4)
        pts = us_points(80, seed=5)
        ps = [1.0] * len(pts)
        noir.globe(c, 960, 570, 2250 * (1 + 0.03 * t / d), -97, 38.5, t, hl="USA", hl_a=1.0, nodes=pts, node_p=ps, hub=(-74.0, 40.7))
        rgb(c, (0, 0, 0), 0.35); c.paint()
        for i, (k, label) in enumerate(chips):
            chip(c, 110, 260 + i * 110, label, prog(t, kwt(ev, k), 0.4), size=36)
    return scene

def ENDCARD(c, t, d, ev):
    noir.bg_void(c, 0)
    cl = getattr(ev, "clips", {}).get("a")
    footage(c, cl, 160, 150, 900, 506, zoom=lerp(1.0, 1.1, t / d), style="rect", angle=-2)
    tape(c, 300, 155); tape(c, 950, 650, angle=12)
    tx(c, "NEXT", 1180, 300, 30, "Montserrat", col=GOLD, anchor="l", bold=True, track=12)
    gtx(c, "WHY YOUR VET", 1180, 390, 92, "Bebas Neue", col=CREAM, anchor="l", track=4, glow=0.4)
    gtx(c, "BILL DOUBLED", 1180, 490, 92, "Bebas Neue", col=CRIMSON, anchor="l", track=4)
    p = prog(t, ev.at("Subscribe", default=1.0), 0.4)
    with pop(c, 1380, 660, p):
        rrect(c, 1180, 620, 400, 84, 42); rgb(c, CRIMSON); c.fill()
        tx(c, "SUBSCRIBE", 1380, 662, 40, "Montserrat", col=WHITE, bold=True, track=4)

WHITE = (1, 1, 1)

# ------------------------------------------------------------------ beats
J = lambda k, x, y, s=1.2, pose="idle", face="smile": ("sticker", k, "jake", x, y, s, pose, face)
SUIT = lambda k, x, y, s=1.2, pose="hold", face="smirk": ("sticker", k, "suit", x, y, s, pose, face)
DOC = lambda k, x, y, s=1.2, pose="idle", face="smile": ("sticker", k, "miller", x, y, s, pose, face)

B = []
def add(text, scene, **kw):
    B.append(dict(text=text, scene=scene, **kw))

# ===== COLD OPEN
add("This is [Jake].", SN.s_open, overlay=SN.o_casefile, lead=0.5,
    sfx=[(0.0, "buzz"), (0.15, "hit"), ("Jake", "shutter")] + [(0.2 + i * 0.05, "type") for i in range(16)],
    cam=[(0.0, 1.06, 960, 520), ("Jake", 1.0, 1080, 470)])
add("Jake went to the dentist for a simple [cleaning].",
    SHOT("a", ann=[("walker", 0.0, "jake", 140, 560, 860, 1.25), ("lt", "simple", "MILLER FAMILY DENTAL", "JAKE'S DENTIST FOR 12 YEARS", 1150, 160)]),
    clips={"a": C("patient_arrive")}, cam=[(0.0, 1.12, 960, 520)])
add("Thirty minutes later, he walked out with {this}.", SN.s_receipt, hud=SN.h_receipt,
    sfx=[(0.3, "riser"), ("this", "hit"), ("this", "chime")], cam=[(0.0, 1.0, 960, 470), ("this", 1.12, 820, 520)])
add("Two [crowns]. A [deep] cleaning. And a watch spot that suddenly needed treatment {today}.", SN.s_document, hud=SN.h_bill,
    sfx=[(k, "type") for k in ("crowns", "deep", "watch")] + [("today", "hit")],
    cam=[("crowns", 1.06, 960, 400), ("today", 1.1, 1150, 560)])
add("Here's the strange part. {Nothing} hurt.", SN.s_strange, cut=True, pause=0.5,
    sfx=[(0.0, "rewind"), ("Nothing", "heart"), ("Nothing", "chime")])
add("For twelve years, Jake saw the same dentist. Doctor [Miller]. Same chair, same jokes, same [eighty] dollar bill.",
    SHOT("a", style="polaroid", rect=(420, 120, 1080, 610), angle=-2, kb=(1.0, 1.1, (0, 0), (0.03, 0)),
         ann=[("lt", "Miller", "DR. MILLER", "FAMILY DENTIST · 30 YEARS", 120, 860), ("tag", "eighty", 1560, 260, "$80", (0.85, 0.95, 0.87), (0.1, 0.5, 0.2)),
              ("note", "chair", 300, 330, ["same chair", "same jokes"], -6)]),
    clips={"a": C("reception", "sepia")}, sfx=[(0.1, "shutter"), ("Miller", "shutter"), ("eighty", "chime")],
    cam=[(0.0, 1.25, 960, 430), (1.2, 1.0, 960, 470)])
add("But Doctor Miller {retired}. And the name on the [sign] stayed exactly the same.", SN.s_retire,
    sfx=[("retired", "hit"), ("sign", "buzz")], cam=[("sign", 1.1, 760, 380)])
add("What Jake didn't know, is who {owned} it now.", SN.s_owner, pause=0.8,
    sfx=[(0.5, "buzz"), (0.2, "riser"), ("owned", "braam")], cam=[("owned", 1.14, 1250, 460)])
add("Not a dentist. A [Wall Street] firm.",
    SHOT("a", kb=(1.15, 1.0, (0, 0.05), (0, 0)), dark=0.35,
         ann=[("big", 0.1, "NOT A DENTIST.", 470, CREAM, 120), ("lt", "Wall", "WALL STREET FIRM", "PRIVATE EQUITY", 120, 840)]),
    clips={"a": C("wall_signs", "noir")}, sfx=[(0.1, "hit"), ("Wall", "hit")])
add("One of the investment funds that has quietly been buying up dental offices all across {America}.", SN.s_globe,
    sfx=[(0.2, "riser"), ("buying", "swish"), ("America", "braam")])
add("Today, I'm going to show you their exact [playbook], step by step.", SN.s_dossier,
    sfx=[(0.0, "swish"), ("step", "type"), ("playbook", "hit")], cam=[("step", 1.05, 960, 480)])
add("And at the end, the three questions that make it {stop} working on you.", SN.s_cards, pause=1.0,
    sfx=[(0.05, "chime"), ("stop", "braam")], cam=[("stop", 1.06, 960, 470)])

# ===== 1. THE OFFER
add("To understand what happened to Jake, you have to understand what happened to Doctor [Miller].",
    SHOT("a", kb=(1.0, 1.15, (0, 0), (0.02, 0.02)), ann=[("lt", "Miller", "DR. MILLER", "AGE 64 · 30 YEARS IN PRACTICE", 120, 840)]),
    clips={"a": C("old_face", "warm")}, sfx=[(0.0, "hit")])
add("Doctor Miller is sixty four. He's run this practice for thirty years.",
    SHOT("a", style="torn", angle=1.5, ann=[("chip", "sixty", 1220, 180, "AGE: 64"), ("chip", "thirty", 1220, 270, "IN PRACTICE: 30 YRS")]),
    clips={"a": C("reception", "warm", start=8)}, cam=[(0.0, 1.2, 900, 440), (0.8, 1.0, 960, 470)])
add("His knees hurt, his kids don't want to be dentists, and he has no idea how to retire.",
    SHOT("a", kb=(1.05, 1.15), ann=[("note", "knees", 420, 300, ["knees: bad", "kids: not dentists", "retirement plan: ???"], 4),
                                    ("circle", "retire", 460, 368, 220, 52)]),
    clips={"a": C("old_window", "warm")})
add("Then one day, a [letter] shows up.",
    SHOT("a", kb=(1.0, 1.2, (0, 0), (0, 0.05)), ann=[("chip", "letter", 120, 180, "RE: ACQUISITION OFFER")]),
    clips={"a": C("contract_sign", "warmblur")}, sfx=[("letter", "shutter")])
add("\u201cWe'd love to partner with you.\u201d",
    SHOT("a", kb=(1.2, 1.3), dark=0.3, ann=[("quote", 0.1, "\u201cWe'd love to partner with you.\u201d")]),
    clips={"a": C("contract_sign", "warmblur", start=4)}, sfx=[(0.1, "chime")])
add("The offer is {huge}. Way more than any young dentist could ever pay him.",
    SHOT("a", ann=[("big", "huge", "THE OFFER: HUGE", 470, GOLD_L, 140)]),
    clips={"a": C("money_machine", "warm")}, sfx=[("huge", "hit")], cam=[("huge", 1.1, 960, 470)])
add("And the best part? He can keep working [two days] a week, his name stays on the [sign], and his patients [never] have to know.",
    SHOT("a", dark=0.45, ann=[("check", "two", 300, 330, "Work 2 days a week"), ("check", "sign", 300, 470, "Name stays on the sign"),
                              ("check", "never", 300, 610, "Patients never know")]),
    clips={"a": C("handshake", "noir")}, sfx=[("two", "tick"), ("sign", "tick"), ("never", "tick")])
add("So he {signs}.",
    SHOT("a", kb=(1.1, 1.35), ann=[("stamp", "signs", 1300, 420, "SIGNED", CRIMSON, 110, -10)]),
    clips={"a": C("contract_sign", "warmblur", start=10)}, sfx=[("signs", "hit")], pause=0.5)
add("Now here's the question nobody asks. Why would a fund pay that much for a dental office with one chair and a fish tank?",
    SHOT("a", style="torn", angle=-1.5, ann=[("circle", "chair", 900, 460, 330, 220), ("big", "Why", "WHY?", 860, GOLD_L, 120)]),
    clips={"a": C("dentist_team", "noir")}, cam=[(0.0, 1.0, 960, 470), ("Why", 0.92, 960, 500)])
add("Because they're not buying a dental office. They're buying a [cash machine], and they already know how to turn the handle.",
    SHOT("a", kb=(1.0, 1.18), ann=[("big", "cash", "A CASH MACHINE", 470, GOLD_L, 140)]),
    clips={"a": C("money_machine", "noir", start=6)}, sfx=[("cash", "braam")], cam=[("cash", 1.08, 960, 470)])

# ===== 2. THE PLAYBOOK
add("Step one. {Buy}. And don't buy one. Buy fifty.", STEP(1), sfx=[(0.35, "hit"), ("fifty", "chime")])
add("Private equity firms love what they call a [roll up].",
    SHOT("a", kb=(1.0, 1.15, (0, 0), (0, -0.04)), ann=[("lt", "roll", "THE ROLL-UP", "BUY MANY SMALL PRACTICES · MERGE THEM", 120, 840)]),
    clips={"a": C("skyscrapers_dusk")})
add("Buy dozens of small practices in the same region, merge the back office, share one [billing] team, one [marketing] team, one [supplier].",
    NETWORK([("billing", "ONE BILLING TEAM"), ("marketing", "ONE MARKETING TEAM"), ("supplier", "ONE SUPPLIER")]),
    sfx=[("billing", "tick"), ("marketing", "tick"), ("supplier", "tick")])
add("That part is actually smart. It saves money.",
    SHOT("a", ann=[("chip", "smart", 120, 200, "SMART: LOWER COSTS", 34)]), clips={"a": C("stock_profit")})
add("And according to the American Dental Association, the share of dentists working for these big dental chains has been [climbing] for years.",
    SHOT("a", style="torn", angle=1, ann=[("big", "climbing", "CLIMBING FOR YEARS", 860, GOLD_L, 90),
                                          ("src", 0.3, "Source: American Dental Association, Health Policy Institute")]),
    clips={"a": C("dentist_team")}, cam=[(0.0, 1.15, 960, 450), (1.0, 1.0, 960, 470)])
add("And it's highest among [young dentists], fresh out of school, with huge student {loans}.",
    SHOT("a", ann=[("chip", "young", 120, 200, "YOUNG DENTISTS", 34), ("stamp", "loans", 1400, 760, "STUDENT DEBT", CRIMSON, 80, -6)]),
    clips={"a": C("dental_students")})
add("Step two. {Borrow}.", STEP(2), sfx=[(0.35, "hit")])
add("Here's the trick most people never hear about. When a fund buys a business, it usually doesn't pay with its own money. It [borrows] most of it.",
    SHOT("a", dark=0.25, ann=[("chip", "own", 120, 220, "FUND'S OWN MONEY: SOME"), ("chip", "borrows", 120, 320, "BORROWED: MOST OF IT", 34)]),
    clips={"a": C("cash_count")}, cam=[("borrows", 1.1, 900, 470)])
add("And then the business, the dental office, is the one stuck paying that loan {back}.",
    SHOT("a", style="torn", angle=-1, ann=[("stamp", "back", 1350, 700, "THE CLINIC PAYS", CRIMSON, 80, -8)]),
    clips={"a": C("reception", "noir", start=3)}, sfx=[("back", "hit")])
add("It's like buying a house with a mortgage. And making the house pay the mortgage.",
    SHOT("a", kb=(1.0, 1.2), dark=0.2, ann=[("quote", "making", "\u2026and making the house pay it.", 860)]),
    clips={"a": C("small_town")})
add("So the day after the deal, Doctor Miller's old practice has a brand new monthly bill it never had before. A {big} one.",
    SHOT("a", ann=[("stamp", "big", 1200, 450, "NEW DEBT PAYMENT", CRIMSON, 90, -6)]), clips={"a": C("calendar_cross")}, sfx=[("big", "hit")])
add("And the fund's plan is to sell the whole thing again in about [three to seven years], for a lot more than they paid.",
    SHOT("a", ann=[("big", "three", "3\u20137 YEARS \u2192 SELL", 860, GOLD_L, 100)]), clips={"a": C("hourglass")})
add("Which means every single month, someone has to {squeeze} more money out of the same chairs.",
    SHOT("a", dark=0.3, ann=[("big", "squeeze", "SQUEEZE", 470, CRIMSON, 170)]), clips={"a": C("drill")},
    sfx=[("squeeze", "braam")], cam=[("squeeze", 1.12, 960, 470)])

add("Step three. {Squeeze}. And this is where Jake comes in.", STEP(3), sfx=[(0.35, "hit")], hud=HUD(0, 0, None))
add("In a lot of these chains, dentists and hygienists don't just get a salary. They get [targets]. A number they're expected to produce every day.",
    SHOT("a", style="torn", angle=1, ann=[("chip", "targets", 1250, 170, "DAILY PRODUCTION TARGET", 30), ("circle", "number", 960, 470, 300, 200)]),
    clips={"a": C("checking")}, cam=[("targets", 1.08, 1100, 400)])
add("Dentists who've worked at some chains have described daily [dashboards], bonus pay tied to how much treatment they [sell], and managers, not dentists, asking why their numbers are {down}.",
    SHOT("a", dark=0.35, ann=[("check", "dashboards", 160, 300, "Daily dashboards"), ("check", "sell", 160, 430, "Bonus tied to treatment sold"),
                              ("check", "down", 160, 560, "Managers asking about numbers"), SUIT("down", 1550, 860, 1.4)]),
    clips={"a": C("stocks")})
add("Now think about what that does to a [borderline call].",
    SHOT("a", ann=[("big", "borderline", "THE BORDERLINE CALL", 860, GOLD_L, 100)]), clips={"a": C("xray_check")})
add("A tiny spot on your tooth that an old dentist would [watch] for a year? It becomes a filling. {Today}.",
    SHOT("a", ann=[("circle", "tiny", 900, 520, 120, 90), ("tag", "watch", 1250, 380, "WATCH", (0.85, 0.95, 0.87), (0.1, 0.5, 0.2)),
                   ("stamp", "Today", 1300, 620, "TREAT NOW", CRIMSON, 90, -8)]),
    clips={"a": C("xray", "noir")}, hud=HUD(0, 500, "Today"), sfx=[("Today", "hit")])
add("A filling that could be redone? It becomes a {crown}.",
    SHOT("a", style="torn", angle=-1, ann=[("chip", "crown", 1250, 180, "FILLING \u2192 CROWN x2")]),
    clips={"a": C("decay")}, hud=HUD(500, 3100, "crown"), sfx=[("crown", "chime")])
add("A regular cleaning? It becomes a [deep cleaning], which insurance often covers far less of.",
    SHOT("a", ann=[("chip", "deep", 120, 200, "CLEANING \u2192 DEEP CLEANING")]),
    clips={"a": C("cleaning")}, hud=HUD(3100, 4200, "deep"), sfx=[("deep", "chime")])
add("None of these are necessarily wrong. Dentistry has a lot of grey areas. But when every grey area gets pushed in the [same direction], you get Jake's {bill}.",
    SHOT("a", style="torn", angle=1.2, ann=[("big", "same", "SAME DIRECTION", 860, GOLD_L, 90)]),
    clips={"a": C("dentist_explain")}, hud=HUD(4200), sfx=[("bill", "hit")])
add("And this isn't just a theory.", BLACK([("big", 0.1, "NOT A THEORY.", 470, CREAM, 120)]), cut=True, sfx=[(0.0, "hit")])
add("Back in 1997, a Reader's Digest writer did an experiment. He visited [fifty] different dentists across the country, with the same mouth.",
    FIFTY, sfx=[(0.2 + i * 0.12, "tick") for i in range(10)])
add("The treatment plans he got ranged from about [five] hundred dollars, to nearly {thirty} thousand.", FIFTY,
    sfx=[("ranged", "swish"), ("thirty", "hit")])
add("Same teeth. Fifty different answers.", BLACK([("quote", 0.1, "Same teeth. Fifty different answers.")]), sfx=[(0.1, "chime")])
add("And in the worst cases, it's gone much further. One dental chain that served low income kids, [Small Smiles], ended up paying twenty four million dollars in 2010, to settle allegations of performing unnecessary procedures on children.",
    SHOT("a", dark=0.35, ann=[("headline", "Small", 960, 430, "U.S. DEPT. OF JUSTICE \u00b7 2010", "SMALL SMILES CHAIN: $24M SETTLEMENT",
                                "Settled allegations of medically unnecessary procedures on children"),
                              ("src", 0.3, "Source: U.S. Department of Justice, January 2010")]),
    clips={"a": C("docs_magnify")}, sfx=[("Small", "hit")])
add("Another kids' chain, [Kool Smiles], paid nearly twenty four million more in 2018, over similar allegations.",
    SHOT("a", dark=0.35, ann=[("headline", "Kool", 960, 430, "U.S. DEPT. OF JUSTICE \u00b7 2018", "KOOL SMILES (BENEVIS): $23.9M",
                               "Settled similar allegations \u00b7 no admission of liability"),
                              ("src", 0.3, "Source: U.S. Department of Justice, January 2018")]),
    clips={"a": C("paper_stack")}, sfx=[("Kool", "hit")])
add("Both were backed by {investment} firms.",
    SHOT("a", ann=[("stamp", "investment", 960, 470, "PRIVATE-EQUITY BACKED", CRIMSON, 90, -6)]), clips={"a": C("wall_between")},
    sfx=[("investment", "braam")])

add("Step four. {Finance}. Because a four thousand dollar bill has a problem. Most people can't pay it.", STEP(4),
    sfx=[(0.35, "hit")], hud=HUD(4200))
add("So right there at the front desk, before you leave, someone slides over a form. [No interest] for twelve months!",
    SHOT("a", ann=[("big", "interest", "0% INTEREST!", 470, (0.3, 0.95, 0.5), 150)]), clips={"a": C("card_terminal")}, hud=HUD(4200),
    sfx=[("interest", "chime")])
add("It's a medical credit card. And here's the {catch}.",
    SHOT("a", ann=[("chip", 0.3, 120, 200, "MEDICAL CREDIT CARD"), ("stamp", "catch", 1300, 600, "THE CATCH", CRIMSON, 90, -8)]),
    clips={"a": C("typing_card")}, hud=HUD(4200), sfx=[("catch", "hit")])
add("On a lot of these cards, if you haven't paid off every last cent when the promo ends, they charge you all the interest, [backdated] to day one. Often at more than {twenty five percent}.",
    SHOT("a", dark=0.3, ann=[("stamp", "backdated", 960, 380, "DEFERRED INTEREST", CRIMSON, 90, -6),
                             ("big", "twenty", "25%+ \u00b7 BACKDATED", 640, CRIMSON, 100)]),
    clips={"a": C("calendar_cross")}, hud=HUD(4200, 5300, "twenty"), sfx=[("backdated", "hit"), ("twenty", "braam")])
add("In 2013, the Consumer Financial Protection Bureau ordered one of the biggest of these cards, [CareCredit], to refund up to thirty four million dollars to patients who said they were signed up without understanding how it worked. Many of them, right in the dentist's chair.",
    SHOT("a", dark=0.35, ann=[("headline", "CareCredit", 960, 430, "CFPB \u00b7 DECEMBER 2013", "CARECREDIT: UP TO $34.1M IN REFUNDS",
                                     "Over deceptive enrollment practices at medical & dental offices"),
                              ("src", 0.3, "Source: Consumer Financial Protection Bureau, Dec 2013")]),
    clips={"a": C("contract_sign", "noirblur")}, hud=HUD(5300), sfx=[("CareCredit", "hit")])

add("And step five. {Flip}.", STEP(5), sfx=[(0.35, "hit")])
add("After a few years of higher numbers, the fund sells the whole chain, often to an even [bigger] fund, at a higher price.",
    SHOT("a", ann=[SUIT(0.4, 1500, 880, 1.0), SUIT("bigger", 1700, 900, 1.7), ("arrow", "bigger", 1520, 560, 1640, 480)]),
    clips={"a": C("handshake")})
add("The new owner has a [new loan], and [new targets].",
    SHOT("a", dark=0.3, ann=[("chip", "loan", 120, 260, "NEW LOAN", 36), ("chip", "targets", 120, 370, "NEW TARGETS", 36)]),
    clips={"a": C("stock_profit")}, cam=[(0.0, 1.0, 960, 470), ("targets", 0.9, 960, 470)])
add("And Doctor Miller's name? {Still} on the sign.", SIGN, sfx=[(0.1, "buzz"), ("Still", "hit")])
add("Buy. Borrow. Squeeze. Finance. {Flip}.", PLAYBOOK_DONE, sfx=[(0.3, "hit"), ("Flip", "braam")])

# ===== 3. THE FAIR PART
add("Now, to be fair, not every dental chain is a villain. Some offer [longer hours], take more [insurance] plans, and open in towns where there was [no dentist] at all.",
    SHOT("a", kb=(1.0, 1.2), ann=[("check", "longer", 160, 300, "Longer hours"), ("check", "insurance", 160, 430, "More insurance plans"),
                                  ("check", "no", 160, 560, "Towns with no dentist")]),
    clips={"a": C("small_town", "warm")})
add("Plenty of great dentists work for them.", SHOT("a", style="torn", angle=-1), clips={"a": C("dentist_team", "warm")})
add("The problem isn't the logo. It's the {incentive}.", BLACK([("big", "incentive", "IT'S THE INCENTIVE.", 470, GOLD_L, 120)]),
    sfx=[("incentive", "hit")])
add("And once you see the incentive, you can protect yourself from it.", FAN)

# ===== 4. THE 3 QUESTIONS
add("Question one. What happens if I wait six months?", QUESTION(1, "\u201cWhat happens if I wait six months?\u201d"),
    clips={"a": C("hourglass")}, sfx=[(0.5, "chime")])
add("If the honest answer is, probably nothing, that's a [watch], not an emergency. Real urgent problems have a real answer.",
    SHOT("a", ann=[("chip", "watch", 120, 200, "WATCH \u2260 EMERGENCY", 34)]), clips={"a": C("hourglass", start=5)})
add("Question two. Can you show me on the x-ray?", QUESTION(2, "\u201cCan you show me on the x-ray?\u201d"),
    clips={"a": C("xray")}, sfx=[(0.5, "chime")])
add("A good dentist will happily point at the screen. If they can't show you, or get annoyed that you asked, that tells you {something}.",
    SHOT("a", ann=[("circle", "point", 1050, 520, 260, 180)]), clips={"a": C("xray_patient")})
add("Question three. Can I get a copy of my x-rays and treatment plan?", QUESTION(3, "\u201cCan I get a copy of my x-rays?\u201d"),
    clips={"a": C("docs_magnify")}, sfx=[(0.5, "chime")])
add("You paid for them. Take them to a [second dentist]. An independent one, or even a [dental school] clinic, where work is often cheaper, and checked by professors.",
    SHOT("a", ann=[("chip", "second", 120, 200, "GET A SECOND OPINION", 34), ("chip", "school", 120, 300, "DENTAL SCHOOL CLINICS")]),
    clips={"a": C("dental_students")})

# ===== 5. THE ENDING
add("So that's what Jake did. He asked for his x-rays, walked across town, and got a second opinion.",
    SHOT("a", dark=0.15, ann=[("walker", 0.3, "jake", 160, 1300, 880, 1.3)]), clips={"a": C("crowd")}, hud=HUD(5300))
add("The second dentist looked for about two minutes.", SHOT("a", style="torn", angle=1), clips={"a": C("checking", start=3)}, hud=HUD(5300))
add("\u201cOne small filling. The rest, we'll keep an eye on.\u201d",
    SHOT("a", kb=(1.1, 1.2), dark=0.3, ann=[("quote", 0.1, "\u201cOne small filling. The rest, we'll watch.\u201d")]),
    clips={"a": C("dentist_explain", start=6)}, hud=HUD(5300))
add("One hundred and [eighty] dollars.", BLACK([J(0.4, 960, 860, 1.8, "fist", "smile")]), hud=HUD_GREEN(5300, 180, 0.3),
    sfx=[(0.3, "riser"), (1.6, "chime")], pause=0.8)
add("And here's the thing. This playbook isn't just in {dentistry}.", BLACK([("big", "dentistry", "NOT JUST DENTISTRY.", 470, CRIMSON, 120)]),
    sfx=[("dentistry", "braam")])
add("Private equity has also been buying [vet clinics], [dermatology] offices, and [emergency room] staffing groups.",
    SHOT("a", ann=[("chip", "vet", 120, 200, "VET CLINICS"), ("chip", "dermatology", 120, 290, "DERMATOLOGY"), ("chip", "emergency", 120, 380, "ER STAFFING")]),
    clips={"a": C("vet")})
add("If your vet bill has suddenly doubled, now you know where to look.", SHOT("a", kb=(1.0, 1.25, (0, 0), (0.08, 0))), clips={"a": C("vet", start=4)})
add("That's the next video. [Subscribe], so you don't miss it.", ENDCARD, clips={"a": C("vet")}, pause=2.5, sfx=[("Subscribe", "chime")])

# ------------------------------------------------------------------ recorded voiceover
VO_DIR = "/tmp/claude-0/s/176501027019/scratchpad/vo"

def _norm(w):
    w = w.lower().replace("dr.", "doctor")
    return re.sub(r"[^a-z0-9]", "", w)

def apply_vo():
    """Slice the recorded voiceover per beat using Whisper word timestamps."""
    import json, wave, difflib
    import numpy as np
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
    for k in range(len(t)):          # interpolate gaps
        if t[k] is None:
            prv = max([j for j in known if j < k], default=None); nxt = min([j for j in known if j > k], default=None)
            t0 = t[prv][1] if prv is not None else 0.0
            t1 = t[nxt][0] if nxt is not None else end_audio
            n = (nxt if nxt is not None else len(t)) - (prv if prv is not None else -1)
            pos = k - (prv if prv is not None else -1)
            x0 = t0 + (t1 - t0) * (pos - 1) / n; x1 = t0 + (t1 - t0) * pos / n
            t[k] = (x0, x1)
    starts = []
    for i in range(len(B)):
        ks = [k for k in range(len(sw)) if owner[k] == i]
        starts.append(max(0.0, t[ks[0]][0] - 0.12))
    starts[0] = 0.0
    for i, b in enumerate(B):
        s0 = starts[i]; s1 = starts[i + 1] if i + 1 < len(B) else end_audio
        b["audio"] = audio[int(s0 * lib.SR):int(s1 * lib.SR)].copy()
        b["wt"] = [(t[k][0] - s0, t[k][1] - s0) for k in range(len(sw)) if owner[k] == i]
        b["lead"] = 0.0
        b["pause"] = 2.5 if i == len(B) - 1 else (1.2 if "[eighty] dollars" in b["text"] else 0.0)

# ------------------------------------------------------------------ CLI
def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "audio"
    k4 = "--4k" in sys.argv
    sc = 2 if k4 else 1
    if "--vo" in sys.argv:
        apply_vo()
    os.makedirs(WORK, exist_ok=True)
    if mode == "audio":
        total, nf = noir.build(B, None, WORK, MODEL, audio_only=True, length_scale=1.0)
        print(f"total {total:.1f}s frames {nf}")
    elif mode == "chunk":
        i, n = int(sys.argv[2]), int(sys.argv[3])
        _, nf = noir.build(B, None, WORK, MODEL, audio_only=True, length_scale=1.0)
        a, b = nf * i // n, nf * (i + 1) // n
        noir.build(B, f"{WORK}/chunk_{'4k' if k4 else 'hd'}_{i:02d}.mp4", WORK, MODEL, scale=sc, crf=17 if k4 else 20,
                   frames=(a, b), video_only=True, length_scale=1.0)
        print("chunk done", i, a, b)
    elif mode == "range":   # render [a, b) to its own part file (resumable rendering)
        a, b = int(sys.argv[2]), int(sys.argv[3])
        noir.build(B, f"{WORK}/part_{'4k' if k4 else 'hd'}_{a:05d}.mp4", WORK, MODEL, scale=sc, crf=17 if k4 else 19, frames=(a, b), video_only=True)
        print("part done", a, b)
    elif mode == "mux":
        n = int(sys.argv[2]); tag = "4k" if k4 else "hd"
        lst = f"{WORK}/list_{tag}.txt"
        files = sys.argv[3:] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else [f"{WORK}/chunk_{tag}_{i:02d}.mp4" for i in range(n)]
        files = [f for f in files if not f.startswith("--")]
        open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
        out = os.path.join(HERE, f"EP01_Why_Your_Dentist_Wants_4000_{'4K' if k4 else 'HD'}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{WORK}/mix.wav",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("muxed", out)
    elif mode == "beats":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        sub = B[a:b]
        noir.build(sub, f"{WORK}/test_{a}_{b}.mp4", WORK + "_t", MODEL, preview=30, length_scale=1.0)

if __name__ == "__main__":
    main()
