import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); from sets import *
t0 = time.time(); sc, cam, sun = start((1280, 720), 8, ((-.50, .42, -.76), 3.2, 1.0))
if sys.argv[2] == "h": w = hallway(); camera(cam, (.3, -5.2, 1.5), (-.15, 4, 1.25), 30)
else: w = kitchen(); w.fridge.location = (40.55, .75, 0); w.lid.location = (38, 1, 1.2); w.jar.location = (38.9, 1.05, .925); camera(cam, (40.0, -4.3, 1.5), (39.9, 1, 1.25), 34)
k = CAST["hero"](); X = 0 if sys.argv[2] == "h" else 40; f, hip, R, L, tw = walk(.1); k.pose(pos=(X, -1.2), feet=f, hip=hip, R=R, L=L, twist=tw, face=dict(ms=.7, mw=.09)); k.ink(.008)
print("build", round(time.time() - t0, 1)); t0 = time.time(); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print("render", round(time.time() - t0, 1)); t0 = time.time(); cam.location.x += .01; bpy.ops.render.render(write_still=True); print("render2", round(time.time() - t0, 1))
