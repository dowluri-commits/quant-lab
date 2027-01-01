"""DOWLURI pilot: the coffee shop. Set, cast, acting and cameras (Blender, all original).
python cafe.py still t1,t2,.. WIDTH SAMPLES OUTDIR | python cafe.py range F0 F1 STEP WIDTH SAMPLES OUTDIR"""
import sys, os, math, random, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../engine3d")]
import bpy
import numpy as np
from mathutils import Matrix, Vector
import toon3d as T
import art
from toon3d import key, lerp, smooth, wob, clamp, ellipsoid as E, tube as TU, rbox, lathe, mat, hexc

TD = os.environ.get("TMDIR", HERE)          # timing folder: the pilot, or a longer episode
TM = json.load(open(os.path.join(TD, "tm.json")))
q, V, ENV = TM["T"], TM["L"], TM["env"]
B, C, D, TAP, DECL, EE, F, STARE, COUGH, BUZZ, H, NOTIF, I, J, K, M, N, TITLE, END = [q[k] for k in
    "B C D TAP DECL E F STARE COUGH BUZZ H NOTIF I J K M N TITLE END".split()]
FPS = 30


def m(name, h, **k):
    return mat(name, hexc(h), **k)


# ================================================================== SET
def build_set():
    S = T.Static("room")
    cream, green, rail, wood, woodd, top = m("wall", "#6fcfd0"), m("panel", "#cf2f64"), m("rail", "#ffb21f"), m("shelf", "#2750bd"), m("beam", "#0f6672"), m("top", "#ff6a2b", spec=0.5, rough=0.25)
    dark, white, black = m("dark", "#2b2430"), m("white", "#f7f3ea"), m("black", "#1d1a20", spec=0.5, rough=0.3)
    planks = [m(f"pl{i}", h) for i, h in enumerate(("#1f6fb8", "#12a594", "#2750bd", "#0f7f8c"))]
    x0, x1, y0, y1, zt = -3.3, 3.4, -3.1, 5.7, 3.3
    fl = mat("floor", tex=art.img("floor", 1792, 1792, art.floor))
    S.quad((x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), fl)
    S.box((x1 - x0 + .4, y1 - y0 + .4, .1), ((x0 + x1) / 2, (y0 + y1) / 2, zt + .05), m("ceil", "#ffd3dc"), 0)
    for i in range(6):
        S.box((x1 - x0, .13, .17), ((x0 + x1) / 2, y0 + 1.0 + i * 1.5, zt - .085), woodd)
    # back wall + left wall : cream over green panelling
    S.box((x1 - x0 + .4, .1, zt), ((x0 + x1) / 2, y1 + .05, zt / 2), cream, 0)
    S.box((.1, y1 - y0 + .4, zt), (x0 - .05, (y0 + y1) / 2, zt / 2), cream, 0)
    S.box((x1 - x0, .05, 1.12), ((x0 + x1) / 2, y1 - .02, .56), green, 0)
    S.box((.05, y1 + .3, 1.12), (x0 + .02, (y1 - .3) / 2, .56), green, 0)
    S.box((x1 - x0, .09, .07), ((x0 + x1) / 2, y1 - .04, 1.14), rail)
    S.box((.09, y1 + .3, .07), (x0 + .04, (y1 - .3) / 2, 1.14), rail)
    S.box((x1 - x0, .07, .16), ((x0 + x1) / 2, y1 - .04, .08), woodd)
    gd = m("paneld", "#a31f4d")
    for i in range(13):
        S.box((.03, .02, .92), (x0 + .3 + i * .52, y1 - .05, .62), gd, 0)
    for i in range(11):
        S.box((.02, .03, .92), (x0 + .05, .1 + i * .52, .62), gd, 0)
    # window wall (+X) with real openings
    W = [(-2.2, 0.2), (0.75, 2.75), (3.3, 5.2)]
    zb, zh = .92, 2.95
    S.box((.12, y1 - y0 + .4, zb), (x1 + .06, (y0 + y1) / 2, zb / 2), green, 0)
    S.box((.12, y1 - y0 + .4, zt - zh), (x1 + .06, (y0 + y1) / 2, (zt + zh) / 2), cream, 0)
    e = [y0 - .2] + [v for w in W for v in w] + [y1 + .2]
    for a, b in zip(e[::2], e[1::2]):
        S.box((.12, b - a, zh - zb), (x1 + .06, (a + b) / 2, (zb + zh) / 2), cream, 0)
    slat = m("slat", "#fff3e4")
    for a, b in W:
        S.box((.24, b - a + .14, .06), (x1 - .04, (a + b) / 2, zb), rail)
        for yy in (a, (a + b) / 2, b):
            S.box((.10, .055, zh - zb), (x1 + .02, yy, (zb + zh) / 2), white)
        S.box((.10, b - a, .05), (x1 + .02, (a + b) / 2, 2.12), white)
        S.box((.10, b - a + .1, .07), (x1 + .02, (a + b) / 2, zh), white)
        for k in range(8):
            z = 2.90 - k * .092
            p, f = rbox((.075, b - a - .06, .008), (0, 0, 0), 0)
            r = np.array(Matrix.Rotation(-.55, 3, "Y"))
            S.put((p @ r.T + (x1 - .07, (a + b) / 2, z), f), slat)
    # service wall
    S.quad((x0, y0, 0), (x1 - x0, 0, 0), (0, 0, zt), mat("tiles", tex=art.img("tiles", 1500, 740, art.tiles)))
    for i, (fn, xx) in enumerate(((art.menu3, 1.55), (art.menu2, .05), (art.menu1, -1.45))):
        S.box((1.36, .06, 1.06), (xx, y0 + .10, 2.50), rail, .02)
        S.quad((xx + .62, y0 + .137, 2.03), (-1.24, 0, 0), (0, 0, .94), mat(f"menu{i}", tex=art.img(f"menu{i}", 744, 564, fn, "#1b3fa8")))
    S.box((6.2, .62, .92), (0, y0 + .31, .46), woodd)
    S.box((6.3, .68, .05), (0, y0 + .33, .945), top)
    S.box((3.6, .26, .045), (.9, y0 + .15, 1.62), wood)
    cups = [m("cup1", "#ff5a2a"), m("cup2", "#ffc21a"), white, m("cup3", "#2ed0a8"), m("cup4", "#c8f52a")]
    random.seed(5)
    for k in range(17):
        xx = -.75 + k * .20
        if k % 5 == 4:
            S.box((.14, .12, .22), (xx, y0 + .15, 1.755), m(f"bag{k % 3}", ("#e5265e", "#c8f52a", "#ff8a1f")[k % 3]), .02)
        else:
            S.put(lathe([(.042, 0), (.052, .02), (.056, .10), (.050, .10)], 16, c=(xx, y0 + .15, 1.645)), random.choice(cups), True)
    # espresso machine
    met, red = m("metal", "#cfd2d6", metal=.8, rough=.32, spec=.5), m("mint", "#2ed0a8", spec=.5, rough=.3)
    ex, ey = -1.05, y0 + .38
    S.box((.98, .46, .16), (ex, ey, 1.05), met, .03)
    S.box((.98, .30, .42), (ex, ey - .08, 1.32), red, .05)
    S.box((1.02, .50, .14), (ex, ey, 1.58), met, .04)
    for s in (-.25, .22):
        S.put(lathe([(.05, -.09), (.06, 0)], 16, c=(ex + s, ey + .15, 1.47)), dark, True)
        S.put(TU([(ex + s, ey + .17, 1.40), (ex + s, ey + .32, 1.39)], .017, 8), dark, True)
        S.put(lathe([(.035, 0), (.048, .07), (.043, .07)], 14, c=(ex + s, ey + .15, 1.135)), white, True)
    for k in range(4):
        S.put(lathe([(.038, 0), (.05, .075), (.045, .075)], 14, c=(ex - .33 + k * .22, ey, 1.65)), white, True)
    S.put(lathe([(.11, 0), (.11, .30), (.07, .34)], 18, c=(-1.95, ey, .97)), dark, True)
    S.put(lathe([(.07, 0), (.12, .22), (.12, .24)], 18, c=(-1.95, ey, 1.31)), m("beans", "#8c1d52"), True)
    # ---- customer counter
    cx0, cx1, cy0, cy1 = -3.2, 2.05, -1.22, -.58
    S.box((cx1 - cx0, cy1 - cy0 - .08, 1.0), ((cx0 + cx1) / 2, (cy0 + cy1) / 2, .5), woodd, 0)
    n = 30
    for i in range(n):
        S.box(((cx1 - cx0) / n - .012, .05, .94), (cx0 + (i + .5) * (cx1 - cx0) / n, cy1 - .05, .50), planks[(i * 7) % 4], .008)
    S.box((cx1 - cx0 + .1, cy1 - cy0 + .1, .06), ((cx0 + cx1) / 2, (cy0 + cy1) / 2, 1.03), top, .02)
    S.quad((cx0 - .04, cy0 - .04, 1.0606), (cx1 - cx0 + .08, 0, 0), (0, cy1 - cy0 + .08, 0), mat("terrazzo", tex=art.img("terrazzo", 5800, 780, art.terrazzo), spec=.35, rough=.3))
    # pastry case
    px0, px1 = -2.35, -1.05
    S.box((px1 - px0, .5, .04), ((px0 + px1) / 2, -.92, 1.08), wood)
    S.box((px1 - px0, .5, .03), ((px0 + px1) / 2, -.92, 1.50), wood)
    for xx in (px0, px1):
        S.box((.03, .5, .42), (xx, -.92, 1.29), wood)
    S.box((px1 - px0, .40, .015), ((px0 + px1) / 2, -.92, 1.29), white, 0)
    cro, ck, mf = m("cro", "#d9913f"), m("cookie", "#a8683a"), m("muf", "#8a4a35")
    for k in range(5):
        xx = px0 + .17 + k * .24
        S.put(TU([(xx - .08, -.84, 1.33), (xx - .03, -.90, 1.345), (xx + .03, -.90, 1.345), (xx + .08, -.84, 1.33)], [.018, .042, .042, .018], 10), cro, True)
        S.put(lathe([(.035, 0), (.05, .05)], 14, c=(xx, -.88, 1.10)), m("wrap", "#f2d7c0"), True)
        S.put(E((.062, .062, .045), (xx, -.88, 1.165), 14, 8), mf if k % 2 else ck, True)
    # tip jar, cups, plant, napkins
    S.put(lathe([(.045, 0), (.05, .02), (.054, .13)], 18, c=(1.30, -.78, 1.06)), m("jar", "#a8f0ff", spec=.5, rough=.2), True)
    for k in range(6):
        S.put(lathe([(.045, 0), (.058, .012), (.050, .012 + .012)], 18, c=(1.50, -.95, 1.06 + k * .03)), white, True)
    S.put(lathe([(.042, 0), (.058, .11)], 18, c=(1.50, -.95, 1.24)), white, True)
    pot, leaf, leaf2 = m("pot", "#ffc21a"), m("leaf", "#0fa36b"), m("leaf2", "#7bd13f")

    def plant(x, y, z, s, n=9, seed=1):
        random.seed(seed)
        S.put(lathe([(.10 * s, 0), (.15 * s, .22 * s), (.13 * s, .22 * s)], 18, c=(x, y, z)), pot, True)
        for k in range(n):
            a = k * 2.4 + random.random() * .5
            r, h = s * random.uniform(.16, .30), s * random.uniform(.25, .52)
            p = [(x, y, z + .2 * s), (x + r * .45 * math.cos(a), y + r * .45 * math.sin(a), z + .2 * s + h * .7), (x + r * math.cos(a), y + r * math.sin(a), z + .2 * s + h), (x + r * 1.5 * math.cos(a), y + r * 1.5 * math.sin(a), z + .2 * s + h * .8)]
            S.put(TU(p, [.012 * s, .05 * s, .06 * s, .01 * s], 8, .35), leaf if k % 2 else leaf2, True)
    plant(1.72, -.88, 1.06, .55, seed=2)
    plant(2.95, 5.25, 0, 1.9, 13, 3)
    plant(-2.95, 5.25, 0, 1.7, 12, 4)
    plant(3.28, .48, .95, .7, seed=6)
    plant(3.28, 3.02, .95, .62, seed=7)
    # pendant lamps
    lamp, bulb = m("lamp", "#ff5a2a"), m("bulb", "#fff0c2", emit=2.2)
    for xx, yy in ((-1.7, -.9), (.1, -.95), (1.85, -.9), (-2.45, 1.5), (-2.45, 3.7)):
        S.put(TU([(xx, yy, 2.94), (xx, yy, 3.3)], .008, 6), dark)
        S.put(lathe([(.21, 0), (.19, .05), (.10, .17), (.03, .24)], 24, c=(xx, yy, 2.74)), lamp if yy < 0 else m("lamp2", "#c8f52a"), True)
        S.put(E(.055, (xx, yy, 2.74), 12, 8), bulb, True)
    # wall art
    for i, (px, pz, w) in enumerate(((-1.35, 1.95, .62), (-.42, 2.08, .52), (.55, 1.98, .60), (1.45, 2.05, .54))):
        h = w * 1.32
        S.box((w + .06, .03, h + .06), (px, y1 - .015, pz), woodd, .008)
        S.quad((px - w / 2, y1 - .034, pz - h / 2), (w, 0, 0), (0, 0, h), mat(f"post{i}", tex=art.img(f"post{i}", 420, 554, art.poster(i))))
    for i, (py, pz, w) in enumerate(((.75, 2.0, .60), (2.55, 2.05, .66), (4.5, 1.98, .56))):
        h = w * 1.32
        S.box((.03, w + .06, h + .06), (x0 + .015, py, pz), woodd, .008)
        S.quad((x0 + .034, py - w / 2, pz - h / 2), (0, w, 0), (0, 0, h), mat(f"postb{i}", tex=art.img(f"postb{i}", 420, 554, art.poster((i * 2 + 3) % 4))))
    S.put(tuple([np.array([(r[0], y1 - .03 - r[1], r[2]) for r in [(2.35 + .24 * math.cos(a), 0 if k else .03, 2.35 + .24 * math.sin(a)) for k in (0, 1) for a in np.arange(28) * T.TAU / 28]]), [tuple(range(28)), tuple(range(28, 56))]]), white)
    for a, l in ((-2.97, .10), (-2.72, .17)):
        S.put(TU([(2.35, y1 - .08, 2.35), (2.35 + l * math.cos(a), y1 - .08, 2.35 + l * math.sin(a))], .010, 6), dark)
    # bookshelf on back wall right
    S.box((1.15, .28, .05), (2.2, y1 - .17, 1.52), wood)
    random.seed(8)
    xx = 1.70
    while xx < 2.68:
        w, h = random.uniform(.035, .07), random.uniform(.17, .28)
        S.box((w, .17, h), (xx + w / 2, y1 - .17, 1.545 + h / 2), m(f"bk{random.randint(0, 5)}", random.choice(["#c8463c"])) if False else [m("bk0", "#e5265e"), m("bk1", "#12a594"), m("bk2", "#ffc21a"), m("bk3", "#ff8a1f"), m("bk4", "#fff3e4"), m("bk5", "#2750bd")][random.randint(0, 5)], .004)
        xx += w + .004
    # tables and chairs on the left
    tt = m("tabletop", "#ffe04a")
    seat = [m("ch0", "#ff6a2b"), m("ch1", "#2750bd")]
    for k, yy in enumerate((1.35, 3.45)):
        tx = -2.35
        S.put(lathe([(.36, 0), (.38, .015), (.36, .035)], 32, c=(tx, yy, .74)), tt, True)
        S.put(TU([(tx, yy, .03), (tx, yy, .74)], .035, 10), dark, True)
        S.put(lathe([(.22, 0), (.20, .03), (.04, .05)], 24, c=(tx, yy, 0)), dark, True)
        for s in (-1, 1):
            cy = yy + s * .66
            S.box((.40, .38, .05), (tx, cy, .47), seat[k], .02)
            S.box((.40, .05, .46), (tx, cy + s * .19, .76), seat[k], .02)
            for a in (-.16, .16):
                for b in (-.15, .15):
                    S.put(TU([(tx + a, cy + b, 0), (tx + a, cy + b, .46)], .016, 6), dark)
    S.put(lathe([(.04, 0), (.05, .09), (.045, .09)], 14, c=(-2.15, 3.55, .775)), cups[0], True)
    S.build()
    # outside
    o = T.Static("out")
    o.quad((6.2, 12, -1.1), (0, -20, 0), (0, 0, 6.2), mat("street", tex=art.img("street", 2048, 640, art.street), emit=1.15))
    o = o.build()
    o.visible_shadow = False


