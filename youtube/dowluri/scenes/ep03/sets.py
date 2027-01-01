"""sunny school hallway and the kitchen"""
from cast import *
from cel import _img
import cairo
def ink(c, lw): c.set_source_rgb(*hexc(INKC)); c.set_line_width(lw); c.set_line_join(1); c.set_line_cap(1)
def rgb(c, h): c.set_source_rgb(*hexc(h))
def dot(c, x, y, r, h, lw=0, ry=None):
    c.save(); c.translate(x, y); c.scale(1, (ry or r) / r); c.arc(0, 0, r, 0, TAU); c.restore(); rgb(c, h)
    if lw: c.fill_preserve(); ink(c, lw); c.stroke()
    else: c.fill()
def word(c, s, x, y, size, font, col, lw=0):
    c.select_font_face(font); c.set_font_size(size); e = c.text_extents(s); c.move_to(x - e.width / 2 - e.x_bearing, y); c.text_path(s)
    if lw: ink(c, lw); c.stroke_preserve()
    rgb(c, col); c.fill()
def goose(c, x, y, k, flip=1):
    c.save(); c.translate(x, y); c.scale(k * flip, k); ink(c, 9)
    c.move_to(-95, 30); c.curve_to(-70, 95, 75, 100, 95, 20); c.curve_to(80, -5, 50, -5, 30, 5); c.curve_to(-5, 20, 10, -60, -5, -110); c.curve_to(-15, -150, -75, -150, -75, -105); c.curve_to(-70, -70, -45, -60, -50, -20); c.curve_to(-60, 0, -95, 0, -95, 30); c.close_path(); rgb(c, "#ffffff"); c.fill_preserve(); ink(c, 9); c.stroke()
    c.move_to(-74, -118); c.line_to(-125, -98); c.line_to(-70, -88); c.close_path(); rgb(c, "#ff8a1a"); c.fill_preserve(); ink(c, 8); c.stroke(); dot(c, -48, -112, 8, INKC); c.move_to(-66, -132); c.line_to(-34, -122); ink(c, 9); c.stroke(); c.restore()
def poster(i):
    def f(c, w, h):
        bg = ("#ffd34d", "#ff6b4a", "#4fb3ff", "#fff1d8", "#8fdc6a", "#ff9ec2")[i % 6]; rgb(c, bg); c.paint(); c.save()
        if i % 6 in (0, 2):
            c.translate(w / 2, h * .5)
            for k in range(12): c.move_to(0, 0); c.arc(0, 0, h, k * TAU / 12, (k + .5) * TAU / 12); c.close_path(); c.set_source_rgba(1, 1, 1, .28); c.fill()
        c.restore()
        if i % 6 == 0: goose(c, w * .52, h * .52, w / 290); word(c, "GO GEESE!", w / 2, h * .92, w * .17, "Lilita One", "#ffffff", w * .03)
        elif i % 6 == 1: [dot(c, w * x, h * .5, w * .15, "#ffe2a8", w * .018) for x in (.3, .7)]; word(c, "BAKE SALE", w / 2, h * .22, w * .16, "Lilita One", "#ffffff", w * .03); word(c, "again", w / 2, h * .85, w * .16, "Gochi Hand", INKC)
        elif i % 6 == 2: word(c, "CHESS", w / 2, h * .25, w * .22, "Lilita One", "#ffffff", w * .03); word(c, "♞", w / 2, h * .72, w * .6, "DejaVu Sans", INKC); word(c, "no running", w / 2, h * .92, w * .13, "Gochi Hand", INKC)
        elif i % 6 == 3: word(c, "LOST:", w / 2, h * .22, w * .2, "Lilita One", "#e0342c"); dot(c, w * .5, h * .5, w * .2, "#9a6a3c", w * .018, h * .12); word(c, "one potato", w / 2, h * .82, w * .15, "Gochi Hand", INKC)
        elif i % 6 == 4: word(c, "BAND", w / 2, h * .25, w * .24, "Lilita One", "#ffffff", w * .03); word(c, "♫", w / 2, h * .74, w * .6, "DejaVu Sans", "#e0342c"); word(c, "(loud)", w / 2, h * .92, w * .14, "Gochi Hand", INKC)
        else: word(c, "BE", w / 2, h * .32, w * .26, "Lilita One", "#ffffff", w * .03); word(c, "NICE", w / 2, h * .58, w * .3, "Lilita One", "#ffffff", w * .03); word(c, "(please)", w / 2, h * .82, w * .16, "Gochi Hand", INKC)
        ink(c, w * .02); c.rectangle(0, 0, w, h); c.stroke()
    return f
