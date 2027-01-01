"""EP03 full film: shared stage. Shots are small functions, in film order, tied to the words of the script.
@S("first words", "place", cut=..., mood=...) def name(t, p, D): ...   t seconds into the shot, p 0..1, D length"""
import sys, os, time, re, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import sample3 as Q; from sample3 import *; from sets import *; from cast import *; from cel import _img, key_light; import sample as O, cel as CL_, bus as BU
from night import quadobj, glow_img, blended, helmet, coat, banana_hair
ROOT = os.path.join(HERE, "../../.."); SHOTS = []; G = P(); FPS = 30
def S(anchor, place, **K):
    def d(f): SHOTS.append(dict(n=f.__name__, a=anchor, pl=place, f=f, **K)); return f
    return d
# ------------------------------------------------------------------ timing
def words(txt): return re.findall(r"[A-Za-z0-9$'’-]+", txt)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def timeline():
    """start time of every shot. Uses the real word times once audio/ep03_words.json exists, else a guess."""
    txt = open(os.path.join(ROOT, "script/stronger_FULL_voiceover_v02.txt")).read(); W_ = words(txt); fn = os.path.join(ROOT, "audio/ep03_words.json")
    if os.path.exists(fn): J = json.load(open(fn)); ts = J["t"]; end = J["end"]; assert len(ts) == len(W_), (len(ts), len(W_))
    else:
        ts, x = [], .15
        for m in re.finditer(r"([A-Za-z0-9$'’-]+)([^A-Za-z0-9$'’-]*)", txt): ts.append(x); x += .085 + .042 * len(m[1]) + (.34 if re.search(r"[.!?\n]", m[2]) else .14 if "," in m[2] else 0) + (.25 if "..." in m[2] else 0) + (.2 if "\n" in m[2] else 0)
        end = x + 1.2
    N = [norm(a) for a in W_]; i = 0; out = []
    for s in SHOTS:
        a = [norm(q) for q in words(s["a"])]; j = next((j for j in range(i, len(N)) if N[j:j + len(a)] == a), None); assert j is not None, ("anchor not found", s["n"], s["a"], " ".join(W_[i:i + 12])); out.append(max(0, ts[j] - .07 + s.get("d", 0))); i = j + (0 if s.get("same") else 1)
    out[0] = 0.; A = [dict(s, t0=round(x * FPS) / FPS) for s, x in zip(SHOTS, out)]
    for s, n in zip(A, A[1:] + [dict(t0=round(end * FPS) / FPS)]): s["t1"] = n["t0"]
    return A
# ------------------------------------------------------------------ faces
FC = dict(
    calm=dict(open=.9, ms=.25, mw=.06), smug=dict(open=.58, tilt=.25, ms=.9, mx=.02, mw=.085, brow=-.1, browl=.7, browt=-.3), dead=dict(open=.60, ms=-.10, mw=.055, brow=-.25), shock=dict(open=1.15, pup=.62, mo=.62, mw=.055, ms=-.1, brow=1., teeth=0),
    oh=dict(open=1.1, pup=.75, mo=.22, mw=.03, ms=0, brow=.8, teeth=0), worry=dict(open=1., browt=.9, brow=.35, ms=-.7, mw=.055, sweat=1), sad=dict(open=.93, browt=1.1, brow=.2, ms=-.9, mw=.055, look=(0, -.45)), strain=dict(open=.32, browt=-1., brow=-.35, ms=-.4, mo=.34, mw=.105, teeth=2, sweat=1, blush=1),
    strain2=dict(open=0., happy=-.6, browt=-1., brow=-.3, ms=-.5, mo=.42, mw=.115, teeth=2, sweat=1, blush=1.3), happy=dict(HAPPY_, mo=.7), grin=dict(open=.95, ms=1., mw=.115, mo=.28, brow=.5, blush=1), proud=dict(open=0., happy=1., ms=1., mw=.09, brow=.4, blush=1), think=dict(open=.62, look=(-.5, .75), ms=-.2, mx=.03, mw=.045, browl=.7, brow=-.25),
    angry=dict(open=.60, tilt=.55, browt=-1.1, brow=-.35, ms=-.6, mw=.07), sleepy=dict(open=.34, ms=-.1, mw=.05, brow=.2), sleep=dict(open=0., ms=.3, mw=.045), cry=dict(open=0., happy=-1., browt=1.2, brow=.3, ms=-1., mo=.55, mw=.095, teeth=1, sweat=0), nerv=dict(open=1.05, ms=.9, mw=.11, mo=.20, teeth=2, browt=.8, brow=.6, sweat=1, pup=.75))
def F(k, **K): return {**FC[k], **K}
def talk(t, a=0., b=9., f=12.5, hi=.6, mw=.075, **K):
    on = smooth((t - a) / .06) * (1 - smooth((t - b) / .08)); v = (.18 + hi * abs(math.sin(t * f) * (.65 + .35 * math.sin(t * 5.3 + 1)))) * on; return dict(mo=v, mw=mw * (1 + .18 * math.sin(t * f * .7) * on), **K)
