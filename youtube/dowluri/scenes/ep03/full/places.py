"""the places of the film"""
from core import *
from core import _img
import themes as TH
def tex(n, w, h, f, k=1., alpha=False): return flat("#ffffff", n, _img(n, w, h, f), k, alpha)
def stex(n, w, h, f, spec=0.): return soft("#ffffff", n, _img(n, w, h, f), spec)
def handprop(n, parts):
    """parts: (VF, material, ink). Returns an empty that carries them; parked when unused"""
    e = empty(n); [prop(n + str(i), vf, m, e, k, sm) for i, (vf, m, k, sm) in enumerate([(*q, True)[:4] for q in parts])]; G.reset.append(e); return e
def checks(a, b, line): return O.floor_tex(a, b, line) if False else Q._f(a, b, line)
def room(n, hw, yb, yf, H, wall=None, floor=None, band=None, base="#2a2350", nuv=(2, 2), rays=12):
    """every room has its own wall, floor and ceiling (themes.py)"""
    wl, ws, fl = TH.ROOMS[n](); st = Set(n); st.grid((-hw, yf, 0), (2 * hw, 0, 0), (0, yb - yf, 0), fl, (40, 40)); st.grid((-hw, yb, 0), (2 * hw, 0, 0), (0, 0, H), wl, (40, 24)); st.grid((-hw, yf, 0), (0, yb - yf, 0), (0, 0, H), ws, (30, 20)); st.grid((hw, yb, 0), (0, yf - yb, 0), (0, 0, H), ws, (30, 20))
    st.box((2 * hw, .06, .16), (0, yb - .03, .08), soft(base), .01); [st.box((.06, yb - yf, .16), (q * (hw - .03), (yb + yf) / 2, .08), soft(base), .01) for q in (-1, 1)]
    cs = Set(n + "cl"); cm = TH.T("cl" + n, 1400, 1200, TH.ceil_tex(n))
    if n == "caf":      # striped tent cloth, sagging between the poles
        N_, m_ = 72, 20; V = np.array([(-hw + 2 * hw * i / m_, yf + (yb - yf) * j / N_, H - .05 - .30 * abs(math.sin(j / N_ * math.pi * 6))) for j in range(N_ + 1) for i in range(m_ + 1)]); cs.put((V, [(j * (m_ + 1) + i, (j + 1) * (m_ + 1) + i, (j + 1) * (m_ + 1) + i + 1, j * (m_ + 1) + i + 1) for j in range(N_) for i in range(m_)]), cm, True, uv=[(i / m_, j / N_) for j in range(N_ + 1) for i in range(m_ + 1)]); [cs.put(tube([(-hw, yf + (yb - yf) * k / 6, H - .04), (hw, yf + (yb - yf) * k / 6, H - .04)], .05, 8), soft("#14a89a"), True) for k in range(7)]
    else:
        cs.grid((-hw, yf, H), (0, yb - yf, 0), (2 * hw, 0, 0), cm, (10, 10))
        if n in ("gym", "str"): [cs.box((2 * hw, .16, .16), (0, y, H - .08), soft("#ffb42e" if n == "gym" else "#14807f"), .01) for y in np.arange(yf + 1, yb, 1.9)]
    co = cs.finish(rays=6); co.visible_shadow = False; return st
hx = lambda c: "#%02x%02x%02x" % tuple(int(round(255 * clamp(q))) for q in c) if not isinstance(c, str) else c
def outdoor_sky(n, top, bot, clouds="#ffffff", seed=3, sun=None):
    def f(c, w, h):
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc(top)); g.add_color_stop_rgb(1, *hexc(bot)); c.set_source(g); c.paint(); r = random.Random(seed)
        if sun: [(c.set_source_rgba(*hexc(sun), a), c.arc(w * .30, h * .62, R_ * h, 0, TAU), c.fill()) for R_, a in ((.34, .12), (.24, .18), (.15, 1.))]
        for i in range(11):
            x, y, k = w * (i + r.uniform(.1, .9)) / 11, h * r.uniform(.28, .80), r.uniform(.5, 1.15)
            for col, dy in ((hx(mix(clouds, bot, .55)), 7), (clouds, 0)): [dot(c, x + q * 34 * k, y + dy * k - abs(math.cos(q * .55)) * 24 * k, (20 + 13 * math.cos(q * .6)) * k, col) for q in (-2.4, -1.5, -.6, .3, 1.2, 2.1)]; c.rectangle(x - 84 * k, y + dy * k - 6, 160 * k, 16 * k); rgb(c, col); c.fill()
    return flat("#ffffff", n, _img(n, 2400, 700, f))
def nightwin(c, W_, H_): g = cairo.LinearGradient(0, 0, 0, H_); g.add_color_stop_rgb(0, *hexc("#101a5a")); g.add_color_stop_rgb(1, *hexc("#2f5fb8")); c.set_source(g); c.paint(); r = random.Random(2); [dot(c, r.uniform(0, W_), r.uniform(0, H_), r.uniform(1, 3), "#ffffff") for _ in range(50)]; dot(c, W_ * .70, H_ * .34, W_ * .15, "#fff0b8"); [dot(c, W_ * (.1 + .2 * k), H_ * 1.04, W_ * .17, "#1c3f86") for k in range(6)]
def winsky(c, w, h):
    g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc("#2f9fff")); g.add_color_stop_rgb(1, *hexc("#c9f0ff")); c.set_source(g); c.paint(); [dot(c, w * (x + .07 * k), h * (y - .03 * abs(math.cos(k))), w * .075, "#ffffff") for x, y in ((.15, .35), (.55, .22)) for k in range(4)]; [dot(c, w * (.1 + .2 * k), h * 1.02, w * .17, ("#4fce3f", "#37b53a")[k % 2]) for k in range(6)]
def skydome(st, m, R_=110, z0=-8, z1=58, n=36): V = [(R_ * math.cos(a), R_ * math.sin(a), z) for z in (z0, z1, z1 * 5) for a in np.linspace(-.35, math.pi + .35, n)]; st.put((np.array(V), [(i + 1, i, i + n, i + n + 1) for i in range(2 * n) if i % n < n - 1]), m, True, uv=[(1 - (i % n) / (n - 1), .004 if i < n else .992) for i in range(3 * n)])
def backdome(st, m, R_=110, z0=-8, z1=58, n=36): V = [(R_ * math.cos(a), R_ * math.sin(a), z) for z in (z0, z1, z1 * 5) for a in np.linspace(math.pi - .35, TAU + .35, n)]; st.put((np.array(V), [(i + 1, i, i + n, i + n + 1) for i in range(2 * n) if i % n < n - 1]), m, True, uv=[(1 - (i % n) / (n - 1), .004 if i < n else .992) for i in range(3 * n)])
def tree(st, x, y, k=1., c="#2fa85a", tr="#7a4324"):
    st.put(tube([(x, y, 0), (x + .03 * k, y, .8 * k), (x, y, 1.7 * k)], [.17 * k, .12 * k, .09 * k], 12), soft(tr), True); r = random.Random(int(x * 7 + y * 3)); [st.put(ellipsoid((q * k, q * k, q * .9 * k), (x + a * k, y + b * k, z * k), 18, 12), soft(mix(c, "#d8f05a", r.uniform(0, .25))), True) for a, b, z, q in ((0, 0, 2.5, .85), (-.55, .1, 2.1, .58), (.55, -.05, 2.15, .60), (.1, -.3, 2.0, .5), (.15, .1, 3.1, .5))]
def house(st, x, y, c, rf, w=5., h=3.1, d=4., door="#ff8a1f"):
    st.box((w, d, h), (x, y, h / 2), soft(c), .06); zz = h; V = np.array([(x - w / 2 - .35, y - d / 2 - .35, zz), (x + w / 2 + .35, y - d / 2 - .35, zz), (x + w / 2 + .35, y + d / 2 + .35, zz), (x - w / 2 - .35, y + d / 2 + .35, zz), (x - w / 2 - .1, y, zz + 1.9), (x + w / 2 + .1, y, zz + 1.9)]); st.put((V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]), soft(rf)); f = y - d / 2
    st.box((.95, .08, 1.8), (x, f - .02, .9), soft(door), .03); st.box((1.15, .06, 2.0), (x, f, 1.), soft("#fff6ea"), .02); st.box((1.5, .7, .14), (x, f - .35, .07), soft("#e7d3c0"), .02); st.put(ellipsoid(.05, (x + .34, f - .09, .9)), soft("#ffd23a"), True)
    for q in (-1, 1): st.box((1.05, .07, 1.05), (x + q * w * .32, f, 1.65), soft("#fff6ea"), .02); st.box((.86, .05, .86), (x + q * w * .32, f - .03, 1.65), flat("#bfeaff"), .01); st.box((.05, .08, .86), (x + q * w * .32, f - .04, 1.65), soft("#fff6ea"), .0); st.box((1.1, .25, .22), (x + q * w * .32, f - .15, 1.0), soft("#a8542a"), .03); [st.put(ellipsoid(.10, (x + q * w * .32 + a, f - .18, 1.18)), soft(("#ff5a8a", "#ffd23a", "#ff7a3a")[int(a * 9) % 3]), True) for a in (-.36, -.12, .12, .36)]
    st.box((.5, .5, 1.3), (x + w * .28, y + .3, h + 1.6), soft("#b8452f"), .03)
# ------------------------------------------------------------------ hand props shared by several places
def door_taco():
    """the locker door, folded in half"""
    a = np.linspace(-1, 1, 22); P_ = [(math.copysign(1, u) * (.045 + .30 * abs(u) ** 1.0 * .42), 0, .42 * abs(u) ** 1.35) for u in a]; V = []; 
    for x, _, z in P_: V += [(x, -.52, z), (x, .52, z)]
    return (np.array(V), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(21)])
def notebook():
    def pg(c, w, h): rgb(c, "#fffaf0"); c.paint(); c.set_source_rgba(.2, .5, .9, .35); c.set_line_width(3); [(c.move_to(0, h * k / 12), c.line_to(w, h * k / 12), c.stroke()) for k in range(1, 12)]; word(c, "LAUGH = ?", w / 2, h * .30, h * .17, "Gochi Hand", "#e0342c"); [(c.move_to(w * .15, h * y), c.curve_to(w * .3, h * (y - .05), w * .5, h * (y + .05), w * x, h * y), ink(c, 5), c.stroke()) for y, x in ((.48, .8), (.60, .7), (.72, .85))]
    e = handprop("nbk", [(rbox((.25, .020, .32), (0, 0, 0), .008), cel("#ff8a1f", "#b8501a"), .7, False), (rbox((.23, .016, .30), (0, -.010, 0), .004), cel("#fffaf0"), .0, False)]); o = quadobj("nbp", .22, .285, tex("nbp", 330, 430, pg), 0, e); o.location = (0, -.020, 0); o.rotation_euler = (math.pi / 2, 0, 0); return e
def pencil_(): return handprop("pcl", [(tube([(0, 0, -.09), (0, 0, .09)], .011, 8), cel("#ffd23a", "#d9901a"), .5), (lathe([(.011, -.088), (.002, -.115)], 8), cel("#f6dcb0"), .3), (lathe([(.012, .085), (.012, .108), (.006, .114)], 8), cel("#ff6f91"), .4)])
def phone(scr, n="phn", w_=.15, h_=.30):
    e = handprop(n, [(rbox((w_ + .022, .022, h_ + .03), (0, 0, 0), .010), cel("#20264a"), .8, False)]); o = quadobj(n + "s", w_, h_, scr, 0, e); o.location = (0, -.0125, 0); o.rotation_euler = (math.pi / 2, 0, 0); e["s"] = 1; G.__dict__.setdefault("scr", {})[n] = o; return e
