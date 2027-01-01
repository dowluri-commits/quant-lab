"""night city: the broken bridge, the hanging bus, trucks, crane, crew, banana suit, chess club"""
from sets import *
from cel import _img
X0 = 200.; XC = 420.
NAVY, GOLD, TEAL = "#232c86", "#ffb81f", "#0f8a86"
def quadobj(n, w, h, m, k=0, parent=None):
    """picture card, centred, facing +Z of its own space"""
    o = prop(n, (np.array([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]), [(0, 1, 2, 3)]), m, parent, k); u = o.data.uv_layers.new(name="UV").data; [setattr(u[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = False; return o
def glow_img(n, col, a=.8, p=2.2):
    def f(c, w, h):
        g = cairo.RadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r, gg, b = hexc(col)
        for i in range(21): u = i / 20; g.add_color_stop_rgba(u, r, gg, b, a * (1 - u) ** p)
        c.set_source(g); c.paint()
    return flat("#ffffff", n, _img(n, 256, 256, f), alpha=True)
def blended(m): m.surface_render_method = "BLENDED"; return m
def windows(i):
    base = ("#2733a0", "#1e2a86", "#1b4f8f", "#3a2f96", "#16246f")[i % 5]; r = random.Random(40 + i)
    def f(c, w, h):
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc(base)); g.add_color_stop_rgb(1, *mix(base, "#0c0f45", .55)); c.set_source(g); c.paint(); nx, ny = 7, 15
        for a in range(nx):
            for b in range(ny):
                q = r.random(); col = "#ffdf6b" if q < .30 else "#ffb02e" if q < .44 else "#7fe9f5" if q < .55 else None
                rgb(c, col or mix(base, "#0a0c3c", .45)) if col else c.set_source_rgb(*mix(base, "#0a0c3c", .45)); c.rectangle((a + .22) * w / nx, (b + .2) * h / ny, w / nx * .56, h / ny * .55); c.fill()
    return flat("#ffffff", f"win{i}", _img(f"win{i}", 224, 480, f))
def skytex(c, w, h):
    g = cairo.LinearGradient(0, 0, 0, h); [g.add_color_stop_rgb(u, *hexc(k)) for u, k in ((0, "#0d1150"), (.60, "#1b2086"), (.76, "#3532ac"), (.86, "#6a4fd0"), (1, "#8a63dd"))]; c.set_source(g); c.paint(); r = random.Random(8)
    for _ in range(420): a = r.random(); c.set_source_rgba(1, 1, 1, .35 + .6 * a); c.arc(r.uniform(0, w), r.uniform(0, h * .8), .6 + 1.5 * a ** 4, 0, TAU); c.fill()
def moontex(c, w, h):
    dot(c, w / 2, h / 2, w * .46, "#fff3c4"); [dot(c, w * x, h * y, w * r, "#f5dd9a") for x, y, r in ((.36, .38, .09), (.60, .30, .05), (.62, .60, .11), (.38, .66, .05), (.50, .48, .04))]
def road(c, w, h):
    rgb(c, "#39429e"); c.paint(); r = random.Random(3)
    for _ in range(500): c.set_source_rgba(.1, .1, .4, .10); c.arc(r.uniform(0, w), r.uniform(0, h), r.uniform(2, 14), 0, TAU); c.fill()
    rgb(c, "#ffc53a")
    for i in range(8): c.rectangle(w * (i + .2) / 8, h * .485, w * .07, h * .03); c.fill()
    for y in (.07, .93): rgb(c, "#e6e0ff"); c.rectangle(0, h * (y - .008), w, h * .016); c.fill()
def building(st, r, x, y, zb, w, d, h, i):
    m = windows(i % 5); top = flat(("#3a48b8", "#2c8fa0", "#4a3fb0", "#3445a8", "#2a3898")[i % 5])
    for p, u in (((x - w / 2, y - d / 2), (w, 0, 0)), ((x + w / 2, y - d / 2), (0, d, 0)), ((x - w / 2, y + d / 2), (0, -d, 0))): st.quad((*p, zb), u, (0, 0, h), m)
    st.box((w * 1.04, d * 1.04, .8), (x, y, zb + h + .2), top, 0)
    if i % 3 == 0: st.box((w * .3, d * .3, 2.2), (x + w * .15, y, zb + h + 1.5), flat("#232c86"), 0)
    if i % 7 == 0: st.put(tube([(x, y, zb + h), (x, y, zb + h + 7)], .14, 6), flat("#ffb81f"))
def bridge():
    w = P(); w.obs = []; r = random.Random(21); far_ = Set("city"); y = X0
    N = 40; V = [(X0 + 260 * math.cos(a), 260 * math.sin(a), z) for z in (-70, 330) for a in np.linspace(-.25, math.pi + .25, N)]; far_.put((np.array(V), [(i + 1, i, i + N, i + N + 1) for i in range(N - 1)]), flat("#ffffff", "sky2", _img("sky2", 2048, 1400, skytex)), True, uv=[(2 * (i % N) / (N - 1), 0 if i < N else 1) for i in range(2 * N)])
    V = [(X0 + 260 * math.cos(a), 260 * math.sin(a), z) for z in (-70, 330) for a in np.linspace(math.pi - .25, TAU + .25, N)]; far_.put((np.array(V), [(i + 1, i, i + N, i + N + 1) for i in range(N - 1)]), flat("#ffffff", "sky2"), True, uv=[(2 * (i % N) / (N - 1), 0 if i < N else 1) for i in range(2 * N)])
    i = 0
    for sgn in (1, -1):
        for row in range(7):
            x = -150 + 6 * (row % 2)
            while x < 175:
                bw = r.uniform(8, 13); i += 1; yy = sgn * (34 + row * 15 + r.uniform(-2, 2)); hh = r.uniform(18, 30) + row * 4.2 + (r.random() < .12) * 12
                building(far_, r, X0 + x, yy, -44, bw, r.uniform(8, 12), hh, i + row); x += bw + r.uniform(1.5, 4)
    def water(c, W_, H_):
        rgb(c, "#1a2382"); c.paint(); q = random.Random(4)
        for _ in range(420): c.set_source_rgba(*hexc(q.choice(("#ffcf5a", "#7fe9f5", "#5a62d8", "#5a62d8"))), .55); c.rectangle(q.uniform(0, W_), q.uniform(0, H_), q.uniform(8, 46), 2.4); c.fill()
    far_.grid((X0 - 200, -30, -42), (420, 0, 0), (0, 60, 0), flat("#ffffff", "water", _img("water", 2048, 300, water)), (4, 2)); w.obs.append(far_.build()); w.obs[0].visible_shadow = False
    nr = Set("near"); st = Set("brd"); asph = soft("#ffffff", "road", _img("road", 1600, 512, road)); conc = soft("#5b63c4"); tr = soft(TEAL); gd = soft(GOLD)
    for a, b in ((-72, 0), (27, 110)):
        st.grid((X0 + a, -5, 0), (b - a, 0, 0), (0, 10, 0), asph, (60, 10), ((b - a) / 20, 1)); st.box((b - a, 10.3, .9), (X0 + (a + b) / 2, 0, -.47), conc, .02)
        for s in (-1, 1):
            st.box((b - a, .35, .28), (X0 + (a + b) / 2, s * 4.9, .14), soft("#8d86e8"), .03); e = 1.2 if b == 0 else 0
            tg = nr if s < 0 and b == 0 else st
            for z in (.62, 1.02): tg.put(tube([(X0 + a, s * 4.9, z), (X0 + b - e, s * 4.9, z)], .05, 10), gd, True)
            for x in np.arange(a + 1, b - e + .1, 1.6): tg.put(tube([(X0 + x, s * 4.9, .2), (X0 + x, s * 4.9, 1.05)], .045, 8), gd, True)
    q = random.Random(6)     # the broken end
    for k in range(11): yy = -4.7 + k * .94; st.box((q.uniform(.5, 1.5), .9, .55), (X0 + q.uniform(-.1, .35), yy, -.34), soft(("#6a72d2", "#4d55b4")[k % 2]), .06, q.uniform(-.2, .2)); st.put(tube([(X0 + .2, yy, -.4), (X0 + 1.0 + q.uniform(0, .5), yy + q.uniform(-.1, .1), -.5), (X0 + 1.5 + q.uniform(0, .5), yy + q.uniform(-.2, .2), -.8 - q.uniform(0, .5))], .035, 6), soft("#ff8a3a"), True)
    for tx in (-26, 53):
        for s in (-1, 1):
            tg = nr if s < 0 and tx < 0 else st; tg.box((1.9, 1.3, 40), (X0 + tx, s * 6.1, 4), tr, .08); tg.box((2.3, 1.7, .8), (X0 + tx, s * 6.1, 24.2), gd, .08)
            A = [(X0 + tx + d, s * 6.1, 1.6 + 22 * (1 - abs(d) / 27) ** 1.7) for d in np.linspace(-26, 24.5 if tx < 0 else 27, 40)]; tg.put(tube(A, .15, 8), gd, True)
            for d in np.arange(-24, 24.5, 3): z = 1.6 + 22 * (1 - abs(d) / 27) ** 1.7; tg.put(tube([(X0 + tx + d, s * 5.0, 1), (X0 + tx + d, s * 6.1, z)], .04, 6), soft("#e7c46a"), True)
        for z in (9, 17, 23): st.box((1.3, 12.2, 1.0), (X0 + tx, 0, z), tr, .06)
    w.lamps = []
    for x in (-7.5, -17, -34, -43, 31, 40):
        for s in ((-1, 1) if x != -7.5 else (1,)): st.put(tube([(X0 + x, s * 5.1, .2), (X0 + x, s * 5.1, 4.2), (X0 + x, s * 4.8, 4.7), (X0 + x, s * 4.2, 4.75)], .06, 8), soft("#2b348f"), True); st.put(ellipsoid((.24, .24, .13), (X0 + x, s * 4.1, 4.66)), flat("#fff0b0", "lampb", None, 1.5), True); w.lamps.append((X0 + x, s * 4.1, 4.6))
    w.obs.append(st.finish(rays=8, dist=1.2)); w.near = nr.finish(rays=6, dist=.8); w.bb = []
    gw = blended(glow_img("gwarm", "#ffc44d", .75)); gm = blended(glow_img("gmoon", "#fff0c0", .55, 1.6)); gr = blended(glow_img("gred", "#ff3b3b", .9)); gb = blended(glow_img("gblu", "#5ad7ff", .9)); w.gh = blended(glow_img("ghead", "#fff2b8", .95))
    for p in w.lamps: o = quadobj("gl", 3.6, 3.6, gw); o.location = p; w.bb.append(o)
    mo = quadobj("moon", 26, 26, flat("#ffffff", "moon", _img("moon", 512, 512, moontex), alpha=True)); mo.location = (X0 + 62, 215, 92); g = quadobj("mg", 80, 80, gm); g.location = (X0 + 62, 216, 92); w.bb += [mo, g]
    u, v = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(0, 1, 512)); hw = .10 + .86 * v; px = np.ones((512, 256, 4), np.float32); px[..., :3] = (.86, .90, 1.); px[..., 3] = .40 * (1 - v) ** 1.25 * np.clip((1 - np.abs(u) / hw) / .55, 0, 1) ** 1.3   # v = 0 at the lamp
    px[..., 3] = np.clip(px[..., 3] + np.random.default_rng(1).uniform(-.5, .5, (512, 256)) / 255 * (px[..., 3] > 0), 0, 1); bi = bpy.data.images.new("beam", 256, 512, alpha=True); bi.alpha_mode = "CHANNEL_PACKED"; bi.pixels.foreach_set(px.ravel()); bi.update()
    bm = blended(flat("#ffffff", "beam", bi, alpha=True)); w.beams = []
    for x, yy, L in ((-58, 70, 95), (34, 62, 90), (96, 80, 110), (-8, 90, 100)): o = quadobj("bm", 15, L, bm); [setattr(v, "co", (v.co.x, v.co.y + L / 2, 0)) for v in o.data.vertices]; o.location = (X0 + x, yy, -25); w.beams.append(o)
    w.obs += w.bb + w.beams
    # ---------------------------------------------------------------- bus, origin at the deck edge under its middle
    B = empty("bus"); w.bus = B; Y_, D_ = cel("#ffc21a", "#e08a10"), cel("#1d1b45"); n0 = len(PROPS)
    prop("b1", rbox((6.7, 2.3, 1.95), (.15, 0, 1.75), .22), Y_, B, 2.2); prop("b2", rbox((1.5, 2.05, 1.05), (4.15, 0, 1.25), .20), Y_, B, 2.2); prop("b3", rbox((8.0, 2.1, .26), (.75, 0, .72), .05), D_, B, 1.)
    for z in (1.18, 1.42): prop("bs", rbox((6.72, 2.36, .07), (.15, 0, z), .02), D_, B, 0)
    def sid(c, W_, H_): word(c, "SCHOOL BUS", W_ / 2, H_ * .78, H_ * .74, "Anton", INKC)
    sm = flat("#ffffff", "busw", _img("busw", 900, 150, sid), alpha=True)
    for s in (-1, 1):
        o = quadobj("bw", 2.6, .36, sm, 0, B); o.location = (.15, s * 1.165, 2.56); o.rotation_euler = (math.pi / 2, 0, 0 if s < 0 else math.pi)
        for i in range(6):
            prop("wn", rbox((.80, .04, .72), (-2.60 + i * 1.02, s * 1.145, 2.02), .05), flat("#fff0a8", "wlit", None, 1.05), B, 1.6)
            if i in (0, 1, 3, 4): prop("kh", ellipsoid((.20, .02, .22), (-2.60 + i * 1.02 + .08 * math.sin(i * 5), s * 1.172, 1.90)), flat("#8a5a3a"), B, 0); prop("kb", ellipsoid((.27, .018, .16), (-2.60 + i * 1.02 + .08 * math.sin(i * 5), s * 1.170, 1.72)), flat("#8a5a3a"), B, 0)
        for x in (-2.0, 3.7): prop("wh", T.rbox((.1, .1, .1)), D_, B, 0).hide_render = True; V, F = lathe([(.30, -.16), (.50, -.14), (.52, 0), (.50, .14), (.30, .16)], 28); prop("wt", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, s * .98, .52), F), D_, B, 1.4); V, F = lathe([(.24, -.19), (.24, .19)], 20); prop("wc", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, s * .98, .52), F), cel("#cfc8ef"), B, .6)
    prop("bd", rbox((.06, .95, 1.5), (-3.22, 0, 1.68), .04), cel("#ffd75a", "#e09a20"), B, 1.4); prop("bdw", rbox((.05, .66, .6), (-3.26, 0, 2.05), .04), flat("#fff0a8", "wlit"), B, 1.2); prop("bp", rbox((.18, 2.3, .26), (-3.32, 0, .78), .05), D_, B, 1.2); prop("bp", rbox((.20, 2.2, .26), (4.95, 0, .78), .05), cel("#cfc8ef"), B, 1.2); prop("ws", rbox((.05, 1.9, .8), (3.52, 0, 2.1), .04), flat("#bdf3ff", "wsh"), B, 1.4)
    for y in (-.85, .85): prop("tl", rbox((.05, .26, .26), (-3.23, y, 1.1), .03), flat("#ff3b3b"), B, 1.); prop("hl", ellipsoid((.10, .20, .20), (4.90, y * .9, 1.3)), flat("#fffbe0", "hlb", None, 1.4), B, 1.); prop("tl2", rbox((.05, .26, .20), (-3.20, y, 2.55), .03), flat("#ff8a1f"), B, 1.)
    w.hg = [quadobj("hg", 2.6, 2.6, w.gh) for _ in range(2)]; w.obs += w.hg
    # ---------------------------------------------------------------- fire trucks (nose towards -X), crane
    def truck(nm):
        E = empty(nm); R = cel("#f23a2c", "#b31f3f"); W_ = cel("#fff6ea"); prop("t1", rbox((3.0, 1.9, 1.5), (.4, 0, 1.35), .12), R, E, 1.8); prop("t2", rbox((1.35, 1.9, 1.75), (-1.85, 0, 1.47), .2), R, E, 1.8); prop("t3", rbox((4.5, 1.94, .2), (-.35, 0, .62), .04), cel("#1d1b45"), E, .8); prop("t4", rbox((4.4, 1.97, .16), (-.3, 0, 1.02), .03), cel(GOLD), E, .6); prop("t5", rbox((.9, 1.94, .62), (-1.95, 0, 1.92), .05), flat("#bdf3ff", "wsh"), E, 1.1); prop("t6", rbox((.05, 1.5, .62), (-2.53, 0, 1.92), .04), flat("#bdf3ff", "wsh"), E, 1.1)
        for y in (-.32, .32): prop("ld", tube([(-1.0, y, 2.36), (2.1, y, 2.36)], .05, 8), W_, E, .8)
        for x in np.arange(-.8, 2.0, .36): prop("lr", tube([(x, -.32, 2.36), (x, .32, 2.36)], .035, 6), W_, E, .5)
        for s in (-1, 1):
            prop("pn", rbox((.95, .04, .6), (1.0, s * .955, 1.5), .03), cel("#dcd4f5"), E, 1.)
            for x in (-1.75, 1.2): V, F = lathe([(.25, -.15), (.42, -.13), (.44, 0), (.42, .13), (.25, .15)], 24); prop("wt", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, s * .86, .44), F), cel("#1d1b45"), E, 1.2); V, F = lathe([(.2, -.17), (.2, .17)], 18); prop("wc", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, s * .86, .44), F), cel(GOLD), E, .6)
        prop("lb", rbox((.26, .5, .2), (-1.85, -.4, 2.44), .05), flat("#ff4a4a", "lbr", None, 1.3), E, .8); prop("lb", rbox((.26, .5, .2), (-1.85, .4, 2.44), .05), flat("#4ad0ff", "lbb", None, 1.3), E, .8); return E
    w.tr = [truck(f"tr{i}") for i in range(3)]; w.tg = [(quadobj("tr_r", 3.2, 3.2, gr), quadobj("tr_b", 3.2, 3.2, gb)) for _ in range(3)]; w.obs += [o for p in w.tg for o in p]
    C = empty("crane"); w.crane = C; G = cel(GOLD, "#d97a14"); prop("c1", rbox((3.6, 2.2, .7), (0, 0, .95), .1), G, C, 1.8); prop("c2", rbox((1.3, 1.3, 1.3), (-.6, 0, 1.95), .12), cel(TEAL), C, 1.8); prop("c3", rbox((.7, 1.34, .6), (-.25, 0, 2.1), .05), flat("#bdf3ff", "wsh"), C, 1.1)
    for s in (-1, 1): prop("tk", rbox((3.7, .5, .8), (0, s * 1.05, .42), .2), cel("#1d1b45"), C, 1.4)
    bo = empty("boom"); bo.parent = C; bo.location = (.2, 0, 1.5); w.boom = bo; L_ = 7.2
    for y in (-.28, .28):
        for z in (-.25, .25): prop("bo", tube([(0, y, z), (L_, y * .5, z * .5)], .055, 8), G, bo, 1.)
    for k in range(14):
        u0, u1 = k / 14, (k + 1) / 14; a = 1 - .5 * u0; b = 1 - .5 * u1; s = (-1) ** k
        for y in (-1, 1): prop("bx", tube([(u0 * L_, y * .28 * a, s * .25 * a), (u1 * L_, y * .28 * b, -s * .25 * b)], .035, 6), G, bo, .7)
    prop("bt", rbox((.5, .42, .4), (L_, 0, 0), .06), cel("#f23a2c"), bo, 1.2)
    w.rope = [prop(f"rp{i}", tube([(0, 0, 0), (1, 0, 0)], .045, 8), cel("#ffe9b0", "#c99a5a"), None, .9) for i in range(4)]
    # barrier cones
    for x, y in ((-7.4, -4.1), (-14.5, 4.2), (-9.2, -4.2)): o = empty("cn"); o.location = (X0 + x, y, 0); prop("cn1", lathe([(.20, 0), (.20, .03), (.15, .04), (.045, .46), (.03, .47)], 20), cel("#ff6a2a"), o, 1.); prop("cn2", lathe([(.113, .17), (.082, .30)], 20), cel("#fff6ea"), o, 0); w.obs += list(o.children)
    w.obs += [o for E in [B, C, bo] + w.tr for o in E.children if not o.type == "EMPTY"]; w.props_from = n0
    w.ph = empty("ph"); prop("p1", rbox((.17, .022, .32), (0, 0, 0), .010), cel("#241d5c"), w.ph, .9)
    def scr(c, W_, H_):
        g = cairo.LinearGradient(0, 0, W_, H_); g.add_color_stop_rgb(0, *hexc("#0fa39b")); g.add_color_stop_rgb(1, *hexc("#123a8c")); c.set_source(g); c.paint(); word(c, "MOM", W_ / 2, H_ * .27, W_ * .36, "Lilita One", "#ffd23a", W_ * .03); word(c, "is calling", W_ / 2, H_ * .36, W_ * .13, "Gochi Hand", "#ffffff"); dot(c, W_ / 2, H_ * .55, W_ * .19, "#ffd3b0", W_ * .02); dot(c, W_ * .43, H_ * .55, W_ * .022, INKC); dot(c, W_ * .57, H_ * .55, W_ * .022, INKC); ink(c, W_ * .02); c.arc(W_ * .43, H_ * .515, W_ * .05, 3.6, 5.8); c.stroke(); c.arc(W_ * .57, H_ * .515, W_ * .05, 3.6, 5.8); c.stroke(); c.move_to(W_ * .44, H_ * .59); c.line_to(W_ * .56, H_ * .59); c.stroke()
        rgb(c, "#6b3517"); c.arc(W_ / 2, H_ * .535, W_ * .20, 3.05, 6.37); c.close_path(); c.fill(); dot(c, W_ * .28, H_ * .84, W_ * .11, "#ff3f4f"); dot(c, W_ * .72, H_ * .84, W_ * .11, "#2fd27a")
    o = quadobj("ps", .146, .290, flat("#ffffff", "phs", _img("phs", 360, 720, scr)), 0, w.ph); o.location = (0, -.0125, 0); o.rotation_euler = (math.pi / 2, 0, 0); w.phs = list(w.ph.children)
    return w
