"""cel: clean two-tone cartoon look. Plain round heads with a drawn face (flat shapes laid on the head), even ink
lines, soft sunny sets with baked corner shading. Builds on toon3d's mesh tools."""
import math, sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import toon3d as T
from toon3d import clamp, lerp, smooth, back, key, wob, hexc, lin, ellipsoid, tube, lathe, rbox, join, to_mesh, clay, add, head_mesh, locks, aim, Static, TAU
T.INK = (0.085, 0.045, 0.085)
INKC = "#2a1626"
RX, RY, RZ = .300, .285, .292
SH = (RX, RY, RZ, 2.0, 0.0)
H = lambda c: hexc(c) if isinstance(c, str) else c
mix = lambda a, b, p: tuple(x + (y - x) * p for x, y in zip(H(a), H(b)))
_M = {}


def _img(name, w, h, fn):
    s, c = T.canvas(w, h); fn(c, w, h); return T.surf_to_image(name, s)


def key_group():
    g = bpy.data.node_groups.get("KEY")
    if g: return g
    g = bpy.data.node_groups.new("KEY", "ShaderNodeTree"); g.interface.new_socket("v", in_out="OUTPUT", socket_type="NodeSocketVector"); c = g.nodes.new("ShaderNodeCombineXYZ"); c.name = "K"; o = g.nodes.new("NodeGroupOutput"); g.links.new(c.outputs[0], o.inputs[0]); return g


def key_light(cam, side=-.55, up=.72, front=.62):
    """characters are always lit from the upper side of the camera, so faces stay clean and bright"""
    m = cam.matrix_world.to_3x3(); v = (m @ Vector((side, up, front))).normalized(); c = key_group().nodes["K"]
    for i in range(3): c.inputs[i].default_value = v[i]


def cel(col, shade=None, name=None, tex=None, shine=0.):
    """flat light tone + flat shadow tone"""
    k = ("c", name or str(col), str(shade), shine)
    if k in _M: return _M[k]
    m = bpy.data.materials.new("cel" + str(len(_M))); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    c = H(col); sh = H(shade) if shade else tuple(x * y for x, y in zip(c, (.70, .62, .76)))
    g = N("ShaderNodeNewGeometry"); kg = N("ShaderNodeGroup"); kg.node_tree = key_group(); b = N("ShaderNodeVectorMath"); b.operation = "DOT_PRODUCT"; L(g.outputs["Normal"], b.inputs[0]); L(kg.outputs[0], b.inputs[1])
    r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = .02; r.inputs[2].default_value = .10; L(b.outputs["Value"], r.inputs[0])
    x = N("ShaderNodeMix"); x.data_type = "RGBA"; L(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*lin(sh), 1); x.inputs[7].default_value = (*lin(c), 1)
    if tex:
        ti = N("ShaderNodeTexImage"); ti.image = tex; L(ti.outputs[0], x.inputs[7]); q = N("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[0].default_value = 1
        L(ti.outputs[0], q.inputs[6]); q.inputs[7].default_value = (.47, .36, .55, 1); L(q.outputs[2], x.inputs[6])
    def rng(src, a, b_, lo, hi): q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = a, b_, lo, hi; L(src, q.inputs[0]); return q.outputs[0]
    def mth(op, a, b_): q = N("ShaderNodeMath"); q.operation = op; L(a, q.inputs[0]); (L(b_, q.inputs[1]) if hasattr(b_, "node") else setattr(q.inputs[1], "default_value", b_)); return q.outputs[0]
    dot = b.outputs["Value"]; gr = N("ShaderNodeMix"); gr.data_type = "RGBA"; gr.blend_type = "MULTIPLY"; gr.inputs[0].default_value = 1; L(x.outputs[2], gr.inputs[6]); gv = rng(dot, -.9, 1., .80, 1.07); cc = N("ShaderNodeCombineColor"); [L(gv, cc.inputs[i]) for i in range(3)]; L(cc.outputs[0], gr.inputs[7])
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; rim = mth("MULTIPLY", rng(lw.outputs["Facing"], .70, .80, 0, 1), rng(dot, -.25, -.45, 0, .42)); ad = N("ShaderNodeMix"); ad.data_type = "RGBA"; L(rim, ad.inputs[0]); L(gr.outputs[2], ad.inputs[6]); ad.inputs[7].default_value = (*lin(mix(c, "#ffe2b0", .55)), 1); fin = ad
    if shine:
        sp = rng(dot, .84, .90, 0, shine); a2 = N("ShaderNodeMix"); a2.data_type = "RGBA"; L(sp, a2.inputs[0]); L(ad.outputs[2], a2.inputs[6]); a2.inputs[7].default_value = (*lin(mix(c, "#ffffff", .55)), 1); fin = a2
    e = N("ShaderNodeEmission"); L(fin.outputs[2], e.inputs[0]); o = N("ShaderNodeOutputMaterial"); L(e.outputs[0], o.inputs[0]); _M[k] = m
    return m


def flat(col, name=None, tex=None, k=1., alpha=False):
    kk = ("f", name or str(col), k)
    if kk in _M: return _M[kk]
    m = bpy.data.materials.new("flat" + str(len(_M))); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*lin(H(col)), 1); e.inputs[1].default_value = k; out = e.outputs[0]
    if tex:
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = tex; nt.links.new(ti.outputs[0], e.inputs[0])
        if alpha:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ti.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); out = mx.outputs[0]
    nt.links.new(out, o.inputs[0]); _M[kk] = m
    return m