def vidscreen(views, i):
    def f(c, w, h):
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc("#ffd166")); g.add_color_stop_rgb(1, *hexc("#ff8a3a")); c.set_source(g); c.paint(); dot(c, w / 2, h * .46, w * .26, "#f6bd8b", w * .02)
        vp = os.path.join(ROOT, "assets3d/ep03/viral.png")
        if os.path.exists(vp): c.save(); c.rectangle(0, 0, w, h * .75); c.clip(); q = cairo.ImageSurface.create_from_png(vp); k_ = max(w / q.get_width(), h * .75 / q.get_height()); c.translate((w - q.get_width() * k_) / 2, 0); c.scale(k_, k_); c.set_source_surface(q, 0, 0); c.paint(); c.restore()
        else: dot(c, w * .5, h * .47, w * .1, INKC)
        rgb(c, "#1b2048"); c.rectangle(0, h * .74, w, h * .26); c.fill(); word(c, views, w / 2, h * .865, w * (.25 if len(views) < 6 else .185), "Anton", "#ffd23a"); word(c, "VIEWS", w / 2, h * .955, w * .12, "Lilita One", "#ffffff"); c.set_source_rgba(1, 1, 1, .9); c.move_to(w * .06, h * .05); c.line_to(w * .06, h * .11); c.line_to(w * .16, h * .08); c.close_path(); c.fill()
    return tex(f"vid{i}", 300, 600, f, 1.15)
def trashcan(): return handprop("bin", [(lathe([(.17, 0), (.20, .02), (.235, .56), (.25, .58), (.25, .63), (.215, .64), (.20, .56)], 32), cel("#1fae78", "#0e6f62"), 1.2), (lathe([(.217, .20), (.224, .32)], 32), cel("#fff6ea"), 0)])
def cereal(): return handprop("bowl", [(lathe([(.045, 0), (.05, .01), (.12, .07), (.13, .105), (.115, .10)], 28), cel("#ff4f6a", "#a81f4f"), .8), (lathe([(0, .088), (.116, .090)], 24), cel("#fffaf0"), 0), (join([ellipsoid((.016, .016, .010), (.07 * math.cos(i * 2.4) * (i % 4 + 1) / 4, .07 * math.sin(i * 2.4) * (i % 4 + 1) / 4, .094), 8, 6) for i in range(12)]), cel("#ff9a2a"), .3), (tube([(.02, .0, .10), (.10, .02, .19), (.15, .03, .25)], [.018, .008, .008], 8), cel("#d5dbea"), .5)])
def jar_obj():
    k = P(); J = empty("jar"); k.jar = J; prop("jb", lathe([(.085, 0), (.098, .012), (.098, .17), (.078, .195)], 32), cel("#a9d977", "#86b85a"), J, .9); [prop("pk", tube([(.088 * math.cos(a), .088 * math.sin(a), .142), (.088 * math.cos(a), .088 * math.sin(a), .175)], .017, 10), cel("#4f9a3a"), J, 0) for a in np.arange(7) * .9]
    def lab(c, w, h): rgb(c, "#fff8ea"); c.paint(); rgb(c, "#e0342c"); c.rectangle(0, 0, w, h * .12); c.rectangle(0, h * .88, w, h * .12); c.fill(); [word(c, "PICKLES", w * x, h * .68, h * .46, "Lilita One", "#3f8a2e") for x in (.25, .75)]
    a_ = np.linspace(0, TAU, 49); Vv = np.array([(.1015 * math.cos(t), .1015 * math.sin(t), z) for z in (.045, .135) for t in a_]); lb = prop("jlb", to_mesh("jlb", (Vv, [(i, i + 1, i + 50, i + 49) for i in range(48)])), flat("#ffffff", "lab", _img("lab", 1200, 220, lab)), J, 0); u_ = lb.data.uv_layers.new(name="UV").data
    for l in lb.data.loops: u_[l.index].uv = ((l.vertex_index % 49) / 48, l.vertex_index // 49)
    k.lid = prop("lid", lathe([(.088, 0), (.092, .004), (.092, .036), (.084, .042)], 32), cel("#e0342c"), None, .9); G.reset += [J, k.lid]; return k
def goose_obj(n="goo"):
    """a real 3D goose: body root, neck+head, two wings, two feet"""
    g = P(); W_ = cel("#ffffff", "#b9c4ea"); O_ = cel("#ff8a1a", "#c9501a"); g.r = empty(n); g.h = empty(n + "h"); g.h.parent = g.r; g.h.location = (0, -.20, .46)
    prop("gb", clay(n + "b", [ellipsoid((.20, .34, .20), (0, .02, .42)), ellipsoid((.10, .18, .09), (0, .34, .50)), ellipsoid((.12, .12, .13), (0, -.20, .46))], .012, 5, .4), W_, g.r, 1.1); prop("gn", clay(n + "n", [tube([(0, 0, 0), (0, -.07, .14), (0, -.03, .32), (0, -.04, .46)], [.085, .062, .055, .060], 16), ellipsoid((.082, .105, .082), (0, -.075, .50))], .010, 4, .4), W_, g.h, 1.); prop("gk", clay(n + "k", [ellipsoid((.042, .095, .026), (0, -.20, .490)), ellipsoid((.036, .070, .018), (0, -.18, .462))], .007, 3, .4), O_, g.h, .8)
    for q in (-1, 1): prop("ge", ellipsoid((.012, .020, .024), (q * .072, -.115, .525)), flat(INKC), g.h, 0); prop("gbw", tube([(q * .060, -.168, .548), (q * .082, -.100, .575)], .009, 8), flat(INKC), g.h, 0)
    g.w = {}; g.f = {}
    for q in (-1, 1): e = empty(n + "w"); e.parent = g.r; e.location = (q * .17, -.08, .50); prop("gw", clay(n + "w", [ellipsoid((.040, .24, .12), (q * .02, .16, -.04)), ellipsoid((.030, .14, .07), (q * .02, .34, -.03))], .010, 4, .4), cel("#eef1ff", "#a9b4e0"), e, .9); g.w[q] = e; f_ = empty(n + "f"); f_.parent = g.r; f_.location = (q * .085, 0, .26); prop("gl", tube([(0, 0, 0), (0, 0, -.23)], .016, 8), O_, f_, .6); prop("gt", clay(n + "t", [ellipsoid((.055, .080, .014), (0, -.05, -.245))], .006, 2, .5), O_, f_, .6); g.f[q] = f_
    G.reset.append(g.r); return g
def goose_pose(g, loc, yaw=0, pitch=0, roll=0, walk_=0, flap=0., neck=0., sc=1.):
    at(g.r, loc, (math.radians(pitch), math.radians(roll), math.radians(yaw)), sc); g.h.rotation_euler = (math.radians(neck) + .12 * math.sin(walk_ * TAU), 0, 0)
    for q in (-1, 1): g.w[q].rotation_euler = (0, -q * (.10 + 1.25 * flap * (.6 + .4 * math.sin(G.T * 26))), 0); g.f[q].rotation_euler = (.55 * math.sin(walk_ * TAU + (0 if q > 0 else math.pi)), 0, 0)
# ------------------------------------------------------------------ 1. school hallway
HXD = Q.sets.HX
@place("hall", "day", "#1e2390")
def hall(w):
    h = TH.hallway2(); w.h = h; w.nb = notebook(); w.pc_ = pencil_(); w.bin = trashcan(); w.taco = handprop("tac", [(door_taco(), cel("#ff8a1f", "#b8501a"), 1.)]); [setattr(m, "offset", 0) for o in w.taco.children for m in o.modifiers]
    for q in (-1, 1): [prop("tv", tube([(q * (.12 + .012 * k), -.12 + .0, .20 + .05 * k), (q * (.12 + .012 * k), .12, .20 + .05 * k)], .008, 6), cel("#c9560a"), w.taco, .2) for k in range(3)]
    h.shaft.hide_render = True; h.mo.hide_render = False; h.mo.visible_shadow = False; w.pud = [prop("lun", vf, m, None, .8) for vf, m in ((lathe([(.10, 0), (.13, .02), (.13, .025)], 24), cel("#ff6b57")), (ellipsoid((.05, .05, .05), (0, 0, 0)), cel("#e0342c")), (rbox((.14, .13, .05), (0, 0, 0), .02), cel("#f3c98a")), (rbox((.15, .14, .012), (0, 0, 0), .004), cel("#7ec850")), (rbox((.09, .06, .13), (0, 0, 0), .01), cel("#37a8ff")))]; G.reset += w.pud + [h.door, h.table] + h.screws
    ew = Set("endw"); ew.grid((HXD, YA + .05, 0), (-2 * HXD, 0, 0), (0, 0, 3.35), TH.T("sbe", 1400, 1000, TH.swoosh()), (20, 14)); ew.box((1.9, .1, 2.15), (0, YA + .10, 1.07), soft("#5c1238"), .02); [ew.box((.86, .1, 2.0), (q * .45, YA + .14, 1.0), soft("#ff6a47"), .02) for q in (-1, 1)]; [ew.put(ellipsoid((.22, .03, .22), (q * .45, YA + .19, 1.42)), flat("#bfeee6"), True) for q in (-1, 1)]; ew.finish(rays=8).visible_shadow = False
    w.eyes = [handprop(f"gey{i}", [(ellipsoid((.085, .105, .02), (0, 0, 0)), flat("#ffffff"), .9), (ellipsoid((.036, .042, .012), (0, .01, .018)), flat(INKC), 0), (ellipsoid((.012, .014, .006), (-.014, .026, .030)), flat("#ffffff"), 0)]) for i in range(2)]
    w.d2 = handprop("d2", [(rbox((.06, 1.0, 1.90), (0, 0, 0), .02), cel("#e8622a", "#9c3324"), 1.1, False), (rbox((.075, .42, .62), (0, 0, .42), .02), flat("#bfe8ff"), .8, False), (ellipsoid((.05, .05, .05), (-.07, -.38, -.02)), cel("#ffcf33"), .8)]); w.knob = handprop("kno", [(ellipsoid((.05, .05, .05), (0, 0, 0)), cel("#ffcf33", "#c9801a"), .8), (tube([(0, 0, 0), (0, .10, 0)], .022, 8), cel("#dfe5f2"), .6)])
    G.crowd["hl"] = crowd_build("hc", [(x * .62 + .2 * math.sin(y * 9 + x), 3.4 + y * .85, 0, 8 * math.sin(x * 3 + y)) for y in range(5) for x in range(-2, 3)], 3)
    def pre(G_): h.door.location = h.doorhome; h.door.rotation_euler = (0, 0, 0); move_motes(h, G.T); h.hole.location = h.doorhome if False else (0, -400, 0)
    h.hole = empty("hole"); w.pre = pre
def wm_pack(): pass
# ------------------------------------------------------------------ 2. kitchen
@place("kit", "day", "#1e2390")
def kit(w):
    k = TH.kitchen2(); w.k = k; [setattr(o, "location", (0, -400, 0)) for o in (k.under if hasattr(k.under, "location") else k.fridge,)]; G.reset += [k.jar, k.lid, k.broom]; k.fridge.location = (.55, .75, 0); w.bowl = cereal(); w.phn = phone(tex("chat", 300, 600, chatscr, 1.1)); w.bed = bed_obj(); w.k.isl.location = (0, -.72, 0); w.ray = None
    def pre(G_): k.isl.location = (-.65, -.72, 0); k.fridge.location = (.55, .75, 0); k.fridge.rotation_euler = (0, 0, 0)
    w.pre = pre; w.nwin = quadobj("nwn", 1.04, 1.0, tex("nwk", 420, 400, nightwin)); w.nwin.rotation_euler = (math.pi / 2, 0, 0); G.reset.append(w.nwin); w.rub = [prop("rb", rbox((.5, .34, .09), (0, 0, 0), .03), cel(("#d98f5a", "#118488", "#f1e9ff")[i % 3]), None, .9, False) for i in range(8)]; G.reset += w.rub
    def holef(c, W_, H_):
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); r = random.Random(4); n = 22
        for s_, col in ((.47, "#8a4a2a"), (.40, "#20133a")):
            for i in range(n): a = i * TAU / n; q = s_ * (1 + .12 * (r.random() - .5) * 2); (c.move_to if i == 0 else c.line_to)(W_ / 2 + math.cos(a) * q * W_, H_ / 2 + math.sin(a) * q * H_)
            c.close_path(); rgb(c, col); c.fill()
