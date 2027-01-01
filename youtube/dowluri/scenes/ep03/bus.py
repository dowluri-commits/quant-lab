"""detailed school bus, fire-truck and crane skins, soft smoke, light pools on the road. Bus origin: deck level under its middle, nose to +X"""
from sets import *
from cel import _img
NAVY_, GOLD_, CHR = "#241d5c", "#ffb81f", "#d6d0f2"
def card(n, p0, ux, uy, m, par, k=0):
    """picture card from three corners; u runs along ux, v along uy"""
    p0, ux, uy = (np.array(a, float) for a in (p0, ux, uy)); o = prop(n, (np.array([p0, p0 + ux, p0 + ux + uy, p0 + uy]), [(0, 1, 2, 3)]), m, par, k); u = o.data.uv_layers.new(name="UV").data; [setattr(u[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = False; return o
def loft(prof, st):
    """prof: closed (y, z) outline, anticlockwise from the nose; st: [(x, sy, sz, zc, dz)]"""
    n = len(prof); V = [(x, y * sy, zc + (z - zc) * sz + dz) for x, sy, sz, zc, dz in st for y, z in prof]; F = [tuple(range(n))[::-1]] + [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(st) - 1) for i in range(n)] + [tuple((len(st) - 1) * n + i for i in range(n))]; return np.array(V), [tuple(reversed(f)) for f in F]
def rr(c, x, y, w, h, r): c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def grad(c, x0, y0, x1, y1, *s): g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgb(u, *hexc(k)) for u, k in s]; c.set_source(g)
def kid(c, x, y, r, skin, hair, style, face, top):
    """a small passenger in the cast's look; (x, y) head centre"""
    lw = r * .11; rgb(c, top); c.save(); c.translate(x, y + r * 1.75); c.scale(1.15, 1); c.arc(0, 0, r * .92, math.pi, TAU); c.restore(); c.close_path(); c.fill_preserve(); ink(c, lw); c.stroke()
    if style == "puffs": [dot(c, x + s * r * .88, y - r * .72, r * .46, hair, lw) for s in (-1, 1)]
    if style == "long": rgb(c, hair); rr(c, x - r * 1.12, y - r * .9, r * 2.24, r * 2.4, r * .8); c.fill_preserve(); ink(c, lw); c.stroke()
    dot(c, x, y, r, skin, lw); c.save(); c.arc(x, y, r * 1.02, math.pi * 1.04, TAU - .12); c.curve_to(x + r * .6, y - r * .62, x - r * .5, y - r * .55, x - r * 1.0, y - r * .12); c.close_path(); rgb(c, hair); c.fill_preserve(); ink(c, lw * .8); c.stroke(); c.restore()
    if style == "tuft": [dot(c, x + q * r * .32, y - r * 1.02, r * .28, hair, lw * .7) for q in (-1, 0, 1)]; dot(c, x, y - r * .86, r * .34, hair)
    if face == "zzz": ink(c, lw); [(c.arc(x + s * r * .38, y + r * .02, r * .2, .2, math.pi - .2), c.stroke()) for s in (-1, 1)]; dot(c, x + r * .05, y + r * .5, r * .13, "#7a1d3a"); return
    big = face == "scream"; e = r * (.36 if big else .30)
    for s in (-1, 1): dot(c, x + s * r * .40, y + r * .02, e, "#ffffff", lw); dot(c, x + s * r * .40 + (0 if big else -r * .06), y + r * (.02 if big else .10), e * (.34 if big else .5), INKC)
    if big: rgb(c, "#7a1028"); c.save(); c.translate(x, y + r * .62); c.scale(1, .95); c.arc(0, 0, r * .28, 0, TAU); c.restore(); c.fill_preserve(); ink(c, lw); c.stroke(); dot(c, x, y + r * .76, r * .14, "#ff6f7f")
    else: ink(c, lw); c.move_to(x - r * .2, y + r * .55); c.line_to(x + r * .2, y + r * .55); c.stroke()
    if big:
        for s in (-1, 1): dot(c, x + s * r * 1.28, y + r * .55, r * .30, skin, lw); [(ink(c, lw), c.move_to(x + s * r * 1.28 + (q - 1) * r * .17, y + r * .38), c.line_to(x + s * r * 1.28 + (q - 1) * r * .22, y + r * .12), c.stroke()) for q in range(3)]
KIDS = {0: [(.0, "#8a5230", "#2b1714", "puffs", "scream", "#35b6ff")], 1: [(.02, "#ffd3b0", "#e8571f", "long", "scream", "#3fae5a")], 2: [(-.02, "#ffcfa0", "#5a3a20", "tuft", "zzz", "#a678e8")], 4: [(.0, "#c98352", "#3a1f16", "tuft", "calm", "#ff8a3c")], 5: [(.0, "#ffdcb8", "#26222e", "plain", "calm", "#ff6f91")], 3: [(.0, "#f2ad7c", "#ffd65c", "tuft", "scream", "#c4203a")]}
WX = [-2.98 + .775 * i for i in range(7)]; PX = 400.
def side_tex(flip):
    x0, z1 = -3.2, 2.62
    def f(c, W, H):
        X = (lambda x: (x - x0) * PX) if not flip else (lambda x: W - (x - x0) * PX); Z = lambda z: (z1 - z) * PX
        def box(x, z, w, h, r, col=None, lw=0):
            a = min(X(x), X(x + w)); rr(c, a, Z(z + h), w * PX, h * PX, r * PX)
            if col: rgb(c, col); c.fill_preserve()
            if lw: ink(c, lw * PX); c.stroke_preserve()
        grad(c, 0, 0, 0, H, (0, "#ffd84a"), (.45, "#ffc21c"), (.72, "#fbae0c"), (1, "#e58a08")); c.paint()
        for x in np.arange(-2.6, 3.4, .775): rgb(c, "#e39a10"); c.rectangle(X(x) - 2, Z(1.70), 4, Z(.74) - Z(1.70)); c.fill(); c.set_source_rgba(1, 1, .8, .55); c.rectangle(X(x) + 3, Z(1.70), 3, Z(.74) - Z(1.70)); c.fill()
        for z in (1.70, 1.44, 1.12, .82):       # black rails with a lit top edge and rivets
            h = .062 if z != .82 else .075; rgb(c, NAVY_); c.rectangle(0, Z(z), W, h * PX); c.fill(); c.set_source_rgba(.62, .58, .95, .9); c.rectangle(0, Z(z), W, 4); c.fill(); c.set_source_rgba(.55, .28, 0, .38); c.rectangle(0, Z(z) + h * PX, W, 9); c.fill()
            for i in range(44): dot(c, (i + .5) * W / 44, Z(z) + h * PX * .55, 2.6, "#8d86e0")
        word(c, "RIDGE HILL SCHOOLS", X(-.35), Z(1.215), .20 * PX, "Anton", INKC); word(c, "23", X(-2.95), Z(1.20), .22 * PX, "Anton", INKC); word(c, "23", X(2.25), Z(1.20), .22 * PX, "Anton", INKC)
        for i, x in enumerate(WX if not flip else WX + [2.56]):
            w, h, z = .665, .64, 1.79; box(x, z, w, h, .085, INKC); a = min(X(x + .035), X(x + w - .035)); gw, gh = (w - .07) * PX, (h - .07) * PX; b = Z(z + h - .035); rr(c, a, b, gw, gh, .055 * PX); c.save(); c.clip(); grad(c, 0, b, 0, b + gh, (0, "#fff4bd"), (.55, "#ffdb7a"), (1, "#ffb54a")); c.paint()
            c.set_source_rgba(1, 1, 1, .5); c.rectangle(a, b + gh * .05, gw, gh * .05); c.fill()
            sx = a + gw * (.70 if not flip else .30); rgb(c, "#3a49b8"); rr(c, sx - .17 * PX, b + gh * .60, .34 * PX, gh, .07 * PX); c.fill_preserve(); ink(c, 5); c.stroke()
            for dx, *K in KIDS.get(i, []): kid(c, a + gw * .46 + dx * PX, b + gh * .50, .150 * PX, *K)
            if i == 6 and not flip: word(c, "HELP?", a + gw / 2, b + gh * .62, .17 * PX, "Lilita One", "#ffffff", 9)
            c.set_source_rgba(1, 1, 1, .30); c.move_to(a + gw * .62, b); c.line_to(a + gw * .84, b); c.line_to(a + gw * .48, b + gh); c.line_to(a + gw * .26, b + gh); c.fill(); c.set_source_rgba(1, 1, 1, .22); c.move_to(a + gw * .90, b); c.line_to(a + gw * .97, b); c.line_to(a + gw * .61, b + gh); c.line_to(a + gw * .54, b + gh); c.fill(); c.restore()
            rr(c, a, b, gw, gh, .055 * PX); c.set_source_rgb(*hexc("#8d86e0")); c.set_line_width(4); c.stroke(); c.set_source_rgb(*hexc(INKC)); c.rectangle(a, b + gh * .30, gw, 6); c.fill()
        if not flip:                          # folding door on the kerb side
            box(2.50, .82, .74, 1.62, .07, INKC)
            for q in (0, 1):
                xx = 2.545 + q * .335; box(xx, .88, .31, 1.50, .05); grad(c, 0, Z(2.38), 0, Z(.88), (0, "#c9f4ff"), (.5, "#7fd6f0"), (1, "#3f8fd0")); c.fill_preserve(); c.set_source_rgb(*hexc("#ffc21c")); c.set_line_width(11); c.stroke(); c.set_source_rgba(1, 1, 1, .55); a = X(xx + .05); c.move_to(a + 50, Z(2.3)); c.line_to(a + 78, Z(2.3)); c.line_to(a + 26, Z(1.5)); c.line_to(a, Z(1.5)); c.fill()
        c.set_source_rgba(.45, .16, .05, .22); r = random.Random(5)      # road dirt near the skirt
        for _ in range(140): q = r.random(); c.arc(r.uniform(0, W), H - q * q * 95, r.uniform(2, 9), 0, TAU); c.fill()
    n = f"busS{int(flip)}"; return flat("#ffffff", n, _img(n, int(6.62 * PX), int(1.88 * PX), f))
def rear_tex(c, W, H):
    grad(c, 0, 0, 0, H, (0, "#ffd84a"), (.5, "#ffc21c"), (1, "#e58a08")); c.paint(); rgb(c, NAVY_); [(c.rectangle(0, H * y, W, H * .032), c.fill()) for y in (.50, .64, .82)]
    def win(x, y, w, h): rr(c, x, y, w, h, 18); rgb(c, INKC); c.fill(); rr(c, x + 11, y + 11, w - 22, h - 22, 12); grad(c, 0, y, 0, y + h, (0, "#fff4bd"), (1, "#ffb54a")); c.fill(); c.set_source_rgba(1, 1, 1, .35); c.move_to(x + w * .55, y + 11); c.line_to(x + w * .78, y + 11); c.line_to(x + w * .45, y + h - 11); c.line_to(x + w * .22, y + h - 11); c.fill()
    win(W * .05, H * .13, W * .22, H * .30); win(W * .73, H * .13, W * .22, H * .30); rr(c, W * .32, H * .07, W * .36, H * .90, 20); rgb(c, "#ffcf33"); c.fill_preserve(); ink(c, 9); c.stroke(); win(W * .36, H * .12, W * .28, H * .28); kid(c, W * .5, H * .27, W * .075, "#8a5230", "#2b1714", "plain", "scream", "#4fd08a"); word(c, "EMERGENCY DOOR", W / 2, H * .48, W * .047, "Anton", "#c4203a"); word(c, "23", W / 2, H * .62, W * .12, "Anton", INKC); rgb(c, "#e0342c"); rr(c, W * .60, H * .66, W * .05, H * .10, 8); c.fill_preserve(); ink(c, 6); c.stroke()
    for x in (.15, .85): word(c, "STOP", W * x, H * .60, W * .05, "Anton", INKC)
def build_bus(w, B):
    Y_ = cel("#ffc21a", "#e0860c", shine=.55); D_ = cel(NAVY_, "#15104a", shine=.25); C_ = cel(CHR, "#8f86c8", shine=.9); P_ = lambda n, vf, m, k=1.: prop(n, vf, m, B, k)
    A = np.linspace(0, math.pi / 2, 9); hw = 1.15; side = [(-1.10, .74), (-1.15, .86), (-1.15, 2.20)] + [(-1.15 + .30 * (1 - math.cos(a)), 2.42 + .36 * math.sin(a)) for a in A] + [(-.45, 2.845)]; prof = side + [(-y, z) for y, z in side[::-1]]; prof = prof[::-1]
    P_("body", loft(prof, [(-3.22, .93, .96, 1.8, 0), (-3.17, .98, .99, 1.8, 0), (-3.06, 1, 1, 1.8, 0), (3.30, 1, 1, 1.8, 0), (3.485, 1, 1, 1.8, 0), (3.51, .985, .985, 1.8, -.01), (3.53, .94, .95, 1.8, -.03)]), Y_, 2.2)
    for x in np.arange(-2.6, 3.3, .775): P_("rib", tube([(x, y * 1.003, z * 1.0 + .006) for y, z in prof if z > 2.44], .014, 6), cel("#f0a812", "#c97c08"), 0)
    P_("hat", rbox((.72, .72, .09), (-.9, 0, 2.89), .035), Y_, 1.); P_("hat", rbox((.72, .72, .09), (1.6, 0, 2.89), .035), Y_, 1.); P_("strobe", ellipsoid((.09, .09, .10), (-2.5, 0, 2.90)), flat("#fff6d8", "strb", None, 1.4), 1.)
    card("sd", (-3.10, -1.156, .76), (6.62, 0, 0), (0, 0, 1.88), side_tex(False), B); card("sd", (3.52, 1.156, .76), (-6.62, 0, 0), (0, 0, 1.88), side_tex(True), B)
    for s in (-1, 1): P_("drip", tube([(-3.08, s * 1.165, 2.50), (3.40, s * 1.165, 2.50)], .022, 8), cel("#e8a010", "#b87008"), .6)
    card("rr", (-3.232, 1.02, .78), (0, -2.04, 0), (0, 0, 1.94), flat("#ffffff", "busR", _img("busR", 820, 780, rear_tex)), B)
    for y in (-.94, .94):
        for z, col in ((1.06, "#ff3b3b"), (2.60, "#ff3b3b")): P_("tl", lathe([(.085, 0), (.085, .03), (.06, .05), (.001, .055)], 20), flat(col, "tail", None, 1.25), .8).matrix_local = Matrix.Translation((-3.24, y if z < 2 else y * .78, z)) @ Matrix.Rotation(-math.pi / 2, 4, "Y")
    P_("bmpR", rbox((.20, 2.34, .27), (-3.36, 0, .76), .06), D_, 1.3); P_("tow", tube([(-3.44, -.12, .66), (-3.60, -.10, .64), (-3.62, 0, .64), (-3.60, .10, .64), (-3.44, .12, .66)], .035, 10), C_, .9)
    # nose
    hp = [(-.99, .74), (-1.02, .9), (-1.0, 1.44)] + [(-1.0 + .22 * (1 - math.cos(a)), 1.56 + .22 * math.sin(a)) for a in A] + [(-.3, 1.83)]; hp = (hp + [(-y, z) for y, z in hp[::-1]])[::-1]
    P_("hood", loft(hp, [(3.44, 1, 1.03, .74, 0), (4.3, .97, .96, .74, 0), (4.72, .93, .90, .74, 0), (4.86, .88, .84, .74, 0), (4.90, .80, .76, .76, .02)]), Y_, 2.2)
    P_("hl1", tube([(3.55, 0, 1.895), (4.25, 0, 1.805), (4.74, 0, 1.70)], .022, 8), cel("#e8a010", "#b87008"), .6)
    P_("gr0", rbox((.06, 1.12, .58), (4.895, 0, 1.235), .06), D_, 1.1)
    for z in np.linspace(1.03, 1.44, 6): P_("grs", rbox((.05, 1.00, .034), (4.925, 0, z), .012), C_, .5)
    for s in (-1, 1):
        P_("hlr", lathe([(.155, 0), (.165, .02), (.15, .05), (.128, .05)], 28), C_, 1.).matrix_local = Matrix.Translation((4.87, s * .735, 1.25)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        P_("hl", ellipsoid((.055, .125, .125), (4.915, s * .735, 1.25)), flat("#fffbe0", "hlb", None, 1.5), .5); P_("trn", rbox((.05, .20, .09), (4.89, s * .735, 1.475), .02), flat("#ff8a1f", "trn", None, 1.2), .8)
        a_ = np.linspace(-.05, math.pi + .05, 22)
        for xw, yy in ((3.70, 1.05), (-2.0, 1.14)): V = tube([(xw + .64 * math.cos(a), s * yy, .56 + .64 * math.sin(a)) for a in a_], .055, 10); P_("arch", V, D_, 1.); V = np.array([(xw + q * math.cos(a), s * (yy - .03), .56 + q * math.sin(a)) for q in (.01, .62) for a in a_]); P_("archi", (V, [(i, i + 1, i + 23, i + 22) for i in range(21)]), flat("#151040"), 0)
        P_("mir", tube([(3.50, s * 1.05, 2.30), (3.78, s * 1.42, 2.22), (3.78, s * 1.42, 1.92)], .024, 8), D_, .7); P_("mir", rbox((.07, .22, .40), (3.80, s * 1.42, 2.04), .035), D_, 1.); card("mirg", (3.762, s * 1.42 + .085, 1.88), (0, -.17, 0), (0, 0, .32), flat("#9fe3f7"), B)
        P_("mir2", tube([(4.50, s * .86, 1.58), (4.66, s * 1.06, 1.72), (4.68, s * 1.10, 1.86)], .034, 10), D_, .7); P_("mir2b", ellipsoid((.06, .10, .115), (4.68, s * 1.11, 1.92)), D_, .9); P_("mir2c", ellipsoid((.05, .075, .09), (4.655, s * 1.11, 1.92)), C_, 0)
    def ws(c, W, H):
        rgb(c, INKC); c.paint()
        for k in (0, 1): x = 14 + k * (W / 2 - 4); ww = W / 2 - 24; rr(c, x, 14, ww, H - 28, 26); c.save(); c.clip(); grad(c, 0, 0, 0, H, (0, "#3f7fe0"), (.55, "#8fe2f7"), (1, "#e6fbff")); c.paint(); c.set_source_rgba(1, 1, 1, .5); c.move_to(x + ww * .55, 0); c.line_to(x + ww * .80, 0); c.line_to(x + ww * .40, H); c.line_to(x + ww * .15, H); c.fill(); rgb(c, "#3a49b8"); rr(c, x + ww * .25, H * .55, ww * .5, H, 24); c.fill(); c.restore()
        ink(c, 9); [(c.move_to(W * (.30 + .5 * k), H - 12), c.line_to(W * (.12 + .5 * k), H * .55), c.stroke()) for k in (0, 1)]
    card("ws", (3.552, -.93, 1.90), (0, 1.86, 0), (-.006, 0, .60), flat("#ffffff", "busW", _img("busW", 900, 300, ws)), B)
    def sg(c, W, H): rgb(c, NAVY_); c.paint(); word(c, "SCHOOL BUS", W / 2, H * .80, H * .74, "Anton", "#ffd23a")
    sm = flat("#ffffff", "busG", _img("busG", 760, 130, sg)); P_("capF", rbox((.10, 1.96, .25), (3.49, 0, 2.645), .05), D_, 1.); card("sgF", (3.546, -.52, 2.545), (0, 1.04, 0), (0, 0, .19), sm, B); P_("capS", rbox((1.9, .05, .24), (.1, -1.135, 2.635), .03), D_, .9); card("sgS", (-.72, -1.168, 2.54), (1.64, 0, 0), (0, 0, .20), sm, B); P_("capS", rbox((1.9, .05, .24), (.1, 1.135, 2.635), .03), D_, .9); card("sgS", (.92, 1.168, 2.54), (-1.64, 0, 0), (0, 0, .20), sm, B)
    for s in (-1, 1):
        for y, col, nm in ((.86, "#ff3b3b", "tail"), (.66, "#ffa51f", "amb")): P_("wl", ellipsoid((.035, .075, .075), (3.55, s * y, 2.645)), flat(col, nm, None, 1.25), .6)
    V, F = lathe([(.27, 0), (.27, .03)], 8); P_("stp", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (2.25, 1.19, 1.45), F), flat("#e0342c"), 1.)
    def sgn(c, W, H): rgb(c, "#e0342c"); c.paint(); word(c, "STOP", W / 2, H * .82, H * .78, "Anton", "#ffffff")
    card("stpT", (2.25 + .19, 1.236, 1.36), (-.38, 0, 0), (0, 0, .18), flat("#ffffff", "stpT", _img("stpT", 380, 180, sgn)), B)
    P_("bmpF", rbox((.24, 2.20, .30), (5.00, 0, .80), .08), D_, 1.4); P_("pl", rbox((.03, .42, .17), (5.13, 0, .82), .02), cel("#fff6ea"), .8)
    # wheels
    for x in (-2.0, 3.70):
        for s in (-1, 1):
            q = lambda prof_, seg=32: (lambda V, F: (np.stack([V[:, 0], s * V[:, 2], V[:, 1]], 1) + (x, s * .96, .52), F if s < 0 else [f[::-1] for f in F]))(*lathe(prof_, seg))
            P_("tyre", q([(.30, -.15), (.46, -.155), (.515, -.11), (.525, 0), (.515, .11), (.46, .155), (.33, .15), (.31, .10)]), cel("#2a2460", "#15104a", shine=.2), 1.4); P_("rim", q([(.33, -.10), (.33, .125), (.29, .140), (.26, .09), (.12, .075), (.11, .16), (.001, .17)]), C_, .9)
            for k in range(8): a = TAU * k / 8; P_("lug", ellipsoid((.022, .02, .022), (x + .19 * math.cos(a), s * (.96 + .088), .52 + .19 * math.sin(a))), cel("#8f86c8"), .3)
            for k in range(14): a = TAU * k / 14; P_("trd", rbox((.05, .26, .045), (0, 0, 0), .01), D_, 0).matrix_local = Matrix.Translation((x + .518 * math.cos(a), s * .96, .52 + .518 * math.sin(a))) @ Matrix.Rotation(-a + math.pi / 2, 4, "Y")
    # underneath: frame, axles, shaft, exhaust, tank. Flat underside at z = .59
    def und(c, W, H):
        grad(c, 0, 0, 0, H, (0, "#4b3f97"), (.5, "#5b4fae"), (1, "#4b3f97")); c.paint(); rgb(c, "#332a78"); [(c.rectangle(x, 0, 9, H), c.fill()) for x in range(0, W, 92)]; c.set_source_rgba(1, 1, 1, .10); [(c.rectangle(x + 9, 0, 5, H), c.fill()) for x in range(0, W, 92)]
    U = cel("#3d3490", "#2a2270"); card("und", (-3.15, 1.06, .60), (8.05, 0, 0), (0, -2.12, 0), flat("#ffffff", "busU", _img("busU", 1610, 424, und)), B)
    for s in (-1, 1): P_("sk", rbox((6.5, .05, .17), (.15, s * 1.09, .68), .02), D_, 1.); P_("fr", rbox((7.6, .10, .09), (.8, s * .42, .575), .015), U, .8)
    for x in (-2.0, 3.70): P_("ax", tube([(x, -.82, .52), (x, .82, .52)], .055, 10), C_, .8)
    P_("dif", ellipsoid((.20, .20, .19), (-2.0, 0, .52)), C_, 1.); P_("sh", tube([(-1.9, 0, .52), (3.0, 0, .56)], .045, 10), C_, .7); P_("muf", tube([(-.6, .72, .52), (.7, .72, .52)], .11, 14), C_, .9); P_("tail", tube([(-.6, .72, .52), (-2.9, .74, .54), (-3.5, .74, .50)], .04, 10), C_, .7)
# ---------------------------------------------------------------- truck and crane skins
def truck_skin(E, no):
    def f(c, W, H):
        k = 300.; X = lambda x: (x + 2.50) * k; Z = lambda z: (2.10 - z) * k; grad(c, 0, 0, 0, H, (0, "#ff5a44"), (.5, "#f2331f"), (1, "#c01f35")); c.paint(); c.set_source_rgba(1, 1, 1, .28); c.rectangle(0, 10, W, 14); c.fill(); rgb(c, GOLD_); c.rectangle(0, Z(1.10), W, .15 * k); c.fill(); rgb(c, "#fff6ea"); c.rectangle(0, Z(.93), W, .05 * k); c.fill()
        for i, x in enumerate((-.98, -.20, .62, 1.24)):
            ww = (.70, .74, .54, .58)[i]; rr(c, X(x), Z(1.98), ww * k, .80 * k, 14); rgb(c, INKC); c.fill(); rr(c, X(x) + 7, Z(1.98) + 7, ww * k - 14, .80 * k - 14, 9); grad(c, 0, Z(1.98), 0, Z(1.18), (0, "#f2eefc"), (1, "#a9a0d8")); c.fill()
            if i != 2: [(rgb(c, "#8f86c8"), c.rectangle(X(x) + 9, Z(1.98) + 16 + j * 20, ww * k - 18, 4), c.fill()) for j in range(11)]; rgb(c, INKC); rr(c, X(x) + ww * k * .4, Z(1.26), ww * k * .2, 10, 4); c.fill()
            else:
                for a, b in ((.18, .25), (.5, .25), (.82, .25), (.33, .58), (.67, .58)): dot(c, X(x) + ww * k * a, Z(1.98) + .8 * k * b, 17, "#ffffff", 6); ink(c, 4); c.move_to(X(x) + ww * k * a, Z(1.98) + .8 * k * b); c.rel_line_to(8, -9); c.stroke()
                [dot(c, X(x) + ww * k * a, Z(1.98) + .8 * k * .86, 13, "#ffc62e", 5) for a in (.25, .5, .75)]
        rr(c, X(-2.42), Z(2.02), .92 * k, 1.24 * k, 22); ink(c, 7); c.stroke(); rr(c, X(-2.34), Z(1.96), .76 * k, .56 * k, 18); rgb(c, INKC); c.fill(); rr(c, X(-2.34) + 8, Z(1.96) + 8, .76 * k - 16, .56 * k - 16, 12); grad(c, 0, Z(1.96), 0, Z(1.4), (0, "#4f9df0"), (1, "#d4f7ff")); c.fill(); c.set_source_rgba(1, 1, 1, .55); c.move_to(X(-2.05), Z(1.93)); c.line_to(X(-1.90), Z(1.93)); c.line_to(X(-2.10), Z(1.43)); c.line_to(X(-2.25), Z(1.43)); c.fill()
        rgb(c, CHR); rr(c, X(-1.72), Z(1.30), .16 * k, 15, 6); c.fill_preserve(); ink(c, 5); c.stroke(); word(c, "FIRE", X(-1.95), Z(.96), .17 * k, "Anton", INKC); word(c, "RESCUE  7", X(.45), Z(.965), .16 * k, "Anton", INKC)
    m = flat("#ffffff", "trkS", _img("trkS", 1320, 420, f)); card("ts", (-2.50, -.985, .70), (4.40, 0, 0), (0, 0, 1.40), m, E); card("ts", (-2.50, .985, .70), (4.40, 0, 0), (0, 0, 1.40), m, E)
    def r_(c, W, H):
        grad(c, 0, 0, 0, H, (0, "#ff5a44"), (1, "#c01f35")); c.paint()
        for i in range(-3, 9): rgb(c, ("#ffd23a", "#d8231f")[i % 2]); c.move_to(i * 70, H); c.line_to(i * 70 + 70, H); c.line_to(i * 70 + 170, H * .62); c.line_to(i * 70 + 100, H * .62); c.fill()
        rr(c, W * .18, H * .08, W * .64, H * .46, 14); rgb(c, INKC); c.fill(); rr(c, W * .18 + 8, H * .08 + 8, W * .64 - 16, H * .46 - 16, 9); grad(c, 0, 0, 0, H * .5, (0, "#f2eefc"), (1, "#a9a0d8")); c.fill(); [(rgb(c, "#8f86c8"), c.rectangle(W * .18 + 10, H * .12 + j * 18, W * .64 - 20, 4), c.fill()) for j in range(8)]; [dot(c, W * x, H * .30, 22, "#ff3b3b", 6) for x in (.09, .91)]
    card("tr", (1.915, -.90, .66), (0, 1.80, 0), (0, 0, 1.40), flat("#ffffff", "trkR", _img("trkR", 540, 420, r_)), E); prop("hk", tube([(1.9, 0, .70), (2.06, 0, .72), (2.12, 0, .80), (2.06, 0, .88)], .045, 10), cel(CHR, shine=.8), E, .9)
def crane_skin(C):
    def hz(c, W, H):
        rgb(c, "#ffc21c"); c.paint(); rgb(c, NAVY_)
        for i in range(-2, 24): c.move_to(i * 64, H); c.line_to(i * 64 + 32, H); c.line_to(i * 64 + 32 + H * .7, 0); c.line_to(i * 64 + H * .7, 0); c.fill()
    def nm(c, W, H): grad(c, 0, 0, 0, H, (0, "#ffd84a"), (1, "#f0a010")); c.paint(); word(c, "BIG LIFT", W / 2, H * .80, H * .80, "Anton", INKC)
    hm = flat("#ffffff", "hz", _img("hz", 1200, 90, hz)); nmm = flat("#ffffff", "cnm", _img("cnm", 700, 130, nm))
    for s in (-1, 1):
        a = (lambda x, z: (x, s * 1.108, z)); d = -s; card("hz", a(-1.72 * d, .68), (3.44 * d, 0, 0), (0, 0, .14), hm, C); card("cnm", a(-.95 * d, .90), (1.9 * d, 0, 0), (0, 0, .33), nmm, C)
        for x in np.linspace(-1.45, 1.45, 5): V, F = lathe([(.24, 0), (.24, .03), (.10, .05), (.001, .05)], 22); prop("tw", (np.stack([V[:, 0], s * V[:, 2], V[:, 1]], 1) + (x, s * 1.30, .40), F if s < 0 else [q[::-1] for q in F]), cel(CHR, shine=.6), C, .8)
        for x in np.arange(-1.75, 1.8, .22): prop("tl", rbox((.12, .54, .06), (x, s * 1.05, .83), .015), cel("#3a3288"), C, .5)
    prop("cw", rbox((.7, 1.9, .8), (-1.55, 0, 1.65), .10), cel("#ef3f2c", "#a81f3c", shine=.4), C, 1.5); prop("hl", tube([(-.6, -.5, 2.66), (-.1, -.5, 2.66)], .04, 8), flat("#ffe7a0", "clmp", None, 1.3), C, .8)
# ---------------------------------------------------------------- soft cartoon smoke and light pools
def smoke_mats():
    def f(seed):
        def g(c, W, H):
            r = random.Random(seed); B_ = [(W * .5 + W * .22 * math.cos(a), H * .52 + H * .19 * math.sin(a), W * r.uniform(.15, .21)) for a in np.linspace(0, TAU, 8)[:-1]] + [(W * .5, H * .5, W * .26)]
            for col, dx, dy, k in (("#8f86dc", 0, 0, 1.), ("#b9b2f2", -W * .015, -H * .030, .88), ("#e6e1ff", -W * .035, -H * .065, .62)):
                for x, y, q in B_: gr = cairo.RadialGradient(x + dx, y + dy, q * k * .55, x + dx, y + dy, q * k); R_ = hexc(col); gr.add_color_stop_rgba(0, *R_, 1); gr.add_color_stop_rgba(.72, *R_, .96); gr.add_color_stop_rgba(1, *R_, 0); c.set_source(gr); c.arc(x + dx, y + dy, q * k, 0, TAU); c.fill()
        return g
    L = []
    for i in range(3): m = flat("#ffffff", f"smk{i}", _img(f"smk{i}", 320, 320, f(i + 3)), alpha=True); m.surface_render_method = "BLENDED"; L.append(m)
    return L
