"""sound for the EP03 opening v3: temporary voice, music, laughs and effects -> mix.wav"""
import subprocess, numpy as np, os, sys
S = "/tmp/claude-0/s/176501027019/scratchpad/"; SR = 48000; END = 34.8; n = int(END * SR); rng = np.random.default_rng(3)
def R(p, ss=0, d=None):
    p = p if os.path.exists(str(p)) else next(q for q in (f"{S}sm/sx/{p}.mp3", f"{S}sm2/sx/{p}.mp3", f"{S}sfxd/s{p}.mp3", f"{S}ep02/sx/s{p}.mp3") if os.path.exists(q)); a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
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
VT = dict(n01=.05, n02=3.24, n03=4.60, n04=5.74, n05=7.40, n06=8.60, n07=9.84, n08=13.24, n09=14.55, n10=15.68, n11=17.86, n12=18.79, n13=19.60, n14=20.42, n15=21.50, n16=23.44, n17=25.05, n18=26.00, n19=26.93, n20=30.08, n21=32.80)
for k, t in VT.items():
    a = trim(R(f"{S}sm2/v/{k}.wav")); a = hp(a, 75); a = filt(a, lambda f: 1 + .30 * np.exp(-((np.log2(np.maximum(f, 1) / 3400)) / .9) ** 2) - .18 * np.exp(-((np.log2(np.maximum(f, 1) / 320)) / .6) ** 2)); a = np.tanh(a / np.abs(a).max() * 1.5) ; put(vo, fade(a, .002, .03), t, -15.5)