def chatscr(c, w, h):
    rgb(c, "#0f7f86"); c.paint()
    for i, (x, y, W_, col) in enumerate(((.08, .08, .60, "#ffffff"), (.30, .20, .62, "#ffd23a"), (.08, .32, .48, "#ffffff"), (.38, .44, .54, "#ffd23a"), (.08, .56, .66, "#ffffff"))): BU.rr(c, x * w, y * h, W_ * w, .085 * h, .03 * h); rgb(c, col); c.fill(); rgb(c, "#20264a"); c.rectangle(x * w + .05 * w, y * h + .035 * h, W_ * w * .7, .014 * h); c.fill()
def bed_obj():
    e = handprop("bed", [(rbox((1.20, 2.10, .22), (0, 0, .30), .05), cel("#fff6ea", "#c9b0d0"), 1.2, False), (rbox((1.30, 2.20, .16), (0, 0, .16), .04), cel("#b8652a", "#6f3524"), 1.2, False), (rbox((1.34, .12, .95), (0, 1.10, .48), .06), cel("#b8652a", "#6f3524"), 1.2, False), (rbox((1.34, .12, .50), (0, -1.10, .28), .06), cel("#b8652a", "#6f3524"), 1.2, False), (clay("plw", [rbox((.72, .40, .16), (0, .76, .47), .07)], .012, 5, .4), cel("#ffffff", "#b9c4ea"), 1.)] + [(tube([(x, y, 0), (x, y, .12)], .05, 10), cel("#6f3524"), .8) for x in (-.58, .58) for y in (-1.05, 1.05)]); return e
def blanket(n="blk", col="#ff6b2a", sh="#a8283f"):
    a, b = 16, 20; o = prop(n, (np.zeros(((a + 1) * (b + 1), 3)), [(j * (a + 1) + i, j * (a + 1) + i + 1, (j + 1) * (a + 1) + i + 1, (j + 1) * (a + 1) + i) for j in range(b) for i in range(a)]), cel(col, sh), None, 1.1); o.modifiers["ink"].offset = 0; G.reset.append(o); return o
def blanket_pose(o, loc, lump=.20, lift=0.):
    a, b = 16, 20; V = []
    for j in range(b + 1):
        v = j / b
        for i in range(a + 1): u = i / a * 2 - 1; top = .43 + lump * math.exp(-(u / .42) ** 2) * smooth(v * 5) * (1 - .35 * v) + lift * math.sin(math.pi * v); x = u * .70; z = top - .30 * smooth((abs(u) - .80) / .2) - .24 * smooth((.05 - v) / .05); V.append((x, -1.02 + 1.35 * v, z + .006 * math.sin(u * 9 + v * 7)))
    o.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); o.data.update(); o.location = XY(loc)
# ------------------------------------------------------------------ 3. stairs with a goose
@place("stairs", "warm", "#ffcf6a")
def stairs(w):
    st = room("str", 5, 3.2, -6, 5.2, soft("#f2694a"), stex("sfl", 512, 512, checks("#ffe3b8", "#17978f", "#ffcf33")), ("#ffcf33", 2.6), "#7a1f46")
    for i in range(9): st.box((.46, 2.3, .24 * (9 - i)), (-3.2 + i * .46, 1.6, .12 * (9 - i)), soft(("#fff1d6", "#ffe0b0")[i % 2]), .012); st.box((.10, 2.34, .05), (-3.2 + i * .46 + .20, 1.6, .24 * (9 - i) - .01), soft("#17978f"), .01)
    st.box((2.6, 2.3, 2.16), (-4.7, 1.6, 1.08), soft("#fff1d6"), .01); r_ = [(-3.9 + i * .46, .40, 2.95 - .24 * i) for i in range(10)]; st.put(tube(r_, .05, 10), soft("#ffcf33"), True); [st.put(tube([(x, .40, z - .95), (x, .40, z)], .028, 8), soft("#ffcf33"), True) for x, _, z in r_[::1]]
    for i, x in enumerate((-.5, 1.0, 2.5)): st.quad((x, 3.17, 1.35), (.98, 0, 0), (0, 0, 1.23), flat("#ffffff", f"prt{i}", _img(f"prt{i}", 420, 526, TH.portrait(i)), alpha=True))
    st.put(lathe([(.16, 0), (.24, .40), (.26, .44), (.20, .44)], 24, c=(3.9, 2.4, 0)), soft("#17978f"), True); [st.put(tube([(3.9, 2.4, .4), (3.9 + math.cos(a) * .2, 2.4 + math.sin(a) * .2, 1.0), (3.9 + math.cos(a) * .55, 2.4 + math.sin(a) * .5, 1.25)], [.03, .06, .008], 8), soft("#3fae5a"), True) for a in np.arange(8) * TAU / 8]
    st.finish(rays=12); w.g = goose_obj(); w.fe = [prop("fe", clay("fe", [ellipsoid((.018, .06, .007), (0, 0, 0))], .006, 2, .5), cel("#ffffff", "#b9c4ea"), None, .5) for _ in range(10)]; G.reset += w.fe
# ------------------------------------------------------------------ 4. gym
@place("gym", "warm", "#ff9a5a")
def gym(w):
    def fl(c, W_, H_):
        r = random.Random(2)
        for j in range(16):
            x = -r.uniform(0, 200)
            while x < W_: L = r.uniform(140, 320); rgb(c, r.choice(("#f2a552", "#eb9a48", "#f7b060"))); c.rectangle(x, j * H_ / 16, L, H_ / 16); c.fill(); c.set_source_rgba(.5, .2, .1, .35); c.set_line_width(2); c.rectangle(x, j * H_ / 16, L, H_ / 16); c.stroke(); x += L
        c.set_line_width(20); rgb(c, "#0f8f96"); c.arc(W_ / 2, H_ / 2, H_ * .28, 0, TAU); c.stroke(); c.move_to(W_ / 2, 0); c.line_to(W_ / 2, H_); c.stroke(); rgb(c, "#fff6ea"); c.set_line_width(12); c.rectangle(40, 40, W_ - 80, H_ - 80); c.stroke(); goose(c, W_ / 2, H_ / 2 + 20, 1.1)
    st = room("gym", 7, 5, -7, 5.4, soft("#e8455a"), stex("gfl", 1800, 1600, fl, .7), ("#ffcf33", 1.5), "#8a1f4a", (1, 1))
    for i in range(4): st.box((2.6, .9, .36 * (i + 1)), (-4.6, 4.6 - .55 * (3 - i) * 0 - .6 * (3 - i), .18 * (i + 1)), soft(("#1aa3a3", "#17878f")[i % 2]), .02)
    st.box((1.9, .08, 1.2), (3.6, 4.90, 3.5), soft("#fff6ea"), .03); st.quad((3.0, 4.85, 3.15), (1.2, 0, 0), (0, 0, .7), flat("#ff8a5a"), ); st.put(tube([(3.6 + .32 * math.cos(a), 4.45 + .32 * math.sin(a), 3.1) for a in np.linspace(0, TAU, 30)], .028, 8), soft("#ff7a1f"), True); [st.put(tube([(3.6 + .32 * math.cos(a), 4.45 + .32 * math.sin(a), 3.1), (3.6 + .18 * math.cos(a + .3), 4.45 + .18 * math.sin(a + .3), 2.6)], .008, 5), soft("#ffffff"), True) for a in np.arange(12) * TAU / 12]
    def ban(c, W_, H_): rgb(c, "#0f8f96"); c.paint(); rgb(c, "#ffcf33"); c.rectangle(0, 0, W_, H_ * .10); c.rectangle(0, H_ * .9, W_, H_ * .1); c.fill(); word(c, "NO PAIN? GOOD.", W_ / 2, H_ * .68, H_ * .48, "Lilita One", "#fff6ea", H_ * .06)
    st.quad((-2.3, 4.94, 2.9), (4.2, 0, 0), (0, 0, .62), stex("gban", 1400, 210, ban))
    for x in (-1.9, -.2, 1.5): st.box((1.3, .05, .95), (x, 4.96, 4.45), soft("#fff6ea"), .02); st.box((1.16, .05, .82), (x, 4.94, 4.45), flat("#ffe9a8", None, None, 1.15), .01)
    for i, c_ in enumerate(("#2f7ff0", "#ffcf33", "#1aa3a3")): st.box((1.7, .30, .30 - 0), (5.4, 3.9 - i * 0, .16 + .31 * i), soft(c_), .06)
    for x, y, r_, c_ in ((4.4, 1.9, .16, "#ff7a1f"), (4.9, 2.4, .16, "#ff7a1f"), (4.7, 1.3, .22, "#2f7ff0"), (-5.9, .6, .16, "#ffcf33")): st.put(ellipsoid(r_, (x, y, r_)), soft(c_), True)
    TH.holds(st, 7, -3.5, 4.6); st.box((2.4, 1.5, .09), (0, .3, .045), soft("#1b7fd0"), .03); st.box((1.3, 1.9, .09), (-3.4, -1.4, .045), soft("#2f7ff0"), .03)
    st.finish(rays=10)
    BB = empty("bar"); w.bar = BB; G.reset.append(BB); ax = lambda VF: (np.stack([np.array(VF[0])[:, 2], np.array(VF[0])[:, 0], np.array(VF[0])[:, 1]], 1), VF[1]); prop("b0", tube([(-1.25, 0, 0), (1.25, 0, 0)], .022, 12), cel("#dfe5f2", "#8f9ac4"), BB, .8)
    for q in (-1, 1):
        for x, r_, t_, c_ in ((.90, .30, .055, "#20264a"), (1.00, .30, .045, "#ff8a1f"), (1.09, .24, .045, "#20264a")): prop("bp", ax(lathe([(.02, q * x - t_), (r_ - .02, q * x - t_), (r_, q * x - t_ * .6), (r_, q * x + t_ * .6), (r_ - .02, q * x + t_), (.02, q * x + t_)], 36)), cel(c_), BB, 1.)
    w.nb = notebook(); w.pc_ = pencil_(); w.pop = [prop("pop", clay("pop", [ellipsoid((.03, .03, .03), (.02 * math.cos(a), .02 * math.sin(a), .012 * math.sin(a * 2))) for a in np.arange(4) * 1.6], .008, 2, .5), cel("#fff1c2", "#e0b060"), None, .5) for _ in range(10)]; G.reset += w.pop