def blink(t, *at, o=1.): return o * min([1.] + [clamp(abs(t - x) / .07) for x in at])
# ------------------------------------------------------------------ extra people
def side_hair(n): return [(to_mesh("sd", join([E((.060, .17, .13), (q * .285, .08, -.01)) for q in (-1, 1)] + [E((.24, .07, .10), (0, .27, -.06))])), None)]
def side_stache(n): return side_hair(n)
def braids(n): return [(clay(n + "h", [cap((.165, -.02, -.20), .08)] + locks(SH, [(-12, .24, -62, .02, .055, .03), (-12, .22, 54, .06, .050, .03)], 1.06), .0105, 5, .35), None), (clay(n + "b", [E((.062, .062, .070), (q * (.335 + .012 * k), .04 - .01 * k, -.10 - .105 * k)) for q in (-1, 1) for k in range(4)], .0105, 3, .4), None), (to_mesh("bd", tube([(.322 * math.sin(a) * (1), -.03 + .06 * math.cos(a) * 0 + .0, .322 * math.cos(a)) for a in np.linspace(-1.9, 1.9, 40)], .026, 12)), "#ff8a1f"), (to_mesh("bt", join([E((.045, .045, .034), (q * .378, .0, -.47)) for q in (-1, 1)])), "#ff8a1f")]
def momhair(n): return [(clay(n + "h", [cap((.150, -.05, -.20), .085), E((.17, .15, .15), (.02, .20, .28)), E((.10, .09, .10), (.10, .26, .40)), tube([(-.10, -.20, .24), (.02, -.27, .27), (.16, -.24, .22), (.27, -.13, .08)], [.07, .075, .062, .018], 14)], .0105, 5, .35), None), (to_mesh("sc", tube([(.115 * math.cos(a) + .03, .20 + .10 * math.sin(a), .245 + .03 * math.cos(a)) for a in np.linspace(0, TAU, 30)], .026, 10)), "#ffcf33")]
def pigtails(n): return [(clay(n + "h", [cap((.150, .0, -.16), .075)] + locks(SH, [(0, .26, -58, .06, .055, .03), (0, .26, 58, .06, .055, .03)], 1.06) + [E((.085, .085, .17), (q * .40, .05, -.03)) for q in (-1, 1)], .0105, 5, .35), None), (to_mesh("tie", join([E((.040, .050, .050), (q * .318, .05, .06)) for q in (-1, 1)])), "#37d6c0")]
def topper(n): return side_hair(n) + [(to_mesh("th", join([lathe([(.47, .175), (.48, .195), (.30, .205), (.29, .22), (.285, .50), (.315, .66), (.0, .665)], 40)])), "#1f2f6e"), (to_mesh("thb", lathe([(.296, .225), (.296, .30)], 40)), "#ffb81f")]
def flatcap(n): return side_hair(n) + [(clay(n + "c", [head_mesh(SH, .095, (.14, .10, .06), 72, 48), E((.27, .22, .035), (0, -.26, .155))], .0105, 4, .4), "#2f8f6a")]
def bcap(n): return [(clay(n + "h", [cap((.14, .0, -.12), .055)], .0105, 4, .35), None), (clay(n + "c", [head_mesh(SH, .10, (.16, .10, .04), 72, 48), E((.19, .17, .028), (0, .38, .10))], .0105, 4, .4), "#ff4f3a")]
def stache(col, glass=None, tie=None, extra=None):
    def f(s):
        if col: s.add("ms", clay("ms", [tube([(0, -.318, -.095), (q * .06, -.325, -.088), (q * .125, -.300, -.112), (q * .165, -.268, -.090)], [.036, .038, .026, .008], 14) for q in (-1, 1)], .007, 4, .4), cel(col), s.neck, .8)
        if glass: glasses(glass)(s)
        if tie: s.decal("tie", lambda u: (0, 1.05 - .36 * u), .020, tie)
        if extra: extra(s)
    return f
def whistle(s): s.decal("cord", lambda u: (-.10 + .20 * u, 1.06 - .17 * math.sin(math.pi * u)), .006, "#fff6ea"); s.add("wh", ellipsoid_mesh((.030, .028, .026), (0, -.165, .885)), cel("#ffd23a"), s.body, .6)
ellipsoid_mesh = lambda r, c: to_mesh("em", ellipsoid(r, c, 20, 12))
def sash(s): s.decal("sash", lambda u: (-.15 + .30 * u, 1.05 - .42 * u), .030, "#ff3f4f")
def overalls(s):
    s.patch("bib", 0, .80, .21, .20, cel("#18b5a5", "#0c7f83")); [s.decal(f"st{q}", lambda u, q=q: (q * (.085 + .03 * u), .88 + .17 * u), .014, "#18b5a5") for q in (-1, 1)]; s.patch("pk", 0, .80, .085, .06, cel("#ff8a1f")); s.add("pen", to_mesh("pen", tube([(.335, -.10, .07), (.335, .12, .10)], .013, 8)), cel("#ffd23a"), s.neck, .6)
def inside_out(s):
    for x in (-.10, .10): s.decal(f"sm{x}", lambda u, x=x: (x * (1 + .1 * u), .62 + .42 * u), .0045, "#a8702a")
    for i in range(5): s.decal(f"zz{i}", lambda u, i=i: (-.118 + .236 * (i + u) / 5, .70 + .015 * (1 if i % 2 else -1) * (2 * u - 1)), .004, "#a8702a")
    def tag(c, w, h): rgb(c, "#ffffff"); c.paint(); ink(c, w * .05); c.rectangle(0, 0, w, h); c.stroke(); word(c, "INSIDE", w / 2, h * .42, h * .30, "Lilita One", "#e0342c"); word(c, "wash me", w / 2, h * .80, h * .26, "Gochi Hand", INKC)
    s.patch("tag", .045, 1.00, .085, .06, flat("#ffffff", "tag", _img("tag", 200, 140, tag)))