# ================================================================== CAST
def suit(shirt, tie):
    def f(c):
        c.set_source_rgb(*hexc(shirt)); c.move_to(395, 100); c.line_to(605, 100); c.line_to(500, 560); c.close_path(); c.fill()
        c.set_source_rgb(*hexc(tie)); c.move_to(472, 215); c.line_to(528, 215); c.line_to(538, 440); c.line_to(500, 510); c.line_to(462, 440); c.close_path(); c.fill()
        c.set_source_rgb(*T.INK); c.set_line_width(8); c.move_to(385, 120); c.line_to(500, 570); c.line_to(615, 120); c.stroke(); c.move_to(500, 570); c.line_to(500, 960); c.stroke()
        for y in (660, 770):
            c.arc(528, y, 11, 0, 6.3); c.fill()
    return f


def hoodie(word=None, wc="#ffffff"):
    def f(c):
        c.set_source_rgb(*T.INK); c.set_line_width(9); c.set_line_cap(1)
        c.move_to(372, 212); c.curve_to(430, 262, 570, 262, 628, 212); c.stroke()
        for s in (-1, 1):
            c.move_to(500 + s * 45, 250); c.curve_to(500 + s * 62, 300, 500 + s * 45, 340, 500 + s * 53, 400); c.stroke()
        c.move_to(318, 800); c.line_to(368, 640); c.line_to(632, 640); c.line_to(682, 800); c.stroke()
        if word:
            art.txt(c, word, 500, 560, 112, "Chango", col=wc, anchor="c", fit=330)
    return f


