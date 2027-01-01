"""finish2.py FRAMES_DIR : paints the tape-rewind frames (26.90-27.65 s) from the finished night frames, run backwards"""
import sys, numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1]; A, B = 807, 830; rng = np.random.default_rng(7); N = B - A; src = np.linspace(804, 6, N) ; src = [int(x) for x in src]
for k, f in enumerate(range(A, B)):
    im = np.asarray(Image.open(f"{D}/f_{src[k]:05d}.jpg").convert("RGB")).astype(np.float32); im2 = np.asarray(Image.open(f"{D}/f_{max(0, src[k] - 9):05d}.jpg").convert("RGB")).astype(np.float32); im = .68 * im + .32 * im2; H, W, _ = im.shape; u = k / (N - 1); amp = np.sin(np.pi * min(1, max(0, .15 + u))) * .6 + .4
    y = np.arange(H); sh = (7 * np.sin(y / 46 + k * 1.9) + 4 * np.sin(y / 11. + k * 3.1)) * amp
    for c0 in ((k * 173) % H, (k * 173 + 560) % H): sh += 120 * amp * np.exp(-((y - c0) / 26.) ** 2) * np.sin(y / 5. + k)
    o = np.empty_like(im)
    for c, d in ((0, 9), (1, 0), (2, -9)): ix = (np.arange(W)[None] + (sh[:, None] + d * amp).astype(int)) % W; o[..., c] = np.take_along_axis(im[..., c], ix, 1)
    o *= (.93 + .07 * np.sin(y * np.pi / 2.))[:, None, None]
    for c0 in ((k * 173) % H, (k * 173 + 560) % H): m = np.exp(-((y - c0) / 15.) ** 2)[:, None, None]; n = np.repeat(rng.uniform(0, 1, (H, W // 12 + 1)), 12, 1)[:, :W, None]; o = o * (1 - .6 * m * (n > .62)) + 235 * .6 * m * (n > .62)
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(f"{D}/f_{f:05d}.jpg", quality=96)