def backwards(s):
    """two back pockets where the front should be"""
    for q in (-1, 1): s.objs.append(add(s.name + f"bp{q}", to_mesh("bp", rbox((.070, .012, .075), (q * .095, -.095, .49), .005)), cel("#4a63b8"), s.root, .006)); s.objs[-1]["ink"] = .6
def cape(s):
    n, m = 14, 12; V = np.zeros(((n + 1) * (m + 1), 3)); fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; s.cp = s.add("cape", to_mesh("cape", (V, fs)), cel("#e8283c", "#9c1440"), s.body, .9); s.cp.modifiers["ink"].offset = 0
    s.add("cknot", to_mesh("ck", tube([(-.15, -.06, 1.06), (-.08, -.15, 1.03), (.08, -.15, 1.03), (.15, -.06, 1.06)], .020, 10)), cel("#e8283c", "#9c1440"), s.body, .7); s.add("cb", ellipsoid_mesh((.032, .018, .032), (0, -.168, 1.03)), cel("#ffcf33"), s.body, .6)
def cape_wave(k, T_, wind=.5):
    n, m = 14, 12; V = []
    for j in range(m + 1):
        v = j / m
        for i in range(n + 1): u = i / n * 2 - 1; w_ = .16 + (.34 + .22 * wind) * v ** .8; V.append((u * w_ + .02 * math.sin(T_ * 5 + v * 4) * v, .11 + .10 * v + wind * .42 * v ** 1.3 + .05 * v * math.sin(T_ * 8 - v * 6 + u * 2), 1.08 - v * (.80 - .22 * wind)))
    k.cp.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); k.cp.data.update()
HK = dict(hair=hero_hair, hairc="#7a3c16", top="#ffc60a", topsh="#e08e06", pants="#2b3a78", shoes="#ffffff", hood=True, iris="#17a34a")
CAST.update(
    hero_i=lambda: Kid("hero_i", **{**HK, "top": "#ffe7a3", "topsh": "#e0a85a"}, extra=lambda s: (hero_extra(s), inside_out(s))), hero_c=lambda: Kid("hero_c", **HK, extra=cape), hero_b=lambda: Kid("hero_b", **HK, extra=backwards),
    maya=lambda: Kid("maya", skin="#b8743f", hair=braids, hairc="#241631", top="#fff1d6", topsh="#d9a98a", sleeves="#ff6b57", pants="#18b5a5", shoes="#ffcf33", h=.97, iris="#8a5a1a", lash=True, extra=overalls),
    mom=lambda: Kid("mom", skin="#f6bd8b", hair=momhair, hairc="#7a3c16", top="#ff6a4d", topsh="#b8323f", pants="#1e4f8f", shoes="#ffe3c2", h=1.20, wide=1.02, iris="#17a34a", lash=True),
    coach=lambda: Kid("coach", skin="#e39a6a", hair=side_hair, hairc="#5a3320", top="#e8332e", topsh="#9a1838", pants="#e8332e", shoes="#ffffff", h=1.26, wide=1.55, iris="#5a3a20", extra=stache("#5a3320", extra=whistle)),
    jan=lambda: Kid("jan", skin="#c98352", hair=flatcap, hairc="#b9bdc9", brow="#8d909c", top="#2f8f6a", topsh="#17564f", pants="#2f8f6a", shoes="#3a2a24", h=1.18, wide=1.1, iris="#3a6fb0", extra=stache("#c9ccd6")),
    teach=lambda: Kid("teach", skin="#8a5230", hair=bun, hairc="#9aa0b4", top="#f0a81f", topsh="#b8621a", skirt="#8f2f4f", pants="#5a2f3f", shoes="#2f1f2f", h=1.18, iris="#4a3018", lash=True, extra=glasses("#17b5a5")),
    prin=lambda: Kid("prin", skin="#ffd3b0", hair=side_hair, hairc="#a8663a", top="#7c1f3f", topsh="#4a1038", pants="#4a1a34", shoes="#1d1b25", h=1.24, wide=1.25, iris="#3a6fb0", extra=stache(None, glass="#2b2233", tie="#ffcf33")),
    mayor=lambda: Kid("mayor", skin="#f0b08a", hair=topper, hairc="#e9e6f2", brow="#c9c4d6", top="#1f2f6e", topsh="#131a4a", pants="#1f2f6e", shoes="#15122a", h=1.16, wide=1.5, iris="#3f9e5a", extra=stache("#f2eef8", extra=sash)),
    uncle=lambda: Kid("uncle", skin="#f0a878", hair=bcap, hairc="#4a2a1a", top="#1fb58f", topsh="#0f6f72", pants="#e8c48a", shoes="#7a4a24", h=1.22, wide=1.5, iris="#5a3a20", extra=stache("#4a2a1a")),
    sis=lambda: Kid("sis", skin="#f2ad7c", hair=bob, hairc="#ffd65c", brow="#c98a1c", top="#c4203a", topsh="#7a1038", pants="#3a4150", shoes="#ffffff", h=.80, iris="#2f8fe0", lash=True, extra=glasses("#17b5a5")),
    newk=lambda: Kid("newk", skin="#ffd9bd", hair=pigtails, hairc="#e2571f", top="#37d6c0", topsh="#168a94", pants="#7a2f5a", shoes="#ffffff", h=.95, iris="#3f9e5a", lash=True),
    driver=lambda: Kid("driver", skin="#c98352", hair=flatcap, hairc="#3a2a2a", top="#e07a1f", pants="#2b3a78", h=1.15, wide=1.3, iris="#3a6fb0", extra=stache("#3a2a2a")),
    kid1=lambda: Kid("kid1", skin="#e9a878", hair=brad_hair, hairc="#2f2230", top="#8a2fb0", topsh="#4a1a78", pants="#3a4150", shoes="#ffffff", h=.95, iris="#6b4420"),
    kid2=lambda: Kid("kid2", skin="#ffd3b0", hair=pigtails, hairc="#7a3c16", top="#ffb81f", pants="#1e4f8f", shoes="#ff5a4a", h=.88, iris="#2f8fe0", lash=True),
    sand=lambda: Kid("sand", skin="#a8683f", hair=beanie, hairc="#1f1820", top="#fff3df", pants="#2f2f3f", h=1.16, wide=1.2, iris="#5a3a20"))
