"""EP01 thumbnail: python3 youtube/ep01-dentist/thumbnail.py  ->  thumbnail_4k.png + thumbnail.jpg (1280x720, <2MB)."""
import os, sys, subprocess, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from vox import *
import lib, noir

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = "/tmp/claude-0/s/176501027019/scratchpad/clips/checking.mp4"
S = 2
Wp, Hp = W * S, H * S

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "3", "-i", CLIP, "-frames:v", "1", "-vf",
                      f"crop=iw*0.8:ih*0.8:iw*0.1:ih*0.2,scale={Wp}:{Hp}:flags=lanczos,unsharp=5:5:0.8,{GRADES['noir']},eq=contrast=1.15,format=bgra",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
frame = np.frombuffer(raw, np.uint8).reshape(Hp, Wp, 4).copy()
bg = cairo.ImageSurface.create_for_data(frame, cairo.FORMAT_ARGB32, Wp, Hp)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
c = cairo.Context(surf)
c.set_source_surface(bg, 0, 0); c.paint()
c.scale(S, S)
noir.S_OUT[0] = S

# darken the top-right wall for text
g = cairo.LinearGradient(0, 0, W, 0)
g.add_color_stop_rgba(0, 0, 0, 0, 0.2); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0.8)
c.set_source(g); c.paint()
rg = cairo.RadialGradient(1400, 330, 40, 1400, 330, 620)
rg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 0.75); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(rg); c.paint()
rg = cairo.RadialGradient(1400, 360, 40, 1400, 360, 560)
rg.add_color_stop_rgba(0, 0.9, 0.1, 0.12, 0.35); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(rg); c.paint()

gtx(c, "$4,000?", 1400, 380, 280, "Bebas Neue", col=CRIMSON, glow=2.2, track=4)
rrect(c, 1105, 70, 590, 92, 10); rgb(c, GOLD); c.fill()
tx(c, "FOR A CLEANING", 1400, 117, 62, "Bebas Neue", col=DARKINK, track=6)


# villain sticker: suit with money bag, peeking in from bottom right
def villain(cc):
    noir.figure(cc, 1690, 1230, 2.0, arms=(-25, -10, 120, 150), face="smirk", kind="suit", eyes_glow=1.0)
    # money bag in raised hand
    bx, by = 1815, 790
    cc.save(); cc.translate(bx, by)
    cc.move_to(-70, 10); cc.curve_to(-95, 120, 95, 120, 70, 10); cc.curve_to(55, -20, -55, -20, -70, 10)
    rgb(cc, (0.55, 0.42, 0.22)); cc.fill_preserve(); st(cc, 6, DARKINK)
    cc.move_to(-30, -12); cc.line_to(-40, -45); cc.line_to(40, -45); cc.line_to(30, -12); rgb(cc, (0.55, 0.42, 0.22)); cc.fill_preserve(); st(cc, 6, DARKINK)
    tx(cc, "$", 0, 60, 90, "Bebas Neue", col=GOLD_L)
    cc.restore()
sticker(c, villain, outline=10, shadow=(12, 16))

# red marker circle around the patient's mouth area + arrow

noir.vignette(c, 0.6)
surf.write_to_png(os.path.join(HERE, "thumbnail_4k.png"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "thumbnail_4k.png"), "-vf", "scale=1280:720:flags=lanczos",
                "-q:v", "2", os.path.join(HERE, "thumbnail.jpg")], check=True)
print("ok", os.path.getsize(os.path.join(HERE, "thumbnail.jpg")))
