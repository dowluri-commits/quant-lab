import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor as P
O="/tmp/claude-0/s/176501027019/scratchpad/sm/"
def go(f):
    a=np.asarray(Image.open(f"{O}enter_orig/f_{f:05d}.jpg").convert("RGB")).astype(np.float32); R,G,B=a[...,0],a[...,1],a[...,2]
    # clean sky: strongly blue, used per row from the left part of the opening
    H,W=R.shape; x0,x1,y0,y1=430,1000,330,640
    sky=(B>215)&(B-R>70); out=a.copy(); n=0
    hit=np.zeros((H,W),bool)
    cl=(B>=R-4)&(B>185)&(G>170)&(B-R<=250); cl[:y0]=0; cl[y1:]=0; cl[:,:x0]=0; cl[:,x1:]=0
    sk=nd.binary_opening(sky,iterations=2); lab,k=nd.label(cl)
    main=np.bincount(lab[(sk&cl)]) if k else np.array([0]); main[0]=0; L=main.argmax(); reg=lab==L
    for y in range(y0,y1):
        xs=np.nonzero(reg[y])[0]
        if len(xs)<20: continue
        c=np.median(a[y,xs[6]:xs[6]+14],axis=0); d=np.abs(a[y,xs]-c).max(1); m=xs[(d>3)&(a[y,xs,1]>c[1]+2)]; m=m[m>xs[6]+14]
        out[y,m]=c; n+=len(m); hit[y,m]=1
    near=nd.binary_dilation(hit,iterations=22)&~hit&(B>165)&(R>150)&(G>165); near[:,x1:]=0
    for y in np.nonzero(near.any(1))[0]:
        m=np.nonzero(near[y])[0]; l=m.min()
        while l>x0 and a[y,l].min()>150 or hit[y,max(l-1,0)]: l-=1
        c=np.median(a[y,l-40:l-22],axis=0); m=m[a[y,m,1]>c[1]+6]; out[y,m]=c
    rim=nd.binary_dilation(hit,iterations=9)&~hit&cl
    for y in np.nonzero(rim.any(1))[0]:
        xs=np.nonzero(reg[y])[0]
        if len(xs)<20: continue
        c=np.median(a[y,xs[6]:xs[6]+14],axis=0); m=np.nonzero(rim[y])[0]; m=m[(out[y,m,1]>=c[1]-.6)&(m>xs[6]+14)]; out[y,m]=c
    Image.fromarray(out.clip(0,255).astype(np.uint8)).save(f"{O}fin/f_{f:05d}.jpg",quality=97,subsampling=0); return f,n
if __name__=="__main__":
    with P(4) as p: r=list(p.map(go,range(257,308)))
    print(r[::6])
    W=Image.new("RGB",(1800,1440))
    for k,f in enumerate((260,275,288,294,299,303,305,307)):
        for j,d in enumerate(("enter_orig","fin")): W.paste(Image.open(f"{O}{d}/f_{f:05d}.jpg").crop((560,380,840,604)).resize((450,360),3),((k%2)*900+j*450,k//2*360))
    W.save(O+"t4.jpg",quality=90)
