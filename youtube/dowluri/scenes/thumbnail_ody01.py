"""Thumbnails for EP01 Odysseus -> ../final/thumbnail_A.jpg, thumbnail_B.jpg (1280x720)"""
import sys, os, subprocess
sys.argv = ['x']; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ody01
from ody01 import *
OUT = os.path.join(HERE, "..", "final")
def make(name, bg, z, pan, text_x, anchor_right, glow_at=None, big=190):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080); c = cairo.Context(s)
    if bg.endswith(".png") and "/" in bg:
        ody01._SURF[bg] = cairo.ImageSurface.create_from_png(bg)
    plate(c, bg, z, pan)
    g = cairo.LinearGradient(0, 0, 1920, 0)
    if anchor_right:
        g.add_color_stop_rgba(0.45, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    else:
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(0.55, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    if glow_at:
        gx, gy = glow_at
        rg = cairo.RadialGradient(gx, gy, 0, gx, gy, 260)
        rg.add_color_stop_rgba(0, 1, 0.55, 0.1, 0.55); rg.add_color_stop_rgba(1, 1, 0.4, 0, 0)
        c.set_operator(cairo.OPERATOR_ADD); c.set_source(rg); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    carved(c, "20 YEARS", text_x, 560, big, col=GOLD_L, glow=1.4)
    carved(c, "TO GET HOME", text_x, 720, 104, col=(1, 0.95, 0.85), glow=1.0)
    parchment(c, text_x - 230, 790, 460, 150, seed=77, key=False)
    tx(c, "CREW LEFT ALIVE", text_x, 845, 30, SERIF, col=INK, bold=True, track=4)
    tx(c, "600", text_x - 135, 915, 64, SERIF, col=RED_INK, bold=True, track=4)
    tx(c, "1", text_x + 120, 915, 64, SERIF, col=RED_INK, bold=True)
    c.move_to(text_x - 40, 893); c.line_to(text_x + 70, 893); st(c, 7, RED_INK)
    c.move_to(text_x + 52, 876); c.line_to(text_x + 78, 893); c.line_to(text_x + 52, 910); st(c, 7, RED_INK)
    s.write_to_png(f"/tmp/{name}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/{name}.png", "-vf", "scale=1280:720:flags=lanczos", "-q:v", "2",
                    os.path.join(OUT, f"{name}.jpg")], check=True)
ody01._SURF["warrior"] = None
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/gen/thumb_1.png", "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.6", f"{SEL}/warrior.png"], check=True)
del ody01._SURF["warrior"]
make("thumbnail_A", "cavef", 1.0, (0, 0), 1420, True)
make("thumbnail_C", "cavef", 1.32, (0.08, -0.12), 1440, True, glow_at=(940, 330), big=185)
make("thumbnail_B", "warrior", 1.06, (-0.025, 0), 1420, True)
print("ok")
