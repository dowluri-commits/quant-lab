"""word timings: each line is transcribed on its own, then snapped to the known script"""
import json, os, numpy as np
import timing as TI
from faster_whisper import WhisperModel
TXT = dict(n1a="You have exactly four dollars in your bank account.", n1b="This coffee costs six.", n1c="You are about to try anyway.", b1="Do you have another card?", n2="You do not have another card.",
           n3="But then, your phone buzzes.", n4a="One dollar.", n4b="From the barista.", n4c="For thinking about you.", n5="Starting today, every time someone thinks about you, you get one dollar.",
           n6a="And right now?", n6b="This entire line is thinking about you.", h1="Make it a large.")
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2)
out = {}
for k, txt in TXT.items():
    a, sr = TI.load(k)
    a = np.interp(np.arange(0, len(a) - 1, sr / 16000), np.arange(len(a)), a).astype(np.float32)
    a = np.concatenate([np.zeros(3200, np.float32), a, np.zeros(6400, np.float32)])
    segs, _ = m.transcribe(a, word_timestamps=True, language="en", beam_size=1, initial_prompt=txt)
    w = [(x.word.strip(), x.start - .2, x.end - .2) for s in segs for x in s.words]
    ref = txt.split()
    t0, d = TI.L[k][0], TI.D[k]
    if len(w) != len(ref):
        print("fallback", k, [x[0] for x in w])
        n = np.cumsum([0] + [len(x) + 1.5 for x in ref]); n = n / n[-1] * (d - .06)
        w = [(r, n[i], n[i + 1]) for i, r in enumerate(ref)]
    out[k] = [(r, round(t0 + max(0, x[1]), 3), round(t0 + max(x[2], x[1] + .08), 3)) for r, x in zip(ref, w)]
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.json"), "w"))
print(out["n5"])
