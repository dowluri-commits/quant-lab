"""the former drawn screens, now inside the 3D places: jumbotron, television, projector, clocks. plus moving backdrops (plates)"""
import math, bpy, numpy as np, cairo
from world import *
import world as Q, amb
s=lambda t,a,b: smooth((t-a)/(b-a))
_S={}
def screen(name,t,d,pos,w,frame="jumbo",art=None):
    """a lit screen in the scene that plays the drawn animation"""
    import g2d, shots_now
    W_,H_=1280,720
    if frame not in _S:
        im=bpy.data.images.new("scr_"+frame,W_,H_,alpha=False); im.colorspace_settings.name="sRGB"; mt=mat("scrm_"+frame,tex=im,emit=1.0); h=w*9/16; o=[quad_obj("scr_"+frame,w,h,mt)]; b=.10 if frame=="jumbo" else .07
        def add(n,vf,m_,ink=.008): o.append(T.add(n+frame,T.to_mesh(n+frame,vf,False),m_,None,ink))
        fr=dict(jumbo=m("jf","#0f2f34"),tv=m("gold","#ffc21a",spec=.6,rough=.25),proj=m("pf","#fff0d0"))[frame]
        add("bz",T.join([rbox((w+2*b,.14,b),(0,.06,z*(h/2+b/2)),.02) for z in(-1,1)]+[rbox((b,.14,h),(x*(w/2+b/2),.06,0),.02) for x in(-1,1)]+[rbox((w+b,.06,h+b),(0,.12,0),.0)]),fr)
        if frame=="jumbo":
            add("leg",T.join([rbox((.18,.18,4.),(x*w*.36,.22,-h/2-1.9),.02) for x in(-1,1)]+[rbox((w*.72,.08,.08),(0,.22,-h/2-.5-.0),.01)]),m("lampp","#0f7f8c"))
            n=int((w+.2)/.21); q=[E(.036,(-w/2-.04+i*(w+.08)/n,-.03,z*(h/2+b/2)),10,7) for i in range(n+1) for z in(-1,1)]+[E(.036,(x*(w/2+b/2),-.03,-h/2+.2+j*.21),10,7) for j in range(int(h/.21)) for x in(-1,1)]
            o.append(T.add("bl0"+frame,T.to_mesh("bl0"+frame,T.join(q[::2]),True),m("bulbA","#ffe14d",emit=2.2),None,0)); o.append(T.add("bl1"+frame,T.to_mesh("bl1"+frame,T.join(q[1::2]),True),m("bulbB","#ff5fa8",emit=1.9),None,0))
        if frame=="tv": add("cab",T.join([rbox((w*1.05,.5,.46),(0,.15,-h/2-.38),.04)]),m("sofa","#088ecc")); add("cabk",T.join([E((.04,.03,.04),(x,-.12,-h/2-.38),10,7) for x in(-.9,-.3,.3,.9)]),fr,0)
        if frame=="proj": add("rol",T.join([TU([(-w/2-.12,.06,h/2+.13),(w/2+.12,.06,h/2+.13)],.07,14)]),m("oleg","#c2185b")); add("std",T.join([rbox((.06,.06,3.),(x*w*.4,.2,-h/2-1.3),.01) for x in(-1,1)]),m("oleg","#c2185b"))
        G["scr_"+frame]=o; _S[frame]=(im,o)
    im,o=_S[frame]
    for q in o: q.hide_render=False; q.location=pos
    if frame=="jumbo": k=int(t*5)%2; o[-2].scale=(1,1,1) if k else (.001,)*3; o[-1].scale=(.001,)*3 if k else (1,1,1)
    c0=cairo.ImageSurface(cairo.FORMAT_RGB24,W_,H_); c=cairo.Context(c0); c.scale(W_/1920,H_/1080); tt=shots_now.NOW[0]; g2d.PLATE=None
    if art: art(c,g2d,tt,t,d)
    else: g2d.D[name](c,tt,t,d)
    c0.flush(); a=np.frombuffer(c0.get_data(),np.uint8).reshape(H_,W_,4)[::-1].astype(np.float32)/255; b=np.empty_like(a); b[...,0],b[...,1],b[...,2],b[...,3]=a[...,2],a[...,1],a[...,0],1.; im.pixels.foreach_set(b.ravel()); im.update()
