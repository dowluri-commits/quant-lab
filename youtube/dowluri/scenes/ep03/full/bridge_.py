"""the bridge at night, the bus interior, the costume truck"""
from places import *
from core import _img
@place("night", "bridge", "#1e2390")
def night_(w):
    N = bridge(); w.N = N; G.X = X0; G.reset += N.rope + N.rail + N.chk + [N.pr, N.pb, N.mic, N.ph]; G.reset += N.smk; w.g = goose_obj(); w.phv = None
    # costume truck: open at the back (+X side faces away); origin on the road, nose to -X
    E_ = empty("ctr"); w.ct = E_; G.reset.append(E_); P_ = cel("#ff4f8a", "#a81f6a"); [prop("a", rbox(s_, c_, .05), P_, E_, 1.6, False) for s_, c_ in (((3.0, .08, 2.1), (0, 1.0, 1.75)), ((3.0, .08, 2.1), (0, -1.0, 1.75)), ((.08, 2.0, 2.1), (-1.5, 0, 1.75)), ((3.1, 2.1, .08), (0, 0, 2.82)))]; prop("a5", rbox((3.1, 2.1, .14), (0, 0, .68), .03), cel("#20264a"), E_, 1.2, False); prop("a6", clay("a6", [rbox((1.3, 1.9, 1.5), (-2.2, 0, 1.25), .2)], .03, 4, .5), cel("#ffcf33", "#d98a1c"), E_, 1.7); prop("a7", rbox((.05, 1.5, .6), (-2.86, 0, 1.6), .05), flat("#bdf3ff", "wsh"), E_, 1.)
    for q in (-1, 1):
        for x in (-2.1, 1.0): V, F_ = lathe([(.06, -.14), (.38, -.14), (.42, -.07), (.42, .07), (.38, .14), (.06, .14)], 28); prop("wh", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .88, .42), F_), cel("#1d1b45"), E_, 1.2); V, F_ = lathe([(0, -.16), (.2, -.16), (.2, .16), (0, .16)], 20); prop("wc", (np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + (x, q * .88, .42), F_), cel("#ffcf33"), E_, .6)
    def cs(c, W_, H_): rgb(c, "#ff4f8a"); c.paint(); word(c, "COSTUMES", W_ / 2, H_ * .50, H_ * .29, "Lilita One", "#ffffff", H_ * .04); word(c, "ALL SIZES (almost)", W_ / 2, H_ * .80, H_ * .19, "Gochi Hand", "#ffe27a"); [dot(c, W_ * x, H_ * .08, H_ * .04, "#ffe27a") for x in np.linspace(.04, .96, 16)]
    m = tex("cst", 1200, 760, cs)
    for q in (-1, 1): o = quadobj("cs", 2.86, 1.81, m, 0, E_); o.location = (0, q * 1.045, 1.76); o.rotation_euler = (math.pi / 2, 0, 0 if q < 0 else math.pi)
    # its inside, seen from behind: a small warm closet with a rail
    I = empty("cin"); w.ci = I; G.reset.append(I); [prop("i", vf, m_, I, k, False) for vf, m_, k in ((rbox((.06, 2.6, 2.6), (-1.6, 0, 1.3), .01), cel("#c4385f", "#7a1f4f"), .8), (rbox((3.2, .06, 2.6), (0, 1.3, 1.3), .01), cel("#e0507a", "#8f2a5a"), .8), (rbox((3.2, .06, 2.6), (0, -1.3, 1.3), .01), cel("#e0507a", "#8f2a5a"), .8), (rbox((3.2, 2.6, .06), (0, 0, 0), .01), cel("#8a4426", "#4f2430"), .8), (rbox((3.2, 2.6, .06), (0, 0, 2.62), .01), cel("#c4385f"), .8))]; prop("ir", tube([(-.9, -1.25, 2.1), (-.9, 1.25, 2.1)], .03, 10), cel("#dfe5f2"), I, .8)
    bs = empty("bsu"); w.bs = bs; G.reset.append(bs); k_ = Kid.__new__(Kid); hb = banana_hair("hb"); [prop("bh", me, cel(c_ or "#ffdc2e", "#e39a12" if not c_ or c_ == "#ffdc2e" else None), bs, 1.).__setattr__("location", (0, 0, 1.40)) for me, c_ in hb]; prop("bb", clay("hbb", [ellipsoid((.245, .17, .40), (0, .01, .80)), tube([(0, .02, .46), (0, .01, .60)], [.13, .20], 24)], .0125, 8, .4), cel("#ffdc2e", "#e39a12"), bs, 1.)
    for i, a in enumerate((-.62, .62, -1.75, 1.75, 3.14)): a_ = -math.pi / 2 + a; u = np.linspace(0, 1, 12); prop("bpl", tube([(math.cos(a_) * r_, math.sin(a_) * r_ * .8, z_) for r_, z_ in zip(.13 + .20 * np.sin(u * 1.45), 1.12 + .05 * np.sin(u * 3) - .22 * u ** 2)], .012 + .05 * np.sin(np.clip(u + .18, 0, 1) * math.pi) ** .7, 12), cel("#fff3b8", "#e8c060"), bs, .9)
    prop("hk", tube([(0, 0, 1.95), (0, 0, 2.06), (.05, 0, 2.11), (.09, 0, 2.06)], .012, 8), cel("#dfe5f2"), bs, .5); w.hang = [prop(f"hg{i}", tube([(0, -.03 * i, 2.0), (.0, -.15, 1.9), (0, .15, 1.9), (0, 0, 2.0)], .012, 6), cel("#dfe5f2"), None, .4) for i in range(5)]; G.reset += w.hang
    # portable toilet: origin at floor centre, door on -X side hinged at +Y
    O_ = empty("toi"); w.to = O_; G.reset.append(O_); B_ = cel("#14b8b0", "#0d6f8a"); [prop("t", rbox(s_, c_, .04), m_, O_, 1.4, False) for s_, c_, m_ in (((1.3, .08, 2.2), (0, .62, 1.22), B_), ((1.3, .08, 2.2), (0, -.62, 1.22), B_), ((.08, 1.3, 2.2), (.62, 0, 1.22), B_), ((1.42, 1.42, .12), (0, 0, .07), cel("#20264a")), ((1.46, 1.46, .16), (0, 0, 2.40), cel("#ffffff", "#b9c4ea")), ((1.1, 1.1, .12), (0, 0, 2.52), cel("#ffffff", "#b9c4ea")), ((.02, 1.16, 2.1), (.56, 0, 1.2), cel("#0d5a78", "#08344f")), ((.55, 1.1, .5), (.32, 0, .38), cel("#ffffff", "#b9c4ea")))]
    D_ = empty("tdo"); w.td = D_; D_.parent = O_; D_.location = (-.64, .60, 0); prop("td", rbox((.07, 1.20, 2.08), (0, -.60, 1.20), .03), cel("#17cfc2", "#0f8296"), D_, 1.4, False); prop("tk", rbox((.05, .07, .18), (-.06, -1.08, 1.15), .015), cel("#ffcf33"), D_, .8, False); [prop("tv", rbox((.02, .5, .03), (-.04, -.60, 1.95 - .08 * k), .005), cel("#0d6f8a"), D_, .4, False) for k in range(3)]
    def occ(c, W_, H_): c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); dot(c, W_ / 2, H_ / 2, W_ * .44, "#ffffff", W_ * .04); dot(c, W_ / 2, H_ * .30, W_ * .08, INKC); c.move_to(W_ * .34, H_ * .44); c.line_to(W_ * .66, H_ * .44); c.line_to(W_ * .58, H_ * .80); c.line_to(W_ * .42, H_ * .80); c.close_path(); rgb(c, INKC); c.fill()
    o = quadobj("toc", .42, .42, tex("toc", 200, 200, occ, 1, True), 0, D_); o.location = (-.045, -.60, 1.55); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    w.cone = handprop("cne", [(lathe([(.20, 0), (.20, .03), (.15, .04), (.045, .46), (.03, .47)], 20), cel("#ff6a2a"), 1.), (lathe([(.1245, .17), (.0915, .30)], 24), cel("#fff6ea"), 0)]); w.peel = handprop("pel", [(clay("pel", [tube([(0, 0, .035), (.10 * math.cos(a), .10 * math.sin(a), .030), (.19 * math.cos(a), .19 * math.sin(a), .008)], [.035, .030, .008], 10) for a in (.2, 1.8, 3.3, 4.9)] + [tube([(0, 0, .03), (0, .0, .10)], [.03, .014], 10)], .008, 3, .4), cel("#ffdc2e", "#e39a12"), .7)])
    w.hose = prop("hos", (np.zeros((40 * 10, 3)), [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(39) for j in range(10)]), cel("#ff5a3a", "#a82a3f"), None, .9); w.noz = handprop("nz", [(lathe([(.045, 0), (.05, .10), (.035, .24), (.045, .27), (.03, .27)], 16), cel("#ffcf33", "#c9801a"), .8)]); G.reset.append(w.hose); w.jet = [prop("jt", ellipsoid(1., seg=12, rings=8), cel("#7fe0ff", "#3fa8f0"), None, .5) for _ in range(34)]; G.reset += w.jet
    w.fe = [prop("fe", clay("fe", [ellipsoid((.018, .06, .007), (0, 0, 0))], .006, 2, .5), cel("#ffffff", "#b9c4ea"), None, .5) for _ in range(8)]; G.reset += w.fe; G.crowd["b"] = crowd_build("bc", [(X0 - 9.5 - .78 * i + .2 * math.sin(j * 5), -3.4 + .85 * j, 0, 84 + 10 * math.sin(i + j)) for i in range(5) for j in range(9)], 17, 5); w.jk = None
    w.taxis = [car_obj(f"tx{i}", c_) for i, c_ in enumerate(("#ffcf33", "#ff5a3a", "#14b0a4", "#ffcf33"))]; w.nb = notebook(); w.pc_ = pencil_(); w.ckd = None
    w.bub = None
    def pre(G_):
        N.bus.scale = (1, 1, 1); rig0()
        for i, o in enumerate(N.beams): o.rotation_euler = (math.pi / 2, .35 * math.sin(G.T * .9 + i * 1.9), 0)
        for o in N.hg: o.scale = (1,) * 3
        N.near.hide_render = False; G.boards += N.bb + N.hg + [g for q in N.tg for g in q]
    w.pre = pre
