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
        fr=dict(jumbo=m("jf","#2b1710"),tv=m("gold","#ffc21a",spec=.6,rough=.25),proj=m("pf","#fff0d0"))[frame]
        add("bz",T.join([rbox((w+2*b,.14,b),(0,.06,z*(h/2+b/2)),.02) for z in(-1,1)]+[rbox((b,.14,h),(x*(w/2+b/2),.06,0),.02) for x in(-1,1)]+[rbox((w+b,.06,h+b),(0,.12,0),.0)]),fr)
        if frame=="jumbo":
            add("leg",T.join([rbox((.18,.18,4.),(x*w*.36,.22,-h/2-1.9),.02) for x in(-1,1)]+[rbox((w*.72,.08,.08),(0,.22,-h/2-.5-.0),.01)]),m("lampp","#133c9b"))
            n=int((w+.2)/.21); q=[E(.036,(-w/2-.04+i*(w+.08)/n,-.03,z*(h/2+b/2)),10,7) for i in range(n+1) for z in(-1,1)]+[E(.036,(x*(w/2+b/2),-.03,-h/2+.2+j*.21),10,7) for j in range(int(h/.21)) for x in(-1,1)]
            o.append(T.add("bl0"+frame,T.to_mesh("bl0"+frame,T.join(q[::2]),True),m("bulbA","#ffe14d",emit=2.2),None,0)); o.append(T.add("bl1"+frame,T.to_mesh("bl1"+frame,T.join(q[1::2]),True),m("bulbB","#f7715a",emit=1.9),None,0))
        if frame=="tv": add("cab",T.join([rbox((w*1.05,.5,.46),(0,.15,-h/2-.38),.04)]),m("sofa","#1751d6")); add("cabk",T.join([E((.04,.03,.04),(x,-.12,-h/2-.38),10,7) for x in(-.9,-.3,.3,.9)]),fr,0)
        if frame=="proj": add("rol",T.join([TU([(-w/2-.12,.06,h/2+.13),(w/2+.12,.06,h/2+.13)],.07,14)]),m("oleg","#e33112")); add("std",T.join([rbox((.06,.06,3.),(x*w*.4,.2,-h/2-1.3),.01) for x in(-1,1)]),m("oleg","#e33112"))
        G["scr_"+frame]=o; _S[frame]=(im,o)
    im,o=_S[frame]
    for q in o: q.hide_render=False; q.location=pos
    if frame=="jumbo": k=int(t*5)%2; o[-2].scale=(1,1,1) if k else (.001,)*3; o[-1].scale=(.001,)*3 if k else (1,1,1)
    if MO.MODE=="rec": return                                # the pre-pass only needs the acting
    c0=cairo.ImageSurface(cairo.FORMAT_RGB24,W_,H_); c=cairo.Context(c0); c.scale(W_/1920,H_/1080); tt=shots_now.NOW[0]; g2d.PLATE=None; g2d.NOWT=tt; g2d.SP=True
    if art: art(c,g2d,tt,t,d)
    else: g2d.WALL=dict(salary=("office","#ff3a1c",.58),falling=("party","#0d3fd0",.62)).get(name); g2d.D[name](c,tt,t,d); g2d.WALL=None
    g2d.SP=False; c0.flush(); a=np.frombuffer(c0.get_data(),np.uint8).reshape(H_,W_,4)[::-1].astype(np.float32)/255; b=np.empty_like(a); b[...,0],b[...,1],b[...,2],b[...,3]=a[...,2],a[...,1],a[...,0],1.; im.pixels.foreach_set(b.ravel()); im.update()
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
# ================================================================ drawn blocks as real objects
import os
H="hero"; FPX=40/36*1920; SKIN="#f3b08a"; _O={}; _N=[0]; YAW=dict(b=0)
def _hide(o): G.setdefault("h2",[]).append(o)
def rprism(w,h,r,th,n=8):
    """rounded slab, front at y=0 facing the camera. returns verts, faces, uv of the front"""
    r=min(r,w/2-.001,h/2-.001); q=[(sx*(w/2-r)+r*math.cos(a0+PI/2*k/n),sz*(h/2-r)+r*math.sin(a0+PI/2*k/n)) for sx,sz,a0 in((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,PI*1.5)) for k in range(n+1)]; N=len(q)
    V=[(x,0,z) for x,z in q]+[(x,th,z) for x,z in q]; Fc=[tuple(range(N))[::1],tuple(range(2*N-1,N-1,-1))]+[(i,N+i,N+(i+1)%N,(i+1)%N) for i in range(N)]; return V,Fc,[(x/w+.5,z/h+.5) for x,z in q]