def watchers(l,t,f="calm"):
    for i,(n,x,y,a) in enumerate(l): P(n,x,y,180+(8*x),a,f,t+i*.7,head=(6*wob(t,i+3,.4),-10,0),z=.02*abs(math.sin(t*5+i)) if a=="up" else 0)
def jumbo(name,l=None,lt="gold",art=None,push=.75):
    def f(t,d):
        import shots as X
        light(lt); on("day" if lt!="night" else "night","deco"); screen(name,t,d,(0,.95,2.42),4.5,"jumbo",art); watchers(l or [("teen",-1.55,-1.0,"rest"),("gran",1.05,-1.15,"rest"),("kid",1.75,-.9,"rest"),("beard",-2.25,-.6,"rest")],t); u=t/d; cam((-.55,-5.4,1.45),(0,.9,2.22),37,u,(.35,-4.9,1.6),t=t)
    return f
def tv(name,l=None,lt="indoor",a="rest"):
    def f(t,d): light(lt); screen(name,t,d,(0,1.55,1.92),3.3,"tv"); watchers(l or [("hero",-1.15,-.75,a)],t); G_goose(t) if l is None else None; cam((.35,-3.9,1.55),(0,1.5,1.82),40,t/d,(.05,-3.5,1.65),t=t)
    return f
def G_goose(t): pass
def proj(name,who="lap",f_="calm",a="point"):
    def f(t,d): light("indoor"); screen(name,t,d,(-.25,.80,1.92),2.9,"proj"); P(who,1.62,.35,-24,"rest",f_,t,a2=a,p=back((t-.25)/.25) if t>.25 else 0.,look=(-.4,0),head=(-10,0,0)); watchers([(("hero" if who!="hero" else "pony"),-1.35,-1.25,"rest")],t); cam((.35,-3.9,1.5),(.08,.8,1.80),38,t/d,(.12,-3.5,1.6),t=t)
    return f
def sorry(c,g,T_,u,d): c.scale(1920/1290,1080/726); c.translate(-315,-57); g.D["sorryohio"](c,T_,max(u,.6),d)
def bclock(a,b=None,at_=0.):
    def f(t,d): light("night"); on("clock","ck"+(b if b and t>at_ else a),"lampon","pillow","blanket"); k=.03*max(0,1-(t-at_)/.3)*(t>at_) if b else 0; cam((-1.62,-.62,.86),(-1.86,.55,.68),46,t/d,(-1.80,-.42,.76),t=t,shake=k*.3)
    return f
def cuckoo(t,out=0.):
    on("wclock","pend"); o=G["pend"][0]; o.matrix_world=Matrix.Translation((-.45,1.30,1.89))@Matrix.Rotation(.30*math.sin(t*PI*1.4),4,"Y")
    if out>0:
        on("goosepop"); [setattr(q,"matrix_world",Matrix.Translation((-.45,1.30-.17*out,2.275+.010*math.sin(t*20)*out))@Matrix.Rotation(.10*math.sin(t*9),4,"Z")) for q in G["goosepop"]]
def wclock(a,b=None,at_=0.):
    def f(t,d):
        import shotlist as SL, shots_now; T_=shots_now.NOW[0]; t0=SL.w(1041)-.1; p=b and T_>t0; light("cold" if not p else "glow"); on("ck"+(b if p else a)); cuckoo(T_,clamp(back((T_-t0)/.18)) if p else 0.); k=dict(zip(("3:05","3:06"),((-1.15,-.55,1.72),(.45,-.50,1.62)))).get(a) if not b else (-.62,-.75,1.88)
        cam(k,(-.45,1.3,2.06),38,t/d,(lerp(k[0],-.45,.35),k[1]+.42,k[2]+.08),t=t,shake=.014*max(0,1-(T_-t0)/.4) if p else 0)
    return f
