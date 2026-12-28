"""final picture: soft glow, vignette, dust, counter, +$1 pops, captions, title; joins the sound.
python finish.py FRAMES_DIR OUT.mp4 [STEP] [T0 T1]"""
import json, math, os, subprocess, sys
import cairo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
C = "/tmp/claude-0/s/176501027019/scratchpad/cafe/"
TD = os.environ.get("TMDIR", HERE)
q = json.load(open(TD + "/tm.json"))
T, L = q["T"], q["L"]
WORDS = json.load(open(TD + "/words.json"))
POPS = json.load(open(TD + "/pops.json"))
PROJ = json.load(open(TD + "/proj.json"))
src, out = sys.argv[1:3]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 1
T0, T1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, T["END"])
W, H, FPS = 1920, 1080, 30
INK, WHITE, GOLD, GREEN, RED = (.085, .055, .045), (1, .975, .93), (1, .78, .27), (.47, .88, .45), (.95, .33, .24)
PINK, COBALT, ORANGE, AQUA = (1, .18, .52), (.10, .25, .72), (1, .42, .12), (.10, .80, .86)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
smooth = lambda p: clamp(p) ** 2 * (3 - 2 * clamp(p))
lerp = lambda a, b, p: a + (b - a) * p


def back(p, k=1.9):
    p = clamp(p) - 1
    return 1 + (k + 1) * p ** 3 + k * p ** 2


HEAD, BODY = "Sansita Black", "Averia Sans Libre"
def font(c, f, s, bold=False):
    c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(s)


def text(c, s, x, y, size, col=WHITE, f=HEAD, anchor="c", ow=0, a=1., shadow=True):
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
            capline(c, [(w, GOLD if w.lower() in KEYW else WHITE) for w, _a, _b in ws], W / 2, 1026 if T["K"] <= t < T["M"] else 985, clamp((t - ws[0][1] + .05) / .12))


# ---------------------------------------------------------------- the counter
def coin(c, x, y, r, turn=1.):
    c.save()
    c.translate(x, y)
    c.scale(math.copysign(max(.10, abs(turn)), turn), 1)
    for q, col in ((1.0, INK), (.90, (1, .55, .08)), (.72, (1, .84, .12))):
        c.new_path()
        c.arc(0, 0, r * q, 0, 6.3)
        c.set_source_rgb(*col)
        c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(1, .96, .66)
    c.set_line_width(r * .10)
    c.new_path()
    c.arc(0, 0, r * .59, math.pi * 1.05, math.pi * 1.55)
    c.stroke()
    text(c, "$", 0, r * .40, r * 1.12, (.50, .20, .02), shadow=False)
    c.restore()


HEAD, BODY = "Sansita Black", "Averia Sans Libre"


def extrude(c, s, x, y, size, col, side, depth, ow, a=1., anchor="l"):
    """clean headline lettering: soft shadow, slim dark edge, lightly lit face"""
    font(c, HEAD, size)
    e = c.text_extents(s)
    x -= {"c": e.width / 2 + e.x_bearing, "l": 0, "r": e.x_advance}[anchor]
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for k, al in ((.20, .07), (.15, .09), (.10, .12), (.055, .16)):
        c.move_to(x, y + size * .055); c.text_path(s); c.set_source_rgba(.03, .02, .02, al * a); c.set_line_width(size * k + ow * .5); c.stroke()
    c.move_to(x, y); c.text_path(s); c.set_source_rgba(*INK, a); c.set_line_width(min(ow * .62, size * .115)); c.stroke()
    g = cairo.LinearGradient(0, y - size * .72, 0, y + size * .05)
    g.add_color_stop_rgba(0, *[v + (1 - v) * .38 for v in col], a); g.add_color_stop_rgba(.55, *col, a); g.add_color_stop_rgba(1, *[v * .90 for v in col], a)
    c.move_to(x, y); c.text_path(s); c.set_source(g); c.fill()
    return e.x_advance