def chess():
    w = P(); st = Set("chs"); X = XC; wall = soft("#ffd98a"); w.obs = []
    st.grid((X - 3, 1.2, 0), (6, 0, 0), (0, 0, 2.3), wall, (30, 12)); st.grid((X - 3, -2.2, 0), (6, 0, 0), (0, 3.4, 0), soft("#2f3aa0"), (24, 14)); st.box((6, .10, .16), (X, 1.16, .82), soft(TEAL), .02); st.box((6, .12, .22), (X, 1.16, 2.2), soft(TEAL), .02); st.box((6, 3.4, .1), (X, -.5, 2.42), soft("#ffe9b8"), .02)
    def out(c, W_, H_):
        c.translate(W_ / 2, H_ / 2); c.rotate(.32); c.translate(-W_, -H_ / 2); g = cairo.LinearGradient(0, -H_, 0, H_ * 2); g.add_color_stop_rgb(0, *hexc("#10145c")); g.add_color_stop_rgb(.7, *hexc("#3b37b8")); c.set_source(g); c.rectangle(-W_, -2 * H_, 4 * W_, 5 * H_); c.fill(); q = random.Random(9); x = -W_ * .5
        while x < W_ * 2.5:
            b = q.uniform(50, 100); h = q.uniform(.2, .6) * H_; rgb(c, q.choice(("#232c86", "#1b4f8f", "#3a2f96"))); c.rectangle(x, H_ * 1.0 - h, b, H_ * 2); c.fill()
            for i in range(4):
                for j in range(12):
                    if q.random() < .5: rgb(c, q.choice(("#ffdf6b", "#ffb02e", "#7fe9f5"))); c.rectangle(x + (i + .25) * b / 4, H_ - h + 12 + j * 20, b / 8, 10); c.fill()
            x += b + 8
    om = flat("#ffffff", "chout", _img("chout", 1600, 300, out))
    for i in range(4): x = X - 2.1 + i * 1.4; st.box((1.16, .06, .96), (x, 1.17, 1.52), soft("#232c86"), .05); p0 = (x - .5, 1.13, 1.12); ob = (np.array([p0, (x + .5, 1.13, 1.12), (x + .5, 1.13, 1.92), (x - .5, 1.13, 1.92)]), [(0, 1, 2, 3)]); st.put(ob, om, uv=[(i / 4 + .02, 0), ((i + .8) / 4, 0), ((i + .8) / 4, 1), (i / 4 + .02, 1)])
    for x in (-2.25, -1.05, 1.05, 2.25): st.box((.22, 1.1, 1.05), (X + x, .45, .75), soft(TEAL), .09); st.box((.24, 1.12, .12), (X + x, .45, 1.25), soft(GOLD), .05)
    for x in (-.85, .85): st.box((.62, 1.1, .34), (X + x, .45, .30), soft(TEAL), .08)
    w.obs.append(st.finish(rays=12)); w.t = empty("cht"); w.t.location = (X, .28, 0); prop("ct", rbox((.52, .52, .05), (0, 0, .78), .015), cel(GOLD, "#d98a1c"), w.t, 1.); prop("ct2", rbox((.40, .40, .74), (0, 0, .38), .03), cel("#7a3fa8"), w.t, 1.)
    def bd(c, W_, H_):
        for i in range(8):
            for j in range(8): rgb(c, "#fff3d8" if (i + j) % 2 else "#28328f"); c.rectangle(i * W_ / 8, j * H_ / 8, W_ / 8 + 1, H_ / 8 + 1); c.fill()
    o = quadobj("cb", .46, .46, flat("#ffffff", "cbd", _img("cbd", 400, 400, bd)), 0, w.t); o.location = (0, 0, .8065); q = random.Random(5); w.pc = []
    pn = lambda h: lathe([(.021, 0), (.021, .008), (.010, .018), (.008, h * .6), (.015, h * .66), (.016, h * .82), (.006, h)], 14)
    for i, (a, b, s, h) in enumerate(((0, 2, 0, .07), (0, 5, 0, .10), (1, 3, 0, .06), (1, 1, 0, .06), (2, 6, 0, .06), (7, 3, 1, .10), (7, 6, 1, .07), (6, 2, 1, .06), (6, 5, 1, .06), (5, 4, 1, .06), (4, 1, 1, .08))): o = prop(f"pc{i}", pn(h), cel(("#fff6ea", "#3b2a8a")[s]), w.t, .5); o.location = ((a - 3.5) * .0575, (b - 3.5) * .0575, .807); w.pc.append(o)
    w.obs += list(w.t.children); return w