HOSTS=dict(viral=jumbo("viral"),millions=jumbo("millions",[("hero",-.9,-1.2,"up"),("pony",1.35,-1.0,"up"),("teen",-2.0,-.7,"up"),("read",2.3,-.6,"up")]),sorryohio=jumbo("sorryohio",[("read",-1.5,-1.1,"rest"),("kid",.75,-1.25,"rest")],"day",sorry),
 lasagna=tv("lasagna"),falling=tv("falling",a="cheeks"),threemil=tv("threemil",a="up"),pizza=tv("pizza",[("beard",-1.2,-.7,"up"),("gran",1.3,-.8,"rest")]),ohio=tv("ohio",[("pony",-1.2,-.7,"cheeks"),("kid",1.3,-.8,"up")]),
 six1=proj("six1"),six2=proj("six2","read","happy"),salary=proj("salary","read","grin"),paycheck=proj("paycheck","boss","worry","cheeks"),
 night2=lambda t,d: bclock("3:06","3:07",d*.22)(t,d),c305=wclock("3:05"),c306=wclock("3:06"),c307=wclock("3:06","3:07"))
# ---- moving backdrops, rendered small and softly out of focus. t runs 0..8
def walk(n,x0,x1,y,t,f="calm",d=8.): P(n,lerp(x0,x1,t/d),y,75 if x1>x0 else -75,"rest",f,t,z=.025*abs(math.sin(t*7+x0)),lean=(0,2.5*math.sin(t*7+x0)))
def pst(t): light("gold"); on("day","deco"); walk("teen",-2.6,1.2,.2,t); walk("gran",2.6,-.2,.7,t); walk("beard",1.4,-2.6,-.2,t); cam((-.7,-3.9,1.6),(0,.6,1.75),27,t/8,(.6,-3.7,1.6),t=t)
def psn(t): light("night"); on("night","deco"); walk("teen",-2.2,1.4,.4,t); cam((.8,-4.4,1.6),(0,.6,2.2),25,t/8,(-.6,-4.1,1.7),t=t)
def ppk(t): light("gold"); on("day"); gooseP("goose",lerp(1.9,.2,t/8),.7,-85,False,t); walk("pony",-2.6,1.2,1.0,t,"happy"); walk("kid",3.0,-.6,1.3,t,"happy"); cam((-.6,-4.4,1.7),(0,.8,1.5),26,t/8,(.6,-4.2,1.6),t=t)
def pof(t): light("indoor"); walk("lap",-2.4,-.4,1.9,t); walk("pony",2.6,.6,2.2,t); cam((-.7,-3.4,1.8),(0,1.2,1.5),25,t/8,(.6,-3.2,1.7),t=t)
def pbd(t): light("night"); on("lampon","clock","ck3:06","blanket","pillow"); cam((1.5,-2.6,1.9),(-.5,.9,1.15),24,t/8,(.7,-2.4,1.7),t=t)
def pma(t): light("party",t); on("party"); [P(n,x,y,yaw,"up","grin",t*1.3+i,z=.05*abs(math.sin(t*6+i))) for i,(n,x,y,yaw) in enumerate((("pony",-1.9,1.2,15),("teen",1.8,1.3,-15),("read",.4,1.5,0),("kid",-.8,1.4,0)))]; cam((-.7,-4.0,1.7),(0,1.6,1.9),23,t/8,(.7,-3.7,1.8),t=t)
def pmc(t): light("cold"); on("sofa"); cam((.9,-4.2,1.6),(0,1.6,2.0),22,t/8,(-.7,-3.9,1.8),t=t)
def pbt(t): light("glow"); cam((.7,-2.8,1.6),(0,.8,1.3),25,t/8,(-.5,-2.6,1.5),t=t)
def pmm(t): light("warm"); on("deco"); cam((-.7,-2.8,1.7),(0,1.2,1.5),25,t/8,(.6,-2.6,1.6),t=t)
PLATES=dict(street=dict(st=pst,sn=psn),park=dict(pk=ppk),office=dict(of=pof),bedroom=dict(bd=pbd),mansion=dict(ma=pma,mc=pmc),bathroom=dict(bt=pbt),mom=dict(mm=pmm))