def capline(c, ws, x, y, p=1., size=80, fit=1640):
    """spoken words: one calm line, soft shadow, fades in"""
    font(c, BODY, size, True); s = " ".join(w for w, _ in ws); size *= min(1., fit / max(1, c.text_extents(s).x_advance)); font(c, BODY, size, True)
    sp = c.text_extents("a b").x_advance - c.text_extents("ab").x_advance; x -= c.text_extents(s).x_advance / 2; y += 8 * (1 - p); c.set_line_join(cairo.LINE_JOIN_ROUND)
    X = x
    for w, col in ws:
        for k, al in ((.34, .07), (.24, .10), (.16, .16), (.10, .55)): c.move_to(X, y + (2 if k < .11 else 5)); c.text_path(w); c.set_source_rgba(.04, .025, .02, al * p); c.set_line_width(size * k); c.stroke()
        X += c.text_extents(w).x_advance + sp
    for w, col in ws: c.move_to(x, y); c.set_source_rgba(*col, p); c.show_text(w); x += c.text_extents(w).x_advance + sp


def badge(c, x, y, s, val, bump=0., col=WHITE, a=1., label="$", spin=1.):
    """a real coin and block numbers, no box"""
    if s <= 0 or a <= 0:
        return
    c.save()
    c.translate(x, y)
    k = s * (1 + .18 * bump)
    c.scale(k, k)
    c.rotate(-.035 - .05 * bump)
    font(c, HEAD, 124)
    w = c.text_extents(val).x_advance
    x0 = -(128 + 20 + w) / 2
    c.push_group()
    coin(c, x0 + 64, -4, 64, spin)
    extrude(c, val, x0 + 146, 40, 124, col, PINK if col is WHITE else (.02, .42, .25) if col is GREEN else (.45, .0, .10), 10, 20)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def bump(t, ts, d=.28):
    return max([0.] + [(1 - (t - x) / d) ** 2 for x in ts if 0 <= t - x < d])


CR = (1640, 122, .80)
FIVE = T["NOTIF"] + .30


def spin(t, ts, d=.45):
    """the coin flips once every time money lands"""
    return min([1.] + [math.cos(6.283 * (t - x) / d) for x in ts if 0 <= t - x < d])


def counter(c, t):
    ap = L["n1a"][0] + 1.35
    if t < T["B"] and t >= ap:                          # balance chip, first mention
        p = back((t - ap) / .25)
        badge(c, CR[0], CR[1], CR[2] * p, "4.00")
    elif T["B"] <= t < T["D"]:
        badge(c, 330 if t < T["C"] else CR[0], CR[1], CR[2], "4.00")   # clear of the till
    elif T["DECL"] <= t < T["F"]:
        u = t - T["DECL"]
        sh = 16 * math.sin(u * 60) * max(0, 1 - u / .45)
        badge(c, CR[0] + sh, CR[1], CR[2], "4.00", 0, RED if u < 1.0 else WHITE)
    elif FIVE - .6 <= t < T["K"]:
        v = "5.00" if t >= FIVE else "4.00"
        a = clamp((t - FIVE + .6) / .15)
        badge(c, *CR, v, bump(t, [FIVE]), GREEN if FIVE <= t < FIVE + .7 else WHITE, a, spin=spin(t, [FIVE]))
        if 0 <= t - FIVE < .8:
            u = (t - FIVE) / .8
            text(c, "+$1", CR[0] + 150, CR[1] + 130 - 60 * smooth(u), 64, GREEN, ow=13, a=1 - smooth((u - .6) / .4))
    elif T["K"] <= t < T["M"]:                          # big in the middle, then docks
        s0 = T["K"] + .28
        if t >= s0:
            p, dk = back((t - s0) / .3), smooth((t - (T["K"] + 3.55)) / .55)
            pulse = .5 + .5 * math.sin((t - s0) * 5.2)
            badge(c, lerp(W / 2, CR[0], dk), lerp(205, CR[1], dk), lerp(1.75 * p * (1 + .012 * pulse), CR[2], dk), "5.00", spin=spin(t, [s0, s0 + 1.5, s0 + 3.0], .7))
    elif t >= T["M"] and t < T["TITLE"]:
        n = 5 + sum(t >= x for x in POPS)
        hot = n > 5 and t < POPS[-1] + .5
        badge(c, *CR, f"{n}.00", bump(t, POPS, .2), GREEN if hot else WHITE, spin=spin(t, POPS[::3]))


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
        c.scale(1, 1 + .04 * math.sin(t * 5 + i))
        puffs = [(-62, -14, 34), (-34, -44, 36), (6, -54, 38), (44, -40, 34), (68, -10, 31), (36, 12, 32), (-6, 18, 34), (-42, 12, 32)]
        tail = [(-4 - 12 * j, 62 + 24 * j, 13 - 5 * j) for j in range(2)]
        face = (1, .975, .93)
        for grow, dx, dy, cc in ((9, 5, 8, INK), (7, 0, 0, INK), (0, 0, 0, face)):
            c.set_source_rgb(*cc)
            for px, py, pr_ in puffs + tail:
                c.new_path(); c.arc(px + dx, py + dy, pr_ + grow, 0, 6.3); c.fill()
            c.rectangle(-60 + dx, -46 + dy, 122, 60); c.fill()
        extrude(c, "+$1", 2, 6, 62, GREEN, (.45, .0, .24), 4, 11, anchor="c")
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
    g = cairo.RadialGradient(W / 2, H / 2, 480, W / 2, H / 2, 1120)
    g.add_color_stop_rgba(0, 1, .2, .55, 0)
    g.add_color_stop_rgba(1, .95, .08, .42, .34 * a * (.85 + .15 * math.sin(t * 3)))
    c.set_source(g)
    c.paint()
    for k in range(16):
        s = (k * .37 + (t - T["K"]) * (.13 + .05 * (k % 3))) % 1
        x = (k * 211 + 60) % W
        if 560 < x < 1360:
            x = x - 520 if x < 960 else x + 520
        c.push_group()
        coin(c, x + 16 * math.sin(t * 1.4 + k), H * (-.08 + 1.16 * s), 20 + 9 * (k % 3), math.cos(t * (3 + k % 3) + k))
        c.pop_group_to_source()
        c.paint_with_alpha(a)


