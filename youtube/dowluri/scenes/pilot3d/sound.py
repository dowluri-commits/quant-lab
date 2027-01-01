"""voice, room tone, music, effects -> mix.wav (48 kHz stereo), voice.wav for word timing"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
import timing as TI
SR = 48000
SFX = "/tmp/claude-0/s/176501027019/scratchpad/sfxd/"
q, L = TI.T, TI.L
END = q["END"]
n = int(END * SR)
rng = np.random.default_rng(3)


def db(x):
    return 10 ** (x / 20)


def read(p, trim=True):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    if trim:
        i = np.where(np.abs(a).max(1) > .02 * np.abs(a).max())[0]
        a = a[max(0, i[0] - 40):]
    return a


def norm(a, peak=1.0):
    return a / (np.abs(a).max() + 1e-9) * peak


def fade(a, i=.005, o=.05):
    a = a.copy()
    k, j = max(1, int(i * SR)), max(1, int(o * SR))
    a[:k] *= np.linspace(0, 1, k)[:, None]
    a[-j:] *= np.linspace(1, 0, j)[:, None]
    return a


def put(bus, a, t, g=0.0, pan=0.0):
    i = int(t * SR)
    a = a[:max(0, len(bus) - i)] * db(g) * np.array([1 - max(0, pan), 1 + min(0, pan)])
    bus[i:i + len(a)] += a


def speed(a, r):
    x = np.arange(0, len(a) - 1, r)
    return np.stack([np.interp(x, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1)


def lp(a, f):
    k = np.exp(-2 * np.pi * f / SR)
    from numpy.fft import rfft, irfft
    F = np.fft.rfftfreq(len(a), 1 / SR)
    H = 1 / np.sqrt(1 + (F / f) ** 4)
    return irfft(rfft(a, axis=0) * H[:, None], len(a), axis=0)


def hp(a, f):
    from numpy.fft import rfft, irfft
    F = np.fft.rfftfreq(len(a), 1 / SR)
    H = (F / f) ** 2 / np.sqrt(1 + (F / f) ** 4)
    return irfft(rfft(a, axis=0) * H[:, None], len(a), axis=0)


def verb(a, wet=.12, d=.35):
    m = int(d * SR)
    ir = rng.normal(size=(m, 2)) * np.exp(-np.arange(m) / SR / (d / 5))[:, None]
    ir = lp(ir, 4200)
    ir /= np.sqrt((ir ** 2).sum(0))
    N = len(a) + m
    w = np.fft.irfft(np.fft.rfft(a, N, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0)
    out = np.zeros((N, 2))
    out[:len(a)] = a
    return out + wet * w


def tone(f0, f1, d, h=(1, .3, .1), a=.004, dec=6):
    t = np.arange(int(d * SR)) / SR
    f = f0 + (f1 - f0) * (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(k * np.sin((i + 1) * ph) for i, k in enumerate(h)) * np.exp(-t * dec) * np.clip(t / a, 0, 1)
    return np.stack([y, y], 1)


def curve(pts):
    return np.interp(np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts])


def eq(a, bands, shelf=None):
    """smooth bell boosts and cuts: (centre Hz, width in octaves, dB); shelf = (Hz, dB)"""
    F = np.fft.rfftfreq(len(a), 1 / SR) + 1e-6
    g = np.zeros(len(F))
    for f, o, d in bands:
        g += d * np.exp(-.5 * (np.log2(F / f) / (o / 2)) ** 2)
    if shelf:
        g += shelf[1] / (1 + (shelf[0] / F) ** 3)
    return np.fft.irfft(np.fft.rfft(a, axis=0) * db(g)[:, None], len(a), axis=0)


def level(x, target=-17., ratio=3.):
    """even out loud and quiet syllables so every word stays in front"""
    w = int(.030 * SR)
    e = np.sqrt(np.convolve(x[:, 0] ** 2, np.ones(w) / w, "same")) + 1e-6
    d = np.clip(20 * np.log10(e) - target, -14, 12)
    g = -d * (1 - 1 / ratio)
    g[20 * np.log10(e) < -44] = 0
    k = int(.050 * SR)
    g = np.convolve(g, np.ones(k) / k, "same")
    return x * db(np.clip(g, -9, 6))[:, None]


# ---- voice
voice = np.zeros((n, 2))
dry = np.zeros((n, 2))
for k, (a, b) in L.items():
    x, sr = TI.load(k)
    x = np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x)
    x = np.stack([x, x], 1)
    r = np.sqrt((x[np.abs(x[:, 0]) > .02] ** 2).mean())
    x = hp(x * db(-19.5) / r, 80)
    put(dry, np.tanh(x * 1.6) / 1.6, a)
    x = eq(x, [(260, 1.3, -3.5), (3200, 1.6, 5.0)], (7500, 3.0))      # less mud, more consonants and air
    x = level(x) * db(1.5)
    x = np.tanh(x * 1.5) / 1.5
    if k in ("b1", "h1"):
        put(voice, verb(x, .09, .25), a, 0, -.06 if k == "b1" else .04)
    else:
        put(voice, x, a)
sf.write("/tmp/claude-0/s/176501027019/scratchpad/cafe/voice.wav", dry[:, 0], SR)

# ---- beds
fx = np.zeros((n, 2))
amb = norm(read(SFX + "s444.mp3", False))[SR * 8:SR * 8 + n]
amb = lp(amb, 5200)
amb *= db(-31) / np.sqrt((amb ** 2).mean())
S, CO, BZ = q["STARE"], q["COUGH"], q["BUZZ"]
g = curve([(0, 1.25), (q["DECL"], 1.25), (q["DECL"] + .25, .55), (S - .1, .5), (S + .35, .06), (BZ + 1.0, .06), (BZ + 1.8, .6), (q["K"], .6), (q["K"] + .3, .22), (q["M"] - .05, .22), (q["M"] + .2, 1.1), (q["N"], .9), (q["TITLE"], .9), (q["TITLE"] + .3, .25), (END, 0)])
amb = amb * g[:, None]
mus = np.zeros((n, 2))


def music(f, start, at, end, lev, fi=.05, fo=.3):
    a = norm(read(f, False))[int(start * SR):int((start + end - at) * SR)]
    a = a * db(lev) / np.sqrt((a ** 2).mean())
    put(mus, fade(a, fi, fo), at)


music(SFX + "m6.mp3", .0, .0, q["DECL"] + .02, -30, .02, .03)          # bouncy opening, dies on the beep
music(SFX + "m595.mp3", 0., q["NOTIF"] + .1, q["M"] + .05, -31, .6, .25)     # curious, a little magic
music(SFX + "m6.mp3", 12.0, q["M"], END, -28.5, .02, .9)
# the voice owns the middle: beds drop early, come back slowly, and give up the speech range while somebody talks
sp = np.abs(dry[:, 0])
w = int(.05 * SR)
on = (np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, "same")) > db(-38)).astype(float)
la, rel = int(.14 * SR), int(.38 * SR)                                   # look ahead, hold through short gaps
step = 480
o2 = on[:n - n % step].reshape(-1, step).max(1)
hold = np.array([o2[max(0, i - rel // step):i + la // step + 1].max() for i in range(len(o2))])
k = np.hanning(17)
duck = np.interp(np.arange(n), np.arange(len(hold)) * step, np.convolve(np.pad(hold, 8, "edge"), k / k.sum(), "valid"))[:, None]


def under(a, drop, scoop, wide=1.):
    mid, side = a.mean(1, keepdims=True), (a - a.mean(1, keepdims=True))
    a = mid * .82 + side * wide
    return a * (1 - duck) + eq(a, [(2200, 3.2, -scoop)]) * db(-drop) * duck


mus = under(mus, 8., 9., 1.35)
amb = under(amb, 9., 8., 1.3)

# ---- effects, each tied to something on screen
R = lambda i: norm(read(SFX + f"s{i}.mp3"))
pop, swh = R(2358), R(1490)
put(fx, pop, L["n1a"][0] + 1.35, -25)                                   # balance chip appears
put(fx, speed(pop, 1.3), q["B"] + .30, -27)
put(fx, tone(420, 250, .13, (1, .2)), q["C"] + 1.02, -24)               # gulp
put(fx, tone(250, 380, .09, (1, .2)), q["C"] + 1.14, -26)
put(fx, fade(lp(rng.normal(size=(int(.35 * SR), 2)), 2500) * .5, .12, .2), q["D"] - .55, -34)   # sleeve
put(fx, tone(180, 120, .05, (1, .4), dec=40), q["TAP"], -17)           # card on plastic
put(fx, tone(1320, 1320, .11, (1, .15), dec=8), q["TAP"] + .05, -24)
for k in range(3):
    put(fx, tone(700, 700, .05, (1, .1), dec=20), q["TAP"] + .32 + .2 * k, -33)
put(fx, fade(R(946)[:int(1.3 * SR)], .001, .3), q["DECL"], -15)
put(fx, tone(95, 45, .5, (1, .2), dec=7), q["DECL"], -15)
for t, p in ((q["F"] + .37, -.4), (q["F"] + 1.07, .4), (q["F"] + 1.87, 0), (S + .58, .4), (S + 1.18, 0)):   # eyes darting
    put(fx, tone(900, 1500, .06, (1, .1), dec=25), t, -29, p)
put(fx, lp(R(2228), 5000)[:int(1.0 * SR)], CO, -21, -.35)
for k, d in ((0, .28), (.40, .30)):                                      # phone buzzing in a pocket
    t = np.arange(int(d * SR)) / SR
    y = np.sign(np.sin(2 * np.pi * 152 * t)) * .5 + np.sin(2 * np.pi * 152 * t)
    y = lp(np.stack([y, y], 1), 700) * np.clip(np.minimum(t, d - t) / .02, 0, 1)[:, None]
    put(fx, y, BZ + k, -21, -.15)
put(fx, fade(lp(rng.normal(size=(int(.4 * SR), 2)), 2200) * .5, .15, .2), BZ + .85, -33)
put(fx, R(2354), q["NOTIF"] + .05, -19)
coin = R(2069)
put(fx, coin, q["NOTIF"] + .30, -23)
put(fx, tone(500, 1100, .09, (1, .1), dec=18), q["I"] + .74, -25, .3)     # she looks away
put(fx, tone(600, 900, .10, (1, .1), dec=18), q["J"] + .24, -28)
put(fx, R(2344), q["K"] + 2.05, -26)                                     # the rule lands
put(fx, tone(60, 48, 1.1, (1, .3), dec=3.2), q["K"] + 2.12, -20)
put(fx, pop, q["K"] + .28, -24)
put(fx, tone(900, 1500, .06, (1, .1), dec=25), L["n6a"][0] + .26, -29, .3)
put(fx, swh, q["M"] - .10, -25)
POPS = [round(L["n6b"][0] + .28 + .235 * i, 3) for i in range(9)]
for i, t in enumerate(POPS):
    put(fx, speed(coin, 2 ** (i / 12)), t, -24 + .3 * i, (-1) ** i * .25)
put(fx, R(1992), L["h1"][1] + .12, -20)
put(fx, swh, q["TITLE"] - .12, -21)
put(fx, tone(75, 38, 1.2, (1, .35, .1), dec=3), q["TITLE"], -13)
put(fx, R(866), q["TITLE"] + .1, -24)
fx = fx * (1 - duck) + eq(fx, [(2600, 2.6, -4.)]) * db(-2.) * duck
mix = voice + fx + amb + mus
np.save("/tmp/claude-0/s/176501027019/scratchpad/cafe/stems.npy", np.stack([voice, fx + amb + mus]).astype(np.float32))
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
pk = np.abs(mix).max()
mix = np.tanh(mix * 1.25) / 1.25
sf.write("/tmp/claude-0/s/176501027019/scratchpad/cafe/mix.wav", mix, SR)
json.dump(POPS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pops.json"), "w"))
r = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
print("peak", round(pk, 2), "voice", r(voice), "fx", r(fx), "music", r(mus), "silence", r(mix[int((S + .1) * SR):int((CO - .02) * SR)]))
