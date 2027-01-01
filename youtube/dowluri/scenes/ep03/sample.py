"""EP03 sample: 'What if you got stronger every time someone laughed at you?'
sample.py still WIDTH SAMPLES OUTDIR f1,f2..  |  sample.py work WIDTH SAMPLES OUTDIR k n [step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); from sets import *; from cel import _img, key_light
FPS = 30
SH_ = [("hall", 0, 1.45), ("flex", 1.45, 2.62), ("dead", 2.62, 4.25), ("giggle", 4.25, 5.05), ("jar", 5.05, 6.55), ("snort", 6.55, 7.22), ("fridge", 7.22, 8.55), ("enter", 8.55, 10.25), ("shoe", 10.25, 11.80), ("ha", 11.80, 12.55),
       ("pencil", 12.55, 14.05), ("row", 14.05, 15.20), ("crack", 15.20, 16.50), ("reach", 16.50, 17.75), ("touch", 17.75, 19.25), ("rip", 19.25, 21.50), ("brad", 21.50, 22.65), ("then", 22.65, 23.95), ("now", 23.95, 25.20), ("slam", 25.20, 26.65),
       ("ring", 26.65, 28.20), ("clasp", 28.20, 29.60), ("all", 29.60, 31.15), ("smile", 31.15, 33.3)]
END = SH_[-1][2]; NF = int(END * FPS)
HAPPY = dict(open=0., happy=1., teeth=1, mw=.125, ms=1.)
def laugh(t, sd=0., k=1., kind=0, tgt=None):
    """a full-body laugh. kind 0 point, 1 belly, 2 knee slap, 3 hand on mouth, 4 fists"""
    f = 4.6 + .5 * math.sin(sd * 3); b = abs(math.sin(math.pi * f * (t + sd * .37))); q = .5 + .5 * math.sin(TAU * .55 * t + sd * 2); F = dict(HAPPY, mo=(.55 + .45 * b) * k, browt=-.3, brow=.3 + .3 * b, open=0.)
    d = dict(face=F, hip=-.03 * b * k, head=(6 * math.sin(t * 2.1 + sd), -10 * q * k - 3 * b, 7 * math.sin(t * 1.7 + sd * 2)), lean=(-7 * q * k + 3 * b, 3 * math.sin(t * 1.9 + sd)), sq=.035 * b * k)
    if kind == 0: d.update(R=(-.10 + .02 * b, -.47, 1.00 + .03 * b), hr="point", dirr=((.1, -1, .05), (0, -.1, -1)), L=(.14, -.20, .78), hl="relax", dirl=((-.9, -.3, .1), (0, 1, 0)))
    elif kind == 1: d.update(R=(-.10, -.215, .80 + .02 * b), L=(.10, -.215, .76 + .02 * b), dirr=((1, -.1, .1), (0, 1, 0)), dirl=((-1, -.1, .1), (0, 1, 0)))
    elif kind == 2: d.update(lean=(16 + 8 * b, 0), R=(-.16, -.30, .60 + .09 * b), hr="flat", dirr=((.1, -1, -.2), (0, 0, -1)), L=(.15, -.16, .62), dirl=((-.3, -.6, -.6), (0, .5, -1)), head=(0, 4 - 10 * b, 5 * math.sin(t * 3)))
    elif kind == 3: d.update(R=(-.165, -.345, 1.165 + .012 * b), hr="flat", dirr=((1, .02, .22), (0, 1, .1)), L=(.06, -.20, .80), dirl=((-1, -.1, .1), (0, 1, 0)), br=(-1, -.2, -.5)); F.update(mo=.30 + .25 * b, mw=.060, teeth=0)
    else: d.update(R=(-.20, -.24, .95 + .05 * b), L=(.20, -.24, .95 - .05 * b), hr="hold", hl="hold")
    return d
hy_ = lambda h: h.doorhome[1] + LW * .32
class W: pass
def build():
    w = W(); w.sc, w.cam, w.sun = start((1920, 1080), 8, ((-.48, .60, -.72), 2.9, 1.0)); w.h = hallway(); w.k = kitchen(); w.c = {n: CAST[n]() for n in CAST}
    w.tpv = None; n = 46; me = to_mesh("tp", (np.zeros((n * 2, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)])); w.tp = prop("tp", me, cel("#ffffff", "#c9bfe0")); w.tp.modifiers["ink"].offset = 0; w.tpn = n; w.roll = empty("roll"); prop("r1", lathe([(.030, -.055), (.075, -.055), (.075, .055), (.030, .055)], 28), cel("#ffffff", "#c9bfe0"), w.roll, .6); prop("r2", lathe([(.029, -.057), (.029, .057)], 20), cel("#c99a66"), w.roll, 0)
    w.pen = [empty("p0"), empty("p1")]
    for i, e in enumerate(w.pen): q = (-1, 1)[i]; prop("pn", tube([(0, 0, 0), (0, 0, .105)], .0135, 10), cel("#ffb31a", "#d97f12"), e, .5); prop("pt", lathe([(.0135, 0), (.011, .012), (.002, .035)], 10) if i else lathe([(.0145, 0), (.0145, .022), (.010, .026)], 10), cel("#f6dcb0" if i else "#ff6f91"), e, .5).location.z = .105; prop("sp", lathe([(.0135, -.012), (.006, -.022), (.004, -.03)], 7), cel("#f6dcb0"), e, .3)
    def crack(c, W_, H_):
        c.translate(W_ / 2, H_ / 2); r = random.Random(5)
        for k in range(11):
            a = k * TAU / 11 + r.uniform(-.2, .2); x = y = 0; L = r.uniform(.28, .48) * W_; P_ = [(0, 0)]
            for i in range(6): a += r.uniform(-.45, .45); x += L / 6 * math.cos(a); y += L / 6 * math.sin(a); P_.append((x, y))
            for i, (p, q) in enumerate(zip(P_, P_[1:])): ink(c, W_ * .022 * (1 - i / 6.5)); c.move_to(*p); c.line_to(*q); c.stroke()
    w.crack = prop("ck", (np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)]), [(0, 1, 2, 3)]), flat("#ffffff", "crk", _img("crk", 700, 700, crack), alpha=True), None, 0); uv = w.crack.data.uv_layers.new(name="UV").data; [setattr(uv[i], "uv", u) for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    w.puff = [prop("pf", ellipsoid(1., seg=16, rings=10), cel("#ffe6bd", "#efbf8c"), None, .45) for _ in range(12)]; w.tile = [prop("sh", rbox((1., .8, .28), (0, 0, 0), .05), cel("#f7cfa6"), None, .5) for _ in range(9)]
    w.drip = [prop("dr", ellipsoid(1., seg=12, rings=8), cel("#ffffff", "#cfd8f0"), None, .4) for _ in range(14)]; w.carton = empty("mc"); prop("m1", rbox((.085, .085, .13), (0, 0, .065), .006), cel("#ffffff"), w.carton, .7); prop("m2", rbox((.088, .088, .045), (0, 0, .05), .006), cel("#4fb3ff"), w.carton, 0); prop("m3", rbox((.085, .02, .05), (0, 0, .150), .006), cel("#4fb3ff"), w.carton, .7)
    w.spark = [prop("sk", rbox((.012, .012, .075), (0, 0, .0), .004), flat("#fff6c9"), None, 0) for _ in range(9)]; [setattr(m, "use_transparent_shadow", False) for m in bpy.data.materials]; w.sc.eevee.shadow_pool_size = "128"; w.sc.eevee.gi_irradiance_pool_size = "16"; w.sc.eevee.use_fast_gi = False; w.sc.eevee.use_raytracing = not os.environ.get("PV"); w.sc.eevee.ray_tracing_options.resolution_scale = "2"; return w
far = lambda o: setattr(o, "location", (0, -60, 0))
CL = [.036, .036, "hold", "grip", -.055, -.055]
def frame(w, fr):
    T_ = fr / FPS; n, a, b = next(s for s in SH_ if s[1] <= T_ < s[2] or s is SH_[-1]); t, D = T_ - a, b - a; p = t / D; c = w.c; on = set(); h = w.h; k = w.k
    def act(nm, **K): on.add(nm); c[nm].pose(**K)
    def cam(e, g, lens, roll=0., sh=0.):
        if sh: e = (e[0] + sh * wob(T_, 1, 11), e[1], e[2] + sh * wob(T_, 2, 12))
        camera(w.cam, e, g, lens, roll); w.eye, w.lens = Vector(e), lens
    for o in [w.tp, w.roll, k.isl, w.crack, k.jar, k.lid, k.broom, w.carton, h.table] + w.pen + w.puff + w.tile + w.drip + w.spark + h.screws: far(o)
    k.fridge.location = (k.X + .55, .75, 0); k.fridge.rotation_euler = (0, 0, 0); h.door.location = h.doorhome; h.door.rotation_euler = (0, 0, 0); br = math.sin(T_ * 2.2); blink = lambda o=1., at=(.9,): o * min([1] + [clamp(abs(T_ - x) / .07) for x in at])
    def sparks(c_, t0, r0=.10, r1=.30, n_=9, face=(0, -1, 0)):
        q = t - t0
        if 0 <= q < .28:
            for i, o in enumerate(w.spark[:n_]): an = TAU * i / n_ + .3; u = smooth(q / .28); r = lerp(r0, r1, u); o.location = (c_[0] + r * math.cos(an), c_[1], c_[2] + r * math.sin(an)); o.rotation_euler = (0, math.pi / 2 - an, 0); s_ = 1.25 * (1 - u) + .05; o.scale = (s_, s_, s_ * 1.4)
    def dust(c_, t0, r=.35, sz=.07, n_=12):
        q = t - t0
        if 0 <= q < .7:
            for i, o in enumerate(w.puff[:n_]): an = TAU * i / n_; u = 1 - (1 - q / .7) ** 2.5; o.location = (c_[0] + math.cos(an) * r * u, c_[1] + math.sin(an) * r * .8 * u, c_[2] + .05 + .10 * u * (1 + .5 * math.sin(i * 2))); s_ = sz * (1 - .3 * math.sin(i * 3)) * math.sin(math.pi * clamp(q / .7) ** .6) + .001; o.scale = (s_,) * 3
    def crowd(y0, sd=0., who=(("puff", -1.45, .0, 55, 0), ("red", -1.35, 1.1, 40, 3), ("bean", -1.5, 2.2, 45, 2), ("curl", 1.40, .3, -55, 0), ("bob", 1.35, 1.35, -45, 1), ("bun", 1.5, 2.4, -50, 0)), K=1.):
        for i, (nm, x, y, yw, kd) in enumerate(who): act(nm, pos=(x, y0 + y), yaw=yw, **laugh(t + sd, i * 1.3, K, kd))
    if n == "hall":
        f, hip, R, L, tw = walk(t * 1.15 + .05); y = 1.6 - .98 * t; act("hero", pos=(0, y), feet=f, hip=hip, R=R, L=L, twist=tw, head=(14 * math.sin(t * 3.2), 4, 0), face=dict(look=(.7 * math.sin(t * 3.2), 0), ms=-.35, mw=.06, browt=.55, brow=.3, open=blink(.95, (.6,)), blush=1)); crowd(-.3); cam((.35 - .2 * p, -3.9 + .55 * smooth(p), .78 + .1 * p), (0, .8, 1.12), 27, -2 + 2 * p)
    elif n == "flex":
        u = back(clamp((t - .12) / .30)); m = back(clamp((t - .48) / .28), 3.2); act("hero", pos=(0, 0), yaw=14, mus=1.05 * m, R=lerp((-.27, -.05, .60), (-.500, -.10, 1.25), u), hr="hold", dirr=((.25, -.05, 1), (.3, 1, 0)), br=(-.35, -.1, -1), al=1.12, L=(.245, -.05, .62), head=(-24 * smooth(t / .4), 6, -4 * m), hip=.012 * m, lean=(0, -3 * m), face=dict(look=(-.9, -.2 + .5 * m), openl=1.05 + .1 * m, open=1.05 + .1 * m, mo=.0 if t < .5 else .42, mw=.05, ms=-.1, brow=.9 * m, blush=1, pup=1 - .2 * m)); sparks((-.33, -.30, 1.10), .52, .17, .34); cam((-.50 + .12 * p, -2.35, 1.30), (-.16, 0, 1.22), 46 + 3 * p, 2)
    elif n == "dead":
        act("hero", pos=(0, 0), yaw=0, head=(0, 2 + 2 * smooth((t - .9) / .2), 9 * smooth((t - .72) / .25)), br_=br, face=dict(open=blink(.62, (3.05, 3.95)), look=(0, 0), ms=-.12, mw=.062, brow=-.25 + .95 * back(clamp((t - .75) / .2)), browl=-.25, blush=1)); cam((0, -2.25 + .28 * p, 1.40), (0, 0, 1.33), 62)
    elif n == "giggle":
        d = laugh(t, .4, .9, 3); act("puff", pos=(-1.2, 1.2), yaw=22, **d); cam((-.55, -.95 + .1 * p, 1.18), (-1.2, 1.2, 1.14), 62, -3); act("red", pos=(-1.75, 2.5), yaw=30, **laugh(t, 2., .7, 1))
    elif n == "jar":
        X, Y, Z = k.X - .75, -.80, .925; k.isl.location = (X + .1, -.72, 0); tw = key(t, (0, 0), (.25, -8), (.50, 26, "back")); pop = .62; q = t - pop; J = (X, Y, Z + .002); k.jar.location = J; k.jar.rotation_euler = (0, 0, math.radians(-tw * .2)); up = 0 if q < 0 else 2.9 * q - 4.2 * q * q; k.lid.location = (X + .55 * max(0, q), Y, J[2] + .188 + up); k.lid.rotation_euler = (2.6 * max(0, q), 1.2 * max(0, q), math.radians(tw * 2))
        rh = (X - .135, Y + .01, J[2] + .245) if q < 0 else (X - .135 - .16 * smooth(q / .2), Y - .02, J[2] + .245 + .24 * back(clamp(q / .22))); pu = q > 0; act("hero", pos=(X + .04, Y + .56), yaw=0, lean=(9 - 12 * (pu and smooth(q / .15)), 0), RW=rh, LW=(X + .185, Y + .05, J[2] + .10), hr="grip" if not pu else "open", hl="grip", al=1.42, dirr=((.95, -.12, -.16), (.1, .1, -1)) if not pu else ((-.1, -.2, 1), (0, -1, 0)), dirl=((-.45, -.9, 0), (-1, .2, 0)), head=(0, 12 - (20 * smooth(q / .15) if pu else 0), 0), face=dict(look=(-.1, -.7 if not pu else clamp(-.7 + 9 * q, -.7, .95)), ms=.1, mw=.06 if not pu else .055, mo=0 if not pu else .5, brow=-.3 if not pu else .9, browt=-.5 if not pu else 0, open=.75 if not pu else 1.1, pup=1 if not pu else .75)); sparks((X, Y - .15, J[2] + .25), pop, .12, .34); cam((X + .30 - .1 * p, Y - 2.2, 1.44), (X + .03, Y + .2, 1.27), 41 + 2 * p)
    elif n == "snort":
        d = laugh(t + .2, 1.1, 1., 4); d.update(RW=None, R=(-.13, -.30, 1.02), hr="grip", dirr=((.3, -.9, .1), (1, .2, 0)), L=(.16, -.2, .84), hl="relax"); d["face"] = dict(d["face"], mo=.62, mw=.095, open=0); d["head"] = (4, -8 + 16 * math.exp(-t * 9), 5); act("bean", pos=(1.1, 1.6), yaw=-18, **d); w.carton.location = (1.04, 1.18, 1.0); w.carton.rotation_euler = (.35, .2, .3)
        NM = c["bean"].neck.matrix_world; bpy.context.view_layer.update(); NM = c["bean"].neck.matrix_world; no = NM @ Vector((0, -.315, -.075)); R3 = NM.to_3x3().normalized()
        for i, o in enumerate(w.drip):
            q = t - .10 - .013 * i; sd_ = (-1, 1)[i % 2]
            if not 0 < q < .5: o.location = (0, -60, 0); continue
            v = R3 @ Vector((sd_ * (.22 + .5 * ((i * 7) % 5) / 5), -1.1 - .5 * ((i * 3) % 4) / 4, -.55 + .35 * ((i * 5) % 3))); pp_ = no + R3 @ Vector((sd_ * .016, 0, 0)) + v * q + Vector((0, 0, -2.6 * q * q)); o.location = pp_; vel = v + Vector((0, 0, -5.2 * q)); s_ = (.011 + .006 * ((i * 7) % 4) / 3) * smooth(q / .05); o.rotation_euler = vel.to_track_quat("Z", "Y").to_euler(); o.scale = (s_, s_, s_ * 2.8)
        cam((.62, -.62 + .1 * p, 1.34), (1.07, 1.6, 1.37), 62, 4)
    elif n == "fridge":
        X = k.X + .30; bob = .012 * math.sin(t * 5); sw = math.sin(t * 7.5); fz = 1.79 + bob; k.fridge.location = (X - .12, .30, fz); k.fridge.rotation_euler = (0, math.radians(2.5 * math.sin(t * 3.1)), math.radians(-4)); act("hero", pos=(X + .10, .18), yaw=-6, mus=1., RW=(X - .34, .12, fz - .045), al=1.6, hr="flat", dirr=((0, .9, .35), (0, 0, 1)), br=(-1, -.2, .1), LW=(X + .47 + .10 * sw, -.10, .86), hl="hold", dirl=((-.8, -.5, -.1), (-.4, 1, 0)), head=(12 + 6 * sw, 11, 6), hip=bob - .05, hoff=(.03, -.05, -.03), face=dict(look=(.55 + .2 * sw, -.75), ms=.55, mw=.05, mo=.14, teeth=0, open=.72, brow=.35)); k.broom.location = (X + .52 + .16 * sw, -.16, .01); k.broom.rotation_euler = (.03, -.20 * sw - .05, 0); cam((X - .35, -5.6 + .35 * smooth(p), 1.30), (X - .02, .2, 1.84), 29)
        w.cat = None
    elif n == "enter":
        f, hip, R, L, tw = walk(t * 1.2 + .3); y = 8.6 - 1.03 * t; act("hero", pos=(0, y), feet=f, hip=hip, R=R, L=L, twist=tw, head=(0, -5, 3 * math.sin(t * 7)), face=dict(look=(.1, .1), ms=.9, mw=.10, mo=.18, brow=.5, open=blink(.85, (9.4,)), blush=1)); act("bun", pos=(1.35, 7.2), yaw=key(t, (0, -70), (1.0, -70), (1.3, -30)), face=dict(look=(-.9, -.1 - .7 * smooth((t - .9) / .2)), ms=.2 + .5 * smooth((t - 1.1) / .3), open=1.05, brow=.6), R=(-.2, -.1, .62), L=(.1, -.25, .85)); act("curl", pos=(1.45, 6.3), yaw=key(t, (0, -95), (.9, -95), (1.25, -25)), face=dict(look=(-.9, -.7 * smooth((t - .9) / .2)), ms=.3, open=1.05, brow=.6)); cam((-.55, 4.3 - .25 * t, .95), (.06, y, 1.12), 40, 1)
    elif n == "shoe":
        ph = t * 1.15 + .12; f, hip, R, L, tw = walk(ph); y = 2.4 - .985 * t; act("hero", pos=(0, y), feet=f, hip=hip, R=R, L=L, twist=tw, face={}); cam((1.45, y + .10, .58), (.02, y + .56, .16), 33, -1.5)
        ly, lz, lp = f[1][1:]; hx, hy, hz = .088, y + ly + .05, lz + .012; V = []; Q = w.tpn
        for i in range(Q): u = i / (Q - 1); s_ = u * 1.25; x = hx + .05 * math.sin(s_ * 5 - t * 5) * u + .03 * math.sin(s_ * 3 + 1); z = max(.006, lerp(hz, .012, smooth(u * 2.4))) + .030 * u * (1 + math.sin(s_ * 11 + t * 11)) * (1 - .4 * u); yy = hy + s_ * .92 + (ly * 0); V += [(x - .078, yy, z), (x + .078, yy + .012 * math.sin(i), z + .008 * math.sin(s_ * 9))]
        RL = Vector(V[-1]); w.roll.location = (RL.x - .068, RL.y + .03, .078 + .05 * abs(math.sin(t * 9))); w.roll.rotation_euler = (0, math.pi / 2, .15 * math.sin(t * 7)); w.tp.location = (0, 0, 0); w.tp.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); w.tp.data.update()
    elif n == "ha":
        u = back(clamp(t / .16)); d = laugh(t, 0., 1., 0); d.update(head=(0, -12 * u, 4), lean=(-8 * u, 0)); d["face"] = dict(d["face"], mo=.35 + .75 * u - .18 * abs(math.sin(t * 15)), mw=.145, open=0 if t > .1 else .8); act("brad", pos=(.25, 2.), yaw=-4, **{**d, "R": (-.13, -.52, 1.0)}); cam((-.10, -.15 + .25 * smooth(t / .2), 1.28), (.20, 2, 1.55), 40, -6, .006); act("red", pos=(-1.3, 3.4), yaw=20, **laugh(t, 1, 1, 1)); act("bob", pos=(1.5, 3.3), yaw=-20, **laugh(t, 2, 1, 1))
    elif n == "pencil":
        q = t - .58; m = back(clamp((t - .30) / .26), 2.6); H_ = Vector((-.10, -.44, 1.02)); act("hero", pos=(0, 0), yaw=0, mus=.9 * m, RW=tuple(H_), hr="hold", dirr=((1, -.15, .1), (0, .1, -1)), br=(-1, .1, -.5), L=(.25, -.04, .62), head=(-4, 11, 0), lean=(3, 0), face=dict(look=(-.25, -.9), open=.95 if q < 0 else 1.12, mo=0 if q < 0 else .36, mw=.05, ms=-.3, brow=.1 + .8 * clamp(q * 12), browt=.3, pup=1 - .25 * clamp(q * 10)))
        for i, o in enumerate(w.pen): s_ = (-1, 1)[i]; ce = H_ + Vector((.075, -.012, .012)); ce = ce + Vector((0, 0, s_ * .040)); q_ = max(0, q); o.location = ce + Vector((s_ * .35 * q_, -.25 * q_, s_ * .05 * clamp(q * 20) + (1.5 * q_ if i else -.3 * q_) - 4.5 * q_ * q_ * (1 if i else .9))); o.rotation_euler = (s_ * 7 * q_, (0 if s_ > 0 else math.pi) + .05 * m + s_ * 6 * q_, 0); o.scale = (1.25,) * 3
        sparks(tuple(H_ + Vector((.07, -.06, .01))), .58, .08, .24); cam((-.35, -2.05 + .12 * p, 1.22), (-.03, -.05, 1.18), 52)
    elif n == "row":
        crowd(1.0, .5, (("puff", -1.5, .0, 0, 0), ("curl", -.85, .55, 4, 1), ("red", -.15, .05, 0, 0), ("bean", .55, .6, -4, 2), ("bob", 1.15, .0, -8, 3), ("bun", 1.75, .6, -10, 0))); cam((-1.0 + 1.9 * smooth(p), -1.75, 1.0), (-.75 + 1.6 * smooth(p), 1.2, 1.10), 34, -4 + 7 * p, .004)
    elif n == "crack":
        hit = .30; u = smooth(t / hit); lift = .30 * math.sin(math.pi * clamp(t / hit)) ** 1.0; q = t - hit; act("hero", pos=(0, .25), feet=((-.10, lerp(.25, -.10, u), lift, -18 * (1 - u)), (.10, .12, 0, 0)), hip=-.05 * (q > 0) * math.exp(-max(q, 0) * 4) * math.cos(max(q, 0) * 16), face={}); cam((.52, -1.55, .24 + .05 * p), (-.06, .05, .15), 38, 2, .020 * math.exp(-max(0, q) * 6) * (q > 0))
        if q > 0:
            g = 1.7 * back(clamp(q / .16), 1.) ; w.crack.location = (-.10, .10, .007); w.crack.scale = (g, g, 1); dust((-.10, .10, 0), hit, .70, .058)
            for i, o in enumerate(w.tile): an = i * .7 + .3; v = .55 + .25 * math.sin(i * 2.2); o.location = (-.10 + math.cos(an) * (.15 + v * q), .10 + math.sin(an) * (.12 + v * q * .7), max(.02, (1.5 + .5 * math.cos(i * 3)) * q - 5.2 * q * q)); o.rotation_euler = (i + 7 * min(q, .5), i * 2 + 5 * min(q, .5), 0); s_ = .055 + .02 * math.sin(i * 1.3); o.scale = (s_,) * 3
    elif n in ("reach", "touch", "rip"):
        hx, hy, hz = h.doorhome[0] + .045, h.doorhome[1] + LW * .32, 1.07; hp = (-1.28, hy - .10)
        if n == "reach":
            u = smooth(t / 1.0); tr = .004 * math.sin(t * 40); act("hero", pos=hp, yaw=-90, LW=None, RW=lerp((-1.25, hy + .25, .68), (hx + .24, hy + .05 + tr, hz + .02), u), hr="grip", dirr=((-1, 0, .1), (0, -.9, -.2)), br=(-.6, .6, -.6), L=(.25, -.05, .62), head=(46, 4, -5), lean=(3, 0), face=dict(look=(-.85, -.3), open=.85, low=.10, browt=.55, brow=.25, ms=-.2, mw=.05, sweat=smooth(t / .5))); cam((-.55, hy - 2.25, 1.32), (-1.55, hy + .1, 1.24), 42 + 2 * p)
        elif n == "touch":
            u = smooth(t / .8); tr = .003 * math.sin(t * 46) * (1 - u); act("hero", pos=(-1.08, hp[1]), al=1.6, yaw=-90, RW=(hx + lerp(.24, .125, u) + .006, hy + .012 + tr, hz + .02 + .003 * math.sin(t * 39)), hr="grip", dirr=((-1, -.02, .05), (0, -.9, -.2)), br=(-.6, .6, -.6), L=(.25, -.05, .62), head=(18, 4, 0), face=dict(look=(-.6, -.3), sweat=1, browt=.5)); cam((hx + .62, hy - .95 + .08 * p, 1.22), (hx + .0, hy - .02, 1.12), 45, 3)
        else:
            q = t; u = back(clamp(q / .22), 1.6); v = smooth(q / .30); bx = lerp(h.doorhome[0], -1.42, u); by = lerp(h.doorhome[1], h.doorhome[1] - .30, v); z = .06 * u + .010 * math.sin(q * 5); rz = math.radians(-82 * v + 4 * math.sin(q * 9) * math.exp(-q * 2)); rt = math.radians(5 * u * math.cos(q * 6) * math.exp(-q * 1.4)); h.door.location = (bx, by, 1.05 + z); h.door.rotation_euler = (0, rt, rz); look = smooth((q - .95) / .22)
            hw = Matrix.Translation(h.door.location) @ h.door.rotation_euler.to_matrix().to_4x4() @ Vector((.075, LW * .32 + .075 * v, .01))
            act("hero", pos=(lerp(-1.28, -.80, v), hp[1] + .02), yaw=-90 + 42 * v + 14 * look, RW=tuple(hw), hr="grip", dirr=((-1, lerp(-.02, .35, v), .05), (0, lerp(-.9, .9, v) + .05, -.2)) if v < .5 else ((-1, .30, .05), (.3, .9, -.1)), br=(-.5, -.4, -.9), al=1.65, L=lerp((.25, -.05, .62), (.34, -.22, .98), back(clamp(q / .25))), hl="open", dirl=((.4, -.1, 1), (0, -1, 0)), mus=.6 * u, head=(lerp(40, 22, look), lerp(0, 2, look), -5 * look), lean=(-8 * math.exp(-q * 3) * u, 0), face=dict(look=(lerp(-.85, .05, look), lerp(-.2, 0, look)), open=1.12 if look < .5 else blink(.95, (20.95,)), pup=.72 + .2 * look, mo=.5 * (1 - look), mw=.055 + .03 * look, ms=-.1 - .7 * look, brow=1 - .2 * look, browt=.7 * look, blush=1, sweat=1))
            for i, o in enumerate(h.screws): v = (.9 + .2 * i, -.9 + .5 * i, 1.5 - .3 * i); o.location = (h.doorhome[0] + v[0] * q, h.doorhome[1] - .2 + v[1] * q, max(.01, 1.3 - .25 * i + v[2] * q - 4.9 * q * q)); o.rotation_euler = (9 * q, 7 * q, 0); o.scale = (1.6,) * 3
            dust((h.doorhome[0] + .05, h.doorhome[1], .9), 0, .4, .07); cam((-.55, hy - 3.35 + .2 * p, 1.22), (-1.22, hy - .02, 1.12), 38, -1, .016 * math.exp(-q * 7))
    elif n == "brad":
        u = smooth(p); act("brad", pos=(0, 2.2), yaw=0, R=(-.33, -.13, .70), L=(.33, -.13, .70), hr="hold", hl="hold", br=(-1, .5, 0), bl=(1, .5, 0), br_=br, lean=(-3, 0), head=(0, -4 + 2 * u, -5), face=dict(open=.55, tilt=.45, browt=-.9, brow=-.25, ms=.75, mx=.02, mw=.11, mo=.14 + .05 * u, teeth=1, look=(0, -.25))); act("bean", pos=(-1.25, 3.5), yaw=10, **laugh(t, 2., .7, 1)); act("curl", pos=(1.3, 3.6), yaw=-12, **laugh(t, 1., .7, 3)); cam((-.28 + .2 * u, -.35 + .2 * u, .50), (.0, 2.2, 1.28), 31, -3 + 3 * u)
    elif n in ("then", "now"):
        s_ = n == "then"; A, B = ("brad_s", "hero_s") if s_ else ("brad", "hero"); d = laugh(t + .3, .0, 1., 0); act(A, pos=(.52, 4.5), yaw=-52, **d); K = .66 if s_ else 1.; act(B, pos=(-.52, 4.38), yaw=22, R=(-.24, -.05, .62), L=(.24, -.05, .62), head=(8, 10, 4), br_=br, face=dict(look=(.5, -.15) if s_ else (.0, 0), open=blink(.72, (23.3, 24.5)), ms=-.9 if s_ else -.15, mw=.055, browt=1. if s_ else .1, brow=.4 if s_ else -.2, blush=1)); cam((.0, 1.02 + .15 * p, 1.10), (.02, 4.45, 1.04 if s_ else 1.10), 36)
    elif n in ("slam", "ring", "clasp", "smile"):
        h.table.location = (0, 4, 0); h.table.scale = (.86, 1, 1); C = Vector((0, 3.93, 1.215)); hit = .42 if n == "slam" else -9; q = t - hit; on_ = n != "slam" or q > -.02; g = (0, 0, 0)
        if n == "slam":
            u = smooth(t / hit); by = Vector((.06, 3.93, 1.27 + .42 * math.sin(math.pi * clamp(t / hit) * .9) * (q < 0))); act("brad", pos=(.84, 3.93), yaw=-74, al=1.25, lean=(4 + 8 * u, 0), RW=tuple(by), hr="open" if q < .0 else "grip", dirr=((-.12, -.05, 1), (-1, -.1, 0)), br=(.2, -.3, -1), LW=(.52, 3.68, .98), hl="flat", dirl=((-1, .1, 0), (0, 0, -1)), head=(30, -2, -6), face=dict(open=.5, tilt=.5, browt=-1., brow=-.3, ms=.9, mw=.12, mo=.22, look=(-.75, 0))); act("hero", pos=(-.74, 4.05), yaw=70, LW=(-.52, 3.72, .98), hl="flat", dirl=((1, 0, 0), (0, 0, -1)), R=(-.24, -.05, .62), head=(-30, -9 * (q > 0) * math.exp(-max(0, q) * 3), 0), hip=-.03 * (q > 0) * math.exp(-max(0, q) * 5) * math.cos(max(0, q) * 14), face=dict(open=1.1, look=(.75, .2), mw=.05, ms=-.5, browt=.8, brow=.6, pup=.8, sweat=1)); h.table.location = (0, 4, -.02 * (q > 0) * math.exp(-max(0, q) * 7) * math.cos(max(0, q) * 30)); cam((-.15 + .1 * p, 1.35, 1.20), (.02, 4, 1.27), 34, 0, .02 * (q > 0) * math.exp(-max(0, q) * 6))
        else:
            sq_ = smooth((t - .25) / .35) if n == "smile" else 0; tr = .002 * math.sin(T_ * 50); HC = C + Vector((tr, 0, 0)); ml = {"ring": .1, "clasp": .25 + .5 * smooth((t - .3) / .6), "smile": .8 + .5 * smooth(t / 1.6)}[n]
            act("brad", pos=(.84, 3.93), yaw=-74, al=1.25, lean=(12, 0), RW=(HC.x + CL[0], HC.y + .012, HC.z + CL[4]), hr=CL[2], dirr=((-.10, 0, 1), (-1, -.10, 0)), br=(.2, -.3, -1), LW=(.50, 3.68, .98), hl="flat", dirl=((-1, .1, 0), (0, 0, -1)), head=(30, -2, -6), br_=br, face=dict(open=.5, tilt=.5, browt=-1., brow=-.3, ms=.9, mw=.12, mo=.25, look=(-.75, 0)))
            sm = smooth((t - 1.05) / .35) if n == "smile" else 0; act("hero", pos=(-.72, 4.05), yaw=72 - (36 if n == "smile" else 0), al=1.75 if n == "smile" else 1.38, lean=(10, 0), RW=(HC.x - CL[1], HC.y - .012, HC.z + CL[5]), hr=CL[3], dirr=((.10, 0, 1), (1, .10, 0)), br=(-.2, -.3, -1), LW=(-.50, 3.70, .98), hl="flat", dirl=((1, 0, 0), (0, 0, -1)), mus=ml, head=((-34, 0, 0) if n != "smile" else (lerp(20, -22, smooth((t - .55) / .4)), 3, -6 * sm)), br_=br, face=dict(open=lerp(1.05, .58, sm) if n == "smile" else .95, tilt=.3 * sm, look=(lerp(.5, .05, smooth((t - .55) / .35)) if n == "smile" else .75, 0), mw=lerp(.05, .10, sm), ms=lerp(-.5, .95, sm), mx=.015 * sm, browt=lerp(.8, -.75, sm), brow=lerp(.6, -.05, sm), browl=.6 if sm < .5 else .6, sweat=1 - sm, pup=.85 + .15 * sm, blush=1))
            if n == "ring":
                who = (("puff", -1.55, -.35, 62, 0), ("curl", -1.25, .95, 28, 4), ("red", -.48, 1.35, 8, 1), ("bean", .36, 1.40, -6, 0), ("bun", 1.15, 1.05, -28, 2), ("bob", 1.62, -.25, -62, 3))
                for i, (nm, x, y, yw, kd) in enumerate(who): act(nm, pos=(x, 4 + y), yaw=yw, **laugh(t, i * 1.7, .8, kd))
                an = -.28 + .42 * smooth(p); cam((4.0 * math.sin(an), 4 - 4.3 * math.cos(an), 2.35 - .25 * p), (0, 4.15, 1.0), 31)
            elif n == "clasp": cam((-.05 + .12 * p, 2.15 + .12 * p, 1.30), (-.01, 4, 1.27), 44); act("red", pos=(-.5, 5.6), yaw=5, **laugh(t, 0, .8, 1)); act("bean", pos=(.5, 5.7), yaw=-5, **laugh(t, 1, .8, 0))
            else:
                act("puff", pos=(-1.35, 5.5), yaw=10, **laugh(t, 0, .8, 1)); act("red", pos=(-.35, 5.6), yaw=5, **laugh(t, 2, .8, 3)); e = smooth(p); cam((-.10 - .12 * e, 2.05 + .30 * e, 1.34), (-.62, 4, 1.33), 50 + 6 * e, -2 * e)
    elif n == "all":
        crowd(1.1, .2, (("bun", -1.55, .1, 6, 0), ("bob", -.9, .5, 4, 3), ("curl", -.25, .0, 0, 2), ("puff", .42, .35, -3, 0), ("bean", 1.05, .05, -6, 1), ("red", 1.7, .4, -10, 0)), 1.1); cam((.75 - 1.5 * smooth(p), -1.35 + .2 * p, .80), (.55 - 1.1 * smooth(p), 1.3, 1.18), 32, 5 - 9 * p, .006)
    for nm, q in c.items():
        q.show(nm in on)
        if nm in on: d = (Vector((q.root.location.x, q.root.location.y, 1.2 * q.h)) - w.eye).length; q.ink(clamp(.118 * d / w.lens, .0034, .0135))
    bpy.context.view_layer.update(); key_light(w.cam); move_motes(h, T_); cd = w.cam.data; bpy.context.view_layer.update(); cd.dof.use_dof = True; fo = {"jar": "hero", "flex": "hero", "dead": "hero", "giggle": "puff", "snort": "bean", "ha": "brad", "pencil": "hero", "reach": "hero", "rip": "hero", "brad": "brad", "smile": "hero", "enter": "hero", "hall": "hero", "fridge": "hero", "row": "red", "all": "curl", "slam": "brad", "then": "hero_s", "now": "hero"}.get(n); fwd = w.cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); FC = {"clasp": (0, 3.9, 1.2), "ring": (0, 3.9, 1.2), "shoe": (.07, w.tp.data.vertices[0].co.y + .05, .1), "touch": (-1.95, hy_(h), 1.1), "crack": (-.1, -.1, .1)}
    fp = Vector(FC[n]) if fo is None else c[fo].neck.matrix_world @ Vector((0, -.27, 0)); cd.dof.focus_distance = max(.3, (fp - w.eye).dot(fwd)); cd.dof.aperture_fstop = {"hall": 1.6, "ring": 1.8, "fridge": 2.8, "crack": 1.1, "shoe": 1.1, "row": 1.5, "slam": 1.6, "rip": 1.5, "clasp": 2.6, "all": 1.8, "jar": 1.8, "flex": 1.4, "smile": 1.5}.get(n, 1.2); inK = n in ("jar", "fridge"); h.ob.hide_render = inK; h.shaft.hide_render = True; h.mo.hide_render = n not in ("hall", "enter", "then", "now", "ring", "crack", "shoe"); d = {"jar": 2.2, "shoe": 1.3, "touch": .9, "crack": 1.8, "fridge": 5, "ring": 4.3, "pencil": 1.7, "rip": 3, "snort": 2.}.get(n, 2.4); props_ink(clamp(.118 * d / w.lens, .0024, .0135)); w.tp.modifiers["ink"].thickness = -.003; return n
if __name__ == "__main__":
    mode, W_, S_, O_ = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; t0 = time.time(); w = build(); w.sc.render.resolution_x, w.sc.render.resolution_y = W_, W_ * 9 // 16; w.sc.eevee.taa_render_samples = S_; os.makedirs(O_, exist_ok=True); print("build", round(time.time() - t0, 1), flush=True)
    if len(sys.argv) > 6 and mode == "still": CL[:] = eval(sys.argv[6])
    if mode == "still": L = [int(x) for x in sys.argv[5].split(",")]
    else: k_, n_ = int(sys.argv[5]), int(sys.argv[6]); st = int(sys.argv[7]) if len(sys.argv) > 7 else 1; L = list(range(0, NF, st))
    for f in L:
        o = f"{O_}/f_{f:05d}.jpg" if mode != "still" else f"{O_}/f_{f:05d}.png"
        if mode == "work":
            if os.path.exists(o): continue
            try: os.close(os.open(o + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        t1 = time.time(); nm = frame(w, f); w.sc.render.image_settings.file_format = "JPEG" if mode != "still" else "PNG"; w.sc.render.image_settings.quality = 96; w.sc.render.filepath = o; bpy.ops.render.render(write_still=True); print("##", f, nm, round(time.time() - t1, 1), flush=True)