def floor_tex(a, b, line):
    def f(c, w, h):
        n = 4; r = random.Random(3)
        for i in range(n):
            for j in range(n): k = .97 + .05 * r.random(); rgb(c, a if (i + j) % 2 else b); c.rectangle(i * w / n, j * h / n, w / n + 1, h / n + 1); c.fill(); c.set_source_rgba(1, 1, 1, .10 * r.random()); c.rectangle(i * w / n, j * h / n, w / n + 1, h / n + 1); c.fill()
        rgb(c, line); c.set_line_width(w * .006)
        for i in range(n + 1): c.move_to(i * w / n, 0); c.line_to(i * w / n, h); c.move_to(0, i * h / n); c.line_to(w, i * h / n); c.stroke()
    return f
import os
NOCLOUD = bool(os.environ.get("NOCLOUD"))
def sky(c, w, h):
    g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc("#1f9dff")); g.add_color_stop_rgb(1, *hexc("#b5e8ff")); c.set_source(g); c.paint(); r = random.Random(2)
    for _ in range(5):
        x, y = r.uniform(0, w), r.uniform(h * .15, h * .6)
        if NOCLOUD: break      # a cloud right behind his ear reads as a stray dot
        for k in range(6): dot(c, x + (k - 2.5) * w * .03, y - abs(math.sin(k * 1.3)) * h * .05, h * .05 + h * .02 * math.sin(k * 2), "#ffffff")
    for k in range(9): dot(c, w * (k + .3) / 8.5, h * 1.02, h * .20, ("#4fce3f", "#37b53a")[k % 2])
HX, YA, YB, CEIL = 2.35, -7.5, 15.5, 3.35
LW = .46
class P: pass
def props_ink(k):
    for o in PROPS: o.modifiers["ink"].thickness = -k * o["ink"]
PROPS = []
def prop(n, VF, m, parent=None, k=1., smooth_=True):
    me = VF if hasattr(VF, "polygons") else to_mesh(n, VF, smooth_); o = add(n, me, m, parent, .008 * k) if k else add(n, me, m, parent)
    if k: o["ink"] = k; PROPS.append(o)
    return o
def empty(n): e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); return e
LOCK, LOCK2, FRAME = "#3f92ff", "#2f7ff0", "#1a5cc8"
def locker(st, side, y, skip=False, n=0):
    x = side * HX; d = -side; m = soft(LOCK if n % 2 else LOCK2)
    if not skip:
        st.box((.05, LW - .030, 1.80), (x + d * .345, y, 1.05), m, .014)
        for z in (1.72, 1.66, 1.60): st.box((.012, .20, .020), (x + d * .372, y, z), soft(FRAME), .004)
        st.box((.022, .030, .15), (x + d * .380, y + LW * .32, 1.06), soft("#f3f0e4"), .006); st.box((.008, .11, .06), (x + d * .372, y, 1.80), soft("#fff3d2"), .002)
MYL = (-1, 2.0)        # your locker: left wall, y
def clockface(c, w, h):
    dot(c, w / 2, h / 2, w * .46, "#fffaf0", w * .05)
    for i in range(12): a = i * TAU / 12; ink(c, w * (.035 if i % 3 else .06)); c.move_to(w / 2 + math.cos(a) * w * .34, h / 2 + math.sin(a) * w * .34); c.line_to(w / 2 + math.cos(a) * w * .39, h / 2 + math.sin(a) * w * .39); c.stroke()
    ink(c, w * .05); c.move_to(w / 2, h / 2); c.line_to(w * .34, h * .40); c.stroke(); c.move_to(w / 2, h / 2); c.line_to(w * .56, h * .20); c.stroke(); dot(c, w / 2, h / 2, w * .04, "#e0342c")
