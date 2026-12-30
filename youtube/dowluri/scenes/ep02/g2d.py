"""drawn full-screen shots and overlays (cairo, 1920x1080). all original artwork."""
import sys, os, math, random, json
HERE=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("TMDIR",HERE); sys.path[:0]=[HERE,HERE+"/../pilot3d",HERE+"/../../engine3d"]
_a=sys.argv; sys.argv=[_a[0],"x","y"]; import finish as F; sys.argv=_a
import cairo, shotlist as SL, cards as K
from finish import extrude, coin as _coin2, badge, back, clamp, smooth, lerp, rr, text, font, INK, WHITE, GOLD, GREEN, RED, PINK, COBALT, ORANGE, AQUA
K.HEAD,K.FONT=F.HEAD,F.font
S="/tmp/claude-0/s/176501027019/scratchpad/ep02/"; W,H,PI=1920,1080,math.pi
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5)) if isinstance(s,str) else s
GOLD=hx("#ffe92e"); w=lambda i:SL.W[i][1]
PINK=hx("#ff3a1c"); PLUM,GRAPE,LIME,TEAL,SUN,CREAM,TANG,SKY=map(hx,("#24348f","#2458d6","#7ed321","#1f9d43","#ffcf1a","#fff3dc","#ff6a1a","#5aa8ff"))
CAP=None; MINH=400; OV=False
def dev(c,x,y): m_=c.get_matrix(); X,Y=m_.transform_point(x,y); a,b=m_.transform_distance(1,0); return X,Y,math.hypot(a,b),math.atan2(b,a)
def slab(c,x,y,ww,h,fn,r=0.,q=INK,key=None,rad=36,sc=1.):
    """a solid card: fn draws its face with 0,0 at the top left"""
    X,Y,k,ro=dev(c,x+ww/2,y+h/2); CAP.append(("s",X,Y,k*sc,ro+r,ww,h,fn,q,key,rad))
_im={}
def im(n):
    if n not in _im: _im[n]=cairo.ImageSurface.create_from_png(n if "/" in n else S+f"port/{n}.png")
    return _im[n]
def rgb(c,q,a=1.): q=hx(q); c.set_source_rgba(*q[:3],a)
class at:
    def __init__(s,c,x,y,k=1.,r=0.,ky=None): s.c,s.v=c,(x,y,k,r,ky)
    def __enter__(s): x,y,k,r,ky=s.v; s.c.save(); s.c.translate(x,y); s.c.rotate(r); s.c.scale(max(k,1e-3),max(ky if ky is not None else k,1e-3))
    def __exit__(s,*a): s.c.restore()
def bust(c,n,x,y,h,r=0.,a=1.,flip=False,grey=False):
    """cut-out character, bottom centre at x,y"""
    if CAP is not None:
        X,Y,k_,ro=dev(c,x,y)
        if h*k_>=MINH: CAP.append(("b",n,X,Y,h*k_,ro+r,flip)); return
    s=im(n); k=h/s.get_height(); c.save(); c.translate(x,y); c.rotate(r); c.scale(-k if flip else k,k); c.set_source_surface(s,-s.get_width()/2,-s.get_height()); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a)
    if grey: c.set_operator(cairo.OPERATOR_HSL_SATURATION); c.set_source_rgba(.5,.5,.5,a); c.mask_surface(s,-s.get_width()/2,-s.get_height()); c.set_operator(cairo.OPERATOR_OVER)
    c.restore()
def disc(c,x,y,r,q,a=1.): rgb(c,q,a); c.new_path(); c.arc(x,y,r,0,2*PI); c.fill()
def ava(c,n,x,y,r,bg=AQUA,grey=False):
    disc(c,x+3,y+6,r+7,INK); disc(c,x,y,r+6,INK); disc(c,x,y,r,bg if not grey else "#b9b2c8"); c.save(); c.new_path(); c.arc(x,y,r,0,2*PI); c.clip(); bust(c,n,x+(.1*r if n[:5]=="goose" else 0),y+r*(2.35 if n[:5]=="goose" else 1.18),r*(3.2 if n[:5]=="goose" else 2.45),grey=grey); c.restore()
def box(c,x,y,ww,h,r,q,ow=9,sh=12,a=1.):
    ow*=.5
    if sh: [(rgb(c,INK,.10*a),rr(c,x-ow-g,y-ow-g+sh*.9,ww+2*ow+2*g,h+2*ow+2*g,r+ow+g),c.fill()) for g in(2,8,15,23)]
    rgb(c,INK,a); rr(c,x-ow,y-ow,ww+2*ow,h+2*ow,r+ow); c.fill(); rgb(c,q,a); rr(c,x,y,ww,h,r); c.fill()
PLATE=None; _pl={}
def plate(c,a,k=.34,dim=.06):
    """soft moving 3D scene behind a drawn shot, tinted at the edges with the shot's own colour"""
    n,u=PLATE; i=int(u*15); q=239-i%240 if i%240>119 else i%240; p=S+(f"plates_b/{n}_{q:03d}.png")
    if p not in _pl:
        if len(_pl)>8: _pl.pop(next(iter(_pl)))
        _pl[p]=cairo.ImageSurface.create_from_png(p)
    s_=_pl[p]; z=1.03+.03*math.sin(u*.5); c.save(); c.translate(W/2,H/2); c.scale(z*W/s_.get_width(),z*H/s_.get_height()); c.set_source_surface(s_,-s_.get_width()/2,-s_.get_height()/2); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    r,g_,b=hx(a)[:3]; g=cairo.RadialGradient(960,520,260,960,520,1220); g.add_color_stop_rgba(0,r,g_,b,k*.30); g.add_color_stop_rgba(.6,r,g_,b,k*.62); g.add_color_stop_rgba(1,r*.7,g_*.6,b*.8,k*1.35 if k*1.35<1 else 1); c.set_source(g); c.paint(); rgb(c,INK,dim); c.paint()
def full2(c): x=c.clip_extents(); m_=c.get_matrix(); return x[2]-x[0]>1500 or CAP is not None
def full(c): m_=c.get_matrix(); x=c.clip_extents(); return PLATE and x[2]-x[0]>W-2 and x[3]-x[1]>H-2
WALL=None
def wall(c,t):
    """a photo from the story as the phone's wallpaper, drifting slowly, tinted so the messages stay easy to read"""
    f,q,al=WALL; s=im(S+f"wall_{f}.png"); k=1.36*W/s.get_width(); c.save(); c.translate(960+26*math.sin(t*.7),540+16*math.sin(t*.5)); c.scale(k,k); c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore(); rgb(c,q,al); c.paint()
def burst(c,a,b,t,cx=960,cy=520,n=22,sp=.10):
    if WALL: return wall(c,t)
    if CAP is not None and full2(c): return
    if full(c):
        plate(c,a)
        return
    r=[v*.80+.06 for v in hx(a)[:3]]; g=cairo.RadialGradient(cx,cy-120,60,cx,cy,1350); g.add_color_stop_rgb(0,*[v+(1-v)*.22 for v in r]); g.add_color_stop_rgb(.5,*r); g.add_color_stop_rgb(1,*[v*.72 for v in r]); c.set_source(g); c.paint()
def half(c,q,t=0.,rows=6,top=True,bot=True):
    return
    for j in range(rows):
        for i in range(34):
            for y,o in((H-10-j*34,bot),(10+j*34,top)):
                if o: c.new_path(); c.arc((i*60+(30 if j%2 else 0)+t*18)%2040-60,y,max(0,16-2.7*j),0,6.3); c.fill()
def night(c,t,a="#0f2f7b",b="#c22a10",moon=True):
    if CAP is not None: return
    if full(c): plate(c,b,.50,.22); return
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*hx(a)); g.add_color_stop_rgb(1,*hx(b)); c.set_source(g); c.paint(); rd=random.Random(4)
    for k in range(110): x,y,r=rd.random()*W,rd.random()*H*.85,rd.uniform(1.5,5); disc(c,x,y,r,rd.choice(["#ffffff","#ffe27a","#618cef"]),.45+.5*math.sin(t*2+k))
    if moon: disc(c,1660,190,96,"#ffe9a8"); disc(c,1625,165,20,"#ffcf6b"); disc(c,1690,225,14,"#ffcf6b"); disc(c,1690,150,10,"#ffcf6b")
def stripes(c,a,b,t,s=120,sp=40):
    if CAP is not None: return
    if full(c): plate(c,a,.40,.05); return
    rgb(c,a); c.paint(); rgb(c,b)
    for i in range(-12,24): x=i*2*s+(t*sp)%(2*s); c.move_to(x,0); c.line_to(x+s,0); c.line_to(x+s-600,H); c.line_to(x-600,H); c.close_path(); c.fill()
def blk(c,s,x,y,z,col=WHITE,side=PINK,d=None,p=1.,r=0.,anchor="c",fit=None):
    if p<=0: return
    if fit: font(c,F.HEAD,z); z=min(z,z*fit/max(1,c.text_extents(s).x_advance))
    d=d or z*.09
    if CAP is not None and z>=84 and "," not in s and "$" not in s[1:2]:
        X,Y,k_,ro=dev(c,x,y); CAP.append(("t",s,X,Y,z*k_,col,ro+r,.6+.4*p,anchor)); return
    if SP and all(ch==" " or os.path.exists(S+"spr/g_%04x.png"%ord(ch)) for ch in s):
        with at(c,x,y-z*.35,.6+.4*p,r): glyphs(c,s,0,z*.35,z,col,min(1.,p*3),anchor)
        return
    with at(c,x,y-z*.35,.6+.4*p,r): extrude(c,s,0,z*.35,z,col,side,d,z*.18,min(1.,p*3),anchor)
def lab(c,s,x,y,z,q=INK,f="Averia Sans Libre",anchor="c",a=1.,fit=None,b=True):
    font(c,f,z,b); e=c.text_extents(s)
    if fit and e.x_advance>fit: z*=fit/e.x_advance; font(c,f,z,b); e=c.text_extents(s)
    rgb(c,q,a); c.move_to(x-{"c":e.x_advance/2,"l":0,"r":e.x_advance}[anchor],y); c.show_text(s); return e.x_advance
