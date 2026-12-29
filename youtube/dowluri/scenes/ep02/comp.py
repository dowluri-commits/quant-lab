"""joins 3D frames and drawn shots into the picture. comp.py seg F0 F1 OUT | comp.py sheet OUT name[@frac] .."""
import sys, os, json, subprocess, bisect, time
from g2d import *
import shotlist as SL, importlib.util as _iu
_sp=_iu.spec_from_file_location("finish_cafe",HERE+"/../pilot3d/finish.py"); FO=_iu.module_from_spec(_sp); _a=sys.argv; sys.argv=[_a[0],"x","y"]; _sp.loader.exec_module(FO); sys.argv=_a   # the approved opening keeps its own look
FE,FC=S+"f_ep",S+"f_cafe"; CE=int(round(SL.TL["cafe_end"]*30))
VF=("scale=1920:1080:flags=lanczos,split[a][b];[b]scale=480:270,curves=all='0/0 0.62/0 0.95/0.75 1/1',gblur=sigma=9,scale=1920:1080,format=gbrp[g];[a]format=gbrp[a2];[a2][g]blend=all_mode=screen:all_opacity=0.22,vibrance=intensity=0.06,eq=contrast=1.04:brightness=-0.006:saturation=1.0,vignette=PI/7,format=bgra")
WIPE=[SL.w(k) for k in(71,152,190,273,385,518,591,714,826,892,949,1197,1225)]
def src(f,n,smooth_=False):
    d=FC if f<CE else FE; o=f if os.path.exists(f"{d}/f_{f:05d}.png") else f-f%2 if os.path.exists(f"{d}/f_{f-f%2:05d}.png") else f-1
    return f"{d}/f_{o:05d}.png"
def shots(): return [(0,CE,"cafe","cafe")]+SL.SH
def near(p,a,b,still):
    if os.path.exists(p): return p
    if not still: sys.exit("missing "+p)
    return still
def paint(c,buf,f,a,b,place,name):
    t=f/30
    if buf is not None: pass
    if place=="cafe" and name=="cafe": FO.dust(c,t); FO.magic(c,t); FO.thoughts(c,t,f); FO.counter(c,t); FO.captions(c,t); FO.title(c,t); return
    u,d=(f-a)/30,(b-a)/30
    import g2d as G_; G_.SP=True; G_.NOWT=t
    if place=="2d":
        import g2d as g_; g_.PLATE=(SL.PLATE[name],u+(sum(map(ord,name))%40)/10) if name in SL.PLATE else None; z=1+.045*max(0,1-u/.14)**2; c.save(); c.translate(W/2,H/2); c.scale(z,z); c.translate(-W/2,-H/2); D[name](c,t,u,d); c.restore(); g_.PLATE=None; F.dust(c,t)
    else:
        F.dust(c,t); p=(src(f,name))[:-4]+".json"; h=json.load(open(p)) if os.path.exists(p) else HEADS.get(name,{}); o=O.get(name); o and o(c,t,u,d,h)
    counter(c,t,name); captions(c,t)
HEADS={}
if __name__=="__main__":
    n=W*H*4
    if sys.argv[1]=="sheet":
        out=sys.argv[2]; os.makedirs(out,exist_ok=True)
        for q in sys.argv[3:]:
            nm,_,fr=q.partition("@"); a,b,pl,nm=next(x for x in SL.SH if x[3]==nm); f=int(a+(b-a)*float(fr or .7)); t0=time.time(); st=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(st)
            if pl!="2d":
                p=S+f"st/{pl}_{nm}_{int(float(fr or .7)*100+.5):02d}.png"; p=p if os.path.exists(p) else S+f"st/{pl}_{nm}.png"; i=im(p); c.save(); c.scale(W/i.get_width(),W/i.get_width()); c.set_source_surface(i); c.paint(); c.restore(); j=json.load(open(p[:-3]+"json")); HEADS[nm]=j
            paint(c,None,f,a,b,pl,nm); sm=cairo.ImageSurface(cairo.FORMAT_RGB24,640,360); k=cairo.Context(sm); k.scale(1/3,1/3); k.set_source_surface(st); k.get_source().set_filter(cairo.FILTER_GOOD); k.paint(); sm.write_to_png(f"{out}/{nm}{fr}.png")
        sys.exit()
    f0,f1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    wr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","fast","-crf","17","-threads","2","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out+".tmp.mp4"],stdin=subprocess.PIPE)
    for a,b,pl,nm in shots():
        x,y=max(a,f0),min(b,f1)
        if x>=y: continue
        rd=None
        if pl!="2d":
            lst=out+".txt"; fs=[src(f,nm) for f in range(x,y)]; miss=[p for p in fs if not os.path.exists(p)]
            if miss:
                alt=[p for p in fs if os.path.exists(p)]
                if nm=="cafe" or not alt: sys.exit(f"missing {len(miss)} in {nm}: {miss[0]}") if not (nm=="cafe" and alt) else None
                fs=[p if os.path.exists(p) else min(alt,key=lambda q:abs(int(q[-9:-4])-int(p[-9:-4]))) for p in fs]; print("held",nm,len(miss),flush=True)
            open(lst,"w").write("".join(f"file '{p}'\nduration {1/30:.6f}\n" for p in fs)); rd=subprocess.Popen(["ffmpeg","-v","error","-r","30","-f","concat","-safe","0","-i",lst,"-filter_complex",VF.replace("scale=1920:1080:flags=lanczos,split","setpts=N/30/TB,scale=1920:1080:flags=lanczos,split"),"-fps_mode","passthrough","-f","rawvideo","-"],stdout=subprocess.PIPE)
        last=None
        for f in range(x,y):
            if rd:
                buf=rd.stdout.read(n)
                if len(buf)<n: print("short",nm,f,flush=True); buf=last
                last=buf; arr=bytearray(buf)
            else: arr=bytearray(n)
            s=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,W,H,W*4); c=cairo.Context(s); pz=(f-a)/30/.20
            if rd and nm!="cafe" and pz<1: z=1+.055*(1-pz)**2; q0=cairo.ImageSurface.create_for_data(bytearray(buf),cairo.FORMAT_RGB24,W,H,W*4); c.save(); c.translate(W/2,H*.45); c.scale(z,z); c.translate(-W/2,-H*.45); c.set_source_surface(q0); c.paint(); c.restore()
            paint(c,arr,f,a,b,pl,nm); s.flush(); wr.stdin.write(arr); del c; s.finish()
        if rd: rd.stdout.close(); rd.wait()
        print("ok",nm,flush=True)
    wr.stdin.close(); wr.wait(); os.replace(out+".tmp.mp4",out)