# ------------------------------------------------------------------ 5. Maya's notebook world
@place("note", "flat", "#ffe27a")
def note(w):
    def pg(c, W_, H_):
        rgb(c, "#ffe27a"); c.paint(); c.set_source_rgba(*hexc("#2f9fd8"), .60); c.set_line_width(4)
        for k in range(1, 26): c.move_to(0, H_ * k / 26); c.line_to(W_, H_ * k / 26); c.stroke()
        c.set_source_rgba(*hexc("#ff4f5a"), .9); c.move_to(W_ * .11, 0); c.line_to(W_ * .11, H_); c.stroke()
    def doodles(c, W_, H_):
        pg(c, W_, H_); r = random.Random(3)
        def cr(col, lw): c.set_source_rgb(*hexc(col)); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1)
        for k, col in enumerate(("#ff4f4a", "#ff8f2a", "#3fbf6a", "#2f9fe8", "#ff6fae")): cr(col, 26); c.arc(W_ * .80, H_ * .40, 330 - 32 * k, math.pi, TAU); c.stroke()
        for x, y, s in ((.64, .40, 1.), (.955, .405, .9), (.24, .16, 1.3), (.52, .09, 1.)): [dot(c, W_ * x + a * 44 * s, H_ * y - b * 22 * s, 36 * s, "#ffffff", 6) for a, b in ((-1, 0), (0, 1), (1, 0))]; rgb(c, "#ffffff"); c.rectangle(W_ * x - 46 * s, H_ * y - 14 * s, 92 * s, 36 * s); c.fill()
        dot(c, W_ * .20, H_ * .33, 88, "#ffb01f", 9); cr("#ffb01f", 13); [(c.move_to(W_ * .20 + 112 * math.cos(a), H_ * .33 + 112 * math.sin(a)), c.line_to(W_ * .20 + 158 * math.cos(a), H_ * .33 + 158 * math.sin(a)), c.stroke()) for a in np.arange(12) * TAU / 12]; dot(c, W_ * .20 - 30, H_ * .33 - 12, 10, INKC); dot(c, W_ * .20 + 30, H_ * .33 - 12, 10, INKC); ink(c, 9); c.arc(W_ * .20, H_ * .33 + 4, 40, .3, 2.84); c.stroke(); goose(c, W_ * .34, H_ * .42, 1.25); goose(c, W_ * .93, H_ * .23, .9, -1)
        for x, y, k_ in ((.13, .47, 1.1), (.70, .24, 1.)): cr("#7a4cc0" if 0 else "#14a89a", 12); c.move_to(W_ * x, H_ * y); c.curve_to(W_ * x + 60 * k_, H_ * y - 90 * k_, W_ * x + 130 * k_, H_ * y + 60 * k_, W_ * x + 190 * k_, H_ * y - 30 * k_); c.stroke(); c.move_to(W_ * x + 150 * k_, H_ * y - 46 * k_); c.line_to(W_ * x + 192 * k_, H_ * y - 30 * k_); c.line_to(W_ * x + 176 * k_, H_ * y + 16 * k_); c.stroke()
        cols = ("#ff6b2a", "#14a89a", "#3d4fe0", "#ff4f8a", "#ffb81f"); c.set_line_cap(1)
        for i in range(34):
            x, y, s = W_ * r.uniform(.14, .98), H_ * r.uniform(.05, .95), r.uniform(24, 52)
            if abs(x / W_ - .5) < .30 and y / H_ > .30: continue
            c.set_source_rgb(*hexc(r.choice(cols))); c.set_line_width(7); k = i % 5
            if k == 0: [(c.move_to(x, y), c.line_to(x + s * math.cos(a), y + s * math.sin(a)), c.stroke()) for a in np.arange(5) * TAU / 5 + .3]
            elif k == 1: c.arc(x, y, s * .7, 0, TAU); c.stroke(); c.arc(x, y + 2, s * .38, .3, 2.84); c.stroke()
            elif k == 2: c.move_to(x - s, y); [c.curve_to(x - s + j * s * .6, y - s * .7, x - s + j * s * .6 + s * .3, y + s * .7, x - s + (j + 1) * s * .6, y) for j in range(3)]; c.stroke()
            elif k == 3: c.rectangle(x - s / 2, y - s / 2, s, s); c.stroke()
            else: c.move_to(x, y + s * .6); c.curve_to(x - s, y - s * .2, x - s * .4, y - s, x, y - s * .3); c.curve_to(x + s * .4, y - s, x + s, y - s * .2, x, y + s * .6); c.stroke()
    def title(n, t, col):
        def f(c, W_, H_): c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); word(c, n, W_ * .11, H_ * .86, H_ * .98, "Lilita One", col, H_ * .07); word(c, t, W_ * .60, H_ * .70, H_ * (.40 if len(t) > 14 else .52), "Lilita One", col, H_ * .07)
        return f
    st = Set("note"); R_ = 3.2; N = 14; ar = [(4.6 + R_ * math.sin(a), R_ - R_ * math.cos(a)) for a in np.linspace(0, math.pi / 2, N)]; prof = [(-9, 0)] + ar + [(4.6 + R_, 9)]; V = []; U = []; L_ = [0]
    for a, b in zip(prof, prof[1:]): L_.append(L_[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for (y, z), l in zip(prof, L_): V += [(-9, y, z), (9, y, z)]; U += [(0, l / L_[-1]), (1, l / L_[-1])]
    st.put((np.array(V), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]), stex("dood", 2400, 2900, doodles), True, uv=U)
    for x, y, rz, L_, c_ in ((-3.9, 1.0, .5, 3.4, "#ff5a3a"), (3.9, .6, -.55, 3.2, "#2f9fe8"), (4.3, 1.9, -.35, 3.6, "#3fbf6a"), (-4.4, 2.4, .2, 3.6, "#ff6fae")):
        d_ = np.array((math.sin(rz), math.cos(rz))); a = np.array((x, y)) - d_ * L_ / 2; b = a + d_ * L_; st.put(tube([(*a, .17), (*b, .17)], .17, 6), soft(c_)); st.put(tube([(*b, .17), (*(b + d_ * .45), .17)], [.165, .02], 10), soft("#f6dcb0"), True); st.put(tube([(*(a - d_ * .30), .17), (*a, .17)], .172, 10), soft("#ff9ec2"), True)
    st.box((1.5, .8, .5), (-3.1, 3.6, .25), soft("#ff8fb0"), .10, .3); st.box((.62, .82, .52), (-3.55, 3.46, .26), soft("#2f9fe8"), .03, .3); st.put(tube([(2.9 + .22 * math.cos(a) * (1 if k < 20 else .7), 3.7 + .62 * math.sin(a), .05) for k, a in enumerate(np.linspace(0, 11, 50))], .035, 8), soft("#14a89a"), True); st.finish(rays=8)
    w.tit = []
    for i, (n, t, c_) in enumerate((("1", "AT you = stronger!", "#ff5a2a"), ("2", "must be REAL", "#14a89a"), ("3", "lasts 1 day", "#ff3f7a"))): o = quadobj(f"tt{i}", 4.4, 1.0, tex(f"tt{i}", 1320, 300, title(n, t, c_), 1., True)); o.rotation_euler = (math.pi / 2, 0, 0); w.tit.append(o); G.reset.append(o)
    w.car = car_obj("car", "#14b0a4"); w.bp = prop("bigp", join([tube([(0, 0, .25), (0, 0, 3.2)], .13, 6), lathe([(.13, .25), (.035, .04), (.004, 0)], 6)]), cel("#ffcf33", "#d98a1c"), None, 1.2, False); G.reset.append(w.bp); w.jk = jar_obj(); w.nb = notebook(); w.pc_ = pencil_()
    def cal(i):
        def f(c, W_, H_): rgb(c, "#ffffff"); c.paint(); rgb(c, "#e0342c"); c.rectangle(0, 0, W_, H_ * .24); c.fill(); word(c, ("MON", "TUE")[i], W_ / 2, H_ * .19, H_ * .19, "Lilita One", "#ffffff"); word(c, ("1", "2")[i], W_ / 2, H_ * .84, H_ * .60, "Anton", INKC); ink(c, W_ * .03); c.rectangle(0, 0, W_, H_); c.stroke()
        return f
    w.cal = []
    for i in (0, 1): o = quadobj(f"cal{i}", 1.3, 1.5, tex(f"cal{i}", 400, 460, cal(i))); G.reset.append(o); w.cal.append(o)
    G.crowd["n"] = crowd_build("nc", [(x * .75, 2.2 + y * .7, 0, -x * 4) for y in range(3) for x in range(-3, 4)], 5)
def car_obj(n, col):
    e = empty(n); C_ = cel(col); dk = cel("#20264a"); gl = flat("#c9f3ff"); prop("c1", clay(n + "1", [rbox((3.3, 1.5, .62), (0, 0, .62), .16)], .03, 4, .5), C_, e, 1.6); prop("c2", clay(n + "2", [rbox((1.75, 1.32, .62), (.12, 0, 1.16), .20)], .03, 4, .5), C_, e, 1.6)
    for q in (-1, 1):
        prop("cw", rbox((.68, .03, .36), (-.26, q * .668, 1.18), .05), gl, e, .8); prop("cw", rbox((.62, .03, .36), (.52, q * .668, 1.18), .05), gl, e, .8)
        for x in (-1.02, 1.02): V, F_ = lathe([(.06, -.12), (.30, -.12), (.33, -.06), (.33, .06), (.30, .12), (.06, .12)], 28); prop("wh", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .70, .33), F_), dk, e, 1.2); V, F_ = lathe([(.0, -.13), (.17, -.13), (.17, .13), (.0, .13)], 20); prop("wc", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .70, .33), F_), cel("#fff6ea"), e, .5)
        prop("hl", ellipsoid((.05, .15, .11), (-1.64, q * .48, .72)), flat("#fff3b0"), e, .8); prop("tl", ellipsoid((.05, .13, .09), (1.64, q * .50, .72)), flat("#ff4a4a"), e, .7)
    prop("cf", rbox((.03, 1.1, .36), (-.74, 0, 1.18), .05), gl, e, .8); prop("cb", rbox((.10, 1.46, .15), (-1.66, 0, .42), .05), cel("#fff6ea"), e, .9); G.reset.append(e); return e
# ------------------------------------------------------------------ 6. classroom
@place("class", "day", "#8fdcff")
def classroom(w):
    st = room("cls", 5.2, 3.6, -6, 3.9, soft("#ffc24a"), stex("cfl", 700, 700, checks("#ffe9c9", "#d9733f", "#a8452a")), ("#d8452f", 1.0), "#8a2f2f")
    def bb(c, W_, H_):
        rgb(c, "#c4472f"); c.paint(); c.set_source_rgba(1, 1, 1, .05); [(c.arc(W_ * x, H_ * y, 120, 0, TAU), c.fill()) for x, y in ((.2, .3), (.6, .7), (.85, .2))]; word(c, "2 + 2 =", W_ * .22, H_ * .36, H_ * .22, "Gochi Hand", "#fff6ea"); word(c, "fish", W_ * .46, H_ * .36, H_ * .20, "Gochi Hand", "#ffcf33"); word(c, "HOMEWORK: yes", W_ * .35, H_ * .78, H_ * .17, "Gochi Hand", "#ff9ec2"); c.set_source_rgb(*hexc("#fff6ea")); c.set_line_width(7); c.arc(W_ * .80, H_ * .45, H_ * .22, 0, TAU); c.stroke(); [(c.move_to(W_ * .80, H_ * .45), c.line_to(W_ * .80 + math.cos(a) * H_ * .22, H_ * .45 + math.sin(a) * H_ * .22), c.stroke()) for a in (0, 1.1, 2.4)]
    st.box((4.5, .08, 1.62), (-.2, 3.55, 2.05), soft("#a8542a"), .03); st.quad((-2.3, 3.49, 1.33), (4.2, 0, 0), (0, 0, 1.44), stex("bb", 1500, 514, bb)); st.box((4.3, .14, .05), (-.2, 3.47, 1.27), soft("#a8542a"), .01)
    for x in (3.3,): st.box((1.5, .08, 1.5), (x, 3.55, 2.15), soft("#fff6ea"), .03); st.quad((x - .66, 3.50, 1.49), (1.32, 0, 0), (0, 0, 1.32), tex("csky", 400, 400, winsky))
    st.box((1.7, .75, .08), (2.1, 2.1, .84), soft("#c9733a"), .02); [st.box((.08, .6, .80), (2.1 + q * .78, 2.1, .42), soft("#8a3f2a"), .01) for q in (-1, 1)]; st.put(ellipsoid(.10, (2.6, 2.0, .98)), soft("#e0342c"), True); [st.box((.34, .25, .06), (1.6, 2.1, .92 + .06 * k), soft(c_), .01, .15 * k) for k, c_ in enumerate(("#14a89a", "#ff6b57", "#3d4fe0"))]
    TH.planets(st); st.put(ellipsoid(.24, (-3.9, 3.0, 1.25)), soft("#2f9fe0"), True); st.put(tube([(-3.9, 3.0, 0), (-3.9, 3.0, 1.0)], .05, 8), soft("#a8542a"), True)
    for x in (-2.4, -.8, .8, 2.4):
        for y in (-.2, -2.0): st.box((.95, .55, .06), (x, y, .74), soft("#1fa89a"), .03); [st.put(tube([(x + a * .40, y + b * .2, 0), (x + a * .40, y + b * .2, .72)], .022, 6), soft("#20264a"), True) for a in (-1, 1) for b in (-1, 1)]
    st.finish(rays=10)