e = np.sqrt(np.convolve((vo ** 2).mean(1), np.hanning(4800) / 2400, "same")); on = np.convolve((e > .01).astype(np.float32), np.hanning(7200) / 3600, "same").clip(0, 1)[:, None]
# music
def music(p, ss, t0, t1, g, fi=.02, fo=.2): a = R(p, ss, t1 - t0); i = int(t0 * SR); a = fade(a, fi, fo); a = a / np.sqrt((a ** 2).mean()) * 10 ** (g / 20); m = min(len(a), n - i); mu[i:i + m] += a[:m]
M = [x for x in sys.argv if x.startswith("m=")]; M = M[0][2:].split(",") if M else ["6", "595"]; pth = lambda m: next(q for q in (f"{S}ep02/mus/{m}.mp3", f"{S}sfxd/m{m}.mp3", f"{S}mus/m{m}.mp3") if os.path.exists(q))
C = f"{S}sm2/sx/m396.mp3"; music(C, 0, 0, 14.42, -23, .01, .05); music(C, 14.42, 15.66, 25.00, -23, .03, .03); music(C, 24., 25.95, 26.88, -24, .02, .05); music(pth(M[0]), 0, 27.66, 32.80, -24, .03, .05); music(C, 12., 32.80, 34.8, -23, .01, .25)
mu *= 1 - .42 * on
# laughs
L = lambda i, t, g, d=9, ss=0, pan=0., r=1., o=.25: put(lf, fade(sp(R(i, ss, d * r), r), .01, o), t, g, pan)
L(428, 18.76, -18, .8, 0, 0, 1.15); L(411, 19.56, -18, .85, 0, 0, .9); L(424, 20.36, -19, 3.0, 0, 0, 1., .5); L(429, 20.45, -22, 2.9, 1.); L(460, 20.5, -23, 4.4, .5, 0, 1., 1.2); L(431, 22.4, -25, 1.0, 0, -.3); L(429, 23.4, -33, 1.5, 2., -.3, 1., .4); L(460, 25.0, -33, 1.8, 2., .3, 1., .2); L(424, 32.78, -17, 2.0); L(428, 32.85, -21, 1.2, 0, .4); L(429, 32.9, -21, 1.85, .6)
lf *= 1 - .48 * on
# effects
sw = lambda t, g=-27, r=1., pan=0.: put(fx, fade(sp(R(1490), r)[:int(.6 * SR)], .005, .3), t - .12, g, pan); boom = lambda t, g=-15: put(fx, tone(95, 42, .55, 6, (1, .25)), t, g); pop = lambda t, g=-20, r=1.: put(fx, sp(R(2358), r), t, g); X = lambda i, t, g, d=2., pan=0., r=1., o=.2: put(fx, fade(sp(trim(R(i))[:int(d * r * SR)], r), .002, o), t, g, pan)
def step(t, g=-29): put(fx, lp(tone(150, 80, .09, 30, (1, .4)), 1500) + np.pad(lp(rng.normal(size=(int(.03 * SR), 2)).astype(np.float32), 1800) * .06, ((0, int(.09 * SR) - int(.03 * SR)), (0, 0))), t, g)
W = np.zeros(n, np.float32); W[:int(26.9 * SR)] = 1; W[int(3.2 * SR):int(5.7 * SR)] = .25; a = R(1177, 4, 27.5); a = a / np.sqrt((a ** 2).mean()) * 10 ** (-36 / 20); m = min(n, len(a)); fx[:m] += a[:m] * np.convolve(W, np.hanning(2400) / 1200, "same")[:m, None]
X(1642, 0., -33, 3.1, -.3, 1., .4); X(1642, 5.7, -34, 1.6, -.2, 1., .3); X(3076, .9, -21, 1.1, 0, 1.1); X(3076, 2.1, -16, 1.1, .1, .8); boom(2.18, -13); X(498, 2.16, -20, .5); sw(1.60, -23); sw(3.20, -26); X(3076, 3.3, -33, 2.2, 0, .7); sw(4.55, -30); X(2856, 5.12, -19, .15, 0, 1.1); pop(5.13, -20, 1.4)
sw(5.70, -23); X(1623, 5.72, -23, .95, -.3, 1.3); X(337, 6.0, -26, .6, 0, .8); sw(6.60, -27); X(2379, 6.62, -31, .1); put(fx, tone(330, 175, .34, 4, (1, .5, .3)), 7.02, -24)
sw(7.35, -23); X(802, 7.35, -25, 1.3, -.2, 1.25); X(3076, 7.75, -22, .8, 0, 1.3); sw(8.60, -24); X(2958, 8.62, -19, .6, 0, 1.2); X(616, 8.66, -31, .5, .2); boom(9.16, -11); X(2980, 9.16, -17, .6); X(1562, 9.68, -26, 1.2, .3, .9, .7)
sw(9.80, -26); sw(10.90, -24); put(fx, fade(lp(rng.normal(size=(int(1.0 * SR), 2)).astype(np.float32), 900) * np.linspace(0, 1, SR)[:, None] ** 2, .01, .04), 11.0, -27); [step(12.0 + t, -18) for t in (.16, .52, .88, 1.18)]; sw(13.20, -24); boom(13.24, -12)
sw(14.40, -26, .8); X(578, 15.02, -25, .62, 0, 1.25, .1); sw(15.65, -24); [X(2364, 16.03 + .045 * j, -18 - j, .07, 0, 1.5 + .2 * j) for j in range(4)]; X(833, 16.03, -27, .08, 0, 2.2); sw(16.70, -26); sw(17.75, -24); pop(17.80, -27, .9); sw(18.75, -28); sw(19.55, -27); sw(20.35, -23)
sw(21.45, -22); put(fx, tone(70, 260, .75, 1.2, (1, .5, .25)), 21.55, -18); boom(21.57, -9); X(3076, 21.7, -23, .7, 0, 1.5); sw(22.40, -23); put(fx, tone(880, 1760, .5, 5, (1, .3)), 22.55, -28)
bz = lambda t, d=.34: put(fx, fade(lp(np.sign(np.sin(2 * np.pi * 165 * np.arange(int(d * SR)) / SR))[:, None].repeat(2, 1).astype(np.float32), 1400), .01, .03), t, -23); bz(23.62); bz(24.10); sw(23.40, -27); sw(25.00, -28); sw(25.90, -26); put(fx, tone(300, 620, .16, 4, (1, .4)), 26.02, -28)
X(1092, 26.84, -15, .85, 0, 1.9, .1); boom(27.66, -15); sw(27.65, -25); X(337, 27.9, -24, 1.0, 0, 1.5); sw(29.00, -26); X(337, 29.1, -21, .9, 0, 1.9); sw(30.10, -25); [step(30.2 + .42 * j, -24) for j in range(3)]; sw(31.35, -25); X(1523, 31.4, -25, 1.3); sw(32.80, -23); sw(33.85, -23); boom(34.10, -7); X(498, 34.10, -11, .6); [X(2364, 34.2 + .07 * j_, -32, .1, (-1) ** j_ * .4, 1.6 + .1 * j_) for j_ in range(5)]
fx *= 1 - .48 * on; mix = vo + fx * .95 + lf + mu; pk = np.abs(mix).max(1); g = np.minimum(1, .84 / np.maximum(pk, 1e-6)); w = 480; G = np.minimum.reduceat(g, np.arange(0, n, w)); G = np.minimum(G, np.minimum(np.roll(G, 1), np.roll(G, -1))); G = np.convolve(np.pad(G, 2, "edge"), np.ones(5) / 5, "valid"); mix *= np.interp(np.arange(n), np.arange(len(G)) * w + w / 2, G)[:, None]; mix = fade(mix, .002, .12)
out = f"{S}sm2/mix.wav"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE); p.communicate(mix.astype(np.float32).tobytes())
db = lambda b, m_: 10 * np.log10((b[m_] ** 2).mean() + 1e-12); v = on[:, 0] > .9; print("voice", round(db(vo, v), 1), "music", round(db(mu, v), 1), "laughs", round(db(lf, v), 1), "fx", round(db(fx, v), 1))
