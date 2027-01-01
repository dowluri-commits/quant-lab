"""final picture: soft glow, vignette, dust, counter, +$1 pops, captions, title; joins the sound.
python finish.py FRAMES_DIR OUT.mp4 [STEP] [T0 T1]"""
import json, math, os, subprocess, sys
import cairo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
C = "/tmp/claude-0/s/176501027019/scratchpad/cafe/"
q = json.load(open(HERE + "/tm.json"))
T, L = q["T"], q["L"]
WORDS = json.load(open(HERE + "/words.json"))
POPS = json.load(open(HERE + "/pops.json"))
PROJ = json.load(open(HERE + "/proj.json"))
src, out = sys.argv[1:3]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 1
T0, T1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, T["END"])
W, H, FPS = 1920, 1080, 30
INK, WHITE, GOLD, GREEN, RED = (.09, .06, .07), (1, 1, 1), (1, .80, .25), (.25, .86, .45), (.95, .26, .22)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
smooth = lambda p: clamp(p) ** 2 * (3 - 2 * clamp(p))
lerp = lambda a, b, p: a + (b - a) * p


def back(p, k=1.9):
    p = clamp(p) - 1
    return 1 + (k + 1) * p ** 3 + k * p ** 2


def font(c, f, s, bold=True):
    c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(s)


def text(c, s, x, y, size, col=WHITE, f="Montserrat", anchor="c", ow=0, a=1., shadow=True):
    font(c, f, size)
    e = c.text_extents(s)
    x -= {"c": e.width / 2 + e.x_bearing, "l": 0, "r": e.x_advance}[anchor]
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        c.move_to(x + 2, y + size * .07)
        c.text_path(s)
        c.set_source_rgba(0, 0, 0, .35 * a)
        c.set_line_width(ow + 4)
        c.stroke_preserve()
        c.fill()
    c.move_to(x, y)
    c.text_path(s)
    if ow:
        c.set_source_rgba(*INK, a)
        c.set_line_width(ow)
        c.stroke_preserve()
    c.set_source_rgba(*col, a)
    c.fill()
    return e.x_advance


def rr(c, x, y, w, h, r):
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


# ---------------------------------------------------------------- captions: 1-3 words
KEYW = {"four": GOLD, "dollars": GOLD, "six.": GOLD, "dollar.": GREEN, "dollar": GREEN, "thinks": GOLD, "thinking": GOLD, "large.": GOLD, "buzzes.": GOLD, "every": GOLD, "entire": GOLD}
CHUNKS = []
for ln, ws in WORDS.items():
    cur = []
    for i, (w, a, b) in enumerate(ws):
        cur.append((w, a, b))
        s = " ".join(x[0] for x in cur)
        if len(cur) == 3 or len(s) > 15 or w[-1] in ".,?!" or i == len(ws) - 1:
            CHUNKS.append([cur, ln])
            cur = []
for i, (ws, ln) in enumerate(CHUNKS):
    end = ws[-1][2] + .16
    if i + 1 < len(CHUNKS):
        end = min(end if CHUNKS[i + 1][0][0][1] - ws[-1][2] > .35 else 99, CHUNKS[i + 1][0][0][1] - .01)
    CHUNKS[i].append(end)


def captions(c, t):
    for ws, ln, end in CHUNKS:
        if ws[0][1] - .03 <= t < end:
            p = back((t - ws[0][1] + .03) / .13, 1.5)
            size = 74
            font(c, "Montserrat", size)
            sp = 20
            wd = [c.text_extents(w[0]).x_advance for w in ws]
            tot = sum(wd) + sp * (len(ws) - 1)
            c.save()
            c.translate(W / 2, 968)
            c.scale(.86 + .14 * p, .86 + .14 * p)
            x = -tot / 2
            for (w, a, b), d in zip(ws, wd):
                col = KEYW.get(w.lower(), WHITE)
                text(c, w, x, 0, size, col, anchor="l", ow=15)
                x += d + sp
            c.restore()


# ---------------------------------------------------------------- the counter
def badge(c, x, y, s, val, bump=0., col=WHITE, a=1., label="$"):
    c.save()
    c.translate(x, y)
    k = s * (1 + .16 * bump)
    c.scale(k, k)
    font(c, "Montserrat", 92)
    w = c.text_extents(val).x_advance
    tot = 118 + 24 + w
    x0 = -tot / 2
    for r, al in ((46, .10), (26, .13)):
        rr(c, x0 - r, -62 - r, tot + 2 * r, 112 + 2 * r, 40)
        c.set_source_rgba(.05, .03, .06, al * a)
        c.fill()
    g = cairo.LinearGradient(0, -58, 0, 46)
    g.add_color_stop_rgba(0, .36, .92, .55, a)
    g.add_color_stop_rgba(1, .10, .62, .32, a)
    rr(c, x0, -56, 118, 100, 28)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*INK, a)
    c.set_line_width(8)
    c.stroke()
    rr(c, x0 + 10, -47, 98, 26, 13)
    c.set_source_rgba(1, 1, 1, .28 * a)
    c.fill()
    text(c, label, x0 + 59, 28, 88, WHITE, "Montserrat", "c", 0, a, False)
    text(c, val, x0 + 142, 30, 92, col, "Montserrat", "l", 14, a)
    rr(c, x0 + 142, 56, w, 9, 4)
    c.set_source_rgba(.32, .90, .52, a)
    c.fill()
    c.restore()


