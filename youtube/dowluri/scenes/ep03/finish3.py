"""finish3.py IN OUT : colour mood per shot, whip blurs, snap zooms, flashes, shakes and the tape rewind. IN is never changed."""
import sys, os, numpy as np, cv2
from multiprocessing import Pool
D, O = sys.argv[1:3]; FPS = 30; cv2.setNumThreads(1)
import re; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample3.py")).read(); TL = eval(re.search(r"TL = (\[.*?\])\n", src, re.S).group(1)); fr = lambda x: int(np.ceil(x * FPS - .5 - 1e-6)); SH, a = {}, 0.
for n, b in TL: SH[n] = (fr(a), fr(b)); a = b
NF = round(a * FPS); A, B = SH["rew"]; NAT = list(SH)[:list(SH).index("rew")]
CUT = {SH[n][0]: k for n, k in dict(city="zoom", tilt="punch", chess="whip", move="punch", pull="whip", nope="punch", crane="whip", bye="punch", chief="whip", part="zoom", feet="punch", you="slam", ban="whip", rep="whip", knuck="punch", look="whip", say="punch", gig="punch", sno="punch", allb="slam", up="slam", finger="zoom", phone="whip", mom="punch", lib="punch", jar1="zoom", jar2="whip", enter="whip", shoe="punch", row="slam").items()}
# hue turns for the blue night only: skin, yellow and red stay true
MOOD = dict(smash=26, pull=-16, nope=-16, crane=-8, bye=24, you=38, knuck=30, say=18, gig=30, sno=38, allb=24, phone=-14, mom=-14, lib=-14)
def load(f): return cv2.imread(f"{D}/f_{f:05d}.jpg")
def shot(f): return next((n for n, (x, y) in SH.items() if x <= f < y), "crack")
def mood(im, d):
    if not d: return im
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV_FULL).astype(np.float32); H = h[..., 0] * 360 / 255; w = np.clip((H - 212) / 12, 0, 1) * np.clip((286 - H) / 16, 0, 1) * np.clip(h[..., 1] / 70, 0, 1)
    w = cv2.GaussianBlur(w, (0, 0), 1.2); hb = H + d * w; h[..., 0] = (hb % 360) * 255 / 360; return cv2.cvtColor(np.clip(h, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR_FULL)
def zoomed(im, s, dx=0., dy=0.):
    H, W = im.shape[:2]; return cv2.warpAffine(im, np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H / 2 * (1 - s) + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def radial(im, k, n=9): return np.mean([zoomed(im, 1 + k * i / n).astype(np.float32) for i in range(n)], 0)
def smear(im, k): k = int(k) | 1; return cv2.blur(im, (k, 1))
def rewind(f):
    N = B - A; k = f - A; s = np.linspace(A - 3, 6, N).astype(int); g = lambda q: mood(load(q), MOOD.get(shot(q), 0)).astype(np.float32); im = .68 * g(s[k]) + .32 * g(max(0, s[k] - 9)); H, W, _ = im.shape; u = k / (N - 1); amp = np.sin(np.pi * min(1, max(0, .15 + .7 * u))); y = np.arange(H); r = np.random.default_rng(k); sh = (7 * np.sin(y / 46 + k * 1.9) + 4 * np.sin(y / 11. + k * 3.1)) * amp; C = ((k * 173) % H, (k * 173 + 560) % H)
    for c0 in C: sh += 120 * amp * np.exp(-((y - c0) / 26.) ** 2) * np.sin(y / 5. + k)
    o = np.empty_like(im)
    for c, d in ((2, 9), (1, 0), (0, -9)): ix = (np.arange(W)[None] + (sh[:, None] + d * amp).astype(int)) % W; o[..., c] = np.take_along_axis(im[..., c], ix, 1)
    for c0 in C: m = np.exp(-((y - c0) / 15.) ** 2)[:, None, None]; n = np.repeat(r.uniform(0, 1, (H, W // 12 + 1)), 12, 1)[:, :W, None]; o = o * (1 - .6 * m * (n > .62)) + 235 * .6 * m * (n > .62)
    return o
def glow(im, x, y, r, col, k): H, W = im.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); m = np.exp(-(((X - x * W) / (r * W)) ** 2 + ((Y - y * H) / (r * W)) ** 2))[..., None] * k; c = np.float32(col[::-1]); return 255 - (255 - im) * (1 - m * c / 255)
def one(f):
    n = shot(f); t = (f - SH[n][0]) / FPS
    if n == "rew": o = rewind(f)
    else:
        o = mood(load(f), MOOD.get(n, 0)).astype(np.float32); d = f - SH[n][0]; e = SH[n][1] - 1 - f; k = CUT.get(SH[n][0]); nx = CUT.get(SH[n][1]); W = o.shape[1]; q = W / 1920
        if k in ("punch", "slam") and d < 7: u = (1 - d / 7) ** 2.2; z = .11 if k == "punch" else .17; o = zoomed(o, 1 + z * u); o = radial(o, .05 * u) if d < 3 else o
        if k == "zoom" and d < 7: u = (1 - d / 7) ** 2.2; o = radial(zoomed(o, 1 + .20 * u), .10 * u)
        if k == "whip" and d < 5: u = (1 - d / 5) ** 2; o = smear(zoomed(o, 1 + .02, 190 * q * u), 230 * q * u + 1)
        if nx == "whip" and e < 3: u = ((3 - e) / 3) ** 2; o = smear(zoomed(o, 1.02, -150 * q * u), 190 * q * u + 1)
        if nx == "zoom" and e < 3: u = ((3 - e) / 3) ** 2; o = radial(zoomed(o, 1 + .12 * u), .08 * u)
        if k == "slam" and d < 9: a_ = 13 * q * np.exp(-d / 3); o = zoomed(o, 1.02, a_ * np.sin(d * 2.4), a_ * np.cos(d * 3.1))
        if n == "smash" and .25 < t < .75: o = glow(o, .5, .55, .5, (255, 190, 110), .85 * np.exp(-((t - .30) / .07) ** 2) + .30 * np.exp(-(t - .30) / .12) * (t > .30))
        if n == "bye" and t > .88: u = np.exp(-(t - .92) / .12) if t > .92 else (t - .88) / .04; o = glow(zoomed(o, 1.03, 16 * q * u * np.sin(f * 2.3), 14 * q * u * np.cos(f * 2.9)), 1.0, 1.0, .85, (255, 120, 40), .85 * u)
    cv2.imwrite(f"{O}/f_{f:05d}.jpg", np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True); L = [f for f in range(NF) if os.path.exists(f"{D}/f_{f:05d}.jpg") or f in range(A, B)]
    if len(sys.argv) > 3: L = [int(x) for x in sys.argv[3].split(",")]
    with Pool(3) as p: p.map(one, L, chunksize=8)
    print(len(L), "frames")