def solid(name,w,h,r,th,face,side):
    V,Fc,uv=rprism(w,h,r,th); me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); me.materials.append(face); me.materials.append(side); ul=me.uv_layers.new(name="UVMap")
    for i,p in enumerate(me.polygons):
        p.material_index=0 if i==0 else 1
        for li in p.loop_indices: v=me.loops[li].vertex_index; ul.data[li].uv=uv[v%len(uv)]
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; return o
def canvas(im,fn,w,h,sc):
    W_,H_=im.size; c0=cairo.ImageSurface(cairo.FORMAT_RGB24,W_,H_); c=cairo.Context(c0); c.scale(W_/w,H_/h); fn(c); c0.flush(); a=np.frombuffer(c0.get_data(),np.uint8).reshape(H_,W_,4)[::-1].astype(np.float32)/255; b=np.ones_like(a); b[...,:3]=a[...,2::-1]; im.pixels.foreach_set(b.ravel()); im.update()
def rgbm(q):
    import g2d; return tuple(g2d.hx(q)[:3])
def sidemat(col): k="side%02x%02x%02x"%tuple(int(clamp(v)*255) for v in col); return mat(k,col,rough=.5)
def put(o,X,Y,k,d,roll=0.,yaw=0.,cam_=(0.,-3.4,1.25)):
    o.hide_render=False; o.matrix_world=Matrix.Translation((cam_[0]+(X-960)/FPX*d,cam_[1]+d,cam_[2]-(Y-540)/FPX*d))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(roll,4,"Y")@Matrix.Scale(k,4)
def card(key,w,h,fn,col,rad,th=34,res=.8):
    """key given: the face never changes, so it is painted once"""
    ck=("c",)+(key if isinstance(key,tuple) else (key,))
    if key is None or ck not in _O:
        if key is None: ck=("dyn",_N[0],round(w),round(h)); _N[0]+=1
        if ck not in _O:
            im=bpy.data.images.new("cd%d"%len(_O),max(8,int(w*res)),max(8,int(h*res)),alpha=False); im.colorspace_settings.name="sRGB"; n="cd%d"%len(_O)
            o=solid(n,w/1000,h/1000,rad/1000,th/1000,mat("m"+n,tex=im,emit=.92),sidemat(tuple(v*.8 for v in col))); b=solid(n+"b",(w+16)/1000,(h+16)/1000,(rad+8)/1000,th/1000,mat("cinkm",(.03,.02,.02),emit=1.),mat("cinkm")); b.parent=o; b.location=(0,.010,0); _hide(o); _hide(b); _O[ck]=(o,b,im); canvas(im,fn,w,h,1)
        elif MO.MODE!="rec": canvas(_O[ck][2],fn,w,h,1)
    return _O[ck]