class Cast(dict):
    def __missing__(s, k):
        q = CAST[k](); s[k] = q; q.pk = [o for o in getattr(q, "pack", [])]
        if k.startswith("hero") or k in ("ban", "newk"):       # own skin and sleeve colours, so they can glow
            old = q.skin; q.skin = old.copy(); so = q.slv; q.slv = so.copy()
            for o in q.objs:
                for sl in o.material_slots:
                    if sl.material is old: sl.material = q.skin
            for s_ in (-1, 1):
                for sl in q.arm[s_].material_slots:
                    if sl.material is so: sl.material = q.slv
                for sl in q.cuff[s_].material_slots: pass
            q.base = {m: [tuple(n.inputs[i].default_value) for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeMix" for i in (6, 7)] for m in (q.skin, q.slv)}
        return q
def glowmat(q, m, col, k):
    c = (*lin(hexc(col)), 1); i = 0
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMix":
            for j in (6, 7):
                b = q.base[m][i]; i += 1
                if not n.inputs[j].is_linked and n.inputs[6].is_linked is False: n.inputs[j].default_value = tuple(lerp(x, y * (1 if j == 7 else .62), k) for x, y in zip(b, c))
def red(nm, k): q = G.c[nm]; glowmat(q, q.skin, "#ff3a1e", k); G.hotted.add(nm)
def hot(nm, k, col="#ff5a10"): q = G.c[nm]; glowmat(q, q.slv, col, k); G.hotted.add(nm)
# ------------------------------------------------------------------ crowd: many simple people in a few moving pieces
def crowd_build(name, pts, seed=1, groups=5, laughk=1., hmin=.85, hmax=1.15, scream=False):
    """pts: (x, y, z, yaw). Returns object with two looks: laughing and still"""
    r = random.Random(seed); skins = ("#f6bd8b", "#8a5230", "#ffd3b0", "#c98352", "#a8683f", "#e9a878"); hairs = ("#2b1714", "#7a3c16", "#ffd65c", "#e8571f", "#26222e", "#c9571f"); tops = ("#ff4f3a", "#1fa8e0", "#ffb81f", "#2fb56a", "#ff7ab0", "#14a89a", "#f26a1f", "#fff1d6", "#3d4fe0", "#c4203a")
    def face(kind):
        def f(c, w, h):
            c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); ink(c, w * .045)
            if kind and scream:
                for x in (.28, .72): dot(c, w * x, h * .34, w * .155, "#ffffff", w * .035, h * .185); dot(c, w * x, h * .35, w * .04, INKC)
                dot(c, w / 2, h * .76, w * .15, "#6d1020", w * .03, h * .20); dot(c, w / 2, h * .88, w * .08, "#ff6f7d", 0, h * .05)
            elif kind:
                for x in (.28, .72): c.arc(w * x, h * .40, w * .13, math.pi * 1.08, math.pi * 1.92); c.stroke()
                c.arc(w / 2, h * .58, w * .25, 0, math.pi); c.close_path(); rgb(c, "#6d1020"); c.fill_preserve(); ink(c, w * .03); c.stroke(); rgb(c, "#ffffff"); c.rectangle(w * .29, h * .59, w * .42, h * .055); c.fill(); dot(c, w / 2, h * .78, w * .10, "#ff6f7d", 0, h * .04)
            else:
                for x in (.30, .70): dot(c, w * x, h * .42, w * .145, "#ffffff", w * .035, h * .165); dot(c, w * x, h * .43, w * .06, INKC)
                c.move_to(w * .40, h * .78); c.line_to(w * .60, h * .78); c.stroke()
        return flat("#ffffff", f"cf{kind}{scream}", _img(f"cf{kind}{scream}", 160, 160, f), alpha=True)
    mats = []; mi = lambda m: mats.index(m) if m in mats else (mats.append(m), len(mats) - 1)[1]; B = [dict(V=[], F=[], M=[], U=[]) for _ in range(groups * 3)]
    def put(b, VF, m, uv=None): n = sum(len(v) for v in b["V"]); b["V"].append(np.array(VF[0], float)); b["F"] += [tuple(i + n for i in f) for f in VF[1]]; b["M"] += [mi(m)] * len(VF[1]); b["U"] += list(uv) if uv is not None else [(0, 0)] * len(VF[0])
    for k, (x, y, z, yw) in enumerate(pts):
        g = k % groups; s = r.uniform(hmin, hmax); c_, s_ = math.cos(math.radians(yw)), math.sin(math.radians(yw)); sk, hc, tp = r.choice(skins), r.choice(hairs), r.choice(tops); ht = r.randrange(4)
        def X(VF): V = np.array(VF[0], float) * s; return np.stack([x + V[:, 0] * c_ - V[:, 1] * s_, y + V[:, 0] * s_ + V[:, 1] * c_, z + V[:, 2]], 1), VF[1]
        b = B[g]; put(b, X(lathe([(.15, .30), (.20, .36), (.20, .75), (.16, 1.03), (.06, 1.10)], 12, 1, .78)), cel(tp)); put(b, X(ellipsoid((RX, RY, RZ), (0, 0, 1.38), 24, 16)), cel(sk)); hv = ellipsoid((RX * 1.10, RY * 1.12, RZ * 1.08), (0, .05, 1.43), 26, 18); q_ = np.array(hv[0], float); th_ = 1.47 if ht else 1.38; dd = np.clip((th_ - (q_[:, 2] + .55 * q_[:, 1])) / .05, 0, 1)[:, None]; cc = np.array((0, .02, 1.40)); q_ = q_ * (1 - dd) + (cc + (q_ - cc) * .86) * dd; put(b, X((q_, [f for f in hv[1] if min(dd[i, 0] for i in f) < 1])), cel(hc))
        if ht == 1: put(b, X(ellipsoid((.11, .11, .11), (0, .08, 1.76), 10, 7)), cel(hc))
        if ht == 2: [put(b, X(ellipsoid((.10, .10, .12), (q * .31, .06, 1.46), 10, 7)), cel(hc)) for q in (-1, 1)]
        for q in (-1, 1): put(b, X(tube([(q * .10, 0, .36), (q * .10, 0, .04)], .06, 7)), cel("#2b3a78")); put(b, X(ellipsoid((.06, .10, .05), (q * .10, -.04, .05), 8, 5)), cel("#fff6ea"))
        up = r.random() < .35
        for q in (-1, 1): put(b, X(tube([(q * .16, 0, 1.0), (q * .27, -.05, .84 if not up else 1.05), (q * (.12 if not up else .30), -.24 if not up else -.05, .80 if not up else 1.32)], .055, 7)), cel(tp)); put(b, X(ellipsoid((.055, .055, .055), (q * (.10 if not up else .30), -.28 if not up else -.06, .80 if not up else 1.38), 8, 6)), cel(sk))
        gx, gz = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7)); px, pz = gx.ravel() * .215, gz.ravel() * .20; V = np.stack([px, -RY * np.sqrt(np.clip(1 - (px / RX) ** 2 - (pz / RZ) ** 2, .05, 1)) - .010, 1.375 + pz], 1); fs = [(j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i) for j in range(6) for i in range(6)]; uv = [(a, b_) for b_ in np.linspace(0, 1, 7) for a in np.linspace(0, 1, 7)]
        for kd in (0, 1): put(B[groups * (1 + kd) + g], X((V, fs)), face(kd), uv)
    R = P(); R.n = groups; R.ob = []
    for i, b in enumerate(B):
        if not b["V"]: R.ob.append(None); continue
        me = to_mesh(name + str(i), (np.vstack(b["V"]), b["F"])); me.materials.clear(); used = sorted(set(b["M"])); [me.materials.append(mats[u]) for u in used]; o = bpy.data.objects.new(name + str(i), me); bpy.context.scene.collection.objects.link(o); u = me.uv_layers.new(name="UV").data; li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li); u.foreach_set("uv", np.array(b["U"], np.float32)[li].ravel()); me.polygons.foreach_set("material_index", np.array([used.index(q) for q in b["M"]]))
        if i < groups: md = o.modifiers.new("ink", "SOLIDIFY"); md.thickness = -.014; md.offset = 1; md.use_flip_normals = True; md.use_rim = False; n0 = len(me.materials); me.materials.append(T.ink_mat()); md.material_offset = n0
        if i >= groups: o.visible_shadow = False
        R.ob.append(o)
    R.all = [o for o in R.ob if o]; crowd_show(R, False); return R
