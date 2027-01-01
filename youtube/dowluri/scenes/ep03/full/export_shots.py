"""export_shots.py OUT.json : the shot table of the film for the finish and sound scripts"""
import sys, json
out = sys.argv[1]; sys.argv = ["fri.py", "none"]
import fri; from core import *
L = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if isinstance(v, (str, int, float, bool, type(None)))} for s in timeline()]
json.dump(L, open(out, "w"), indent=0); print(L[0], L[70], len(L))