def soft(col, name=None, tex=None, spec=0.):
    """set surfaces: smooth light, tinted shadow, corner shading from the 'ao' colour layer"""
    k = ("s", name or str(col), spec)
    if k in _M: return _M[k]
    m = bpy.data.materials.new("soft" + str(len(_M))); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    a = N("ShaderNodeVertexColor"); a.layer_name = "ao"; c2 = N("ShaderNodeMix"); c2.data_type = "RGBA"; c2.blend_type = "MULTIPLY"; c2.inputs[0].default_value = 1; c2.inputs[6].default_value = (*lin(H(col)), 1); L(a.outputs[0], c2.inputs[7])
    if tex: ti = N("ShaderNodeTexImage"); ti.image = tex; L(ti.outputs[0], c2.inputs[6])
    d = N("ShaderNodeBsdfDiffuse"); L(c2.outputs[2], d.inputs[0]); o = N("ShaderNodeOutputMaterial"); out = d
    if spec:
        g = N("ShaderNodeBsdfGlossy"); g.inputs[0].default_value = (1, 1, 1, 1); g.inputs["Roughness"].default_value = .16; fr = N("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.45; mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(fr.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = spec; mx = N("ShaderNodeMixShader"); L(mu.outputs[0], mx.inputs[0]); L(d.outputs[0], mx.inputs[1]); L(g.outputs[0], mx.inputs[2]); out = mx
    L(out.outputs[0], o.inputs[0]); _M[k] = m
    return m


class Set(Static):
    """static set with baked corner shading and ink on chosen pieces"""
    def grid(self, p0, ux, uy, m, n=(20, 20), uv=(1, 1)):
        p0, ux, uy = (np.array(a, float) for a in (p0, ux, uy)); a, b = n; V = []; U = []
        for j in range(b + 1):
            for i in range(a + 1): V.append(p0 + ux * i / a + uy * j / b); U.append((i / a * uv[0], j / b * uv[1]))
        self.put((np.array(V), [(j * (a + 1) + i, j * (a + 1) + i + 1, (j + 1) * (a + 1) + i + 1, (j + 1) * (a + 1) + i) for j in range(b) for i in range(a)]), m, uv=U)

    def finish(self, ao=.55, dist=.9, rays=20, ink=None):
        ob = self.build(); me = ob.data; V = np.vstack(self.V); bv = BVHTree.FromPolygons([tuple(v) for v in V], self.F); r = random.Random(1); D = []
        while len(D) < rays:
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))
            if d.length > .2: D.append(d.normalized())
        nc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", nc); nc = nc.reshape(-1, 3); cache = {}; col = []
        for fi, f in enumerate(self.F):
            n = Vector(nc[fi]); nk = tuple(round(x, 1) for x in n); cen = Vector(V[list(f)].mean(0))
            for i in f:
                kk = (i, nk)
                if kk not in cache:
                    p = Vector(V[i]) + n * .012; p += (cen - Vector(V[i])) * .02; h = 0; w = 0
                    for d in D:
                        q = d if d.dot(n) > 0 else -d; c = q.dot(n); w += c; hit = bv.ray_cast(p, q, dist)
                        if hit[0] is not None: h += c * (1 - hit[3] / dist)
                    cache[kk] = 1 - ao * min(1, 1.35 * h / w)
                a = cache[kk]; col += [a, a ** 1.15, a ** .92, 1]
        me.color_attributes.new("ao", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(col, np.float32)); return ob