def patch(c):
    """mended pocket: one patch, crooked stitches"""
    c.save(); c.translate(642, 560); c.rotate(-.12); c.set_source_rgb(*hexc("#1fb4e8")); art.rr(c, -55, -50, 110, 100, 12); c.fill()
    c.set_source_rgb(*hexc("#fff3e4"))
    for x, y in ((-24, -18), (22, -22), (0, 6), (-26, 26), (26, 24)):
        c.new_path(); c.arc(x, y, 9, 0, 6.3); c.fill()
    c.set_source_rgb(*hexc("#e5265e")); c.set_line_width(7)
    for k in range(5):
        for a, b, q, r in ((-48 + 24 * k, -60, -48 + 24 * k + 5, -38), (-48 + 24 * k, 38, -48 + 24 * k - 5, 60)):
            c.move_to(a, b); c.line_to(q, r); c.stroke()
    c.restore()


def apron(c):
    c.set_source_rgb(*hexc("#ff5a2a")); c.move_to(385, 330); c.line_to(615, 330); c.line_to(650, 520); c.line_to(760, 560); c.line_to(760, 1000); c.line_to(240, 1000); c.line_to(240, 560); c.line_to(350, 520); c.close_path(); c.fill()
    c.set_line_width(26)
    for s in (-1, 1):
        c.move_to(500 + s * 100, 335); c.line_to(500 + s * 82, 130); c.stroke()
    c.set_source_rgb(*T.INK); c.set_line_width(7); c.move_to(385, 330); c.line_to(615, 330); c.line_to(650, 520); c.line_to(760, 560); c.move_to(385, 330); c.line_to(350, 520); c.line_to(240, 560); c.stroke()
    c.rectangle(400, 650, 200, 130); c.stroke()
    c.set_source_rgb(1, 1, 1); art.rr(c, 520, 385, 90, 46, 8); c.fill(); art.txt(c, "MAYA", 565, 421, 34, "Lilita One", col="#8c1d52", anchor="c")


def zipper(col="#ffffff"):
    def f(c):
        c.set_source_rgb(*hexc(col)); c.rectangle(488, 130, 24, 870); c.fill()
        c.rectangle(180, 420, 640, 46); c.fill()
        c.set_source_rgb(*T.INK); c.set_line_width(6); c.move_to(500, 130); c.line_to(500, 1000); c.stroke()
    return f


def plaid(c):
    for k in range(11):
        c.set_source_rgba(.10, .10, .14, .50); c.rectangle(150 + k * 70, 0, 26, 1000); c.fill(); c.rectangle(0, 60 + k * 92, 1000, 30); c.fill()
        c.set_source_rgba(1, .95, .8, .35); c.rectangle(190 + k * 70, 0, 6, 1000); c.fill(); c.rectangle(0, 110 + k * 92, 1000, 7); c.fill()
    c.set_source_rgb(*T.INK); c.set_line_width(7); c.move_to(500, 130); c.line_to(500, 1000); c.stroke()


def cardigan(c):
    c.set_source_rgb(*hexc("#fdf1e4")); c.move_to(400, 100); c.line_to(600, 100); c.line_to(560, 1000); c.line_to(440, 1000); c.close_path(); c.fill()
    c.set_source_rgb(*hexc("#ffffff"))
    for k in range(5):
        c.arc(500 - 52 + 26 * k, 235 + 18 * (2 - abs(k - 2)), 15, 0, 6.3); c.fill()
    c.set_source_rgb(*T.INK); c.set_line_width(7)
    for s in (-1, 1):
        c.move_to(500 + s * 100, 110); c.line_to(500 + s * 60, 1000); c.stroke()


def glasses(col=T.INK, r=132, sq=False):
    def f(c, f_, ink):
        c.set_source_rgb(*col); c.set_line_width(17)
        for s in (-1, 1):
            if sq:
                art.rr(c, 500 + s * 160 - r, 482 - r * .92, 2 * r, r * 1.84, 44); c.stroke()
            else:
                c.new_path(); c.arc(500 + s * 160, 482, r, 0, 6.3); c.stroke()
            c.move_to(500 + s * (160 + r), 462); c.line_to(500 + s * 480, 440); c.stroke()
        c.move_to(500 - 160 + r, 470); c.curve_to(485, 455, 515, 455, 500 + 160 - r, 470); c.stroke()
        c.set_source_rgba(1, 1, 1, .5); c.set_line_width(11)
        for s in (-1, 1):
            c.move_to(500 + s * 160 - 70, 440); c.line_to(500 + s * 160 - 34, 402); c.stroke()
    return f


def stache(col):
    def f(c, f_, ink):
        c.set_source_rgb(*hexc(col)); c.move_to(500, 712); c.curve_to(440, 690, 390, 720, 372, 762); c.curve_to(420, 752, 470, 765, 500, 742); c.curve_to(530, 765, 580, 752, 628, 762); c.curve_to(610, 720, 560, 690, 500, 712); c.fill_preserve()
        c.set_source_rgb(*ink); c.set_line_width(7); c.stroke()
    return f


def both(*fs):
    return lambda *a: [f(*a) for f in fs]


