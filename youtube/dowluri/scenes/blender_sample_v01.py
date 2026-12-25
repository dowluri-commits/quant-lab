"""DOWLURI Blender sample: toon hero (Blender) over Flow cave painting + engine edit (~13 s).
Needs: scratchpad/fistR/fist.mp4 (rendered from cave_fist_v01.py)."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from vox import *
import noir
import sample_v03 as v3
noir.STYLE["vignette"] = 0.35
S = "/tmp/claude-0/s/176501027019/scratchpad"
WORK = f"{S}/bl_comp"; OUT = os.path.join(HERE, "..", "final", "odysseus_blender_sample_v01.mp4")
SLAM_T = 117 / 30.0
B1, B2 = 3.10, 5.40          # beat start times inside the shot

def CL(start, grade="eq=contrast=1.05:saturation=1.1"):
    return dict(path=f"{S}/fistR/fist.mp4", grade=grade, start=start)
BW = "hue=s=0,eq=contrast=2.6:brightness=0.06"

def shot(c, t, d, ev):
    footage(c, ev.clips.get("a"), 0, 0, W, H, zoom=1.0, style="rect", shadow=False)

def s_slam(c, t, d, ev):
    k = SLAM_T - B1
    if 0 <= t - k < 0.4:
        footage(c, ev.clips.get("b"), 0, 0, W, H, zoom=1.12, style="rect", shadow=False)
        rnd = random.Random(int(t * 24))
        for i in range(70):
            a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(380, 520)
            c.move_to(960 + r0 * math.cos(a), 560 + r0 * math.sin(a)); c.line_to(960 + 1500 * math.cos(a), 560 + 1500 * math.sin(a))
            st(c, rnd.uniform(2, 9), (0, 0, 0), 0.85)
    else:
        shot(c, t, d, ev)
    q = prog(t, k, 0.2)
    if q > 0 and t - k < 1.6:
        with pop(c, 960, 300, q):
            gtx(c, "BOOM.", 960, 300, 150, "Bebas Neue", col=(1, 1, 1), track=8, glow=1.0)

def s_rise(c, t, d, ev):
    shot(c, t, d, ev)
    p = prog(t, 1.2, 0.4)
    if p > 0:
        chip(c, 90, 150, "STILL ALIVE", p, size=34)

BEATS = [
    dict(text="The giant already knows you are in his {cave}.", scene=shot, clips={"a": CL(0.0)}, lead=0.3, pause=0.57,
         hud=v3.H_crew(594, first=True), sfx=[(0.0, "heart"), ("cave", "braam")]),
    dict(text="He does not {knock}.", scene=s_slam, clips={"a": CL(B1), "b": CL(B1, BW)}, pause=1.2,
         hud=v3.H_crew(594), sfx=[(SLAM_T - B1, "hit"), (SLAM_T - B1, "braam")]),
    dict(text="You get back up. You [always] get back up.", scene=s_rise, clips={"a": CL(B2)}, pause=0.6,
         hud=v3.H_crew(594), sfx=[("always", "hit"), (1.2, "chime")]),
    dict(text="This is your life, as [Odysseus].", scene=v3.s_title,
         clips={"a": v3.C("hero_clean", start=4.0, speed=0.5)}, cut=True, sfx=[("Odysseus", "braam")], pause=1.4),
]
if __name__ == "__main__":
    noir.build(BEATS, OUT, WORK, v3.MODEL, scale=1, crf=19, length_scale=1.05, preview=30 if "--pv" in sys.argv else None)
    print("wrote", OUT)