PUF=[(-62,-14,34),(-34,-44,36),(6,-54,38),(44,-40,34),(68,-10,31),(36,12,32),(-6,18,34),(-42,12,32)]
# ---------------------------------------------------------------- the 3D layer: bubbles, letters and coins modelled and lit in Blender (sprites.py)
SP=False; NOWT=0.; _tint={}; GFIX=1.12; SPX=680/340
def spr(n): return im(S+f"spr/{n}.png")
def sdraw(c,s,k,a=1.): c.save(); c.scale(k,k); c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
def gspr(ch,col):
    k=(ch,tuple(round(v,3) for v in col[:3]))
    if k not in _tint:
        s=spr("g_%04x"%ord(ch)); o=cairo.ImageSurface(cairo.FORMAT_ARGB32,s.get_width(),s.get_height()); q=cairo.Context(o); q.set_source_surface(s); q.paint(); q.set_operator(cairo.OPERATOR_MULTIPLY); q.set_source_rgb(*[min(1,v) for v in col[:3]]); q.mask_surface(s); q.set_operator(cairo.OPERATOR_COLOR_DODGE); q.set_source_rgb(.10,.10,.10); q.mask_surface(s); o.flush(); L=[o]
        while L[-1].get_width()>90:
            a=L[-1]; b=cairo.ImageSurface(cairo.FORMAT_ARGB32,a.get_width()//2,a.get_height()//2); q=cairo.Context(b); q.scale(b.get_width()/a.get_width(),b.get_height()/a.get_height()); q.set_source_surface(a); q.get_source().set_filter(cairo.FILTER_GOOD); q.paint(); L.append(b)
        _tint[k]=L
    return _tint[k]
def glyphs(c,s,x,y,z,col,a=1.,anchor="c"):
    """a word made of the 3D blocks, baseline at y, each one rocking a little"""
    font(c,F.HEAD,100); A=[c.text_extents(ch).x_advance/100*z*1.05 for ch in s]; x-={"c":sum(A)/2,"l":0,"r":sum(A)}[anchor]; m=c.get_matrix(); zz=z*math.hypot(m.xx,m.yx)
    for i in range(len(s)-1,-1,-1):
        if s[i]==" ": continue
        L=gspr(s[i],col); n0=L[0].get_width(); t=1.7*z*GFIX; o=next((q for q in reversed(L) if q.get_width()>=1.7*zz*GFIX*.9),L[0]); X=x+sum(A[:i]); c.save(); c.translate(X+.5*z*GFIX,y-.385*z*GFIX+.018*z*math.sin(NOWT*4.2+i*.8)); c.rotate(.028*math.sin(NOWT*3.1+i*1.1)); sdraw(c,o,t/o.get_width(),a); c.restore()
def coin(c,x,y,r,turn=1.):
    if not SP: return _coin2(c,x,y,r,turn)
    i=int(round(math.acos(max(-1.,min(1.,turn)))/PI*24))%24; c.save(); c.translate(x,y); sdraw(c,spr("coin%02d"%i),r/(680/3.4)); c.restore()
def cloud(c,x,y,k,t=0.,q=WHITE,label="+$1",fn=None,p=1.,tail=True,flip=False,sd=0):
    if p<=0: return
    q=WHITE
    if SP:
        with at(c,x,y,k*p,.05*math.sin(t*2.2+sd*2),k*p*(1+.03*math.sin(t*5+sd))):
            if tail:
                for j in(1,0): c.save(); c.translate((-4-12*j)*(-1 if flip else 1),62+24*j); sdraw(c,spr("ball"),(13-5*j)/13/SPX); c.restore()
            i=int(t*10+sd*5)%16; one=label=="+$1" and not fn; sdraw(c,spr(("plus%d" if one else "puff%d")%i),1/SPX)
            if fn: fn(c)
            elif label and not one: glyphs(c,label,2,8,66 if len(label)<4 else 50,GREEN)
        return
    with at(c,x,y,k*p,.05*math.sin(t*2.2+sd*2),k*p*(1+.03*math.sin(t*5+sd))):
        tl=[((-4-12*j)*(-1 if flip else 1),62+24*j,13-5*j) for j in range(2)] if tail else []
        for g,dx,dy,cc in((8,5,8,INK),(6,0,0,INK),(0,0,0,q)):
            for a,b,r in PUF+tl: disc(c,a+dx,b+dy,r+g,cc)
            rgb(c,cc); c.rectangle(-60+dx,-46+dy,122,60); c.fill()
        if fn: fn(c)
        elif label: extrude(c,label,2,6,62 if len(label)<4 else 46,WHITE if q!=WHITE else GREEN,(.45,0,.24) if q!=WHITE else (.02,.42,.25),4,13,anchor="c")
CC=list(map(hx,('#668ce3','#e58f86','#f0bd5b','#93b86a','#dd8350')))
def phone(c,x,y,h,fn,r=0.,q=PINK,q2=LIME):
    """big phone; fn draws on a 540x1080 screen"""
    if CAP is not None: X,Y,k_,ro=dev(c,x,y); CAP.append(("p",X,Y,h*k_,ro+r,q,fn)); return
    with at(c,x,y,h/1180,r):
        rgb(c,INK); rr(c,-302+14,-592+22,604,1184,92); c.fill(); rgb(c,INK); rr(c,-302,-592,604,1184,92); c.fill(); rgb(c,q); rr(c,-292,-582,584,1164,84); c.fill()
        for i in range(9): [disc(c,s*281,-500+i*125,7,q2) for s in(-1,1)]
        rgb(c,INK); rr(c,-276,-546,552,1092,58); c.fill(); c.save(); rr(c,-270,-540,540,1080,54); c.clip(); c.translate(-270,-540); fn(c); c.restore(); rgb(c,INK); rr(c,-70,-528,140,30,15); c.fill()
def row(c,x,y,wd,n,name,sub=None,val="+$1",q=WHITE,p=1.,h=132,bg=AQUA,vc=GREEN,grey=False,a=1.,s=None):
    if p<=0: return
    if CAP is not None: slab(c,x-6,y-6,wd+12,h+12,lambda c:row(c,6,6,wd,n,name,sub,val,q,1.,h,bg,vc,grey,1.),key=("row",n,name,sub,val,str(q),grey,wd,h),rad=38,sc=s or .7+.3*p); return
    with at(c,x+wd/2,y+h/2,.7+.3*p):
        c.push_group(); X=-wd/2; sd_=sum(map(ord,name)); K.skin(c,X,-h/2,wd,h,K.pick(name) if q not in(GOLD,LIME) else q,34,sd_,ink=5,studs=False,dull=.75 if grey else 0.)
        if n: disc(c,X+h*.52,0,h*.42,"#ffd21c"); ava(c,n,X+h*.52,0,h*.35,"#fff3b0",grey)
        else: disc(c,X+h*.52,0,h*.42,"#ffd21c"); disc(c,X+h*.52,0,h*.37,INK); K.wl(c,"?",X+h*.52,h*.18,h*.56,"#ffe92e","c")
        pw=K.pill(c,val,wd/2-h*.17,0,h*.50)+h*.2 if val else 0
        K.wl(c,name,X+h*1.10,h*.02 if sub else h*.13,h*.37,fit=wd-h*1.32-pw)
        if sub: K.wl(c,sub,X+h*1.10,h*.34,h*.22,"#fff27a",fit=wd-h*1.32-pw,f="Averia Sans Libre")
        c.pop_group_to_source(); c.paint_with_alpha(min(1,p*2)*a)
def note(c,x,y,wd,n,name,sub,p,q=CREAM,bg=GRAPE,h=172):
    """phone notification: name gets the full width, money sits under it"""
    if p<=0: return
    with at(c,x+wd/2,y+h/2,.7+.3*p):
        X=-wd/2; K.skin(c,X,-h/2,wd,h,K.pick(name),36,sum(map(ord,name)),ink=5,studs=False)
        if n: disc(c,X+h*.44,0,h*.35,"#ffd21c"); ava(c,n,X+h*.44,0,h*.29,"#fff3b0")
        else: disc(c,X+h*.44,0,h*.35,"#ffd21c"); disc(c,X+h*.44,0,h*.31,INK); K.wl(c,"?",X+h*.44,h*.16,h*.46,"#ffe92e","c")
        K.wl(c,name,X+h*.88,-h*.08,h*.31,fit=wd-h*1.02); sub and K.wl(c,sub,X+h*.88,h*.24,h*.19,"#fff27a",fit=wd-h*1.95,f="Averia Sans Libre"); K.pill(c,"+$1",wd/2-h*.12,h*.24,h*.36)
def split(c,a,b):
    if CAP is not None: return
    k=.62 if PLATE else 1.
    if PLATE: plate(c,INK,0.,0.)
    rgb(c,a,k); c.rectangle(0,0,960,H); c.fill(); rgb(c,b,k if b!='#7a1020' else k+.14); c.rectangle(960,0,960,H); c.fill(); rgb(c,WHITE); c.rectangle(952,0,16,H); c.fill()
def stamp(c,s,x,y,z,p,q=RED,r=-.12):
    if p<=0: return
    if CAP is not None:
        font(c,F.HEAD,z); wd=c.text_extents(s).x_advance; slab(c,x-wd/2-z*.34,y-z*.70,wd+z*.68,z*1.3,lambda c:(K.skin(c,0,0,wd+z*.68,z*1.3,q,z*.2,2,studs=z>200,fr=z*.055),K.wl(c,s,wd/2+z*.34,z*1.02,z*.96,"#ffffff","c")),r=r,key=("stamp",s,str(q),z),rad=z*.2,sc=2.2-1.2*clamp(p)); return
    with at(c,x,y,2.2-1.2*clamp(p),r):
        font(c,F.HEAD,z); wd=c.text_extents(s).x_advance; c.set_line_width(z*.11); rgb(c,INK,.95); rr(c,-wd/2-z*.34,-z*.70,wd+z*.68,z*1.3,z*.2); c.stroke_preserve(); c.fill(); rgb(c,q); rr(c,-wd/2-z*.28,-z*.64,wd+z*.56,z*1.18,z*.16); c.fill(); lab(c,s,0,z*.34,z,WHITE,F.HEAD,b=False)
def led(c,s,x,y,h,q="#ff3b5c",body=LIME,on=1.):
    ww=h*2.5; box(c,x-ww/2,y-h/2,ww,h,h*.16,body,12,20); rgb(c,"#2b1710"); rr(c,x-ww*.44,y-h*.36,ww*.88,h*.72,h*.08); c.fill(); lab(c,"8:88",x,y+h*.24,h*.86,"#3a141d","VT323",b=False); g=cairo.RadialGradient(x,y,10,x,y,ww*.6); g.add_color_stop_rgba(0,*hx(q),.35); g.add_color_stop_rgba(1,*hx(q),0); c.set_source(g); rr(c,x-ww*.44,y-h*.36,ww*.88,h*.72,h*.08); c.fill(); lab(c,s,x,y+h*.24,h*.86,q,"VT323",a=on,b=False)
def bub(c,s,x,y,wd,p,z=46,q=WHITE,me=False,fg=INK,lines=None):
    """chat bubble, x,y = top left (or top right when me)"""
    L=lines or [s]; h=z*1.18*len(L)+z*.75
    if p<=0: return h
    X=x-wd if me else x
    with at(c,x,y+h,.6+.4*p):
        X=-wd if me else 0; K.skin(c,X,-h,wd,h,{str(WHITE):"blue",str(SUN):"orange",str(LIME):"green","#ffd152":"orange","#a8f02e":"green","#f7715a":"red","#ffffff":"blue","#ffcf1a":"crimson"}.get(str(q),q),34,len(L[0]),ink=6,studs=False,fr=z*.10)
        for i,l in enumerate(L): K.wl(c,l,X+z*.6,-h+z*1.12+i*z*1.18,z*.92,fit=wd-z*1.2)
    return h
import arts
def birdpic(c,x,y,s,p,blur=0,r=0.):
    if p<=0: return
    with at(c,x,y,p,r):
        rgb(c,INK); rr(c,-s*.66+6,-s*.52+9,s*1.32,s*1.04,22); c.fill(); rr(c,-s*.66-6,-s*.52-6,s*1.32+12,s*1.04+12,24); c.fill(); c.save(); rr(c,-s*.66,-s*.52,s*1.32,s*1.04,18); c.clip(); rgb(c,("#658deb","#c7f08a","#ffd08a")[blur%3]); c.paint()
        rd=random.Random(blur)
        for k in range(6): disc(c,rd.uniform(-.7,.7)*s,rd.uniform(-.5,.5)*s,s*.12,WHITE,.45)
        pic(c,"bird%d"%(blur%4),0,s*.03,s*1.12,.05*math.sin(NOWT*3+blur)); c.restore()
OHIO=[(-.95,-.72),(-.30,-.80),(.02,-.62),(.42,-.72),(.95,-.98),(1.0,.05),(.72,.45),(.55,.60),(.42,.95),(.10,.72),(-.35,.88),(-.62,.70),(-.98,.72)]
def pic(c,n,x,y,w,r=0.):
    c.save(); c.translate(x,y); c.rotate(r); s=spr(n); sdraw(c,s,w/s.get_width()); c.restore()
def ohio(c,x,y,s,mood=-1,q="#f7715a"):
    return pic(c,"ohio" if mood<0 else "sohio",x,y,s*2.7,.03*math.sin(NOWT*2.4))
    with at(c,x,y,s):
        for g,cc in((.10,INK),(0,q)):
            c.new_path(); [c.line_to(*p) for p in OHIO]; c.close_path(); rgb(c,cc); c.set_line_width(g*2+.02); c.set_line_join(1); c.stroke_preserve(); c.fill()
        for k in(-1,1): disc(c,k*.32,-.14,.17,WHITE); disc(c,k*.32,-.10,.09,INK)
        rgb(c,INK); c.set_line_width(.06); c.set_line_cap(1); c.new_path()
        if mood<0: c.arc(0,.48,.22,PI*1.15,PI*1.85); c.stroke(); disc(c,.42,.14+.02,.07,SKY)
        else: c.arc(0,.16,.24,PI*.12,PI*.88); c.stroke()
def pizza(c,x,y,s):
    return pic(c,"pizza",x,y,s*2.6,.04*math.sin(NOWT*2.6))
    with at(c,x,y,s,.06):
        for g,cc in((.12,INK),(0,"#e08a3a")): c.new_path(); c.move_to(0,1.0); c.line_to(-.80,-.55); c.curve_to(-.4,-.85,.4,-.85,.80,-.55); c.close_path(); rgb(c,cc); c.set_line_width(g*2+.02); c.set_line_join(1); c.stroke_preserve(); c.fill()
        rgb(c,"#ffd23f"); c.move_to(0,.86); c.line_to(-.66,-.42); c.curve_to(-.3,-.62,.3,-.62,.66,-.42); c.close_path(); c.fill()
        for a,b in((-.38,-.36),(.42,-.34),(.02,.55)): disc(c,a,b,.12,"#e0314f")
        for k in(-1,1): disc(c,k*.19,-.06,.13,WHITE); disc(c,k*.19,-.02,.07,INK)
        rgb(c,INK); c.set_line_width(.05); c.new_path(); c.arc(0,.38,.14,PI*1.15,PI*1.85); c.stroke(); disc(c,.27,.16,.055,SKY)
def dog(c,x,y,s,t,mo):
    return pic(c,"dog%d"%int(round(clamp(mo/.9)*4)),x,y+s*.42,s*3.4,.02*math.sin(t*5))
    with at(c,x,y,s):
        def el(a,b,rx,ry,q,r=0.):
            for g,cc in((.05,INK),(0,q)): c.save(); c.translate(a,b); c.rotate(r); c.scale(rx+g,ry+g); disc(c,0,0,1,cc); c.restore()
        el(0,1.1,.75,.62,"#f0a04b"); el(0,1.2,.40,.44,"#fff0d8"); el(0,0,.72,.66,"#f0a04b"); el(-.66,.02,.20,.46,"#a8562a",.25+.05*math.sin(t*6)); el(.66,.02,.20,.46,"#a8562a",-.25-.05*math.sin(t*6)); el(0,.32,.36,.27+.05*mo,"#fff0d8")
        if mo>.05: el(0,.50+.05*mo,.15,.04+.14*mo,"#93210d"); el(0,.55+.10*mo,.10,.05*mo+.01,"#ff6f8f")
        el(0,.20,.12,.08,"#2b1710"); 
        for k in(-1,1): el(k*.27,-.12,.15,.17,"#ffffff"); disc(c,k*.27+.02,-.09,.09,INK); disc(c,k*.27+.05,-.13,.03,WHITE); 
        rgb(c,INK); c.set_line_width(.05); [(c.move_to(k*.40,-.38-.05*mo),c.line_to(k*.16,-.42-.08*mo),c.stroke()) for k in(-1,1)]; el(0,.80,.52,.07,"#f7715a"); el(0,.92,.10,.10,"#ffcf1a")
# ---------------------------------------------------------------- the shots: f(c,T,u,d)
P=lambda T,i,dl=.22,off=0.:back((T-w(i)-off+.05)/dl)
D={}
def shot(f): D[f.__name__]=f; return f
@shot
def rules(c,T,u,d):
    burst(c,PINK,"#ff5a2a",T); half(c,SUN,T); blk(c,"THE RULES",960,200,150,GOLD,COBALT,p=back(u/.2),r=-.03)
    for i,(k,x,s,q) in enumerate(((65,400,"1 PERSON",AQUA),(67,960,"1 THOUGHT",LIME),(69,1520,"$1",GRAPE))):
        p=P(T,k)
        if p>0:
            with at(c,x,560,p,(-.04,.02,.05)[i]):
                box(c,-225,-250,450,470,60,q); 
                if i==0: c.save(); rr(c,-225,-250,450,470,60); c.clip(); bust(c,"pony_happy",0,235,430); c.restore()
                elif i==1: cloud(c,0,-20,2.3,T,WHITE,None,lambda c:bust(c,"hero_flat",2,34,96))
                else: coin(c,0,-20,165,math.cos(max(0,T-w(k))*5) if T-w(k)<1.25 else 1)
            blk(c,s,x,842,92,WHITE,COBALT,p=p)
@shot
def forget(c,T,u,d):
    burst(c,"#32a02e","#39b935",T,960,900); bust(c,"gran_suspect" if T<w(90) else "gran_tender",960,1090,720)
    f=clamp((T-w(87))/.3); r=P(T,91); cl=lambda c:bust(c,"hero_flat",2,34,96)
    if f<1: cloud(c,960-260*f,240-60*f,2.2*(1-.5*f),T,WHITE,None,cl,p=(1-f)*back(u/.2))
    if f>=.5 and r<=0: blk(c,"?",960,300,300,GOLD,PINK,p=back((T-w(87)-.15)/.2),r=.1*math.sin(T*4))
    if r>0: cloud(c,960,240,2.2,T,WHITE,None,cl,p=r)
    p=P(T,94); blk(c,"+$1",1500,560,240,GREEN,(.02,.42,.25),p=p,r=.08); blk(c,"AGAIN",1500,700,110,WHITE,COBALT,p=p,r=.05)
    if u<w(87)-w(85)+.2: blk(c,"+$1",420,560,240,GREEN,(.02,.42,.25),p=back(u/.2),r=-.08)
def feed(items,T,t0,gap=.42,y0=210,bgs=CC,x=460,wd=1000,h=150,dy=178):
    pass
@shot
def receipt(c,T,u,d):
    stripes(c,"#ffcf1a","#ffdc4d",T); 
    def sc(c):
        burst(c,GRAPE,"#eb6b02",T,270,300,18); blk(c,"PAID BY",270,170,96,WHITE,PINK)
        for i,(n,a,s) in enumerate((("maya_bored","The Barista","felt bad for you"),("beard_suspect","Guy In Line","wanted a muffin"),("lap_smug","Laptop Lady","heard everything"),("kid_happy","Small Child","no filter"))): note(c,24,220+i*200,492,n,a,s,back((u-.12-.28*i)/.2),(CREAM,WHITE)[i%2],CC[i])
    phone(c,1330,560+30*(1-smooth(u/.3)),1000,sc,.07); bust(c,"hero_shock" if u<.8 else "hero_grin",560,1090,860); 
def rollin(c,T,u,items,top=150,h=150,dy=186,x=430,wd=1060,gap=.3):
    for i,(n,a,s,v) in enumerate(items): row(c,x,top+i*dy,wd,n,a,s,v,(CREAM,WHITE)[i%2],back((u-.05-gap*i)/.2),h,CC[i%5])
@shot
def wholist(c,T,u,d):
    burst(c,"#ff5a2a","#ff7a3d",T); y=-u*620; N=["maya_bored","kid_angry","boss_suspect","pony_happy","teen_bored","read_happy","gran_suspect","beard_suspect","lap_smug","kid2_happy","kid3_shock"]; NM=["Maya","Kid at the bus stop","Greg","Gym front desk","Door stranger","Best friend","Upstairs neighbor","Guy in line","Jordan","Nephew","Kid who saw the door"]
    for i in range(16): Y=380+y%2+i*170+y; q=smooth(clamp((890-Y)/170)); q>.02 and row(c,110,Y,1060,N[i%11],NM[i%11],None,"+$1",(CREAM,WHITE)[i%2],1.,136,CC[i%5],s=q)
    blk(c,"WHO",1540,640,300*(1+.03*math.sin(T*9)),GOLD,PINK,p=P(T,214))
@shot
def dentist(c,T,u,d):
    def dface(c): c.translate(430,170); K.skin(c,-430,-170,860,340,"green",50,1); K.tooth(c,-310,0,82); K.wl(c,"Your Dentist",-185,-10,104,fit=570); K.wl(c,"“They do not floss.”",-185,85,58,"#fff27a",fit=570,f="Averia Sans Libre")
    burst(c,AQUA,"#f16c55",T); bust(c,"beard_suspect",560,1090,820); 
    with at(c,1300,430,back(u/.2),.04): (slab(c,-430,-170,860,340,dface,key="dentc",rad=50) if CAP is not None else (c.translate(-430,-170),dface(c)))
    for k in range(2): blk(c,"+$1",1090+k*420,800,170,GREEN,(.02,.42,.25),p=back((T-w(218 if k==0 else 219))/.2),r=.06)
@shot
def alvarez(c,T,u,d):
    None if CAP is not None else (rgb(c,"#d98b4a"),c.paint()); z=1+.05*u/d
    bust(c,"gran_tender",430,1090,800); p=back(u/.2)
    if CAP is None: blk(c,"MRS. ALVAREZ",430,235,96,GOLD,PINK,p=p,fit=640)
    elif p>0:
        with at(c,400,150,p): slab(c,-320,-72,640,144,lambda c:(K.skin(c,0,0,640,144,"red",36,3,studs=False),K.wl(c,"MRS. ALVAREZ",320,100,84,anchor="c",fit=570)),key="alv",rad=36)
    p=back((T-w(229)+.5)/.25)
    if p>0:
        with at(c,1230,560,p*z*.86,.035):
            def face(c):
                box(c,-520,-370,1040,740,16,"#fff8ea"); rgb(c,"#688fe8"); c.rectangle(-470,-320,940,540); c.fill(); N=["kid_happy","kid2_happy","kid3_shock","pony_happy","kid2_sad","hero_grin","teen_bored","kid_angry"]
                for i,n in enumerate(N): bust(c,n,-350+(i%4)*233,-20+(i//4)*240,235 if n!="hero_grin" else 225)
                lab(c,"3rd Grade, Room 12",0,310,74,"#ea3f21","Gochi Hand",b=False); rgb(c,RED); c.set_line_width(13); c.new_path(); q=clamp((T-w(232)+.3)/.4); c.save(); c.translate(-117,120); c.scale(1,1.02); c.arc(0,0,128,-1.2,-1.2+6.4*q); c.restore(); (q>0) and c.stroke()
            if CAP is not None: slab(c,-520,-370,1040,740,lambda c:(c.translate(520,370),face(c)),q=hx('#8a5a34'),rad=14)
            else: face(c)
@shot
def jordan(c,T,u,d):
    burst(c,"#f7715a","#f7715a",T); k=int(lerp(1,41,smooth((T-w(249)+.1)/.75))); rd=random.Random(9)
    SPOT=[(sx+122*a+(61 if b%2 else 0),95+148*b) for sx in(68,1306) for a in range(5) for b in range(6) if not(b%2 and a==4)]; rd.shuffle(SPOT)
    for i in range(k): cloud(c,SPOT[i][0],SPOT[i][1]+26*math.sin(SPOT[i][0]*.05),.50,T,CC[i%5],sd=i)
    bust(c,"lap_smug",960,1090,760); blk(c,f"×{k}",960,300 if k<41 else 290,240,GOLD,COBALT,r=-.04); p=P(T,253); p>0 and stamp(c,"TUESDAY",1420,560,150,p,GRAPE)
@shot
def zero(c,T,u,d): plate(c,"#2b1710",.7,.25) if PLATE else (rgb(c,"#2b1710"),c.paint()); blk(c,"0",960,760,640*(1-.05*u),(.62,.58,.78),(.25,.2,.42)); 
@shot
def gap1(c,T,u,d):
    bust(c,"read_happy",330,1090,700); bust(c,"lap_bored",1590,1090,700,flip=True); p=P(T,281)
    if p<=0:
        blk(c,"REAL SCIENCE",960,330,190,WHITE,PINK,p=back(u/.2),r=-.02); q=back((u-.25)/.25)
        if CAP is not None and q>0:
            with at(c,960,450,q): slab(c,-590,-34,1180,68,lambda c:(K.skin(c,0,0,1180,68,"blue",20,2,studs=False),K.wl(c,"Cooney, Boothby & Lee, Journal of Experimental Psychology: General",590,46,34,anchor="c",fit=1110,f="Averia Sans Libre")),key="cite",rad=20)
    else: blk(c,"THE",960,210,100,WHITE,COBALT,p=p); blk(c,"THOUGHT GAP",960,390,180,GOLD,PINK,p=p); 
    if p>0 and CAP is not None and P(T,281,off=.35)>0:
        with at(c,960,475,P(T,281,off=.35)): slab(c,-330,-50,660,100,lambda c:(K.skin(c,0,0,660,100,"blue",30,2,studs=False),K.wl(c,"(it has a name)",330,69,62,anchor="c",fit=600)),key="named",rad=30)
@shot
def gap2(c,T,u,d):
    split(c,"#ff9a1f",AQUA); half(c,CREAM,T,4,True,False); bust(c,"pony_happy" if T<w(292) else "pony_bored",480,1090,740); bust(c,"teen_happy" if T<w(292) else "teen_bored",1440,1090,740,flip=True); p=P(T,296)
    cloud(c,480,250,2.1,T,WHITE,None,lambda c:bust(c,"teen_happy",2,34,96),p=p,flip=True); cloud(c,1440,250,2.1,T,WHITE,None,lambda c:bust(c,"pony_happy",2,34,96),p=p)
    q=P(T,298); blk(c,"“just me?”",960,650,96,GOLD,PINK,p=q,r=-.03)
@shot
def wrong(c,T,u,d): bust(c,"pony_shock",480,1090,680); bust(c,"teen_shock",1440,1090,680,flip=True); stamp(c,"WRONG!",960,290,250,clamp((T-w(304)+.12)/.12) if T>w(304)-.12 else 0)
def clockdig(c,s,x,y,h):
    w_=h*.62; tot=sum(w_*.34 if q==":" else w_ for q in s)+8*(len(s)-1); X=x-tot/2
    for q in s:
        if q==":": [disc(c,X+w_*.17,y+h*(.32+.36*k),h*.075,WHITE) for k in(0,1)]; X+=w_*.34+8; continue
        arts.digit(c,q,X+w_*.12,y,w_*.76,h,((INK,.27),(WHITE,.20),("#8c1230",.035))); X+=w_+8
def lock(c,T,u,rows,tm="3:07",big=1000,x=960,r=0.,sh=0.):
    night(c,T)
    def sc(c):
        K.wall_(c); clockdig(c,tm,270,95,165); lab(c,"MORNING-ish",270,310,44,WHITE)
        for (n,a,s,v,p) in rows: note(c,22,400,496,n,a,s,p,h=186)
    phone(c,x+sh*8*math.sin(T*90),540+40*(1-smooth(u/.25)),big,sc,r+.004*math.sin(T*60)*sh)
@shot
def lock1(c,T,u,d): lock(c,T,u,[(None,"..." if T<w(335) else "Muted" if T<w(336) else "Muted Contact","no name","+$1",P(T,325))],big=1000+260*smooth(u/d),sh=clamp(1-u/.5)); p=P(T,331,off=.1); (p>0 and T<w(335)) and blk(c,"NO NAME?",420,560,130,WHITE,PINK,p=p,r=-.06); p=P(T,335); blk(c,"MUTED",400,520,170,GOLD,PINK,p=p,r=-.06); blk(c,"CONTACT",1530,640,150,GOLD,PINK,p=P(T,336),r=.05)
@shot
def night2(c,T,u,d): night(c,T,"#216c1e","#154ac4"); p=P(T,370); led(c,"3:07" if p>0 else "3:06",960,360,360); row(c,470,640,980,None,"Muted Contact","again","+$1",CREAM,P(T,373),190,PINK)
@shot
def cabo(c,T,u,d):
    burst(c,"#c0280e","#de3011",T); y=0
    def sc(c):
        K.skin(c,-20,-20,580,1120,"sky",4,1,fr=0,studs=False); M=[("WHO HAS MY SANDAL","#ffd152"),("lol","#a8f02e"),("which sandal","#f7715a"),("THE LEFT ONE","#ffd152"),("Brad liked a photo","#ffffff"),("CABO 2027???","#ffcf1a"),("i have a baby now","#f7715a"),("bring the baby","#ffcf1a"),("found the sandal","#a8f02e"),("nvm it's a fish","#a8f02e")]
        o=max(0,(u-1.0)*230)
        for i,(s,q) in enumerate(M): bub(c,s,30 if i%3 else 60,210+i*126-o,420 if len(s)>9 else 250,back((u-.18*i)/.18),38,q)
        K.skin(c,-20,-30,580,215,"red",20,0,studs=False); K.wl(c,"Cabo 2019",270,112,74,"#ffe92e","c",f="Shrikhand"); K.wl(c,"14 people, somehow",270,158,30,"#ffffff","c",f="Averia Sans Libre")
    phone(c,960,560,1040,sc,-.04,SUN,PINK); p=P(T,352); 
    if T>w(352): blk(c,"STILL",420,470,170,GOLD,PINK,p=p,r=-.08); blk(c,"GOING!",420,620,150,WHITE,PINK,p=P(T,355),r=-.05)
    blk(c,f"{4812+int(u*37):,}",1560,230,150,WHITE,GRAPE,p=back((u-.4)/.2),r=.05); lab(c,"unread",1560,310,70,CREAM); bust(c,"hero_worry",1610,1090,720)
@shot
def salary(c,T,u,d):
    burst(c,"#ff4a2f","#ff5a36",T); blk(c,"ATTENTION",960,360,210,WHITE,PINK,p=P(T,399,off=-.15),r=-.02); blk(c,"=",960,540,190,WHITE,COBALT,p=P(T,400)); blk(c,"SALARY",960,790,270,GREEN,(.02,.42,.25),p=P(T,402),r=.02)
    if T<w(399)-.3: cloud(c,960,470,3.4,T,WHITE,None,lambda c:extrude(c,"...",2,2,90,PINK,COBALT,4,12,anchor="c"),p=back(u/.2)); bust(c,"hero_smug",960,1090,440)
def bar(c,x,y,w,h,q,q2):
    """a lit block with a stack of coins on top"""
    if h<6: return
    r=min(26,h/2); [coin(c,x+w*(.22+.28*i),y-h-14-16*(i%2),44,math.cos(.5*math.sin(NOWT*2+i))) for i in range(3)]; rgb(c,INK); rr(c,x-9,y-h-9,w+18+26,h+18,r+8); c.fill(); rgb(c,q2); rr(c,x+16,y-h,w+10,h,r); c.fill()
    g=cairo.LinearGradient(x,0,x+w,0); a=hx(q)[:3]; [g.add_color_stop_rgb(p,*[min(1,v*k+l) for v in a]) for p,k,l in((0,1.,.18),(.22,1.,.05),(.75,1.,0),(1,.86,0))]; c.set_source(g); rr(c,x,y-h,w,h,r); c.fill(); rgb(c,WHITE,.35); rr(c,x+24,y-h+20,26,max(4,h-40),13); c.fill()
@shot
def paycheck(c,T,u,d):
    burst(c,"#1646b4","#1b51ce",T); y=880; a=back((u-.9)/.35) if u>.9 else 0; b=smooth((u-.15)/.6); 
    bar(c,490,y,340,520*b,"#ffd21c","#ff9410"); bar(c,1090,y,340,190*clamp(a),"#ff4a1c","#b81a0c")
    blk(c,"AFTER YOU QUIT",660,y-520*b-96,86,WHITE,COBALT,p=b); a>0 and blk(c,"BEFORE",1260,y-190*a-96,86,WHITE,COBALT,p=a); blk(c,"GREG PAYS YOU",960,150,110,GOLD,PINK,p=back(u/.2))
def wifipanel(c,T,u,rowsn,typed,sub,col="#1e57de"):
    if CAP is not None: slab(c,470,120,980,700,lambda c:(c.translate(-470,-120),wifipanel(c,T,u,rowsn,typed,sub,col)),rad=60); return
    K.skin(c,470,120,980,700,"blue",60,4,ink=9); K.skin(c,520,165,880,140,"red",44,2,studs=False); K.wl(c,"Wi-Fi",570,270,104,f="Shrikhand")
    for k in range(3): rgb(c,WHITE); c.set_line_width(17); c.set_line_cap(1); c.new_path(); c.arc(1290,270,30+27*k,-2.3,-.84); c.stroke()
    disc(c,1290,266,12,WHITE)
    for i,(s,p,q) in enumerate(rowsn): 
        if p>0: c.push_group(); K.skin(c,530,335+i*152,860,122,("orange","green","sky")[i] if q!="#cfd3e6" else "night",34,i+1,ink=5,studs=False); K.wl(c,s,585,418+i*152,66,"#ffffff" if q!="#cfd3e6" else "#9fc4ff",fit=640); [(rgb(c,WHITE,.95),c.set_line_width(9),c.set_line_cap(1),c.new_path(),c.arc(1325,420+i*152,14+17*k_,-2.3,-.84),c.stroke()) for k_ in range(3)]; c.pop_group_to_source(); c.paint_with_alpha(clamp(p))
@shot
def wifi(c,T,u,d):
    stripes(c,"#154ac4","#174fd3",T); s="I Saw What You Did"; n=int(len(s)*clamp((T-w(439)+.05)/(w(443)-w(439)+.2))); cur="|" if int(T*5)%2 else ""; wifipanel(c,T,u,[((s[:n] if T>w(439)-.05 else "HomeNetwork_5G")+cur,1,GOLD),("Linda's iPhone",1,WHITE),("FBI Van (real)",1,WHITE)],"",""); bust(c,"hero_evil",225,1090,500); T>w(443)-.12 and bust(c,"gran_suspect",1700,1090+690*(1-back((T-w(443)+.12)/.36)),620,flip=True)
@shot
def viral(c,T,u,d):
    burst(c,"#0d3fd0","#2f8dff",T); v=int(10**lerp(3.1,6.9542,smooth(u/(w(576)+.4-w(573)+.3)))); v=9000000 if v>8990000 else v
    with at(c,960,560,.83*(1+.03*u/d),-.012):
        box(c,-640,-360,1280,720,50,INK); c.save(); rr(c,-640,-360,1280,720,50); c.clip(); s=im(S+"viral.png"); k=1280/s.get_width(); c.save(); c.scale(k,k); c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2); c.paint(); c.restore(); rgb(c,INK,.6); c.rectangle(-640,250,1280,110); c.fill(); rgb(c,PINK); c.rectangle(-640,250,1280*clamp(u/d),12); c.fill(); lab(c,"MAN LOSES TO BIRD",-600,325,62,WHITE,anchor="l"); lab(c,"0:11",600,325,56,GOLD,anchor="r"); c.restore()
    blk(c,f"{v:,}",1050,205,150,GOLD,PINK,p=1,anchor="r"); blk(c,"VIEWS",1100,205,150,WHITE,COBALT,anchor="l")
    for k in range(9): q=(T*.55+k*.111)%1; cloud(c,(125 if k%2 else 1795)+22*math.sin(k*7),900-900*q,.8*math.sin(PI*q)**.5,T,CC[k%5],sd=k)
def people(c,x,y,r,k): q=CC[k%5]; disc(c,x,y+r*1.25,r*.95,q); disc(c,x,y,r*.72,("#f6c19c","#a8653a","#e0a070","#7a4a30")[k%4])
@shot
def six1(c,T,u,d):
    burst(c,"#2f9bff","#4aa9ff",T); n=int(600*smooth((T-w(594)+.2)/(w(600)-w(594)+.3)))
    for k in range(n): people(c,150+(k%40)*41.5,235+(k//40)*44,14,(k*7)%19)
    blk(c,"PEOPLE YOU KNOW",700,150,100,WHITE,PINK,p=back(u/.2)); blk(c,"~600",1500,160,150,GOLD,PINK,p=P(T,600)); lab(c,"McCormick, Salganik & Zheng, 2010",960,912,32,CREAM)
@shot
def six2(c,T,u,d):
    burst(c,"#f7715a","#f7715a",T); q=u/d; z=lerp(1.,.36,smooth(q)); 
    with at(c,960,470,z):
        g=int(1+12*q)
        for a in range(-3,4):
            for b in range(-2,3):
                o=abs(a)+abs(b)*1.3; p=clamp((q*7-o)/.5) if (a or b) else 1
                if p>0: rgb(c,CC[(a*2+b)%5],.95*p); rr(c,a*700-335,b*480-220,670,440,50); c.fill(); [people(c,a*700-285+(k%12)*52,b*480-170+(k//12)*82,16,(k*5+a+b)%19) for k in range(60)]
    blk(c,"+600",960,460,260,GREEN,(.02,.42,.25),p=P(T,605)); blk(c,"EVERY 2 SECONDS",960,680,140,WHITE,COBALT,p=P(T,611),r=-.02)
@shot
def lasagna(c,T,u,d):
    burst(c,"#5582eb","#638cee",T); p=back(u/.2); mo=0
    ss=[("“LA...",659),("ZAN...",660),("YUH?”",661)]; mo=.9*abs(math.sin(T*11)) if T>w(658) else .15*abs(math.sin(T*5))
    with at(c,960,500,p): box(c,-860,-420,1720,840,60,LIME); c.save(); rr(c,-860,-420,1720,840,60); c.clip(); burst(c,"#a8f02e","#bdf753",T,0,0); g_=cairo.RadialGradient(0,80,60,0,80,900); g_.add_color_stop_rgb(0,.80,.98,.25); g_.add_color_stop_rgb(1,.22,.62,.10); c.set_source(g_); c.paint(); [disc(c,-780+130*i+(65 if j%2 else 0),-360+120*j,20,(1,1,1),.22) for i in range(13) for j in range(8)]; dog(c,0,40,250,T,mo); c.restore()
    for i,(s,k) in enumerate(ss): blk(c,s,(430,960,1500)[i],(330,230,330)[i],150,WHITE,PINK,p=P(T,k,off=.1),r=(-.08,0,.08)[i])
    blk(c,"31M VIEWS",1480,850,96,GOLD,COBALT,p=back((u-1.2)/.2),r=.05)
@shot
def falling(c,T,u,d):
    burst(c,"#0d3fd0","#2f8dff",T); pts=[(120,190),(620,230),(860,620),(1120,650),(1330,840),(1800,860)]; K=[u/d*1.1]
    a=clamp((T-w(668)+.6)/(w(672)-w(668)+.9)); L=[math.dist(p,q) for p,q in zip(pts,pts[1:])]; s=a*sum(L); 
    path=[pts[0]]
    for (p,q),l in zip(zip(pts,pts[1:]),L):
        if s<=0: break
        k=min(1,s/l); path.append((lerp(p[0],q[0],k),lerp(p[1],q[1],k))); s-=l
    for lw,q in((44,INK),(26,RED)): rgb(c,q); c.set_line_width(lw); c.set_line_join(1); c.set_line_cap(1); c.new_path(); [c.line_to(*p) for p in path]; c.stroke()
    x,y=path[-1]; bust(c,"hero_worry",x,y+20,250,.12*math.sin(T*8))
    for s,k,x,y,z,q in(("$9,000,000",668,640,150,130,GREEN),("$40,000",670,1230,560,130,GOLD),("$600",672,1560,790,130,RED)): blk(c,s,x,y,z,q,(.3,0,.2),p=P(T,k,off=.1))
@shot
def threemil(c,T,u,d):
    burst(c,"#184cc5","#245de3",T,sp=.5); half(c,GOLD,T); v=int(3e6*smooth((T-w(728)+.0)/(w(731)-w(728)+.2))); blk(c,f"${v:,}",960,560,270,GOLD,GRAPE,r=-.02); blk(c,"IN ONE HOUR",960,800,150,WHITE,COBALT,p=P(T,732),r=.02); [bust(c,n,x,1090,330) for n,x in(("pony_angry",260),("gran_suspect",560),("teen_angry",1370),("beard_angry",1670))]
@shot
def who(c,T,u,d):
    burst(c,"#0f2f7b","#10307b",T); blk(c,"WHO",700,170,130,GOLD,PINK,p=P(T,748) if T<w(747)+.0 and 0 else back(u/.2)); q=P(T,746) if T>w(746) else 0
    N=[("pony_angry","Singer superfan"),("teen_angry","Another superfan"),("gran_suspect","Upstairs neighbor"),("beard_angry","A guy in Denver")]
    for i,(n,a) in enumerate(N): row(c,240,230+i*165,900,n,a,None,"+$1",(CREAM,WHITE)[i%2],back((u-.2-.15*i)/.2),136,CC[i])
    if CAP is not None and u<8: bust(c,'hero_worry',1500,1090,640)
@shot
def why(c,T,u,d):
    who(c,T,9,d); p=P(T,754); blk(c,"WHY",1480,170,130,GOLD,PINK,p=back(u/.2)); [slab(c,1220,230+i*165,460,136,lambda c:(K.skin(c,0,0,460,136,"night",34,3,studs=False),K.wl(c,"? ? ?",230,98,88,"#ffe92e","c")),key="qqq",rad=34) for i in range(4)] if CAP is not None and p<=0 else None; stamp(c,"WHY?",1480,560,176,p,GRAPE)
@shot
def lovehate(c,T,u,d):
    x=960; h=T>w(764)-.1; split(c,"#f7715a","#7a1020"); half(c,CREAM,T,4,True,False); bust(c,"pony_happy",480,1090,700); bust(c,"beard_angry",1440,1090,740)
    for X,q,p in((480,"green",back(u/.2)),(1440,"red",P(T,759))):
        if p>0 and CAP is not None:
            with at(c,X,118,p): slab(c,-290,-92,580,184,lambda c,q=q:K.skin(c,0,0,580,184,q,44,3,studs=False),key=("lh",q),rad=44)
    blk(c,"LOVE",480,170,150,WHITE,PINK,p=back(u/.2)); blk(c,"HATE",1440,170,150,WHITE,INK,p=P(T,759))
    blk(c,"+$1",480,330,130,GREEN,(.02,.42,.25),p=P(T,757)); blk(c,"+$1",1440,330,130,GREEN,(.02,.42,.25),p=P(T,761)); n=int((T-w(766)+.2)*16) if T>w(766)-.2 else 0; rd=random.Random(3); [cloud(c,((1050,1140) if k%2 else (1835,1745))[k//2%2],440+100*(k//2),.62,T,CC[k%5],sd=k) for k in range(min(n,10))]
def post(c,T,u,s,draw,bg):
    burst(c,*bg,T); 
    def pface(c): c.translate(620,330); K.skin(c,-620,-330,1240,660,"blue" if "Pizza" in s else "red",60,0 if "Pizza" in s else 3); disc(c,-510,-215,84,"#ffd21c"); ava(c,"hero_evil",-510,-215,72,"#fff3b0"); K.wl(c,"YOU",-405,-185,84,"#ffe92e"); L_=s.rsplit(" ",2 if "Pizza" in s else 1); K.wl(c,L_[0],-560,-30,104,fit=600); K.wl(c," ".join(L_[1:]),-560,90,104,fit=600); draw(c)
    with at(c,960,470,back(u/.18),-.02): slab(c,-620,-330,1240,660,pface,key=("post",s),rad=60) if CAP is not None else (c.translate(-620,-330),pface(c))
@shot
def pizza_(c,T,u,d): post(c,T,u,"Pizza is just hot bread.",lambda c:pizza(c,350,30,240),(TANG,"#ff9142")); blk(c,"OVERRATED",690,705,104,PINK,COBALT,p=back((u-.3)/.2))
D["pizza"]=pizza_
@shot
def ohio_(c,T,u,d): post(c,T,u,"Ohio is a rumor.",lambda c:ohio(c,350,40,215),(GRAPE,"#1751d6")); blk(c,"NOT REAL",660,705,104,GOLD,PINK,p=back((u-.3)/.2))
D["ohio"]=ohio_
@shot
def millions(c,T,u,d):
    k=0 if T<w(821)-.06 else 1 if T<w(823)-.06 else 2; t0=(w(819),w(821),w(823))[k]; burst(c,*((PINK,"#ff5a2a"),(GRAPE,"#1751d6"),("#319d2e","#1cc46f"))[k],T,sp=1.); p=back((T-t0+.08)/.18); rd=random.Random(k); [coin(c,rd.random()*W,(rd.random()*H*1.3+T*900*rd.uniform(.6,1.2))%1300-100,rd.uniform(26,60),math.cos(T*9+j)) for j in range((14,34,64)[k])]
    blk(c,("$20,000,000","$80,000,000","$200,000,000")[k],960,400,(230,260,300)[k],GOLD if k else WHITE,COBALT,p=p,r=(-.03,.03,-.02)[k],fit=1780)
@shot
def missing(c,T,u,d):
    burst(c,"#ff9a1f","#ffab42",T,sp=.03); blk(c,"BEST FRIEND",960,170,120,WHITE,PINK,p=back(u/.2))
    for i,m in enumerate(("Mon","Tue","Wed","Thu","Fri","Sat","Sun")):
        x=300+i*220; g=T>w(842)+.10*i; tw=clamp((T-w(842)-.10*i)/.22)
        def face(c,g=g,m=m,i=i):
            K.skin(c,0,0,190,300,K.ROWS[i%6] if not g else "night",26,i,fr=9,studs=False); disc(c,95,178,70,INK); disc(c,95,178,64,"#ffd21c" if not g else "#5c6f9b"); c.save(); c.new_path(); c.arc(95,178,64,0,2*PI); c.clip(); bust(c,"read_happy",95,256,162,grey=g); c.restore(); K.wl(c,m,95,72,60,anchor="c"); K.wl(c,"+$1" if not g else "$0",95,280,50,"#7dff4a" if not g else "#ff5a3a","c")
            if g: [(c.set_line_cap(1),c.set_line_width(lw),rgb(c,q_),c.new_path(),c.move_to(48,132),c.line_to(142,226),c.move_to(142,132),c.line_to(48,226),c.stroke()) for lw,q_ in((30,INK),(18,"#ff3a1c"))]
        slab(c,x-95,250,190,300,face,r=.03*math.sin(T*1.5+i)+(.10*math.sin(PI*tw)),key=("day",m,g),rad=26) if CAP is not None else (c.save(),c.translate(x-95,250),c.rectangle(0,0,190,300),c.clip(),face(c),c.restore())
    bust(c,"hero_worry" if T<w(843) else "hero_sad",960,1090,520)
@shot
def mayagone(c,T,u,d):
    burst(c,"#d4232f","#de434e",T,sp=.03); g=clamp((T-w(863)+.1)/.8); blk(c,"6:58 AM",960,220,150,WHITE,COBALT,p=back(u/.2))
    if g<1:
        with at(c,960,480+900*g*g,1.,.75*g): row(c,-600,-120,1200,"maya_tender","Maya","first one, every morning","+$1",CREAM,1.,240,PINK)
    if g>.4: rgb(c,WHITE,g*.8); c.set_dash([30,24]); c.set_line_width(7); rr(c,360,360,1200,240,44); c.stroke(); c.set_dash([])
@shot
def earth(c,T,u,d):
    night(c,T,"#2b1710","#0e3080",False); z=1-.12*u/d
    with at(c,960,980,z):
        disc(c,0,0,480,INK); disc(c,0,0,466,SKY); c.save(); c.new_path(); c.arc(0,0,466,0,2*PI); c.clip(); rd=random.Random(6); off=T*40
        for k in range(9): x=(k*230-off)%2070-1035; [disc(c,x+rd.uniform(-90,90),rd.uniform(-420,-60),rd.uniform(50,120),LIME) for _ in range(4)]
        disc(c,-150,-150,900,WHITE,.05); c.restore(); bust(c,"herob_smug" if T<w(871) else "herob_sad",0,-430,430)
    n=26
    for k in range(n): q=k*2*PI/n+T*.25; x,y=960+760*math.cos(q),560+470*math.sin(q); y<880 and cloud(c,x,y,.7,T,CC[k%5],sd=k,p=clamp(u*3-k*.03))
    blk(c,"#1",960,190,170,GOLD,PINK,p=P(T,868))
@shot
def lock2(c,T,u,d): lock(c,T,u,[(None,"Muted Contact","every night","+$1",P(T,887))],big=1020+160*smooth(u/d),sh=clamp(1-u/.5))
@shot
def stopped(c,T,u,d):
    burst(c,"#5582eb","#638cee",T,sp=.03); 
    with at(c,960,440,back(u/.2),-.01):
        def face(c):
            K.skin(c,-660,-300,1320,600,"red",56,0); disc(c,-535,-180,88,"#ffd21c"); ava(c,"gran_tender",-535,-180,76,"#fff3b0"); K.wl(c,"Dolores, 71",-425,-150,84,"#ffe92e"); s="What if we all just stopped?"; n=int(len(s)*clamp((T-w(912)+.05)/(w(917)-w(912)+.3))); K.wl(c,s[:min(n,11)],-590,20,118); n>11 and K.wl(c,s[11:n],-590,140,118)
            v=int(4e6*smooth((T-w(917))/.9)); K.heart(c,-545,222,38); K.wl(c,f"{v:,}",-480,250,80,"#fff27a")
        if CAP is not None: slab(c,-660,-300,1320,600,lambda c:(c.translate(660,300),face(c)),rad=56)
        else: face(c)
@shot
def blocked(c,T,u,d):
    burst(c,"#75151b","#0d2f7c",T,sp=.03); N=["pony_angry","teen_bored","gran_suspect","beard_worry","kid_angry","lap_tired","read_tired","boss_suspect","kid2_sad","kid3_angry"]; ks=[(921,"BLOCKED",RED),(924,"MUTED",TANG),(927,"FORGOT",TEAL)]
    for i in range(10):
        x,y=300+(i%5)*330,310+(i//5)*370; m=i%3; g=T>w(ks[m][0])+.05*i; (slab(c,x-125,y-140,250,280,lambda c,i=i,g=g:(K.skin(c,0,0,250,280,K.ROWS[i%6] if not g else 'night',125,i,fr=11,studs=False,edge='#ffd21c' if not g else '#7f93c4'),bust(c,N[i],125,276,240,grey=g)),r=.05*math.sin(T*1.7+i),key=('por',i,g),rad=125) if CAP is not None else ava(c,N[i],x,y,128,CC[i%5],g)); g and stamp(c,ks[m][1],x,y+90,52,clamp((T-w(ks[m][0])-.05*i)/.12),ks[m][2],-.12+.05*(i%4))
@shot
def calendar(c,T,u,d):
    burst(c,"#c0280e","#d52d10",T,sp=.03)
    for i,(m,v,k,q) in enumerate((("MON","$80,000",932,GOLD),("TUE","$900",935,TANG),("WED","$11",938,RED))):
        p=P(T,k)
        if p>0:
            on=T>w(k+1)-.05
            def face(c,m=m,v=v,i=i,on=on):
                K.skin(c,0,0,480,560,("green","orange","crimson")[i],34,(1,0,3)[i],studs=False); K.skin(c,34,34,412,128,"night",28,2,studs=False,fr=6); K.wl(c,m,240,134,108,"#ffe92e","c")
                if on:
                    rd=random.Random(4); [K.bill(c,(110+130*(k%3))+rd.uniform(-14,14),330-52*(k//3)+rd.uniform(-6,6),150,rd.uniform(-.16,.16)) for k in range(9)] if i==0 else [K.bill(c,240+dx,300+dy,200,r_) for dx,dy,r_ in((-40,10,-.12),(36,-24,.10))] if i==1 else [K.coin_(c,240+dx,290+dy,46) for dx,dy in((-62,20),(58,24),(0,-38))]
                    K.wl(c,v,240,498,(112,130,150)[i],"#ffffff","c",420)
            with at(c,400+i*560,470,p,(-.03,.02,-.02)[i]): slab(c,-240,-280,480,560,face,r=.02*math.sin(T*2+i),key=("cal",m,on),rad=30) if CAP is not None else (c.translate(-240,-280),face(c))
@shot
def wifi2(c,T,u,d): stripes(c,"#2f62d9","#63c860",T,sp=8); wifipanel(c,T,u,[("I Can See You",1,GOLD),("Nobody in range",clamp((T-w(963))/.3),"#cfd3e6")],"",""); bust(c,"hero_sad",225,1090,500)
@shot
def c305(c,T,u,d): night(c,T,"#771219","#82151d",False); led(c,"3:05",960,470,480,"#a8f02e",PINK)
@shot
def c306(c,T,u,d): night(c,T,"#771219","#82151d",False); led(c,"3:06",960,470,520,"#a8f02e",PINK)
@shot
def c307(c,T,u,d): p=T>w(1041)-.1; night(c,T,"#771219","#82151d" if not p else "#c22a10",False); led(c,"3:07" if p else "3:06",960,470,560+(30*max(0,1-(T-w(1041))/.3) if p else 0),"#a8f02e",PINK)
K.ORD.update({n:i for L_ in(["Maya","Kid at the bus stop","Greg_","Gym front desk","Door stranger","Best friend","Upstairs neighbor","Guy in line","Jordan_","Nephew","Kid who saw the door"],["Singer superfan","Another superfan","Upstairs neighbor","A guy in Denver"],["The Barista","Guy In Line","Laptop Lady","Small Child"],["The Gym","Jordan","Cabo 2019","Greg","Condo Board","Dentist Reminders","Fantasy League","Brad (Cabo)","Other Brad","Coupon Pizza","Landlord","Book Club","That One Uncle","Ski Trip 2021"]) for i,n in enumerate(L_)}); K.ORD.update({"Upstairs neighbor":0,"Another superfan":1,"Singer superfan":2,"A guy in Denver":3,"Greg":3,"Jordan":1,"Kid who saw the door":3})
NAMES=["The Gym","Jordan","Cabo 2019","Greg","Condo Board","Dentist Reminders","Fantasy League","Brad (Cabo)","Other Brad","Coupon Pizza","Landlord","Book Club","That One Uncle","Ski Trip 2021"]
def mlist(c,T,scroll,marks,q1=CREAM):
    for i in range(46):
        y=300+i*170-scroll
        if -170<y<1500:
            n=NAMES[i] if i<len(NAMES) else ("Group Chat ","Work Thing ","Roommate ","Delivery Guy ")[i%4]+str(i); row(c,430,y,1060,("beard_suspect","lap_smug","teen_bored","boss_suspect","gran_suspect","pony_bored","kid_angry","read_tired")[i%8],n,None,None,(q1,WHITE)[i%2],1.,138,CC[i%5]); m=marks.get(i)
            if m and T>m[0]: stamp(c,m[1],1320,y+70,70,clamp((T-m[0])/.12),m[2],-.08)
def dock(c):
    """clean strip at the bottom of the phone page, so the words said out loud sit on it alone"""
    K.skin(c,-900,1086,3800,600,"blue",1,1,fr=0,studs=False); rgb(c,"#ffd21c"); c.rectangle(-900,1083,3800,9); c.fill()
@shot
def muted(c,T,u,d):
    burst(c,"#1f55e6","#2f66f2",T,sp=.03); n1=w(1063); s=0 if T<w(1059) else 60*smooth((T-w(1059))/.6); s+=170*smooth((T-w(1064)+.4)/.4)+170*smooth((T-w(1067)+.4)/.4)
    mlist(c,T,s,{0:(w(1063),"NO",RED),1:(w(1065) if SL.W[1065][0].lower().startswith("no") else w(1066),"NO",RED),2:(w(1069),"STILL GOING",TANG)}); K.skin(c,-900,-300,3800,525,"blue",1,1,fr=0,studs=False); rgb(c,"#ffd21c"); c.rectangle(-900,221,3800,9); c.fill(); dock(c); blk(c,"MUTED",860,180,140,WHITE,PINK,p=back(u/.2)); blk(c,"46",1260,180,140,GOLD,PINK,p=P(T,1056))
@shot
def bottom(c,T,u,d):
    burst(c,"#1f55e6","#2f66f2",T,sp=.03); q=smooth((T-w(1075))/(w(1081)-w(1075))); s=lerp(400,45*170-140,q)
    if q<1: mlist(c,T,s,{})
    mlist(c,T,45*170-200,{}) if False else None
    p=P(T,1081,off=.05)
    if p>0:
        rgb(c,"#113381",.45); c.paint(); row(c,360,400,1200,None,"...","the first one you ever muted",None,CREAM,p,250,PINK)
@shot
def birds(c,T,u,d):
    burst(c,"#ff8a5c","#ff9a70",T,sp=.03); [birdpic(c,x,y,s,P(T,k),b,r) for x,y,s,k,b,r in((430,330,300,1094,0,-.08),(1000,300,330,1095,1,.05),(1530,370,290,1096,2,.10),(620,700,300,1097,1,.06))]; k=w(1100); 
    for i in range(3): bub(c,"are you eating?" if i<2 else "did you eat",1000+i*60,560+i*120,620,back((T-k-.35*i)/.2),62,(WHITE,LIME,SUN)[i])
def thread(c,T,B,big=1.,cnt=None):
    burst(c,"#ff6420","#ff7a2e",T,sp=.03); ava(c,"mom_tender",300,250,150,TANG); blk(c,"Mom",300,520,130,WHITE,PINK); 
    if cnt: blk(c,f"{cnt}",300,700,170,GOLD,PINK); lab(c,"messages",300,770,56,CREAM)
@shot
def messages(c,T,u,d):
    n=int(212*smooth((T-w(1108)+.1)/(w(1113)-w(1108)+.3))); thread(c,T,0,cnt=max(1,n)); s=smooth((T-w(1123)+.3)/.4)*330
    c.save(); c.rectangle(560,0,1360,H); c.clip(); c.translate(0,-s); birdpic(c,860,250,330,P(T,1114)*(1-smooth(clamp(s/330*1.5))),1,-.03); bub(c,"This bird looks like you.",680,470,980,P(T,1114,off=.15),80); bub(c,"Are you eating?",680,660,640,P(T,1119),80,SUN); bub(c,"",680,850,1080,P(T,1122),80,WHITE,lines=["It's cold there.","Wear the ugly jacket."]); c.restore()
@shot
def knees(c,T,u,d):
    thread(c,T,0,cnt=212); bub(c,"I saw the video with the goose.",620,300,1160,P(T,1129),84); bub(c,"Are your knees okay?",620,540,1000,P(T,1136),100,LIME)
@shot
def lastmsg(c,T,u,d):
    night(c,T,"#0f2f7a","#ed6249"); K.city(c,-60,1980,1330,3.0); ava(c,"mom_tender",960,220,150,TANG); lab(c,"tonight, 3:07 AM",960,450,60,CREAM); bub(c,"No need to answer.",430,500,1060,P(T,1159),100); bub(c,"Just thinking about you.",430,700,1060,P(T,1163),100,SUN)
@shot
def everynight(c,T,u,d):
    night(c,T,"#77131a","#3a6ce0",False); n=int(29*smooth((T-w(1187)+.3)/(1.1))); 
    for i in range(29): x,y=270+(i%10)*153,330+(i//10)*190; x+=(76 if i>=20 else 0); on=i<n; CAP.append(("m",)+dev(c,x,y)[:2]+(58,on,clamp((T-w(1187)+.3-1.1*i/29)/.35))) if CAP is not None else (disc(c,x,y,62,INK),disc(c,x,y,55,GOLD if on else "#0e2f7c"))
    blk(c,"29 YEARS",960,190,170,WHITE,PINK,p=P(T,1188))
@shot
def sorryohio(c,T,u,d):
    burst(c,"#618cef","#618cef",T,sp=.05); rgb(c,LIME); c.rectangle(0,860,W,220); c.fill(); [box(c,x,700,50,260,6,"#a92b14",6,0) for x in(480,1390)]
    with at(c,960,420,back(u/.2)): box(c,-640,-290,1280,600,30,PINK); lab(c,"SORRY, OHIO.",-590,30,150,WHITE,F.HEAD,anchor="l",fit=700,b=False); lab(c,"You seem nice.",-585,130,76,SUN,anchor="l"); ohio(c,390,0,205,1,LIME)
@shot
def hey(c,T,u,d):
    burst(c,"#2f9bff","#4aa9ff",T,sp=.04); bub(c,"Hey.",1500,280,430,P(T,1222),130,LIME,True); p=P(T,1223); row(c,360,600,1200,"read_happy","Best Friend","typing...","+$1",CREAM,p,220,AQUA)
@shot
def walk(c,T,u,d): pass
@shot
def gapreal(c,T,u,d):
    burst(c,GRAPE,"#1751d6",T,sp=.04); G=[(1246,"friends","pony_happy","read_happy"),(1248,"couples","maya_tender","teen_happy"),(1251,"total strangers","gran_tender","beard_suspect")]
    if T<w(1245)-.2: cloud(c,960,470,4.2,T,WHITE,None,p=back(u/.2),tail=False); blk(c,"THE THOUGHT GAP",960,470,140,GOLD,PINK,p=back(u/.2)); blk(c,"IS REAL",960,620,140,WHITE,COBALT,p=P(T,1242))
    else:
        for i,(k,s,a,b) in enumerate(G):
            p=P(T,k); x=340+i*620
            if p>0: 
                with at(c,x,520,p): box(c,-280,-300,560,580,60,CC[i*2]); c.save(); rr(c,-280,-300,560,580,60); c.clip(); bust(c,a,-125,300,330); bust(c,b,130,300,330,flip=True); c.restore(); cloud(c,-120,-130,.8,T,WHITE,None,lambda c:bust(c,b,2,30,90),flip=True); cloud(c,130,-150,.8,T,WHITE,None,lambda c:bust(c,a,2,30,90)); blk(c,s,0,-330,72,WHITE,PINK,fit=520)
@shot
def goosefinal(c,T,u,d):
    g=SL.X["goosebuzz"]; lock(c,T,u,[("goose_x","The Goose","just now","+$1",back((T-g)/.22))],tm="9:41",big=1040,x=960-330*smooth((T-g-.7)/.3),sh=clamp(1-(T-g)/.6) if T>g else 0); p=back((T-g-.8)/.25); p>0 and bust(c,"goose_x",1430,1080+500*(1-p),900)
@shot
def endcard(c,T,u,d):
    burst(c,PINK,"#ff5a2a",T); half(c,SUN,T); blk(c,"WHO DID YOU THINK OF?",960,190,130,WHITE,COBALT,p=back(u/.25),fit=1700); blk(c,"GO TELL THEM",960,320,96,GOLD,GRAPE,p=back((u-.3)/.25)); p=back((u-.6)/.3)
    for x,s in((420,"WATCH NEXT"),(1500,"WATCH NEXT")):
        with at(c,x,680,p): box(c,-330,-186,660,372,40,"#0f2f7a"); lab(c,s,0,-215,54,WHITE,F.HEAD,b=False)
    with at(c,960,680,p*(1+.03*math.sin(T*6))): disc(c,6,12,146,INK); disc(c,0,0,142,INK); disc(c,0,0,130,AQUA); lab(c,"SUBSCRIBE",0,-165,50,WHITE,F.HEAD,b=False)
    bust(c,"herob_grin",960,1090,250); bust(c,"goose_x",1180,1090,250)
# ---------------------------------------------------------------- overlays on 3D shots: f(c,T,u,d,h) h=heads
O={}
def overlay(n):
    def f(c,T,u,d,h):
        global CAP
        CAP=[]
        try: D[n](c,T,u,d)
        finally: CAP=None
    return f
for _n in SL.CAST: O[_n]=overlay(_n)
def _earth(c,T,u,d,h):
    for k in range(18): q=k*2*PI/18+T*.25; x,y=960+780*math.cos(q),500+420*math.sin(q); y<820 and abs(x-960)>260 and cloud(c,x,y,.75,T,sd=k,p=clamp(u*3-k*.03))
O["earth"]=_earth
def _end(c,T,u,d,h):
    with at(c,960,195,back(u/.25)): K.skin(c,-900,-155,1800,320,"blue",60,3,ink=9)
    blk(c,"WHO DID YOU THINK OF?",960,190,130,WHITE,COBALT,p=back(u/.25),fit=1700); blk(c,"GO TELL THEM",960,320,96,GOLD,GRAPE,p=back((u-.3)/.25)); p=back((u-.6)/.3)
    for x in(400,1520):
        with at(c,x,700,p): K.skin(c,-340,-196,680,392,"night",44,3,ink=8); blk(c,"WATCH NEXT",0,-222,64,GOLD)
O["endcard"]=_end
def _rules(c,T,u,d,h): p=P(T,67); "teen" in h and p>0 and cloud(c,h["teen"][0]+h["teen"][2]+140,h["teen"][1]-h["teen"][2]-30,1.35,T,WHITE,None,lambda c:bust(c,"hero_flat",2,34,96),p=p)
O["rules"]=_rules
def _gapr(c,T,u,d,h):
    if T>w(1245)-.2: [n in h and T>w(k) and cloud(c,h[n][0],h[n][1]-h[n][2]-60,.8,T,WHITE,None,lambda c,o=o:bust(c,o,2,30,90),p=P(T,k,off=.25),flip=f) for n,o,k,f in(("pony","read_happy",1246,1),("read","pony_happy",1246,0),("maya","teen_happy",1248,1),("teen","maya_tender",1248,0),("gran","beard_suspect",1251,1),("beard","gran_tender",1251,0))]
O["gapreal"]=_gapr

O['night2']=lambda c,T,u,d,h: row(c,70,70,900,None,'Muted Contact','again','+$1',CREAM,P(T,373),190,PINK)
def ov(*n):
    def g(f): [O.__setitem__(k,f) for k in n]; return f
    return g
def hc(c,h,n,T,t0,k=1.1,**kw):
    if n in h and T>t0: x,y,r=h[n]; x=min(x,1290) if y-r-70*k<230 and x>1290 else x; cloud(c,clamp(x,120,1800),clamp(y-r-70*k,95*k,900),k,T,p=back((T-t0)/.2),sd=len(n),**kw)
def SD(n,dx,dy,k,i=None,**kw):
    """a bubble beside the head instead of on it"""
    return lambda c,T,u,d,h: n in h and T>(T-u+.15 if i is None else w(i)) and cloud(c,h[n][0]+dx,max(105*k,h[n][1]+dy),k,T,p=back((T-(T-u+.15 if i is None else w(i)))/.2),flip=dx<0,**kw)
def H_(*l,i=None,gap=.12,k=1.1,**kw): return lambda c,T,u,d,h:[hc(c,h,n,T,(T-u+.15 if i is None else w(i))+gap*j,k,**{"q":CC[j%5],**kw}) for j,n in enumerate(l)]
O.update(doorcrowd=H_("teen","gran","boss","kid","pony",i=117,gap=.08),stranger=SD("teen",-600,-190,1.6),awake=lambda c,T,u,d,h:cloud(c,620,240,1.7,T,CC[1],p=P(T,137)),noteread=SD("pony",-400,-60,1.4,496),strut=H_("gran",gap=.25),truck=H_("kid","kid2","kid3",i=811,gap=.15,k=1.),
    goosethinks=lambda c,T,u,d,h:"goose" in h and T>w(644) and cloud(c,min(1560,h["goose"][0]+600),430,1.9,T,p=back((T-w(644))/.2)),boredcrowd=None,angry=H_("boss","beard","gran",gap=.1,k=1.),rematch=H_("kid",i=698,k=.8),twogeese=None,quit=None,meanpost=None,likers=H_("pony",gap=.2),walkers=None,
    onlythem=SD("lap",430,-150,1.9,label=None,fn=lambda c:bust(c,"pony_happy",2,34,96)),never=SD("mom",430,-150,1.9,label=None,fn=lambda c:bust(c,"hero_flat",2,34,96)),minds=None)
@ov("minds")
def _(c,T,u,d,h): [hc(c,h,n,T,T-u+.6+.25*j,1.25,q=WHITE,label=None,fn=lambda c:bust(c,"hero_flat",2,34,96)) for j,n in enumerate(("gran","beard","read","pony"))]
@ov("walkers")
def _(c,T,u,d,h):
    for n,b in(("pony","gran_tender"),("beard","read_happy"),("gran","kid_happy"),("lap","maya_happy")): hc(c,h,n,T,T-u+.5,.95,q=WHITE,label=None,fn=lambda c,b=b:bust(c,b,2,34,96))
@ov("gregpeek")
def _(c,T,u,d,h):
    if "boss" in h: x,y,r=h["boss"]; k=int(19*smooth((T-w(168)+.5)/.9)); cloud(c,min(x+60,1700),max(150,y-r-120),1.7,T,CC[0],f"×{max(1,k)}",p=back((u-.5)/.2))
@ov("neighbors")
def _(c,T,u,d,h):
    n=int(31*clamp((T-w(445)+.05)/(w(448)-w(445)+.2))); rd=random.Random(12); sp_=[(x,y) for j,y in enumerate((100,245,390,535,680)) for x in range(110+(52 if j%2 else 0),1880,207) if not(abs(x-960)<440 and 200<y<460) and not(x>1430 and y<200) and not(abs(x-960)<190 and y>500)]; rd.shuffle(sp_); [cloud(c,*sp_[k],.64,T,CC[k%5],sd=k) for k in range(min(n,len(sp_)))]; blk(c,f"×{max(1,n)}",960,400,230,GOLD,PINK,r=-.03)
@ov("fight")
def _(c,T,u,d,h):
    f=SL.X["fight1"]-.2
    if T<f+.6:
        rgb(c,WHITE,.95); c.set_line_width(10); [(c.move_to(x+sx*130,y),c.line_to(x,y),c.line_to(x,y+sy*110),c.stroke()) for x,y,sx,sy in((70,60,1,1),(1850,60,-1,1),(70,1020,1,-1),(1850,1020,-1,-1))]; int(T*2)%2 and disc(c,130,120,24,RED); text(c,"REC",170,141,62,WHITE,anchor="l",ow=10); text(c,f"0:{min(11,1+int(u/(f-(T-u))*11)):02d}",400,141,62,WHITE,anchor="l",ow=10)
@ov("buzz")
def _(c,T,u,d,h): [cloud(c,960+(1 if k%2 else -1)*(470+260*((k*.37)%1)),900-1000*q,.95*math.sin(PI*q)**.5*(clamp((640-1000*q)/90) if k%2 else 1),T,CC[k%5],sd=k) for k in range(12) for q in[((T*.7+k/12)%1)] if T<SL.X["fall"]+.6]; T>SL.X["fall"] and blk(c,"THUD",1350,820,170,WHITE,PINK,p=back((T-SL.X["fall"])/.15),r=.08)
def rain(c,T,n,a=1.,face=False): [coin(c,(lambda x:x if not face else x*.62 if x<960 else 1325+(x-960)*.62)((k*331+40)%1920),((k*197+T*(520+60*(k%5)))%1300)-100,24+9*(k%4),math.cos(T*(5+k%3)+k)) for k in range(n)]
@ov("ninemil")
def _(c,T,u,d,h): rain(c,T,46,face=True); blk(c,"$9,000,000",960,862,200,GOLD,PINK,p=P(T,585),r=-.02)
@ov("eleven")
def _(c,T,u,d,h): blk(c,"11 BATHROOMS",960,190,140,GOLD,PINK,p=P(T,681),r=-.02)
@ov("showerthink")
def _(c,T,u,d,h):
    n=int((T-w(787)+.3)*5) if T>w(787)-.3 else 0; [cloud(c,(300,1640,420,1520,250,1710,390,1500)[k%8],(330,330,560,545,780,740,130,950)[k%8],1.15,T,CC[k%5],sd=k) for k in range(min(n,8))]
@ov("sleep307","backsleep")
def _(c,T,u,d,h):
    if h and (T-u)>0:
        x=1150; [glyphs(c,"Z",x+60*k+30*math.sin(T*1.5+k),420-90*k-20*((T*.6)%1),(80,115,160)[k],(.45,.75,1),a=.9*clamp(1.5-abs(((T*.7+k*.3)%1.6)-.8))) for k in range(3) if u<d*(.7 if d>2.3 else 1)]
@ov("quit")
def _(c,T,u,d,h):
    t0=SL.X["trumpet"]
    if t0<T<t0+1.3: [blk(c,"TOOT",x+20*math.sin(T*40),y,z,GOLD,PINK,p=back((T-t0-.1*k)/.15),r=r) for k,(x,y,z,r) in enumerate(((360,330,150,-.15),(1600,470,170,.12),(1560,690,120,.06)))]
@ov("whowas")
def _(c,T,u,d,h): pass
@ov("gregmad")
def _(c,T,u,d,h): k=int(900*smooth(u/1.6)); blk(c,f"×{max(1,k)}",335,270,170,GOLD,PINK,r=-.03); [cloud(c,(230,1660,360,1590)[j],(470,400,730,690)[j],1.2,T,CC[j],sd=j,p=back((u-.15*j)/.2)) for j in range(4)]
# ---------------------------------------------------------------- the money counter
n0=5+len(F.POPS); E=[(0,n0),(w(117),n0+11,.3),(w(132),n0+12),(w(138),n0+13),(w(168),n0+32,.8),(w(327),n0+71),(w(373),n0+72),(w(381),n0+73),(w(417),n0+973,1.2),(w(445),n0+1004,.8),(w(471),n0+1013,.8),(w(496),n0+1125,.5),(w(502),12480,2.),(w(563),41200,2.),(w(573),9041200,2.4),(w(607),11486300,2.5),(w(616),8214900,.6),(w(633),7630200,.5),(w(640),7101400,.4),(w(644),7101401),(w(674),7142001,.6),(w(678),641300,.5),(w(698),681300,.5),(w(705),693300,.4),(w(729),3693300,1.),(w(790),4120000,1.5),(w(809),9400000,1.),(w(819),20000000,.4),(w(821),80000000,.4),(w(823),200000000,.4),(w(870),238900000,3.),(w(887),238900001),(w(896),239919088,1.5),(w(933),239999088,.4),(w(936),239999988,.3),(w(939),239999999,.3),(w(1042),240000000)]
def money(T):
    v=0
    for i,e in enumerate(E):
        if T<e[0]: break
        dl=e[2] if len(e)>2 else .12; v=lerp(E[i-1][1] if i else e[1],e[1],smooth((T-e[0])/dl))
    return round(v)
HIT=[e[0] for e in E[1:]]
OFF={"eleven","rules","doorcrowd" if 0 else "x","millions","falling","endcard","goosefinal","threemil","ninemil","viral","calendar","six1","paycheck","jordan","salary","earth","lock1","lock2","cabo","wifi2","wifi","who","why","everynight","sorryohio","hey","lovehate","stopped","dentist"}
def counter(c,T,name):
    if name in OFF or T>w(1043)-.02: return
    v=money(T); s=f"{v:,}"; k=.80*min(1.,7.5/max(6.,len(s)+1.5)); font(c,F.HEAD,124); wd=(c.text_extents(s).x_advance+148)*k; dn=any(0<=T-e[0]<.6 and i and e[1]<E[i-1][1] for i,e in enumerate(E)); up=any(0<=T-t<.6 for t in HIT) and not dn
    b=F.bump(T,HIT,.25); q=RED if dn else GREEN if up else WHITE
    if SP:
        with at(c,1880-wd/2,104,k*(1+.18*b),-.035-.05*b): x0=-(wd/k)/2; coin(c,x0+58,-4,66,F.spin(T,HIT) if any(0<=T-t<.45 for t in HIT) else math.cos(.45*math.sin(T*1.6))); glyphs(c,s,x0+146,40,124,q,1.,"l")
        return
    badge(c,1880-wd/2,104,k,s,F.bump(T,HIT,.25),RED if dn else GREEN if up else WHITE,spin=F.spin(T,HIT))
# ---------------------------------------------------------------- captions
CH=[]
SPK=dict(g1="Hey... you.",g2="Who was that?",y2="I own you now.",m2="Name for the order?",mo1="Are you eating?",y3="Mom. Why are you always awake at 3:07?",mo2="That's the minute you were born, honey. I always wake up.")
MON={"dollar","dollars","million","salary","money","thousand","hundred"}
def chunks(ws,col=None):
    cur=[]; out=[]
    for i,x in enumerate(ws):
        cur.append(x); s=" ".join(q[0] for q in cur)
        if len(cur)==3 or len(s)>15 or x[0][-1] in ".,?!:" or i==len(ws)-1: out.append([cur,col]); cur=[]
    return out
CH=chunks([x for x in SL.W if x[1]>SL.TL["cafe_end"]-.2])
for k,s in SPK.items():
    a,b=SL.SAY[k]; q=s.split(); tot=sum(len(x)+1 for x in q); t=a; ws=[]
    for x in q: dl=(b-a)*(len(x)+1)/tot; ws.append([x,t,t+dl]); t+=dl
    CH+=chunks(ws,AQUA)
CH.sort(key=lambda q:q[0][0][1])
for i,q in enumerate(CH):
    e=q[0][-1][2]+.16
    if i+1<len(CH): n=CH[i+1][0][0][1]; e=n-.01 if n-q[0][-1][2]<.35 else min(e,n-.01)
    q.append(e)
MUTE=[(w(912)-.05,w(918)-.1),(w(1114)-.05,w(1140)-.1),(w(1159)-.05,w(1167)-.1),(w(1222)-.05,w(1223)-.05),(w(303)-.05,w(305)-.1)]
PHONE=[(a/30,b/30) for a,b,p,n in SL.SH if n in("muted","bottom","birds","messages","knees","lastmsg","hey")]
def captions(c,T):
    """big, bouncy 3D words like the cafe's; the word being spoken lights up. The quiet ending stays calm."""
    if any(a<=T<b for a,b in MUTE): return
    for ws,col,end in CH:
        if ws[0][1]-.03<=T<end:
            calm=T>w(1000); u=(T-ws[0][1]+.03)/(.13 if not calm else .22); p=F.back(u,1.5 if not calm else .4); z=.80+.20*p if not calm else .94+.06*p
            size=84; F.font(c,F.HEAD,size); sp=24; wd=[c.text_extents(q[0]).x_advance for q in ws]; tot=sum(wd)+sp*(len(ws)-1); z*=min(1.,1640/tot)
            ph=next((1 for a_,b_ in PHONE if a_<=T<b_),0); z*=min(1.,1180/(tot*z)) if ph else 1.; c.save(); c.translate(660 if ph else W/2,992); calm or c.rotate((-.016,.013,-.009,.017)[int(ws[0][1]*10)%4]); c.scale(z,z); x=-tot/2
            on_=max((i for i,q in enumerate(ws) if q[1]-.03<=T),default=0)
            for i,(q,d) in enumerate(zip(ws,wd)):
                m=q[0].lower().strip(".,?!:") in MON
                F.extrude(c,q[0],x,0,size,CAPM if m else CAPN if i==on_ else (1,1,1),CAPS2 if m else CAPS,7,17); x+=d+sp
            c.restore(); return
CAPN,CAPM,CAPS,CAPS2=(1.,.86,.10),(.36,.95,.22),(.05,.22,.72),(.02,.36,.10)