# ------------------------------------------------------------------ 7. bathroom, library, door gag
@place("bath", "warm", "#ffb0c4")
def bath(w):
    def tl(c, W_, H_): rgb(c, "#ff8fa8"); c.paint(); [(rgb(c, ("#ff9fb5", "#ff97ae", "#ffabc0")[(i * 3 + j) % 3]), BU.rr(c, i * W_ / 8 + 3, j * H_ / 8 + 3, W_ / 8 - 6, H_ / 8 - 6, 8), c.fill()) for i in range(8) for j in range(8)]
    st = room("bth", 2.6, 1.3, -4, 3.2, stex("btl", 800, 800, tl), stex("bfl", 512, 512, checks("#fff6ea", "#0f9f8f", "#ffcf33"), .6), ("#0f9f8f", 1.15), "#0f6f6f", (1.3, 1.3))
    st.box((1.3, .05, 1.25), (0, 1.27, 1.85), soft("#ffcf33"), .05); st.box((1.14, .05, 1.09), (0, 1.25, 1.85), flat("#c9f6ff"), .03); st.quad((-.45, 1.22, 1.4), (.25, 0, .5), (.12, 0, -.03), flat("#ffffff")); st.box((.8, .25, .05), (1.75, 1.15, 1.5), soft("#fff6ea"), .01); [st.put(lathe([(.05, 0), (.06, .02), (.055, .18), (.025, .21), (.025, .26)], 16, c=(1.5 + .22 * k, 1.13, 1.53)), soft(c_), True) for k, c_ in enumerate(("#ff6b2a", "#3d4fe0", "#2fb56a"))]
    st.box((.55, .06, .9), (-1.75, 1.22, 1.3), soft("#ff6b2a"), .03); st.finish(rays=10)
    w.sink = handprop("snk", [(clay("snk", [rbox((.72, .50, .20), (0, 0, .78), .09)], .014, 4, .45), cel("#ffffff", "#b9c4ea"), 1.1, False), (lathe([(.16, 0), (.09, .08), (.08, .55), (.13, .70)], 24), cel("#ffffff", "#b9c4ea"), 1.), (tube([(0, .17, .86), (0, .17, 1.05), (0, .06, 1.09), (0, -.02, 1.02)], .022, 10), cel("#ffcf33", "#c9801a"), .8)]); w.sh = [prop("shd", clay("shd", [rbox((.26, .20, .10), (0, 0, 0), .03)], .012, 2, .5), cel("#ffffff", "#b9c4ea"), None, .9, False) for _ in range(6)]; G.reset += w.sh
    w.brush = handprop("tb", [(tube([(0, 0, -.11), (0, 0, .10)], .010, 8), cel("#3d7ff0"), .5), (rbox((.018, .030, .05), (0, -.02, .09), .004), cel("#ffffff"), .5, False)]); w.foam = handprop("fm", [(clay("fm", [ellipsoid((.035, .025, .030), (a, 0, b)) for a, b in ((-.05, 0), (0, -.02), (.05, .005), (.02, .02))], .010, 3, .5), cel("#ffffff", "#cfe0ff"), .5)]); w.wat = [prop("wt", ellipsoid(1., seg=10, rings=7), cel("#6fd8ff", "#2f9fe0"), None, .4) for _ in range(26)]; G.reset += w.wat
@place("lib", "warm", "#ffcf8a")
def lib(w):
    st = room("lib", 4.5, 3., -5, 4.2, soft("#1f7f5c"), stex("lfl", 600, 600, checks("#e8b06a", "#d99a52", "#a8652f")), ("#ffcf33", 3.7), "#0f4f3f"); r = random.Random(5); cols = ("#ff5a3a", "#ffcf33", "#14a8b0", "#ff8a1f", "#f2e6c9", "#e0346a", "#3d6fe0")
    for X_, Y_, c0, c1 in ((-2.9, 2.7, "#14a89a", "#0b5a66"), (-.2, 2.7, "#ffb42e", "#b8432f"), (2.5, 2.7, "#c23a66", "#5c1238")):
        st.box((2.5, .10, 3.3), (X_, Y_ + .18, 1.65), soft(c1), .01); [st.put(tube([(X_ + q * 1.22 + .05 * math.sin(z_ * 5), Y_ - .22, z_) for z_ in np.linspace(0, 3.3, 24)], .075, 10), soft(c0), True) for q in (-1, 1)]; [st.put(ellipsoid((.20, .05, .17), (X_ + (q - 2.5) * .41, Y_ - .22, 3.34)), soft(c0), True) for q in range(6)]; [st.box((.10, .50, 3.3), (X_ + q * 1.22, Y_ + .02, 1.65), soft(c0), .015) for q in (-1, 1)]
        for k in range(6):
            z = .10 + k * .62; st.box((2.4, .48, .06), (X_, Y_, z), soft(c0), .01); x = X_ - 1.12
            while k < 5 and x < X_ + 1.05:
                if r.random() < .08: x += .16; continue
                b, h_ = r.uniform(.05, .10), r.uniform(.34, .50); st.box((b - .008, .30, h_), (x + b / 2, Y_ - .06, z + .03 + h_ / 2), soft(r.choice(cols)), .005); x += b
    st.finish(rays=8); w.bk = [prop("bk", rbox((.07, .28, .38), (0, 0, 0), .01), cel(c_), None, .8, False) for c_ in cols * 2]; w.ob = handprop("obk", [(rbox((.44, .02, .30), (0, 0, 0), .006), cel("#e0346a"), .8, False), (rbox((.40, .02, .27), (0, -.015, 0), .006), cel("#fff6ea"), .4, False)]); G.reset += w.bk
# ------------------------------------------------------------------ 8. cafeteria
@place("caf", "day", "#8fdcff")
def caf(w):
    st = room("caf", 8, 6, -9, 4.8, soft("#ffd45a"), stex("kfl2", 700, 700, checks("#fff4dc", "#ff6a4a", "#d8432f"), .9), ("#ff5a3a", 2.3), "#a8283f", (2.6, 2.4), 8)
    def menu(c, W_, H_): rgb(c, "#1f2a5a"); c.paint(); word(c, "TODAY:", W_ / 2, H_ * .24, H_ * .20, "Lilita One", "#ffcf33"); word(c, "SPAGHETTI", W_ / 2, H_ * .52, H_ * .22, "Lilita One", "#ff6b4a"); word(c, "(sorry)", W_ / 2, H_ * .80, H_ * .18, "Gochi Hand", "#ffffff")
    st.box((3.4, .08, 1.5), (-4.3, 5.94, 3.3), soft("#fff6ea"), .03); st.quad((-5.9, 5.88, 2.65), (3.2, 0, 0), (0, 0, 1.3), stex("menu", 1000, 406, menu)); st.box((4.6, .9, .95), (-4.3, 5.2, .48), soft("#14a89a"), .03); st.box((4.8, 1.1, .08), (-4.3, 5.2, .98), soft("#fff6ea"), .02); [st.put(lathe([(.18, 0), (.26, .16), (.27, .18), (.0, .15)], 20, c=(-5.9 + k * .8, 5.15, 1.02)), soft(("#ff6b4a", "#ffcf33", "#8fdc6a", "#ff9ec2", "#c98a4f")[k]), True) for k in range(5)]
    for x in (-.4, 2.0): st.box((2.0, .06, 1.7), (x + .3, 5.95, 3.0), soft("#fff6ea"), .03); st.quad((x - .58, 5.90, 2.25), (1.76, 0, 0), (0, 0, 1.5), tex("csky", 400, 400, winsky))
    st.box((2.5, .08, 2.9), (6.0, 5.96, 1.45), flat("#aee6ff"), .0); st.box((2.7, .12, .16), (6.0, 5.94, 2.95), soft("#14a89a"), .02); [st.box((.14, .12, 2.9), (6.0 + q * 1.3, 5.94, 1.45), soft("#14a89a"), .02) for q in (-1, 1)]
    w.tabs = [(-5.4, 1.0), (-5.4, 3.2), (5.2, 1.2), (-5.4, -1.6), (5.2, -1.6), (.2, 3.9), (2.9, 3.9)]
    for x, y in w.tabs:
        st.box((2.5, .85, .08), (x, y, .80), soft("#16b3a6"), .035); [st.box((2.5, .30, .06), (x, y + q * .78, .46), soft("#ff9a2a"), .03) for q in (-1, 1)]; [st.box((.08, 1.5, .08), (x + q * .8, y, .40), soft("#20264a"), .01) for q in (-1, 1)]; [st.box((.08, .08, .76), (x + q * .8, y, .40), soft("#20264a"), .01) for q in (-1, 1)]
        for k in range(3): st.box((.42, .30, .03), (x - .8 + k * .8, y + .15 * (-1) ** k, .855), soft(("#ff6b57", "#ffcf33", "#ff6b57")[k]), .01); st.put(lathe([(.05, 0), (.10, .03), (.0, .05)], 14, c=(x - .8 + k * .8, y + .15 * (-1) ** k, .87)), soft("#fff1c9"), True)
    for x in (-5, 0, 5): st.put(tube([(x, 1, 4.8), (x, 1, 4.0)], .015, 6), soft("#20264a"), True); st.put(lathe([(.05, .26), (.12, .22), (.40, .04), (.42, 0), (.38, 0), (.05, .18)], 28, c=(x, 1, 3.72)), soft("#ff5a3a"), True); st.put(ellipsoid(.13, (x, 1, 3.78)), flat("#fff3c4", "bulb", None, 1.6), True)
    st.finish(rays=8); pts = []
    for x, y in w.tabs: pts += [(x - .9 + .6 * k, y + .78 * q, -.30, 0 if q > 0 else 180) for k in range(4) for q in (1, -1)]
    pts = [q for q in pts if not (q[1] < 0 and q[3] == 180)]; G.crowd["c"] = crowd_build("cc", [(x, y, z, yw) for x, y, z, yw in pts], 7)
    w.tray = handprop("try", [(rbox((.46, .32, .025), (0, 0, 0), .010), cel("#ff6b57", "#b8324a"), .9, False), (lathe([(.06, .015), (.13, .04), (.135, .045)], 24), cel("#fff6ea"), .7)]); sp = [tube([(r_ * math.cos(a * 1.0 + k), r_ * math.sin(a + k), .05 + .035 * math.sin(a * 3 + k)) for a in np.linspace(0, 4.6, 26)], .012, 6) for k, r_ in enumerate((.05, .08, .10, .07, .09, .04))]; w.spa = handprop("spa", [(join(sp), cel("#ffe08a", "#d99a3a"), .6), (ellipsoid((.07, .07, .03), (0, 0, .085)), cel("#e0342c"), .6), (ellipsoid(.035, (.02, -.01, .12)), cel("#8a4426"), .6), (ellipsoid(.032, (-.04, .02, .11)), cel("#8a4426"), .6)])
    r = random.Random(8); wp = [cap((.17, -.02, -.10), .070)]; strand = []
    for k in range(46): a = r.uniform(-math.pi, math.pi); fr_ = abs(a + math.pi / 2) < .75; L_ = r.uniform(.16, .26) if fr_ else r.uniform(.45, .72); e0 = r.uniform(.5, .95); P_ = [(math.cos(a) * (.05 + .30 * math.sin(min(1.57, u * 2.1 + .2))), math.sin(a) * (.05 + .30 * math.sin(min(1.57, u * 2.1 + .2))) + .0, .345 - L_ * max(0, u - .18) ** 1.25 + .012 * math.sin(u * 15 + k)) for u in np.linspace(0, 1, 14)]; strand.append(tube(P_, .0145, 6))
    w.wig = handprop("wig", [(clay("wg", [cap((.20, .06, -.08), .068)], .0105, 3, .4), cel("#ffd873", "#d99a3a"), .8), (join(strand), cel("#ffe79a", "#d99a3a"), .6), (ellipsoid((.14, .12, .035), (0, -.02, .365)), cel("#e0342c", "#8f1a30"), .7), (ellipsoid(.055, (.05, -.05, .41)), cel("#8a4426"), .7), (ellipsoid(.050, (-.07, .01, .40)), cel("#8a4426"), .7)])
    w.lace = prop("lc", tube([(.011 * i, 0, .030 * math.sin(i * .95)) for i in range(13)], .0075, 8), cel("#ffffff"), None, .5); w.lac2 = prop("lc2", tube([(-.011 * i, 0, .030 * math.sin(i * .95)) for i in range(13)], .0075, 8), cel("#ffffff"), None, .5); G.reset += [w.lace, w.lac2]; w.phn = phone(vidscreen("REC", 9), "pr")
    w.dr = [prop("dr", rbox((1.16, .06, 2.7), (q * .58, 0, 1.36), .02), cel("#ff8a1f", "#b8501a"), None, 1.2, False) for q in (1, -1)]
    def pre(G_): [at(o, (6.0 + q * 1.16, 5.93, 0), (0, 0, math.pi)) for o, q in zip(w.dr, (1, -1))]
    w.pre = pre
