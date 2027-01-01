"""Smooth acting. Every shot is first played once without drawing to record each character's pose per frame; the record is
then eased (no jumps, eyes lead the head, body settles after a move), walking gets real steps, and the render plays it back."""
import math, os, sys, inspect, numpy as np
from mathutils import Matrix, Vector
import bpy, toon3d as T
FPS=30.; MODE="off"; I=0; RAW=0; REC={}; TAB={}; NOW_=[None]; LOG=[]
_pose,_face=T.Char.pose,T.Char.face
_def={k:v.default for k,v in inspect.signature(_pose).parameters.items() if k!="self"}; _names=list(_def)
class raw:
    """inside this block poses are applied exactly as given (used for measuring)"""
    def __enter__(s): global RAW; RAW+=1
    def __exit__(s,*a): global RAW; RAW-=1
LEGMODE=lambda n:"stand"
def pose(self,*a,**k):
    d={**_def,**dict(zip(_names,a)),**k}
    if RAW or MODE=="off": legs(self,None); return _pose(self,**d)
    if MODE=="rec": d["_leg"]=LEGMODE(self.name); d["_flip"]=self.root.parent is not None; REC.setdefault(self.name,{}).setdefault("p",{})[I]=d; return
    q=TAB.get(self.name,{}).get("p",{}).get(I)
    if q is None: legs(self,None); return _pose(self,**d)
    _pose(self,**{x:y for x,y in q.items() if x[0]!="_"}); legs(self,q.get("_walk"))
def face(self,**f):
    F={**T.FACE0,**f}
    if RAW or MODE=="off": return _face(self,**f)
    if MODE=="rec": REC.setdefault(self.name,{}).setdefault("f",{})[I]=F; return
    q=TAB.get(self.name,{}).get("f",{}).get(I); return _face(self,**(q or F))
def legs(c,w):
    """w = (phase, swing angle, direction x, direction y) or None"""
    if LEGMODE(c.name)!="stand" or c.name in("lap","read") and len(c.legs)<6: return
    if w is None:
        if getattr(c,"_wk",False):
            for o in c.legs: o.matrix_local=Matrix()
            c._wk=False
        return
    c._wk=True; ph,am,dx,dy=w; ax=Vector((-dy,dx,0)).normalized() if abs(dx)+abs(dy)>1e-4 else Vector((1,0,0))
    for i,s in enumerate((-1,1)):
        p=ph+(math.pi if s>0 else 0); th=am*math.sin(p); up=.10*am*max(0.,math.cos(p))
        M=Matrix.Translation((s*.09,0,.62+up))@Matrix.Rotation(th,4,ax)@Matrix.Translation((-s*.09,0,-.62))
        c.legs[i*3].matrix_local=M; foot=M@Matrix.Translation((s*.1,0,.10))@Matrix.Rotation(-th*.55-.35*am*max(0.,-math.sin(p-.7)),4,ax)@Matrix.Translation((-s*.1,0,-.10)); c.legs[i*3+1].matrix_local=foot; c.legs[i*3+2].matrix_local=foot
def gauss(x,sig):
    """soft low-pass that keeps steady movement steady right up to the cut"""
    x=np.asarray(x,float); one=x.ndim==1; x=x[:,None] if one else x; n=len(x); s=sig*FPS
    if n<3 or s<.2: return x[:,0] if one else x
    r=min(int(3*s+1),n-1); a=2*x[0]-x[1:r+1][::-1]; b=2*x[-1]-x[-r-1:-1][::-1]; y=np.concatenate([a,x,b]); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    o=np.stack([np.convolve(y[:,j],k,"valid") for j in range(x.shape[1])],1); return o[:,0] if one else o
def ease(x,thr,sig,base=.022):
    """leave fluid motion alone, ease only around sudden steps"""
    x=np.asarray(x,float); X=x[:,None] if x.ndim==1 else x; d=np.r_[0,np.linalg.norm(np.diff(X,axis=0),axis=1)]; j=np.where(d>thr)[0]; lo=gauss(X,base)
    if len(j):
        t=np.arange(len(X)); w=np.zeros(len(X))
        for i in j: w=np.maximum(w,np.clip(1.6-np.abs(t-i+.5)/(sig*FPS*2.0),0,1))
        w=w*w*(3-2*w); lo=lo+(gauss(X,sig)-lo)*w[:,None]
    return (lo[:,0] if x.ndim==1 else lo),j