def hand(par,x,z0,side):
    """fingers wrapped round one edge, thumb on the other, so the phone is really held"""
    sk=mat("hsk",hexc("#f0a880"),rough=.46,spec=.30); f=T.join([TU([(side*(x+.05),.09,z0-.085*i),(side*(x+.062),.02,z0-.004-.085*i),(side*(x+.03),-.030,z0-.008-.085*i),(side*(x-.045),-.036,z0-.010-.085*i)],[.040,.043,.041,.034],14) for i in range(4)]); th=TU([(-side*(x-.16),.17,z0-.62),(-side*(x+.035),.13,z0-.47),(-side*(x+.085),.055,z0-.33),(-side*(x+.045),-.030,z0-.20),(-side*(x-.030),-.058,z0-.09),(-side*(x-.075),-.060,z0-.01)],[.085,.082,.072,.060,.050,.043],20)
    r=[]
    nl=T.join([E((.022,.010,.027),(side*(x-.030),-.066,z0-.010-.085*i),16,10) for i in range(4)]+[E((.025,.011,.036),(-side*(x-.070),-.094,z0-.012),16,10)]); pm=T.join([E((.25,.085,.30),(0,.19,z0-.36),30,20),TU([(0,.20,z0-.50),(.02*side,.21,z0-.80),(.05*side,.22,z0-1.15)],[.125,.115,.120],20)]); sl=T.join([TU([(.035*side,.215,z0-.90),(.06*side,.23,z0-1.3),(.10*side,.25,z0-2.1)],[.165,.180,.195],24),TU([(.035*side+.165*math.cos(a),.215+.165*math.sin(a)*.95,z0-.90) for a in np.linspace(0,2*PI,30)],.032,10)])
    for n,v,q_ in(("fg",f,sk),("tb",th,sk),("nl",nl,mat("hnl",hexc("#ffd2bb"),rough=.25,spec=.6)),("pm",pm,sk),("sl",sl,mat("hsl",hexc("#ffb400"),rough=.5,spec=.3))): o=T.add(n+par.name,T.to_mesh(n+par.name,v,True),q_,par,.007 if n!="nl" else 0); o.visible_shadow=False; _hide(o); r.append(o)
    return r
TONE=dict(lock2=(.62,.47,.36),goosefinal=(.80,.62,.52)); SHOT=[None]; _TN={}
def handtone():
    """the big hand sits right by the lights: bring it back to the hero's own skin tone, per shot"""
    k=TONE.get(SHOT[0],(1.,1.,1.))
    for n in("hsk","hnl"):
        for i,nd in enumerate(mat(n).node_tree.nodes):
            for j,p in enumerate(nd.inputs):
                if p.type=="RGBA" and not p.is_linked: v=_TN.setdefault((n,i,j),tuple(p.default_value)); p.default_value=(v[0]*k[0],v[1]*k[1],v[2]*k[2],v[3])
def phone3(X,Y,H_,roll,q,fn,t,cam_,d=2.5):
    if "ph" not in _O:
        im=bpy.data.images.new("ph3im",540,1080,alpha=False); im.colorspace_settings.name="sRGB"; o=solid("ph3",.552,1.092,.058,.004,mat("ph3m",tex=im,emit=1.),mat("cinkm",(.03,.02,.02),emit=1.)); body=solid("ph3b",.604,1.184,.092,.070,mat("ph3bz",(.05,.045,.045),rough=.3,spec=.6),mat("ph3c",hexc("#d9573f"),rough=.35,spec=.5)); body.parent=o; body.location=(0,.004,0)
        nk=solid("ph3n",.140,.030,.015,.002,mat("cinkm"),mat("cinkm")); nk.parent=o; nk.location=(0,-.004,.513); [_hide(z) for z in(o,body,nk)]; _O["ph"]=(o,im,[body,nk]+hand(o,.302,-.20,1))
    handtone(); o,im,L=_O["ph"]; MO.MODE!="rec" and canvas(im,fn,540,1080,1); put(o,X,Y,H_/1.184*d/FPX,d,roll,.10*math.sin(t*1.3)+.05,cam_); [setattr(z,"hide_render",False) for z in L]