# ------------------------------------------------------------------ 9. parking lot
@place("lot", "out", "#6ac4ff")
def lot(w):
    st = Set("lot"); skydome(st, outdoor_sky("lsky", "#1f8fff", "#c4ecff")); 
    def asp(c, W_, H_): rgb(c, "#5a6a9a"); c.paint(); r = random.Random(3); [(c.set_source_rgba(.2, .2, .4, .10), c.arc(r.uniform(0, W_), r.uniform(0, H_), r.uniform(2, 12), 0, TAU), c.fill()) for _ in range(500)]; rgb(c, "#ffffff"); [(c.rectangle(W_ * k / 8 - 5, H_ * .42, 10, H_ * .26), c.fill()) for k in range(1, 8)]
    st.grid((-16, -14, 0), (32, 0, 0), (0, 26, 0), stex("asp", 1600, 1300, asp), (40, 30)); st.box((32, 12, .12), (0, 18, .0), soft("#5fc24a"), .01); st.box((14, 3, 5), (-1, 9, 2.5), soft("#ffd45a"), .05); st.box((14.4, 3.2, .4), (-1, 9, 5.1), soft("#ff5a3a"), .05); [st.box((1.6, .06, 1.5), (x, 7.47, 3.2), flat("#aee6ff"), .01) for x in (-6, -3.6, 1.6, 4)]; st.box((2.7, .1, 3.0), (-1, 7.47, 1.5), soft("#14a89a"), .02); st.box((2.3, .1, 2.8), (-1, 7.44, 1.4), flat("#3a2a5a"), .0); [tree(st, x, 14 + (x % 3), 1.5) for x in (-13, -9.5, 8.5, 12.5)]
    w.cars = [car_obj(f"ca{i}", c_) for i, c_ in enumerate(("#ff5a3a", "#ffcf33", "#14b0a4", "#ff7ab0"))]; st.finish(rays=8, dist=1.4); w.odr = [prop("odr", rbox((1.12, .06, 2.7), (q * .56, 0, 1.36), .02), cel("#ff8a1f", "#b8501a"), None, 1.2, False) for q in (1, -1)]; w.bubble = None; w.phn = phone(vidscreen("10", 0), "p10")
    def pre(G_): [(at(c_, (x, 3.2, 0), (0, 0, math.pi / 2))) for c_, x in zip(w.cars, (-10, -6.5, 5.9, 9.9))]; [at(o, (-1 + q * -1.15, 7.36, 0), (0, 0, q * -1.9)) for o, q in zip(w.odr, (1, -1))]
    w.pre = pre
# ------------------------------------------------------------------ 10. bedroom at night
@place("bed", "night", "#0d1150")
def bedroom(w):
    def wl(c, W_, H_): rgb(c, "#1b5f8f"); c.paint(); r = random.Random(4); [(c.set_source_rgba(*hexc("#ffcf33"), .55), [(c.move_to if i == 0 else c.line_to)(x + math.cos(-TAU / 4 + i * TAU / 10) * (11, 5)[i % 2], y + math.sin(-TAU / 4 + i * TAU / 10) * (11, 5)[i % 2]) for i in range(10)], c.close_path(), c.fill()) for x, y in [(r.uniform(0, W_), r.uniform(0, H_)) for _ in range(46)]]
    st = room("bdr", 3.4, 2.2, -5, 3.6, stex("bwl", 1000, 1000, wl), stex("bdf", 600, 600, checks("#c9793f", "#b8652f", "#7a3a22")), None, "#0f3a5a"); st.box((1.7, .08, 1.5), (1.7, 2.16, 2.1), soft("#fff6ea"), .03)
    def nsk(c, W_, H_): g = cairo.LinearGradient(0, 0, 0, H_); g.add_color_stop_rgb(0, *hexc("#101a5a")); g.add_color_stop_rgb(1, *hexc("#2f5fb8")); c.set_source(g); c.paint(); r = random.Random(2); [dot(c, r.uniform(0, W_), r.uniform(0, H_), r.uniform(1, 3), "#ffffff") for _ in range(60)]; dot(c, W_ * .68, H_ * .34, W_ * .14, "#fff0b8")
    st.quad((.95, 2.11, 1.42), (1.5, 0, 0), (0, 0, 1.36), tex("nsk", 600, 540, nsk, 1.1)); st.box((.05, .1, 1.36), (1.7, 2.10, 2.1), soft("#fff6ea"), .0); [st.put(tube([(1.7 + q * .95, 2.02, 2.95), (1.7 + q * 1.0, 2.0, 2.1), (1.7 + q * .95, 2.02, 1.2)], [.15, .11, .15], 14), soft("#ff6b2a"), True) for q in (-1, 1)]
    for i, x in enumerate((-2.9, -2.0)): st.quad((x, 2.17, 1.75 + .1 * i), (.7, 0, 0), (0, 0, .88), soft("#ffffff", f"po{i}", _img(f"po{i}", 360, 454, poster(i * 2))))
    st.box((.62, .5, .55), (1.25, 1.4, .28), soft("#a8552f"), .02); st.put(lathe([(.09, 0), (.10, .02), (.03, .05), (.03, .24)], 18, c=(1.35, 1.45, .55)), soft("#14a89a"), True); st.put(lathe([(.17, 0), (.10, .22)], 24, c=(1.35, 1.45, .76)), flat("#ffdf8a", None, None, 1.2), True); st.put(lathe([(1.0, .0), (1.05, .012), (0, .014)], 40, c=(.2, -1.2, 0)), soft("#ff6b2a"), True); st.put((np.array([(.2 + .92 * math.cos(a), -1.2 + .92 * math.sin(a), .019) for a in np.arange(48) * TAU / 48]), [tuple(range(48))]), TH.T("moon", 700, 700, TH.moonrug), uv=[(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in np.arange(48) * TAU / 48]); [st.put(ellipsoid(.13, (-2.6 + .4 * k, 1.2 + .2 * k, .13)), soft(c_), True) for k, c_ in enumerate(("#ff6b2a", "#ffcf33"))]
    st.box((.9, .45, 1.1), (-2.7, 1.9, .55), soft("#14a89a"), .03); st.finish(rays=10)
    w.bed = bed_obj(); w.blk = blanket(); w.phs_ = [phone(vidscreen(v, i), f"v{i}") for i, v in enumerate(("10", "100", "9,999", "412,058", "3,000,000"))]; w.gl = blended(glow_img("gph", "#8fe9ff", .8)); w.pg = quadobj("pg", 1.7, 1.7, w.gl); w.lg = quadobj("lg", 2.4, 2.4, blended(glow_img("glamp", "#ffc44d", .65))); G.pools.append(w.pg)
    def pre(G_): at(w.bed, (-.45, .55, 0)); at(w.lg, (1.35, 1.25, .88)); G.boards += [w.lg]
    w.pre = pre; w.dwin = quadobj("dwn", 1.5, 1.36, tex("csky", 400, 400, winsky)); w.dwin.rotation_euler = (math.pi / 2, 0, 0); G.reset.append(w.dwin)
# ------------------------------------------------------------------ 11. the street by day
def suburb(w, n="sub", seed=1):
    st = Set(n); skydome(st, outdoor_sky("ssky", "#158bff", "#c9f1ff", seed=seed + 4)); gr = soft("#63c94a"); st.grid((-40, 4.2, 0), (80, 0, 0), (0, 60, 0), gr, (30, 20)); st.grid((-40, -16, 0), (80, 0, 0), (0, 11.4, 0), gr, (30, 10))
    def rd(c, W_, H_): rgb(c, "#55639a"); c.paint(); rgb(c, "#ffcf3a"); [(c.rectangle(W_ * (i + .2) / 8, H_ * .48, W_ * .07, H_ * .035), c.fill()) for i in range(8)]
    st.grid((-40, -4.6, .0), (80, 0, 0), (0, 7.0, 0), stex("rd", 1600, 400, rd), (60, 8), (4, 1)); [st.box((80, 1.7, .14), (0, y, .05), soft("#f0dcc4"), .02) for y in (3.3, -5.4)]
    C_ = (("#ff8a5a", "#3d4fe0"), ("#ffd45a", "#e0342c"), ("#ff8fb0", "#14808f"), ("#6fd0e8", "#e8622a"), ("#fff1d6", "#2f8f5a"), ("#ffb03a", "#8a2f5a"), ("#8fd86a", "#b8452f")); [house(st, -24 + i * 8 + (1 if i % 2 else 0), 11 + (i % 3), *C_[(i + seed) % 7], door=("#ff8a1f", "#14a89a", "#ffcf33")[i % 3]) for i in range(7)]
    [tree(st, x, y, k, c_) for x, y, k, c_ in ((-19.5, 6.6, 1.2, "#2fa85a"), (-12.6, 7.0, 1.3, "#4fb84a"), (-3.6, 7.2, 1.1, "#2fa85a"), (12.7, 7.2, 1.3, "#4fb84a"), (20, 6.8, 1.2, "#2fa85a"), (-15, 19, 2.0, "#2f9f6a"), (5, 20, 2.1, "#2f9f6a"), (17, 21, 2.2, "#4fb84a"))]; [st.put(ellipsoid((.5, .4, .38), (x, 5.2, .25)), soft("#3fae4a"), True) for x in (-22, -16, -9.5, -1.5, 6.4, 9.6, 15.5)]
    for x in np.arange(-20, 21, .55):
        if 1.0 < x < 3.6: continue
        st.box((.14, .05, .62), (x, 4.6, .38), soft("#ffffff"), .02)
    st.box((18.8, .04, .08), (-9.6, 4.63, .48), soft("#ffffff"), .0); st.box((16, .04, .08), (12, 4.63, .48), soft("#ffffff"), .0); st.put(tube([(9, 2.9, 0), (9, 2.9, 3.6), (9, 2.3, 4.0), (9, 1.6, 4.0)], .06, 8), soft("#2f3f7a"), True); st.put(lathe([(.12, .0), (.13, .35), (.17, .40), (.10, .52)], 16, c=(-5.5, 2.9, .1)), soft("#e0342c"), True); [st.put(ellipsoid((3 + k, 3, 2.2 + .4 * k), (-34 + 15 * k, 44, .5)), soft(("#7fd25a", "#6ac24f")[k % 2]), True) for k in range(6)]; st.finish(rays=8, dist=1.3); return st
@place("street", "out", "#6ac4ff")
def street(w):
    suburb(w); w.tr = empty("trk"); E_ = w.tr; G.reset.append(E_); prop("i1", clay("i1", [rbox((3.3, 1.75, 1.7), (.35, 0, 1.35), .16)], .035, 4, .5), cel("#ff8fb8", "#c9507f"), E_, 1.8); prop("i2", clay("i2", [rbox((1.3, 1.7, 1.05), (-1.75, 0, .98), .18), rbox((.95, 1.6, .9), (-1.5, 0, 1.75), .2)], .035, 4, .5), cel("#fff6ea", "#d8b8c9"), E_, 1.8); prop("i3", rbox((3.34, 1.79, .16), (.35, 0, .78), .04), cel("#37d6c0"), E_, 1.); prop("i4", rbox((.05, 1.3, .55), (-2.0, 0, 1.78), .05), flat("#c9f3ff"), E_, 1.)
    for q in (-1, 1):
        prop("iw", rbox((.62, .04, .5), (-1.5, q * .80, 1.80), .05), flat("#c9f3ff"), E_, 1.); prop("io", rbox((1.5, .05, .75), (.5, q * .88, 1.62), .05), cel("#5a2f5a"), E_, 1.); prop("is", rbox((1.7, .32, .06), (.5, q * 1.0, 1.22), .02), cel("#fff6ea"), E_, .9)
        for k in range(6): prop("aw", rbox((.27, .46, .04), (-.18 + .27 * k, q * 1.06, 2.10), .01), cel(("#ff4f5a", "#ffffff")[k % 2]), E_, .7)
        for x in (-1.6, 1.3): V, F_ = lathe([(.06, -.12), (.32, -.12), (.35, -.06), (.35, .06), (.32, .12), (.06, .12)], 28); prop("wh", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .80, .36), F_), cel("#20264a"), E_, 1.2); V, F_ = lathe([(.0, -.14), (.18, -.14), (.18, .14), (.0, .14)], 20); prop("wc", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .80, .36), F_), cel("#ffcf33"), E_, .5)
        prop("hl", ellipsoid((.05, .14, .12), (-2.40, q * .55, 1.02)), flat("#fff3b0"), E_, .9)
    prop("c1", lathe([(.03, 2.2), (.26, 2.95), (.28, 2.98)], 20, c=(.6, 0, 0)), cel("#e8a04a", "#a8622a"), E_, 1.2); prop("c2", clay("c2", [ellipsoid(.33, (.6, 0, 3.15)), ellipsoid(.25, (.62, 0, 3.48)), ellipsoid(.14, (.66, 0, 3.72))], .02, 4, .5), cel("#fff1d6", "#e0b0a0"), E_, 1.2); prop("c3", ellipsoid(.09, (.68, 0, 3.90)), cel("#e0342c"), E_, 1.); prop("bp", rbox((.14, 1.7, .22), (-2.44, 0, .55), .05), cel("#ffcf33"), E_, 1.2)
    w.tree = empty("tre"); G.reset.append(w.tree); E_ = w.tree; gt = lambda q: cel(mix("#2fb05a", "#c9f05a", q), mix("#137a5a", "#3f9f4a", q)); prop("t1", clay("t1", [tube([(0, 0, -.1), (.04, 0, 1.1), (0, 0, 2.2)], [.24, .17, .13], 14), tube([(0, 0, 1.5), (.45, -.1, 2.0), (.85, -.15, 2.15)], [.10, .08, .05], 10)], .022, 4, .5), cel("#a05a2f", "#5f2f2a"), E_, 1.4); [prop(f"tl{i}", ellipsoid((r_, r_, r_ * .92), (a, b, z), 28, 18), gt(.10 * i), E_, 1.5) for i, (a, b, z, r_) in enumerate(((0, .1, 3.1, 1.0), (-.75, 0, 2.7, .68), (.78, .1, 2.8, .66), (.15, -.25, 3.75, .62)))]
    w.roots = empty("rts"); G.reset.append(w.roots); prop("rt", clay("rts", [ellipsoid((.55, .5, .30), (0, 0, -.28))] + [tube([(.2 * math.cos(a), .2 * math.sin(a), -.3), (.55 * math.cos(a), .5 * math.sin(a), -.55), (.75 * math.cos(a + .2), .7 * math.sin(a + .2), -.95)], [.10, .06, .015], 8) for a in np.arange(7) * TAU / 7], .026, 4, .5), cel("#7a4326", "#4a2424"), w.roots, 1.3)
    w.hole = prop("hol", lathe([(0, .010), (.62, .012), (.66, .03), (.80, .012)], 30), cel("#4a2a24"), None, .8); G.reset.append(w.hole); C_ = cel("#ff9a2f", "#c95a1f"); w.cat = empty("cat"); G.reset.append(w.cat); prop("k1", clay("kt1", [ellipsoid((.10, .15, .11), (0, .06, .12)), ellipsoid((.125, .115, .105), (0, -.10, .28)), tube([(0, .18, .12), (.03, .28, .20), (.02, .29, .34)], [.030, .028, .020], 10)] + [tube([(q * .06, -.10, .34), (q * .085, -.10, .43)], [.045, .006], 8) for q in (-1, 1)] + [ellipsoid((.03, .04, .05), (q * .06, y, .03)) for q in (-1, 1) for y in (-.03, .14)], .010, 3, .5), C_, w.cat, .9)
    for q in (-1, 1): prop("ke", ellipsoid((.030, .012, .036), (q * .050, -.205, .295)), flat("#ffffff"), w.cat, .5); prop("kp", ellipsoid((.010, .010, .026), (q * .050, -.216, .295)), flat(INKC), w.cat, 0)
    prop("kn", ellipsoid((.012, .010, .008), (0, -.215, .258)), flat("#ff6f91"), w.cat, .3); w.busx = bus_day(w)