def closing(x,r=5):
    n=len(x); mx=np.array([x[max(0,i-r):i+r+1].max() for i in range(n)]); return np.array([mx[max(0,i-r):i+r+1].min() for i in range(n)])
def wobble(t,t0,a):
    u=t-t0; return a*(-.55*np.exp(-.5*((u+.13)/.055)**2)+np.where(u>0,np.exp(-u*7.5)*np.sin(u*15.),0))
def runs(fr,cuts):
    out=[]; cur=[]
    for f in sorted(fr):
        if cur and (f!=cur[-1]+1 or f in cuts): out.append(cur); cur=[]
        cur.append(f)
    return out+([cur] if cur else [])
def noise(t,sd,hz):
    """smooth random drift, about -1..1"""
    x=t*hz+sd*7.31; k=np.floor(x); u=x-k; r=lambda i:np.modf(np.sin(i*127.1+sd*311.7)*43758.5453)[0]; a,b=r(k),r(k+1); u=u*u*u*(u*(6*u-15)+10); return a+(b-a)*u
def glances(t,sd):
    """small quick eye moves with rests between them, and the time of each"""
    x=np.zeros((len(t),2)); T0=t[0]; rs=np.random.RandomState(int(sd*1000)%99991); at=T0+rs.uniform(.3,1.1); cur=np.zeros(2)
    while at<t[-1]:
        new=np.array([rs.uniform(-.20,.20),rs.uniform(-.10,.10)])*(rs.rand()>.3); u=np.clip((t-at)/.13,0,1); x+=(new-cur)*(u*u*(3-2*u))[:,None]; cur=new; at+=rs.uniform(.7,2.0)
    return x
