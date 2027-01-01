"""quick look at the sets: t_place.py OUT place,place"""
import sys; sys.argv, A = [sys.argv[0]], sys.argv[1:]
from bridge_ import *
V = dict(hall=((0, -5, 1.5), (0, 3, 1.2), 26), kit=((0, -6, 1.6), (0, 0, 1.2), 28), stairs=((.5, -7, 1.9), (-.8, 1, 1.4), 30), gym=((0, -8, 2.1), (0, 2, 1.7), 26), note=((0, -8, 1.9), (0, 3, 1.8), 30), **{"class": ((0, -6.5, 1.8), (0, 2, 1.4), 28)}, bath=((.3, -4, 1.5), (0, 1, 1.2), 28), lib=((0, -6, 1.7), (0, 2, 1.5), 28), caf=((0, -9.5, 2.5), (0, 3, 1.3), 25), lot=((0, -10, 2.2), (0, 6, 1.6), 28), bed=((-.1, -5.5, 2.0), (0, 1, .9), 28), street=((0, -13, 2.4), (0, 4, 2.0), 26), town2=((0, -11, 2.0), (0, 6, 2.0), 28), plaza=((0, -14, 3.4), (0, 8, 3.6), 26), living=((0, -6.5, 1.5), (0, 1, 1.2), 28), night=((-9, -7, 1.8), (-4, 0, 1.4), 24), chess=((0, -2.4, 1.4), (0, .5, 1.1), 24))
CH = dict(hall=["hero", "maya"], kit=["hero", "mom"], gym=["hero_b", "coach", "maya"], note=["hero", "uncle"], **{"class": ["hero_i", "teach", "prin"]}, lib=["jan"], caf=["hero", "brad"], street=["hero_c"], plaza=["hero_c", "mayor"], living=["uncle", "mom", "sand"], night=["ban", "driver", "sis"], town2=["hero"], lot=["brad"], bed=["hero"], bath=["hero"])
def test(pl, o):
    w = build(pl, 960); w.sc.eevee.taa_render_samples = 3; G.T = G.t = 1.; G.D = 2.
    def f(t, p, D):
        for i, n in enumerate(CH.get(pl, [])): act(n, ((i - .5 * (len(CH[pl]) - 1)) * 1.1 - (4 if pl == "night" else 0), -1.2 if pl not in ("street", "plaza", "town2") else -4.5), face=FC[("grin", "shock", "angry")[i % 3]], yaw=(0, 20, -25)[i % 3])
        for R in G.crowd.values(): crowd_show(R, True, 1, 1., 1., 8)
        if pl == "kit": at(w.bowl, (-.9, -.6, .93)); at(w.k.jar, (-.4, -.7, .93))
        if pl == "stairs": goose_pose(w.g, (-.4, .6, .2), 60, 0, 0, .2, .5)
        if pl == "gym": at(w.bar, (0, .3, .36))
        if pl == "note": at(w.car, (2.6, 2.6, 0), (0, 0, .5)); at(w.tit[0], (0, 5.6, 3.7), (math.pi / 2, 0, 0)); at(w.bp, (-3.4, 2, .2), (.5, .2, 0)); at(w.cal[0], (-2.6, 4, 2.0), (math.pi / 2, 0, 0)); at(w.jk.jar, (.8, -1.5, .5), sc=3)
        if pl == "bath": at(w.sink, (0, .8, 0))
        if pl == "caf": at(w.tray, (0, -2, 1)); at(w.spa, (0, -2, 1.03)); hold(w.wig, "hero", 1); bpy.context.view_layer.update(); w.wig.matrix_world = G.c["hero"].neck.matrix_world
        if pl == "street": at(w.tr, (3.6, -.6, 0)); at(w.tree, (-4, 1.5, 0)); at(w.cat, (-1.5, -3, 0)); at(w.busx, (-9, -2, 0))
        if pl == "town2": at(w.bus, (-4, -3, 0))
        if pl == "plaza": G.confetti = True; w.pre(G); at(w.sw, (1.3, -5.5, 1), sc=2)
        if pl == "living": at(w.tv, (0, -2.2, .9), (0, 0, math.pi * .9)); at(w.pcb, (1, -2, .7))
        if pl == "bed": blanket_pose(w.blk, (-.45, .55, 0))
        if pl == "night": rig(15, tr=-12); at(w.ct, (-7.5, 3.2, 0)); at(w.to, (-1.8, -3, 0), (0, 0, .9)); w.td.rotation_euler = (0, 0, -1.2); at(w.cone, (-5, -3, 0)); at(w.peel, (-4.4, -3, 0)); goose_pose(w.g, (-3, -3.2, 0), 30); at(w.bs, (-6.2, -2.5, 0)); hose_path([(-6, -4, .06), (-5, -3, .06), (-4, -4, .06), (-3, -3.6, .5)])
        if pl == "chess": [act(n, ((-.7, .7)[i], .28), yaw=(72, -72)[i], z=-.28, feet=((-.1, -.35, 0, 0), (.1, -.35, 0, 0)), face=FC["dead"]) for i, n in enumerate(("curl", "sis"))]
        cam(*V[pl], st=30)
    G.TLN = [dict(t0=0, t1=2, f=f, n=pl, pl=pl)]; frame(30); w.sc.render.image_settings.file_format = "PNG"; w.sc.render.filepath = f"{A[0]}/{pl}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print("##", pl, round(time.time() - t0, 1), flush=True)
pl = A[1]; os.makedirs(A[0], exist_ok=True)
try: test(pl, A[0])
except Exception: import traceback; traceback.print_exc()