def banner(c, w, h): rgb(c, "#e0342c"); c.paint(); rgb(c, "#ffd34d"); c.rectangle(0, 0, w, h * .09); c.rectangle(0, h * .91, w, h * .09); c.fill(); word(c, "HOME OF THE ANGRY GEESE", w * .5, h * .68, h * .46, "Lilita One", "#fff8ea", h * .07)
def sticker(i):
    def f(c, w, h):
        k = i % 6
        if k == 0: [dot(c, w / 2 + math.cos(a) * w * .24, h / 2 + math.sin(a) * w * .24, w * .17, "#ff6f91", w * .03) for a in np.arange(5) * TAU / 5]; dot(c, w / 2, h / 2, w * .14, "#ffd34d", w * .03)
        elif k == 1: dot(c, w / 2, h / 2, w * .42, "#ffd34d", w * .04); dot(c, w * .36, h * .42, w * .05, INKC); dot(c, w * .64, h * .42, w * .05, INKC); ink(c, w * .05); c.arc(w / 2, h * .52, w * .22, .2, 2.94); c.stroke()
        elif k == 2:
            for j in range(10): a = -TAU / 4 + j * TAU / 10; r = w * (.44 if j % 2 == 0 else .20); (c.move_to if j == 0 else c.line_to)(w / 2 + math.cos(a) * r, h / 2 + math.sin(a) * r)
            c.close_path(); rgb(c, "#ff8f3a"); c.fill_preserve(); ink(c, w * .04); c.stroke()
        elif k == 3: rgb(c, "#fff6b0"); c.rectangle(w * .1, h * .1, w * .8, h * .8); c.fill(); word(c, "mine", w / 2, h * .6, w * .36, "Gochi Hand", INKC)
        elif k == 4: goose(c, w * .55, h * .58, w / 330)
        else: rgb(c, "#8fdc6a"); c.rectangle(w * .06, h * .2, w * .88, h * .6); c.fill_preserve(); ink(c, w * .04); c.stroke(); word(c, "A+", w / 2, h * .66, w * .46, "Lilita One", "#ffffff", w * .05)
    return f