def bus_day(w):
    B = empty("bus2"); BU.build_bus(P(), B); G.reset.append(B); return B
@place("town2", "sunset", "#ffb070")
def town2(w):
    """the next town: desert diner at the edge of nowhere"""
    st = Set("t2"); skydome(st, outdoor_sky("dsky", "#1f9fd8", "#ffd9a0", "#fff1d6", 9)); st.grid((-50, -16, 0), (100, 0, 0), (0, 80, 0), soft("#f2a65a"), (30, 20)); st.box((100, 4.2, .05), (0, -1.5, .0), soft("#6a5a8a"), .0); [st.box((1.6, .14, .02), (x, -1.5, .035), soft("#ffcf33"), 0) for x in np.arange(-40, 40, 3.2)]
    for x, y, h_, r_ in ((-22, 40, 13, 7), (-10, 48, 18, 6), (14, 44, 15, 9), (30, 50, 20, 8)): st.put(lathe([(r_ * 1.5, -1), (r_ * 1.05, h_ * .35), (r_, h_ * .9), (r_ * .8, h_), (0, h_)], 14, c=(x, y, 0)), soft("#e0693f"), True); st.put(lathe([(r_ * 1.04, h_ * .55), (r_ * 1.03, h_ * .68)], 14, c=(x, y, 0)), soft("#ffb06a"), True)
    for x, y, k in ((-7.5, 7, 1.2), (6.8, 9, 1.5), (-13, 12, 1.6), (12, 6, 1.1), (3.0, 16, 1.4)): st.put(tube([(x, y, 0), (x, y, 2.4 * k)], [.26 * k, .24 * k], 14), soft("#2fa86a"), True); st.put(ellipsoid(.24 * k, (x, y, 2.4 * k)), soft("#2fa86a"), True); [st.put(tube([(x, y, zz * k), (x + q * .6 * k, y, zz * k), (x + q * .62 * k, y, (zz + .7) * k)], .13 * k, 10), soft("#2fa86a"), True) for q, zz in ((-1, 1.0), (1, 1.35))]
    def sg(c, W_, H_): rgb(c, "#14808f"); c.paint(); word(c, "WELCOME TO", W_ / 2, H_ * .26, H_ * .17, "Lilita One", "#fff6ea"); word(c, "NEXT TOWN", W_ / 2, H_ * .58, H_ * .30, "Lilita One", "#ffcf33", H_ * .03); word(c, "(you missed)", W_ / 2, H_ * .86, H_ * .18, "Gochi Hand", "#fff6ea"); ink(c, H_ * .05); c.rectangle(0, 0, W_, H_); c.stroke()
    st.quad((1.3, 2.6, 1.3), (3.0, 0, 0), (0, 0, 1.5), stex("nts", 900, 450, sg)); [st.box((.12, .10, 1.5), (x, 2.68, .7), soft("#8a4426"), .01) for x in (1.7, 3.9)]; st.box((1.8, .5, .08), (-3.4, .95, .46), soft("#14a89a"), .02); [st.box((.08, .45, .44), (-3.4 + q * .7, .95, .22), soft("#20264a"), .01) for q in (-1, 1)]; st.put(tube([(-4.7, .9, 0), (-4.7, .9, 2.4)], .04, 8), soft("#20264a"), True); st.box((.6, .04, .6), (-4.7, .87, 2.2), soft("#ffcf33"), .05); st.box((.34, .04, .2), (-4.7, .84, 2.2), soft("#20264a"), .02); st.finish(rays=8, dist=1.3); w.bus = bus_day(w); w.cw = prop("tw", join([tube([(math.cos(a) * .3 * math.cos(b), math.sin(a) * .3 * math.cos(b) * math.cos(k) - .3 * math.sin(b) * math.sin(k), .3 * math.sin(a) * math.sin(k) + .3 * math.sin(b) * math.cos(k)) for a, b in zip(np.linspace(0, 9, 40), .9 * np.sin(np.linspace(0, 7, 40) + k))], .014, 5) for k in range(5)]), cel("#a8622f"), None, .5); G.reset.append(w.cw)
# ------------------------------------------------------------------ 12. the plaza: stage, crowd, stone horse, screens
def still_tex(n, path, k=1.05):
    def f(c, W_, H_):
        q = cairo.ImageSurface.create_from_png(path); c.scale(W_ / q.get_width(), H_ / q.get_height()); c.set_source_surface(q, 0, 0); c.paint()
    return tex(n, 800, 450, f, k)