# ------------------------------------------------------------------ drawn face
NX, NR = 26, 5
_xs = np.sin(np.linspace(-math.pi / 2, math.pi / 2, NX))
FACE0 = dict(look=(0., 0.), open=1., openl=None, happy=0., tilt=0., low=0., brow=0., browt=0., browl=None, mw=.085, mo=0., ms=.3, mx=0., mz=0., teeth=1., blush=.0, sweat=0., pup=1., wob=0.)
LAY = ["eo", "ew", "ir", "ic", "pu", "h1", "h2"]


def _strip(xs, top, bot, e):
    top = np.maximum(top, bot); k = np.linspace(0, 1, NR)[:, None]; z = (bot * (1 - k) + top * k).ravel(); x = np.tile(xs, NR)
    q = np.clip(1 - (x / RX) ** 2 - (z / RZ) ** 2, .004, 1); y = -RY * np.sqrt(q); return np.stack([x, y, z], 1) * (1 + e / .29)


_SF = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NR - 1) for i in range(NX - 1)]


class Face:
    def __init__(s, ch, iris="#1fa34a", brow="#4a2413", skin="#f6bd8b", lash=False, es=1.):
        s.ch, s.lash, s.es = ch, lash, es; ink = flat(INKC); wh = flat("#ffffff"); bl = flat(mix(skin, "#ff5a4a", .34)); mth = flat("#6d1020"); tg = flat("#ff6f7d")
        s.n = []; mats = []
        for side in (-1, 1): s.n += [(l, side) for l in LAY]; mats += [ink, wh, flat(mix(iris, "#101020", .55)), flat(iris), flat("#120c18"), wh, wh]
        s.n += [("br", -1), ("br", 1), ("mo", 0), ("mf", 0), ("tg", 0), ("tt", 0), ("tb", 0), ("bl", -1), ("bl", 1)]; mats += [flat(brow)] * 2 + [ink, mth, tg, wh, wh, bl, bl]
        s.n += [("sw", i) for i in range(4)]; mats += [flat("#7fdcff")] * 4
        nv = NX * NR; F = [tuple(i + k * nv for i in f) for k in range(len(s.n)) for f in _SF]; me = bpy.data.meshes.new("face"); me.from_pydata([(0, 0, 0)] * (nv * len(s.n)), [], F); u = []
        for m in mats:
            if m not in u: u.append(m); me.materials.append(m)
        me.polygons.foreach_set("material_index", [u.index(mats[k]) for k in range(len(s.n)) for _ in _SF]); s.me = me; s.ob = bpy.data.objects.new("face", me); bpy.context.scene.collection.objects.link(s.ob)
        s.ob.visible_shadow = False; s.update(FACE0)

    def update(s, F):
        out = []; Z = np.zeros(NX); g = lambda a, b: F[b] if F.get(b) is not None else F[a]; bx = s.es
        for side in (-1, 1):
            op = g("open", "openl") if side == 1 else F["open"]; cx, cz = side * .108, .004; rx, rz = .083 * bx, .104 * bx; cl = op < .10; lx, lz = F["look"]
            hw = lambda r, xs=_xs: np.sqrt(np.clip(1 - xs ** 2, 0, 1)) * r
            tl = cz + rz * (2 * op - 1) * 1.02 + side * _xs * F["tilt"] * rz; bl = cz - rz * (1 - 2 * F["low"]) + np.zeros(NX)
            xe = cx + _xs * rx; T_ = np.minimum(cz + hw(rz), tl); B_ = np.maximum(cz - hw(rz), bl)
            if cl:
                arc = cz - .015 + F["happy"] * .052 * (1 - _xs ** 2) - (1 - F["happy"]) * .028 * (1 - _xs ** 2); th = .0105 * (1 - .55 * _xs ** 4); out.append(_strip(cx + _xs * rx * .98, arc + th, arc - th, .004)); out += [np.zeros((NX * NR, 3))] * 6; continue
            ox = cx + _xs * (rx + .0105); oT = np.minimum(cz + hw(rz + .012), tl + .0135 + (.006 if s.lash else 0)); oB = np.maximum(cz - hw(rz + .0085), bl - .0085); out.append(_strip(ox, oT, oB, .0035)); out.append(_strip(xe, T_, B_, .0052))
            ix, iz, ir = cx + lx * rx * .46 - side * .010, cz + lz * rz * .42, .050 * bx * F["pup"]
            def disc(dx, dz, r, e, xr=1.):
                xs = ix + dx + _xs * r * xr; u = np.clip((xs - cx) / rx, -1, 1); t = np.minimum(cz + np.sqrt(1 - u ** 2) * rz, tl if False else cz + rz * (2 * op - 1) * 1.02 + side * u * F["tilt"] * rz); b = np.maximum(cz - np.sqrt(1 - u ** 2) * rz, bl)
                return _strip(np.clip(xs, cx - rx, cx + rx), np.minimum(iz + dz + hw(r), t), np.maximum(iz + dz - hw(r), b), e)
            out += [disc(0, 0, ir, .0066, .92), disc(0, 0, ir * .80, .0076, .92), disc(0, 0, ir * .46, .0086, .95), disc(-.015 * bx, .019 * bx, ir * .27, .0098), disc(.014 * bx, -.017 * bx, ir * .13, .0098)]
        for side in (-1, 1):
            h = (F["browl"] if side == 1 and F["browl"] is not None else F["brow"]); cx = side * .112; xs = cx + _xs * .072; c = .146 * (.5 + .5 * bx) + h * .05 + side * _xs * F["browt"] * .038 - .016 * _xs ** 2; th = .0135 * np.sqrt(np.clip(1.06 - _xs ** 2, 0, 1)); out.append(_strip(xs, c + th, c - th, .034))
        w, o, sm = F["mw"], F["mo"], F["ms"]; xs = F["mx"] + _xs * w; cz = -.128 + F["mz"]; c = cz + sm * .055 * (_xs ** 2 - .45)
        d = o * .125 * np.sqrt(np.clip(1 - np.abs(_xs) ** 2.6, 0, 1)); t, b = c + d * .22, c - d * .78
        ow = F["mx"] + _xs * (w + .009); out.append(_strip(ow, t + .0085, b - .0085, .0040))
        if o > .04:
            out.append(_strip(xs, t, b, .0055)); xt = F["mx"] + _xs * w * .62; i = np.interp(xt, xs, b); ct = i.min() + o * .032 * np.sqrt(np.clip(1 - _xs ** 2, 0, 1)); out.append(_strip(xt, np.maximum(ct, i), i, .0066))
            k = F["teeth"]; out.append(_strip(xs, t, np.maximum(t - .028 * min(1, o * 2.5) * k, b), .0072) if k > 0 else np.zeros((NX * NR, 3))); out.append(_strip(xs, np.minimum(b + .012 * (k - 1), t), b, .0072) if k > 1 else np.zeros((NX * NR, 3)))
        else: out += [np.zeros((NX * NR, 3))] * 4
        for side in (-1, 1):
            q = F["blush"]; out.append(_strip(side * .185 + _xs * .042, -.072 + np.sqrt(1 - _xs ** 2) * .022 * q, -.072 - np.sqrt(1 - _xs ** 2) * .022 * q, .0028) if q > 0 else np.zeros((NX * NR, 3)))
        for i, (sx, sz, r) in enumerate(((-.17, .20, .018), (.19, .17, .021), (.235, .06, .016), (-.235, .05, .016))):
            q = F["sweat"]
            if q <= 0: out.append(np.zeros((NX * NR, 3))); continue
            e = np.sqrt(np.clip(1 - _xs ** 2, 0, 1)); out.append(_strip(sx + _xs * r * q, sz + r * q * (e + .9 * (1 - np.abs(_xs)) ** 2), sz - r * q * e, .006))
        s.me.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel()); s.me.update()


