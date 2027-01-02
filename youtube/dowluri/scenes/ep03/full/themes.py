"""one-of-a-kind looks for every indoor place: each wall, floor and ceiling has its own hand-drawn idea"""
import math, random
import numpy as np
import core as _C
from core import *
from core import _img
TAU = math.tau
def T(n, w, h, f, spec=0.): return soft("#ffffff", "th_" + n, _img("th_" + n, w, h, f), spec)
def shape(c, P, col, lw=0, close=True):
    for i, q in enumerate(P): (c.move_to if i == 0 else c.line_to)(*q)
    if close: c.close_path()
    rgb(c, col)
    if lw: c.fill_preserve(); ink(c, lw); c.stroke()
    else: c.fill()
def line(c, P, col, lw):
    for i, q in enumerate(P): (c.move_to if i == 0 else c.line_to)(*q)
    rgb(c, col); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def wave(c, W, H, y, a, n, ph, col): shape(c, [(0, H)] + [(W * i / 240, y + a * math.sin(TAU * n * i / 240 + ph) + a * .4 * math.sin(TAU * n * 2.3 * i / 240 + ph * 2)) for i in range(241)] + [(W, H)], col)
def star(c, x, y, r, col, n=5, k=.45, rot=0): shape(c, [(x + math.cos(rot - TAU / 4 + i * TAU / (2 * n)) * r * (1, k)[i % 2], y + math.sin(rot - TAU / 4 + i * TAU / (2 * n)) * r * (1, k)[i % 2]) for i in range(2 * n)], col)
def daisy(c, x, y, r, col="#fff6ea", mid="#ffb42e", n=8): [dot(c, x + math.cos(i * TAU / n) * r * .62, y + math.sin(i * TAU / n) * r * .62, r * .36, col) for i in range(n)]; dot(c, x, y, r * .36, mid)
def cloud(c, x, y, r, col="#fff6ea"): [dot(c, x + dx * r, y - dy * r, r * s, col) for dx, dy, s in ((-1.1, 0, .5), (-.45, .28, .7), (.35, .35, .75), (1.05, 0, .55), (0, -.05, .6))]
def scales(a, n=10):
    def f(c, W, H):
        s = W / n; rgb(c, a[0]); c.paint(); m = int(H / (s * .5)) + 3
        for j in range(-1, m):
            for i in range(-1, n + 1): x = (i + .5 * (j % 2) + .5) * s; y = (j + .0) * s * .5; r = s * .5; yy = H - y; c.arc(x, yy, r, 0, TAU); rgb(c, a[(i * 2 + j * 3) % len(a)]); c.fill_preserve(); c.set_source_rgba(.12, .08, .25, .55); c.set_line_width(s * .035); c.stroke()
    return f
# ------------------------------------------------------------------ hallway: one very long goose, one very long cat, a board game underfoot
def long_goose(c, W, H):
    rgb(c, "#0b6a72"); c.paint(); wave(c, W, H, H * .30, H * .07, 9, .4, "#0d7c80"); wave(c, W, H, H * .55, H * .08, 7, 2., "#0a5c69"); wave(c, W, H, H * .80, H * .06, 11, 1., "#084a5b"); r = random.Random(4)
    for k in range(46): x = W * (k + r.random()) / 46; y = H * r.uniform(.06, .94); (daisy(c, x, y, H * .050, "#ffb42e", "#ff5d3f") if k % 3 else star(c, x, y, H * .05, "#ff7f5a", 4, .35))
    P = []
    for i in range(1400): u = i / 1399; x = W * (.045 + .915 * u) + H * .30 * math.sin(u * TAU * 9); y = H * (.50 + .24 * math.sin(u * TAU * 9 + 1.45) * (1 if u > .012 else u / .012)); P.append((x, y))
    line(c, P, INKC, H * .225); line(c, P, "#fffaf0", H * .175)
    for k in range(9): i = 60 + k * 150; x, y = P[i]; line(c, [(x - H * .05, y - H * .08), (x + H * .05, y + H * .08)], ("#ff5d3f", "#ffb42e", "#14a89a")[k % 3], H * .045)
    x0, y0 = P[0]; c.save(); c.translate(x0 - H * .25, y0 + H * .12); c.scale(1.5, 1); c.arc(0, 0, H * .30, 0, TAU); c.restore(); rgb(c, "#fffaf0"); c.fill_preserve(); ink(c, H * .028); c.stroke()
    x, y = P[-1]; dot(c, x, y, H * .15, "#fffaf0", H * .028); shape(c, [(x + H * .10, y - H * .07), (x + H * .36, y + H * .03), (x + H * .10, y + H * .08)], "#ff7a1f", H * .026); dot(c, x + H * .03, y - H * .04, H * .028, INKC)
def long_cat(c, W, H):
    rgb(c, "#9c2350"); c.paint(); wave(c, W, H, H * .28, H * .08, 8, 1.1, "#b02c55"); wave(c, W, H, H * .58, H * .07, 10, 0, "#8a1d4b"); wave(c, W, H, H * .84, H * .05, 6, 2., "#6f1742"); r = random.Random(9)
    for k in range(40): x = W * (k + r.random()) / 40; y = H * r.uniform(.05, .95); (dot(c, x, y, H * .035, "#ffb42e") if k % 2 else daisy(c, x, y, H * .045, "#ffd6c2", "#14a89a", 6))
    P = [(W * (.04 + .90 * i / 1199), H * (.50 + .15 * math.sin(i / 1199 * TAU * 5.5))) for i in range(1200)]; line(c, P, INKC, H * .40); line(c, P, "#ff9a3a", H * .35)
    for i in range(20, 1190, 22): x, y = P[i]; line(c, [(x, y - H * .15), (x + H * .03, y - H * .02)], "#e0592a", H * .045)
    for i in range(50, 1190, 95): x, y = P[i]; shape(c, [(x - H * .05, y + H * .15), (x + H * .05, y + H * .15), (x + H * .06, H * .97), (x - H * .07, H * .97)], "#ff9a3a", H * .02)
    for k, (x, y) in enumerate((P[-1], P[520])):
        if k: continue
        dot(c, x, y, H * .27, "#ff9a3a", H * .028); [shape(c, [(x + q * H * .24, y - H * .12), (x + q * H * .22, y - H * .38), (x + q * H * .06, y - H * .25)], "#ff9a3a", H * .024) for q in (-1, 1)]; [dot(c, x + q * H * .10, y - H * .03, H * .045, "#fffaf0", H * .012) for q in (-1, 1)]; [dot(c, x + q * H * .10, y - H * .03, H * .018, INKC) for q in (-1, 1)]; dot(c, x, y + H * .07, H * .025, "#ff5d7a"); line(c, [(x - H * .08, y + H * .13), (x, y + H * .10), (x + H * .08, y + H * .13)], INKC, H * .016)