def phones(ch):
    r = ch.sh[0]
    md, mr = m("hpd", "#2750bd"), m("hpr", "#ff2f86")
    pts = [(r * 1.10 * math.cos(a), .02, .02 + ch.sh[2] * 1.16 * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    ch._a("hpband", T.to_mesh("hb", TU(pts, .024, 10)), md, ch.neck, .7)
    ch._a("hpcups", T.to_mesh("hc", T.join([E((.050, .095, .105), (s * r * 1.12, .02, -.02), 20, 12) for s in (-1, 1)])), mr, ch.neck, .8)


CH = {}


def build_cast():
    L = T.locks
    sh = (0.300, 0.288, 0.365, 2.15, 0.13)
    CH["hero"] = T.Char("hero", hexc("#f3b08a"), sh, 1.0, dict(iris=hexc("#1fa08f"), blush=(.92, .26, .22), browth=34), top=hexc("#ffc414"), pants=hexc("#2750bd"), shoes=hexc("#ff2f86"), cloth=lambda c: (hoodie()(c), patch(c)),
        hair=((.282, .07, -.24), .035, L(sh, [(10, .363, -36, .238, .040, .02), (14, .363, -20, .246, .042, .02), (18, .363, -4, .252, .042, .02), (22, .362, 14, .250, .042, .015), (28, .355, 38, .225, .044), (-20, .355, -58, .19, .046), (44, .33, 68, .13, .044), (-44, .33, -78, .10, .044), (70, .28, 88, .02, .04), (-70, .28, -94, .0, .04)]) +
              [TU([(.02, -.10, .36), (.05, -.13, .455), (.13, -.16, .50)], [.06, .045, .012]), TU([(-.04, -.06, .37), (-.06, -.05, .47), (-.02, -.09, .545)], [.06, .044, .012]), TU([(.01, .05, .37), (.05, .09, .45), (.12, .10, .48)], [.07, .05, .012])]), hairc=hexc("#4a2618"), fres=896)
    sh = (0.305, 0.288, 0.330, 2.35, 0.07)
    CH["maya"] = T.Char("maya", hexc("#c68457"), sh, 0.99, dict(iris=hexc("#5a3320"), lash=True, blush=(.90, .25, .25), browth=24), top=hexc("#dff7ee"), pants=hexc("#2750bd"), cloth=apron,
        hair=((.262, .0, -.30), .045, L(sh, [(2, .328, -46, .165, .052), (0, .328, 48, .175, .052), (-40, .30, -80, -.10, .052, .02), (42, .30, 80, -.10, .052, .02), (-70, .2, -92, -.24, .045, .04), (70, .2, 92, -.24, .045, .04)]) + [E((.135, .13, .125), (.0, .09, .44))]), hairc=hexc("#3b2030"),
        acc=lambda c: c._a("tie", T.to_mesh("t", TU([(.085 * math.cos(a), .085 + .085 * math.sin(a), .345) for a in np.linspace(0, 6.28, 15)], .022, 10)), m("scr", "#c8f52a"), c.neck, .6), fres=768)
    sh = (0.325, 0.300, 0.318, 2.7, -0.03)
    CH["boss"] = T.Char("boss", hexc("#eab08c"), sh, 1.10, dict(iris=hexc("#4a4a55"), face_extra=stache("#7d7674"), browth=40), top=hexc("#0d7d62"), pants=hexc("#0a6650"), shoes=hexc("#8c1d52"), cloth=suit("#ffe3ec", "#ff6a2b"),
        hair=((.262, .08, -.18), .022, L(sh, [(-30, .312, 40, .262, .042), (-34, .305, 18, .275, .042), (-36, .30, -4, .272, .04), (-40, .28, -72, .16, .04)])), hairc=hexc("#8b8482"))
    sh = (0.300, 0.290, 0.300, 2.1, 0.0)
    random.seed(12)
    curls = [E(random.uniform(.075, .10), (.29 * math.cos(a) * math.sin(b), .04 + .27 * math.sin(a) * math.sin(b) * (1 if math.sin(a) > -.2 else .75), .06 + .30 * math.cos(b)), 14, 10) for b, n in ((.35, 5), (.80, 10), (1.25, 13), (1.65, 11)) for a in np.arange(n) * T.TAU / n if not (math.sin(a) < -.45 and b > 1.0)]
    CH["gran"] = T.Char("gran", hexc("#f0bfa0"), sh, .84, dict(iris=hexc("#5f7fa8"), face_extra=glasses(hexc("#e5265e"), 128), lash=True, browth=18), top=hexc("#2f62e0"), pants=hexc("#8c1d52"), shoes=hexc("#ff6a2b"), cloth=cardigan, hair=((.232, .04, -.2), .03, curls), hairc=hexc("#eee8ec"))
    sh = (0.298, 0.285, 0.345, 2.2, 0.06)
    CH["teen"] = T.Char("teen", hexc("#e8b48a"), sh, .97, dict(iris=hexc("#3b2a24"), browth=26), top=hexc("#a6e22e"), pants=hexc("#5c0f2e"), shoes=hexc("#ff6a2b"), cloth=hoodie("NOPE", "#5c0f2e"),
        hair=((.265, .0, -.22), .045, L(sh, [(-30, .342, 44, .06, .054, .03), (-34, .342, 22, .155, .054, .02), (-38, .335, -6, .205, .052), (-44, .32, -70, .08, .05), (30, .32, 74, -.08, .052, .02)])), hairc=hexc("#1d1b28"), acc=phones)
    sh = (0.325, 0.305, 0.335, 2.5, -0.04)
    beard = [E((.10, .085, .10), (.265 * math.sin(a), -.225 * math.cos(a) - .02, -.265 + .10 * (abs(a) / 1.5) ** 2), 14, 10) for a in np.linspace(-1.5, 1.5, 10)] + [E((.15, .10, .10), (0, -.20, -.345))]
    CH["beard"] = T.Char("beard", hexc("#d9966a"), sh, 1.16, dict(iris=hexc("#5a7a3a"), browth=42, my=735), top=hexc("#ff5a2a"), pants=hexc("#2750bd"), shoes=hexc("#6b4326"), cloth=plaid, hair=((.258, .05, -.2), .032, L(sh, [(-10, .332, -48, .22, .05), (5, .332, 30, .23, .05), (24, .325, 66, .14, .048)])), hairc=hexc("#6a2f1a"),
        acc=lambda c: c._a("beard", T.clay("beard", beard, .0125, 6, .4), mat("beard_hair"), c.neck), sleeve=.070)
    sh = (0.292, 0.282, 0.350, 2.15, 0.12)
    CH["pony"] = T.Char("pony", hexc("#f6c19c"), sh, 1.0, dict(iris=hexc("#4f8a5a"), lash=True, browth=22), top=hexc("#2ed0a8"), pants=hexc("#8c1d52"), shoes=hexc("#ffc414"), cloth=zipper("#fff3e4"),
        hair=((.275, .04, -.18), .035, L(sh, [(-20, .348, 34, .225, .046), (-24, .348, 62, .13, .048), (-28, .34, -70, .11, .048)]) + [TU([(0, .24, .22), (.03, .42, .24), (.06, .50, .08), (.05, .47, -.12), (.10, .43, -.22)], [.05, .085, .09, .07, .02])]), hairc=hexc("#e8a33a"))
    sh = (0.305, 0.292, 0.310, 2.2, 0.02)
    CH["kid"] = T.Char("kid", hexc("#a86b48"), sh, .72, dict(iris=hexc("#3a2418"), browth=26), top=hexc("#ff8a1f"), pants=hexc("#2750bd"), shoes=hexc("#c8f52a"), cloth=hoodie("7", "#fff3e4"),
        hair=((.225, .14, .02), .035, [TU([(-.18, .22, .16), (0, .40, .17), (.18, .22, .16)], [.05, .10, .05], 14, .3)]), hairc=hexc("#1fb4e8"))
    sh = (0.310, 0.292, 0.330, 2.6, 0.03)
    CH["lap"] = T.Char("lap", hexc("#8a5638"), sh, 1.0, dict(iris=hexc("#2a1a14"), face_extra=glasses(sq=True, r=126), browth=30), top=hexc("#ff9ec4"), pants=hexc("#2750bd"), hair=((.262, .08, -.16), .045, []), hairc=hexc("#1d1518"))
    sh = (0.298, 0.286, 0.335, 2.2, 0.08)
    CH["read"] = T.Char("read", hexc("#f0c4a4"), sh, .98, dict(iris=hexc("#3f6fb0"), lash=True, browth=22), top=hexc("#c8f52a"), pants=hexc("#8c1d52"), hair=((.262, .0, -.28), .05, L(sh, [(-8, .332, -58, .11, .052), (0, .332, 60, .11, .052), (-60, .2, -88, -.34, .06, .05), (60, .2, 88, -.34, .06, .05)])), hairc=hexc("#a2432c"))
    for n in ("lap", "read"):
        CH[n].sit()


# ================================================================== PROPS
PR = {}


def prop(name, VF, mt, ink=.006, parent=None):
    o = T.add(name, T.to_mesh(name, VF, False), mt, parent, ink)
    PR[name] = o
    return o


def quad_obj(name, w, h, mt):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UV").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    return T.add(name, me, mt)


def GRIP(sd):
    """phone in a "phone" hand: long side along the thumb axis, screen away from the palm"""
    return Matrix.Translation((.067 * sd, -.0375, .060)) @ Matrix.Rotation(math.radians(90 * sd), 4, "Y")


def build_props():
    # card terminal, tilted to the customer. screen states are swapped by visibility
    base = bpy.data.objects.new("term", None)
    bpy.context.scene.collection.objects.link(base)
    base.matrix_world = Matrix.Translation((.16, -.79, 1.195)) @ Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(-48), 4, "X")
    PR["term"] = base
    prop("termb", rbox((.20, .055, .30), (0, .030, -.02), .02), m("termb", "#1b3fa8", spec=.4, rough=.4), .006, base)
    prop("terms", rbox((.11, .10, .085), (.16, -.875, 1.10), .012), m("termb2", "#ffb21f"), .004)
    for st in ("ready", "wait", "no"):
        o = quad_obj("ts_" + st, .168, .150, mat("ts_" + st, tex=art.img("ts_" + st, 448, 400, art.terminal(st)), emit=1.0))
        o.parent = base
        o.location = (0, -.0005, .045)
        PR["ts_" + st] = o
    keys = T.join([rbox((.038, .012, .022), (-.05 + .05 * i, -.0005, -.062 - .031 * j), .004) for i in range(3) for j in range(3)])
    prop("keys", keys, m("keys", "#fff3e4"), 0, base)
    for i, (kn, kc) in enumerate((("kno", "#ff1f3d"), ("kfix", "#ffc21a"), ("kyes", "#19c37d"))):
        prop(kn, rbox((.038, .014, .020), (-.05 + .05 * i, -.0005, -.153), .004), m(kn, kc), 0, base)
    # till display, two sided enough: faces the customer
    d = bpy.data.objects.new("disp", None)
    bpy.context.scene.collection.objects.link(d)
    d.matrix_world = Matrix.Translation((.66, -.93, 1.30)) @ Matrix.Rotation(math.radians(180 - 10), 4, "Z") @ Matrix.Rotation(math.radians(-10), 4, "X")
    prop("dispb", rbox((.46, .05, .32), (0, .028, 0), .02), m("dispb", "#ff6a2b", spec=.4, rough=.4), .006, d)
    prop("displeg", TU([(.66, -.94, 1.05), (.66, -.95, 1.22)], .03, 12), m("termb2", "#ffb21f"), .004)
    o = quad_obj("disps", .42, .28, mat("disps", tex=art.img("disps", 630, 420, art.display), emit=1.0))
    o.parent = d
    o.location = (0, -.0005, 0)
    PR["disps"] = o
    # the coffee
    cu = lathe([(.050, 0), (.055, .01), (.070, .17), (.066, .175)], 28)
    prop("cup", cu, m("cupw", "#fff6f0"), .005).location = (1.02, -.84, 1.06)
    prop("cups", lathe([(.0590, .055), (.0665, .125)], 28), m("sleeve", "#e5265e"), 0).location = (1.02, -.84, 1.06)
    prop("cupl", lathe([(.074, .170), (.074, .186), (.062, .192), (.058, .205), (.02, .206)], 28), m("lid", "#12a594"), .005).location = (1.02, -.84, 1.06)
    # hero's card and phone, held in the hands
    hh = CH["hero"].hand
    c = prop("card", rbox((.135, .006, .088), (0, 0, 0), .012), m("card", "#c8f52a", spec=.4, rough=.4), .004, hh[1])
    c.matrix_local = Matrix.Translation((-.040, -.0335, .170)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    cm = mat("cardart", tex=art.img("cardart", 540, 340, art.card))
    for i in (0, 1):
        k = quad_obj(f"card{i}", .127, .080, cm)
        k.parent, k.location, k.rotation_euler = c, (0, .0036 * (2 * i - 1), 0), (0, 0, math.pi * i)
        PR[f"card{i}"] = k
    p = prop("phone", rbox((.118, .014, .225), (0, 0, 0), .02), m("phoneb", "#ff2f86", spec=.5, rough=.3), .004, hh[-1])
    p.matrix_local = GRIP(1)
    s = T.canvas(520, 1000)[0]
    PR["pimg"] = T.surf_to_image("pscreen", s)
    scr = quad_obj("pscr", .106, .206, mat("pscr", tex=PR["pimg"], emit=1.0))
    scr.parent = p
    scr.location = (0, -.0076, 0)
    PR["pscr"] = scr
    bk = quad_obj("pback", .100, .208, mat("pback", tex=art.img("pback", 480, 1000, art.phonecase)))
    bk.parent, bk.location, bk.rotation_euler = p, (0, .0076, 0), (0, 0, math.pi)
    PR["pback"] = bk
    lo = quad_obj("loyal", .112, .068, mat("loyal", tex=art.img("loyal", 560, 340, art.loyalty)))
    lo.matrix_world = Matrix.Translation((.345, -.745, 1.0625)) @ Matrix.Rotation(math.radians(193), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")
    PR["loyal"] = lo
    # other people's things
    p2 = prop("phone2", rbox((.108, .012, .205), (0, 0, 0), .018), m("phone2", "#1fb4e8", spec=.4, rough=.4), .004, CH["teen"].hand[1])
    p2.matrix_local = GRIP(-1)
    p3 = prop("phone3", rbox((.108, .012, .205), (0, 0, 0), .018), m("phone3", "#ff6a2b", spec=.4, rough=.4), .004, CH["pony"].hand[1])
    p3.matrix_local = GRIP(-1)
    w = prop("watch", lathe([(.050, -.016), (.056, 0), (.050, .016)], 18), m("watch", "#ff2f86", spec=.5, rough=.3), .003, CH["boss"].arm[(-1, "c")])
    b = prop("bag", rbox((.30, .13, .22), (0, 0, -.10), .05), m("bagb", "#c8f52a", spec=.4, rough=.4), .006, CH["gran"].hand[-1])
    b.matrix_local = Matrix.Translation((0, -.03, .16)) @ Matrix.Rotation(math.pi, 4, "X")
    PR["pstate"] = None
    book = prop("book", T.join([rbox((.13, .012, .18), (-.066, 0, 0), .004), rbox((.13, .012, .18), (.066, 0, 0), .004)]), m("book", "#ff2f86"), .004)
    book.matrix_world = Matrix.Translation((-2.35, 3.655, .955)) @ Matrix.Rotation(.30, 4, "X")
    prop("lapt", rbox((.36, .012, .24), (0, 0, .12), .01), m("lapt", "#cfd2d6", spec=.4, rough=.4), .004).matrix_world = Matrix.Translation((-2.35, 1.375, .795)) @ Matrix.Rotation(.30, 4, "X")
    prop("lapb", rbox((.36, .235, .018), (-2.35, 1.495, .789), .006), m("lapt", "#cfd2d6"), .004)
    prop("lapk", rbox((.31, .115, .006), (-2.35, 1.470, .799), .003), m("lapk", "#2750bd"), 0)


# ================================================================== ACTING
def blink(t, seed, per=3.3):
    """1 = open, 0 = shut"""
    k = math.floor((t + seed * 1.37) / per)
    r = random.Random(k * 97 + int(seed * 13)).random()
    x = (t + seed * 1.37) - k * per - r * (per - .4)
    return 1 - max(0, 1 - abs(x - .09) / .09) if 0 < x < .2 else 1.0


def talk(name, t):
    a, b = V[name]
    if not a <= t < b:
        return 0.0
    e = ENV[name]
    return e[min(len(e) - 1, int((t - a) * 30))]


def eyes(v, bl):
    return (min(v[0], bl * 1.0 if bl < .99 else v[0]), min(v[1], bl if bl < .99 else v[1]))


def hero(t):
    h = CH["hero"]
    bl = blink(t, 1.3, 2.9)
    br = math.sin(t * 1.9)
    # ---- arms (R = card hand, L = phone hand)
    reach = key(t, (C + .55, 0), (D - .05, .62), (TAP - .22, .72), (TAP, 1.0, "smooth"), (DECL + .10, 1.0), (DECL + .26, .55, "back"), (F, .1))
    R = lerp((.205, -.300, .975), (.165, -.480, 1.225), reach)
    R = (R[0] + .004 * wob(t, 3), R[1], R[2] + .006 * wob(t, 4) + .004 * br)
    k = smooth(reach * 1.25)
    dirr = (lerp((-.45, -.55, .70), (-.06, -1.0, -.34), k), lerp((-.45, .85, .30), (.0, -.30, -1.), k))
    hr = "card"
    ph = key(t, (BUZZ + .75, 0), (BUZZ + 1.45, 1, "back"), (K - .05, 1), (K, 0))
    low = key(t, (J - .05, 0), (J + .4, .35))
    L = lerp((-.245, .03, .66), (-.185, -.350, 1.060), ph)
    L = (L[0], L[1], L[2] - .10 * low + .004 * br)
    k = smooth(ph)
    hl, diri = ("phone" if ph > .15 else "rest"), (lerp((.1, -.3, -.6), (.93, -.18, .30), k), lerp((1., .3, 0.), (.12, .80, .52), k))
    if ph <= .02:
        diri = None
    if t >= F and t < N:
        R, hr, dirr = lerp((.23, -.22, .80), (.255, -.05, .64), smooth((t - F) / .5)), "card", None
    lean, twist, hoff = (key(t, (C + .5, 0.), (D, -7.), (DECL + .1, -8.), (DECL + .3, 3., "back"), (F, 0.)) * 1.0, 1.2 * wob(t, 7, .18)), 0., (0, 0, 0)
    # ---- face and head
    f = dict(open=(.66, .66), tilt=(-.45, -.45), brow=(.05, .05), low=.35, mouth="flat", smile=-.10, look=(0., 0.), mw=.85, blush=.45)
    hd = (1.5 * wob(t, 1, .2), 1.5 + 1.2 * wob(t, 2, .23), 1.5 * wob(t, 5, .17))
    if t < C:
        lk = key(t, (0, (0., .25)), (.85, (0., .25)), (.95, (.35, .85), "back"), (1.9, (.35, .85)), (2.0, (0., -.05), "back"), (9, (0., -.05)))
        hd = key(t, (.80, hd), (1.0, (6., 11., 2.), "back"), (1.9, (6., 11., 2.)), (2.12, (0., -1., 3.), "back"), (9, (0., -1., 3.)))
        f.update(look=lk, smile=key(t, (2.2, -.1), (2.4, -.45, "back")), brow=(key(t, (2.0, .0), (2.15, .35, "back")),) * 2)
    elif t < D + .0:
        u = t - C
        gulp = key(t, (C + .95, 0), (C + 1.08, 1), (C + 1.25, 0))
        f.update(look=key(t, (C + .35, (0., .05)), (C + .45, (.30, .75), "back"), (C + 1.2, (.30, .75)), (C + 1.3, (0., .1), "back")), open=(.80, .80), tilt=(-.8, -.8), brow=(.45, .45), mouth="wavy", low=.2, sweat=clamp(.15 + .75 * u / 1.9), mw=.95 - .3 * gulp)
        hd = (hd[0], hd[1] + 3 * gulp, hd[2]); hoff = (0, 0, -.018 * gulp)
    elif t < F:
        s = key(t, (DECL, 0), (DECL + .16, 1, "back"))
        f.update(open=lerp((.85, .85), (1., 1.), s), look=lerp((.25, .7), (.2, .55), s), brow=lerp((.4, .4), (.9, .9), s), low=.2 - .2 * clamp(s), mouth="wavy", wide=max(0, s), pupil=1 - .35 * s, sweat=.9)
    elif t < BUZZ:
        lk = key(t, (F + .35, (0., .0)), (F + .43, (-.95, .10), "back"), (F + 1.05, (-.95, .10)), (F + 1.13, (.95, .10), "back"), (F + 1.85, (.95, .10)), (F + 1.93, (0., -.05), "back"), (STARE + .55, (0., -.05)), (STARE + .65, (.75, -.25), "back"), (STARE + 1.15, (.75, -.25)), (STARE + 1.25, (0., .0), "back"))
        s = smooth((t - STARE) / .5)
        f.update(look=lk, open=lerp((1., 1.), (.80, .80), s), tilt=(-.75, -.75), brow=(.55, .55), low=.10, mouth="flat", smile=lerp(.0, .55, s), mw=lerp(.55, 1.15, s), wide=.4 * (1 - s), pupil=.75, sweat=clamp(.2 + .8 * (t - F) / 3.8), blush=lerp(.6, 1.15, s))
        hd = (3 * lk[0], 1., 2 * lk[0])
    elif t < H:
        sh = (1 - clamp((t - BUZZ) / .62)) * math.sin(t * 2 * math.pi * 14)
        hoff = (.006 * sh, 0, 0)
        s = key(t, (BUZZ + .16, 0), (BUZZ + .32, 1, "back"))
        s2 = key(t, (BUZZ + 1.0, 0), (BUZZ + 1.35, 1))
        f.update(open=lerp((1., 1.), (.86, .86), s2), look=lerp((0., 0.), (-.45, .85), s), brow=(lerp(.4, .15, s), lerp(.4, .75, s)), tilt=(.1, -.3), low=.12, mouth="flat", mw=.6, smile=-.15, blush=.6, wide=.3 * (1 - s2))
        hd = lerp((0., 0., 0.), lerp((-15., 9., -4.), (-9., 12., -2.), s2), s)
        lean = (lean[0] - 2 * s2, .012 * 60 * sh * .3)
    elif t < K:
        s = key(t, (J + .22, 0), (J + .38, 1, "back"))
        f.update(open=lerp((.95, .95), (.80, 1.0), s), look=lerp((-.45, .85), (0., -.08), s), brow=lerp((.3, .3), (-.25, 1.15), s), tilt=lerp((0., 0.), (.45, -.2), s), low=.12, mouth="flat", mw=.65, smile=0., blush=.6)
        hd = lerp((-9., 12., -2.), (0., -2., 6.), s)
    elif t < M:
        s = key(t, (K + 2.15, 0), (K + 2.32, 1, "back"))
        s2 = key(t, (K + 3.35, 0), (K + 3.5, 1, "back"))
        s3 = key(t, (V["n6a"][0] + .25, 0), (V["n6a"][0] + .38, 1, "back"))
        f.update(open=lerp((.85, .85), (1., 1.), s), brow=lerp((.05, .5), (1., 1.), s), look=lerp(lerp((0., 0.), (.12, -.55), s), (.95, .0), s3), wide=s, pupil=1 + .22 * s2, low=.12 * (1 - clamp(s)), mouth="flat", smile=lerp(-.05, .5, clamp(s2)), mo=.34 * clamp(s) * (1 - clamp(s2)), mw=lerp(.6, .9, s2), tilt=(-.15, -.15), blush=.7)
        hd = lerp(lerp((0., 1., 3.), (0., -2., 0.), s), (9., 0., 5.), s3)
    else:
        s = key(t, (N + .45, 0), (N + .62, 1, "back"))
        tk = talk("h1", t)
        f.update(open=lerp((.95, .95), (.60, .60), s), look=lerp((.8, .0), (0., .02), s), brow=lerp((.6, .6), (-.10, 1.0), s), tilt=lerp((-.1, -.1), (.35, .15), s), low=lerp(.1, .45, clamp(s)), mouth="smirk", smile=lerp(.2, .75, s), mo=tk * .55, mw=1.0, blush=.6)
        hd = lerp((20., 0., 0.), (-2., 1. - 5 * tk, 9.), s)
        if t < N:
            hd, f["look"] = (0., 0., 0.), (0., -.1)
        else:
            sl = smooth((t - N) / .55)
            lean = (-7. * sl, -6. * sl)
            R, hr, dirr = (.30, -.08, .64), "rest", None
            fl = key(t, (V["h1"][0] - .15, 0), (V["h1"][0] + .1, 1, "back"))
            L, hl, diri = lerp((-.22, -.25, .80), (-.335, -.300, 1.205), fl), "phone", ((.72, -.42, .42), (.25, .95, .10))
    f["open"] = eyes(f["open"], bl)
    h.pose((0, -.06), 0, 0, lean, twist, hd, hoff, br, R=R, L=L, hr=hr, hl=hl, dirr=dirr, dirl=diri)
    h.face(**f)
    card, phone = t < N, (ph > .15 or t >= N) and not K <= t < N
    for n in ("card", "card0", "card1"):
        PR[n].hide_render = not card
    PR["phone"].hide_render = PR["pscr"].hide_render = PR["pback"].hide_render = not phone


def maya(t):
    c = CH["maya"]
    bl = blink(t, 4.1, 3.1)
    f = dict(open=(.92, .92), look=(0., -.05), brow=(.2, .2), smile=.45, mw=.9, blush=.6)
    hd, lean = (2 * wob(t, 11, .2), 1 + wob(t, 12, .2), 2 * wob(t, 13, .16)), (0., 1.0 * wob(t, 14, .15))
    R, L, hr, hl, dr, dl = (.25, -.33, .98), (-.25, -.34, .98), "flat", "flat", ((-.5, -.8, -.12), (0, 0, -1)), ((.5, -.8, -.12), (0, 0, -1))
    if DECL <= t < I:
        s = key(t, (DECL + .1, 0), (EE + .25, 1))
        tk = talk("b1", t)
        nod = key(t, (V["b1"][0] + .6, 0), (V["b1"][0] + .8, 1, "back"))
        f.update(brow=lerp((.2, .2), (.75, .75), s), tilt=lerp((0., 0.), (-1., -1.), s), smile=lerp(.45, -.15, s), mo=.75 * tk, look=(key(t, (EE + .15, 0.), (EE + .25, .0)), .02), open=(.88, .88), mw=.8)
        hd = (hd[0], hd[1] + 4 * nod * tk, lerp(0., 11., s))
        lean = (-3 * s, 2 * s)
        R, hr, dr = lerp((.25, -.33, .98), (.10, -.40, 1.10), key(t, (V["b1"][0] + .45, 0), (V["b1"][0] + .75, 1, "back"))), "open", ((-.10, -.95, .22), (-.25, .10, 1.))
    elif I <= t < J + .2:
        s = key(t, (I + .72, 0), (I + .84, 1, "back"))
        f.update(open=lerp((1., 1.), (.95, .95), s), wide=.7 * (1 - clamp(s)), look=lerp((0., .0), (.95, -.55), s), brow=lerp((.55, .55), (1.0, 1.0), s), smile=lerp(.65, 0., s), mw=lerp(1., .28, s), mo=lerp(0., .22, s), blush=lerp(.9, 1.6, s), pupil=1.2, sweat=.45 * clamp(s))
        hd = lerp((0., 3., 8.), (-24., -5., -5.), s)
        lean = lerp((-9., 0.), (0., 4.), s)
    elif t >= M:
        f.update(open=(1., 1.), wide=.5, brow=(.7, .7), smile=.6, look=(0., 0.), blush=1.)
        if t > V["h1"][0] + .3:
            f.update(mo=.5, smile=.8)
    f["open"] = eyes(f["open"], bl)
    px = -.98 if t < B else .72 if M <= t < N else .02
    c.pose((px, -1.45 if t < B else -1.60), 180, 0, lean, 0, hd, (0, 0, 0), math.sin(t * 1.7 + 1), R=R, L=L, hr=hr, hl=hl, dirr=dr, dirl=dl)
    c.face(**f)


#        name    x     y    yaw  seed
QUEUE = [("boss", .70, 1.12, 6, 1), ("gran", -.70, 1.02, -8, 2), ("teen", -.20, 1.86, 0, 3), ("beard", -1.02, 2.28, -4, 4), ("pony", 2.10, 2.75, 12, 5), ("kid", 1.66, 1.86, 12, 6)]


def gaze(c, x, y, yaw, to=(0., -.06, 1.52)):
    """head yaw, head pitch and eye offset that point at the hero's face; the head does 55 percent of the turn"""
    dx, dy = to[0] - x, y - to[1]
    hz = c.h * (1.215 + c.sh[2] * .9)
    a, b = math.degrees(math.atan2(dx, dy)) - yaw, math.degrees(math.atan2(hz - to[2], math.hypot(dx, dy)))
    return a * .55, b * .5, (clamp(a * .45 / 30, -.95, .95), clamp(b * .5 / 24, -.8, .8))


def crowd(t):
    st = key(t, (STARE, 0), (STARE + .3, 1), (BUZZ + .4, 1), (BUZZ + 1.0, 0), (M - .9, 0), (M - .5, 1))
    for i, (n, x, y, yaw, sd) in enumerate(QUEUE):
        c = CH[n]
        s = smooth(clamp(st * 1.6 - .1 * i))
        bl = blink(t, sd * 2.1, 3.0 + .3 * i)
        g = math.sin(t * .9 + sd * 2) > .3
        side = 1 if x > 0 else -1
        lean = (0. - 2 * s, 1.6 * wob(t, sd + 30, .22) + side * 9 * s * (1 if n not in ("teen", "kid") else .5))
        hd = lerp((10 * wob(t, sd + 40, .16), 3 + 3 * wob(t, sd + 50, .2), 4 * wob(t, sd + 60, .14)), (-side * 4., 2., side * 8.), s)
        f = dict(open=(.75, .75), look=(.5 * math.copysign(1, wob(t, sd + 70, .25)), .1), brow=(.0, .0), smile=0., mw=.8, blush=.5)
        R, L, hr, hl, dr, dl = (.27, -.05, .63), (-.27, -.05, .63), "rest", "rest", None, None
        if n == "boss":
            w = clamp(math.sin(t * .85 + .3) * 3)
            w *= 1 - s
            k = smooth(w)
            L = lerp((-.27, -.05, .63), (-.13, -.36, 1.02), k)
            dl = (lerp((.02, -.1, -1.), (.95, -.12, .10), k), lerp((1., .25, 0.), (.05, .45, -.90), k))
            f.update(tilt=(.8, .8), brow=(-.35, -.35), smile=-.5, look=lerp((-.3, .9), (0., .0), s if w < .1 else 0), open=(.72, .72))
            hd = lerp(hd, (-8., 15., 0.), smooth(w))
        elif n == "gran":
            L, hl = (-.20, -.28, .72), "hold"
            dl = ((0., -.30, -1.), (1., .2, 0.))
            f.update(smile=.25 - .25 * s, brow=(.3, .3), open=(.8 + .2 * s,) * 2)
        elif n == "teen":
            k = 1 - s
            R, hr, dr = lerp((.20, -.24, .86), (.150, -.335, 1.02), k), "phone", ((-.93, -.18, .30), (-.10, .80, .52))
            f.update(look=lerp((.15, .9), (0., 0.), s), open=(.62 + .38 * s,) * 2, mouth="flat", smile=-.1)
            hd = lerp((3 * wob(t, 3, .3), 15 + 3 * abs(math.sin(t * 5.2)), 0.), hd, s)
        elif n == "beard":
            f.update(smile=.35 - .5 * s, brow=(.2, .2), mo=.0)
            R, L = (.30, -.07, .63), (-.30, -.07, .63)
        elif n == "pony":
            R, hr, dr = (.165, -.33, 1.00), "phone", ((-.93, -.18, .30), (-.10, .80, .52))
            f.update(look=lerp((.1, .8), (0., 0.), s), smile=.1, open=(.8, .8))
        elif n == "kid":
            hd = (hd[0] * 1.6, hd[1] - 6, hd[2])
            f.update(smile=.6, open=(1., 1.), look=(.7 * math.copysign(1, wob(t, 9, .4)) * (1 - s), -.35))
            lean = (lean[0], lean[1] + 4 * math.sin(t * 4) * (1 - s))
        gy, gv, gl = gaze(c, x, y, yaw)
        hd = lerp(hd, (gy + 1.5 * wob(t, sd + 40, .2), gv + 1. * wob(t, sd + 50, .2), side * 8. + 1.5 * wob(t, sd + 60, .15)), s)
        if s > .02:
            f.update(look=lerp(f["look"], gl, clamp(s * 2.5)))          # the eyes arrive before the head
        if t >= M - .5:   # everybody is thinking about him
            f.update(wide=.5, brow=(.7, .7) if n != "boss" else (-.4, -.4), open=(1., 1.))
        if n == "beard" and COUGH <= t < COUGH + .75:
            u = (t - COUGH) / .75
            p = math.sin(min(1, u * 1.3) * math.pi)
            R, hr, dr = lerp((.30, -.07, .63), (.10, -.40, 1.20), smooth(p * 1.6)), "hold", ((-.75, -.05, .60), (-.2, .95, .1))
            hd = (0., 8 * p, 0.)
            f.update(open=(.05, .05), mo=.3 * p)
        f["open"] = eyes(f["open"], bl)
        hh = c.h
        c.pose((x, y), yaw, 0, lean, 0, hd, (0, 0, 0), math.sin(t * 1.6 + sd), R=R, L=L, hr=hr, hl=hl, dirr=dr, dirl=dl)
        c.face(**f)
    for n, y, yaw, sd in (("lap", 2.02, 0, 8), ("read", 4.12, 0, 9)):
        c = CH[n]
        s = smooth((t - M + .5) / .4)
        gz = gaze(c, -2.35, y, yaw)
        ty = .012 * math.sin(t * 17) * (n == "lap") * (1 - s)
        c.pose((-2.35, y), yaw, 0, (-4., 0.), 0, lerp((3 * wob(t, sd, .2), 12., 0.), (gz[0], gz[1], 3.), s), (0, 0, 0), math.sin(t * 1.5 + sd), **(dict(R=(.105, -.290, .872 + ty), L=(-.105, -.290, .872 - ty), hr="flat", hl="flat", dirr=((-.10, -1, -.22), (0, .1, -1)), dirl=((.10, -1, -.22), (0, .1, -1))) if n == "lap" else
                 dict(R=(.168, -.330, .885), L=(-.168, -.330, .885), hr="hold", hl="hold", dirr=((-.10, -.75, .65), (-1, 0, 0)), dirl=((.10, -.75, .65), (1, 0, 0)))))
        c.face(open=eyes((.78 + .2 * s,) * 2, blink(t, sd, 3.6)), look=lerp((.05, .7), gz[2], clamp(s * 2.5)), brow=(.2 + .5 * s,) * 2, smile=.1, mw=.7)


def props(t):
    st = "ready" if t < TAP + .05 else "wait" if t < DECL else "no" if t < M else "ready"
    for k in ("ready", "wait", "no"):
        PR["ts_" + k].hide_render = k != st or t >= N
    p = round(clamp((t - NOTIF) / .42), 3)
    if p != PR["pstate"]:
        PR["pstate"] = p
        s, c = T.canvas(520, 1000)
        art.phone(p)(c, 520, 1000)
        T.surf_to_image("", s, PR["pimg"])


# ================================================================== CAMERAS AND LIGHT
SUN = {}


def camera(t):
    """returns shot name; sets camera, visibility and light"""
    cam = bpy.context.scene.camera
    d = wob(t, 77, .07) * .012
    ch = dict(hero=1, maya=1, head=1, crowd=1, cup=1)
    sun, fill = (-.80, .50, -.27), 1.0
    if t < B:
        n, e, a, l = "A", lerp((-.34, -1.98, 1.60), (-.28, -1.82, 1.58), smooth(t / B)), (.03, .0, 1.45), 31
    elif t < C:
        u = (t - B) / (C - B)
        n, e, a, l = "B", lerp((.52, -.02, 1.58), (.55, -.12, 1.55), smooth(u)), (.72, -.92, 1.235), 34
        ch.update(hero=0)
        sun = (-.75, -.55, -.42)
    elif t < D:
        u = (t - C) / (D - C)
        n, e, a, l = "C", lerp((-.60, -1.74, 1.20), (-.50, -1.60, 1.24), smooth(u)), (.05, -.05, 1.42), 35
        ch.update(maya=0)
    elif t < EE:
        s = key(t, (DECL, 0), (DECL + .12, 1, "back"))
        n, e, a, l = "D", (.02, -.24, 1.66), (.165, -.745, 1.200), lerp(39, 47, s)
        ch.update(head=0, maya=0, cup=0)
        sun = (-.75, -.40, -.55)
    elif t < F:
        u = (t - EE) / (F - EE)
        n, e, a, l = "E", lerp((.50, .10, 1.62), (.42, -.02, 1.60), smooth(u)), (.10, -1.60, 1.36), 34
        ch.update(hero=0)
        sun = (-.66, -.62, -.40)
    elif t < BUZZ:
        u = (t - F) / (BUZZ - F)
        n, e, a, l = "F", lerp((.04, -1.62, 1.50), (.03, -1.42, 1.50), smooth(u)), (.0, 0., 1.485), 34
        ch.update(maya=0)
    elif t < H:
        u = (t - BUZZ) / (H - BUZZ)
        n, e, a, l = "G", lerp((.70, -1.60, 1.42), (.62, -1.52, 1.40), smooth(u)), (-.06, -.05, 1.27), 31
        ch.update(maya=0)
    elif t < I:
        s = smooth((t - H) / (I - H))
        n, e, a, l = "H", (-.05, .04, 1.46), (-.095, -.43, 1.175), lerp(35, 38, s)
        ch.update(head=0, maya=0, cup=0)
        sun = (-.75, -.40, -.55)
    elif t < J:
        n, e, a, l = "I", (.02, -.42, 1.50), (.0, -1.60, 1.44), 34
        ch.update(hero=0)
        sun = (-.66, -.62, -.40)
    elif t < K:
        n, e, a, l = "J", (.55, -1.50, 1.45), (-.02, -.05, 1.36), 33
        ch.update(maya=0)
    elif t < M:
        u = (t - K) / (M - K)
        n, e, a, l = "K", (.0, -1.38, 1.52), (.0, 0., 1.52), lerp(34, 45, smooth(u))
        ch.update(maya=0)
    elif t < N:
        u = (t - M) / (N - M)
        n, e, a, l = "M", lerp((-.62, -2.86, 2.46), (-.52, -2.62, 2.40), smooth(u)), (.20, .55, 1.16), 23
    else:
        u = clamp((t - N) / 2.5)
        n, e, a, l = "N", lerp((-.14, -1.88, 1.27), (-.10, -1.68, 1.31), smooth(u)), (.05, 0., 1.40), 33
        ch.update(maya=0)
    e = (e[0] + d, e[1], e[2] + d * .6)
    T.camera(cam, e, a, l)
    h = CH["hero"]
    h.show(ch["hero"])
    if ch["hero"]:
        for o in h.objs:
            if o.parent == h.neck:
                o.hide_render = not ch["head"]
    CH["maya"].show(ch["maya"])
    near = n in "BDEHI"        # looking away from the room: nobody else can be in frame
    for k in CH:
        if k not in ("hero", "maya"):
            CH[k].show(not near)
    for k in ("phone2", "phone3", "watch", "bag"):
        PR[k].hide_render = near
    for k in ("dispb", "disps", "displeg"):
        PR[k].hide_render = n not in "BEM"
    for k in ("card", "card0", "card1"):
        PR[k].hide_render = PR[k].hide_render or n == "E"
    for k in ("termb", "terms", "keys", "kno", "kfix", "kyes"):
        PR[k].hide_render = n == "N"
    for k in ("cup", "cups", "cupl"):
        PR[k].hide_render = not ch["cup"]
    so = SUN["sun"]
    so.data.energy = 3.4 if n == "B" else 5.2
    so.matrix_world = Vector(sun).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    # soft bounce from the camera side, so faces never go muddy
    fo = SUN["fill"]
    ev, av = Vector(e), Vector(a)
    dv = (av - ev).normalized()
    pos = av - dv * 2.2 + Vector((0, 0, .9)) + dv.cross(Vector((0, 0, 1))) * -1.0
    fo.matrix_world = Matrix.Translation(pos) @ (av - pos).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    fo.data.energy = (16 if n in "ACFGJKN" else 14 if n in "EI" else 10 if n in "BDH" else 40)
    ik = {"H": .55, "D": .6, "K": .85, "F": .9, "M": 1.35}.get(n, 1.0)
    for c in CH.values():
        c.set_ink(ik)
    return n


def build(width, samples):
    sc, cam = T.start((width, width * 9 // 16), samples)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*T.lin(hexc("#f1e6e2")), 1)
    bg.inputs[1].default_value = .92
    sd = bpy.data.lights.new("sun", "SUN")
    sd.energy, sd.color, sd.angle = 6.0, (1, .80, .54), .004
    SUN["sun"] = bpy.data.objects.new("sun", sd)
    sd.shadow_maximum_resolution = .0004
    if os.environ.get("DRAFT"):
        sc.eevee.use_shadows = False
    ad = bpy.data.lights.new("fill", "AREA")
    ad.energy, ad.color, ad.size, ad.use_shadow = 16, (1, .93, .86), 1.6, False
    SUN["fill"] = bpy.data.objects.new("fill", ad)
    for o in SUN.values():
        sc.collection.objects.link(o)
    if not os.environ.get("NOGI"):
        sc.eevee.use_raytracing = True
        sc.eevee.ray_tracing_method = "SCREEN"
        sc.eevee.ray_tracing_options.resolution_scale = "4"
        sc.eevee.ray_tracing_options.trace_max_roughness = 0.0
        sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
        sc.eevee.fast_gi_resolution = "4"
        sc.eevee.fast_gi_distance = 1.6
        sc.eevee.fast_gi_ray_count = 2
        sc.eevee.fast_gi_step_count = 6
    build_set()
    build_cast()
    build_props()
    return sc


def frame(t):
    hero(t)
    maya(t)
    crowd(t)
    props(t)
    return camera(t)


def _room():
    """leave cleanly (code 75) once memory has crept up; the wrapper starts a fresh process"""
    r=int(open("/proc/self/statm").read().split()[1])*4096/1e6; _room.b=min(getattr(_room,"b",r) if _room.k>4 else r,1e9); _room.k+=1
    if _room.k>6 and(r>_room.b+650 or r>3300): print("fresh start at",int(r),"MB",flush=True); os._exit(75)
_room.k=0
if __name__ == "__main__":
    a = sys.argv
    t0 = time.time()
    if a[1] == "proj":     # screen position of every head in the wide shot
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc = build(1920, 1)
        res = {}
        order = ["gran", "boss", "teen", "beard", "kid", "maya", "pony", "lap", "read"]
        for fr in range(int(M * FPS), int(N * FPS) + 2):
            frame(min(fr / FPS, N - .001))
            bpy.context.view_layer.update()
            row = []
            for n in order:
                c = CH[n]
                p = c.neck.matrix_world.translation
                top = c.neck.matrix_world @ Vector((0, 0, c.sh[2] * 1.12))
                u, v = w2c(sc, sc.camera, p), w2c(sc, sc.camera, top)
                row.append((n, round(u.x * 1920, 1), round((1 - u.y) * 1080, 1), round(abs(v.y - u.y) * 1080, 1)))
            res[fr] = row
        json.dump(res, open(os.path.join(TD, "proj.json"), "w"))
        print(row)
        sys.exit()
    if a[1] == "still":
        ts, W, S, out = [float(x) for x in a[2].split(",")], int(a[3]), int(a[4]), a[5]
        jobs = [(t, f"{out}/s_{t:06.2f}.png") for t in ts]
    elif a[1] == "work":     # several workers share one folder: python cafe.py work WIDTH SAMPLES OUTDIR
        W, S, out = int(a[2]), int(a[3]), a[4]
        jobs = [(f / FPS, f"{out}/f_{f:05d}.png") for o in (0, 1) for f in range(o, int(round(END * FPS)), 2) if f < TITLE * FPS + 6 or f % 2 == 0]   # even frames first: a full video on twos early
    else:
        f0, f1, st, W, S, out = [int(x) for x in a[2:7]] + [a[7]]
        jobs = [(f / FPS, f"{out}/f_{f:05d}.png") for f in range(f0, f1, st)]
    os.makedirs(out, exist_ok=True)
    jobs = [j for j in jobs if not os.path.exists(j[1])]
    sc = build(W, S)
    print("build", round(time.time() - t0, 1), flush=True)
    if os.environ.get("MOTION"):      # eased heads and eyes, every frame, saved as jpg
        sys.path.insert(0, os.path.join(HERE, "../ep02")); import motion as MO, gloss, face3d; face3d.build(CH); gloss.gloss(); MO.install(lambda n: "x"); MO.bake(0, 1004, lambda i: frame(i / FPS), only_head=True); print("bake cafe", flush=True)
        sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 97
        for f in [f for f in range(1004) if not os.environ.get("SPARSE") or f % 30 == 0]:
            p = f"{out}/f_{f:05d}"
            if os.path.exists(p + ".jpg"): continue
            _room()
            try: os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            print("claim", p, flush=True); MO.seek(f); frame(f / FPS); sc.render.filepath = p + ".tmp.jpg"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.jpg", p + ".jpg"); print("done cafe", f, flush=True)
        sys.exit()
    for t, p in jobs:
        t1 = time.time()
        if a[1] == "work":
            if os.path.exists(p) or (os.environ.get("EVEN") and int(p[-9:-4]) % 2):
                continue
            _room()
            try:
                os.close(os.open(p[:-4] + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            print("claim", p[:-4], flush=True)
        n = frame(t)
        t2 = time.time()
        sc.render.filepath = p[:-4] + ".tmp.png"
        bpy.ops.render.render(write_still=True)
        os.replace(p[:-4] + ".tmp.png", p)
        print("done", n, round(t, 2), "pose", round(t2 - t1, 2), "render", round(time.time() - t2, 2), flush=True)
