"""EP03 opening, v4: start at the crazy moment, joke through it, rewind.
sample3.py still WIDTH SAMPLES OUTDIR t1,t2 (seconds or shot names) | work WIDTH SAMPLES OUTDIR k n [step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); import sets
PAL = {"#ffe3a8": "#ffd39a", "#ff3f2e": "#0f8a86", "#1b4bb0": "#0d6f7c", "#3f92ff": "#3d4fe0", "#2f7ff0": "#3343c8", "#1a5cc8": "#ffb81f", "#123a8c": "#1d2577", "#fff3d8": "#7d6be0", "#ff6f5a": "#ffb81f", "#a4d9ff": "#118488", "#12a06c": "#e5861a", "#25c486": "#ffb42e", "#c9543a": "#ffb81f", "#a83d12": "#8a2f5a", "#ff7a14": "#e8622a"}
_s, _f = sets.soft, sets.floor_tex; sets.soft = lambda col, *a, **k: _s(PAL.get(col, col) if isinstance(col, str) else col, *a, **k); sets.floor_tex = lambda a, b, l: _f("#f1e9ff", "#2f3ca6", "#ffb81f")
sets.LOCK, sets.LOCK2, sets.FRAME = "#3d4fe0", "#3343c8", "#ffb81f"
import night; from night import *; from cel import key_light; import sample as O
FPS = 30
TL = [("smash", 1.20), ("city", 2.80), ("tilt", 4.40), ("chess", 5.75), ("move", 7.60), ("pull", 8.50), ("nope", 9.25), ("crane", 10.50), ("bye", 11.70), ("chief", 12.80), ("part", 13.90), ("feet", 15.10), ("you", 16.30), ("ban", 17.55), ("rep", 18.95), ("knuck", 20.00), ("look", 21.05), ("say", 22.05),
      ("gig", 22.85), ("sno", 23.65), ("allb", 24.75), ("up", 25.70), ("finger", 26.70), ("phone", 28.30), ("mom", 29.20), ("lib", 30.20), ("rew", 30.95), ("jar1", 32.30), ("jar2", 33.40), ("enter", 34.65), ("shoe", 36.10), ("row", 37.15), ("crack", 38.10)]
SH, a_ = [], 0.
for n_, b_ in TL: SH.append((n_, a_, b_)); a_ = b_
END = a_; NF = int(round(END * FPS)); OLD = {"enter": 8.62, "shoe": 10.30, "row": 14.06, "crack": 15.28}
NIGHT = {n for n, _, _ in SH[:26]} - {"chess", "move"}
laugh = O.laugh
def build():
    w = O.W(); S = lambda: set(bpy.data.objects); w.sc, w.cam, w.sun = start((1920, 1080), 8, ((-.48, .60, -.72), 2.9, 1.0), "#1e2390"); w.g = {}
    a = S(); w.h = hallway(); w.g["hall"] = S() - a; a = S(); w.k = kitchen(); w.g["kit"] = S() - a; a = S(); w.n = bridge(); w.g["night"] = S() - a; a = S(); w.ch = chess(); w.g["chess"] = S() - a
    w.c = {n: CAST[n]() for n in CAST if n not in ("hero_s", "brad_s")}; O_start = O.start, O.hallway, O.kitchen, O.CAST; O.start = lambda *a: (w.sc, w.cam, w.sun); O.hallway = lambda: w.h; O.kitchen = lambda: w.k; O.CAST = {}; q = O.build(); O.start, O.hallway, O.kitchen, O.CAST = O_start
    for k in q.__dict__:
        if k not in ("c",): w.__dict__[k] = q.__dict__[k]
    w.sc.eevee.use_raytracing = False; w.sc.eevee.shadow_pool_size = "256"; w.sc.eevee.shadow_resolution_scale = .25 if "--fast" in sys.argv else .5; w.cam.data.clip_end = 900; w.cam.data.clip_start = .05; w.all = {g: [o for o in v if o.type == "MESH" and not o.hide_render] for g, v in w.g.items()}; w.wb = w.sc.world.node_tree.nodes["Background"]; w.place = None; return w
far = lambda o: setattr(o, "location", (0, -60, 0)); NN = lambda x, y=0., z=0.: (X0 + x, y, z); E_ = lambda a, b, p: lerp(a, b, smooth(p))
PL = {"hall": ((.54, .46, .66), (1, .88, .60), 2.9, ((-.48, .60, -.72))), "night": ((.30, .30, .78), (.74, .76, 1.), 2.3, ((.38, .62, -.68))), "chess": ((.85, .72, .80), (1, .9, .7), .8, ((.1, .75, -.6)))}
def place(w, pl):
    if w.place == pl: return
    w.place = pl
    for g, L in w.all.items():
        for o in L: o.hide_render = g != pl
    a, c, e, d = PL["hall" if pl == "kit" else pl]; w.wb.inputs[0].default_value = (*a, 1); w.sun.data.color = c; w.sun.data.energy = e; w.sun.matrix_world = Vector(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
def span(o, a, b, s=1.): a, b = Vector(a), Vector(b); d = b - a; o.matrix_world = Matrix.Translation(a) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((d.length, s, s, 1))
def frame(w, fr):
    T_ = (fr + .5) / FPS; n, a, b = next(s for s in SH if s[1] <= T_ < s[2] or s is SH[-1]); t, D = T_ - a, b - a; p = t / D; c, h, k, N, C = w.c, w.h, w.k, w.n, w.ch
    if n in OLD:
        place(w, "hall"); O.frame(w, (OLD[n] + t) * FPS)
        for o in N.smk: far(o)
        if n == "crack":
            bpy.context.view_layer.update(); R_ = w.cam.matrix_world.to_3x3().to_euler()
            for o, q in zip(w.puff, N.smk): q.location = o.location.copy(); q.rotation_euler = R_; q.scale = (o.scale[0] * 2.9,) * 3; far(o)
        for o in w.g["kit"] | w.g["night"] | w.g["chess"]:
            if o.type == "MESH": o.hide_render = True
        for o in N.smk: o.hide_render = n != "crack"
        h.shaft.hide_render = True; h.mo.hide_render = True; return n
    pl = "night" if n in NIGHT else "chess" if n in ("chess", "move") else "kit"; place(w, pl); on = set(); br = math.sin(T_ * 2.2); blink = lambda o=1., at=(.5,): o * min([1] + [clamp(abs(t - x) / .07) for x in at]); foc = [None, 8.]
    for o in [w.tp, w.roll, k.isl, w.crack, k.jar, k.lid, k.broom, w.carton, h.table, N.ph] + w.pen + w.puff + w.tile + w.drip + w.spark + h.screws + N.rope + N.smk + N.rail + N.chk + [N.pr, N.pb, N.mic]: far(o)
    def act(nm, pos=(0, 0), **K): on.add(nm); c[nm].pose(pos=(X0 + pos[0], pos[1]) if pl == "night" else pos, **K)
    def cam(e, g, lens, roll=0., sh=0., f=None, st=8.):
        X = X0 if pl == "night" else 0; e = (X + e[0] + sh * wob(T_, 1, 11), e[1], e[2] + sh * wob(T_, 2, 12)); g = (X + g[0], g[1], g[2]); camera(w.cam, e, g, lens, roll); w.eye, w.lens = Vector(e), lens; foc[0], foc[1] = (Vector(g) - w.eye).length if f is None else f, st
    def dust(c_, t0, r=.35, sz=.07, L=w.puff, dur=.7):
        q = t - t0
        if pl == "night":
            if 0 <= q < dur:
                for i, o in enumerate(N.smk[L[0]:L[1]] if isinstance(L, tuple) else N.smk[:9]): an = TAU * i / (L[1] - L[0] if isinstance(L, tuple) else 9) + .4; u = 1 - (1 - q / dur) ** 2.5; s_ = 3.1 * sz * (1 - .25 * math.sin(i * 3)) * math.sin(math.pi * clamp(q / dur) ** .55) + .001; o.location = (c_[0] + math.cos(an) * r * u, c_[1] + math.sin(an) * r * .5 * u, c_[2] + .30 * s_ + r * .35 * u * (1 + .5 * math.sin(i * 2))); o.scale = (s_,) * 3
            return
        if 0 <= q < dur:
            for i, o in enumerate(L): an = TAU * i / len(L); u = 1 - (1 - q / dur) ** 2.5; o.location = (c_[0] + math.cos(an) * r * u, c_[1] + math.sin(an) * r * .8 * u, c_[2] + .05 + r * .3 * u * (1 + .5 * math.sin(i * 2))); s_ = sz * (1 - .3 * math.sin(i * 3)) * math.sin(math.pi * clamp(q / dur) ** .6) + .001; o.scale = (s_,) * 3
    def sparks(c_, t0, r0=.10, r1=.30, n_=9):
        q = t - t0
        if 0 <= q < .28:
            for i, o in enumerate(w.spark[:n_]): an = TAU * i / n_ + .3; u = smooth(q / .28); r = lerp(r0, r1, u); o.location = (c_[0] + r * math.cos(an), c_[1], c_[2] + r * math.sin(an)); o.rotation_euler = (0, math.pi / 2 - an, 0); s_ = 1.25 * (1 - u) + .05; o.scale = (s_, s_, s_ * 1.4)
    def rig(tilt=15., z=0., x=0., tr=-10.5, cr=(-7.5, 3.45, 0, 38.), rope=0, by=0., lanes=(-3.3, -1.0, 1.3), byaw=-18.):
        R = math.radians(tilt); M = Matrix.Translation(NN(x, by, z)) @ Matrix.Rotation(R, 4, "Y"); N.bus.location = NN(x, by, z); N.bus.rotation_euler = (0, R, 0); ox = (.8, 0, 1.2); on_c = n in ("city", "pull", "nope", "crane", "bye")
        for i, o in enumerate(N.tr): y = lanes[i]; o.location = NN(tr - ox[i], y, 0); o.rotation_euler = (0, 0, 0); f = math.sin(T_ * 14 + i * 2) > 0; N.tg[i][0].location = NN(tr - ox[i] - 1.85, y - .4, 2.5); N.tg[i][1].location = NN(tr - ox[i] - 1.85, y + .4, 2.5); N.tg[i][0].scale = (1.,) * 3 if f else (.01,) * 3; N.tg[i][1].scale = (.01,) * 3 if f else (1.,) * 3
        f = math.sin(T_ * 14) > 0; N.pr.location = NN(tr + .6, -1.2, .016) if f else (0, -60, 0); N.pb.location = (0, -60, 0) if f else NN(tr + 1.2, 1.0, .016)
        N.crane.location = NN(cr[0], cr[1], cr[2]) if on_c else (0, -300, 0); N.crane.rotation_euler = (0, 0, 0); N.boom.rotation_euler = (0, -math.radians(cr[3]), math.radians(byaw))
        for o, y in zip(N.hg, (-.75, .75)): o.location = M @ Vector((5.15, y, 1.25))
        tail = lambda y, zz=.76: M @ Vector((-3.46, y, zz)); tip = Matrix.Translation(NN(cr[0] + .2, cr[1], cr[2] + 1.5)) @ Matrix.Rotation(math.radians(byaw), 4, "Z") @ Matrix.Rotation(-math.radians(cr[3]), 4, "Y") @ Vector((7.2, 0, -.15)); w.tip = tip
        w.ro = [(NN(tr - ox[i] + 2.10, lanes[i], .80), tuple(tail((-.7, 0, .7)[i]))) for i in range(3)]
        if rope & 1: [span(N.rope[i], *w.ro[i]) for i in range(3)]
        return M, tail
    def onrope(i, x): a, b = (Vector(v) for v in w.ro[i]); f = (X0 + x - a.x) / (b.x - a.x); return a.lerp(b, f)
    CW = (("puff", -1.45, .1, 0), ("red", -.75, .45, 3), ("brad", .1, .2, 1), ("bun", .95, .1, 0), ("bean", 1.65, .45, 1))
    S_ = lambda **K: dict(dict(head=(0, 0, 0)), **K)
    def banana(pos, yaw=0., **K): act("ban", pos=pos, yaw=yaw, br_=br, **K)
    if n == "smash":
        u = clamp(t / .46); xb = lerp(-15., .25, u ** 1.1) - .25 * smooth((t - .46) / .2); kt = .28; q = t - kt; tl = 15 * back(clamp((t - .36) / .42), 2.2) + 1.2 * math.sin(T_ * 20) * math.exp(-4 * max(0, t - .7)); rig(tl, .05 * abs(math.sin(t * 40)) * (t < .36), xb, tr=-60)
        for i, o in enumerate(N.rail):
            y = (-3.3, -1.6, 0, 1.7, 3.4)[i]
            if q < 0: o.location = NN(-.35, y, .95); o.rotation_euler = (0, 0, math.pi / 2)
            else: o.location = NN(-.35 + (9 + 2.5 * (i % 2)) * q, y * (1 + 1.3 * q), .95 + (4.5 + i % 3) * q - 4.9 * q * q); o.rotation_euler = (q * (7 + i), q * (9 - 2 * i), math.pi / 2 + q * 5)
        for i, o in enumerate(N.chk):
            y = -3.8 + .95 * i
            if q < 0: o.location = NN(-.35, y, .15); o.rotation_euler = (0, 0, .1 * i)
            else: o.location = NN(-.3 + (6 + 1.7 * (i * 5 % 7)) * q, y * (1 + 1.1 * q), .2 + (2.6 + .7 * (i * 3 % 5)) * q - 4.9 * q * q); o.rotation_euler = (q * (11 - i), q * (4 + 2 * i), q * 6)
        dust(NN(-.4, 0, 0), kt, 2.6, .55, (0, 12), .95); hit = math.exp(-5 * max(0, t - kt)) * (t > kt); e_ = smooth(t / .55); f_ = smooth((t - .45) / .75); cam((lerp(13.5, 10.2, e_) - 2.1 * f_, lerp(-1.2, -5.0, e_) + 1.2 * f_, lerp(1.0, .15, e_) + .1 * f_), (lerp(-6, 1.5, e_) + 1.0 * f_, 0, lerp(1.3, 1.15, e_)), lerp(52, 23, e_), lerp(6, -9, e_) + 3 * p, .02 + .22 * hit, st=12)
    elif n == "city":
        rig(13 + 2.5 * math.sin(T_ * 2.6), rope=1); act("ff1", pos=(-5.0, -2.9), yaw=75); act("ff2", pos=(-6.1, -2.2), yaw=80); act("chief", pos=(-7.3, -2.9), yaw=70); u = 1 - (1 - p) ** 2.1; cam((E_(-26, 3.5, u), lerp(-66, -15.5, u), lerp(25, 2.6, u)), (lerp(6, .9, u), 0, lerp(4.5, 1.3, u)), lerp(25, 29, p), lerp(-9, 3, u), .02, st=90)
    elif n == "tilt":
        q = clamp((t - .55) / .35); rig(14 + 1.5 * math.sin(T_ * 5) + 9 * back(q, 2.6) * (q > 0), rope=1); act("ff1", pos=(-1.3, -4.0), yaw=55, R=(-.22, -.30, 1.5), L=(.22, -.30, 1.5), hr="open", hl="open", face=dict(open=1.15, mo=.7, mw=.06, brow=1., pup=.7)); v_ = smooth(p); cam((lerp(11.4, 7.0, v_), lerp(-2.8, -7.6, v_), lerp(-1.3, .9, v_)), (lerp(3.2, 1.6, v_), 0, 1.25 - .55 * q), lerp(23, 26, v_), 9 - 16 * v_, .05 * (q > 0) * math.exp(-3 * max(0, t - .6)), st=14)
    elif n in ("chess", "move"):
        r = 15 + 3 * math.sin(T_ * 2.4); X = XC
        act("curl", pos=(X - .70, .28), yaw=72, z=-.30, R=(-.10, -.40, .78), L=(.12, -.34, .80), feet=((-.1, -.35, 0, 0), (.1, -.35, 0, 0)), head=(-20, 10, -r * .35), br_=br, face=dict(open=.62, look=(.2, -.7), ms=-.05, mw=.05, tilt=.0, brow=-.15))
        if n == "chess": act("bob", pos=(X + .70, .28), yaw=-72, z=-.26, R=(-.10, -.20, 1.00), hr="hold", dirr=((.2, -.2, 1), (0, -1, 0)), L=(.12, -.34, .80), feet=((-.1, -.35, 0, 0), (.1, -.35, 0, 0)), head=(18, 12, r * .3), br_=br, face=dict(open=.7, look=(-.2, -.7), ms=-.1, mw=.045, brow=.2)); cam((X + .10 - .1 * p, -1.95 + .25 * p, 1.32), (X, .3, 1.06), 27, r, .015, st=5)
        else:
            u = smooth((t - .15) / .5); i = 7; o = C.pc[i]; a0 = Vector(((6 - 3.5) * .0575, (2 - 3.5) * .0575, .807)); a1 = Vector(((4 - 3.5) * .0575, (2 - 3.5) * .0575, .807)); P_ = a0.lerp(a1, u) + Vector((0, 0, .05 * math.sin(math.pi * u))); o.location = P_; W_ = Vector(C.t.location) + P_
            act("bob", pos=(X + .62, .28), yaw=-72, z=-.26, lean=(2, 0), LW=(W_.x + .16, W_.y + .06, W_.z + .16), hl="card", bl=(.25, .35, -1), dirl=((-.75, -.25, -.6), (-.6, .1, .8)), al=1.5, R=(-.12, -.32, .80), feet=((-.1, -.35, 0, 0), (.1, -.35, 0, 0)), head=(12 + 24 * smooth((t - .85) / .2), 3 - 4 * smooth((t - .85) / .2), 4), br_=br, face=dict(open=blink(.62 + .1 * smooth((t - .85) / .2), (.80,)), look=(-.3 + .1 * smooth((t - .85) / .2), -.7 * (1 - smooth((t - .85) / .2))), ms=.45, mw=.055 + .015 * (1.05 < t < 1.7), mo=(.25 + .45 * abs(math.sin(t * 13))) * (1.05 < t < 1.68), brow=-.2 + .5 * smooth((t - .95) / .1))); z_ = smooth((t - .88) / .22); cam((X - .50 + .28 * z_, -1.22 + .05 * p + .05 * z_, 1.30), (X + .30 + .22 * z_, .28, 1.04 + .08 * z_), 31 + 13 * z_, -r, .008, st=3)
    elif n == "pull":
        j = .10 * math.sin(T_ * 22); rig(15 + .6 * math.sin(T_ * 20), tr=-9.4 - .25 * smooth(p) + j * .3, rope=1, cr=(-7.5, 3.45, 0, 42))
        for nm, x, yw, hd in (("ff2", -6.05, 58, -12), ("ff1", -7.20, 62, -8)):
            tug = .05 * math.sin(T_ * 11 + x); x += tug; P1, P2 = onrope(0, x + .46), onrope(0, x + .16); act(nm, pos=(x, onrope(0, x).y + .40), yaw=yw, lean=(-13 + 30 * tug, 0), RW=(P2.x, P2.y + .10, P2.z + .055), LW=(P1.x, P1.y + .10, P1.z + .055), hr="grip", hl="grip", dirr=((0, -1, -.15), (0, -.15, -1)), dirl=((0, -1, -.15), (0, -.15, -1)), al=1.25, feet=((-.13, -.34, 0, 0), (.13, .20, 0, 0)), head=(hd, -4, 0), br_=br, face=dict(open=.35, mo=.45 + .1 * math.sin(T_ * 17), mw=.095, ms=-.25, browt=-.8, brow=-.1, sweat=1, blush=1))
        dust(NN(-8.2, -3.3, 0), 0, 1.0, .30, (0, 7), .95); dust(NN(-8.0, -1.0, 0), .1, 1.0, .26, (7, 14), .85); cam((-5.0 - .9 * p, -7.3 + .5 * p, .80), (-6.1, -1.2, 1.20), 25, -5 + 3 * p, .035, st=11)
    elif n == "nope":
        rig(15); [act(nm, pos=(x, y), yaw=yw, br_=br, R=(-.27, -.05, .60), L=(.27, -.05, .60), head=(hd * smooth((t - .2) / .2), 2, (4 * math.sin(t * 15) * (.15 < t < .55)) if nm == "ff1" else 0), face=dict(open=blink(.72, (.62,)), look=(0, 0), ms=-.1, mw=.05, brow=-.2, mo=.55 * math.sin(math.pi * clamp((t - .15) / .33)) if nm == "ff1" else 0.)) for nm, x, y, yw, hd in (("ff1", -6.0, -2.0, 6, 0), ("ff2", -5.1, -2.1, -6, 0))]; cam((-5.55, -4.6 + .35 * smooth(p), 1.62), (-5.55, -2, 1.52), 38, 0, f=2.6, st=2.2)
    elif n == "crane":
        s_ = smooth((t - .55) / .7); cx = -7.0 + 1.6 * s_ ** 2; M, tail = rig(15 + .5 * math.sin(T_ * 24), tr=-17, cr=(cx, 3.45, 0, 44 - 9 * s_ + .6 * math.sin(T_ * 30)), byaw=-24); span(N.rope[3], w.tip, tail(0, 2.6), 1.25); act("ff1", pos=(-8.0, -3.9), yaw=140, R=(-.24, -.25, 1.55), L=(.24, -.1, .7), hr="open", dirr=((0, -.2, 1), (0, -1, 0))); dust(NN(cx - 1.4, 2.2, 0), .55, 1.3, .34); cam((-8.4 + 1.2 * p, -8.4 + .8 * p, .9), (-3.9, .8, 2.9 - .5 * p), 24, -7 + 4 * p, .03 + .03 * s_, st=14)
    elif n == "bye":
        x_ = -3.2 + 5.0 * smooth(t / .56); q = max(0, t - .42); rig(14 + 1.2 * math.sin(T_ * 7), tr=-15, cr=(x_, 3.45, 0, 52), byaw=0); N.crane.location = NN(x_ + 1.0 * q, 3.45, -17 * q * q); N.crane.rotation_euler = (0, 1.5 * smooth(q / .5), 0); wv = math.sin(T_ * 15); z_ = smooth((t - .60) / .28)
        act("ff2", pos=(-6.0, 2.95), yaw=78, br_=br, R=(-.34, -.18, 1.48), hr="open", dirr=((0, .35 * wv, 1), (1, 0, 0)), head=(0, 6, 5), face=dict(open=.75, look=(0, -.4), ms=-.45, mw=.06, brow=.7)); act("ff1", pos=(-6.1, 3.95), yaw=98, br_=br, head=(0, 12, 0), face=dict(open=.5, look=(0, -.6), ms=-.5, mw=.055, brow=.6))
        dust(NN(.1, 3.45, 0), .34, .52, .32); N.hg[0].scale = N.hg[1].scale = (.7,) * 3; cam((8.9 - 6.6 * z_, 2.1 + 1.0 * z_, 1.9 - .4 * z_), (lerp(-1.5, -6, z_), lerp(1.9, 3.45, z_), lerp(1.0, 1.42, z_)), lerp(24, 40, z_), 4 - 5 * p, .05 * math.exp(-5 * abs(t - .45)), st=14)
    elif n == "chief":
        u = smooth((t - .30) / .30); rig(15); act("chief", pos=(-5.0, -1.5), yaw=40 - 62 * u, br_=br, head=(30 - 44 * u, -2, 4 * u), R=(-.14, -.33, 1.0), L=(.24, -.08, .62), face=dict(open=.72 + .12 * u, look=(.6 - 1.1 * u, 0), ms=-.15, mw=.05, mo=.0, mz=-.02, brow=.1, browt=-.7, sweat=1)); cam((-5.2, -4.5 + .95 * p, 1.66), (-5.0, -1.5, 1.66), 46, 3 - 5 * p, f=2.6, st=1.8)
    elif n == "part":
        u = smooth((t - .25) / .55); rig(15, tr=-15, lanes=(-3.1, 0, 3.1)); W2 = (("puff", -.42, -1.1, -1), ("brad", -1.0, -.3, -1), ("bun", -.38, .5, -1), ("red", .45, -1.0, 1), ("ff2", .95, -.2, 1), ("bean", .42, .6, 1)); xs = -8.5
        for i, (nm, y, x, s) in enumerate(W2): act(nm, pos=(xs + x, y * 1.05 + s * .95 * u), yaw=90 - s * 62 * u if u < 2 else 90, br_=br, feet=None, hip=.03 * abs(math.sin(u * 9)), head=(-s * 10, 0, 0), face=dict(open=1.05, look=(-s * .5, 0), mw=.05, mo=.25 * u, ms=-.1, brow=.5))
        N.hg[0].location = NN(-5.5 - .8 * p, 0, 1.28); N.hg[0].scale = (.42 * u + .01,) * 3; dust(NN(-11.6, 0, 0), .2, 2.1, .20, dur=1.3); cam((-3.7 - .8 * p, 0, 1.25), (-11, 0, 1.15), 30, 0, f=4.5, st=3)
    elif n == "feet":
        N.hg[0].scale = (1,) * 3; rig(15, tr=-19, lanes=(-3.1, 0, 3.1)); f, hip, R, L, tw = walk(t * .95 + .1, .20, .10); x_ = -8.4 + .95 * t * .78; act("ban", pos=(x_, 0), yaw=90, feet=f, hip=hip, R=R, L=L, twist=tw); N.hg[0].location = NN(-12.0, 0, .7); N.hg[0].scale = (2.8,) * 3; dust(NN(-9.3, 0, 0), .0, 1.1, .22, dur=1.6); cam((x_ + 1.75, -.55, .13), (x_ - .1, 0, .27), 34, -4 + 3 * p, f=1.7, st=2.4)
    elif n == "you":
        rig(15, tr=-19); banana((-5.2, 0), yaw=0, head=(0, 5 - 4 * p, 0), face=dict(open=blink(.60, (.55,)), look=(0, .1), ms=0, mw=.05, brow=-.35, browt=-.9)); cam((-5.2, -2.3 + .45 * smooth(p), 1.36), (-5.2, 0, 1.385), 118, 2 - 2 * p, f=1.95 - .45 * smooth(p), st=3.5)
    elif n == "ban":
        u = 1 - (1 - clamp(t / .42)) ** 3; rig(15, tr=-19); banana((-5.2, 0), yaw=8, head=(0, 3, 6 * smooth((t - .55) / .25)), R=(-.33, -.06, .58), L=(.33, -.06, .58), face=dict(open=blink(.66, (.75,)), look=(0, 0), ms=-.3, mw=.055, brow=-.1 + .8 * smooth((t - .55) / .2), browl=-.1)); cam((-5.2 - .25 * u, lerp(-1.9, -3.5, u) - .15 * p, lerp(1.36, .85, u)), (-5.2, 0, lerp(1.385, 1.13, u)), lerp(70, 33, u), -3 * u, st=3.2, f=None)
    elif n == "rep":
        rig(15, tr=-19, lanes=(-3.1, 0, 3.1)); g_ = smooth((t - .10) / .16) - smooth((t - .52) / .16); ta = (.10 < t < 1.22); mo = (.25 + .6 * abs(math.sin(t * 12.5))) * ta; H_ = (X0 - 7.02, -1.86, 1.02); N.mic.location = (H_[0] + .012, H_[1] - .012, H_[2] + .135); N.mic.rotation_euler = (-.30, .16, 0)
        act("rep", pos=(-6.95, -1.45), yaw=0, br_=br, RW=H_, hr="hold", dirr=((.1, -.30, 1), (1, 0, 0)), L=(.40, -.02 + .16 * g_, 1.12), hl="point", dirl=((.75, .75, .25), (0, -.3, -1)), head=(44 * g_, -2 - 3 * ta, 4 * math.sin(t * 8)), lean=(4, 0), face=dict(open=1.1, look=(.55 * g_, 0), mo=mo, mw=.072, ms=.05, brow=1., browt=.3, pup=.8)); banana((-5.35, 1.1), yaw=-12, head=(0, 2, 0), face=dict(open=blink(.62, (.9,)), look=(-.2, 0), ms=-.12, mw=.05, brow=-.1)); cam((-6.35, -4.05 + .45 * smooth(p), 1.28), (-6.28, -.6, 1.22), 37, 3 - 4 * p, .006, f=2.7, st=7)
    elif n == "knuck":
        u = smooth(t / .3); s_ = smooth((t - .38) / .12); banana((-5.2, 0), yaw=0, R=(-.060 - .05 * (1 - u), -.36, 1.02 + .006 * s_), L=(.065 + .05 * (1 - u), -.36, 1.02 - .006 * s_), hr="hold", hl="hold", dirr=((.9, -.3, .2), (0, 1, 0)), dirl=((-.9, -.3, .2), (0, 1, 0)), al=1.12, head=(0, 6, 0), face=dict(open=.6, look=(0, -.4), ms=.1, mw=.05, brow=-.3, browt=-.9)); rig(15, tr=-19); sparks(NN(-5.2, -.48, 1.04), .42, .10, .24); cam((-5.05, -1.9 + .2 * p, 1.05), (-5.2, -.2, 1.14), 46, -4 + 4 * p, .006 * (t > .42), st=2.2, f=1.35)
    elif n == "look":
        rig(15, tr=-19); [act(nm, pos=(-8.2 + x * .62, y), yaw=-x * 5, br_=br, head=(0, 2, 0), face=dict(open=blink(.95, (.35 + .13 * i, )), look=(0, 0), ms=-.12, mw=.045, brow=.1)) for i, (nm, x, y, _) in enumerate(CW)]; act("ff1", pos=(-8.75, 1.5), yaw=0, br_=br, face=dict(open=.8, ms=-.2, mw=.05)); act("chief", pos=(-7.45, 1.6), yaw=0, br_=br, face=dict(open=.8, ms=-.2, mw=.05, brow=.4, sweat=1)); cam((-8.1 + .2 * p, -3.35 + .25 * p, 1.32), (-8.1, .3, 1.20), 27, 0, st=3.5)
    elif n == "say":
        u = clamp((t - .12) / .12); mo = (.35 + .6 * abs(math.sin(t * 11))) * (t > .08) * (t < .82); rig(15, tr=-19); banana((-5.2, 0), yaw=0, R=(-.42, -.25, 1.02 + .02 * mo), L=(.42, -.25, 1.02 + .02 * mo), hr="open", hl="open", dirr=((-.5, -.5, .8), (0, -.3, 1)), dirl=((.5, -.5, .8), (0, -.3, 1)), head=(0, -5 * u, 3 * math.sin(t * 9)), face=dict(open=1.1, look=(0, 0), mo=mo, mw=.085, ms=.1, brow=.9, browt=.5, sweat=1)); cam((-5.2, -2.7 + .45 * back(u), 1.28), (-5.2, 0, 1.30), 42, 2, .008, f=2.1, st=1.8)
    elif n == "gig":
        rig(15, tr=-19); act("puff", pos=(-8.2, 0), yaw=8, **laugh(t, .3, .8, 3)); act("red", pos=(-7.3, 1.0), yaw=-8, br_=br, face=dict(open=.9, look=(-.7, -.1), ms=.2, mw=.05)); cam((-8.25, -2.0 + .25 * p, 1.20), (-8.2, 0, 1.18), 52, -5 + 3 * p, f=1.7, st=1.8)
    elif n == "sno":
        rig(15, tr=-19); act("chief", pos=(-7.0, 0), yaw=-6, **{**laugh(t, 1.1, 1., 1), "face": dict(HAPPY_, mo=.55 + .4 * abs(math.sin(t * 14)), mz=-.03)}); cam((-7.0, -2.75 + .3 * p, 1.62), (-7.0, 0, 1.60), 50, 5 - 3 * p, f=2.4, st=1.8)
    elif n == "allb":
        rig(15, tr=-19); [act(nm, pos=(-8.2 + x * .66, y), yaw=-x * 5, **laugh(t + .2, i * 1.37, 1., kd)) for i, (nm, x, y, kd) in enumerate(CW)]; act("ff1", pos=(-8.8, 1.5), **laugh(t, 2.2, 1., 4)); act("chief", pos=(-7.6, 1.6), **laugh(t, .6, 1., 1)); act("ff2", pos=(-6.1, 1.4), **laugh(t, 3.1, 1., 0)); cam((-8.9 + 1.5 * smooth(p), -3.25, 1.12), (-8.3 + .8 * smooth(p), .4, 1.35), 24, -5 + 8 * p, .012, st=4)
    elif n in ("up", "finger"):
        u = smooth((t - .14) / .55) if n == "up" else 1.; b_ = clamp(back(clamp((t - .14) / .55), 1.3), 0, 1.12) if n == "up" else 1.; xb = -3.0; hx = -2.55; hh = hx - .47; til = 14.5 * (1 - b_) + .8 * math.sin(T_ * 2.3) * u; fl = lerp(1.87, 2.12, b_) + .020 * math.sin(T_ * 3) * u
        zb = fl - (Matrix.Rotation(math.radians(til), 3, "Y") @ Vector((hh - xb, 0, .585))).z; rig(til, zb, xb, tr=-19, by=.98); top = Vector(NN(hh, 0, fl)); hz = top.z - .20
        banana((hx, 0), yaw=(-8 if n == "up" else 4), R=None if 0 else (-.1, -.1, 1.5), RW=(X0 + hh, -.06, hz), hr="point", dirr=((0, 0, 1), (0, -1, 0)), al=1.84, br=(-1, -.1, .1), hip=-.10 * (1 - u), L=(.30, -.05, .62), mus=1.1 * u, musl=.6 * u, head=(0, -10 * (1 - u) + 2, -4), face=dict(open=.62 if n == "finger" else .95, look=(0, .6 * (1 - u)), ms=.35 * u, mw=.065, brow=-.2, browt=-.5))
        if n == "up": sparks(tuple(top + Vector((0, -.3, -.1))), .14, .16, .5); dust(NN(hx, 0, 0), .14, .9, .13); cam((-4.1 + .9 * p, -3.6 - 1.6 * smooth(p), 1.05 + .55 * smooth(p)), (-2.5, 0, 1.50 + .22 * smooth(p)), 27, 9 - 8 * p, .03 * math.exp(-3 * t), st=7)
        else:
            [act(nm, pos=(-8.6 + .62 * i, 1.6 + .5 * (i % 2)), yaw=60, **laugh(t + .2, i * 1.37, 1., (0, 4, 1)[i % 3])) for i, nm in enumerate(("puff", "red", "brad", "bun"))]; cam((-5.2 + 2.4 * smooth(p), -6.2 - 2.0 * smooth(p), 1.55), (-2.3, .4, 1.95), 25, 5 - 5 * p, st=30)
    elif n in ("phone", "mom", "lib"):
        rig(.8 * math.sin(T_ * 2.3), 1.535, -3.0, tr=-19, by=.98); hx = -2.55; bz = .006 * math.sin(T_ * 90) * (n == "phone" and .25 < t < 1.3); up_ = dict(RW=(X0 + hx - .47, -.06, 1.925), hr="point", dirr=((0, 0, 1), (0, -1, 0)), al=1.84, br=(-1, -.1, .1), mus=1.1)
        if n == "phone":
            s_ = back(clamp(t / .28)); P_ = (X0 + hx + .20 + bz, -.46, .985 + .24 * (s_ - 1)); N.ph.location = P_; N.ph.rotation_euler = (-.12, .10 + bz * 3, .10); banana((hx, 0), head=(12, 12, 2), LW=(P_[0] + .035, P_[1] + .055, P_[2] - .262), hl="hold", dirl=((-.05, -.1, 1), (-.2, -1, 0)), **{k_: v for k_, v in up_.items()}, face=dict(open=.9, look=(.25, -.85), ms=-.3, mw=.045, brow=.8, pup=.85)); cam((hx + .30, -1.95 + .25 * p, 1.20), (hx + .08, -.2, 1.19), 41, 4 - 3 * p, f=1.32, st=2.6)
        else:
            P_ = (X0 + hx + .345, -.10, 1.33); N.ph.location = P_; N.ph.rotation_euler = (.10, -.10, 1.45); q = n == "lib"; u = smooth(t / .2)
            act("puff", pos=(-4.3, 2.2), yaw=40, **laugh(t, .4, 1., 1)); act("bean", pos=(-1.0, 2.4), yaw=-20, **laugh(t, 1.4, 1., 4))
            banana((hx, 0), head=(0, 2, 5 if q else 0), LW=(P_[0] + .05, P_[1] - .03, P_[2] - .20), hl="hold", dirl=((-.1, -.1, 1), (-1, 0, 0)), **up_, face=dict(open=1.05, look=(E_(-.6, .75, (t - .30) / .15), .75 * (t < .42)), ms=-.15, mw=.045, brow=.6, pup=.8, sweat=1) if not q else dict(open=1.05, look=(-.55 * smooth((t - .55) / .1), 0), ms=.8, mz=-.030, mo=.30 + .25 * abs(math.sin(t * 12)) * (t < .78), mw=.092 * (.5 + .5 * u), brow=.9, sweat=1, pup=.75)); cam((hx - .05, (-2.35 if not q else -2.05) + .25 * p, 1.30), (hx + .02, 0, 1.42), 40 if not q else 42, -3 if not q else 3 - 2 * p, f=1.9, st=2.2)
    elif n in ("jar1", "jar2"):
        X, Y, Z = k.X - .75, -.80, .925; k.isl.location = (X + .1, -.72, 0); tr_ = math.sin(T_ * 46) * (.004 if n == "jar1" else .007); J = (X + tr_, Y, Z + .002); k.jar.location = J; k.jar.rotation_euler = (0, 0, tr_ * 3); k.lid.location = (J[0], Y, J[2] + .188); k.lid.rotation_euler = (0, 0, tr_ * 3); w_ = math.sin(T_ * 9)
        K = dict(pos=(X + .04, Y + .56), RW=(X - .135 + tr_, Y + .01, J[2] + .245), LW=(X + .185 + tr_, Y + .05, J[2] + .10), hr="grip", hl="grip", al=1.42, dirr=((.95, -.12, -.16), (.1, .1, -1)), dirl=((-.45, -.9, 0), (-1, .2, 0)))
        if n == "jar1": act("hero", yaw=0, lean=(10 + 2 * w_, 4 * w_), head=(0, 12, 6 * w_), face=dict(open=.35, look=(0, -.6), ms=-.5, mo=.30, mw=.10, brow=-.3, browt=-.8, sweat=1, blush=1), **K); cam((X + .55 - .15 * p, Y - 2.7 + .2 * p, 1.52), (X + .05, Y + .2, 1.22), 33, 3 - 3 * p, st=4)
        else: act("hero", yaw=0, lean=(6, 9), head=(0, 4, 12 + 2 * w_), face=dict(open=.0, happy=-1. if 0 else 0., openl=.45, look=(.1, -.5), ms=-.7, mo=.5, mw=.12, brow=.2, browt=-.9, sweat=1, blush=1.), **K); cam((X + .05, Y - 1.45 + .18 * p, 1.34), (X + .05, Y + .2, 1.28), 40, -7 + 2 * p, .006, st=2, f=1.75)
    for nm, q in c.items():
        q.show(nm in on)
        if nm in on: d = (Vector((q.root.location.x, q.root.location.y, 1.2 * q.h)) - w.eye).length; q.ink(clamp(.100 * d / w.lens, .0028, .045))
    bpy.context.view_layer.update(); key_light(w.cam); cd = w.cam.data; cd.dof.use_dof = foc[1] < 20; cd.dof.focus_distance = max(.3, foc[0]); cd.dof.aperture_fstop = foc[1]; props_ink(clamp(.085 * foc[0] / w.lens, .0022, .05)); w.tp.modifiers["ink"].thickness = -.003
    if pl == "night":
        R = w.cam.matrix_world.to_3x3()
        for o in N.bb + N.hg + N.smk + [g for q in N.tg for g in q]: s = o.scale.copy(); o.rotation_euler = R.to_euler(); o.scale = s
        for i, o in enumerate(N.beams): o.rotation_euler = (math.pi / 2, .35 * math.sin(T_ * .9 + i * 1.9), 0)
        if n not in ("part", "feet", "bye"): N.hg[0].scale = (1,) * 3; N.hg[1].scale = (1,) * 3
        N.near.hide_render = n != "city"
        for o in N.phs: o.hide_render = n not in ("phone", "mom", "lib")
        for o in N.mics: o.hide_render = n != "rep"
    return n
HAPPY_ = O.HAPPY
if __name__ == "__main__":
    mode, W_, S_, O_ = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; t0 = time.time(); w = build(); w.sc.render.resolution_x, w.sc.render.resolution_y = W_, W_ * 9 // 16; w.sc.eevee.taa_render_samples = S_; os.makedirs(O_, exist_ok=True); print("build", round(time.time() - t0, 1), flush=True)
    if mode == "still":
        L = []
        for x in sys.argv[5].split(","):
            nm, _, pp = x.partition("@"); s = next((s for s in SH if s[0] == nm), None); L.append(int(float(x) * FPS) if s is None else int((s[1] + (s[2] - s[1]) * float(pp or .6)) * FPS))
    else: L = [f for f in range(0, NF, int(sys.argv[7]) if len(sys.argv) > 7 and sys.argv[7].isdigit() else 1)]
    for f in L:
        o = f"{O_}/f_{f:05d}." + ("png" if mode == "still" else "jpg")
        if mode == "work":
            if next(s for s in SH if s[1] <= (f + .5) / FPS < s[2] or s is SH[-1])[0] == "rew": continue
            if os.path.exists(o): continue
            try: os.close(os.open(o + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        t1 = time.time(); nm = frame(w, f); w.sc.render.image_settings.file_format = "JPEG" if mode != "still" else "PNG"; w.sc.render.image_settings.quality = 96; w.sc.render.filepath = o; bpy.ops.render.render(write_still=True); print("##", f, nm, round(time.time() - t1, 1), flush=True)