def skyband(seed):
    def f(c, W, H):
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#ffd08a")); g.add_color_stop_rgb(1, *hexc("#ff9a6e")); c.set_source(g); c.paint(); r = random.Random(seed)
        for k in range(9):
            x = W * (k + .5) / 9; dot(c, x, H * .95, H * .44, "#ffe7a8"); [line(c, [(x + math.cos(a) * H * .52, H * .95 - math.sin(a) * H * .52), (x + math.cos(a) * H * .68, H * .95 - math.sin(a) * H * .68)], "#ffe7a8", H * .05) for a in np.linspace(.15, math.pi - .15, 9)]
            cloud(c, x + W / 18 + r.uniform(-.2, .2) * H, H * r.uniform(.35, .55), H * .22)
            for j in range(3): q = x + W / 18 + (j - 1) * H * .42; yy = H * (.16 + .05 * (j % 2)); line(c, [(q - H * .10, yy - H * .05), (q, yy + H * .03), (q + H * .10, yy - H * .05)], "#8a2f5a", H * .035)
    return f
def boardgame(c, W, H):
    rgb(c, "#fff0d8"); c.paint(); r = random.Random(6)
    for _ in range(2600): x, y, s = r.uniform(0, W), r.uniform(0, H), r.uniform(4, 11); rgb(c, r.choice(("#f6c9a4", "#bfe0d4", "#f7d88c", "#eab8ae"))); c.save(); c.translate(x, y); c.rotate(r.uniform(0, 6)); c.rectangle(-s, -s * .6, 2 * s, 1.2 * s); c.fill(); c.restore()
    m = W / 4.7; f = lambda v: (W * .5 + W * .27 * math.sin(v * .62), H - v * m); cols = ("#ff6a47", "#14a89a", "#ffb42e", "#c23a66", "#2f86c8"); tx = {3: "HONK", 7: "GO BACK 3", 11: "LOSE A SHOE", 15: "TRIP", 19: "RUN", 23: "GOOSE!", 27: "HONK HONK", 31: "GO BACK 9", 35: "NAP"}
    line(c, [f(v) for v in np.arange(-.5, 23.6, .1)], INKC, m * .98); line(c, [f(v) for v in np.arange(-.5, 23.6, .1)], "#ffe2b0", m * .90)
    for k in range(40):
        v = .2 + k * .60; x, y = f(v); x2, y2 = f(v + .05); a = math.atan2(x2 - x, y - y2); c.save(); c.translate(x, y); c.rotate(a); s = m * .25
        c.new_path(); q = s * .30
        for cx, cy, a0 in ((s * 1.45 - q, -s + q, -TAU / 4), (s * 1.45 - q, s - q, 0), (-s * 1.45 + q, s - q, TAU / 4), (-s * 1.45 + q, -s + q, TAU / 2)): c.arc(cx, cy, q, a0, a0 + TAU / 4)
        c.close_path(); rgb(c, cols[k % 5]); c.fill_preserve(); ink(c, m * .018); c.stroke(); w_ = tx.get(k); word(c, w_ or str(k + 1), 0, s * (.22 if w_ else .48), s * (.58 if w_ and len(w_) < 7 else .40 if w_ else 1.25), "Lilita One", "#fff8ea"); c.restore()
def tiny_goose(st, x, y, z, yaw=0., s=1., c_="#fffaf0"):
    """a folded-paper goose on a string"""
    cy, sy = math.cos(yaw), math.sin(yaw); R_ = lambda V: np.array([(x + s * (a * cy - b * sy), y + s * (a * sy + b * cy), z + s * d) for a, b, d in V]); w_ = soft(c_); g_ = soft("#e9d7c6")
    st.put((R_([(0, -.26, .02), (.09, .02, .03), (0, .30, .05), (-.09, .02, .03), (0, 0, -.08)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)]), w_); st.put((R_([(.05, -.12, .03), (.05, .14, .03), (.50, .10, .17), (.34, -.08, .15)]), [(0, 1, 2, 3), (3, 2, 1, 0)]), g_); st.put((R_([(-.05, -.12, .03), (-.05, .14, .03), (-.50, .10, .17), (-.34, -.08, .15)]), [(3, 2, 1, 0), (0, 1, 2, 3)]), g_)
    V = R_([(0, -.24, .03), (0, -.44, .12), (0, -.52, .20)]); st.put(tube([tuple(q) for q in V], [s * .035, s * .024, s * .034], 7), w_, True); V = R_([(0, -.54, .20), (0, -.66, .18)]); st.put(tube([tuple(q) for q in V], [s * .020, s * .004], 6), soft("#ff7a1f"), True); st.put(tube([(x, y, z + .03 * s), (x, y, 3.4)], .004, 4), soft("#8a4a2a"))
def roofsky(c, W, H):
    rgb(c, "#35b7e6"); c.paint(); r = random.Random(12)
    for k in range(26): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(18, 40); c.save(); c.translate(x, y); c.scale(1.9, 1); cloud(c, 0, 0, q, "#e6f8ff"); c.restore()