def title(c, t):
    u = t - T["TITLE"]
    if u < 0:
        return
    R = 1300 * smooth(u / .22)                          # a sunburst opens from the coin
    c.save()
    c.new_path(); c.arc(W / 2, H / 2, R, 0, 6.3); c.clip()
    bg = f"/tmp/claude-0/s/176501027019/scratchpad/ep02/plates_b/cafe_{int(u * 15) % 120:03d}.png"
    if os.path.exists(bg):
        q = cairo.ImageSurface.create_from_png(bg); z = 1.06 + .02 * u; c.save(); c.translate(W / 2, H / 2); c.scale(z * W / q.get_width(), z * H / q.get_height()); c.set_source_surface(q, -q.get_width() / 2, -q.get_height() / 2); c.paint(); c.restore()
    g = cairo.RadialGradient(W / 2, 520, 120, W / 2, 520, 1180); g.add_color_stop_rgba(0, .10, .36, .27, .62 if os.path.exists(bg) else 1); g.add_color_stop_rgba(1, .02, .10, .085, .93 if os.path.exists(bg) else 1); c.set_source(g); c.paint()
    for k in range(34):                                 # money rain, big ones close to the lens
        zk = .5 + (k * .37) % 1; coin(c, (k * 331 + 90) % 1920, ((k * 197 + u * (260 + 420 * zk)) % 1300) - 110, 12 + 30 * zk * zk, math.cos(u * (3 + k % 3) + k))
    c.restore()
    rows = [("WHAT IF YOU GOT", 124, WHITE, .06), ("$1", 400, GOLD, .16), ("EVERY TIME SOMEONE", 112, WHITE, .28), ("THOUGHT ABOUT YOU?", 158, (1, .975, .93), .38)]
    y = [262, 604, 742, 912]
    for (s, z, col, d), yy in zip(rows, y):
        if u < d:
            continue
        p = back((u - d) / .22, 1.6)
        k = 1.25 - .25 * p if z > 200 else .8 + .2 * p
        c.save()
        c.translate(W / 2, yy - z * .35)
        c.scale(k * (1 + .010 * u), k * (1 + .010 * u))
        extrude(c, s, 0, z * .35, z, col, COBALT if z > 200 else (.42, .02, .26), 26 if z > 200 else 12, 40 if z > 200 else 26, clamp((u - d) / .06), "c")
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
          "[a]format=gbrp[a2];[a2][g]blend=all_mode=screen:all_opacity=0.22,vibrance=intensity=0.06,eq=contrast=1.04:brightness=-0.006:saturation=1.0,vignette=PI/7,format=bgra")
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-filter_complex", vf, "-r", str(FPS), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(T0), "-t", str(T1 - T0), "-i", C + "mix.wav",
                           "-map", "0:v", "-map", "1:a", "-af", "volume=3.5dB,alimiter=limit=0.88:level=false", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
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


if __name__ == "__main__":
    main()