# ------------------------------------------------------------------ hands
c_ = T._c
T.HANDS.update(point=([c_(.0), c_(2.0), c_(2.1)], [(.040, -.004, .040), (.054, -.030, .056), (.044, -.050, .070), (.022, -.058, .080)]),
               grip=([c_(1.45), c_(1.5), c_(1.6)], [(.040, -.004, .036), (.058, -.026, .050), (.060, -.050, .066), (.046, -.066, .080)]),
               relax=([c_(.72), c_(.85), c_(1.0)], [(.040, -.004, .040), (.056, -.018, .060), (.062, -.034, .080), (.060, -.046, .096)]))


def limb(a, b, l1, l2, hint):
    a, b = np.array(a, float), np.array(b, float); d = b - a; D = np.linalg.norm(d); m = (l1 + l2) * .998
    if D > m: b = a + d / D * m; d, D = b - a, m
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D + 1e-9); h = math.sqrt(max(l1 * l1 - x * x, 0)); hint = np.array(hint, float); u = d / (D + 1e-9); hint -= u * (hint @ u); hint /= np.linalg.norm(hint) + 1e-9; e = a + u * x + hint * h
    return a, e, b


def bendpath(a, e, b, r, n=15):
    """two straight bones with a rounded joint of size r"""
    u, v = (a - e), (b - e); lu, lv = np.linalg.norm(u), np.linalg.norm(v); r = min(r, lu * .6, lv * .6); p, q = e + u / lu * r, e + v / lv * r; P = []
    k = n // 3
    for i in range(k): P.append(a + (p - a) * i / k)
    for i in range(n - 2 * k): t = i / (n - 2 * k - 1); P.append((1 - t) ** 2 * p + 2 * t * (1 - t) * e + t * t * q)
    for i in range(1, k + 1): P.append(q + (b - q) * i / k)
    return np.array(P)