def bump(t, ts, d=.28):
    return max([0.] + [(1 - (t - x) / d) ** 2 for x in ts if 0 <= t - x < d])


CR = (1610, 118, .82)
FIVE = T["NOTIF"] + .30


def counter(c, t):
    ap = L["n1a"][0] + 1.35
    if t < T["B"] and t >= ap:                          # balance chip, first mention
        p = back((t - ap) / .25)
        badge(c, CR[0], CR[1], CR[2] * p, "4.00")
    elif T["B"] <= t < T["D"]:
        badge(c, *CR, "4.00")
    elif T["DECL"] <= t < T["F"]:
        u = t - T["DECL"]
        sh = 16 * math.sin(u * 60) * max(0, 1 - u / .45)
        badge(c, CR[0] + sh, CR[1], CR[2], "4.00", 0, RED if u < 1.0 else WHITE)
    elif FIVE - .6 <= t < T["K"]:
        v = "5.00" if t >= FIVE else "4.00"
        a = clamp((t - FIVE + .6) / .15)
        badge(c, *CR, v, bump(t, [FIVE]), GREEN if FIVE <= t < FIVE + .7 else WHITE, a)
        if 0 <= t - FIVE < .8:
            u = (t - FIVE) / .8
            text(c, "+$1", CR[0] + 150, CR[1] + 130 - 60 * smooth(u), 64, GREEN, ow=13, a=1 - smooth((u - .6) / .4))
    elif T["K"] <= t < T["M"]:                          # big in the middle, then docks
        s0 = T["K"] + .28
        if t >= s0:
            p, dk = back((t - s0) / .3), smooth((t - (T["K"] + 3.55)) / .55)
            pulse = .5 + .5 * math.sin((t - s0) * 5.2)
            badge(c, lerp(W / 2, CR[0], dk), lerp(560, CR[1], dk), lerp(1.75 * p * (1 + .012 * pulse), CR[2], dk), "5.00")
    elif t >= T["M"] and t < T["TITLE"]:
        n = 5 + sum(t >= x for x in POPS)
        hot = n > 5 and t < POPS[-1] + .5
        badge(c, *CR, f"{n}.00", bump(t, POPS, .2), GREEN if hot else WHITE)


def thoughts(c, t, f):
    if not T["M"] <= t < T["N"]:
        return
    pr = PROJ.get(str(f)) or PROJ[min(PROJ, key=lambda k: abs(int(k) - f))]
    for i, (name, x, y, r) in enumerate(pr):
        u = t - POPS[i]
        if u < 0:
            continue
        p = back(u / .22, 2.4)
        yy = y - r - 18 - 26 * smooth(u / 1.6) + 5 * math.sin(t * 3 + i)
        s = clamp(.62 + r / 210, .7, 1.25)
        c.save()
        c.translate(clamp(x, 90, W - 90), max(yy, 74))
        c.scale(p * s, p * s)
        c.rotate(.06 * math.sin(t * 2.2 + i * 2))
        rr(c, -72, -62, 144, 76, 30)
        c.set_source_rgba(0, 0, 0, .25)
        c.save(); c.translate(3, 7); c.fill_preserve(); c.restore()
        c.set_source_rgb(1, 1, 1)
        c.fill_preserve()
        c.set_source_rgb(*INK)
        c.set_line_width(7)
        c.stroke()
        c.move_to(-14, 12); c.line_to(0, 34); c.line_to(16, 12); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.move_to(-14, 14); c.line_to(0, 34); c.line_to(16, 14)
        c.set_source_rgb(*INK); c.stroke()
        c.rectangle(-12, 6, 26, 8); c.set_source_rgb(1, 1, 1); c.fill()
        text(c, "+$1", 0, -5, 54, (.10, .62, .32), "Montserrat", "c", 0, 1, False)
        c.restore()
        if u < .35:                                     # tiny spark burst
            for k in range(7):
                a = k * 6.28 / 7 + i
                d0, d1 = 60 + 70 * smooth(u / .35), 74 + 90 * smooth(u / .35)
                c.move_to(x + d0 * math.cos(a), max(yy, 74) - 24 + d0 * .7 * math.sin(a))
                c.line_to(x + d1 * math.cos(a), max(yy, 74) - 24 + d1 * .7 * math.sin(a))
                c.set_source_rgba(*GOLD, 1 - u / .35)
                c.set_line_width(7)
                c.stroke()


rs = np.random.default_rng(7)
DUST = rs.random((46, 6))


