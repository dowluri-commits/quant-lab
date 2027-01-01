"""toon3d: small character/prop toolkit for Blender (bpy) toon scenes.

Everything is generated from code: characters (one rig, many looks), 2D faces drawn with cairo and
projected on 3D heads, clay-like hair and hands, inked outlines, and static sets merged for speed.
Run with the bpy virtualenv. Set MESA_SHADER_CACHE_DIR to a fresh folder in a new container.
"""
import math
import bpy
import bmesh
import cairo
import numpy as np
from mathutils import Matrix, Vector

INK = (0.105, 0.065, 0.060)
TAU = 2 * math.pi


# ------------------------------------------------------------------ small maths
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, p):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * p for x, y in zip(a, b))
    return a + (b - a) * p


def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)


def back(p, k=1.9):
    """ease-out with overshoot: the 'snap' used for expression changes"""
    p = clamp(p) - 1
    return 1 + (k + 1) * p ** 3 + k * p ** 2


def key(t, *ks):
    """ks = (time, value[, ease]) ; ease in smooth|back|hold|lin, applied on the way INTO that key"""
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            e = b[2] if len(b) > 2 else "smooth"
            p = (t - a[0]) / (b[0] - a[0])
            if e == "hold":
                return a[1]
            return lerp(a[1], b[1], back(p) if e == "back" else p if e == "lin" else smooth(p))
    return ks[-1][1]