def decor(st):
    """the small things that make the hallway feel lived in"""
    r = random.Random(12); i = 0
    for s in (-1, 1):
        y = YA + LW * 1.5
        while y < YB - 1:
            if r.random() < .42 and not any(abs(y - q) < 1.0 for q in ((5.3, -2.2) if s == 1 else (8.1, MYL[1]))):
                sz = r.uniform(.13, .19); z = r.uniform(.85, 1.42); x = s * HX - s * .374; oy = r.uniform(-.06, .06); m = flat("#ffffff", f"st{i % 6}", _img(f"st{i % 6}", 200, 200, sticker(i % 6)), alpha=True); st.quad((x - s * .004, y + oy + (sz / 2 if s > 0 else -sz / 2), z), (0, -s * sz, r.uniform(-.02, .02)), (0, 0, sz), m); i += 1
            y += LW
        # pennants
        cols = ("#ffd34d", "#e0342c", "#58b368", "#ff8f3a", "#fff8ea")
        for k in range(44):
            y = YA + 1 + k * .46; x = s * (HX - .05); z = 3.02 - .07 * math.sin((k % 6) / 5 * math.pi); st.put((np.array([(x, y - .16, z), (x, y + .16, z), (x - s * .03, y, z - .27)]), [(0, 1, 2)]), soft(cols[k % 5]))
    for y in np.arange(-5.2, 15, 3.1):     # lamps
        st.put(tube([(0, y, CEIL), (0, y, 3.02)], .012, 8), soft("#1b4bb0")); st.put(lathe([(.05, .20), (.10, .17), (.26, .03), (.27, 0), (.24, 0), (.05, .12)], 28, c=(0, y, 2.84)), soft("#ff6f5a"), True); st.put(ellipsoid(.085, (0, y, 2.89)), flat("#fff3c4", "bulb", None, 1.6), True)
    st.quad((-1.25, YB - .09, 2.40), (2.5, 0, 0), (0, 0, .30), soft("#ffffff", "ban", _img("ban", 1500, 180, banner))); st.quad((-.29, YB - .12, 2.72), (.58, 0, 0), (0, 0, .58), flat("#ffffff", "clk", _img("clk", 420, 420, clockface), alpha=True))
    # trophy shelf, fire bell, bags, balls, plants
    for y0 in (11.2, 3.6): st.box((.30, 1.5, .05), (HX - .16, y0, 2.10), soft("#c98a4f"), .01); [st.put(lathe([(.05, 0), (.05, .03), (.015, .05), (.015, .11), (.07, .17), (.085, .27), (.075, .27), (.05, .18)], 20, c=(HX - .20, y0 + (k - 1.5) * .34, 2.125)), soft(("#ffc93a", "#dfe6f0", "#e8954a", "#ffc93a")[k]), True) for k in range(4)]
    for s, y, c in ((-1, 5.6, "#e0342c"), (1, 7.7, "#58b368"), (-1, -1.4, "#4fb3ff"), (1, 1.95, "#ff6f91")): st.box((.22, .34, .46), (s * 1.80, y, .24), soft(c), .07); st.box((.09, .25, .20), (s * 1.67, y, .17), soft(mix(c, "#ffffff", .30)), .035); st.box((.01, .20, .014), (s * 1.622, y, .225), soft("#fff3d2"), .003); st.put(tube([(s * 1.80, y - .05, .46), (s * 1.80, y - .03, .53), (s * 1.80, y + .03, .53), (s * 1.80, y + .05, .46)], .014, 10), soft("#3b2a44"), True)
    st.put(ellipsoid(.13, (-1.60, 9.05, .13)), soft("#ff7a2a"), True)
    for x, y in ((-1.72, 13.6), (1.72, 13.9), (-1.70, 9.6)):
        st.put(lathe([(.14, 0), (.20, .32), (.215, .33), (.215, .38), (.17, .38)], 24, c=(x, y, 0)), soft("#ff8f3a"), True)
        for k in range(9): a = k * TAU / 9; l = .45 + .15 * math.sin(k * 2.2); st.put(tube([(x, y, .34), (x + math.cos(a) * .12, y + math.sin(a) * .12, .34 + l * .7), (x + math.cos(a) * .34, y + math.sin(a) * .34, .34 + l)], [.03, .055, .006], 8), soft(("#4fa95a", "#6fc45a")[k % 2]), True)
def shafts(w):
    """sunbeams through the roof, and dust in them"""
    def g(c, W_, H_):
        for y in range(H_):
            a = math.sin(math.pi * min(1, y / H_ * 1.0) ** .7) * .34
            for side in (0,): gr = cairo.LinearGradient(0, 0, W_, 0); gr.add_color_stop_rgba(0, 1, .93, .72, 0); gr.add_color_stop_rgba(.35, 1, .93, .72, a); gr.add_color_stop_rgba(.65, 1, .93, .72, a); gr.add_color_stop_rgba(1, 1, .93, .72, 0); c.set_source(gr); c.rectangle(0, y, W_, 1); c.fill()
    m = flat("#ffffff", "shaft", _img("shaft", 128, 256, g), alpha=True); m.surface_render_method = "BLENDED"; d = np.array((-.48, .60, -.72)); d /= d[2] * -1; V, F, U = [], [], []
    for i, (x, y, ww) in enumerate([(2.2 - (k % 3) * .9, YA + 2.1 + k * 2.1 + .5 * math.sin(k * 2), .75 + .3 * math.sin(k * 3.1)) for k in range(10)]): p = np.array((x, y, 3.3)); e = p + d * 3.2; n = len(V); V += [p, p + (-ww, .25, 0), e + (-ww, .25, 0), e]; F.append((n, n + 1, n + 2, n + 3)); U += [(0, 1), (1, 1), (1, 0), (0, 0)]
    o = add("shaft", to_mesh("shaft", (np.array(V), F)), m); uv = o.data.uv_layers.new(name="UV").data
    for l in o.data.loops: uv[l.index].uv = U[l.vertex_index]
    o.visible_shadow = False; w.shaft = o; r = random.Random(9); w.motes = [(r.uniform(-1.9, 1.9), r.uniform(-4, 9), r.uniform(.3, 2.6), r.uniform(0, 6), r.uniform(.003, .008)) for _ in range(70)]; s_ = ellipsoid(1., seg=6, rings=4); w.mv, w.nv = s_[0], len(s_[0]); w.mo = add("motes", to_mesh("motes", (np.tile(w.mv, (70, 1)), [tuple(i + k * w.nv for i in f) for k in range(70) for f in s_[1]])), flat("#fff3cf")); w.mo.visible_shadow = False