def dust(c, t):
    shot_ok = not (T["B"] <= t < T["C"] or T["D"] <= t < T["E"] or T["H"] <= t < T["I"])
    if not shot_ok:
        return
    for a, b, s, v, ph, al in DUST:
        x = ((a + t * (.006 + .010 * v)) % 1.1 - .05) * W
        y = ((b - t * (.004 + .009 * s) + .012 * math.sin(t * .8 + ph * 6)) % 1.1 - .05) * H
        r = 1.6 + 3.6 * s * s
        k = (.10 + .30 * al) * (.6 + .4 * math.sin(t * 1.3 + ph * 9))
        g = cairo.RadialGradient(x, y, 0, x, y, r * 2)
        g.add_color_stop_rgba(0, 1, .93, .72, k)
        g.add_color_stop_rgba(1, 1, .93, .72, 0)
        c.set_source(g)
        c.arc(x, y, r * 2, 0, 6.3)
        c.fill()


def magic(c, t):
    """soft green money light while the rule is explained"""
    a = clamp((t - T["K"] - .3) / .5) * clamp((T["M"] - t) / .3) * (T["K"] <= t < T["M"])
    if a <= 0:
        return
    g = cairo.RadialGradient(W / 2, H / 2, 420, W / 2, H / 2, 1120)
    g.add_color_stop_rgba(0, .2, .9, .5, 0)
    g.add_color_stop_rgba(1, .10, .75, .42, .30 * a * (.85 + .15 * math.sin(t * 3)))
    c.set_source(g)
    c.paint()
    for k in range(18):
        s = (k * .37 + (t - T["K"]) * (.10 + .05 * (k % 3))) % 1
        x, y = (k * 211 + 60) % W, H * (1.05 - 1.15 * s)
        if 640 < x < 1280:
            x = x - 560 if x < 960 else x + 520
        text(c, "$", x + 20 * math.sin(t * 1.4 + k), y, 30 + 16 * (k % 3), (.55, 1, .70), a=.55 * a * math.sin(s * math.pi), shadow=False)


def title(c, t):
    u = t - T["TITLE"]
    if u < 0:
        return
    c.set_source_rgba(.05, .03, .06, .66 * smooth(u / .18))
    c.paint()
    rows = [("WHAT IF YOU GOT", 92, WHITE, 0.), ("$1", 330, GREEN, .10), ("EVERY TIME SOMEONE", 92, WHITE, .22), ("THOUGHT ABOUT YOU?", 124, GOLD, .32)]
    y = [300, 600, 730, 868]
    for (s, z, col, d), yy in zip(rows, y):
        if u < d:
            continue
        p = back((u - d) / .22, 1.6)
        k = 1.25 - .25 * p if z > 200 else .8 + .2 * p
        c.save()
        c.translate(W / 2, yy - z * .35)
        c.scale(k * (1 + .010 * u), k * (1 + .010 * u))
        text(c, s, 0, z * .35, z, col, "Montserrat", ow=24 if z > 200 else 16, a=clamp((u - d) / .08))
        c.restore()


def main():
    f0, f1 = int(T0 * FPS), int(round(T1 * FPS))
    files = [f for f in range(f0 - f0 % STEP, f1, STEP)]
    have = lambda f: os.path.exists(f"{src}/f_{f:05d}.png")
    files = [f - 1 if f >= T["TITLE"] * FPS + 6 and not have(f) and have(f - 1) else f for f in files]   # under the title card: on twos
    missing = [f for f in files if not have(f)]
    if missing:
        sys.exit(f"missing {len(missing)} frames, first {missing[:5]}")
    lst = C + "list.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(src)}/f_{f:05d}.png'\nduration {STEP / FPS:.6f}\n" for f in files))
    vf = ("scale=1920:1080:flags=lanczos,split[a][b];[b]scale=480:270,curves=all='0/0 0.62/0 0.95/0.75 1/1',gblur=sigma=9,scale=1920:1080,format=gbrp[g];"
          "[a]format=gbrp[a2];[a2][g]blend=all_mode=screen:all_opacity=0.22,vibrance=intensity=0.16,eq=contrast=1.05:brightness=-0.010:saturation=1.03,vignette=PI/7,format=bgra")
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-filter_complex", vf, "-r", str(FPS), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(T0), "-t", str(T1 - T0), "-i", C + "mix.wav",
                           "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n, i = W * H * 4, 0
    while i < f1 - f0:
        buf = rd.stdout.read(n)
        if len(buf) < n:
            break
        a = bytearray(buf)
        s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_RGB24, W, H, W * 4)
        c = cairo.Context(s)
        t = (f0 + i) / FPS
        dust(c, t)
        magic(c, t)
        thoughts(c, t, f0 + i)
        counter(c, t)
        captions(c, t)
        title(c, t)
        s.flush()
        wr.stdin.write(a)
        i += 1
    wr.stdin.close()
    wr.wait()
    print("frames", i, "->", out)


main()