def wob(t, seed, f=0.35):
    """smooth pseudo-noise in about -1..1"""
    s = seed * 12.9898
    return (math.sin(TAU * f * t + s) + 0.6 * math.sin(TAU * f * 1.73 * t + s * 2.3) + 0.35 * math.sin(TAU * f * 2.91 * t + s * 0.7)) / 1.95


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------ images and materials
def surf_to_image(name, surf, img=None):
    """cairo ARGB32 (premultiplied) -> Blender image (straight alpha, sRGB)"""
    w, h = surf.get_width(), surf.get_height()
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(h, surf.get_stride() // 4, 4)[::-1, :w].astype(np.float32) / 255
    al = a[..., 3:4]
    out = np.empty_like(a)
    out[..., :3] = a[..., 2::-1] / np.maximum(al, 1e-4)
    out[..., 3:] = al
    if img is None:
        img = bpy.data.images.new(name, w, h, alpha=True)
        img.colorspace_settings.name = "sRGB"
        img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(out.ravel())
    img.update()
    return img


def canvas(w, h, bg=None):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    if bg:
        c.set_source_rgb(*bg)
        c.paint()
    return s, c


_MATS = {}


def mat(name, col=(1, 1, 1), rough=0.7, spec=0.15, metal=0.0, emit=0.0, tex=None, overlay=False, alpha=None):
    """tex: Blender image. overlay=True mixes it over col by its alpha (used for faces and clothes)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    base = (*lin(col), 1)
    colsock = None
    if tex:
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = tex
        ti.extension = "EXTEND" if not overlay else "CLIP"
        colsock = ti.outputs["Color"]
        if overlay:
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.inputs[6].default_value = base
            nt.links.new(ti.outputs["Color"], mx.inputs[7])
            nt.links.new(ti.outputs["Alpha"], mx.inputs[0])
            colsock = mx.outputs[2]
    if emit:
        sh = nt.nodes.new("ShaderNodeEmission")
        sh.inputs["Strength"].default_value = emit
        cin = sh.inputs["Color"]
    elif metal or spec > 0.3:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled")
        sh.inputs["Roughness"].default_value = rough
        sh.inputs["Metallic"].default_value = metal
        sh.inputs["Specular IOR Level"].default_value = spec
        cin = sh.inputs["Base Color"]
    else:
        sh = nt.nodes.new("ShaderNodeBsdfDiffuse")
        cin = sh.inputs["Color"]
    if colsock:
        nt.links.new(colsock, cin)
    else:
        cin.default_value = base
    last = sh.outputs[0]
    if alpha is not None:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        ms = nt.nodes.new("ShaderNodeMixShader")
        ms.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], ms.inputs[1])
        nt.links.new(last, ms.inputs[2])
        last = ms.outputs[0]
        m.surface_render_method = "BLENDED"
    nt.links.new(last, out.inputs[0])
    _MATS[name] = m
    return m


def ink_mat():
    if "INK" in _MATS:
        return _MATS["INK"]
    m = mat("INK", INK, emit=1.0)
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True
    return m


# ------------------------------------------------------------------ raw geometry: (verts Nx3, faces list)
def ellipsoid(r, c=(0, 0, 0), seg=28, rings=16):
    rx, ry, rz = (r, r, r) if not isinstance(r, (tuple, list)) else r
    V = [(c[0], c[1], c[2] - rz)]
    for i in range(1, rings):
        th = math.pi * i / rings
        for j in range(seg):
            ph = TAU * j / seg
            V.append((c[0] + rx * math.sin(th) * math.cos(ph), c[1] + ry * math.sin(th) * math.sin(ph), c[2] - rz * math.cos(th)))
    V.append((c[0], c[1], c[2] + rz))
    F = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(rings - 2):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        F += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    a, n = 1 + (rings - 2) * seg, len(V) - 1
    F += [(a + j, a + (j + 1) % seg, n) for j in range(seg)]
    return np.array(V, float), F


def tube(pts, radii, seg=14, flat=1.0):
    """closed tube through points, rounded ends"""
    P = np.array(pts, float)
    R = np.array(radii if isinstance(radii, (tuple, list, np.ndarray)) else [radii] * len(P), float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    # round caps
    P = np.vstack([P[0] - T[0] * R[0] * 0.75, P[0] - T[0] * R[0] * 0.45, P, P[-1] + T[-1] * R[-1] * 0.45, P[-1] + T[-1] * R[-1] * 0.75])
    T = np.vstack([T[0], T[0], T, T[-1], T[-1]])
    R = np.concatenate([[R[0] * 0.45, R[0] * 0.82], R, [R[-1] * 0.82, R[-1] * 0.45]])
    ref = np.array([0.31, 0.95, 0.05]) if abs(T[0] @ np.array([0.31, 0.95, 0.05])) < 0.95 else np.array([1.0, 0, 0])
    N = np.cross(T[0], ref)
    N /= np.linalg.norm(N)
    V = []
    ang = np.arange(seg) * TAU / seg
    for p, t, r in zip(P, T, R):
        N = N - t * (N @ t)
        N /= np.linalg.norm(N) + 1e-9
        B = np.cross(t, N)
        V.append(p + r * (np.cos(ang)[:, None] * N * flat + np.sin(ang)[:, None] * B))
    n = len(P)
    V = np.vstack(V)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    F += [tuple(range(seg))[::-1], tuple((n - 1) * seg + j for j in range(seg))]
    return V, F


def lathe(prof, seg=32, sx=1.0, sy=1.0, c=(0, 0, 0)):
    """prof: [(r, z)] bottom to top, closed top and bottom"""
    V = [(c[0] + r * sx * math.cos(TAU * j / seg), c[1] + r * sy * math.sin(TAU * j / seg), c[2] + z) for r, z in prof for j in range(seg)]
    n = len(prof)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    F += [tuple(range(seg))[::-1], tuple((n - 1) * seg + j for j in range(seg))]
    return np.array(V, float), F


def rbox(size, c=(0, 0, 0), bev=0.012, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    b = min(bev, min(size) * 0.45)
    if b > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=2, affect="EDGES", profile=0.5)
    if rot:
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(rot, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    bm.verts.index_update()
    V = np.array([v.co[:] for v in bm.verts])
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V, F


def join(parts):
    V, F, o = [], [], 0
    for v, f in parts:
        V.append(v)
        F += [tuple(i + o for i in q) for q in f]
        o += len(v)
    return np.vstack(V), F


def to_mesh(name, VF, smooth_=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in VF[0]], [], VF[1])
    if smooth_:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return me


def clay(name, parts, voxel=0.012, it=8, dec=0.35):
    """fuse overlapping closed parts into one smooth clay-like mesh"""
    me = to_mesh(name + "_raw", join(parts))
    ob = bpy.data.objects.new(name + "_raw", me)
    bpy.context.scene.collection.objects.link(ob)
    r = ob.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, it
    if dec < 1:
        d = ob.modifiers.new("d", "DECIMATE")
        d.ratio = dec
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    out.polygons.foreach_set("use_smooth", [True] * len(out.polygons))
    out.materials.clear()
    bpy.data.objects.remove(ob)
    return out


def add(name, me, material, parent=None, ink=0.0):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if not me.materials:
        me.materials.append(material)
    else:
        ob.material_slots[0].link = "OBJECT"
        ob.material_slots[0].material = material
    if ink > 0:
        if len(me.materials) < 2:
            me.materials.append(ink_mat())
        m = ob.modifiers.new("ink", "SOLIDIFY")
        m.thickness, m.offset, m.use_flip_normals, m.material_offset, m.use_rim = -ink, -1, True, 1, False
        m.use_quality_normals = True
    if parent:
        ob.parent = parent
    return ob


class Static:
    """collects set pieces and merges them into one object, so big rooms stay fast"""

    def __init__(self, name):
        self.name, self.V, self.F, self.M, self.UV, self.S, self.mats, self.n = name, [], [], [], [], [], [], 0

    def put(self, VF, m, smooth_=False, uv=None):
        v, f = VF
        if m not in self.mats:
            self.mats.append(m)
        k = self.mats.index(m)
        self.V.append(np.asarray(v, float))
        for q in f:
            self.F.append(tuple(i + self.n for i in q))
            self.M.append(k)
            self.S.append(smooth_)
            self.UV += [uv[i] for i in q] if uv is not None else [(0, 0)] * len(q)
        self.n += len(v)

    def box(self, size, c, m, bev=0.012, rot=0.0):
        self.put(rbox(size, c, bev, rot), m)

    def quad(self, p0, ux, uz, m):
        """textured rectangle: p0 = bottom-left corner as seen by the viewer, ux = right edge, uz = up edge"""
        p0, ux, uz = map(lambda a: np.array(a, float), (p0, ux, uz))
        self.put((np.array([p0, p0 + ux, p0 + ux + uz, p0 + uz]), [(0, 1, 2, 3)]), m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

    def build(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in np.vstack(self.V)], [], self.F)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.M)
        me.polygons.foreach_set("use_smooth", self.S)
        me.uv_layers.new(name="UV").data.foreach_set("uv", np.array(self.UV, np.float32).ravel())
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# ------------------------------------------------------------------ 2D face
LID = 1.  # -1: lids slope the same way as the brows
FACE0 = dict(open=(1.0, 1.0), look=(0.0, 0.0), brow=(0.0, 0.0), tilt=(0.0, 0.0), mouth="flat", mo=0.0, mw=1.0, smile=0.0,
             low=0.0, blush=0.5, sweat=0.0, pupil=1.0, wide=0.0)


def draw_face(c, S, st, f):
    """c: cairo context of size S. st: style (skin, hair, iris, brow, eye). f: expression, see FACE0."""
    c.save()
    c.set_operator(cairo.OPERATOR_CLEAR)
    c.paint()
    c.restore()
    c.save()
    c.scale(S / 1000, S / 1000)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    skin, ink = st["skin"], INK
    dark = tuple(x * 0.80 for x in skin)
    ey, ex, ew, eh = st.get("eye", (482, 160, 116, 138))
    ew, eh = ew * (1 + 0.10 * f["wide"]), eh * (1 + 0.14 * f["wide"])
    if f["blush"]:
        for s in (-1, 1):
            g = cairo.RadialGradient(500 + s * 248, 640, 5, 500 + s * 248, 640, 92)
            g.add_color_stop_rgba(0, *st.get("blush", (0.93, 0.30, 0.24)), 0.42 * f["blush"])
            g.add_color_stop_rgba(1, *st.get("blush", (0.93, 0.30, 0.24)), 0)
            c.set_source(g)
            c.paint()
    for i, s in enumerate((-1, 1)):
        cx, op = 500 + s * ex, f["open"][i]

        def eye():
            c.save()
            c.translate(cx, ey)
            c.scale(ew, eh)
            c.new_path()
            c.arc(0, 0, 1, 0, TAU)
            c.restore()
        if op > 0.06:
            c.save()
            eye()
            c.clip()
            c.set_source_rgb(1, 0.995, 0.98)
            c.paint()
            px, py = cx + f["look"][0] * ew * 0.50 - s * 6, ey + f["look"][1] * eh * 0.48
            ir = 56 * (0.86 + 0.14 * f["pupil"])
            c.set_source_rgb(*[x * 0.55 for x in st["iris"]])
            c.arc(px, py, ir, 0, TAU)
            c.fill()
            c.set_source_rgb(*st["iris"])
            c.arc(px, py + 5, ir - 9, 0, TAU)
            c.fill()
            c.set_source_rgb(*ink)
            c.arc(px, py, 30 * f["pupil"], 0, TAU)
            c.fill()
            c.set_source_rgb(1, 1, 1)
            c.arc(px - 17, py - 21, 13, 0, TAU)
            c.fill()
            c.arc(px + 15, py + 17, 6, 0, TAU)
            c.fill()
            # soft shade under the top lid
            c.set_source_rgba(*ink, 0.16)
            ly = ey - eh + 2 * eh * (1 - op)
            c.rectangle(cx - ew, ly - 30, 2 * ew, 52)
            c.fill()
            # lids
            tl = f["tilt"][i] * 26 * LID
            c.set_source_rgb(*dark)
            c.move_to(cx - ew - 9, ey - eh - 20)
            c.line_to(cx + ew + 9, ey - eh - 20)
            c.line_to(cx + ew + 9, ly + s * tl + 12)
            c.curve_to(cx + ew * 0.4, ly - 20 * (op - 0.3) + s * tl * 0.4, cx - ew * 0.4, ly - 20 * (op - 0.3) - s * tl * 0.4, cx - ew - 9, ly - s * tl + 12)
            c.close_path()
            if op < 0.97:
                c.fill_preserve()
                c.set_source_rgb(*ink)
                c.set_line_width(15)
                c.stroke()
            else:
                c.new_path()
            if f["low"] > 0:
                by = ey + eh - 2 * eh * 0.34 * f["low"]
                c.set_source_rgb(*dark)
                c.move_to(cx - ew - 9, ey + eh + 20)
                c.line_to(cx - ew - 9, by + 16)
                c.curve_to(cx - ew * 0.4, by - 16, cx + ew * 0.4, by - 16, cx + ew + 9, by + 16)
                c.line_to(cx + ew + 9, ey + eh + 20)
                c.close_path()
                c.fill_preserve()
                c.set_source_rgb(*ink)
                c.set_line_width(9)
                c.stroke()
            c.restore()
            eye()
            c.set_source_rgb(*ink)
            c.set_line_width(12)
            c.stroke()
            if st.get("lash"):
                c.set_line_width(12)
                for a in (0.30, 0.62):
                    x0, y0 = cx + s * ew * math.cos(a), ey - eh * math.sin(a) + 2 * eh * (1 - op) * 0.55
                    c.move_to(x0, y0)
                    c.line_to(x0 + s * 30, y0 - 16 - 14 * a)
                    c.stroke()
        else:   # closed: one soft curve
            c.set_source_rgb(*ink)
            c.set_line_width(16)
            c.move_to(cx - ew, ey + 22)
            c.curve_to(cx - ew * 0.4, ey + 62, cx + ew * 0.4, ey + 62, cx + ew, ey + 22)
            c.stroke()
        # brow: tapered stroke
        by, bt = ey - eh - 24 - f["brow"][i] * 46, f["tilt"][i] * 46
        bw, th = st.get("browlen", 104), st.get("browth", 30)
        x0, x1 = cx - s * bw * 0.92, cx + s * bw
        y0, y1 = by + bt, by - bt * 0.55 + 10
        arch = 26 + 14 * f["brow"][i]
        c.set_source_rgb(*st["brow"])
        c.move_to(x0, y0 - th * 0.5)
        c.curve_to(x0 + (x1 - x0) * 0.35, y0 - arch - th * 0.55, x0 + (x1 - x0) * 0.7, y1 - arch - th * 0.3, x1, y1)
        c.curve_to(x0 + (x1 - x0) * 0.7, y1 - arch + th * 0.55, x0 + (x1 - x0) * 0.35, y0 - arch + th * 0.7, x0, y0 + th * 0.55)
        c.close_path()
        c.fill()
    # mouth
    mx, my, w, o, sm = 500 + 6 * f["look"][0], st.get("my", 790), 74 * f["mw"], f["mo"], f["smile"]
    c.set_source_rgb(*ink)
    if o > 0.05:
        h = 14 + 92 * o
        c.new_path()
        c.move_to(mx - w, my - 16 * sm)
        c.curve_to(mx - w * 0.5, my - h * 0.30 + 12 * sm, mx + w * 0.5, my - h * 0.30 + 12 * sm, mx + w, my - 16 * sm)
        c.curve_to(mx + w * 0.92, my + h * 1.05, mx - w * 0.92, my + h * 1.05, mx - w, my - 16 * sm)
        c.close_path()
        p = c.copy_path()
        c.set_source_rgb(0.36, 0.07, 0.08)
        c.fill()
        c.save()
        c.append_path(p)
        c.clip()
        c.set_source_rgb(0.90, 0.38, 0.36)
        c.save()
        c.translate(mx, my + h * 0.92)
        c.scale(w * 0.62, h * 0.42)
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        c.fill()
        c.set_source_rgb(1, 1, 0.97)
        c.rectangle(mx - w, my - 40, 2 * w, 40 + min(20, h * 0.20))
        c.fill()
        c.restore()
        c.append_path(p)
        c.set_source_rgb(*ink)
        c.set_line_width(13)
        c.stroke()
    else:
        c.set_line_width(15)
        if f["mouth"] == "wavy":
            c.move_to(mx - w, my)
            for k in range(4):
                xa = mx - w + 2 * w * k / 4
                d = 15 * (-1) ** k
                c.curve_to(xa + w * 0.15, my + d, xa + w * 0.35, my + d, xa + w * 0.5, my)
        else:
            sk = 22 if f["mouth"] == "smirk" else 0
            c.move_to(mx - w, my - 26 * sm + sk * 0.7)
            c.curve_to(mx - w * 0.45, my + 24 * sm + sk * 0.4, mx + w * 0.45, my + 24 * sm, mx + w, my - 26 * sm - sk)
        c.stroke()
        if sm > 0.3 or f["mouth"] == "smirk":
            c.set_line_width(11)
            c.arc(mx + w + 5, my - 26 * sm - (22 if f["mouth"] == "smirk" else 0), 20, -1.0, 0.95)
            c.stroke()
    if st.get("face_extra"):
        st["face_extra"](c, f, ink)
    if f["sweat"] > 0:
        yy = 390 + 170 * f["sweat"]
        c.new_path()
        c.move_to(812, yy - 46)
        c.curve_to(846, yy + 4, 844, yy + 34, 812, yy + 36)
        c.curve_to(780, yy + 34, 778, yy + 4, 812, yy - 46)
        c.set_source_rgb(0.62, 0.86, 0.98)
        c.fill_preserve()
        c.set_source_rgb(*ink)
        c.set_line_width(9)
        c.stroke()
    c.restore()


# ------------------------------------------------------------------ character
def head_r(d, sh):
    """radius of the head in unit direction d. sh = (rx, ry, rz, power, cheek)"""
    rx, ry, rz, p, ck = sh
    r = (abs(d[0] / rx) ** p + abs(d[1] / ry) ** p + abs(d[2] / rz) ** p) ** (-1 / p)
    k = 1 - ck * (d[2] * r / rz)
    return r, k


def head_mesh(sh, grow=0.0, hairline=None, seg=56, rings=36):
    V, F = ellipsoid(1.0, seg=seg, rings=rings)
    out = []
    for v in V:
        r, k = head_r(v, sh)
        q = np.array([v[0] * r * k, v[1] * r * k, v[2] * r])
        if hairline:
            fr = math.acos(clamp(-v[1] / (math.hypot(v[0], v[1]) + 1e-6), -1, 1)) if abs(v[2]) < 0.999 else 0
            a, b, c_ = hairline
            h = lerp(a, b, smooth(fr / 1.45)) if fr < 1.45 else lerp(b, c_, smooth((fr - 1.45) / 1.3))
            s = smooth((v[2] - h / sh[2] + 0.04) / 0.13)
            q = q * (0.84 + (0.16 + grow) * s)
        else:
            q = q * (1 + grow)
        out.append(q)
    return np.array(out), F


def locks(sh, L, grow=1.075):
    """tapered hair clumps lying on the head. L = [(az0, z0, az1, z1, radius[, lift])], az in degrees from the face (+ = +X)"""
    out = []
    for q in L:
        a0, z0, a1, z1, r = q[:5]
        lift = q[5] if len(q) > 5 else 0.0
        pts = []
        for k in range(8):
            u = k / 7
            a, z = math.radians(lerp(a0, a1, u ** 1.2)), lerp(z0, z1, u)
            h = sh[2]
            zz = clamp(z / h, -0.97, 0.97)
            ph = math.sqrt(1 - zz * zz)
            d = np.array([math.sin(a) * ph, -math.cos(a) * ph, zz])
            d = d / np.linalg.norm(d)
            R_, kk = head_r(d, sh)
            v = np.array([d[0] * R_ * kk, d[1] * R_ * kk, d[2] * R_]) * (grow + lift * u)
            pts.append(v)
        out.append(tube(pts, [r * x for x in (0.7, 0.95, 1.05, 1.05, 0.95, 0.75, 0.5, 0.2)], 12))
    return out


# curl of each finger joint (radians, 4 or 5 joints) for index, middle, ring; thumb as points (x is mirrored)
_c = lambda k: [k / 2.4] * 4
HANDS = {
    "rest": ([_c(.50), _c(.62), _c(.75)], [(.040, -.004, .040), (.058, -.016, .060), (.066, -.030, .082), (.066, -.042, .102)]),
    "open": ([_c(.02), _c(-.04), _c(.04)], [(.040, -.004, .036), (.064, -.010, .052), (.086, -.014, .070), (.104, -.016, .088)]),
    "flat": ([_c(.10), _c(.08), _c(.12)], [(.040, -.004, .038), (.060, -.010, .058), (.074, -.014, .080), (.082, -.016, .102)]),
    "hold": ([_c(1.95), _c(2.0), _c(2.05)], [(.040, -.004, .040), (.054, -.030, .056), (.044, -.052, .072), (.020, -.062, .082)]),
    # phone lies on the palm: fingers run behind it and wrap over the far edge, thumb over the near edge
    "phone": ([[.0, .10, 1.25, .45, .75], [.0, .08, 1.25, .45, .75], [.0, .10, 1.25, .45, .75]], [(.040, -.006, .026), (.052, -.027, .003), (.060, -.047, .001), (.067, -.057, .016)]),
    # card between thumb and index, the other fingers tucked in
    "card": ([[.12, .22, .16, .06], _c(1.7), _c(1.95)], [(.040, -.004, .040), (.054, -.030, .062), (.050, -.050, .088), (.040, -.053, .116)]),
}


def hand_mesh(pose, side):
    """wrist at origin, fingers along +Z, palm faces -Y, thumb towards +X*side"""
    fingers, thumb = HANDS[pose]
    parts = [ellipsoid((0.050, 0.030, 0.056), (0, 0, 0.058)), ellipsoid((0.030, 0.026, 0.035), (0, 0, 0.012))]
    for i, cu in enumerate(fingers):
        x = (0.036 - i * 0.036) * side
        p = np.array([x, 0.002, 0.092])
        pts, a = [p], 0.0
        for c in cu:
            a += c
            p = p + np.array([x * (0.02 if pose == "phone" else 0.10), -math.sin(a) * 0.021, math.cos(a) * 0.021])
            pts.append(p)
        parts.append(tube(pts, np.linspace(.0178, .0148, len(pts)), 12))
    parts.append(tube([(x * side, y, z) for x, y, z in thumb], [0.020, 0.019, 0.0175, 0.0155], 12))
    return clay(f"hand_{pose}_{side}", parts, 0.0048, 3, 0.34)


def aim(d, palm):
    """hand orientation: fingers point along d, palm faces towards `palm`"""
    z = Vector(d).normalized()
    y = -Vector(palm)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()


_HM = {}


class Char:
    """One rig for everybody. local space: feet at origin, faces -Y."""

    def __init__(self, name, skin, shape=(0.315, 0.295, 0.350, 2.25, 0.10), h=1.0, face=None, torso=None, top=(0.8, 0.6, 0.2), pants=(0.2, 0.22, 0.32),
                 shoes=(0.9, 0.9, 0.9), cloth=None, hair=None, hairc=(0.2, 0.12, 0.08), acc=None, ink=0.0085, sleeve=0.060, fres=640, cuff=None, short=False):
        self.name, self.h, self.sh, self.ink = name, h, shape, ink
        self.root = bpy.data.objects.new(name, None)
        self.neck = bpy.data.objects.new(name + "_neck", None)
        self.body = bpy.data.objects.new(name + "_body", None)
        for e in (self.root, self.neck, self.body):
            bpy.context.scene.collection.objects.link(e)
        self.body.parent, self.neck.parent = self.root, self.body
        self.objs, self.style = [], {**dict(skin=skin, brow=hairc, iris=(0.42, 0.25, 0.13)), **(face or {})}
        # ---- head with projected face
        self.fs, self.fc = canvas(fres, fres)
        self.fres, self.fkey = fres, None
        draw_face(self.fc, fres, self.style, FACE0)
        self.fimg = surf_to_image(name + "_face", self.fs)
        ms = mat(name + "_head", skin, tex=self.fimg, overlay=True)
        me = to_mesh(name + "_head", head_mesh(shape))
        self._proj(me, shape[2] * 1.02, 0.0)
        self.head = self._a("head", me, ms, self.neck)
        sk = mat(name + "_skin", skin)
        self.sk = sk
        r, k = head_r((0, -1, 0), shape)
        nz = ellipsoid((0.040, 0.034, 0.034), (0, -r - 0.012, -0.045), 20, 12)
        self._a("nose", to_mesh("nose", nz), mat(name + "_nose", tuple(min(1, x * 0.95 + 0.0) for x in skin)), self.neck, 0.6)
        ears = [ellipsoid((0.030, 0.045, 0.058), (s * (shape[0] * 1.02), 0.01, -0.035), 18, 12) for s in (-1, 1)]
        self._a("ears", to_mesh("ears", join(ears)), sk, self.neck, 0.8)
        # ---- hair
        hc = mat(name + "_hair", hairc)
        if hair:
            hl, grow, parts = hair
            self._a("hair", clay(name + "_hair", ([head_mesh(shape, grow, hl, 72, 48)] if hl else []) + parts, 0.0100, 3, 0.15), hc, self.neck)
        # ---- body
        prof = torso or [(0.150, 0.56), (0.192, 0.60), (0.205, 0.70), (0.198, 0.85), (0.190, 0.98), (0.172, 1.07), (0.120, 1.135), (0.075, 1.16)]
        self.prof = prof
        dense = []
        for (a, za), (b, zb) in zip(prof, prof[1:]):
            dense += [(lerp(a, b, k / 5), lerp(za, zb, k / 5)) for k in range(5)]
        dense.append(prof[-1])
        r_ = np.array([d[0] for d in dense])
        for _ in range(3):
            r_[1:-1] = (r_[:-2] + 2 * r_[1:-1] + r_[2:]) / 4
        me = to_mesh(name + "_torso", lathe(list(zip(r_, [d[1] for d in dense])), 40, 1.0, 0.80))
        if cloth:
            cs, cc = canvas(768, 768)
            cc.scale(768 / 1000, 768 / 1000)
            cloth(cc)
            tm = mat(name + "_top", top, tex=surf_to_image(name + "_cloth", cs), overlay=True)
            self._proj(me, 0.31, 0.86)
        else:
            tm = mat(name + "_top", top)
        self.tm = mat(name + "_sleeve", top)
        self._a("torso", me, tm, self.body)
        self._a("neckm", to_mesh("n", tube([(0, 0, 1.10), (0, 0, 1.28)], 0.062)), sk, self.body, 0.7)
        # ---- limbs (rebuilt every frame)
        self.sleeve, self.short = sleeve, short
        self.arm = {}
        self.hand = {}
        for s in (-1, 1):
            V, F = self._armgeo((s * 0.2, 0, 1.05), (s * 0.3, -0.05, 0.6), s)
            self.arm[s] = self._a(f"arm{s}", to_mesh("arm", (V, F)), self.tm, self.body)
            self.hand[s] = self._a(f"hand{s}", self._hm("rest", s), sk, self.body, 0.75)
            cm = mat(name + "_cuff", cuff or tuple(x * 0.82 for x in top))
            self.arm[(s, "c")] = self._a(f"cuff{s}", to_mesh("cuff", lathe([(0.046, -0.022), (0.054, -0.014), (0.054, 0.014), (0.046, 0.022)], 20)), cm, self.body, 0.75)
        pm, shm, sole = mat(name + "_pants", pants), mat(name + "_shoes", shoes), mat("sole", (0.95, 0.93, 0.88))
        self.pm = pm
        self.legs = []
        for s in (-1, 1):
            lg = self._a(f"leg{s}", to_mesh("leg", tube([(s * 0.090, 0, 0.62), (s * 0.098, -0.004, 0.36), (s * 0.104, 0, 0.12)], [0.092, 0.076, 0.068])), pm, self.root)
            sh = self._a(f"shoe{s}", clay("shoe", [ellipsoid((0.066, 0.110, 0.058), (s * 0.11, -0.055, 0.062)), ellipsoid((0.058, 0.066, 0.075), (s * 0.11, 0.01, 0.085))], 0.010, 4, 0.35), shm, self.root)
            so = self._a(f"sole{s}", to_mesh("sole", rbox((0.128, 0.235, 0.034), (s * 0.11, -0.050, 0.018), 0.016)), sole, self.root, 0.7)
            self.legs += [lg, sh, so]
        if acc:
            acc(self)
        self.root.scale = (h, h, h)

    # -- helpers
    def _a(self, n, me, m, par, k=1.0):
        o = add(f"{self.name}_{n}", me, m, par, self.ink * k)
        o["ink"] = k
        self.objs.append(o)
        return o

    def _hm(self, pose, s):
        if (pose, s) not in _HM:
            _HM[(pose, s)] = hand_mesh(pose, -s)      # +X is the character's own left
        me = _HM[(pose, s)].copy()
        return me

    @staticmethod
    def _proj(me, half, zc):
        """front projection UVs; faces pointing backwards get a transparent corner"""
        uv = me.uv_layers.new(name="UV").data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        for p in me.polygons:
            front = p.normal.y < 0.05
            for li in p.loop_indices:
                v = co[me.loops[li].vertex_index]
                uv[li].uv = (v[0] / (2 * half) + 0.5, (v[2] - zc) / (2 * half) + 0.5) if front else (0.001, 0.001)

    def _armgeo(self, sh, w, s, bend=None):
        a, b = np.array(sh, float), np.array(w, float)
        L = 0.245
        d = b - a
        D = np.linalg.norm(d)
        if D > 2 * L * 0.995:
            b = a + d / D * 2 * L * 0.995
            d, D = b - a, 2 * L * 0.995
        hgt = math.sqrt(max(L * L - (D / 2) ** 2, 0))
        hint = np.array(bend if bend is not None else (s * 0.75, 0.55, -0.55), float)
        hint -= d * (hint @ d) / (D * D + 1e-9)
        hint /= np.linalg.norm(hint) + 1e-9
        e = (a + b) / 2 + hint * hgt
        ctl = 2 * e - (a + b) / 2
        T = np.linspace(0, 1, 13)[:, None]
        P = (1 - T) ** 2 * a + 2 * T * (1 - T) * ctl + T ** 2 * b
        r = self.sleeve
        self._wr = (P[-1], (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2]))
        return tube(P, np.linspace(r * 1.06, r * 0.74, 13), 16)

    def set_ink(self, k):
        for o in self.objs:
            if "ink" in o.modifiers:
                o.modifiers["ink"].thickness = -self.ink * o["ink"] * k

    def show(self, on):
        for o in self.objs:
            o.hide_render = not on

    def set_hand(self, s, pose):
        o = self.hand[s]
        if o.get("pose") != pose:
            old = o.data
            o.data = self._hm(pose, s)
            o.data.materials.append(self.sk)
            o.data.materials.append(ink_mat())
            o.material_slots[0].link = "DATA"
            o["pose"] = pose
            if old.users == 0:
                bpy.data.meshes.remove(old)

    def face(self, **f):
        F = {**FACE0, **f}
        if getattr(self, "f3", None):
            return self.f3.update(F)
        k = str({a: (round(b, 3) if isinstance(b, float) else tuple(round(x, 3) for x in b) if isinstance(b, tuple) else b) for a, b in F.items()})
        if k != self.fkey:
            self.fkey = k
            draw_face(self.fc, self.fres, self.style, F)
            surf_to_image("", self.fs, self.fimg)

    def pose(self, pos=(0, 0), yaw=0.0, z=0.0, lean=(0.0, 0.0), twist=0.0, head=(0.0, 0.0, 0.0), hoff=(0, 0, 0), breath=0.0,
             R=(0.27, -0.06, 0.62), L=(-0.27, -0.06, 0.62), hr="rest", hl="rest", dirr=None, dirl=None, bendr=None, bendl=None):
        """angles in degrees. dirr/dirl = (fingers point to, palm faces to). head = (yaw, pitch, roll). R/L = wrist targets in body space (R is +X, screen-left when facing us)."""
        d = math.radians
        self.root.location = (pos[0], pos[1], z)
        self.root.rotation_euler = (0, 0, d(yaw))
        hip = Matrix.Translation((0, 0, 0.60))
        self.body.matrix_local = hip @ Matrix.Rotation(d(lean[0]), 4, "X") @ Matrix.Rotation(d(lean[1]), 4, "Y") @ Matrix.Rotation(d(twist), 4, "Z") @ Matrix.Diagonal((1, 1, 1 + 0.010 * breath, 1)) @ hip.inverted()
        self.neck.matrix_local = Matrix.Translation((hoff[0], hoff[1] - 0.012, 1.215 + self.sh[2] * 0.90 + hoff[2])) @ Matrix.Translation((0, 0, -0.26)) @ \
            Matrix.Rotation(d(head[0]), 4, "Z") @ Matrix.Rotation(d(head[1]), 4, "X") @ Matrix.Rotation(d(head[2]), 4, "Y") @ Matrix.Translation((0, 0, 0.26))
        for s, w, hp, dr, bn in ((1, R, hr, dirr, bendr), (-1, L, hl, dirl, bendl)):
            V, _ = self._armgeo((s * 0.150, 0, 1.055), w, s, bn)
            me = self.arm[s].data
            me.vertices.foreach_set("co", V.astype(np.float32).ravel())
            me.update()
            self.set_hand(s, hp)
            p, t = self._wr
            # dr = (finger direction, palm direction); a hanging arm keeps the palm on the thigh, thumb forward
            fd, pn = dr if dr else (Vector(t) + Vector((0, -.10, 0)), (-s, .25, 0))
            rot = aim(fd, pn)
            self.hand[s].matrix_local = Matrix.Translation(Vector(p) + Vector(fd).normalized() * 0.010) @ rot @ Matrix.Diagonal((1.22, 1.22, 1.22, 1))
            self.arm[(s, "c")].matrix_local = Matrix.Translation(p) @ Vector(t).to_track_quat("Z", "Y").to_matrix().to_4x4()

    def sit(self, seat=0.46):
        """bend the legs for a chair; call once"""
        for i, s in enumerate((-1, 1)):
            lg = self.legs[i * 3]
            V, F = tube([(s * 0.09, 0.02, 0.60), (s * 0.10, -0.16, 0.60), (s * 0.105, -0.30, 0.56), (s * 0.105, -0.34, 0.34), (s * 0.105, -0.34, 0.14)], [0.092, 0.086, 0.078, 0.07, 0.066])
            old = lg.data
            lg.data = to_mesh("leg", (V, F))
            lg.data.materials.append(self.pm)
            lg.data.materials.append(ink_mat())
            for o in self.legs[i * 3 + 1:i * 3 + 3]:
                o.location.y -= 0.34


def camera(cam, eye, target, lens, roll=0.0):
    e, t = Vector(eye), Vector(target)
    cam.matrix_world = Matrix.Translation(e) @ (t - e).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
    cam.data.lens = lens


def start(res=(1920, 1080), samples=6):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    cd.clip_start = 0.02
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam
