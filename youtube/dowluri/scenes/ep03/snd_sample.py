"""sound for the EP03 sample: temporary voice, music, laughs and effects -> mix.wav"""
import subprocess, numpy as np, os, sys
S = "/tmp/claude-0/s/176501027019/scratchpad/"; SR = 48000; END = 33.3; n = int(END * SR); rng = np.random.default_rng(3)
def R(p, ss=0, d=None):
    p = p if os.path.exists(str(p)) else next(q for q in (f"{S}sm/sx/{p}.mp3", f"{S}sfxd/s{p}.mp3", f"{S}ep02/sx/s{p}.mp3") if os.path.exists(q)); a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
def filt(a, fn): m = len(a); F = np.fft.rfft(a, 2 * m, axis=0); f = np.fft.rfftfreq(2 * m, 1 / SR); return np.fft.irfft(F * fn(f)[:, None], axis=0)[:m].astype(np.float32)
lp = lambda a, c: filt(a, lambda f: 1 / np.sqrt(1 + (f / c) ** 4)); hp = lambda a, c: filt(a, lambda f: (f / c) ** 2 / np.sqrt(1 + (f / c) ** 4))
def trim(a): e = np.abs(a).max(1); i = np.nonzero(e > e.max() * .03)[0]; return a[max(0, i[0] - 240):]
def fade(a, i=.003, o=.15): a = a.copy(); x, y = int(i * SR), min(len(a), int(o * SR)); a[:x] *= np.linspace(0, 1, x)[:, None]; a[-y:] *= np.linspace(1, 0, y)[:, None] ** 1.5; return a
def sp(a, r): i = np.arange(0, len(a) - 1, r); k = i.astype(int); f = (i - k)[:, None]; return (a[k] * (1 - f) + a[k + 1] * f).astype(np.float32)
def put(bus, a, t, g, pan=0.):
    a = a / (np.sqrt((a ** 2).mean(1)[:].max() if len(a) < 99 else np.sort((a ** 2).mean(1))[-len(a) // 12:].mean()) + 1e-9) * 10 ** (g / 20); a = a * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32); i = int(t * SR)
    if i < 0: a = a[-i:]; i = 0
    m = min(len(a), n - i)
    if m > 0: bus[i:i + m] += a[:m]
def tone(f0, f1, d, dec=6., h=(1,)): t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin((k + 1) * ph) for k, a in enumerate(h)) * np.exp(-dec * t); return fade(np.stack([y, y], 1).astype(np.float32), .002, .03)
Z = lambda: np.zeros((n, 2), np.float32); vo, fx, lf, mu = Z(), Z(), Z(), Z()
VT = dict(a1=.06, a2=2.72, b1=4.36, b2=6.66, c1=8.62, d1=12.62, d2=14.18, e1=16.52, e2=19.62, f1=21.52, f2=25.16, g1=28.34, g2=29.66)
for k, t in VT.items():
    a = trim(R(f"{S}sm/v/am_puck_{k}.wav")); a = hp(a, 75); a = filt(a, lambda f: 1 + .30 * np.exp(-((np.log2(np.maximum(f, 1) / 3400)) / .9) ** 2) - .18 * np.exp(-((np.log2(np.maximum(f, 1) / 320)) / .6) ** 2)); a = np.tanh(a / np.abs(a).max() * 1.5) ; put(vo, fade(a, .002, .03), t, -15.5)
e = np.sqrt(np.convolve((vo ** 2).mean(1), np.hanning(4800) / 2400, "same")); on = np.convolve((e > .01).astype(np.float32), np.hanning(7200) / 3600, "same").clip(0, 1)[:, None]
# music
def music(p, ss, t0, t1, g, fi=.02, fo=.2): a = R(p, ss, t1 - t0); i = int(t0 * SR); a = fade(a, fi, fo); a = a / np.sqrt((a ** 2).mean()) * 10 ** (g / 20); m = min(len(a), n - i); mu[i:i + m] += a[:m]
M = [x for x in sys.argv if x.startswith("m=")]; M = M[0][2:].split(",") if M else ["6", "595"]; pth = lambda m: next(q for q in (f"{S}ep02/mus/{m}.mp3", f"{S}sfxd/m{m}.mp3", f"{S}mus/m{m}.mp3") if os.path.exists(q))
music(pth(M[0]), 0, 0, 2.60, -24, .01, .05); music(pth(M[0]), 2.6, 4.2, 19.22, -24, .05, .03); music(pth(M[0]), 20., 21.45, 31.1, -24, .02, .25)
mu *= 1 - .42 * on
# laughs
L = lambda i, t, g, d=9, ss=0, pan=0., r=1., o=.25: put(lf, fade(sp(R(i, ss, d * r), r), .01, o), t, g, pan)
L(424, .0, -25, 2.5); L(428, .5, -28, 2., 0, .5); L(431, 4.27, -20, 1.1); L(2883, 6.56, -17, 1.0, 0, .2); L(428, 11.78, -19, .9, 0, 0, .86); L(411, 11.82, -18, 1.5, 0, 0, .9); L(424, 13.95, -19, 2.0); L(429, 14.05, -23, 2.2, 1.); L(428, 21.6, -31, 1.1, 0, -.4); L(431, 22.75, -24, 1.2, 0, .2, 1.05); L(411, 24.0, -20, 1.5, 0, .2, .88); L(424, 26.65, -24, 2.8, .3); L(460, 28.1, -23, 5.2, .5, 0, 1., .9); L(429, 29.55, -24, 3.5, 2.5, .3, 1., .8); L(2885, 30.1, -24, 1.5, 0, -.5)
k = np.ones(n, np.float32); i0 = int(31.5 * SR); i1 = int(32.2 * SR); m = np.zeros(n, np.float32); m[i0:i1] = np.linspace(0, 1, i1 - i0); m[i1:] = 1; lf[:] = lf * (1 - m[:, None]) + lp(lf, 420) * m[:, None] * .9; lf *= 1 - .30 * on
# effects
sw = lambda t, g=-27, r=1., pan=0.: put(fx, fade(sp(R(1490), r)[:int(.6 * SR)], .005, .3), t - .12, g, pan); boom = lambda t, g=-15: put(fx, tone(95, 42, .55, 6, (1, .25)), t, g); pop = lambda t, g=-20, r=1.: put(fx, sp(R(2358), r), t, g); X = lambda i, t, g, d=2., pan=0., r=1., o=.2: put(fx, fade(sp(trim(R(i))[:int(d * r * SR)], r), .002, o), t, g, pan)
a = lp(R(2254, 20, END), 5000); a = fade(a, .3, .6); a = a / np.sqrt((a ** 2).mean()) * 10 ** (-41 / 20); q = np.ones(n, np.float32)
for s, e_ in ((5.05, 6.55), (7.22, 8.55), (31.8, 33.3)): q[int(s * SR):int(e_ * SR)] = .12
fx[:min(n, len(a))] += a[:n] * np.convolve(q, np.hanning(2400) / 1200, "same")[:min(n, len(a)), None]
def step(t, g=-29): put(fx, lp(tone(150, 80, .09, 30, (1, .4)), 1500) + np.pad(lp(rng.normal(size=(int(.03 * SR), 2)).astype(np.float32), 1800) * .06, ((0, int(.09 * SR) - int(.03 * SR)), (0, 0))), t, g)
for j in range(4): step((j * .5 - .05 + .5) / 1.15 - .05)
for j in range(5): step(8.55 + (j * .5 + .2) / 1.2, -28)
for j in range(4): step(10.25 + (j * .5 + .38) / 1.15, -22)
sw(1.45, -24); put(fx, tone(180, 420, .22, 3, (1, .5, .2)), 1.92, -23); pop(1.98, -18, .8); sw(5.05); X(337, 5.32, -24, .35, 0, 1.5); X(2364, 5.67, -14, .6); pop(5.67, -17, .9); put(fx, tone(500, 1500, .35, 4), 5.70, -27); sw(6.55, -28); X(2379, 6.68, -30, .3)
sw(7.22, -23); boom(7.26, -18); X(337, 7.3, -27, .8, 0, .55); put(fx, fade(hp(rng.normal(size=(int(.16 * SR), 2)).astype(np.float32), 2500), .05, .08), 7.45, -37); put(fx, fade(hp(rng.normal(size=(int(.16 * SR), 2)).astype(np.float32), 2500), .05, .08), 7.87, -37); put(fx, fade(hp(rng.normal(size=(int(.16 * SR), 2)).astype(np.float32), 2500), .05, .08), 8.28, -37)
X(1523, 8.5, -24, 1.2); X(2379, 10.3, -25, 1.45); sw(11.8, -24); put(fx, tone(180, 420, .22, 3, (1, .5, .2)), 12.83, -23); X(833, 13.13, -26, .15, 0, 2.2, .05); pop(13.13, -17, 1.5); X(2364, 13.13, -18, .25, 0, 1.3)
sw(14.05, -25); boom(15.50, -8); X(498, 15.50, -12, .7); X(833, 15.50, -20, .4, 0, .6); [X(2364, 15.62 + .07 * j, -32, .1, (-1) ** j * .4, 1.6 + .1 * j) for j in range(7)]
sw(16.5, -29); put(fx, fade(lp(rng.normal(size=(int(1.2 * SR), 2)).astype(np.float32), 900) * np.linspace(0, 1, int(1.2 * SR))[:, None] ** 2, .01, .02), 18.0, -30); X(2856, 18.95, -24, .3)
X(3158, 19.25, -11, 1.3); X(2980, 19.25, -13, 1.6); boom(19.25, -12); X(337, 19.5, -25, .6, 0, .7); [X(2856, t, -30, .12, 0, 2.2) for t in (19.72, 19.86, 19.95)]
sw(21.5, -25); boom(21.55, -14); sw(22.65, -27); sw(23.95, -25); X(498, 25.62, -11, .6); boom(25.62, -10); X(833, 25.62, -24, .3, 0, .5); sw(26.65, -27); X(337, 28.5, -27, .7, 0, .6); sw(29.6, -25); put(fx, lp(tone(58, 50, 1.9, .3, (1, .5)), 400), 31.5, -19); put(fx, tone(880, 1320, .6, 5, (1, .3)), 32.35, -28); X(2364, 33.0, -18, .25, 0, .8); boom(33.02, -9)
fx *= 1 - .22 * on; mix = vo + fx * .95 + lf + mu; pk = np.abs(mix).max(1); g = np.minimum(1, .84 / np.maximum(pk, 1e-6)); w = 480; G = np.minimum.reduceat(g, np.arange(0, n, w)); G = np.minimum(G, np.minimum(np.roll(G, 1), np.roll(G, -1))); G = np.convolve(np.pad(G, 2, "edge"), np.ones(5) / 5, "valid"); mix *= np.interp(np.arange(n), np.arange(len(G)) * w + w / 2, G)[:, None]; mix = fade(mix, .002, .12)
out = f"{S}sm/mix.wav"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE); p.communicate(mix.astype(np.float32).tobytes())
db = lambda b, m_: 10 * np.log10((b[m_] ** 2).mean() + 1e-12); v = on[:, 0] > .9; print("voice", round(db(vo, v), 1), "music", round(db(mu, v), 1), "laughs", round(db(lf, v), 1), "fx", round(db(fx, v), 1))