def move_motes(w, T_):
    w.mo.data.vertices.foreach_set("co", np.concatenate([w.mv * r + (x + .15 * math.sin(T_ * .5 + p), y + .12 * math.sin(T_ * .4 + p * 2), z + .1 * math.sin(T_ * .6 + p * 3)) for x, y, z, p, r in w.motes]).astype(np.float32).ravel()); w.mo.data.update()
def setprop(n, VF, col, parent=None, k=0):
    """a moving piece that must match the set's own lighting"""
    o = prop(n, VF, soft(col), parent, k, False); a = o.data.color_attributes.new("ao", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", np.ones(len(o.data.loops) * 4, np.float32)); return o
def hallway():
    st = Set("hall"); w = P(); wall = soft("#ffe3a8"); band = soft("#ff3f2e")
    st.grid((-HX, YA, 0), (2 * HX, 0, 0), (0, YB - YA, 0), soft("#ffffff", "hfloor", _img("hfloor", 1024, 1024, floor_tex("#fff0c9", "#ffb964", "#f09a45")), .9), (28, 130), (1.18, 5.76))
    for s in (-1, 1):
        x = s * HX; a, b = ((x, YA, 0), (x, YB, 0)) if s < 0 else ((x, YB, 0), (x, YA, 0)); uy = (0, b[1] - a[1], 0)
        st.grid((a[0], a[1], 2.05), uy, (0, 0, .95 if s > 0 else 1.3), wall, (120, 8)); st.box((.06, YB - YA, .10), (x - s * .03, (YA + YB) / 2, 2.72), band, .01); st.box((.36, YB - YA, .12), (x - s * .18, (YA + YB) / 2, .06), soft("#1b4bb0"), .01); st.box((.37, YB - YA, .07), (x - s * .185, (YA + YB) / 2, 1.985), soft(FRAME), .012); st.grid((x - s * .30, a[1], .12), uy, (0, 0, 1.84), soft("#123a8c"), (60, 4))
        n = 0; y = YA + LW / 2
        while y < YB:
            dr = (s == 1 and abs(y - 5.3) < .62) or (s == -1 and abs(y - 8.1) < .62) or (s == 1 and abs(y + 2.2) < .62)
            if not dr: locker(st, s, y, skip=(s == -1 and abs(y - w.__dict__.get("ly", -99)) < .01) or (s == -1 and abs(y - MYL[1]) < LW / 2), n=n)
            if s == -1 and abs(y - MYL[1]) < LW / 2: w.ly = y
            n += 1; y += LW
        for dy in ((5.3, -2.2) if s == 1 else (8.1,)):
            st.box((.46, 1.5, 2.06), (x - s * .15, dy, 1.03), wall, .01); st.box((.05, 1.14, 1.98), (x - s * .395, dy, .99), soft("#a83d12"), .01); st.box((.05, .98, 1.88), (x - s * .41, dy, .95), soft("#ff7a14"), .015); st.box((.02, .42, .62), (x - s * .435, dy, 1.38), flat("#bfe8ff"), .01); st.box((.05, .07, .05), (x - s * .45, dy + s * .36, .95), soft("#fff3d2"), .01)
        r = random.Random(7 + s); y = YA + 1.2; i = 0 if s < 0 else 3
        while y < YB - 1:
            W_, h_ = .46, .58; z = 2.14; m = soft("#ffffff", f"po{i % 6}", _img(f"po{i % 6}", 360, 454, poster(i % 6))) if True else None; p0 = (x - s * .012, y + (W_ / 2 if s > 0 else -W_ / 2), z - .02); st.quad(p0, (0, -s * W_, 0), (0, 0, h_), m); i += 1; y += r.choice((1.7, 2.4, 2.1))
    # far end: glass doors with the yard behind them
    st.grid((-HX, YB, 2.25), (2 * HX, 0, 0), (0, 0, 1.1), wall, (20, 6)); [st.box((.9, .1, 2.3), (q * (HX - .40), YB, 1.15), wall, .01) for q in (-1, 1)]; st.box((2.96, .12, .12), (0, YB - .02, 2.26), soft("#c9543a"), .02); st.quad((-7, YB + 5, -.6), (14, 0, 0), (0, 0, 5.2), flat("#fff", "sky", _img("sky", 1400, 520, sky)) if False else flat("#ffffff", "sky", _img("sky", 1400, 520, sky))); st.grid((-6, YB, -.01), (12, 0, 0), (0, 5, 0), soft("#a8dc7a"), (10, 6))
    st.box((.62, .05, .62), (0, YB - .08, 2.78), soft("#fff8ea"), .02)
    for k in range(15): y = YA + .8 + k * 1.55; st.box((2 * HX + .2, .22, .16), (0, y, CEIL - .03), soft("#fff3d8"), .02)
    for s in (-1, 0, 1): st.box((.12, YB - YA, .12), (s * HX, (YA + YB) / 2, CEIL + .08), soft("#fff3d8"), .02)
    # bins, bench, plant
    st.put(lathe([(.16, 0), (.19, .02), (.21, .58), (.225, .60), (.225, .64), (.19, .645)], 28, c=(1.72, 12.7, 0)), soft("#58b368"), True); st.box((.40, 1.5, .07), (1.66, 9.2, .46), soft("#c98a4f"), .02); [st.box((.34, .07, .44), (1.66, 9.2 + q * .6, .22), soft("#1b4bb0"), .01) for q in (-1, 1)]
    decor(st); w.ob = st.finish(rays=14); shafts(w)
    # your locker, open inside, with a door that comes off
    L = empty("ld"); w.door = L; y = w.ly; x = -HX; inn = Set("inn"); inn.box((.02, LW - .03, 1.80), (x + .02, y, 1.05), soft("#5aa2ff"), .002); inn.box((.30, LW - .04, .02), (x + .17, y, 1.52), soft("#4a7fb5"), .002)
    for i, (c, h) in enumerate((("#ff5a36", .24), ("#ffe9c9", .28), ("#58b368", .22), ("#ffb31a", .26), ("#b34a8a", .2))): inn.box((.18, .05, h), (x + .19, y - .15 + i * .062, 1.53 + h / 2), soft(c), .006)
    inn.box((.2, .26, .16), (x + .2, y, .24), soft("#ff8f3a"), .03); inn.finish(rays=10)
    setprop("ldb", rbox((.05, LW - .030, 1.80), (0, 0, 0), .014), "#ff8a1f", L, .8)
    for z in (.67, .61, .55): setprop("ldv", rbox((.012, .20, .020), (.028, 0, z), .004), "#c9560a", L)
    prop("ldh", rbox((.022, .030, .15), (.036, LW * .32, .01), .006), cel("#f3f0e4"), L, .6, False); prop("ldn", rbox((.008, .11, .06), (.027, 0, .75), .002), cel("#fff3d2"), L, 0, False)
    w.doorhome = (x + .345, y, 1.05); L.location = w.doorhome; w.screws = [prop(f"scr{i}", lathe([(.010, 0), (.016, .004), (.016, .014)], 10), cel("#d9dde6"), None, .4) for i in range(4)]
    # table
    t = empty("tb"); w.table = t; prop("tt", rbox((1.25, .74, .06), (0, 0, .93), .025), cel("#ffb765", "#d98344"), t, 1., False); prop("te", rbox((1.27, .76, .03), (0, 0, .90), .012), cel("#e0342c"), t, .6, False)
    for a in (-1, 1): [prop("tl", tube([(a * .50, b * .27, .89), (a * .54, b * .31, .02)], .026, 12), cel("#e9edf5"), t, .8) for b in (-1, 1)]
    w.all = []; return w
def kitchen(X=40.):
    st = Set("kit"); k = P(); k.X = X; wall = soft("#a4d9ff"); cab = soft("#12a06c")
    st.grid((X - 3, 1.5, 0), (6, 0, 0), (0, 0, 6.2), wall, (50, 40)); st.grid((X - 3, -4, 0), (6, 0, 0), (0, 5.5, 0), soft("#ffffff", "kfloor", _img("kfloor", 1024, 1024, floor_tex("#fff4d8", "#ff7a4d", "#e8643a")), .9), (40, 36), (1.9, 1.75)); st.grid((X - 3, -4, 0), (0, 5.5, 0), (0, 0, 6.2), wall, (30, 36)); st.grid((X + 3, 1.5, 0), (0, -5.5, 0), (0, 0, 6.2), wall, (30, 36)); st.box((6, .07, .16), (X, 1.48, 3.05), soft("#ff6f5a"), .01)
    for i in range(3): cx = X - 2.45 + i * .78; st.box((.76, .60, .84), (cx, 1.2, .44), cab, .015); st.box((.62, .03, .62), (cx, .895, .46), soft("#25c486"), .02); st.box((.18, .03, .03), (cx, .87, .70), soft("#fff3d2"), .01)
    for i in range(3): cx = X - 2.45 + i * .78; st.box((.76, .36, .72), (cx, 1.32, 2.28), cab, .015); st.box((.62, .03, .58), (cx, 1.13, 2.28), soft("#25c486"), .02)
    st.box((2.42, .68, .07), (X - 1.67, 1.18, .89), soft("#fff1dc"), .02); st.box((2.4, .02, .50), (X - 1.67, 1.49, 1.30), soft("#fff8ea"), .002)
    st.box((1.20, .08, 1.16), (X + 1.95, 1.48, 1.80), soft("#fff8ea"), .02); st.quad((X + 1.43, 1.43, 1.30), (1.04, 0, 0), (0, 0, 1.0), flat("#ffffff", "sky", _img("sky", 1400, 520, sky))); st.box((.04, .04, 1.0), (X + 1.95, 1.42, 1.80), soft("#fff8ea"), .005)
    for q in (-1, 1): st.put(tube([(X + 1.95 + q * .60, 1.38, 2.42), (X + 1.95 + q * .64, 1.36, 1.9), (X + 1.95 + q * .60, 1.38, 1.18)], [.12, .09, .13], 16, 1.), soft("#ff6f5a"), True)
    st.put(lathe([(.10, 0), (.14, .02), (.13, .22), (.10, .25)], 24, c=(X - 2.3, 1.15, .925)), soft("#e0342c"), True); st.put(lathe([(.05, 0), (.06, .02), (.045, .24), (.02, .30), (.02, .36)], 20, c=(X - 1.95, 1.2, .925)), soft("#ffb31a"), True); st.put(lathe([(.06, 0), (.15, .08), (.17, .10)], 24, c=(X - 1.1, 1.15, .925)), soft("#4fa0e8"), True)
    for x_, y_, r_, c_ in ((-1.13, 1.12, .05, "#ff8f3a"), (-1.05, 1.18, .05, "#e0342c"), (-1.14, 1.2, .05, "#8fdc6a")): st.put(ellipsoid(r_, (X + x_, y_, 1.06)), soft(c_), True)
    st.finish(rays=16); F = empty("fr"); k.fridge = F; R = cel("#f0452f", "#b52a2c"); prop("fb", rbox((.86, .74, 1.78), (0, 0, .92), .10), R, F, 1.2); prop("fs", rbox((.88, .03, .025), (0, -.365, 1.28), .005), cel("#8e1f26"), F, 0); [prop("fh", tube([(.31, -.40, z), (.31, -.44, z + .03), (.31, -.44, z + h - .03), (.31, -.40, z + h)], .022, 12), cel("#fff3d2"), F, .7) for z, h in ((.70, .42), (1.36, .22))]
    def note(c, w, h): rgb(c, "#fff8c9"); c.paint(); word(c, "eat", w / 2, h * .40, w * .34, "Gochi Hand", INKC); word(c, "veggies", w / 2, h * .74, w * .28, "Gochi Hand", INKC)
    o = Set("nt"); o.quad((-.25, -.385, .98), (.24, 0, 0), (0, 0, .24), flat("#ffffff", "note", _img("note", 200, 200, note))); q = o.build(); q.parent = F; k.under = Set("ud"); k.under.grid((X + .1, .35, .004), (.9, 0, 0), (0, .8, 0), soft("#d79a6a"), (4, 4)); [k.under.put(ellipsoid((.05, .04, .03), (X + .1 + a, .35 + b, .03)), soft(c)) for a, b, c in ((.2, .2, "#4fb3ff"), (.5, .5, "#ff6f91"), (.75, .25, "#ffe27a"))]; k.under.put(tube([(X + .45, .55, .03), (X + .60, .50, .035), (X + .66, .58, .03)], [.05, .05, .04], 12), soft("#ffffff"), True); k.under.finish(rays=6)
    J = empty("jar"); k.jar = J; prop("jb", lathe([(.085, 0), (.098, .012), (.098, .17), (.078, .195)], 32), cel("#a9d977", "#86b85a"), J, .9); prop("jl", lathe([(.0985, .05), (.1, .052), (.1, .13), (.0985, .132)], 32), cel("#fff8ea"), J, 0)
    for i in range(7): a = i * .9; prop("pk", tube([(.088 * math.cos(a), .088 * math.sin(a), .142), (.088 * math.cos(a), .088 * math.sin(a), .175)], .017, 10), cel("#4f9a3a"), J, 0)
    def lab(c, w, h): rgb(c, "#fff8ea"); c.paint(); rgb(c, "#e0342c"); c.rectangle(0, 0, w, h * .12); c.rectangle(0, h * .88, w, h * .12); c.fill(); [word(c, "PICKLES", w * x, h * .68, h * .46, "Lilita One", "#3f8a2e") for x in (.25, .75)]
    a_ = np.linspace(0, TAU, 49); Vv = np.array([(.1015 * math.cos(t), .1015 * math.sin(t), z) for z in (.045, .135) for t in a_]); lb = prop("jlb", to_mesh("jlb", (Vv, [(i, i + 1, i + 50, i + 49) for i in range(48)])), flat("#ffffff", "lab", _img("lab", 1200, 220, lab)), J, 0); u_ = lb.data.uv_layers.new(name="UV").data
    for l in lb.data.loops: u_[l.index].uv = ((l.vertex_index % 49) / 48, l.vertex_index // 49)
    k.isl = empty("isl"); prop("i1", rbox((1.7, .62, .86), (0, 0, .44), .02), cel("#ff8f3a", "#d96a22"), k.isl, .9, False); prop("i2", rbox((1.86, .76, .07), (0, 0, .89), .025), cel("#fff1dc", "#dcc3b8"), k.isl, .9, False)
    k.lid = prop("lid", lathe([(.088, 0), (.092, .004), (.092, .036), (.084, .042)], 32), cel("#e0342c"), None, .9); k.broom = empty("brm"); prop("bs", tube([(0, 0, .22), (0, 0, 1.25)], .016, 10), cel("#ffb31a"), k.broom, .7); prop("bh", lathe([(.15, 0), (.13, .12), (.06, .22), (.03, .25)], 20, 1, .45), cel("#4fa0e8"), k.broom, .8); return k