def text3(s_,X,Y,z,col,roll,k,anchor,t,cam_,d=2.2):
    ck=("t",s_,anchor)
    if ck not in _O:
        if "font" not in _O: _O["font"]=bpy.data.fonts.load(os.path.expanduser("~/.fonts/Sansita-Black.ttf"))
        cu=bpy.data.curves.new("tx","FONT"); cu.body=s_; cu.font=_O["font"]; cu.size=1.; cu.extrude=.075; cu.bevel_depth=.014; cu.bevel_resolution=2; cu.resolution_u=5; cu.align_x=dict(c="CENTER",l="LEFT",r="RIGHT")[anchor]; q=bpy.data.objects.new("txo",cu); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); me.transform(Matrix.Rotation(PI/2,4,"X")); me.materials.clear(); me.materials.append(None); me.materials.append(None); me.update()
        for p in me.polygons: p.material_index=0 if p.normal.y<-.55 else 1
        cu=bpy.data.curves.new("tx","FONT"); cu.body=s_; cu.font=_O["font"]; cu.size=1.; cu.extrude=.05; cu.offset=.05; cu.resolution_u=3; cu.align_x=dict(c="CENTER",l="LEFT",r="RIGHT")[anchor]; q=bpy.data.objects.new("txo",cu); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update()
        mb=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); mb.transform(Matrix.Translation((.012,.075,-.018))@Matrix.Rotation(PI/2,4,"X")); mb.materials.clear(); mb.materials.append(mat("cinkm",(.03,.02,.02),emit=1.))
        o=bpy.data.objects.new("t3_%d"%len(_O),me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; _hide(o); _O[ck]=o; bo=bpy.data.objects.new(o.name+"b",mb); bpy.context.scene.collection.objects.link(bo); bo.parent=o; bo.visible_shadow=False; _hide(bo)
    o=_O[ck]; c="%02x%02x%02x"%tuple(int(clamp(v)*255) for v in col[:3])
    for sl,mt in zip(o.material_slots,(mat("t3f"+c,tuple(col[:3]),emit=.95),mat("t3s"+c,tuple(v*.42 for v in col[:3]),emit=.9))): sl.link="OBJECT"; sl.material=mt
    [setattr(z_,"hide_render",False) for z_ in o.children]; put(o,X,Y-.35*z+.35*z*k,z*k*d/FPX,d,roll,.16*math.sin(t*1.1+X*.01),cam_)
def coin3(X,Y,R_,yaw,cam_,d,on=True,i=0,big=False):
    ck=("coin",i)
    if ck not in _O:
        q=lathe([(0,-.09),(.86,-.09),(.86,-.13),(.97,-.13),(1.,-.08),(1.,.08),(.97,.13),(.86,.13),(.86,.09),(0,.09)],40); o=T.add("coin%s"%i,T.to_mesh("coin%s"%i,([(x,z,y) for x,y,z in q[0]],[f[::-1] for f in q[1]]),False),mat("c3on",hexc("#ffe23c"),rough=.28,spec=.4),None,.045); o.data.materials.append(mat("c3rim",hexc("#ffb41c"),rough=.25,spec=.6)); n_=len(o.data.materials)-1; [setattr(p,"material_index",n_) for p in o.data.polygons if math.hypot(p.center.x,p.center.z)>.80 or abs(p.normal.y)<.5]; o.visible_shadow=False; _hide(o); sg=None
        cu=bpy.data.curves.new("ds","FONT"); cu.body="$"; _O.setdefault("font",bpy.data.fonts.load(os.path.expanduser("~/.fonts/Sansita-Black.ttf"))); cu.font=_O["font"]; cu.size=1.5; cu.extrude=.13; cu.bevel_depth=.02; cu.align_x="CENTER"; cu.resolution_u=4 if big else 2; z=bpy.data.objects.new("dso",cu); bpy.context.scene.collection.objects.link(z); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(z.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(z); me.transform(Matrix.Rotation(PI/2,4,"X")@Matrix.Translation((0,-.52,0))); me.materials.clear(); me.materials.append(mat("c3s",hexc("#ff5a1f"),emit=1.)); sg=bpy.data.objects.new("coins%s"%i,me); bpy.context.scene.collection.objects.link(sg); sg.parent=o; sg.visible_shadow=False; _hide(sg); _O[ck]=(o,sg)
    o,sg=_O[ck]; put(o,X,Y,R_*d/FPX,d,0,yaw,cam_); sg.hide_render=not on; o.material_slots[0].link="OBJECT"; o.material_slots[0].material=mat("c3on") if on else mat("c3off",hexc("#8a4a1c"),rough=.5)
_CS=None
def record(name,T_,t,d,minh=400):
    import g2d; global _CS
    _CS=_CS or cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080)); _CS.identity_matrix(); g2d.CAP=[]; g2d.MINH=minh
    try: g2d.D[name](_CS,T_,t,d); return g2d.CAP
    finally: g2d.CAP=None; g2d.MINH=400