class Kid:
    """local space: feet at origin, faces -Y. Body: hips .62, shoulders 1.06, head centre about 1.40"""
    def __init__(s, name, skin="#f6bd8b", hair=None, hairc="#6b3517", top="#ffc414", topsh=None, pants="#27346b", shoes="#ffffff", h=1., wide=1., iris="#1fa34a", sleeves=None, cuff=None, lash=False, es=1., extra=None, hood=False, skirt=None, brow=None):
        s.name, s.h, s.wide, s.objs, s.inkb = name, h, wide, [], .0085; E = lambda n: bpy.data.objects.new(name + n, None)
        s.root, s.body, s.neck = E("_r"), E("_b"), E("_n")
        for e in (s.root, s.body, s.neck): bpy.context.scene.collection.objects.link(e)
        s.body.parent, s.neck.parent = s.root, s.body; s.skin = cel(skin, mix(tuple(x * y for x, y in zip(H(skin), (.86, .68, .66))), skin, .22)); s.top = cel(top, topsh); s.slv = cel(sleeves or top, None if sleeves else topsh); s.pm = cel(pants); a = s.add
        a("head", to_mesh("head", ellipsoid((RX, RY, RZ), seg=72, rings=44)), s.skin, s.neck); s.f = Face(s, iris, brow or mix(hairc, "#000000", .15), skin, lash, es); s.f.ob.parent = s.neck; s.objs.append(s.f.ob)
        a("ears", to_mesh("ears", join([ellipsoid((.030, .045, .056), (q * (RX + .006), .03, -.035), 20, 14) for q in (-1, 1)])), s.skin, s.neck, .8)
        a("nose", to_mesh("nose", ellipsoid((.030, .030, .025), (0, -RY - .006, -.055), 20, 14)), cel(mix(skin, "#f0785a", .25)), s.neck, .55)
        if hair:
            for i, (me, c) in enumerate(hair(name)): a(f"hair{i}", me, cel(c or hairc, shine=.55), s.neck)
        w = wide; s.prof = [(.150 * w, .565), (.188 * w, .59), (.197 * w, .66), (.190 * w, .80), (.180 * w, .93), (.166 * w, 1.03), (.120 * w, 1.10), (.070, 1.135)]; z = np.linspace(.565, 1.135, 30); r = np.interp(z, [q[1] for q in s.prof], [q[0] for q in s.prof])
        for _ in range(3): r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
        s.pz, s.pr = z, r; a("torso", to_mesh("torso", lathe(list(zip(r, z)), 44, 1., .78)), s.top, s.body); a("neckm", to_mesh("n", tube([(0, 0, 1.08), (0, 0, 1.20)], .066)), s.skin, s.body, .6)
        if skirt: a("skirt", to_mesh("sk", lathe([(.17 * w, .66), (.20 * w, .60), (.245 * w, .43), (.235 * w, .42)][::-1], 40, 1, .85)), cel(skirt), s.body)
        if hood:
            ring = [(.145 * math.sin(t), .020 - .128 * math.cos(t), 1.105 + .040 * (1 - math.cos(t)) / 2) for t in np.linspace(.35, TAU - .35, 22)]
            a("hood", clay(name + "hood", [tube(ring, [.030 + .030 * math.sin(t / 2) ** 2 for t in np.linspace(.35, TAU - .35, 22)], 14), ellipsoid((.135, .075, .110), (0, .150, 1.075))], .011, 6, .4), s.top, s.body)
            for q in (-1, 1): a(f"str{q}", to_mesh("st", tube([(q * (.050 + .004 * math.sin(u * 5)), -.150 - .022 * min(1, u * 3), 1.085 - .14 * u) for u in np.linspace(0, 1, 14)], [.0095] * 11 + [.0135] * 3, 12)), cel("#fff8ea"), s.body, .6)
            s.decal("pocket", lambda u: (-.118 + .236 * u, .665 + .11 * smooth(min(u, 1 - u) * 5)), .0048, INKC)
        cu = cel(cuff) if cuff else (cel(mix(top, "#7a3a10", .18)) if hood else s.slv); s.hem = a("hem", to_mesh("hem", lathe([(r[0] * 1.02, .555), (r[3] * 1.02, .562), (r[3] * 1.05, .590), (r[4] * 1.0, .612)], 44, 1., .78)), cu, s.body, .8)
        s.arm, s.hand, s.cuff, s.leg, s.shoe = {}, {}, {}, {}, {}
        for q in (-1, 1):
            s.arm[q] = a(f"arm{q}", to_mesh("arm", s._arm(q, (q * .3, -.05, .6), 0, None)), s.slv, s.body); s.cuff[q] = a(f"cuff{q}", to_mesh("cuff", lathe([(.046, -.030), (.056, -.022), (.056, .014), (.048, .024)], 20)), cu, s.body, .7)
            s.hand[q] = a(f"hand{q}", T._HM.setdefault(("relax", q), None) or s._hm("relax", q), s.skin, s.body, .8); s.hand[q]["pose"] = "relax"
            s.leg[q] = a(f"leg{q}", to_mesh("leg", s._leg(q, (q * .095, 0, .085))), s.pm, s.root)
            e = bpy.data.objects.new(name + "_f", None); bpy.context.scene.collection.objects.link(e); e.parent = s.root; s.shoe[q] = e
            a(f"sh{q}", clay(name + "shoe", [ellipsoid((.066, .112, .056), (0, -.060, -.018)), ellipsoid((.060, .068, .072), (0, .012, .004))], .009, 4, .4), cel(shoes), e); a(f"so{q}", to_mesh("so", rbox((.136, .246, .034), (0, -.050, -.066), .016)), cel("#fff6e6"), e, .7)
        if extra: extra(s)
        s.root.scale = (h, h, h)

    def add(s, n, me, m, par, k=1.):
        o = add(f"{s.name}_{n}", me, m, par, s.inkb * k); o["ink"] = k; s.objs.append(o); return o

    def _hm(s, pose, q):
        if T._HM.get((pose, q)) is None: T._HM[(pose, q)] = T.hand_mesh(pose, -q)
        return T._HM[(pose, q)].copy()

    def decal(s, n, fn, th, col, N=40, fill=None):
        """thin drawn line on the chest: fn(0..1) -> x, z"""
        P = np.array([fn(u) for u in np.linspace(0, 1, N)]); r = np.interp(P[:, 1], s.pz, s.pr) + .004; y = -.78 * np.sqrt(np.clip(r ** 2 - P[:, 0] ** 2, 1e-5, 1)); o = add(s.name + n, to_mesh(n, tube(np.stack([P[:, 0], y, P[:, 1]], 1), th, 8)), flat(col), s.body); s.objs.append(o); return o

    def patch(s, n, cx, cz, w, h_, m, g=10):
        V = []
        for j in range(g + 1):
            for i in range(g + 1): x, z = cx + w * (i / g - .5), cz + h_ * (j / g - .5); r = np.interp(z, s.pz, s.pr) + .005; V.append((x, -.78 * math.sqrt(max(r * r - x * x, 1e-5)), z))
        me = to_mesh(n, (np.array(V), [(j * (g + 1) + i, j * (g + 1) + i + 1, (j + 1) * (g + 1) + i + 1, (j + 1) * (g + 1) + i) for j in range(g) for i in range(g)])); uv = me.uv_layers.new(name="UV").data
        for l in me.loops: uv[l.index].uv = ((l.vertex_index % (g + 1)) / g, (l.vertex_index // (g + 1)) / g)
        o = add(s.name + n, me, m, s.body); s.objs.append(o); return o

    def _arm(s, q, w, mus, bend, al=1.):
        sh = (q * .148 * s.wide, 0, 1.030); a, e, b = limb(sh, w, .245 * al, .245 * al, bend if bend is not None else (q * .8, .55, -.5)); P = bendpath(a, e, b, .10, 33); t = np.linspace(0, 1, 33); k = .8 + .2 * s.wide; R = (.066 - .016 * t) * k + mus * (.062 * np.exp(-((t - .27) / .13) ** 2) + .026 * np.exp(-((t - .70) / .14) ** 2))
        s._w = (P[-1], (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])); return tube(P, R, 18)

    def _leg(s, q, f, hipz=.60):
        a, e, b = limb((q * .088 * s.wide, 0, hipz), f, .27, .27, (q * .1, -1, 0)); k = .75 + .25 * s.wide; return tube(bendpath(a, e, b, .11, 30), np.linspace(.090, .066, 30) * k, 18)

    def show(s, on):
        for o in s.objs: o.hide_render = not on

    def ink(s, k):
        for o in s.objs:
            if "ink" in o.modifiers: o.modifiers["ink"].thickness = -k * o["ink"] / s.h

    def pose(s, pos=(0, 0), yaw=0., z=0., hip=0., lean=(0., 0.), twist=0., head=(0., 0., 0.), hoff=(0, 0, 0), R=(-.245, -.04, .60), L=(.245, -.04, .60), RW=None, LW=None, hr="relax", hl="relax", dirr=None, dirl=None, br=None, bl=None, al=1., mus=0., musl=None, feet=None, br_=0., face=None, sq=0.):
        """R = the character's own right arm (-X). RW/LW = world-space wrist targets. feet = ((x,y,z,pitch) right, left). sq = squash."""
        d = math.radians; s.root.location = (pos[0], pos[1], z); s.root.rotation_euler = (0, 0, d(yaw)); c = Matrix.Translation((0, 0, .60))
        s.body.matrix_local = Matrix.Translation((0, 0, hip)) @ c @ Matrix.Rotation(d(lean[0]), 4, "X") @ Matrix.Rotation(d(lean[1]), 4, "Y") @ Matrix.Rotation(d(twist), 4, "Z") @ Matrix.Diagonal((1 + .5 * sq, 1 + .5 * sq, 1 - sq + .010 * br_, 1)) @ c.inverted()
        s.neck.matrix_local = Matrix.Translation((hoff[0], hoff[1] - .015, 1.385 + hoff[2])) @ Matrix.Translation((0, 0, -.25)) @ Matrix.Rotation(d(head[0]), 4, "Z") @ Matrix.Rotation(d(head[1]), 4, "X") @ Matrix.Rotation(d(head[2]), 4, "Y") @ Matrix.Translation((0, 0, .25))
        rm = Matrix.Translation((pos[0], pos[1], z)) @ Matrix.Rotation(d(yaw), 4, "Z") @ Matrix.Diagonal((s.h, s.h, s.h, 1)); inv = (rm @ s.body.matrix_local).inverted(); i3 = inv.to_3x3()
        for q, w, ww, hp, dr, bn, mu in ((-1, R, RW, hr, dirr, br, mus), (1, L, LW, hl, dirl, bl, mus if musl is None else musl)):
            if ww is not None:
                w = inv @ Vector(ww)
                if dr: dr = (i3 @ Vector(dr[0]), i3 @ Vector(dr[1]))
            V, _ = s._arm(q, tuple(w), mu, bn, al); me = s.arm[q].data; me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.update(); o = s.hand[q]
            if o["pose"] != hp:
                old = o.data; o.data = s._hm(hp, q); o.data.materials.append(s.skin); o.data.materials.append(T.ink_mat()); o.material_slots[0].link = "DATA"; o["pose"] = hp
                if old.users == 0: bpy.data.meshes.remove(old)
            p, t = s._w; fd, pn = dr if dr else (Vector(t) + Vector((0, -.10, 0)), (-q, .25, 0)); o.matrix_local = Matrix.Translation(Vector(p) + Vector(fd).normalized() * .004) @ aim(fd, pn) @ Matrix.Diagonal((1.36, 1.36, 1.36, 1)); s.cuff[q].matrix_local = Matrix.Translation(p) @ Vector(t).to_track_quat("Z", "Y").to_matrix().to_4x4()
        for i, q in enumerate((-1, 1)):
            x, y, fz, pt = feet[i] if feet else (q * .100, 0, 0, 0); m = Matrix.Translation((x * (.7 + .3 * s.wide), y, fz + .083)) @ Matrix.Rotation(d(pt), 4, "X"); s.shoe[q].matrix_local = m; V, _ = s._leg(q, tuple(m.translation + m.to_3x3() @ Vector((0, .012, .02))), .60 + hip); me = s.leg[q].data; me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.update()
        if face is not None: s.f.update({**FACE0, **face})


def walk(ph, st=.24, lift=.075, swing=.17):
    """ph in cycles. returns feet, hip bob, arm targets, twist"""
    f = []
    for o in (0., .5):
        p = (ph + o) % 1
        if p < .56: u = p / .56; y = lerp(-st, st, u); z = 0; pt = 16 * smooth(1 - u / .16) * -1 if u < .16 else 26 * smooth((u - .70) / .30); z = .045 * smooth((u - .70) / .30)
        else: u = (p - .56) / .44; y = lerp(st, -st, smooth(u)); z = lift * math.sin(math.pi * u) + .045 * (1 - smooth(u * 3)); pt = lerp(26, -16, smooth(u))
        f.append((y, z, pt))
    s = math.cos(TAU * (ph + .03)); hip = -.022 + .020 * math.cos(2 * TAU * (ph - .28))
    return ((-.088, *f[0]), (.088, *f[1])), hip, (-.265, -.03 + swing * s, .625 + .035 * abs(s)), (.265, -.03 - swing * s, .625 + .035 * abs(s)), 5 * s


def start(res=(1920, 1080), samples=8, sun=((.45, .55, -.72), 3.2, 1.2), bg="#8fd3ff"):
    sc, cam = T.start(res, samples); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; b.inputs[0].default_value = (.56, .49, .66, 1); b.inputs[1].default_value = 1.0
    lp = nt.nodes.new("ShaderNodeLightPath"); b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value = (*lin(hexc(bg)), 1); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun[1]; l.color = (1, .88, .60); l.angle = math.radians(sun[2]); so = bpy.data.objects.new("sun", l); so.matrix_world = Vector(sun[0]).to_track_quat("-Z", "Y").to_matrix().to_4x4(); sc.collection.objects.link(so)
    return sc, cam, so


camera = T.camera

