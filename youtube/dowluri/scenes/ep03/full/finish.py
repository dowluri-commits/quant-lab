"""finish.py FRAMES OUT.mp4 FROM TO [still f,f,..] : colour mood per scene, whip blurs, snap zooms, shakes, the grade, straight into a video part. FRAMES is never changed."""
import sys, os, json, subprocess, numpy as np, cv2
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; FPS = 30; cv2.setNumThreads(1); SH = json.load(open(H + "/shots.json")); NF = round(SH[-1]["t1"] * FPS); last = -9
for s in SH:
    s["a_"], s["b_"] = round(s["t0"] * FPS), round(s["t1"] * FPS); k = s["cut"] or "none"
    if k in ("whip", "zoom") and s["t0"] - last < 1.25: k = "punch"            # fast moves get room between them
    if k in ("whip", "zoom"): last = s["t0"]
    s["k"] = k
IX = np.zeros(NF, int)
for i, s in enumerate(SH): IX[s["a_"]:s["b_"]] = i
G1 = dict(r_inch=-14, r_turn=-14, r_hero=-14, r_dk=-14, r_maya=-14, r_noth=-20, r_need=-20, r_here=-20, r_cry=-20, r_nobl=-20, r_see=14, r_traf=14, r_ctr=20, r_open=20, r_part=24, r_smk=24, r_out=24, r_ban=30, r_slip=-16, r_groan=-20, r_lb=-16, r_eb=-16, r_pls=-16, r_do=-16, x_bl=20, x_ml=24, x_cl=24, x_all=28, x_fire=40, x_road=34, x_over=26, x_jump=20, x_stops=14, x_ph=-12, x_its=-12, x_lib=-12, x_lkb=-12, x_lkc=-12, x_big=-12, x_h1=12, x_h2=12, x_still=14, x_nat=16, x_with=20, x_loud=22, x_out=10, o_ban=30)
load = lambda f: cv2.imread(f"{D}/f_{f:05d}.jpg")
def mood(im, d):
    if not d: return im
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV_FULL).astype(np.float32); U = h[..., 0] * 360 / 255; w = np.clip((U - 212) / 12, 0, 1) * np.clip((286 - U) / 16, 0, 1) * np.clip(h[..., 1] / 70, 0, 1); w = cv2.GaussianBlur(w, (0, 0), 1.2); h[..., 0] = ((U + d * w) % 360) * 255 / 360; return cv2.cvtColor(np.clip(h, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR_FULL)
def zoomed(im, s, dx=0., dy=0.): H_, W = im.shape[:2]; return cv2.warpAffine(im, np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H_ / 2 * (1 - s) + dy]]), (W, H_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def radial(im, k, n=9): return np.mean([zoomed(im, 1 + k * i / n).astype(np.float32) for i in range(n)], 0)
def smear(im, k): k = int(k) | 1; return cv2.blur(im, (k, 1))
def one(f):
    i = IX[f]; s = SH[i]; im = load(f)
    if im is None: raise SystemExit(f"frame {f} is missing")
    o = mood(im, G1.get(s["n"], 0) if s["pl"] == "night" else 0).astype(np.float32); d = f - s["a_"]; e = s["b_"] - 1 - f; k = s["k"]; nx = SH[i + 1]["k"] if i + 1 < len(SH) else "none"; q = o.shape[1] / 1920; sg = 1 if i % 2 else -1
    if k in ("punch", "slam") and d < 7: u = (1 - d / 7) ** 2.2; o = zoomed(o, 1 + (.055 if k == "punch" else .13) * u); o = radial(o, .04 * u) if d < 3 and k == "slam" else o
    if k == "zoom" and d < 7: u = (1 - d / 7) ** 2.2; o = radial(zoomed(o, 1 + .18 * u), .09 * u)
    if k == "whip" and d < 5: u = (1 - d / 5) ** 2; o = smear(zoomed(o, 1.02, sg * 170 * q * u), 210 * q * u + 1)
    if nx == "whip" and e < 3 and s["b_"] - s["a_"] > 12: u = ((3 - e) / 3) ** 2; o = smear(zoomed(o, 1 + .02 * u, sg * 140 * q * u), 170 * q * u + 1)
    if nx == "zoom" and e < 3 and s["b_"] - s["a_"] > 12: u = ((3 - e) / 3) ** 2; o = radial(zoomed(o, 1 + .11 * u), .07 * u)
    if k == "slam" and d < 9: a_ = 11 * q * np.exp(-d / 3); o = zoomed(o, 1.018, a_ * np.sin(d * 2.4), a_ * np.cos(d * 3.1))
    if k == "flash" and d < 6: o = o + (255 - o) * .75 * np.exp(-d / 1.8)
    if f < 4: o = o * (f + 1) / 5
    if f > NF - 9: o = o * max(0, (NF - 1 - f) / 8)
    return np.clip(o, 0, 255).astype(np.uint8).tobytes() if len(sys.argv) < 6 else cv2.imwrite(f"{sys.argv[2]}/g_{f:05d}.jpg", np.clip(o, 0, 255).astype(np.uint8))
if __name__ == "__main__":
    if len(sys.argv) > 5: os.makedirs(sys.argv[2], exist_ok=True); [one(int(x)) for x in sys.argv[5].split(",")]; sys.exit()
    a, b = int(sys.argv[3]), min(NF, int(sys.argv[4])); miss = [f for f in range(a, b) if not os.path.exists(f"{D}/f_{f:05d}.jpg")]
    if miss: sys.exit(f"missing {len(miss)}: {miss[:20]}")
    gr = open(H + "/../grade.txt").read().strip(); tmp = sys.argv[2] + ".part.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", "-filter_complex", f"[0:v]{gr}[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-x264-params", "keyint=60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], stdin=subprocess.PIPE)
    with Pool(4) as P:
        for x in P.imap(one, range(a, b), chunksize=4): p.stdin.write(x)
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, sys.argv[2]); print("part", a, b, "ok")
