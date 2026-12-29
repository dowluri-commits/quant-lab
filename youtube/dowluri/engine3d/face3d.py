"""Real 3D faces for toon3d.Char: glossy eyeballs, irises, moving eyelids, sculpted brows, lips, teeth, tongue, glasses, moustache.
One mesh per character with a fixed layout; only the points move. Same expression values as the old drawn face (toon3d.FACE0).
face3d.build(CH) after the cast exists."""
import math, numpy as np, bpy
from mathutils.bvhtree import BVHTree
import toon3d as T
PI = math.pi; TAU = 2 * PI
clamp, smooth = T.clamp, T.smooth
def lerp(a, b, k): return a + (b - a) * k
def bez(a, b, c, d, t): u = 1 - t; return a * u**3 + 3 * b * u * u * t + 3 * c * u * t * t + d * t**3
def nrm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def grid(n, m, cn=False, cm=False):
    return [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n if cn else n - 1) for j in range(m if cm else m - 1)]


class Face3:
    def __init__(s, ch):
        st, sh = ch.style, ch.sh; s.ch, s.st, s.key = ch, st, None; s.u = 2 * sh[2] * 1.02 / 1000
        me = ch.head.data; bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        s.gx, s.gz = np.linspace(-.36, .36, 73), np.linspace(-.40, .40, 81); s.Y = np.zeros((73, 81))
        for i, x in enumerate(s.gx):
            for j, z in enumerate(s.gz):
                h = bv.ray_cast((x, -1, z), (0, 1, 0)); s.Y[i, j] = h[0].y if h[0] else .02
        s.V, s.F, s.M, s.C, s.at = [], [], [], [], {}; s.n = 0
        ey, ex, ew, eh = st.get("eye", (482, 160, 116, 138)); s.eye = (ey, ex, ew, eh); s.fr = []
        skin = np.array(st["skin"], float)
        for i, sd in enumerate((-1, 1)):
            c, n = s.surf(np.array([500 + sd * ex]), np.array([float(ey)])); N = nrm(.45 * n[0] + .55 * np.array([0, -1, 0])); U = nrm(np.array([-N[1], N[0], 0.])); W = np.cross(N, U)
            s.fr.append((c[0], N, U, W))
        lid, rim, white = skin * np.array([.90, .84, .82]), skin * np.array([.82, .68, .64]), (.985, .985, .975)
        lip = lerp(skin * np.array([.62, .36, .34]), np.array([.42, .05, .06]), .45); line = np.array((.16, .06, .07)); iris = np.array(st["iris"], float)
        sv, sf = T.ellipsoid(1., seg=36, rings=22); s.sv = np.array(sv)
        for i in (0, 1):
            s.part(f"ball{i}", len(sv), sf, 0, white)
            R = 9; col = np.array([line * .5, line * .5, iris * .55, iris * 1.0, np.minimum(iris * 1.45 + .06, 1), iris * 1.05, iris * .42, iris * .22, iris * .22])
            s.part(f"iris{i}", R * 40, grid(R, 40, cm=True), 1, np.repeat(col, 40, 0))
            for k in (0, 1): s.part(f"glint{i}{k}", 2 * 18, grid(2, 18, cm=True), 3, (1, 1, 1))
            s.part(f"up{i}", 29 * 10, grid(29, 10), 1, lid); s.part(f"lo{i}", 29 * 7, grid(29, 7), 1, lid)
            s.part(f"line{i}", 29 * 8, grid(29, 8, cm=True), 0, line); s.part(f"lol{i}", 29 * 6, grid(29, 6, cm=True), 1, rim)
            s.part(f"ring{i}", 48 * 8, grid(48, 8, True, True), 1, rim); s.part(f"brow{i}", 20 * 12, grid(20, 12, cm=True), 2, np.array(st["brow"]))
            if st.get("lash"):
                for k in (0, 1, 2): s.part(f"lash{i}{k}", 6 * 6, grid(6, 6, cm=True), 0, line)
            s.part(f"dim{i}", 9 * 8, grid(9, 8, cm=True), 1, rim)
        s.part("in", 28 * 7, grid(28, 7), 0, np.tile(np.linspace((.13, .015, .03), (.50, .08, .09), 7), (28, 1)))
        s.part("tongue", len(sv), sf, 0, (.93, .36, .34)); s.part("teeth", 24 * 10, grid(24, 10, cm=True), 0, (1, 1, .975)); s.part("lips", 56 * 10, grid(56, 10, True, True), 0, lip)
        s.part("sweat", 14 * 16, grid(14, 16, cm=True), 0, (.45, .80, 1.))
        s.extra(st.get("face_extra"), ey)
        # mesh
        V = np.zeros((s.n, 3), np.float32); me = bpy.data.meshes.new(ch.name + "_face3"); me.from_pydata(V.tolist(), [], s.F); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.polygons.foreach_set("material_index", s.M)
        C = np.concatenate([np.c_[np.array([T.lin(c) for c in np.clip(q, 0, 1)]), np.ones(len(q))] for q in s.C]).astype(np.float32); at = me.attributes.new("fcol", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", C.ravel())
        for mt in mats(ch): me.materials.append(mt)
        o = bpy.data.objects.new(ch.name + "_face3", me); bpy.context.scene.collection.objects.link(o); o.parent = ch.neck; o["ink"] = 0.; ch.objs.append(o); s.ob, s.P = o, V

    def part(s, name, n, F, m, col):
        s.at[name] = (s.n, s.n + n); s.F += [tuple(int(k) + s.n for k in f) for f in F]; s.M += [m] * len(F); col = np.array(col, float); s.C.append(np.tile(col, (n, 1)) if col.ndim == 1 else col); s.n += n
    def put(s, name, P): a, b = s.at[name]; s.P[a:b] = P
    def hide(s, name): a, b = s.at[name]; s.P[a:b] = (0, .05, 0)
    def hgt(s, x, z):
        fx = np.clip((x - s.gx[0]) / (s.gx[1] - s.gx[0]), 0, 71.999); fz = np.clip((z - s.gz[0]) / (s.gz[1] - s.gz[0]), 0, 79.999); i, j = fx.astype(int), fz.astype(int); a, b = fx - i, fz - j; Y = s.Y
        return (Y[i, j] * (1 - a) + Y[i + 1, j] * a) * (1 - b) + (Y[i, j + 1] * (1 - a) + Y[i + 1, j + 1] * a) * b
    def surf(s, px, py):
        """face units (0..1000) -> point on the head and its outward normal"""
        x, z = (px - 500) * s.u, (500 - py) * s.u; e = .012; y = s.hgt(x, z)
        n = nrm(np.stack([(s.hgt(x + e, z) - s.hgt(x - e, z)) / (2 * e), -np.ones_like(x), (s.hgt(x, z + e) - s.hgt(x, z - e)) / (2 * e)], -1)); return np.stack([x, y, z], -1), n
    @staticmethod
    def pipe(P, N, ra, rb, m, closed=False, off=0.):
        """tube along P; cross-section ra along the surface, rb outwards along N"""
        t = nrm((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); S = nrm(np.cross(t, N)); a = np.arange(m) * TAU / m; ra = np.broadcast_to(ra, len(P)); rb = np.broadcast_to(rb, len(P))
        return ((P + N * off)[:, None] + S[:, None] * (np.cos(a)[None, :, None] * ra[:, None, None]) + N[:, None] * (np.sin(a)[None, :, None] * rb[:, None, None])).reshape(-1, 3)

    def extra(s, fn, ey):
        s.stat = []
        if not fn: return
        w = dict(zip(fn.__code__.co_freevars, [c.cell_contents for c in (fn.__closure__ or ())])); kind = fn.__qualname__.split(".")[0]; u = s.u
        def add(P, r, col, closed=False, m=10, mt=0):
            P = np.array(P, float); n = f"x{len(s.stat)}"; N = np.tile(np.array([0, -1., 0]), (len(P), 1)); r = np.broadcast_to(r, len(P)); s.part(n, len(P) * m, grid(len(P), m, closed, True), mt, col); t = nrm((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); q = np.array([0, -1., .02]); S = nrm(np.cross(t, q)); B = np.cross(S, t); a = np.arange(m) * TAU / m
            s.stat.append((n, (P[:, None] + S[:, None] * (np.cos(a)[None, :, None] * r[:, None, None]) + B[:, None] * (np.sin(a)[None, :, None] * r[:, None, None])).reshape(-1, 3)))
        if kind == "glasses":
            col, r, sq = w.get("col", T.INK), w.get("r", 132), w.get("sq", False); col = np.array(col, float) if sum(col) > .7 else np.array((.10, .09, .16)); y0 = min(f[0][1] for f in s.fr) - .046
            for sd in (-1, 1):
                a = np.linspace(0, TAU, 60, endpoint=False); k = 5. if sq else 2.; ca, sa = np.cos(a), np.sin(a); R = (np.abs(ca)**k + np.abs(sa)**k)**(-1 / k) * r; x = (sd * 160 + R * ca) * u; z = (500 - ey + R * sa * (.92 if sq else 1)) * u
                add(np.stack([x, y0 + .55 * np.maximum(np.abs(x) - .12, 0)**1.5 * 3, z], -1), .0092, col, True)
                xo = sd * (160 + r) * u; yo = y0 + .55 * max(abs(xo) - .12, 0)**1.5 * 3; ze = (500 - ey + 20) * u; xe = sd * s.ch.sh[0] * 1.06; t = np.linspace(0, 1, 9); add(np.stack([lerp(xo, xe, np.minimum(1, t * 1.9)**.6), lerp(yo, .02, t), np.full(9, ze)], -1), .0075, col)
            t = np.linspace(-1, 1, 9); add(np.stack([t * (160 - r + 4) * u, np.full(9, y0 - .006), (500 - ey + 16 + 12 * (1 - t * t)) * u], -1), .0085, col)
        elif kind == "stache":
            col = np.array(T.hexc(w["col"])); t = np.linspace(0, 1, 14)
            for sd in (-1, 1):
                p, n = s.surf(500 + sd * bez(4, 60, 100, 136, t), bez(722., 700, 722, 768, t)); r = .020 * np.sin(PI * np.clip(t * .86 + .10, 0, 1))**.7 * (1 - .45 * t); add(p + n * .010, np.maximum(r, .002), col, m=12, mt=2)

    def update(s, f):
        k = str({a: (round(b, 3) if isinstance(b, float) else tuple(round(x, 3) for x in b) if isinstance(b, tuple) else b) for a, b in f.items()})
        if k == s.key: return
        s.key = k; u, st = s.u, s.st; ey, ex, ew, eh = s.eye; ew, eh = ew * (1 + .10 * f["wide"]), eh * (1 + .14 * f["wide"])
        for n, P in s.stat: s.put(n, P)
        for i, sd in enumerate((-1, 1)):
            C, N, U, W = s.fr[i]; a, b, d = ew * u / .95, eh * u / .95, .060; O = C - N * d * .40; loc = lambda x, z, g: O + U * x[..., None] + W * z[..., None] + N * g[..., None]
            op, tl = f["open"][i], f["tilt"][i] * 26 * T.LID; bl = clamp(op / .30)
            s.put(f"ball{i}", loc(s.sv[:, 0] * a, s.sv[:, 2] * b, -s.sv[:, 1] * d))
            # iris, pupil, highlights: discs lying on the ball
            lx, lz = f["look"][0] * ew * .50 - sd * 6, -f["look"][1] * eh * .48; ir = 60 * (.86 + .14 * f["pupil"]); pu = 31 * f["pupil"]
            def disc(cx, cz, R, m, off):
                th = np.arange(m) * TAU / m; X = (cx + np.outer(R, np.cos(th))) * u; Z = (cz + np.outer(R, np.sin(th))) * u; q = (X / a)**2 + (Z / b)**2; g = np.sqrt(np.minimum(1, .955 / np.maximum(q, 1e-9))); X, Z = X * g, Z * g; q = np.minimum(q, .955); return loc(X, Z, d * np.sqrt(1 - q) + off).reshape(-1, 3)
            s.put(f"iris{i}", disc(lx, lz, np.array([.01, pu, pu + 1.5, lerp(pu, ir, .35), lerp(pu, ir, .62), ir - 9, ir - 6, ir, ir + .5]), 40, .0016 + np.repeat(np.array([.0, .0, 0, .0, 0, 0, 0, 0, -.0014])[:, None], 40, 1)))
            s.put(f"glint{i}0", disc(lx - 17, lz + 21, np.array([.01, 13.]), 18, .0036)); s.put(f"glint{i}1", disc(lx + 15, lz - 17, np.array([.01, 6.5]), 18, .0036))
            # eyelids: shells around the ball
            ph = np.linspace(-1.86, 1.86, 29); xn = np.sin(ph); cf = np.maximum(0, np.cos(ph))**1.3
            vl = -(1 - .68 * f["low"]) if f["low"] > 0 else -1.02; vu = 2 * op - 1 if op < .97 else 1.02 + (op - .97); vu = max(vu, -.42); vl = lerp(-.44, vl, bl) if bl < 1 else vl
            eu = np.clip(vu - (sd * tl * xn) / eh + (lerp(-.30, .10 * (op - .3) / .7, bl)) * cf - .06 * xn**2 * bl, -1, 1); el = np.clip(vl + (lerp(-.30, .10, bl)) * cf * (1 if vl > -1 else 0), -1, 1); el = np.minimum(el, eu); hid = vu >= 1.02
            def shell(e0, e1, m, k):
                l0, l1 = np.arcsin(e0), np.arcsin(e1); la = l0[:, None] + (l1 - l0)[:, None] * np.linspace(0, 1, m)[None]; return loc(a * k * np.cos(la) * np.sin(ph)[:, None], b * k * np.sin(la), (d + .010) * np.cos(la) * np.cos(ph)[:, None]).reshape(-1, 3)
            top = np.ones(29)
            if hid: s.hide(f"up{i}"); s.hide(f"line{i}")
            else:
                s.put(f"up{i}", shell(eu, top, 10, 1.045)); E = shell(eu, top, 2, 1.055).reshape(29, 2, 3)[:, 0]; tp = np.clip(1.45 * np.cos(ph * .80), .12, 1); G = nrm(E - O); s.put(f"line{i}", s.pipe(E, G, .0060 * tp, .0050 * tp, 8))
            if f["low"] <= 0 and bl >= 1: s.hide(f"lo{i}"); s.hide(f"lol{i}")
            else: s.put(f"lo{i}", shell(-top, el, 7, 1.035)); E = shell(el, top, 2, 1.045).reshape(29, 2, 3)[:, 0]; G = nrm(E - O); s.put(f"lol{i}", s.pipe(E, G, .0040 * np.clip(1.4 * np.cos(ph * .8), .1, 1), .0035, 6))
            th = np.arange(48) * TAU / 48; p, n = s.surf(500 + sd * ex + ew * 1.03 * np.cos(th), ey - eh * 1.03 * np.sin(th)); s.put(f"ring{i}", s.pipe(p, n, .0062, .0066, 8, True))
            if st.get("lash"):
                for j, q in enumerate((.55, .85, 1.15)):
                    q = q * sd; e = np.interp(q, ph, eu if not hid else np.full(29, .72)); la = math.asin(e) ; B0 = loc(np.array(a * 1.06 * math.cos(la) * math.sin(q)), np.array(b * 1.06 * e), np.array((d + .010) * math.cos(la) * math.cos(q))); D = nrm(N * .55 + U * sd * (.35 + .25 * j) + W * (.75 - .25 * j)); t = np.linspace(0, 1, 6)[:, None]; P = B0 + D * t * .034 + W * t**2 * .010; s.put(f"lash{i}{j}", s.pipe(P, np.tile(N, (6, 1)), .0050 * (1 - t[:, 0] * .92), .0045 * (1 - t[:, 0] * .92), 6))
            # brow
            by, bt = ey - eh - 24 - f["brow"][i] * 46, f["tilt"][i] * 46; bw, tk = st.get("browlen", 104), st.get("browth", 30); cx = 500 + sd * ex; x0, x1 = cx - sd * bw * .92, cx + sd * bw; y0, y1 = by + bt, by - bt * .55 + 10; ar = 26 + 14 * f["brow"][i]; t = np.linspace(0, 1, 20); A = bez(x0, x0 + (x1 - x0) * .35, x0 + (x1 - x0) * .7, x1, t)
            hi, lo = bez(y0 - tk * .5, y0 - ar - tk * .55, y1 - ar - tk * .3, y1, t), bez(y0 + tk * .55, y0 - ar + tk * .7, y1 - ar + tk * .55, y1, t); p, n = s.surf(A, (hi + lo) / 2); h = np.maximum((lo - hi) / 2 * u, .0012); e = np.clip(np.minimum(t * 9, 1), .25, 1)**.5
            s.put(f"brow{i}", s.pipe(p, n, h * e, (.007 + h * .62) * e, 12, off=.002))
        # mouth
        mx, my, w, o, sm = 500 + 6 * f["look"][0], st.get("my", 790), 84 * f["mw"], f["mo"], f["smile"]; t = np.linspace(0, 1, 28); k = smooth(clamp(o / .14)); sk = 22 if f["mouth"] == "smirk" else 0
        X = bez(mx - w, mx - w * .45, mx + w * .45, mx + w, t); Yc = my + 11 * np.sin(t * TAU * 2) * np.sin(PI * t)**.4 if f["mouth"] == "wavy" else bez(my - 26 * sm + sk * .7, my + 24 * sm + sk * .4, my + 24 * sm, my - 26 * sm - sk, t)
        h = 14 + 92 * o; Xu = bez(mx - w, mx - w * .5, mx + w * .5, mx + w, t); Yu = bez(my - 16 * sm, my - h * .30 + 12 * sm, my - h * .30 + 12 * sm, my - 16 * sm, t); Xl = bez(mx - w, mx - w * .92, mx + w * .92, mx + w, t); Yl = bez(my - 16 * sm, my + h * 1.05, my + h * 1.05, my - 16 * sm, t)
        ux, uy, wx, wy = lerp(X, Xu, k), lerp(Yc, Yu, k), lerp(X, Xl, k), lerp(Yc, Yl, k); lx, ly = np.r_[ux, wx[::-1]], np.r_[uy, wy[::-1]]
        LX, LY = lx + 0, ly + np.r_[np.full(28, -3.), np.full(28, 3.)] * np.r_[np.sin(PI * t), np.sin(PI * t)]; p, n = s.surf(LX, LY); r = (.0030 + .0050 * np.r_[np.sin(PI * t), np.sin(PI * t)]**.45) * (1 + .30 * k * np.r_[np.sin(PI * t) * .6, np.sin(PI * t)]); s.put("lips", s.pipe(p, n, r, r * 1.05, 10, True, off=.001))
        if k < .02: s.hide("in"); s.hide("teeth"); s.hide("tongue")
        else:
            v = np.linspace(0, 1, 7); p, n = s.surf(ux[:, None] * (1 - v) + wx[:, None] * v, uy[:, None] * (1 - v) + wy[:, None] * v); s.put("in", (p + n * .0022).reshape(-1, 3))
            t2 = np.linspace(.07, .93, 24); top_ = np.interp(t2, t, uy); xx = np.interp(t2, t, ux); th = min(24, h * .27) * k; e = np.sin(PI * np.linspace(.03, .97, 24))**.35; p, n = s.surf(xx, top_ + th * .5); s.put("teeth", s.pipe(p, n, th * .55 * u * e, .0065 * e * k, 10, off=.003))
            p, n = s.surf(np.array([mx]), np.array([my + h * .60])); q = s.sv; s.put("tongue", p[0] + q[:, :1] * np.array([w * .54 * u, 0, 0]) + q[:, 2:] * np.array([0, 0, h * .185 * u]) + n[0] * (q[:, 1:2] * -.010 * k + .003))
        for i, sd in enumerate((-1, 1)):
            q = smooth(clamp((sm - .18) / .25)); q = max(q, 1.) if f["mouth"] == "smirk" and sd == 1 else q
            if q < .05: s.hide(f"dim{i}"); continue
            a = np.linspace(-1.0, .95, 9); X1 = mx + sd * (w + 5 + 20 * np.cos(a)); Y1 = my - (26 if k < .5 else 16) * sm - (sk if sd == 1 else -sk * .7) + 20 * np.sin(a); p, n = s.surf(X1, Y1); r = .0050 * np.sin(PI * np.linspace(.06, .94, 9)) * q; s.put(f"dim{i}", s.pipe(p, n, r, r, 8))
        if f["sweat"] > 0:
            yy = 390 + 170 * f["sweat"]; p, n = s.surf(np.array([806.]), np.array([yy])); n = nrm(n[0] * .5 + np.array([0, -1, 0]) * .5); v = np.linspace(0, 1, 14); r = np.sin(PI * v**.62) * .0235 * min(1, f["sweat"] * 6); r[0] = r[-1] = 1e-4; a = np.arange(16) * TAU / 16; z = (-.036 + .078 * v**1.1) * min(1, f["sweat"] * 6); U = nrm(np.array([-n[1], n[0], 0.]))
            s.put("sweat", (p[0] + n * .010 + U * (r[:, None] * np.cos(a))[..., None] + n * (r[:, None] * np.sin(a) * .75)[..., None] + np.array([0, 0, 1.]) * np.broadcast_to(z[:, None], (14, 16))[..., None]).reshape(-1, 3))
        else: s.hide("sweat")
        me = s.ob.data; me.vertices.foreach_set("co", np.nan_to_num(s.P).ravel()); me.update()
        b = round(f["blush"], 1)
        if b != getattr(s, "bl", None): s.bl = b; paint(s, b)


def paint(s, blush):
    """only soft colour stays in the skin: cheeks and the shade around the eye sockets"""
    import cairo
    c, S, st = s.ch.fc, s.ch.fres, s.st; c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore(); c.save(); c.scale(S / 1000, S / 1000); ey, ex, ew, eh = s.eye
    for sd in (-1, 1):
        c.save(); c.translate(500 + sd * ex, ey + 6); c.scale(ew * 1.42, eh * 1.36); g = cairo.RadialGradient(0, 0, .66, 0, 0, 1); q = [x * k for x, k in zip(st["skin"], (.56, .36, .34))]; g.add_color_stop_rgba(0, *q, .36); g.add_color_stop_rgba(1, *q, 0); c.set_source(g); c.arc(0, 0, 1, 0, TAU); c.fill(); c.restore()
        if blush > 0: g = cairo.RadialGradient(500 + sd * 252, 645, 5, 500 + sd * 252, 645, 104); q = st.get("blush", (.93, .30, .24)); g.add_color_stop_rgba(0, *q, .46 * blush); g.add_color_stop_rgba(1, *q, 0); c.set_source(g); c.arc(500 + sd * 252, 645, 104, 0, TAU); c.fill()
    c.restore(); T.surf_to_image("", s.ch.fs, s.ch.fimg)


_M = {}
def mats(ch):
    if _M: return [_M[k] for k in ("gloss", "skin", "hair", "glint")]
    for k in ("gloss", "skin", "hair", "glint"):
        m = bpy.data.materials.new("f3_" + k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "fcol"
        if k == "glint": b = nt.nodes.new("ShaderNodeEmission"); b.inputs["Strength"].default_value = 1.05; nt.links.new(at.outputs["Color"], b.inputs[0])
        elif k == "gloss": b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = .13; b.inputs["Specular IOR Level"].default_value = .16; nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
        else: b = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(at.outputs["Color"], b.inputs[0])
        nt.links.new(b.outputs[0], out.inputs[0]); _M[k] = m
    return [_M[k] for k in ("gloss", "skin", "hair", "glint")]


def build(CH, line=.60):
    """give the whole cast 3D faces and thin their outlines"""
    for ch in CH.values():
        if getattr(ch, "f3", None): continue
        ch.f3 = Face3(ch); ch.ink *= line; ch.f3.update(T.FACE0)
        for o in ch.objs:
            if "ink" in o.modifiers: o.modifiers["ink"].thickness *= line
