"""every shot as it will look, before joining. chk.py OUT K N FRAC [names]"""
import sys; A=sys.argv[:]; sys.argv=["x","x"]; from comp import *
import comp
out,K,N,fr=A[1],int(A[2]),int(A[3]),float(A[4]); only=A[5].split(",") if len(A)>5 else None; os.makedirs(out,exist_ok=True)
for i,(a,b,pl,nm) in enumerate(SL.SH):
    if i%N!=K or pl=="cafe" and nm=="cafe" or only and nm not in only: continue
    f=int(a+(b-a)*fr); p=src(f,nm); st=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(st); s=cairo.ImageSurface.create_from_png(p); c.set_source_surface(s); c.paint(); paint(c,None,f,a,b,pl,nm)
    m=cairo.ImageSurface(cairo.FORMAT_RGB24,480,270); k=cairo.Context(m); k.scale(.25,.25); k.set_source_surface(st); k.get_source().set_filter(cairo.FILTER_GOOD); k.paint(); lab(k,nm,20,60,60,WHITE,anchor="l"); m.write_to_png(f"{out}/{i:03d}.png")