# -------------------------------------------------------------------- people
def helmet(col):
    V, F = ellipsoid((.405, .455, .020), (0, .05, 0)); V = np.array(V); V[:, 2] += .118 - .078 * (V[:, 1] - .05); disc = (V, F)
    def f(n): return [(to_mesh("hd", disc), mix(col, "#3a1040", .35)), (clay(n + "h", [cap((.13, .02, -.10), .05)], .0105, 4, .4), "#4a2a1a"), (clay(n + "hc", [head_mesh(SH, .11, (.155, .13, .06), 72, 48), E((.05, .30, .10), (0, .0, .36))], .0105, 5, .4), col), (to_mesh("hb", tube([(.40 * math.sin(t), (-.40 if math.cos(t) > 0 else -.50) * math.cos(t), .150 - .035 * (1 - math.cos(t))) for t in np.linspace(0, TAU, 44)], .030, 12)), mix(col, "#7a1030", .25)), (to_mesh("hs", rbox((.15, .03, .17), (0, -.375, .255), .03)), "#ffc62e")]
    return f
def coat(stache=None):
    def f(s):
        for z, k in ((.70, 1.03), (.90, 1.03)): r = np.interp(z, s.pz, s.pr) * k; s.add(f"cs{z}", to_mesh("cs", lathe([(r, z - .028), (r, z + .028)], 40, 1., .78)), cel("#ffd23a", "#e0981a"), s.body, .5)
        s.decal("zip", lambda u: (0, .60 + .46 * u), .006, INKC)
        if stache: s.add("ms", clay("ms", [tube([(0, -.318, -.095), (q * .06, -.325, -.088), (q * .125, -.300, -.112), (q * .165, -.268, -.090)], [.036, .038, .026, .008], 14) for q in (-1, 1)], .007, 4, .4), cel(stache), s.neck, .8)
    return f
