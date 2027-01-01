"""sound for the EP03 opening v4: temporary voice, music, laughs and effects -> mix.wav"""
import subprocess, numpy as np, os, sys
S = "/tmp/claude-0/s/176501027019/scratchpad/"; SR = 48000; END = 38.1; n = int(END * SR); rng = np.random.default_rng(3)
def R(p, ss=0, d=None):
    p = p if os.path.exists(str(p)) else next(q for q in (f"{S}sm3/sx/{p}.mp3", f"{S}sm/sx/{p}.mp3", f"{S}sm2/sx/{p}.mp3", f"{S}sfxd/s{p}.mp3", f"{S}ep02/sx/s{p}.mp3") if os.path.exists(q)); a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
def filt(a, fn): m = len(a); F = np.fft.rfft(a, 2 * m, axis=0); f = np.fft.rfftfreq(2 * m, 1 / SR); return np.fft.irfft(F * fn(f)[:, None], axis=0)[:m].astype(np.float32)
lp = lambda a, c: filt(a, lambda f: 1 / np.sqrt(1 + (f / c) ** 4)); hp = lambda a, c: filt(a, lambda f: (f / c) ** 2 / np.sqrt(1 + (f / c) ** 4))
def trim(a): e = np.abs(a).max(1); i = np.nonzero(e > e.max() * .03)[0]; return a[max(0, i[0] - 240):]
def fade(a, i=.003, o=.15): a = a.copy(); x, y = int(i * SR), min(len(a), int(o * SR)); a[:x] *= np.linspace(0, 1, x)[:, None]; a[-y:] *= np.linspace(1, 0, y)[:, None] ** 1.5; return a
def sp(a, r): i = np.arange(0, len(a) - 1.001, r); i = i[i < len(a) - 1.001]; k = i.astype(int); f = (i - k)[:, None]; return (a[k] * (1 - f) + a[k + 1] * f).astype(np.float32)
def put(bus, a, t, g, pan=0.):
    a = a / (np.sqrt((a ** 2).mean(1)[:].max() if len(a) < 99 else np.sort((a ** 2).mean(1))[-len(a) // 12:].mean()) + 1e-9) * 10 ** (g / 20); a = a * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32); i = int(t * SR)
    if i < 0: a = a[-i:]; i = 0
    m = min(len(a), n - i)
    if m > 0: bus[i:i + m] += a[:m]
def tone(f0, f1, d, dec=6., h=(1,)): t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin((k + 1) * ph) for k, a in enumerate(h)) * np.exp(-dec * t); return fade(np.stack([y, y], 1).astype(np.float32), .002, .03)
Z = lambda: np.zeros((n, 2), np.float32); vo, fx, lf, mu, hit = Z(), Z(), Z(), Z(), Z(); K = 3.3     # shots from "say" on sit 3.3 s later than in v3
VT = dict(n01=1.27, n02=4.43, n03=5.72, c1=6.79, n04=7.56, c2=8.72, n05=9.28, n06=10.53, n07=11.80, n08=15.13, n09=16.42, c3=17.76, n10=18.98, n11=21.16, n12=22.09, n13=22.90, n14=23.72, n15=24.80, n16=26.74, n17=28.35, n18=29.30, n19=30.23, n20=33.47, n21=36.26)
on0 = np.zeros(n, np.float32)
for k, t in VT.items():
    raw = R(f"{S}sm3/v/{k}.wav"); a = trim(raw); ld = len(raw) - len(a); raw = raw[max(0, ld - int(.11 * SR)):]; t -= (len(raw) - len(a)) / SR; a = raw; a = hp(a, 75); a = filt(a, lambda f: 1 + .42 * np.exp(-((np.log2(np.maximum(f, 1) / 3400)) / .9) ** 2) - .20 * np.exp(-((np.log2(np.maximum(f, 1) / 320)) / .6) ** 2)); a = np.tanh(a / np.abs(a).max() * 1.7); put(vo, fade(a, .004, .03), t, -14); on0[max(0, int((t - .07) * SR)):int((t + len(a) / SR + .02) * SR)] = 1
# duck curve: 60 ms down just before a word, 130 ms back up after it
on = np.convolve(on0, np.hanning(int(.10 * SR)) / np.hanning(int(.10 * SR)).sum(), "same").clip(0, 1)[:, None]; cs = np.cumsum(np.pad(on0, (0, 1)))
def duck(b, g, mid): w = filt(b, lambda f: 1 - mid * np.exp(-((np.log2(np.maximum(f, 1) / 2000)) / 1.25) ** 2)); return b * (1 - on) + w * g * on
def music(p, ss, t0, t1, g, fi=.02, fo=.2): a = R(p, ss, t1 - t0); i = int(t0 * SR); a = fade(a, fi, fo); a = a / np.sqrt((a ** 2).mean()) * 10 ** (g / 20); m = min(len(a), n - i); mu[i:i + m] += a[:m]
pth = lambda m: next(q for q in (f"{S}ep02/mus/{m}.mp3", f"{S}sfxd/m{m}.mp3", f"{S}mus/m{m}.mp3") if os.path.exists(q)); C = f"{S}sm2/sx/m396.mp3"
music(C, 0, 1.22, 15.08, -23, .01, .04); music(C, 14.42, 16.30, 28.30, -23, .03, .03); music(C, 24., 29.25, 30.18, -24, .02, .05); music(pth("6"), 0, 30.96, 36.10, -24, .03, .05); music(C, 12., 36.10, 38.1, -23, .01, .25)
mu = duck(mu, .24, .75)
L = lambda i, t, g, d=9, ss=0, pan=0., r=1., o=.25: put(lf, fade(sp(R(i, ss, d * r), r), .01, o), t, g, pan)
L(428, 22.55, -18, .30, .1, 0, 1.15, .1); L(411, 23.40, -18, .32, .1, 0, .9, .1); L(424, 24.06, -19, .72, 0, 0, 1., .2); L(429, 24.10, -22, .68, 1.); L(460, 24.1, -22, 2.4, .5, 0, 1., .8); L(429, 26.70, -33, 1.5, 2., -.3, 1., .4); L(460, 29.2, -35, 1.0, 2., .3, 1., .2); L(424, 36.9, -16, 1.2); L(428, 36.95, -21, 1.1, 0, .4); L(429, 36.9, -20, 1.2, .6)
lf = duck(lf, .22, .6)
sw = lambda t, g=-27, r=1., pan=0.: put(fx, fade(sp(R(1490), r)[:int(.6 * SR)], .005, .3), t - .12, g, pan); boom = lambda t, g=-15, b=None: put(fx if b is None else b, tone(95, 42, .55, 6, (1, .25)), t, g); pop = lambda t, g=-20, r=1.: put(fx, sp(R(2358), r), t, g)
def X(i, t, g, d=2., pan=0., r=1., o=.2, ss=0, b=None): put(fx if b is None else b, fade(sp(trim(R(i, ss))[:int(d * r * SR)], r), .002, o), t, g, pan)
def step(t, g=-29): put(fx, lp(tone(150, 80, .09, 30, (1, .4)), 1500) + np.pad(lp(rng.normal(size=(int(.03 * SR), 2)).astype(np.float32), 1800) * .06, ((0, int(.09 * SR) - int(.03 * SR)), (0, 0))), t, g)
# ---- cold open: nobody talks, so the effects get the whole stage
def screech(d):
    t = np.arange(int(d * SR)) / SR; j = np.cumsum(rng.normal(size=len(t))) * .0016; j -= np.convolve(j, np.ones(4800) / 4800, "same"); y = 0
    for f0, a_ in ((820, 1.), (1240, .8), (1710, .5), (2480, .35)): ph = 2 * np.pi * np.cumsum(f0 * (1 + .10 * np.sin(2 * np.pi * 5 * t) * 0 + .06 * j + .10 * t / d)) / SR; y = y + a_ * np.sign(np.sin(ph)) * .5 + a_ * np.sin(ph * 1.013)
    y = y * (.7 + .3 * np.abs(lp(rng.normal(size=(len(t), 2)).astype(np.float32), 60)[:, 0]) * 8).clip(0, 1.4); return fade(hp(lp(np.stack([y, y], 1).astype(np.float32), 4200), 500), .01, .05)
put(hit, screech(.36), 0, -19); X(720, 0., -24, .30, -.2, 1., .05, 0, hit); X(2958, .27, -11, .9, 0, 1., .3, 0, hit); X(1143, .27, -17, 1.0, 0, 1.3, .3, 1.2, hit); boom(.28, -8, hit); X(1687, .30, -15, .8, .2, 1., .3, 0, hit); X(759, .34, -21, .7, -.3, 1., .2, 0, hit); X(351, .36, -19, .86, 0, 1.1, .10, 1.0, hit); X(3076, .75, -17, .45, 0, 1., .1, 0, hit)
# ---- the rest: loud things land in the gaps between words
W = np.zeros(n, np.float32); W[int(1.2 * SR):int(30.2 * SR)] = 1; W[int(4.4 * SR):int(7.6 * SR)] = .25; a = R(1177, 4, 31); a = a / np.sqrt((a ** 2).mean()) * 10 ** (-36 / 20); m = min(n, len(a)); fx[:m] += a[:m] * np.convolve(W, np.hanning(2400) / 1200, "same")[:m, None]
sw(1.20, -22); sw(2.80, -25); X(3076, 3.5, -24, .8, .1, .8); sw(4.40, -25); X(2856, 6.17, -19, .15, 0, 1.1); pop(6.18, -20, 1.4); sw(5.75, -27); put(fx, tone(880, 1320, .35, 7, (1, .4)), 7.18, -25)
sw(7.56, -25); X(1623, 7.60, -27, .9, -.3, 1.3); X(337, 7.8, -25, .6, 0, .8); sw(8.50, -26); X(2379, 8.52, -36, .1)
sw(9.22, -25); X(3076, 10.02, -21, .45, 0, 1.3); sw(10.50, -23); X(1687, 10.50, -38, .45, .2, 1., .1); put(fx, tone(900, 260, .5, 2.2, (1, .2)), 10.86, -29); boom(11.41, -10); X(2980, 11.40, -12, .8, .2); X(1562, 11.43, -17, .9, .3, .9, .4)
sw(11.70, -25); sw(12.80, -24); [step(13.9 + t, -22) for t in (.16, .52, .88)]; sw(13.90, -25); put(fx, fade(lp(rng.normal(size=(int(.5 * SR), 2)).astype(np.float32), 900) * np.linspace(0, 1, int(.5 * SR))[:, None] ** 2, .01, .03), 14.60, -27); sw(15.10, -24); boom(15.06, -13); X(498, 15.08, -20, .4)
sw(16.30, -26, .8); X(578, 17.28, -24, .30, 0, 1.25, .1); sw(17.55, -24); sw(18.95, -24); [X(2364, 19.33 + .045 * j, -18 - j, .07, 0, 1.5 + .2 * j) for j in range(4)]; sw(20.0, -26); sw(21.05, -24); sw(22.05, -28); sw(22.85, -27); sw(23.65, -23); boom(23.60, -14)
sw(24.75, -22); put(fx, tone(70, 260, .75, 1.2, (1, .5, .25)), 24.80, -25); boom(24.72, -12); X(1143, 24.70, -25, .8, 0, 1.3, .3, 1.2); X(3076, 25.0, -28, .6, 0, 1.5); sw(25.70, -22); put(fx, tone(880, 1760, .5, 5, (1, .3)), 26.46, -25)
bz = lambda t, d=.34: put(fx, fade(lp(np.sign(np.sin(2 * np.pi * 165 * np.arange(int(d * SR)) / SR))[:, None].repeat(2, 1).astype(np.float32), 1400), .01, .03), t, -23); bz(26.72, .2); bz(27.40); sw(26.70, -27); sw(28.30, -28); sw(29.20, -26)
X(1092, 30.16, -16, .82, 0, 1.9, .1); boom(30.96, -15); sw(30.95, -25); X(337, 31.2, -25, 1.0, 0, 1.5); sw(32.30, -26); X(337, 32.4, -22, .9, 0, 1.9); sw(33.40, -25); [step(33.5 + .42 * j, -24) for j in range(3)]; sw(34.65, -25); X(1523, 34.7, -26, 1.3); sw(36.10, -23); sw(37.15, -23); boom(37.40, -7); X(498, 37.40, -11, .6); [X(2364, 37.5 + .07 * j_, -32, .1, (-1) ** j_ * .4, 1.6 + .1 * j_) for j_ in range(5)]
fx = duck(fx, .20, .6); mix = vo + fx * .95 + lf + mu + hit; pk = np.abs(mix).max(1); g = np.minimum(1, .84 / np.maximum(pk, 1e-6)); w = 480; G = np.minimum.reduceat(g, np.arange(0, n, w)); G = np.minimum(G, np.minimum(np.roll(G, 1), np.roll(G, -1))); G = np.convolve(np.pad(G, 2, "edge"), np.ones(5) / 5, "valid"); mix *= np.interp(np.arange(n), np.arange(len(G)) * w + w / 2, G)[:, None]; mix = fade(mix, .002, .12)
out = f"{S}sm3/mix.wav"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "pcm_s16le", out], stdin=subprocess.PIPE); p.communicate(mix.astype(np.float32).tobytes())
db = lambda b, m_: 10 * np.log10((b[m_] ** 2).mean() + 1e-12); v = on[:, 0] > .9; print("voice", round(db(vo, v), 1), "music", round(db(mu, v), 1), "laughs", round(db(lf, v), 1), "fx", round(db(fx, v), 1))
rest = mu + lf + fx + hit
for k, t in VT.items(): a = trim(R(f"{S}sm3/v/{k}.wav")); q = slice(int(t * SR), int(t * SR) + len(a)); print(k, f"{t:.2f}-{t + len(a) / SR:.2f}", "gap", round(db(vo, q) - db(rest, q), 1), end=" | ")
print()