def hallway2():
    S_ = Q.sets; HX, YA, YB, LW = S_.HX, S_.YA, S_.YB, S_.LW; st = Set("hall"); w = S_.P(); wl = soft("#ffb878"); L_ = YB - YA; dk = {-1: "#064650", 1: "#5c1238"}; hc = {-1: "#ffb42e", 1: "#fff0d8"}
    st.grid((-HX, YA, 0), (2 * HX, 0, 0), (0, L_, 0), T("board", 1504, 7360, boardgame, .35), (28, 130))
    mm = {-1: T("lgoose", 9200, 720, long_goose, .12), 1: T("lcat", 9200, 720, long_cat, .12)}; sb = {-1: T("sb0", 6000, 340, skyband(1)), 1: T("sb1", 6000, 250, skyband(5))}
    for s in (-1, 1):
        x = s * HX; a, b = ((x, YA, 0), (x, YB, 0)) if s < 0 else ((x, YB, 0), (x, YA, 0)); uy = (0, b[1] - a[1], 0)
        st.grid((a[0], a[1], 2.05), uy, (0, 0, .95 if s > 0 else 1.3), sb[s], (120, 8)); st.box((.36, L_, .12), (x - s * .18, (YA + YB) / 2, .06), soft("#3a1c3f"), .01); st.box((.40, L_, .07), (x - s * .19, (YA + YB) / 2, 1.985), soft("#ffb42e" if s < 0 else "#14a89a"), .012); st.grid((x - s * .30, a[1], .12), uy, (0, 0, 1.84), soft(dk[s]), (60, 4))
        n = 0; y = YA + LW / 2
        while y < YB:
            dr = (s == 1 and abs(y - 5.3) < .62) or (s == -1 and abs(y - 8.1) < .62) or (s == 1 and abs(y + 2.2) < .62); mine = s == -1 and abs(y - S_.MYL[1]) < LW / 2
            if mine: w.ly = y
            if not dr:
                # fish-scale crest above every locker
                st.put(ellipsoid((.035, LW * .47, .17), (x - s * .03, y, 2.03)), soft((("#ff6a47", "#ffd98a", "#14a89a") if s < 0 else ("#c23a66", "#ffb42e", "#fff0d8"))[n % 3]), True)
                if not mine:
                    h_ = (LW - .030) / 2; X = x - s * .3705; u0, u1 = ((y - h_ - YA) / L_, (y + h_ - YA) / L_) if s < 0 else ((YB - y - h_) / L_, (YB - y + h_) / L_); ya, yb = (y - h_, y + h_) if s < 0 else (y + h_, y - h_)
                    st.box((.05, LW - .030, 1.80), (x - s * .345, y, 1.05), soft(dk[s]), .014); st.put((np.array([(X, ya, .165), (X, yb, .165), (X, yb, 1.935), (X, ya, 1.935)]), [(0, 1, 2, 3)]), mm[s], uv=[(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
                    for k in range(3): st.put(ellipsoid((.008, .022, .022), (x - s * .372, y + (k - 1) * .09, 1.80 + (.02 if k == 1 else 0))), soft(dk[s]), True)
                    st.put(ellipsoid((.022, .035, .035), (x - s * .382, y + LW * .32, 1.06)), soft(hc[s]), True)
            n += 1; y += LW
        for dy, cd in (((5.3, "#14a89a"), (-2.2, "#ffb42e")) if s == 1 else ((8.1, "#ff6a47"),)):
            st.box((.46, 1.5, 2.06), (x - s * .15, dy, 1.03), wl, .01); st.box((.05, 1.14, 1.98), (x - s * .395, dy, .99), soft("#5c1238"), .01); st.box((.05, .98, 1.88), (x - s * .41, dy, .95), soft(cd), .015); st.put(ellipsoid((.02, .27, .27), (x - s * .432, dy, 1.40)), soft("#5c1238"), True); st.put(ellipsoid((.02, .22, .22), (x - s * .440, dy, 1.40)), flat("#bfeee6"), True); st.box((.05, .07, .05), (x - s * .45, dy + s * .36, .95), soft("#fff3d2"), .01)
    # far end, open to the yard
    st.grid((-HX, YB, 2.25), (2 * HX, 0, 0), (0, 0, 1.1), wl, (20, 6)); [st.box((.9, .1, 2.3), (q * (HX - .40), YB, 1.15), wl, .01) for q in (-1, 1)]; st.put(tube([(1.48 * math.cos(a), YB - .05, 1.72 + .62 * math.sin(a)) for a in np.linspace(0, math.pi, 30)], .07, 10), soft("#c23a66"), True); st.quad((-7, YB + 5, -.6), (14, 0, 0), (0, 0, 5.2), flat("#ffffff", "sky", _img("sky", 1400, 520, S_.sky))); st.grid((-6, YB, -.01), (12, 0, 0), (0, 5, 0), soft("#a8dc7a"), (10, 6))
    st.quad((-1.25, YB - .09, 2.40), (2.5, 0, 0), (0, 0, .30), soft("#ffffff", "ban", _img("ban", 1500, 180, S_.banner)))
    # greenhouse ribs with paper geese flying between them
    for k in range(15): y = YA + .8 + k * 1.55; st.put(tube([((HX + .02) * math.cos(a), y, 2.62 + .78 * math.sin(a)) for a in np.linspace(0, math.pi, 30)], .065, 10), soft(("#14a89a", "#ffb42e", "#ff6a47", "#c23a66")[k % 4]), True)
    for xx, zz in ((-1.5, 3.20), (0, 3.42), (1.5, 3.20)): st.put(tube([(xx, YA, zz), (xx, YB, zz)], .030, 8), soft("#fff0d8"), True)
    for k in range(8):
        for j, (dx, dy) in enumerate(((0, 0), (-.72, .62), (.72, .62))): tiny_goose(st, dx + .25 * math.sin(k * 2.1), -5.4 + k * 2.6 + dy, 2.86 - .05 * (j > 0) + .05 * math.sin(k * 3 + j), .12 * math.sin(k + j), .78)
    r = random.Random(3)
    for k in range(22):      # leaves growing along the ribs
        s = (-1, 1)[k % 2]; y = YA + .8 + (k % 15) * 1.55; q = r.uniform(.25, .7); P = [(s * (HX - .05) * math.cos(q + i * .10), y + .05 * math.sin(i * 1.7), 2.62 + .78 * math.sin(q + i * .10) - .05 - .05 * i) for i in range(5)]; st.put(tube(P, .012, 6), soft("#1f8a4f"), True); [st.put(ellipsoid((.06, .035, .09), (p[0], p[1] + .05 * (-1) ** i, p[2] - .05)), soft(("#2fa85a", "#56c06a")[i % 2]), True) for i, p in enumerate(P)]
    for y0 in (11.2, 3.6): st.box((.30, 1.5, .05), (HX - .16, y0, 2.22), soft("#8a3f2a"), .01); [st.put(lathe([(.05, 0), (.05, .03), (.015, .05), (.015, .11), (.07, .17), (.085, .27), (.075, .27), (.05, .18)], 20, c=(HX - .20, y0 + (k - 1.5) * .34, 2.245)), soft(("#ffc93a", "#dfe6f0", "#e8954a", "#ffc93a")[k]), True) for k in range(4)]
    for s, y, c in ((-1, 5.6, "#ff6a47"), (1, 7.7, "#ffb42e"), (-1, -1.4, "#ffb42e"), (1, 1.95, "#14a89a")): st.box((.22, .34, .46), (s * 1.80, y, .24), soft(c), .07); st.box((.09, .25, .20), (s * 1.67, y, .17), soft(mix(c, "#ffffff", .30)), .035); st.box((.01, .20, .014), (s * 1.622, y, .225), soft("#fff3d2"), .003); st.put(tube([(s * 1.80, y - .05, .46), (s * 1.80, y - .03, .53), (s * 1.80, y + .03, .53), (s * 1.80, y + .05, .46)], .014, 10), soft("#3b2a44"), True)
    st.put(ellipsoid(.13, (-1.60, 9.05, .13)), soft("#ff7a2a"), True)
    for x, y in ((-1.72, 13.6), (1.72, 13.9), (-1.70, 9.6)):      # giant mushrooms instead of pot plants
        for k, (dx, dy, h_, cr) in enumerate(((0, 0, .72, .26), (.18, -.18, .44, .17), (-.12, -.22, .30, .13))): cx = clamp(x + dx, -1.75, 1.75); st.put(lathe([(.07 * cr / .2, 0), (.05 * cr / .2, h_ * .5), (.06 * cr / .2, h_)], 16, c=(cx, y + dy, 0)), soft("#fff0d8"), True); st.put(lathe([(cr, 0), (cr * .96, cr * .22), (cr * .62, cr * .62), (0, cr * .80)], 24, c=(cx, y + dy, h_ - .02)), soft(("#ff5d3f", "#c23a66", "#ffb42e")[k]), True); [st.put(ellipsoid(cr * .13, (cx + math.cos(a) * cr * .66, y + dy + math.sin(a) * cr * .66, h_ + cr * .48)), soft("#fff6ea"), True) for a in np.arange(5) * TAU / 5]
    st.put(lathe([(.16, 0), (.19, .02), (.21, .58), (.225, .60), (.225, .64), (.19, .645)], 28, c=(1.72, 12.7, 0)), soft("#14a89a"), True); st.put(tube([(1.66, 8.45, .44), (1.66, 9.95, .44)], .13, 16), soft("#ffb42e"), True); st.put(tube([(1.66, 9.95, .44), (1.66, 10.25, .62)], [.13, .05], 12), soft("#ffb42e"), True); [st.put(tube([(1.66 + a * .09, 9.2 + q * .55, .36), (1.66 + a * .10, 9.2 + q * .55, 0)], .04, 8), soft("#c9731a"), True) for q in (-1, 1) for a in (-1, 1)]
    sk = Set("roofsky"); sk.grid((-16, -24, 5.2), (0, 70, 0), (32, 0, 0), flat("#ffffff", "roofsky", _img("roofsky", 1800, 1200, roofsky), 1.), (4, 4)); sk.build().visible_shadow = False
    w.ob = st.finish(rays=12); S_.shafts(w); _C.__dict__  # dust in the sunbeams
    L = empty("ld"); w.door = L; y = w.ly; x = -HX; inn = Set("inn"); inn.box((.02, LW - .03, 1.80), (x + .02, y, 1.05), soft("#14807f"), .002); inn.box((.30, LW - .04, .02), (x + .17, y, 1.52), soft("#0a4d58"), .002)
    for i, (c, h) in enumerate((("#ff5a36", .24), ("#ffe9c9", .28), ("#58b368", .22), ("#ffb31a", .26), ("#b34a8a", .2))): inn.box((.18, .05, h), (x + .19, y - .15 + i * .062, 1.53 + h / 2), soft(c), .006)
    inn.box((.2, .26, .16), (x + .2, y, .24), soft("#ff8f3a"), .03); inn.finish(rays=10); sp = S_.setprop
    sp("ldb", rbox((.05, LW - .030, 1.80), (0, 0, 0), .014), "#ff8a1f", L, .8)
    for z in (.67, .61, .55): sp("ldv", rbox((.012, .20, .020), (.028, 0, z), .004), "#c9560a", L)
    prop("ldh", rbox((.022, .030, .15), (.036, LW * .32, .01), .006), cel("#f3f0e4"), L, .6, False); prop("ldn", rbox((.008, .11, .06), (.027, 0, .75), .002), cel("#fff3d2"), L, 0, False)
    w.doorhome = (x + .345, y, 1.05); L.location = w.doorhome; w.screws = [prop(f"scr{i}", lathe([(.010, 0), (.016, .004), (.016, .014)], 10), cel("#d9dde6"), None, .4) for i in range(4)]
    t = empty("tb"); w.table = t; prop("tt", rbox((1.25, .74, .06), (0, 0, .93), .025), cel("#ffb765", "#d98344"), t, 1., False); prop("te", rbox((1.27, .76, .03), (0, 0, .90), .012), cel("#e0342c"), t, .6, False)
    for a in (-1, 1): [prop("tl", tube([(a * .50, b * .27, .89), (a * .54, b * .31, .02)], .026, 12), cel("#e9edf5"), t, .8) for b in (-1, 1)]
    w.all = []; return w
# ------------------------------------------------------------------ rooms
def kitchen2():
    """the kitchen with pickle wallpaper, daisy tiles, plum cupboards and a scalloped awning"""
    S_ = Q.sets; old, f0 = S_.soft, S_.floor_tex; W_ = T("kitw", 2000, 2066, pickles); F_ = T("kitf", 1024, 1024, petals("#fff0d8", "#ff8f6a", "#0f8a86"), .6); C_ = {"#12a06c": "#7a2450", "#25c486": "#a8336a", "#fff8ea": "#ffe2b4"}
    S_.soft = lambda col, name=None, tex=None, spec=0.: W_ if col == "#a4d9ff" else F_ if name == "kfloor" else old(C_.get(col, col) if name is None else col, name, tex, spec)
    try: k = S_.kitchen(0.)
    finally: S_.soft = old
    st = Set("kx"); [st.put(ellipsoid((.105, .035, .13), (-2.74 + .205 * i, 1.10, 1.92)), soft(("#ff6a47", "#fff3dc")[i % 2]), True) for i in range(12)]; st.box((2.5, .10, .05), (-1.62, 1.10, 1.95), soft("#ffb42e"), .01)
    for i in range(3): cx = -2.45 + i * .78; st.put(ellipsoid((.05, .03, .05), (cx + .22, 1.105, 2.10)), soft("#ffb42e"), True); st.put(tube([(cx + .25 * math.cos(a), 1.108, 2.24 + .26 * math.sin(a)) for a in np.linspace(0, math.pi, 20)], .014, 6), soft("#ffb42e"), True)
    for i, x in enumerate((-.30, .02, .34)): st.put(lathe([(0, 0), (.13, .005), (.14, .03), (.0, .03)], 24, c=(0, 0, 0)) if False else ellipsoid((.14, .03, .14), (x + 0, 1.46, 2.30 - .10 * (i % 2))), soft(("#ff6a47", "#ffb42e", "#0f8a86")[i]), True); st.put(tube([(x, 1.45, 2.44 - .10 * (i % 2)), (x, 1.45, 2.72)], .018, 8), soft("#5c1238"), True)
    st.put(tube([(-.50, 1.44, 2.72), (.56, 1.44, 2.72)], .018, 8), soft("#ffb42e"), True); st.finish(rays=8); return k
def pickle(c, x, y, s, a, col="#3f9a4a", face=True):
    c.save(); c.translate(x, y); c.rotate(a); line(c, [(-s, 0), (-s * .3, s * .12), (s * .4, s * .10), (s, -s * .05)], "#1f5a3a", s * .78); line(c, [(-s, 0), (-s * .3, s * .12), (s * .4, s * .10), (s, -s * .05)], col, s * .66)
    for k in range(7): dot(c, (-.9 + k * .3) * s, s * (.22 * (-1) ** k + .06), s * .055, "#8fd06a")
    if face: [dot(c, q * s * .18, -s * .02, s * .085, "#fff8ea") for q in (-1, 1)]; [dot(c, q * s * .18, -s * .01, s * .04, INKC) for q in (-1, 1)]; c.arc(0, s * .08, s * .12, .2, 2.9); ink(c, s * .04); c.stroke()
    c.restore()
def pickles(c, W, H):
    rgb(c, "#7ed3bf"); c.paint(); r = random.Random(3); n = 5; s = W / n
    for j in range(int(H / s * 1.15) + 2):
        for i in range(-1, n + 1):
            x = (i + .5 + .5 * (j % 2)) * s; y = (j + .4) * s * .87; k = (i * 2 + j) % 3
            if k == 0: pickle(c, x, y, s * .24, r.uniform(-.9, .9))
            elif k == 1: daisy(c, x, y, s * .17, "#fff6ea", "#ffb42e", 9)
            else: dot(c, x, y, s * .17, "#ff6a47", s * .018); dot(c, x, y, s * .125, "#ff9478"); [dot(c, x + math.cos(a) * s * .075, y + math.sin(a) * s * .075, s * .025, "#ffe2b0") for a in np.arange(6) * TAU / 6]
            dot(c, x + s * .5, y, s * .035, "#3fae9a"); dot(c, x + s * .25, y + s * .43, s * .022, "#fff6ea")
def petals(a, b, line_):
    def f(c, W, H):
        n = 4; s = W / n; rgb(c, a); c.paint()
        for j in range(-1, n + 1):
            for i in range(-1, n + 1):
                x, y = (i + .5) * s, (j + .5) * s
                for q in range(4): c.save(); c.translate(x, y); c.rotate(TAU / 8 + q * TAU / 4); c.scale(1, .42); c.arc(s * .34, 0, s * .32, 0, TAU); c.restore(); rgb(c, b); c.fill()
                dot(c, x, y, s * .10, line_); dot(c, x + s / 2, y + s / 2, s * .09, line_)
    return f
def planks(cols, lab=None, n=14, seed=2, seam="#7a3a22"):
    def f(c, W, H):
        r = random.Random(seed)
        for j in range(n):
            x = -r.uniform(0, W * .15)
            while x < W: L = r.uniform(W * .10, W * .24); rgb(c, r.choice(cols)); c.rectangle(x, j * H / n, L + 1, H / n + 1); c.fill(); c.set_source_rgba(*hexc(seam), .55); c.set_line_width(W * .002); c.rectangle(x, j * H / n, L, H / n); c.stroke(); [(c.move_to(x + L * .1, (j + u) * H / n), c.curve_to(x + L * .35, (j + u - .12) * H / n, x + L * .6, (j + u + .12) * H / n, x + L * .9, (j + u) * H / n), c.set_source_rgba(*hexc(seam), .22), c.stroke()) for u in (.3, .65)]; x += L
        if lab: lab(c, W, H)
    return f
def herring(cols, seam, n=10):
    def f(c, W, H):
        s = W / n; rgb(c, seam); c.paint(); r = random.Random(4)
        for i in range(-2, 2 * n + 2):
            for j in range(-2, n * 4):
                x, y = i * s * .707 * 1, j * s * .5; c.save(); c.translate(i * s * .72, j * s * .36); c.rotate(TAU / 8 * (1 if i % 2 else -1)); rgb(c, r.choice(cols)); c.rectangle(-s * .52, -s * .115, s * 1.04, s * .23); c.fill(); c.restore()
    return f
def spiral(c, W, H):
    for k, (c1, w_) in enumerate((("#0e7f86", .050), ("#fff3dc", .012))): line(c, [(W / 2 + math.cos(a) * W * .026 * a, H / 2 + math.sin(a) * H * .026 * a) for a in np.arange(.6, 19, .04)], c1, W * w_)
    goose(c, W / 2, H / 2 + 10, W / 1700); [star(c, W * x, H * y, W * .035, "#e8402f") for x, y in ((.07, .08), (.93, .08), (.07, .92), (.93, .92))]
def gymwall(side):
    def f(c, W, H):
        rgb(c, "#0c566e"); c.paint(); cx, cy = W * (.5 if side else .36), H * .60
        for k in range(18): a = k * TAU / 18; shape(c, [(cx, cy), (cx + math.cos(a) * W, cy + math.sin(a) * W), (cx + math.cos(a + TAU / 36) * W, cy + math.sin(a + TAU / 36) * W)], "#11708a")
        dot(c, cx, cy, H * .34, "#ffb42e"); dot(c, cx, cy, H * .28, "#ff8a3a")
        for k, (x, h_, col) in enumerate(((.02, .44, "#0a4560"), (.22, .60, "#08384f"), (.50, .46, "#0a4560"), (.74, .66, "#08384f"), (.98, .48, "#0a4560"))): w_ = W * .22; X = W * x; t_ = H * (1 - h_); shape(c, [(X - w_, H), (X, t_), (X + w_, H)], col); q = .24; shape(c, [(X, t_), (X + w_ * q, t_ + H * h_ * q), (X + w_ * q * .4, t_ + H * h_ * q * .75), (X, t_ + H * h_ * q * 1.15), (X - w_ * q * .45, t_ + H * h_ * q * .75), (X - w_ * q, t_ + H * h_ * q)], "#fff3dc")
        for x in ((.86,) if side else (.93, .10)): goose(c, W * x, H * .32, H / 900, -1 if x > .5 else 1)
    return f
def sauce(seed):
    def f(c, W, H):
        rgb(c, "#ffd488"); c.paint(); r = random.Random(seed)
        for k in range(7): x = W * (k + .5) / 7 + r.uniform(-30, 30); y = H * r.uniform(.10, .30); q = H * r.uniform(.05, .075); dot(c, x, y, q, "#9a4a2c", q * .16); [dot(c, x + q * a, y + q * b, q * .13, "#7a3420") for a, b in ((-.3, -.2), (.3, .1), (0, .45))]; line(c, [(x - q * 1.7, y + q * .5), (x, y + q * .95), (x + q * 1.7, y - q * .4)], "#fff6ea", q * .18)
        wave(c, W, H, H * .47, H * .030, 7, seed, "#ff7a4a"); wave(c, W, H, H * .52, H * .035, 6, 1 + seed, "#d63a30")
        for j in range(13): y0 = H * (.58 + .036 * j); line(c, [(W * i / 300, y0 + H * .020 * math.sin(i * .21 + j * 1.3 + seed) + H * .012 * math.sin(i * .53 + j)) for i in range(301)], ("#ffe3a0", "#ffd07a", "#f2b25c")[j % 3], H * .013)
    return f
def plates(c, W, H):
    rgb(c, "#0f8f8a"); c.paint(); n = 5; s = W / n
    for j in range(-1, int(H / s * 1.2) + 2):
        for i in range(-1, n + 1): x = (i + .5 + .5 * (j % 2)) * s; y = (j + .5) * s * .866; [dot(c, x, y, s * q, col) for q, col in ((.47, "#fff3dc"), (.43, "#ff6a47" if (i + j) % 2 else "#ffb42e"), (.38, "#fff3dc"), (.25, "#ffe3c0"))]
def chalk(seed, wd=()):
    def f(c, W, H):
        rgb(c, "#123f4a"); c.paint(); r = random.Random(seed)
        for _ in range(26): c.set_source_rgba(1, 1, 1, .018); c.arc(r.uniform(0, W), r.uniform(0, H), r.uniform(60, 220), 0, TAU); c.fill()
        cs = ("#fff6ea", "#ffcf5a", "#ff9ec2", "#8fe3d0"); L = H * .008; n = int(W / H * 3.2)
        for i in range(n):
            for j in range(3):
                x = W * (i + .5 + r.uniform(-.14, .14)) / n; y = H * (.17 + .30 * j + r.uniform(-.04, .04)); k = (i * 5 + j * 3 + seed) % 11; s = H * .085; rgb(c, cs[(i + j) % 4]); c.set_line_width(L); c.set_line_cap(1); c.new_path()
                if k == 0: c.arc(x, y, s, 0, TAU); c.stroke(); c.save(); c.translate(x, y); c.scale(1.6, .35); c.arc(0, 0, s, 0, TAU); c.restore(); c.stroke()
                elif k == 1: word(c, "E = MC HONK", x, y, s * .8, "Gochi Hand", cs[(i + j) % 4])
                elif k == 2: c.move_to(x - s, y + s); c.line_to(x + s, y + s); c.line_to(x - s, y - s); c.close_path(); c.stroke()
                elif k == 3: [(c.move_to(x - s, y - s + q * s * .5), c.line_to(x - s + r.uniform(1, 2) * s, y - s + q * s * .5), c.stroke()) for q in range(5)]
                elif k == 4: c.move_to(x, y + s); c.line_to(x - s * .5, y + s * .5); c.line_to(x - s * .5, y - s * .4); c.curve_to(x - s * .4, y - s, x, y - s * 1.3, x, y - s * 1.3); c.curve_to(x, y - s * 1.3, x + s * .4, y - s, x + s * .5, y - s * .4); c.line_to(x + s * .5, y + s * .5); c.close_path(); c.stroke(); c.arc(x, y - s * .3, s * .2, 0, TAU); c.stroke()
                elif k == 5: word(c, "7 x 8 = ?", x, y, s * .95, "Gochi Hand", cs[(i + j) % 4])
                elif k == 6: [(c.move_to(x + s * math.cos(a) * .3, y + s * math.sin(a) * .3), c.line_to(x + s * math.cos(a), y + s * math.sin(a)), c.stroke()) for a in np.arange(8) * TAU / 8]; c.arc(x, y, s * .28, 0, TAU); c.stroke()
                elif k == 7: [(c.save(), c.translate(x, y), c.rotate(a), c.scale(1, .36), c.arc(0, 0, s, 0, TAU), c.restore(), c.stroke()) for a in (0, TAU / 6, TAU / 3)]
                elif k == 8: [(c.move_to if q == 0 else c.line_to)(x - s + q * s * .25, y + s * .6 * math.sin(q * 1.57)) for q in range(9)]; c.stroke()
                elif k == 9: c.arc(x, y, s * .8, 0, TAU); c.stroke(); [(c.arc(x + q * s * .28, y - s * .15, s * .07, 0, TAU), c.fill()) for q in (-1, 1)]; c.arc(x, y + s * .05, s * .4, .3, 2.8); c.stroke()
                else: word(c, "remember the 2", x, y, s * .66, "Gochi Hand", cs[(i + j) % 4])
    return f
def graph(c, W, H):
    rgb(c, "#fff6e2"); c.paint(); n = 24
    for i in range(n + 1): c.set_source_rgba(.10, .55, .62, .75 if i % 4 == 0 else .32); c.set_line_width(W * (.0032 if i % 4 == 0 else .0016)); c.move_to(W * i / n, 0); c.line_to(W * i / n, H); c.move_to(0, H * i / n); c.line_to(W, H * i / n); c.stroke()
    line(c, [(W * i / 200, H * (.55 - .30 * math.sin(i * .055))) for i in range(201)], "#ff5d3f", W * .014); [dot(c, W * x, H * (.55 - .30 * math.sin(x * 200 * .055)), W * .018, "#ffb42e", W * .003) for x in (.1, .3, .5, .7, .9)]
def bubbles(c, W, H):
    scales(("#ff7f66", "#ff977c", "#ffae92", "#ffc4a6"), 9)(c, W, H); r = random.Random(5)
    for _ in range(16): x, y, s = r.uniform(0, W), r.uniform(0, H * .6), r.uniform(.015, .045) * W; c.arc(x, y, s, 0, TAU); c.set_source_rgba(1, 1, 1, .45); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(s * .14); c.stroke(); dot(c, x - s * .35, y - s * .35, s * .18, "#ffffff")
def pebbles(c, W, H):
    rgb(c, "#0c6f74"); c.paint(); r = random.Random(8); n = 11; s = W / n
    for j in range(-1, n + 2):
        for i in range(-1, n + 1): x = (i + .5 * (j % 2) + .5 + r.uniform(-.06, .06)) * s; y = (j + .5) * s * .9; dot(c, x, y, s * r.uniform(.40, .46), r.choice(("#14a89a", "#56c9b6", "#ffe7bf", "#1f8f94")), 0, s * r.uniform(.34, .42))
def forest(c, W, H):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#12324a")); g.add_color_stop_rgb(1, *hexc("#1f6f62")); c.set_source(g); c.paint(); r = random.Random(2)
    for L_, col in ((0, "#174f55"), (1, "#124348"), (2, "#0e353d")):
        for k in range(9): x = W * (k + r.random()) / 9; w_ = W * (.016 + .008 * L_); shape(c, [(x - w_, H), (x - w_ * .6, 0), (x + w_ * .6, 0), (x + w_, H)], col); [dot(c, x + r.uniform(-.06, .06) * W, r.uniform(0, H * .22), W * r.uniform(.03, .055), col) for _ in range(5)]
    for k in range(7): x, y = W * (k + .5) / 7, H * r.uniform(.14, .40); [dot(c, x + q * W * .011, y, W * .0095, "#ffd35a") for q in (-1, 1)]; [dot(c, x + q * W * .011, y, W * .004, INKC) for q in (-1, 1)]
    for _ in range(50): dot(c, r.uniform(0, W), r.uniform(0, H), W * .0022, "#fff0a8")
def swoosh(ph=0):
    def f(c, W, H):
        rgb(c, "#ffe2b4"); c.paint()
        for k, col in enumerate(("#14807f", "#1fa89a", "#ffb42e", "#ff7f45", "#d93a4a", "#8a2450")): line(c, [(W * (-.05 + 1.1 * i / 120), H * (.84 - .075 * k - .36 / (1 + math.exp(-(i / 120 - .5 + ph) * 11)))) for i in range(121)], col, H * .078)
        [dot(c, W * .85, H * .86 if ph == 0 else H * .9, H * (.11 - .03 * i), ("#d93a4a", "#ffe2b4", "#ffb42e")[i]) for i in range(3)]
    return f
def zigzag(cols, n=12):
    def f(c, W, H):
        for j in range(-2, n + 2): shape(c, [(W * i / 16, H * (j + (.9 if i % 2 else 0)) / n) for i in range(17)] + [(W * i / 16, H * (j + 1.02 + (.9 if i % 2 else 0)) / n) for i in range(16, -1, -1)], cols[j % len(cols)])
    return f
def portrait(i):
    """old school principals. all of them geese"""
    def f(c, W, H):
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); dot(c, W / 2, H / 2, W * .47, "#ffb42e", W * .025, H * .48); dot(c, W / 2, H / 2, W * .38, ("#0f6f74", "#8a2450", "#1f4f8f", "#b8432f")[i % 4], W * .02, H * .40); c.save(); c.arc(W / 2, H / 2, W * .37, 0, TAU); c.new_path(); goose(c, W * .58, H * .68, W / 420); c.restore()
        if i % 4 == 0: shape(c, [(W * .38, H * .36), (W * .62, H * .36), (W * .60, H * .33), (W * .56, H * .33), (W * .56, H * .20), (W * .44, H * .20), (W * .44, H * .33), (W * .38, H * .33)], "#20264a", W * .012)
        elif i % 4 == 1: dot(c, W * .47, H * .44, W * .05, "#fff6ea", W * .014)
        elif i % 4 == 2: shape(c, [(W * .42, H * .34), (W * .48, H * .18), (W * .56, H * .36)], "#ff5d3f", W * .012)
    return f
def whale(c, W, H):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#0f2d63")); g.add_color_stop_rgb(1, *hexc("#12687f")); c.set_source(g); c.paint(); r = random.Random(4); [star(c, r.uniform(0, W), r.uniform(0, H * .55), r.uniform(.003, .009) * W, r.choice(("#ffd35a", "#ffe9b0", "#8fe3d0")), 4, .35) for _ in range(70)]
    wave(c, W, H, H * .66, H * .022, 6, .4, "#0f7a8c"); wave(c, W, H, H * .74, H * .022, 5, 2., "#0c6478"); wave(c, W, H, H * .83, H * .020, 7, 1., "#0a4f66")
    x, y, s = W * .475, H * .36, W * .062; c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-1.5, .05); c.curve_to(-1.5, -.75, -.3, -.85, .5, -.45); c.curve_to(.9, -.25, 1.2, -.25, 1.45, -.55); c.curve_to(1.35, -.8, 1.35, -.95, 1.5, -1.1); c.curve_to(1.6, -.9, 1.7, -.82, 1.85, -.80); c.curve_to(2.0, -.85, 2.15, -.95, 2.3, -1.0); c.curve_to(2.25, -.7, 2.0, -.5, 1.75, -.48); c.curve_to(1.6, .1, .9, .72, -.3, .72); c.curve_to(-1.2, .72, -1.5, .5, -1.5, .05); c.close_path(); rgb(c, "#3f8fc2"); c.fill_preserve(); c.set_source_rgb(*hexc("#0a2a50")); c.set_line_width(.055); c.stroke()
    c.move_to(-1.47, .18); c.curve_to(-.9, .42, .2, .40, 1.0, .28); c.curve_to(.6, .6, .1, .70, -.3, .70); c.curve_to(-1.2, .70, -1.45, .5, -1.47, .18); rgb(c, "#ffe7bf"); c.fill(); c.set_source_rgb(*hexc("#0a2a50")); c.set_line_width(.05); c.arc(-.95, -.02, .13, .2, 2.94); c.stroke(); c.restore()
    for k in range(7): star(c, x - s * 1.0 + k * s * .33, y - s * .3 - .12 * s * (k % 2), s * .07, "#ffd35a", 4, .4)
def moonrug(c, W, H):
    rgb(c, "#ffcf5a"); c.paint(); [dot(c, W * x, H * y, W * r_, "#f2b53a") for x, y, r_ in ((.28, .26, .07), (.72, .30, .05), (.62, .78, .08), (.24, .66, .05))]; [(c.arc(W * x, H * .48, W * .085, .2, 2.94), ink(c, W * .016), c.stroke()) for x in (.36, .64)]; c.arc(W * .5, H * .58, W * .09, .3, 2.84); c.stroke()
def arcs(c, W, H):
    rgb(c, "#ffcf8a"); c.paint(); n = 4; s = W / n
    for j in range(-1, int(H / (s * .5)) + 3):
        for i in range(-1, n + 1): x = (i + .5 * (j % 2) + .5) * s; y = H - (int(H / (s * .5)) + 1 - j) * s * .5; [dot(c, x, y + s * .5, s * q, col) for q, col in ((.5, "#8a2f45"), (.42, "#e0533a"), (.33, "#ff9a3a"), (.24, "#ffcf8a"), (.13, "#14a89a"))]
def ceil_tex(n):
    def f(c, W, H):
        if n == "caf":
            for i in range(14): rgb(c, ("#ff6a47", "#fff3dc")[i % 2]); c.rectangle(W * i / 14, 0, W / 14 + 1, H); c.fill()
        elif n == "cls":
            rgb(c, "#0f2f4a"); c.paint(); r = random.Random(3); P = [(r.uniform(.03, .97) * W, r.uniform(.03, .97) * H) for _ in range(60)]; [line(c, [P[i], P[i + 1]], "#3f7f9a", W * .002) for i in range(0, 50, 2)]; [star(c, x, y, W * .010, "#ffe9b0", 4, .35) for x, y in P]
        elif n == "bdr": rgb(c, "#0f2450"); c.paint(); r = random.Random(7); [star(c, r.uniform(0, W), r.uniform(0, H), W * r.uniform(.006, .018), "#ffd35a", 5) for _ in range(60)]
        elif n == "bth": scales(("#ffe7cf", "#fff3e4", "#ffd9ba"), 8)(c, W, H)
        elif n == "lib":
            rgb(c, "#123f3a"); c.paint(); r = random.Random(1)
            for _ in range(240): c.save(); c.translate(r.uniform(0, W), r.uniform(0, H)); c.rotate(r.uniform(0, 6)); c.scale(1, .45); c.arc(0, 0, W * .035, 0, TAU); c.restore(); rgb(c, r.choice(("#1f8a4f", "#2fa85a", "#56b86a", "#17694a", "#e8a53a"))); c.fill()
        elif n == "liv": [dot(c, W / 2, H / 2, W * (.72 - .06 * k), ("#ffe2b4", "#ffcf8a")[k % 2]) for k in range(12)]
        elif n == "gym": zigzag(("#123f52", "#0c566e"), 8)(c, W, H)
        else: zigzag(("#fff0d0", "#ffdca0"), 10)(c, W, H)
    return f
def planets(st, H=3.9):
    for x, y, z, r, col, ring in ((-3.1, -.4, 2.95, .22, "#ff8a3a", 0), (-1.5, .9, 3.25, .15, "#8fe3d0", 0), (.1, -.2, 3.05, .30, "#ffcf5a", 1), (1.7, .9, 3.2, .17, "#ff6a7f", 0), (3.3, -.5, 3.0, .24, "#4fa0e8", 0), (-.6, -2.4, 3.1, .18, "#c98a4f", 0), (2.2, -2.4, 3.1, .20, "#ff8a3a", 1)):
        st.put(ellipsoid(r, (x, y, z)), soft(col), True); st.put(tube([(x, y, z + r), (x, y, H)], .006, 5), soft("#fff6ea")); ring and st.put(tube([(x + math.cos(a) * r * 1.7, y + math.sin(a) * r * 1.7, z + .35 * r * math.cos(a)) for a in np.linspace(0, TAU, 36)], .018, 6), soft("#fff0d0"), True)
def holds(st, hw, y0, y1, seed=1):
    r = random.Random(seed)
    for s in (-1, 1): [st.put(ellipsoid((.07, r.uniform(.07, .14), r.uniform(.06, .11)), (s * (hw - .02), r.uniform(y0, y1), r.uniform(.5, 4.2))), soft(r.choice(("#ffb42e", "#ff5d3f", "#14c0a8", "#fff3dc", "#e0346a"))), True) for _ in range(46)]
ROOMS = {  # wall back, wall side, floor (each with its pixel size)
    "gym": lambda: (T("gw", 1800, 700, gymwall(0)), T("gs", 1600, 720, gymwall(1)), T("gf", 1800, 1600, planks(("#e8934a", "#dd8840", "#f0a257"), spiral), .7)),
    "caf": lambda: (T("cw", 2400, 720, sauce(1)), T("cs", 2200, 720, sauce(4)), T("cfp", 2400, 2250, plates, .8)),
    "cls": lambda: (T("kw", 2000, 750, chalk(2)), T("ks", 1900, 770, chalk(5)), T("kf", 1400, 1300, graph, .3)),
    "bth": lambda: (T("bw", 1200, 740, bubbles), T("bs", 1200, 740, bubbles), T("bf", 900, 900, pebbles, .5)),
    "lib": lambda: (T("lw", 1700, 800, forest), T("ls", 1600, 800, forest), T("lf", 1100, 1000, herring(("#d98a45", "#c97838", "#e8a05a"), "#6f3524"), .3)),
    "str": lambda: (T("sw", 1900, 1000, swoosh()), T("ss", 1700, 1000, swoosh(.1)), T("sf", 1200, 1100, zigzag(("#14807f", "#ffe2b4", "#ff7f45", "#ffe2b4")), .4)),
    "bdr": lambda: (T("dw", 1900, 1000, whale), T("ds", 1900, 1000, whale), T("df", 1100, 1150, planks(("#b8653a", "#a85a34", "#c47345")), .2)),
    "liv": lambda: (T("vw", 1800, 810, arcs), T("vs", 1700, 810, arcs), T("vf", 1200, 1140, herring(("#b8653a", "#a3552f", "#c97a48"), "#5f2a24"), .3)),
}

def sunfloor(c, W, H):
    """a painted sun with thousands of stones around it"""
    rgb(c, "#f4b27a"); c.paint(); cx, cy = W / 2, H / 2; cols = ("#ffd9a0", "#ee8a5a", "#ffe9c8", "#d9614f", "#f7bd6a")
    for j in range(40, 0, -1):
        r0 = W * .0165 * j; n = max(8, int(j * 3.2)); off = (j % 2) * .5
        for i in range(n): a0, a1 = TAU * (i + off) / n, TAU * (i + 1 + off) / n; c.new_path(); c.arc(cx, cy, r0, a0 + .035 / j * 4, a1); c.arc_negative(cx, cy, r0 - W * .0140, a1, a0 + .035 / j * 4); c.close_path(); rgb(c, cols[(j // 2 + (i * 5 // max(1, n // 8))) % 5]); c.fill()
def schoolfront(c, W, H):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#0f7f8f")); g.add_color_stop_rgb(1, *hexc("#14a89a")); c.set_source(g); c.paint()
    wave(c, W, H, H * .70, H * .05, 5, .5, "#0f6a80"); wave(c, W, H, H * .84, H * .04, 7, 2., "#0c5570")
    for x, k in ((.16, 1), (.84, -1)): goose(c, W * x, H * .58, H / 620, k)
    for i, x in enumerate((.33, .43, .57, .67)): X = W * x; dot(c, X, H * .36, H * .125, ("#ffb42e", "#ff6a47")[i % 2]); dot(c, X, H * .36, H * .098, "#bff0ee"); line(c, [(X - H * .098, H * .36), (X + H * .098, H * .36)], ("#ffb42e", "#ff6a47")[i % 2], H * .018); line(c, [(X, H * .262), (X, H * .458)], ("#ffb42e", "#ff6a47")[i % 2], H * .018)
    for k in range(18): star(c, W * (k + .5) / 18, H * (.08 + .03 * (k % 2)), H * .030, ("#ffb42e", "#fff3dc")[k % 2], 5)
    word(c, "RIDGE HILL", W * .5, H * .20, H * .105, "Lilita One", "#fff3dc", H * .014)