TVI = os.path.join(ROOT, "assets3d/ep03")
@place("plaza", "sunset", "#ff9a6a")
def plaza(w):
    st = Set("plz"); skydome(st, outdoor_sky("psky", "#e0407a", "#ffc860", "#ffe0b0", 6, "#fff0b0"), 120); st.grid((-40, -40, 0), (80, 0, 0), (0, 80, 0), stex("pfl", 900, 900, checks("#ffd9a8", "#f2a56a", "#c96a4a")), (30, 30), (9, 9)); r = random.Random(3)
    def bw(i, a, b):
        def f(c, W_, H_): rgb(c, a); c.paint(); q = random.Random(i); [(rgb(c, q.choice((b, "#ffe9a8", hx(mix(a, "#4a1038", .35))))), c.rectangle(W_ * (x + .2) / 5, H_ * (y + .2) / 9, W_ / 5 * .6, H_ / 9 * .55), c.fill()) for x in range(5) for y in range(9)]
        return stex(f"bw{i}", 300, 560, f)
    for i in range(11): x = -36 + i * 7.2; h_ = r.uniform(9, 19); y = 24 + 3 * (i % 2); m = bw(i % 5, *(("#e8583f", "#ffcf6a"), ("#14808f", "#ffdf8a"), ("#b8324f", "#ffb06a"), ("#f29a3a", "#fff1c9"), ("#2f5f9f", "#ffd27a"))[i % 5]); st.box((6.0, 5.6, h_), (x, y + 2.9, h_ / 2), soft("#8a3a5a"), .0); st.quad((x - 3.05, y, 0), (6.1, 0, 0), (0, 0, h_), m); st.box((6.5, 6.2, .5), (x, y + 2.9, h_ + .2), soft("#ffcf33"), .02)
    for i in range(11): x = -36 + i * 7.2; h_ = r.uniform(8, 17); y = -24 - 3 * (i % 2); m = bw((i + 2) % 5, *(("#b8324f", "#ffb06a"), ("#f29a3a", "#fff1c9"), ("#2f5f9f", "#ffd27a"), ("#e8583f", "#ffcf6a"), ("#14808f", "#ffdf8a"))[i % 5]); st.box((6.0, 5.6, h_), (x, y - 2.9, h_ / 2), soft("#8a3a5a"), .0); st.quad((x + 3.05, y, 0), (-6.1, 0, 0), (0, 0, h_), m); st.box((6.5, 6.2, .5), (x, y - 2.9, h_ + .2), soft("#ffcf33"), .02)
    st.box((11, 5, 1.1), (0, 7.5, .55), soft("#c4283f"), .03); st.box((11.3, 5.2, .14), (0, 7.5, 1.14), soft("#ffcf33"), .03); [st.put(ellipsoid((.42, .12, .30), (-5.0 + k * 1.0, 4.92, .78)), soft(("#fff6ea", "#14a8b0")[k % 2]), True) for k in range(11)]
    for q in (-1, 1): st.box((.3, .3, 6), (q * 5.9, 9.4, 3.0), soft("#14808f"), .03)
    st.box((12.4, .3, .9), (0, 9.4, 6.2), soft("#14808f"), .05)
    def bn(c, W_, H_): rgb(c, "#ffcf33"); c.paint(); word(c, "THANK YOU, HERO!", W_ / 2, H_ * .74, H_ * .66, "Lilita One", "#c4283f", H_ * .06)
    st.quad((-5.6, 9.22, 5.82), (11.2, 0, 0), (0, 0, .76), stex("bn", 1500, 102, bn)); [st.put((np.array([(x - .22, 4.6 - 0, z), (x + .22, 4.6, z), (x, 4.6, z - .42)]), [(0, 1, 2)]), soft(("#14a8b0", "#fff6ea", "#ff5a3a")[k % 3])) for k, (x, z) in enumerate([(-9 + .6 * k, 7.6 - 1.1 * math.sin(math.pi * k / 30)) for k in range(31)])]; st.finish(rays=8, dist=1.3)
    st2 = cel("#b9b3c9", "#6f6796"); w.horse = empty("hrs"); G.reset.append(w.horse); leg = lambda x, y, yk, f: tube([(x, y, 1.45), (x, yk, .95), (x, f[0], f[1])], [.19, .11, .10], 12)
    prop("h1", clay("h1", [ellipsoid((.40, .85, .42), (0, 0, 1.75)), ellipsoid((.36, .38, .42), (0, -.62, 1.85)), ellipsoid((.38, .40, .42), (0, .60, 1.78)), tube([(0, -.72, 2.0), (0, -1.05, 2.55), (0, -1.12, 2.95)], [.32, .23, .19], 16), ellipsoid((.17, .24, .20), (0, -1.22, 3.05)), tube([(0, -1.25, 3.05), (0, -1.72, 2.78)], [.17, .115], 14), leg(-.22, -.60, -1.15, (-.95, .55)), leg(.22, -.62, -.66, (-.62, .12)), leg(-.22, .62, .74, (.66, .12)), leg(.22, .62, .74, (.66, .12)), tube([(0, .95, 2.0), (0, 1.35, 1.9), (0, 1.5, 1.2)], [.10, .15, .04], 12)] + [tube([(q * .09, -1.12, 3.2), (q * .11, -1.10, 3.42)], [.06, .01], 8) for q in (-1, 1)] + [ellipsoid((.07, .15, .13), (0, -.72 - .055 * k, 2.35 + .15 * k)) for k in range(6)], .030, 4, .5), st2, w.horse, 1.8)
    prop("h2", rbox((1.5, 2.7, .42), (0, 0, -.09), .05), cel("#9a92b4", "#5f5788"), w.horse, 1.5, False); [prop("he", ellipsoid((.02, .045, .035), (q * .155, -1.38, 3.06)), flat("#4a4470"), w.horse, 0) for q in (-1, 1)]; [prop("hc", tube([(x, -1.36, z) for x, z in P_], .012, 6), flat("#5f5788"), w.horse, 0) for P_ in ([(-.5, .05), (-.3, -.05), (-.1, .03)], [(.2, .02), (.45, -.1)])]
    w.mic = handprop("mc", [(tube([(0, 0, -.13), (0, 0, .03)], [.017, .024], 14), cel("#20264a"), .7), (ellipsoid((.040, .040, .046), (0, 0, .070)), cel("#dfe5f2", "#8f9ac4"), .8)]); pts = [(x * .72 + .3 * math.sin(y * 5), 3.2 - y * .95, 0, 180 + 9 * math.sin(x + y)) for y in range(13) for x in range(-9 - y // 3, 10 + y // 3)]; G.crowd["p"] = crowd_build("pc", [q for q in pts], 11, 6); pf = [(x * .78 + .2 * math.sin(y * 5), 1.0 + y * .9, 0, 6 * math.sin(x + y)) for y in range(5) for x in range(-5, 6)]; G.crowd["f"] = crowd_build("pf", [(x, y - 14, z, a) for x, y, z, a in pf], 13, 5)
    r = random.Random(5); w.conf = [(r.uniform(-7, 7), r.uniform(-9, 9), r.uniform(0, 9), r.uniform(0, 6)) for _ in range(440)]; w.co = [prop("cf", (np.zeros((110 * 4, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(110)]), flat(c_), None, 0) for c_ in ("#ffcf33", "#ff4f5a", "#2fd0c8", "#ffffff")]; [setattr(o, "visible_shadow", False) for o in w.co]
    w.screens = []
    for i, (x, y, z, W_, yw) in enumerate(((-9.5, 21.5, 9, 6.8, 0), (0, 21.3, 11.5, 8.4, 0), (9.8, 21.5, 9, 6.8, 0))): e = empty(f"sc{i}"); prop("sb", rbox((W_ + .5, .3, W_ * .5625 + .5), (0, .2, 0), .08), cel("#20264a"), e, 2.); o = quadobj(f"ss{i}", W_, W_ * .5625, still_tex("tv_cape", TVI + "/tv_cape.png"), 0, e); o.rotation_euler = (math.pi / 2, 0, 0); e.location = (x, y, z); w.screens.append(o)
    w.sw = handprop("sdw", [(clay("s1", [ellipsoid((.20, .16, .07), (0, 0, .17))], .01, 3, .4), cel("#e8a04a", "#a8622a"), 1.), (rbox((.40, .33, .03), (0, 0, .135), .01), cel("#7ed04a", "#3f8f3a"), .7, False), (rbox((.36, .30, .035), (0, 0, .105), .01), cel("#e0342c", "#8f1a30"), .7, False), (rbox((.39, .32, .02), (.01, 0, .080), .008), cel("#ffcf33", "#d98a1c"), .7, False), (clay("s2", [rbox((.38, .30, .06), (0, 0, .04), .025)], .01, 3, .4), cel("#e8a04a", "#a8622a"), 1.), (tube([(0, 0, .2), (0, 0, .40)], .006, 6), cel("#a8622a"), .3)]); fl = quadobj("sfl", .15, .10, tex("hsf", 300, 200, lambda c, W_, H_: (rgb(c, "#c4283f"), c.paint(), word(c, "HERO", W_ / 2, H_ * .68, H_ * .5, "Lilita One", "#ffcf33"))), 0, w.sw); fl.location = (.078, 0, .36); fl.rotation_euler = (math.pi / 2, 0, 0)
    w.plate = handprop("plt", [(lathe([(.14, 0), (.27, .03), (.28, .036), (0, .02)], 30), cel("#fff6ea"), .9)])
    nr = lambda x, y, z: smooth(((G.eye - Vector((x, y, z))).length - 2.0) / .8)
    w.late = lambda: [(o.data.vertices.foreach_set("co", np.array([(x + .25 * math.sin(G.T * 1.7 + a) + q * dx * math.cos(G.T * 4 + a), y + q * dy * math.sin(G.T * 3 + a), (z - G.T * 1.1) % 9 + q * dx * math.sin(G.T * 4 + a)) for x, y, z, a in w.conf[k::4] for q in (nr(x, y, (z - G.T * 1.1) % 9),) for dx, dy in ((-.075, -.055), (.075, -.055), (.075, .055), (-.075, .055))], np.float32).ravel()), o.data.update(), setattr(o, "location", (0, 0, 0) if G.confetti else (0, -400, 0))) for k, o in enumerate(w.co)]
    def pre(G_): at(w.horse, (1.9, 7.2, 1.50), (0, 0, -.55))
    w.pre = pre
# ------------------------------------------------------------------ 13. living room with a TV (viewers), uncle's couch
@place("living", "warm", "#ffb070")
def living(w):
    def wl(c, W_, H_): rgb(c, "#f2784a"); c.paint(); [(c.set_source_rgba(*hexc("#ffb04a"), .8), c.arc(W_ * (i + .5 * (j % 2) + .25) / 6, H_ * (j + .5) / 6, 26, 0, TAU), c.fill(), rgb(c, "#f2784a"), c.arc(W_ * (i + .5 * (j % 2) + .25) / 6, H_ * (j + .5) / 6, 13, 0, TAU), c.fill()) for i in range(6) for j in range(6)]
    st = room("liv", 4, 2.6, -5, 3.6, stex("lwl", 900, 900, wl), stex("lvf", 600, 600, checks("#a8552f", "#97482a", "#6f2f24")), None, "#7a2a3a"); st.put(lathe([(1.7, 0), (1.75, .012), (0, .014)], 40, c=(0, -.2, 0)), soft("#14a89a"), True); st.put(lathe([(1.1, .016), (0, .018)], 40, c=(0, -.2, 0)), soft("#ffcf33"), True)
    st.box((2.9, .95, .42), (0, 1.35, .30), soft("#138f8a"), .10); st.box((2.9, .34, 1.05), (0, 1.80, .60), soft("#17a89e"), .12); [st.box((.36, 1.0, .72), (q * 1.55, 1.35, .40), soft("#17a89e"), .12) for q in (-1, 1)]; [st.box((.44, .16, .40), (q * .95, 1.45, .72), soft(c_), .07, .15 * q) for q, c_ in ((-1, "#ffcf33"), (1, "#ff5a3a"))]
    for i, (x, z, W_, c_) in enumerate(((-1.6, 2.1, .7, "#ffcf33"), (-.6, 2.35, .5, "#14a89a"), (.35, 2.1, .8, "#ffcf33"), (1.5, 2.3, .6, "#14a89a"))): st.box((W_ + .12, .05, W_ * .9 + .12), (x, 2.56, z), soft(c_), .02); st.box((W_, .04, W_ * .9), (x, 2.54, z), soft(("#3d6fe0", "#ff8fb0", "#8fd86a", "#ffe0a0")[i]), .0); st.put(ellipsoid((W_ * .22, .02, W_ * .24), (x, 2.51, z)), soft("#fff1d6"), True)
    st.put(lathe([(.20, 0), (.20, .03), (.03, .05), (.03, 1.5)], 20, c=(-2.7, 1.8, 0)), soft("#ffcf33"), True); st.put(lathe([(.34, 0), (.20, .40)], 24, c=(-2.7, 1.8, 1.45)), flat("#ffe7a0", None, None, 1.2), True); st.put(lathe([(.16, 0), (.22, .36), (.24, .40), (.18, .40)], 24, c=(2.9, 1.9, 0)), soft("#ffcf33"), True); [st.put(tube([(2.9, 1.9, .4), (2.9 + math.cos(a) * .15, 1.9 + math.sin(a) * .15, .95), (2.9 + math.cos(a) * .45, 1.9 + math.sin(a) * .4, 1.3)], [.03, .07, .008], 8), soft("#2fa85a"), True) for a in np.arange(8) * TAU / 8]; st.finish(rays=10)
    w.tv = empty("tvs"); prop("tb", rbox((2.3, .16, 1.36), (0, 0, 0), .05), cel("#20264a"), w.tv, 1.4); prop("tl", rbox((1.0, .3, .06), (0, 0, -.74), .02), cel("#20264a"), w.tv, 1.); w.ts = quadobj("tsc", 2.14, 1.2, still_tex("tv_ban", TVI + "/tv_ban.png"), 0, w.tv); w.ts.location = (0, -.085, 0); w.ts.rotation_euler = (math.pi / 2, 0, 0); G.reset.append(w.tv); w.pcb = handprop("pcb", [(lathe([(.10, 0), (.14, .20), (.13, .20)], 20), cel("#ff4f5a"), .9), (join([ellipsoid(.04, (.08 * math.cos(a), .08 * math.sin(a), .20 + .02 * math.sin(a * 3)), 8, 6) for a in np.arange(9) * .7]), cel("#fff1c2", "#e0b060"), .6)]); w.phn = phone(tex("chat", 300, 600, chatscr, 1.1))