ARM=dict(smug="hipR",shock="cheeks",grin="hipR",evil="hipR",angry="rest"); HD={}
def build_from(cap,t,cy=-3.4,cz=1.25,place=None):
    _N[0]=0; cam_=(0.,cy,cz); i=0
    for j,q in enumerate(cap):
        if q[0]=="b":
            _,n,X,Y,H_,r,fl=q; nm,f=n.split("_"); w=.72 if nm=="goose" else 1.17; dd=FPX*w/H_; zc=cz-(Y-H_/2-540)/FPX*dd; x=(X-960)/FPX*dd; yaw=16 if X<880 else -16 if X>1040 else 0
            if nm=="goose": gooseP("goose",x,cy+dd+.33,-28,False,t); o=G["goose_r"]; o.matrix_world=Matrix.Translation((0,0,zc-1.10))@o.matrix_world
            else:
                hd=HD.get(nm)
                if hd is None:
                    with MO.raw(): P(nm,0,0,0,"rest","flat",0.)
                    bpy.context.view_layer.update(); hd=HD[nm]=CH[nm].neck.matrix_world.translation.z
                P(nm,x,cy+dd,yaw,ARM.get(f,"rest"),f,t+i*1.3,z=zc-(hd-.03),head=(5*math.sin(t*1.1+i),2*math.sin(t*1.7+i),2.5*math.sin(t*.9+i)),look=(.12*math.sin(t*.8+i),0.))
            i+=1
        elif q[0]=="s":
            _,X,Y,k,r,w,h,fn,col,key,rad=q; o,b,im=card(key,w,h,fn,rgbm(col),rad); d=2.75-.03*j; put(o,X,Y,k*1000*d/FPX,d,r,.075*math.sin(t*1.2+X*.004+Y*.003),cam_); b.hide_render=False
        elif q[0]=="p": phone3(q[1],q[2],q[3],q[4],q[5],q[6],t,cam_)
        elif q[0]=="t": text3(q[1],q[2],q[3],q[4],q[5],q[6],q[7],q[8],t,cam_)
        elif q[0]=="m": coin3(q[1],q[2],q[3],PI*2*(1-smooth(q[5])),cam_,2.6,q[4],int(q[1])*10+int(q[2]//190))
def camfix(t,cy=-3.4,cz=1.25): cam((0,cy,cz),(0,cy+5,cz),40,t=t)
CY=dict(bathroom=-3.6,mansion=-4.2,mom=-3.6,park=-3.9)
def castshot(name):
    def f(t,d):
        import shotlist as SL, shots_now
        SHOT[0]=name; pl,lt=SL.CAST[name]; light(lt)
        if pl in("street","park"): on("night" if lt=="night" else "day","deco")
        if pl=="bedroom": on("lampon",*(() if name=="cabo" else ("blanket","pillow")))
        if pl=="mansion" and name in("who","why","lock2","stopped"): on("sofa")
        if pl=="mom": on("deco")
        cy=CY.get(pl,-3.4); build_from(record(name,shots_now.NOW[0],t,d),t,cy); camfix(t,cy)
    return f
PAGE=dict(muted=("muted","#1547d8",.62,"worry","#ff4a1c"),bottom=("muted","#1547d8",.50,"shock","#ff4a1c"),birds=("birds","#e85a10",.80,"tender","#1f6bff"),messages=("mom","#d9470a",.66,"tender","#1f6bff"),knees=("mom","#d9470a",.66,"sad","#1f6bff"),lastmsg=(None,None,0,"tender","#1f6bff"),hey=("hey","#1f6bff",.22,"happy","#ff4a1c"))
def bigphone(name,lt):
    """your phone up close in your hand, with you reacting beside it in the real room"""
    def f(t,d):
        import shots_now, g2d
        wl,q,al,face,cas=PAGE[name]; light(lt); cy,cz=(-3.6,1.25) if lt!="gold" else (-3.9,1.35)
        if lt=="gold": on("day","deco")
        if "bp" not in _O:
            im=bpy.data.images.new("bpim",1400,1300,alpha=False); im.colorspace_settings.name="sRGB"; o=solid("bp",1.50,1.393,.02,.004,mat("bpm",tex=im,emit=1.),mat("cinkm",(.03,.02,.02),emit=1.)); b=solid("bpb",1.60,2.6,.16,.10,mat("ph3bz",(.05,.045,.045),rough=.3,spec=.6),mat("ph3c",hexc("#ff4a1c"),rough=.35,spec=.5)); b.parent=o; b.location=(0,.005,0); c_=solid("bpc",1.69,2.7,.2,.09,mat("ph3c"),mat("ph3c")); c_.parent=o; c_.location=(0,.025,0); [_hide(z) for z in(o,b,c_)]; _O["bp"]=(o,im,[b,c_]+hand(o,.845,-.40,1))
        o,im,L=_O["bp"]; tt=shots_now.NOW[0]; u=t/max(d,.1)
        def pg(c): g2d.NOWT=tt; k=1920/1500.; c.scale(1/k,1/k); c.translate(0,(1393*k-1080)/2); g2d.WALL=(wl,q,al) if wl else None; g2d.D[name](c,tt,t,d); g2d.WALL=None
        MO.MODE!="rec" and canvas(im,pg,1500,1393,1); dd=1.6; k=(.835+.035*u)*1000*dd/FPX; put(o,684+7*math.sin(t*.9),545+6*math.sin(t*1.3),k,dd,.012*math.sin(t*.8)-.012,.07+.05*math.sin(t*.7),(0,cy,cz)); [setattr(z,"hide_render",False) for z in L]
        H_=760; Y=1100; dh=FPX*1.17/H_; X=1690; P(H,(X-960)/FPX*dh,cy+dh,-20,"rest",face,t,z=cz-(Y-H_/2-540)/FPX*dh-(HD[H] if H in HD else HD.setdefault(H,_hz()))+.03,head=(-9+3*math.sin(t*1.1),3+2*math.sin(t*1.7),3*math.sin(t*.9)),look=(-.55,.12)); camfix(t,cy,cz)
    return f
def _hz():
    with MO.raw(): P(H,0,0,0,"rest","flat",0.)
    bpy.context.view_layer.update(); return CH[H].neck.matrix_world.translation.z
# ---- five shots staged by hand
def sign3(s_,X,Y,w_,h_,q,z,k,t,cm,d=2.6,sw=1.):
    """a title on its own enamel plate, readable over any background"""
    import cards as K
    if k<=.02: return
    o,b,im=card(("sg",s_),w_,h_,lambda c:(K.skin(c,0,0,w_,h_,q,h_*.24,3,studs=False),K.wl(c,s_,w_/2,h_/2+z*.34,z,anchor="c",fit=w_-70)),rgbm("#ffd21c"),h_*.24); put(o,X,Y,k*1000*d/FPX,d,.018*sw*math.sin(t*1.3+X),.07*math.sin(t*1.2+X*.004),cm); b.hide_render=False
def rules3(t,d):
    import shots_now; import shotlist as SL; T_=shots_now.NOW[0]; light("gold"); on("day","deco"); cy,cz=-5.0,1.42; cm=(0.,cy,cz); a=[T_-SL.w(k)+.05 for k in(65,67,69)]; g=1-smooth(clamp(a[1]/.2))
    if g>.02: text3("THE RULES",960,190,140,rgbm("#ffe92e"),-.02,(.6+.4*back(min(1,t/.2)))*g,"c",t,cm)
    if a[0]>0: P("pony",-1.25,.35,14,"rest","happy",t,a2="wave",p=back(min(1,max(0,(a[0]-.15)/.25)))*(1-smooth(clamp((a[1]-.1)/.3))),z=-1.6*(1-back(min(1,a[0]/.25))),head=(5*math.sin(t),0,3))
    if a[1]>0: P("teen",.0,.35,0,"rest","stare",t,z=-1.6*(1-back(min(1,a[1]/.25))),look=(0,.7),head=(0,-8,0))
    if a[2]>0: coin3(1460,560,150*back(min(1,a[2]/.25)),6.5*max(0,1.6-a[2])+.35*math.sin(t*2),cm,2.6,True,"big",True)
    for q,X,s_,w_,col in((a[0],440,"1 PERSON",470,"blue"),(a[1],960,"1 THOUGHT",500,"red"),(a[2],1460,"$1",300,"green")):
        if q>0: sign3(s_,X,150,w_,150,col,100,.6+.4*back(min(1,q/.2)),t,cm)
    camfix(t,cy,cz)
def gapreal3(t,d):
    import shots_now; import shotlist as SL; T_=shots_now.NOW[0]; light("gold"); on("day"); cm=(0.,-6.4,1.60); u0=SL.w(1245)-.2
    if T_<u0+.25: k=1-smooth((T_-u0)/.25) if T_>u0 else 1; text3("THE THOUGHT GAP",960,400,150,rgbm("#ffe92e"),0,(.6+.4*back(min(1,t/.2)))*max(k,.01),"c",t,cm); T_>SL.w(1242) and text3("IS REAL",960,560,140,rgbm("#fff8ec"),0,(.6+.4*back(min(1,(T_-SL.w(1242))/.2)))*max(k,.01),"c",t,cm)
    for i,(kw,s_,a,b,f1,f2) in enumerate(((1246,"friends","pony","read","happy","happy"),(1248,"couples","maya","teen","tender","happy"),(1251,"total strangers","gran","beard","tender","suspect"))):
        q=T_-SL.w(kw)+.08
        if q>0: z=-1.6*(1-back(min(1,q/.3))); x=-1.95+1.95*i; P(a,x-.36,.1,24,"rest" if i else "wave",f1,t+i,z=z,look=(.6,0),head=(10,0,0)); P(b,x+.36,.1,-24,"rest",f2,t+i+2,z=z,look=(-.6,0),head=(-10,0,0)); sign3(s_,960+(i-1)*624,120,(450,450,590)[i],136,("blue","red","green")[i],92,.6+.4*back(min(1,q/.2)),t,cm)
    camfix(t,-6.4,1.60)
def earth3(t,d):
    import shots_now; import shotlist as SL; T_=shots_now.NOW[0]; light("indoor"); cm=(0.,-4.2,1.75)
    if "globe" not in _O:
        def face(c):
            c.set_source_rgb(*rgbm("#3669de")); c.paint(); r=random.Random(6)
            for q in range(3): c.set_source_rgba(1,1,1,.10); c.set_line_width(5); [(c.move_to(0,y),c.line_to(2048,y),c.stroke()) for y in range(128,1024,128)]; break
            for k in range(11):
                x,y=r.uniform(0,2048),r.uniform(190,830); q=[(r.uniform(-150,150),r.uniform(-110,110),r.uniform(45,115)) for _ in range(9)]
                for g_,cc in((9,"#f2e3bd"),(0,r.choice(("#7fae5a","#a7b765","#d9b063")))):
                    c.set_source_rgb(*rgbm(cc))
                    for ox in(-2048,0,2048): [(c.new_path(),c.arc(x+ox+a,y+b,s_+g_,0,6.3),c.fill()) for a,b,s_ in q]
            c.set_source_rgb(*rgbm("#f7f3e6")); c.rectangle(0,0,2048,70); c.fill(); c.rectangle(0,954,2048,70); c.fill()
        n,k=48,24; V=[(math.sin(PI*j/k)*math.cos(TAU_*i/n),math.sin(PI*j/k)*math.sin(TAU_*i/n),math.cos(PI*j/k)) for j in range(k+1) for i in range(n+1)]; Fc=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(k) for i in range(n)]
        me=bpy.data.meshes.new("globe"); me.from_pydata(V,[],Fc); ul=me.uv_layers.new(name="UVMap"); [setattr(ul.data[l.index],"uv",((l.vertex_index%(n+1))/n,1-(l.vertex_index//(n+1))/k)) for l in me.loops]; [setattr(p,"use_smooth",True) for p in me.polygons]
        o=T.add("globe",me,mat("globem",tex=art.img("globet",2048,1024,lambda c,w,h:face(c)),spec=.35,rough=.4),None,.010); st=T.add("globes",T.to_mesh("globes",T.join([TU([(1.12*math.cos(a),0,1.12*math.sin(a)) for a in np.linspace(-PI/2,PI/2,20)],.035,10),lathe([(.0,-1.5),(.55,-1.5),(.50,-1.42),(.12,-1.36),(.08,-1.05),(0,-1.05)],32)]),True),m("gold","#ffc21a",spec=.6,rough=.25),None,.008); _hide(o); _hide(st); _O["globe"]=(o,st)
    o,st=_O["globe"]; zc=.42; u=t/d; o.hide_render=st.hide_render=False; o.matrix_world=Matrix.Translation((0,.6,zc))@Matrix.Rotation(-.55*t,4,"Z")@Matrix.Scale(.82,4); st.matrix_world=Matrix.Translation((0,.62,zc))@Matrix.Scale(.82,4); sad=T_>SL.w(871); P(H,0,.55,0,"rest" if sad else "hipR","sad" if sad else "smug",t,z=zc+.80,head=(8*math.sin(t),0,0),lean=(0,2*math.sin(t*2)))
    c0,c1=(0,-4.4,1.95),(0,-4.9,1.95)
    if T_>SL.w(868)-.05: text3("#1",960+420*2133/1760,330,240,rgbm("#ffe92e"),.05,.6+.4*back(min(1,(T_-SL.w(868)+.05)/.2)),"c",t,(0,-4.4-.5*u,1.95))
    cam(c0,(0,.6,1.95),33,u,c1,t=t)
TAU_=2*PI
def zero3(t,d): light("night"); on("lampon","blanket","pillow"); text3("0",960,800,760,rgbm("#e9ddc6"),.02*math.sin(t*2),1+.25*(1-smooth(min(1,t/.25))),"c",t,(0.,-3.4,1.25)); camfix(t)
def endcard3(t,d): light("gold"); on("day"); P(H,-.30,1.4,10,"rest","grin",t,a2="wave",p=back(min(1,max(0,(t-.4)/.3))),z=.02*abs(math.sin(t*5))); gooseP("goose",.62,1.25,-32,False,t); cam((0,-4.6,1.55),(0,1.4,1.80),33,t=t)
HOSTS.update({n:castshot(n) for n in __import__("shotlist").CAST}); HOSTS.update({n:bigphone(n,"warm") for n in("muted","bottom","birds","messages","knees","lastmsg")}); HOSTS.update(hey=bigphone("hey","gold"),rules=rules3,gapreal=gapreal3,earth=earth3,zero=zero3,endcard=endcard3)