NN = lambda x, y=0., z=0.: (X0 + x, y, z)
def rig0():
    N = G.w.N; [setattr(o, "location", (0, -400, 0)) for o in N.tr + [g for q in N.tg for g in q] + [N.crane] + N.hg + [N.bus]]
def rig(tilt=15., z=0., x=0., tr=None, cr=None, rope=0, by=0., lanes=(-3.3, -1.0, 1.3), byaw=-18., yaw=0., hl=True):
    """bus, trucks (tr = x of the row, None = absent), crane (x, y, z, lift angle)"""
    N = G.w.N; w = G.w; T_ = G.T; R = math.radians(tilt); M = Matrix.Translation(NN(x, by, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(R, 4, "Y"); N.bus.location = NN(x, by, z); N.bus.rotation_euler = M.to_3x3().to_euler(); ox = (.8, 0, 1.2); w.M = M
    if tr is not None:
        for i, o in enumerate(N.tr): y = lanes[i]; o.location = NN(tr - ox[i], y, 0); o.rotation_euler = (0, 0, 0); f = math.sin(T_ * 14 + i * 2) > 0; N.tg[i][0].location = NN(tr - ox[i] - 1.85, y - .4, 2.5); N.tg[i][1].location = NN(tr - ox[i] - 1.85, y + .4, 2.5); N.tg[i][0].scale = (1.,) * 3 if f else (.01,) * 3; N.tg[i][1].scale = (.01,) * 3 if f else (1.,) * 3
        f = math.sin(T_ * 14) > 0; N.pr.location = NN(tr + .6, -1.2, .016) if f else (0, -400, 0); N.pb.location = (0, -400, 0) if f else NN(tr + 1.2, 1.0, .016)
    if cr: N.crane.location = NN(*cr[:3]); N.crane.rotation_euler = (0, 0, 0); N.boom.rotation_euler = (0, -math.radians(cr[3]), math.radians(byaw))
    if hl:
        for o, y in zip(N.hg, (-.75, .75)): o.location = M @ Vector((5.15, y, 1.25))
    tail = lambda y, zz=.76: M @ Vector((-3.46, y, zz))
    if cr: w.tip = Matrix.Translation(NN(cr[0] + .2, cr[1], cr[2] + 1.5)) @ Matrix.Rotation(math.radians(byaw), 4, "Z") @ Matrix.Rotation(-math.radians(cr[3]), 4, "Y") @ Vector((7.2, 0, -.15))
    if tr is not None:
        w.ro = [(NN(tr - ox[i] + 2.10, lanes[i], .80), tuple(tail((-.7, 0, .7)[i]))) for i in range(3)]
        if rope: [span(N.rope[i], *w.ro[i]) for i in range(3) if rope >> i & 1]
    return M, tail
def onrope(i, x): a, b = (Vector(v) for v in G.w.ro[i]); f = (X0 + x - a.x) / (b.x - a.x); return a.lerp(b, f)
def hose_path(pts, r=.06):
    P_ = np.array(pts, float); P_[:, 0] += G.X; u = np.linspace(0, len(P_) - 1, 40); i = np.clip(u.astype(int), 0, len(P_) - 2); f = (u - i)[:, None]; A = P_[np.maximum(i - 1, 0)]; B = P_[i]; C_ = P_[i + 1]; D = P_[np.minimum(i + 2, len(P_) - 1)]; Q_ = .5 * (2 * B + (C_ - A) * f + (2 * A - 5 * B + 4 * C_ - D) * f ** 2 + (3 * B - A - 3 * C_ + D) * f ** 3); V = tube(Q_, r, 10)[0]; o = G.w.hose
    V = np.array(V)[:400]; o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update(); o.location = (0, 0, 0)
def water_jet(a, b, t_, drop=.25):
    for i, o in enumerate(G.w.jet): u = (i / len(G.w.jet) + G.T * 2.6) % 1; p_ = Vector(a).lerp(Vector(b), u); p_.z -= drop * 4 * u * (u - 1) * -1 * 0 + drop * u * u; s_ = .05 + .11 * u; o.location = XY(p_ + Vector((.05 * math.sin(i * 5 + G.T * 30) * u, .09 * math.sin(i * 3.1 + G.T * 25) * u, .09 * math.cos(i * 4.3 + G.T * 27) * u))); o.scale = (s_ * 1.5, s_, s_) if t_ else (.001,) * 3
@place("chess", "chess", "#1e2390")
def chess_(w):
    w.C = chess(); G.X = XC; w.g = None; G.crowd["s"] = crowd_build("sc", [(XC + x, y, -.18, a) for x, y, a in ((-2.25, .55, 75), (-1.62, .95, 20), (1.62, .95, -20), (2.25, .55, -75), (-1.75, -.55, 60), (1.80, -.50, -60))], 19, 6, scream=True)
    w.tro = handprop("tro", [(lathe([(.07, 0), (.07, .05), (.02, .07), (.02, .12), (.06, .16), (.085, .25), (.08, .26), (.055, .18), (0, .17)], 28), cel("#ffcf33", "#d98a1c"), .8), (join([tube([(q * .075, 0, .23), (q * .13, 0, .22), (q * .12, 0, .16), (q * .05, 0, .15)], .010, 8) for q in (-1, 1)]), cel("#ffcf33", "#d98a1c"), .6)])
    w.whl = handprop("whl", [(tube([(.24 * math.cos(a), 0, .24 * math.sin(a)) for a in np.linspace(0, TAU, 33)], .026, 10), cel("#20264a"), .8), (join([tube([(0, 0, 0), (.24 * math.cos(a), 0, .24 * math.sin(a))], .018, 8) for a in (.5, 2.64, 4.71)]), cel("#20264a"), .6), (ellipsoid((.07, .03, .07), (0, -.01, 0)), cel("#e0342c"), .7)])
    def pre(G_): w.C.t.location = (XC, .28, 0)
    w.pre = pre