def banana_hair(n): return [(clay(n + "b1", [head_mesh(SH, .115, (.205, -.10, -.26), 72, 48), tube([(0, .03, .22), (.005, .05, .33), (.035, .05, .43), (.095, .03, .51), (.17, .0, .555), (.235, -.03, .565)], [.285, .245, .190, .130, .080, .050], 24)], .0115, 16, .4), "#ffdc2e"), (to_mesh("bt", tube([(.225, -.025, .565), (.265, -.045, .560), (.300, -.060, .548)], [.053, .050, .046], 16)), "#6b3a18")]
def banana_extra(s):
    Y_ = cel("#ffdc2e", "#e39a12"); s.add("bb", clay("bb", [ellipsoid((.245, .215, .40), (0, .01, .80)), tube([(0, .02, .46), (0, .01, .60)], [.13, .20], 24)], .0125, 8, .4), Y_, s.body, 1.)
    for k, da in enumerate((-.62, .62, -1.75, 1.75, 3.14)):
        a = -math.pi / 2 + da; c_, n_ = math.cos(a), math.sin(a); u = np.linspace(0, 1, 16); rr = .13 + .24 * np.sin(u * 1.45); zz = 1.12 + .05 * np.sin(u * 3.0) - .17 * u ** 2.2; s.add(f"pl{k}", to_mesh("pl", tube([(c_ * r_, n_ * r_ * .88, z_) for r_, z_ in zip(rr, zz)], .012 + .052 * np.sin(np.clip(u * 1.02 + .18, 0, 1) * math.pi) ** .7, 16)), cel("#fff3b8", "#e8c060"), s.body, .9)
    for q in (-1, 1): s.add(f"sm{q}", to_mesh("sm", tube([(q * .125, -.178 + .10 * (1 - u) ** 3, .50 + .50 * u) for u in np.linspace(0, 1, 12)], .0055, 8)), flat("#a8640f"), s.body, 0)
CAST.update(
    ban=lambda: Kid("ban", hair=banana_hair, hairc="#ffdc2e", brow="#4a2413", top="#ffdc2e", topsh="#e39a12", pants="#fff2c2", shoes="#ff4a2e", iris="#17a34a", extra=banana_extra),
    chief=lambda: Kid("chief", skin="#f0a878", hair=helmet("#e62f2f"), hairc="#8a8fa8", brow="#6b4a3a", top="#2b348f", pants="#232a6a", shoes="#1d1b45", h=1.22, wide=1.45, iris="#3a6fb0", extra=coat("#8a4a22")),
    ff1=lambda: Kid("ff1", skin="#8a5230", hair=helmet("#ffb81f"), hairc="#2b1714", top="#2b348f", pants="#232a6a", shoes="#1d1b45", h=1.12, wide=1.2, iris="#5a3a20", extra=coat()),
    ff2=lambda: Kid("ff2", skin="#ffd3b0", hair=helmet("#ffb81f"), hairc="#c9571f", top="#2b348f", pants="#232a6a", shoes="#1d1b45", h=1.08, wide=1.1, iris="#2f8f6a", extra=coat("#d8742a")))