def crowd_show(R, on, lau=1., T_=0., amp=1., d=None):
    for i, o in enumerate(R.ob):
        if o is None: continue
        g = i % R.n; k = i // R.n; o.hide_render = not on or (k == 1 and lau) or (k == 2 and not lau); b = abs(math.sin(T_ * (8.5 + .7 * g) + g * 1.3)); o.location = (0, 0, .05 * b * amp); o.rotation_euler = (0, 0, 0)
        if k == 0 and d and "ink" in o.modifiers: o.modifiers["ink"].thickness = -clamp(.085 * d / G.lens, .006, .05)
# ------------------------------------------------------------------ stage
LIGHT = {"day": ((.54, .46, .66), (1, .88, .60), 2.9, (-.48, .60, -.72)), "warm": ((.62, .48, .56), (1, .82, .52), 2.6, (.42, .62, -.70)), "out": ((.52, .58, .82), (1, .93, .74), 3.4, (-.40, .55, -.74)), "sunset": ((.66, .44, .62), (1, .70, .42), 3.0, (.62, .52, -.48)), "night": ((.24, .28, .62), (.70, .78, 1.), 1.5, (.45, .55, -.70)), "bridge": ((.30, .30, .78), (.74, .76, 1.), 2.3, (.38, .62, -.68)), "chess": ((.85, .72, .80), (1, .9, .7), .8, (.1, .75, -.6)), "flat": ((.80, .76, .80), (1, .95, .82), 2.0, (-.3, .6, -.75))}
def light(k, amb=1., sun=1.): a, c, e, d = LIGHT[k]; w = G.w; w.wb.inputs[0].default_value = (*[x * amb for x in a], 1); w.sun.data.color = c; w.sun.data.energy = e * sun; w.sun.matrix_world = Vector(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
PLACES = {}
def place(name, lit="day", bg="#45b4ff"):
    def d(f): PLACES[name] = (f, lit, bg); return f
    return d
def build(pl, W_=1920):
    f, lit, bg = PLACES[pl]; w = O.W(); w.sc, w.cam, w.sun = start((1920, 1080), 8, ((-.48, .60, -.72), 2.9, 1.0), bg); old = O.start, O.hallway, O.kitchen, O.CAST; O.start = lambda *a: (w.sc, w.cam, w.sun); O.hallway = O.kitchen = lambda: None; O.CAST = {}; q = O.build(); O.start, O.hallway, O.kitchen, O.CAST = old
    for k in q.__dict__:
        if k not in ("c", "h", "k"): w.__dict__[k] = q.__dict__[k]
    w.wb = w.sc.world.node_tree.nodes["Background"]; w.sc.eevee.use_raytracing = False; w.sc.eevee.shadow_pool_size = "256"; w.sc.eevee.shadow_resolution_scale = .5; w.cam.data.clip_end = 900; w.cam.data.clip_start = .05; G.w, G.c, G.hotted, G.pl, G.lit, G.lens, G.X = w, Cast(), set(), pl, lit, 35, 0.; G.reset = []; G.crowd = {}; G.confetti = False
    w.smk = [quadobj("smk", 1., 1., m) for m in (BU.smoke_mats() * 4)]; gs = blended(glow_img("gspk", "#ffe9a0", .9)); w.glo = [quadobj("glo", 1., 1., gs) for _ in range(3)]; ho = blended(glow_img("ghot", "#ff6a1a", .85, 1.6)); w.hoto = [quadobj("hoto", 1., 1., ho) for _ in range(4)]
    V = []; N_ = 5
    for i in range(N_ * 2): a = math.pi / 2 + i * math.pi / N_; r_ = (.062, .027)[i % 2]; V.append((r_ * math.cos(a), 0, r_ * math.sin(a)))
    w.star = [prop("star", (np.array(V + [(0, 0, 0)]), [(i, (i + 1) % 10, 10) for i in range(10)]), flat("#ffd21f"), None, 0) for _ in range(2)]; w.tear = [prop("tear", ellipsoid(1., seg=10, rings=7), flat("#8fe3ff"), None, 0) for _ in range(8)]
    G.pools = w.pen + w.puff + w.tile + w.drip + w.spark + w.smk + w.glo + w.hoto + w.star + w.tear + [w.tp, w.roll, w.crack, w.carton]; w.crack.visible_shadow = False
    w.P = f(w) or P(); light(lit); w.sc.render.resolution_x, w.sc.render.resolution_y = W_, W_ * 9 // 16; return w
def act(nm, pos=(0, 0), pack=None, face=None, **K):
    G.on.add(nm); q = G.c[nm]; K.setdefault("br_", math.sin(G.T * 2.2 + hash(nm) % 7 if False else G.T * 2.2)); q.pose(pos=(G.X + pos[0], pos[1]), face=face, **({**K, **{k: (G.X + K[k][0], K[k][1], K[k][2]) for k in ("RW", "LW") if K.get(k) is not None}}))
    if pack is not None: G.nopack[nm] = not pack
    if nm == "hero_c": cape_wave(q, G.T, K.get("wind", .5) if False else G.wind)
    return q
def cam(e, g, lens, roll=0., sh=0., f=None, st=6.):
    T_ = G.T; w = G.w; s_ = sh + .0035 * (abs(e[1] - g[1]) + 1) ** .5; lens *= float(os.environ.get("ZOOM", 1)); e = (G.X + e[0] + s_ * wob(T_, 1, 2.2 if sh < .01 else 11), e[1], e[2] + s_ * wob(T_, 2, 2.0 if sh < .01 else 12)); g = (G.X + g[0], g[1], g[2]); camera(w.cam, e, g, lens, roll); G.eye, G.lens = Vector(e), lens; G.foc = ((Vector(g) - G.eye).length if f is None else f, st)
def XY(v): return (G.X + v[0], v[1], v[2])
def at(o, loc, rot=(0, 0, 0), sc=1.): o.location = XY(loc); o.rotation_euler = rot; o.scale = (sc,) * 3 if not isinstance(sc, tuple) else sc; return o
def sparks(c_, t0, r0=.10, r1=.30, n_=9):
    q = G.t - t0; c_ = XY(c_)
    if 0 <= q < .28:
        for i, o in enumerate(G.w.spark[:n_]): an = TAU * i / n_ + .3; u = smooth(q / .28); r = lerp(r0, r1, u); o.location = (c_[0] + r * math.cos(an), c_[1], c_[2] + r * math.sin(an)); o.rotation_euler = (0, math.pi / 2 - an, 0); s_ = 1.25 * (1 - u) + .05; o.scale = (s_, s_, s_ * 1.4)
def dust(c_, t0, r=.6, sz=.16, L=(0, 9), dur=.75, up=.35):
    """soft cartoon smoke"""
    q = G.t - t0; c_ = XY(c_)
    if 0 <= q < dur:
        N = L[1] - L[0]
        for i, o in enumerate(G.w.smk[L[0]:L[1]]): an = TAU * i / N + .4; u = 1 - (1 - q / dur) ** 2.5; s_ = 3.1 * sz * (1 - .25 * math.sin(i * 3)) * math.sin(math.pi * clamp(q / dur) ** .55) + .001; o.location = (c_[0] + math.cos(an) * r * u, c_[1] + math.sin(an) * r * .5 * u, c_[2] + .30 * s_ + r * up * u * (1 + .5 * math.sin(i * 2))); o.scale = (s_,) * 3
def chunks(c_, t0, v=1.5, sz=.06, n_=9, floor=.02):
    q = G.t - t0; c_ = XY(c_)
    if q > 0:
        for i, o in enumerate(G.w.tile[:n_]): an = i * .7 + .3; k = v * (.5 + .3 * math.sin(i * 2.2)); o.location = (c_[0] + math.cos(an) * k * q, c_[1] + math.sin(an) * k * q * .7, max(floor, c_[2] + v * (1.2 + .5 * math.cos(i * 3)) * q - 4.9 * q * q)); o.rotation_euler = (i + 7 * min(q, .6), i * 2 + 5 * min(q, .6), 0); s_ = sz * (1 + .3 * math.sin(i * 1.3)); o.scale = (s_,) * 3
def starry(nm, k=1.):
    bpy.context.view_layer.update(); N = G.c[nm].neck.matrix_world
    for q, o in zip((-1, 1), G.w.star): o.matrix_world = N @ Matrix.Translation((q * .108, -.322, .006)) @ Matrix.Rotation(.25 * math.sin(G.T * 6), 4, "Y") @ Matrix.Diagonal((1.25 * k, 1, 1.25 * k, 1))
def tears(nm, k=1.):
    bpy.context.view_layer.update(); N = G.c[nm].neck.matrix_world; D_ = N.to_3x3()
    for i, o in enumerate(G.w.tear): q = (G.T * 1.5 + i * .37) % 1; s = (-1, 1)[i % 2]; o.location = N @ Vector((s * (.13 + .16 * q), -.27 + .03 * q, -.03 - .42 * q * q + .03 * q)); s_ = .020 * k * math.sin(math.pi * min(1, q * 1.3 + .15)); o.scale = (s_, s_, s_ * 1.5)
def heat(pts, k):
    for o, p_ in zip(G.w.hoto, pts): o.location = XY(p_[:3]); s = p_[3] * (1 + .10 * math.sin(G.T * 13 + p_[0] * 9)) * k + .001; o.scale = (s,) * 3
def paper_on(foot, back=(0, 1), L=1.25, T_=None):
    """toilet paper stuck to a shoe at foot, trailing along 'back'"""
    w = G.w; t = G.T; fx_, fy, fz = XY(foot); b = Vector((back[0], back[1], 0)).normalized(); s_ = Vector((-b.y, b.x, 0)); V = []; Q_ = w.tpn
    for i in range(Q_): u = i / (Q_ - 1); d = u * L; sw = .05 * math.sin(d * 5 - t * 4) * u + .03 * math.sin(d * 3 + 1); z = max(.006, lerp(fz, .012, smooth(u * 2.4))) + .030 * u * (1 + math.sin(d * 11 + t * 8)) * (1 - .4 * u); c_ = Vector((fx_, fy, z)) + b * (d * .92) + s_ * sw; V += [tuple(c_ - s_ * .078), tuple(c_ + s_ * .078 + Vector((0, 0, .008 * math.sin(d * 9))))]
    E_ = (Vector(V[-1]) + Vector(V[-2])) / 2; w.roll.location = (E_.x, E_.y, .078); w.roll.rotation_euler = (0, math.pi / 2, math.atan2(b.y, b.x) - math.pi / 2); w.tp.location = (0, 0, 0); w.tp.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); w.tp.data.update()