def smooth_pose(P,fr,name,only_head=False):
    n=len(fr); t=np.arange(n)/FPS; q=[dict(P[f]) for f in fr]; col=lambda k:np.array([np.atleast_1d(np.array(d[k],float)) for d in q])
    def put(k,v,scalar=False):
        for d,x in zip(q,v): d[k]=float(np.atleast_1d(x)[0]) if scalar else tuple(float(y) for y in np.atleast_1d(x))
    head,jh=ease(col("head"),1.2,.085 if only_head else .105,.03); ev=set(jh.tolist())
    if only_head: put("head",head); return q
    pos,_=ease(col("pos"),.09,.10,.05); yaw=np.rad2deg(np.unwrap(np.deg2rad(col("yaw")[:,0]))); yaw,jy=ease(yaw,3.,.11,.04); z,_=ease(col("z")[:,0],.09,.055,.03); lean,_=ease(col("lean"),1.6,.09,.035); hoff,_=ease(col("hoff"),.01,.04); tw,_=ease(col("twist")[:,0],2.,.09)
    armj=[]
    for s,k in(("R","r"),("L","l")):
        x=col(s); sm,j=ease(x,.055,.095); armj+=[(i,float(np.linalg.norm(x[i]-x[i-1]))) for i in j]
        dv=[d["dir"+k] for d in q]; sd=1 if s=="R" else -1; rest=np.array([sd*.06,-.14,-1.,-sd,.25,0.]); has=np.array([v is not None for v in dv]); y=np.array([np.concatenate([np.array(v[0],float)/max(1e-6,np.linalg.norm(v[0])),np.array(v[1],float)/max(1e-6,np.linalg.norm(v[1]))]) if v is not None else rest for v in dv]); ys,jd=ease(y,.30,.085)
        near=np.zeros(n,bool)
        for i in jd: near[max(0,i-9):i+9]=True
        for i,d in enumerate(q):
            d[s]=tuple(sm[i]); a,b=ys[i][:3],ys[i][3:]
            if np.linalg.norm(a)<.15: a=np.array([sd*.5,-.8,.2])
            if np.linalg.norm(b-a*(a@b)/(a@a))<.12: b=y[i][3:] if np.linalg.norm(y[i][3:]-a*(a@y[i][3:])/(a@a))>.12 else np.array([0,.9,.45])
            d["dir"+k]=(tuple(a),tuple(b)) if(has[i] or near[i]) else None
    # the body settles after a big gesture: small dip before it, small bounce after
    dip=np.zeros(n); last=-99
    for i,m in sorted(armj):
        if m>.16 and i-last>8: dip+=wobble(t,i/FPS,min(1.,m*1.6)); last=i
    head=head+np.stack([0*dip,-2.6*dip,.0*dip],1); put("breath",col("breath")[:,0]+2.2*dip,True); lean=lean+np.stack([-1.3*dip,0*dip],1)
    # the head trails the body a little on turns
    vy=np.gradient(yaw)*FPS if n>2 else np.zeros(n); vy=gauss(np.clip(vy,-260,260),.06); head=head+np.stack([-.045*vy,0*vy,.018*vy],1)
    # walking: real steps, matched to the ground speed so feet do not slide
    if n>4 and not q[0]["_flip"]:
        g=gauss(pos,.12); v=np.gradient(g,axis=0)*FPS; sp=np.linalg.norm(v,axis=1); sp=gauss(sp,.10); stand=np.array([d["_leg"]=="stand" for d in q]); on=np.clip((sp-.14)/.22,0,1)*stand*(np.abs(z)<.35)
        if on.max()>0:
            am=(.13+.30*np.clip(sp/1.5,0,1))*on; step=2*.6*np.sin(np.maximum(.13+.30*np.clip(sp/1.5,0,1),.05)); ph=np.cumsum(np.minimum(math.pi*sp/step,13.)/FPS)+(sum(map(ord,name))%7)
            zb=gauss(z,.22); z=z*(1-on)+on*(zb-.6*(1-np.cos(am*np.sin(ph)))+.012*on)
            for i,d in enumerate(q):
                if on[i]>0:
                    a=-math.radians(yaw[i]); vx,vy_=v[i]; bx,by=vx*math.cos(a)-vy_*math.sin(a),vx*math.sin(a)+vy_*math.cos(a); m=math.hypot(bx,by) or 1; bx,by=bx/m,by/m
                    d["_walk"]=(float(ph[i]),float(am[i]*(1-.45*abs(bx))),bx,by)
                    for s,sg,k in(("R",1,"r"),("L",-1,"l")):
                        w=d[s]; r=1-min(1.,math.dist(w,(sg*.27,-.05,.63))/.12)
                        if r>0: u=math.sin(ph[i])*sg*(1 if by<=0 else -1); d[s]=(w[0]-sg*.01*r,w[1]+.62*am[i]*u*r,w[2]+.05*abs(u)*am[i]*r*2)
            lean=lean*(1-.6*on[:,None])+np.stack([-2.2*on,2.6*on*np.sin(ph)],1); head=head+np.stack([0*ph,1.2*on*np.cos(2*ph),-1.6*on*np.sin(ph)],1)
    # nobody stands like a cardboard cut-out: breathing, weight shifting from foot to foot, loose arms, a living head
    tt=np.array(fr)/FPS; sd=(sum(map(ord,name))%89)*.173; k=.45 if q[0]["_flip"] else 1.; sway=noise(tt,sd,.42)*k; nod=noise(tt,sd+2,.62)*k
    lean=lean+np.stack([.9*noise(tt,sd+1,.40)*k,2.0*sway],1); yaw=yaw+3.2*noise(tt,sd+3,.33)*k; head=head+np.stack([3.4*noise(tt,sd+4,.55),2.6*nod,-2.2*sway+2.2*noise(tt,sd+5,.47)],1)
    if not q[0]["_flip"]: pos=pos+np.stack([.010*sway,0*sway],1)
    for d,b in zip(q,1.7*np.sin(tt*2.1+sd)*k): d["breath"]=float(np.atleast_1d(d["breath"])[0]+b)
    for s,sg in(("R",1),("L",-1)):
        n1,n2,n3=noise(tt,sd+8+sg,.50),noise(tt,sd+11+sg,.44),noise(tt,sd+14+sg,.58)
        for i,d in enumerate(q): w=d[s]; g_=(.013 if d["h"+s.lower()] not in("phone","hold","flat") else .005)*k; d[s]=(w[0]+g_*n1[i],w[1]+g_*n2[i],w[2]+g_*.8*n3[i])
    put("pos",pos); put("yaw",yaw,True); put("z",z,True); put("lean",lean); put("hoff",hoff); put("twist",tw,True); put("head",head); return q
