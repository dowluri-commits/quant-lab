import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); from cast import *
t0 = time.time(); sc, cam, sun = start((1600, 800), 8); st = Set("s"); st.grid((-5, 2.2, 0), (10, 0, 0), (0, 0, 3), soft("#ffe6bf"), (50, 15)); st.grid((-5, -4, 0), (10, 0, 0), (0, 6.2, 0), soft("#d9b48c"), (50, 30)); st.finish()
f = [dict(look=(.3, .1), ms=.9, mo=0., blush=1), dict(mo=.85, mw=.125, ms=1., open=.0, happy=1, teeth=1, browt=-.3), dict(mo=.6, mw=.10, ms=1, open=0, happy=1), dict(ms=.6, mo=.3, open=.55), dict(ms=-.8, brow=.8, browt=.8, sweat=1), dict(mo=.7, ms=.2, mw=.07, brow=1), dict(ms=.5, open=.5, tilt=-.3), dict(ms=.4)]
names = sys.argv[3].split(",") if len(sys.argv) > 3 else list(CAST)
for i, n in enumerate(names):
    k = CAST[n](); k.pose(pos=((i - (len(names) - 1) / 2) * .95, 0), yaw=float(sys.argv[2]), face=f[i % 8], **(dict(R=(-.20, -.30, 1.05), hr="point", mus=.9) if i == 0 else {})); k.ink(.0095)
if len(names) < 3: camera(cam, (.1, -3.0, 1.3), (0, 0, 1.08), 60)
else: camera(cam, (0, -9, 1.5), (0, 0, .95), 40)
print("build", round(time.time() - t0, 1)); t0 = time.time(); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print("render", round(time.time() - t0, 1))