def tap(x, t0, d=.2): return smooth((x - t0) / d)
def put_hand(nm, side, v):
    """world point near a hand: v in hand space"""
    bpy.context.view_layer.update(); return G.c[nm].hand[side].matrix_world @ Vector(v)
def hold(o, nm, side, loc=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    bpy.context.view_layer.update(); m = G.c[nm].hand[side].matrix_world; R_ = m.to_3x3().normalized().to_4x4(); o.matrix_world = Matrix.Translation(m @ Vector(loc)) @ R_ @ (Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")) @ Matrix.Diagonal((sc, sc, sc, 1))
def frame(f):
    w = G.w; T_ = (f + .5) / FPS; s = next((s for s in G.TLN if s["t0"] <= T_ < s["t1"]), G.TLN[-1]); D = s["t1"] - s["t0"]; G.T, G.t, G.D = T_, T_ - s["t0"], D; G.on, G.nopack, G.wind, G.boards, G.post, G.confetti = set(), {}, .5, [], [], False; [crowd_show(R, False) for R in G.crowd.values()]; far_ = lambda o: setattr(o, "location", (0, -400, 0))
    for o in G.pools + G.reset: far_(o); o.scale = (1, 1, 1) if o in G.reset else o.scale
    for nm in list(G.hotted): q = G.c[nm]; glowmat(q, q.skin, "#ffffff", 0); glowmat(q, q.slv, "#ffffff", 0)
    G.hotted.clear(); light(G.lit); G.w.sc.view_settings.exposure = 0; w.pre(G) if hasattr(w, "pre") else None; s["f"](G.t, clamp(G.t / D), D); w.late() if hasattr(w, "late") else None
    for nm, q in G.c.items():
        q.show(nm in G.on)
        if nm in G.on:
            d = (Vector((q.root.location.x, q.root.location.y, 1.2 * q.h)) - G.eye).length; q.ink(clamp(.100 * d / G.lens, .0028, .045))
            if G.nopack.get(nm):
                for o in q.pk: o.hide_render = True
    bpy.context.view_layer.update(); key_light(w.cam); cd = w.cam.data; fd, st = G.foc; cd.dof.use_dof = st < 20; cd.dof.focus_distance = max(.3, fd); cd.dof.aperture_fstop = st; props_ink(clamp(.085 * fd / G.lens, .0022, .05)); w.tp.modifiers["ink"].thickness = -.003; R_ = w.cam.matrix_world.to_3x3().to_euler()
    for o in w.smk + w.glo + w.hoto + G.boards: o.rotation_euler = R_
    for fn in G.post: fn()
    return s["n"]
def main():
    G.TLN = timeline(); m = sys.argv[1]
    if m == "list": [print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f} {s['pl']:9s} {s['n']:12s} {s['a']}") for s in G.TLN]; print(len(G.TLN), "shots", round(G.TLN[-1]["t1"], 1)); return
    W_, S_, O_ = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; pl = sys.argv[2]; os.makedirs(O_, exist_ok=True); t0 = time.time(); L = []
    if m == "still":      # still PLACE WIDTH SAMPLES OUT name@p,name@p | all[@p]
        for x in sys.argv[6].split(","):
            n, _, pp = x.partition("@"); L += [(int((s["t0"] + (s["t1"] - s["t0"]) * float(pp or .6)) * FPS), s["n"]) for s in G.TLN if s["pl"] == pl and (n == "all" or s["n"] == n)]
        if len(sys.argv) > 7: k, n = int(sys.argv[7]), int(sys.argv[8]); L = L[k::n]
    else:                 # work PLACE WIDTH SAMPLES OUT step [shot,shot]
        only = sys.argv[7].split(",") if len(sys.argv) > 7 else None; L = [(f, None) for s in G.TLN if s["pl"] == pl and (not only or s["n"] in only) for f in range(round(s["t0"] * FPS), round(s["t1"] * FPS)) if f % int(sys.argv[6]) == 0]; L = [q for q in L if not os.path.exists(f"{O_}/f_{q[0]:05d}.jpg")]
    if not L: return
    w = build(pl, W_); w.sc.eevee.taa_render_samples = S_; print("build", pl, round(time.time() - t0, 1), flush=True)
    for f, n in L:
        o = f"{O_}/{n}_{f:05d}.png" if m == "still" else f"{O_}/f_{f:05d}.jpg"
        if m == "work":
            if os.path.exists(o): continue
            try: os.close(os.open(o + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        t1 = time.time()
        try: nm = frame(f)
        except Exception as e:
            if m != "still": raise
            import traceback; traceback.print_exc(); print("!!", n, e, flush=True); continue
        w.sc.render.image_settings.file_format = "JPEG" if m == "work" else "PNG"; w.sc.render.image_settings.quality = 96; w.sc.render.filepath = o; bpy.ops.render.render(write_still=True); print("##", f, nm, round(time.time() - t1, 1), flush=True)

# ------------------------------------------------------------------ shorthand for the shot files
def walkp(ph, st=.24, lift=.075): f, hip, R, L, tw = walk(ph, st, lift); return dict(feet=f, hip=hip, R=R, L=L, twist=tw)
def runp(ph):
    f, hip, _, _, tw = walk(ph, .34, .20); s = math.cos(TAU * (ph + .03)); return dict(feet=f, hip=hip + .03, R=(-.27, -.14 + .24 * s, .86 + .12 * s), L=(.27, -.14 - .24 * s, .86 - .12 * s), hr="hold", hl="hold", twist=tw * 2, lean=(13, 0))
def tip(nm, pitch=0., roll=0., z=0., y=None):
    """tilt the whole body: -90 flat on the back, 90 flat on the face"""
    r = G.c[nm].root; yw = r.rotation_euler[2]; r.rotation_mode = "XYZ"; r.rotation_euler = (math.radians(pitch), math.radians(roll), yw); r.location.z = z
def orb(c, d, an=0., l=50, up=0., roll=0., push=.07, sh=0., st=3.5, f=None, drift=0.):
    """camera on a circle around c, an = degrees to the right, pushes in by 'push'"""
    p = clamp(G.t / G.D); d = d * (1 - push * p); a = math.radians(an + drift * p); cam((c[0] + d * math.sin(a), c[1] - d * math.cos(a), c[2] + up), c, l, roll, sh, f, st)
def crowd(k, lau=1., amp=1., d=8): crowd_show(G.crowd[k], True, lau, G.T, amp, d)
def kids(L, y0=0., x0=0., sd=0., K=1.): [act(nm, (x0 + x, y0 + y), yaw=yw, **laugh(G.t + sd, i * 1.3, K, kd)) for i, (nm, x, y, yw, kd) in enumerate(L)]