hash_=lambda fr,name:sum(map(ord,name))*7+fr[0]
def smooth_face(F,fr,name,soft=1.):
    n=len(fr); q=[dict(F[f]) for f in fr]; t=np.arange(n); keys=[k for k,v in q[0].items() if not isinstance(v,(str,bool)) and v is not None]
    for k in keys:
        if any(isinstance(d.get(k),str) or d.get(k) is None for d in q): continue
        x=np.array([np.atleast_1d(np.array(d[k],float)) for d in q]); sc=isinstance(q[0][k],(int,float))
        if k=="open":
            o=np.zeros_like(x)
            for j in range(x.shape[1]): e=closing(x[:,j]); b=np.where(e>1e-3,x[:,j]/np.maximum(e,1e-3),1.); o[:,j]=gauss(e,.055*soft)*gauss(np.clip(b,0,1),.014)
            y=o
        elif k=="look":
            p=np.clip(t+1.5,0,n-1); lead=np.stack([np.interp(p,t,x[:,j]) for j in range(x.shape[1])],1); y,_=ease(lead,.07,.070,.028); y=np.clip(y+glances(np.array(fr)/FPS,(hash_(fr,name)%89)*.173+.5)*soft,-1,1)
        elif k=="mo": y=gauss(x,.026)
        else: y,_=ease(x,.05,.065*soft,.03)
        for d,v in zip(q,y): d[k]=float(v[0]) if sc else tuple(float(a) for a in v)
    return q
def bake(i0,i1,play,only_head=False,cam=None):
    """play(i) runs the shot's code for frame i"""
    global MODE,I,REC,TAB
    REC={}; TAB={}; MODE="rec"; cams=[]
    try:
        for I in range(i0,i1): play(I); c=bpy.context.scene.camera; cams.append((tuple(c.location),tuple(c.rotation_euler),c.data.lens))
    finally: MODE="off"
    cuts={i0+k for k in range(1,len(cams)) if math.dist(cams[k][0],cams[k-1][0])>.30 or abs(cams[k][2]-cams[k-1][2])>4}
    for n,r in REC.items():
        TAB[n]={}
        if "p" in r: TAB[n]["p"]={f:d for fr in runs(r["p"],cuts) for f,d in zip(fr,smooth_pose(r["p"],fr,n,only_head))}
        if "f" in r: TAB[n]["f"]={f:d for fr in runs(r["f"],cuts) for f,d in zip(fr,smooth_face(r["f"],fr,n,.6 if only_head else 1.))}
        if "g" in r: TAB[n]["g"]={f:d for fr in runs(r["g"],cuts) for f,d in zip(fr,smooth_goose(r["g"],fr))}
    REC={}; MODE="play"; return cuts
def seek(i): global I; I=i
def install(legmode=None):
    global LEGMODE
    if legmode: LEGMODE=legmode
    T.Char.pose,T.Char.face=pose,face
def goose(fn,n,**k):
    """same recording for the geese"""
    if RAW or MODE=="off": return fn(n,**k)
    if MODE=="rec": REC.setdefault(n,{}).setdefault("g",{})[I]=k; return fn(n,**k)
    return fn(n,**TAB.get(n,{}).get("g",{}).get(I,k))
def smooth_goose(P,fr):
    q=[dict(P[f]) for f in fr]; c=lambda k:np.array([float(d[k]) for d in q])
    for k,th,sg,b in(("x",.08,.09,.05),("y",.08,.09,.05),("yaw",4.,.12,.05),("z",.08,.05,.03),("roll",4.,.08,.03)):
        for d,v in zip(q,ease(c(k),th,sg,b)[0]): d[k]=float(v)
    return q
