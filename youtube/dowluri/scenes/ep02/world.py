"""places, extra cast, props and pose vocabulary for the full video. one worker loads one place."""
import os, sys, math, random
HERE=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("TMDIR",HERE); sys.path[:0]=[HERE,HERE+"/../pilot3d",HERE+"/../../engine3d"]
import bpy, numpy as np
from mathutils import Matrix, Vector
import cafe, art, arts, toon3d as T, motion as MO
from toon3d import key, lerp, smooth, back, wob, clamp, ellipsoid as E, tube as TU, rbox, lathe, mat, hexc
from cafe import CH, m, blink, quad_obj
T.LID=-1.
G={}                                      # toggled groups: name -> objects
PI=math.pi
def grp(g,name,VF,mt,ink=.007,smooth_=False,par=None):
    o=T.add(name,T.to_mesh(name,VF,smooth_),mt,par,ink); G.setdefault(g,[]).append(o); return o
TX={}
def tex(name,w=0,h=0,fn=None,emit=0.):
    if name not in TX: TX[name]=mat(name,tex=art.img(name,w,h,fn),emit=emit)
    return TX[name]
def plate(g,name,w,h,mt,pos,rx=0.,rz=0.,par=None):
    o=quad_obj(name,w,h,mt); o.matrix_local=Matrix.Translation(pos)@Matrix.Rotation(rz,4,"Z")@Matrix.Rotation(rx,4,"X"); o.parent=par; G.setdefault(g,[]).append(o); return o
def empty(n):
    e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); return e
def room(S,x0,x1,y0,y1,zt,wall,wallw,floor,skirt,ceil):
    S.quad((x0,y0,0),(x1-x0,0,0),(0,y1-y0,0),floor)
    S.quad((x0,y1,0),(x1-x0,0,0),(0,0,zt),wall); S.quad((x0,y0,0),(0,y1-y0,0),(0,0,zt),wallw); S.quad((x1,y1,0),(0,y0-y1,0),(0,0,zt),wallw)
    S.box((x1-x0,.06,.16),((x0+x1)/2,y1-.03,.08),skirt); S.box((x1-x0,.08,.08),((x0+x1)/2,y1-.03,zt-.05),skirt)
    for x in(x0+.03,x1-.03): S.box((.06,y1-y0,.16),(x,(y0+y1)/2,.08),skirt)
    S.quad((x0,y1,zt),(x1-x0,0,0),(0,y0-y1,0),ceil)
def tree(S,x,y,s,a,b,seed=1):
    random.seed(seed); S.put(TU([(x,y,0),(x+.04*s,y,.6*s),(x-.02*s,y,1.3*s)],[.11*s,.08*s,.07*s],12),m("trunk","#a92b14"),True)
    import dress as D; D.canopy(S,[(random.uniform(.36,.55)*s,(x+random.uniform(-.5,.5)*s,y+random.uniform(-.3,.3)*s,(1.55+random.uniform(-.2,.7))*s)) for k in range(8)],a,b,seed)
# ------------------------------------------------------------------ places
def street():
    S=T.Static("street"); S.quad((-9,-1.6,0),(18,0,0),(0,3.6,0),tex("pav",1800,360,arts.pavers)); S.quad((-14,-9,-.12),(28,0,0),(0,7.45,0),m("road","#2758cc"))
    S.box((18,.16,.14),(0,-1.62,-.05),m("kerb","#e2cda6"))
    for i in range(9): S.quad((-9+i*2.2,-4.9,-.115),(1.2,0,0),(0,.16,0),m("dash","#ffe14d"))
    S.build()
    for g,n in(("day",False),("night",True)):
        plate(g,"houses"+g,17,5.2,tex("houses"+g,5440,1664,arts.houses(n),1.0 if n else 0.),(0,2.0,2.6))
        plate(g,"sky"+g,46,17,tex("sky"+g,1400,520,arts.sky("#216c1e","#113c9f",None,120,"#ffe9a8") if n else arts.sky("#4a7bed","#ffd9ec"),1.0),(0,9,6))
        plate(g,"housesb"+g,17,5.2,tex("houses"+g),(0,-9.2,2.6),0,PI); plate(g,"skyb"+g,46,17,tex("sky"+g),(0,-13,6),0,PI)
    for i,x in enumerate((-3.6,-1.1,2.2,4.6)):                    # steps, planters
        grp("deco",f"step{i}",rbox((.9,.34,.16),(x,1.84,.08)),m("step","#dfc49c"))
        grp("deco",f"pl{i}",T.join([rbox((.42,.30,.34),(x+.78,1.80,.17),.03)]),m(f"plc{i%2}",("#1549c1","#f7715a")[i%2]))
        grp("deco",f"bush{i}",T.join([E(.17,(x+.78+dx,1.78,.46+dz),14,9) for dx,dz in((-.12,0),(.12,.02),(0,.13))]),m("bush","#319d2e"),.006,True)
    for x in(-2.4,3.3):
        grp("deco",f"lamp{x}",T.join([TU([(x,-1.25,0),(x,-1.25,2.7),(x+.25,-1.25,2.95),(x+.5,-1.25,2.85)],.045,10),lathe([(.13,0),(.13,.06),(.06,.3)],16,c=(x,-1.25,0))]),m("lampp","#2e822b"),.007,True); grp("deco",f"lampb{x}",E((.15,.15,.12),(x+.5,-1.25,2.78),16,10),m("lampb","#fff1a8",emit=1.6))
    # glass door on the camera side
    fr=m("dframe","#ffb11a")
    grp("door","dfr",T.join([rbox((.13,.12,2.75),(s*.72,-.40,1.37),.02) for s in(-1,1)]+[rbox((1.57,.12,.14),(0,-.40,2.70),.02),rbox((1.57,.12,.12),(0,-.40,.05),.02)]),fr)
    grp("door","dwall",T.join([rbox((3.2,.16,3.6),(s*2.40,-.40,1.8),.0) for s in(-1,1)]+[rbox((1.7,.16,.9),(0,-.40,3.2),.0)]),m("dwall","#a8433a"))
    grp("door","dshine",([(-.55,-.415,1.9),(-.30,-.415,2.5),(-.16,-.415,2.5),(-.55,-.415,1.56)],[(0,1,2,3)]),mat("dsh",(1,1,1),alpha=.30,emit=1.),0)
    grp("door","dh",TU([(.55,-.47,1.05),(.55,-.52,1.05),(.55,-.52,1.45),(.55,-.47,1.45)],.022,10),m("dhm","#1549c1"),.005,True)
    plate("door","dsign",.42,.17,tex("pull",630,255,arts.sign("PULL",None,"#1549c1","#fff6d6")),(.30,-.425,.86))
    # parked car, bonnet to the left
    b=m("car","#ff7a1f",spec=.5,rough=.3); w_=m("tyre","#17276b"); y=-1.05
    grp("car","cb",T.join([rbox((3.0,1.15,.52),(0,y,.52),.16),rbox((1.55,1.02,.56),(.22,y,.98),.20)]),b)
    grp("car","cw",T.join([rbox((1.14,1.11,.29),(.22,y,1.015),.05),rbox((1.65,.76,.29),(.22,y,1.015),.05)]),m("cwin","#ffffff",spec=.5,rough=.2),.005)
    grp("car","cst",T.join([rbox((2.86,.12,.03),(0,y+s*.13,.775),.01) for s in(-1,1)]+[rbox((1.30,.12,.03),(.22,y+s*.13,1.252),.01) for s in(-1,1)]),m("carst","#fff6e4"),.004)
    grp("car","cbp",T.join([rbox((.13,1.10,.13),(-1.50,y,.36),.05),rbox((.13,1.10,.13),(1.50,y,.36),.05)]),m("cbump","#ffd21c",spec=.6,rough=.25)); grp("car","chub",T.join([E((.17,.05,.17),(x,y-.63,.30),18,10) for x in(-.95,.98)]),m("cbump","#ffd21c"),.005,True)
    grp("car","cdr",T.join([TU([(x,y-.578,.74),(x,y-.578,.42)],.010,6) for x in(-.30,.24,.80)]+[TU([(x,y-.60,.68),(x+.14,y-.60,.68)],.018,8) for x in(.04,.58)]),m("INK2","#241a3a"),0)
    grp("car","ct",T.join([lathe([(.30,-.1),(.33,-.05),(.33,.05),(.30,.1)],26) if 0 else (np.array([(x+.33*math.cos(a),y+s*.55+d,.30+.33*math.sin(a)) for d in(-.09,.09) for a in np.arange(26)*T.TAU/26]),[tuple(range(26)),tuple(range(51,25,-1))]+[(i,26+i,26+(i+1)%26,(i+1)%26) for i in range(26)]) for x in(-.95,.98) for s in(-1,1)]),w_)
    grp("car","cl",T.join([E((.05,.12,.09),(-1.50,y+s*.36,.60),14,9) for s in(-1,1)]),m("clight","#fff1a8",emit=1.2),.005,True)
    o=plate("note","note",.46,.32,tex("note",690,480,arts.sign("Sorry.",None,"#fff27a","#0f358c","Gochi Hand","#fff27a")),(-1.05,-1.36,1.02),-.75,-.12); 
    # ice cream truck
    grp("truck","tb",T.join([rbox((3.6,1.5,1.9),(.3,1.0,1.25),.14),rbox((.9,1.4,1.1),(-1.75,1.0,.86),.16)]),m("tbody","#ffffff"))
    plate("truck","tmenu",1.46,.62,tex("tmenu",1200,510,arts.sign("3 FLAVORS","all of them cold","#e8321c","#ffe92e","Chango","#ffd21c")),(.35,.183,1.58)); grp("truck","thub",T.join([E((.17,.05,.17),(x,.19,.32),18,10) for x in(-1.3,1.4)]),m("cbump","#ffd21c"),.005,True)
    grp("truck","ts",T.join([rbox((3.62,1.52,.16),(.3,1.0,z),.02) for z in(.55,.85)]),m("tstr","#3dbf38"),0)
    grp("truck","thw",rbox((1.7,.10,.80),(.35,.24,1.55),.03),m("thole","#4a1f22"),.006); grp("truck","tsh",rbox((1.9,.42,.07),(.35,.10,1.12),.02),m("dframe","#ffb11a"))
    grp("truck","taw",T.join([rbox((.24,.62,.05),(-.49+.24*i,-.02,2.02),.01) for i in range(0,8,2)]),m("dwall","#a8433a")); grp("truck","taw2",T.join([rbox((.24,.62,.05),(-.49+.24*i,-.02,2.02),.01) for i in range(1,8,2)]),m("cream2","#fff6e4"))
    grp("truck","tcone",lathe([(.03,0),(.30,.75)],20,c=(1.2,1.0,2.15)),m("cone","#f2a24a")); grp("truck","tice",T.join([E(.36,(1.2,1.0,3.05),20,12),E(.25,(1.2,1.0,3.38),18,10),E(.09,(1.22,1.0,3.66),12,8)]),m("ice","#f7715a"),.008,True)
    plate("truck","tsign",1.6,.42,tex("tsign",1200,315,arts.sign("MR. DRIPPY","probably dairy","#1549c3","#ffe14d","Chango","#3dbf38")),(.35,.232,2.33)); 
    G["truck"]+= [grp("_",f"tt{x}",(np.array([(x+.32*math.cos(a),.30+d,.32+.32*math.sin(a)) for d in(-.1,.1) for a in np.arange(26)*T.TAU/26]),[tuple(range(26)),tuple(range(51,25,-1))]+[(i,26+i,26+(i+1)%26,(i+1)%26) for i in range(26)]),w_) for x in(-1.3,1.4)]
    p=T.join([rbox((.08,.08,1.5),(1.15,.9,.75),.01)]); grp("sold","sp",p,m("post","#fff3d6")); plate("sold","sb",1.25,.80,tex("soldb",1000,640,arts.sign("SOLD","to a person hit by a door","#319d2e","#fff6d6","Chango")),(1.15,.85,1.55),0,-.1)
def hf(x0,x1,y0,y1,nx,ny,top,th=.035,shape=None):
    """closed cloth: a height map with a soft underside"""
    V=[]; F_=[]; u=np.linspace(-1,1,nx); v=np.linspace(-1,1,ny); U,Q=np.meshgrid(u,v,indexing="ij"); X=(x0+x1)/2+(x1-x0)/2*U; Y=(y0+y1)/2+(y1-y0)/2*Q
    if shape: X,Y=shape(U,Q,X,Y)
    Z=top(X,Y,U,Q); e=np.minimum(1.,np.minimum(1-abs(U),1-abs(Q))*9); B=Z-th*(.25+.75*np.sqrt(np.clip(e,0,1))); Z=Z-th*.25*(1-np.sqrt(np.clip(e,0,1)))
    n=nx*ny; V=np.concatenate([np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([X,Y,B],-1).reshape(-1,3)]); I=lambda a,b:a*ny+b
    for a in range(nx-1):
        for b in range(ny-1): q=(I(a,b),I(a+1,b),I(a+1,b+1),I(a,b+1)); F_.append(q); F_.append(tuple(n+z for z in q[::-1]))
    R_=[I(a,0) for a in range(nx)]+[I(nx-1,b) for b in range(1,ny)]+[I(a,ny-1) for a in range(nx-2,-1,-1)]+[I(0,b) for b in range(ny-2,0,-1)]
    for a,b in zip(R_,R_[1:]+R_[:1]): F_.append((a,n+a,n+b,b))
    return V,F_
MT=.50                                                   # top of the mattress
def pillow(head=None):
    def sh(U,Q,X,Y): return -1.11+.36*U*(1-.07*(1-Q*Q)*abs(U)),1.05+.55*Q*(1-.05*(1-U*U)*abs(Q))
    def top(X,Y,U,Q):
        p=((1-abs(U)**3)*(1-abs(Q)**3))**.42; z=MT+.03+(.150 if head else .185)*p+.006*np.sin(11*X+5*Y)*p
        if head:
            (hx,hy,hz),(rx,ry,rz)=head; d2=((X-hx)/rx)**2+((Y-hy)/ry)**2; z=z+.012*np.exp(-((np.sqrt(d2)-1.16)/.10)**2)*p; low=hz-rz*np.sqrt(np.clip(1-d2,0,1))-.004; z=np.where(d2<1,np.minimum(z,low),z)
        return z
    return hf(-1,1,-1,1,46,60,top,.02,sh)
def cover(x0,body=None,strip=False,lift=0.):
    """the quilt. body=(width, height) puts somebody under it"""
    def top(X,Y,U,Q):
        dy=abs(Y-1.05); z=MT+.045+.010*np.sin(9*X+4*Y)+.007*np.sin(13*Y-5*X)
        if body: w,h=body; hx=np.interp(X,[-.7,-.1,.15,.32,.44,.58,.70,.84],[h,h,h*.93,h*.86,h*.94,h*.90,h*.35,0]); wx=np.interp(X,[-.1,.3],[w,w*.80]); z=z+hx*np.clip(1-(abs(Y-1.04)/wx)**2.6,0,1)
        else: z=z+.030*np.exp(-((X-.25)/.4)**2-((Y-1.0)/.35)**2)
        k=smooth_(np.clip((dy-.575)/.06,0,1)); z=z*(1-k)+(.33+.01*np.sin(16*X))*k; k=smooth_(np.clip((X-.97)/.05,0,1)); z=z*(1-k)+np.minimum(z,.34)*k; return z+lift
    smooth_=lambda q:q*q*(3-2*q)
    return hf(x0,x0+.21 if strip else 1.05,.39,1.71,9 if strip else 84,78,top,.055 if strip else .04)
def bedset():
    q,f,p=m("blan","#d9673a"),m("blanf","#ffe14d"),m("pilw","#ffffff")
    grp("blanket","bl",cover(-.50),q,.007,True); grp("blanket","blf",cover(-.56,None,True,.035),f,.007,True); grp("pillow","pil",pillow(),p,.007,True)
    grp("inbed","bl2",cover(-.52,(.52,.46)),q,.007,True); grp("inbed","blf2",cover(-.585,(.52,.46),True,.03),f,.007,True); grp("inbed","pil2",pillow(((-.965,1.015,.755),(.39,.325,.30))),p,.007,True)
    grp("inbedb","bl3",cover(-.34,(.60,.50)),q,.007,True); grp("inbedb","blf3",cover(-.40,(.60,.50),True,.03),f,.007,True); grp("inbedb","pil3",pillow(((-.985,1.015,.76),(.41,.395,.37))),p,.007,True)
LTOP=None
def laptop():
    """the hero's laptop: its keys sit under the typing hands, stickers on the lid"""
    global LTOP
    LTOP=empty("ltop"); r=lambda n,VF,mt,ink=.004: grp("lt",n,VF,mt,ink,False,LTOP); r("ltb",rbox((.48,.32,.022),(0,0,.011),.008),m("ltb","#ff7a12",spec=.6,rough=.25)); r("ltd",rbox((.445,.165,.004),(0,-.045,.0225),.002),m("ltd","#0f2f9a"),0)
    K=[rbox((.031,.029,.008),(-.198+.036*i+.008*(j%2),-.110+.036*j,.027),.003) for j in range(4) for i in range(11 if j%2 else 12)]; r("ltk",T.join(K[::3]+K[1::3]),m("ltk","#ffffff",spec=.4,rough=.3),0); r("ltk2",T.join(K[2::3]),m("ltk2","#ffd21c",spec=.4,rough=.3),0); r("ltp",rbox((.13,.075,.003),(0,.095,.0225),.002),m("ltp","#ffb347"),0)
    M=Matrix.Translation((0,-.160,.018))@Matrix.Rotation(math.radians(15),4,"X"); o=r("ltl",rbox((.48,.016,.315),(0,0,.158),.007),m("ltb","#ff7a12",spec=.6,rough=.25)); o.matrix_local=M
    for n,y,rz,t in(("lts",.0095,PI,tex("ltscr",960,600,arts.worksheet,1.0)),("ltart",-.0095,0,tex("ltlid",960,620,arts.lid))):
        o=quad_obj(n,.445 if rz else .462,.280 if rz else .298,t); o.parent=LTOP; o.matrix_local=M@Matrix.Translation((0,y,.158))@Matrix.Rotation(rz,4,"Z"); G["lt"].append(o)
def lap(x=0.,y=-.50,z=.83,yaw=0.,tilt=0.): on("lt"); LTOP.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw),4,"Z")@Matrix.Rotation(math.radians(tilt),4,"X")
def bedroom():
    S=T.Static("bed"); room(S,-3.2,3.0,-3.2,2.1,2.9,tex("wpfish",1600,760,arts.paper_bed),m("wpside","#0f3387"),tex("bfl",900,900,arts.planks("#b57a45","#c58b54",2,13)),m("bskirt","#f1e2c4"),m("bceil","#113381"))
    S.box((.10,1.35,1.0),(-1.62,1.05,.62),m("hboard","#9a5a33")); S.box((2.7,1.25,.24),(-.30,1.05,.17),m("bframe","#8a4f2d")); S.box((2.6,1.2,.24),(-.30,1.05,.38),m("mattr","#fff0dc"),.07)
    S.box((.52,.42,.55),(-2.05,.72,.27),m("nstand","#a4683c")); S.box((.38,.02,.16),(-2.05,.50,.30),m("bskirt","#f1e2c4")); S.put(E(.025,(-2.05,.48,.30),10,8),m("hboard","#9a5a33"),True)
    S.box((1.72,.10,1.32),(1.25,2.06,1.70),m("bskirt","#f1e2c4")); S.quad((.47,2.0,1.12),(1.56,0,0),(0,0,1.16),tex("bwin",1200,890,lambda c,w,h:(arts.sky("#0e2f7c","#a8344f",None,70,"#ffe9a8",.40)(c,w,h),arts.skyline(c,w,h,.9,("#113280","#0f3387","#0f358c")))[0],1.0))
    S.box((.05,.12,1.2),(1.25,1.99,1.70),m("bskirt","#f1e2c4")); S.box((1.6,.12,.05),(1.25,1.99,1.70),m("bskirt","#f1e2c4"))
    for i in range(8): S.box((.10,.16,.62),(.78+.135*i,1.94,.48),m("rad","#fff0dc"),.04)
    S.put(TU([(2.45,1.4,.02),(2.45,1.4,.35)],.03,8),m("lampp","#193e94")); 
    for k,(x,y,z,q) in enumerate(((2.1,-.1,.10,"#a8f02e"),(2.35,.15,.12,"#ff6a4d"),(1.95,.2,.17,"#1c55dc"),(2.2,.05,.24,"#ffd23f"))): S.put(E((.26,.20,.10),(x,y,z),16,8),m(q,q),True)
    S.quad((-2.95,2.05,1.35),(.75,0,0),(0,0,1.0),tex("p1",600,800,arts.sign("NAP","is a sport","#1c55dc","#fff6d6","Shrikhand","#ff6a4d")))
    S.build(); G["_"]=[]
    grp("lampon","nl",lathe([(.09,0),(.10,.03),(.03,.06),(.03,.22)],16,c=(-2.18,.78,.545)),m("hboard","#9a5a33")); G["lampon"].append(T.add("nls",T.to_mesh("nls",lathe([(.17,.0),(.09,.20)],20,c=(-2.18,.78,.76))),m("shade","#ffe07a",emit=1.1),None,.006))
    grp("clock","ck",rbox((.36,.14,.19),(-1.93,.60,.645),.03),m("ckb","#ff6a4a",spec=.5,rough=.3),.005)
    for s in("3:05","3:06","3:07","8:30"): plate("ck"+s,"cks"+s,.30,.13,tex("ck"+s,1260,546,arts.clock(s),1.0),(-1.93,.525,.645))
    bedset(); laptop()
def office():
    S=T.Static("office"); room(S,-4.2,4.2,-3.4,4.2,2.9,m("owall","#e6d9bd"),m("owalls","#d9c9a8"),tex("ofl",1200,1080,arts.checker("#b9b2a2","#c9c2b1",14)),m("oskirt","#fff0d0"),m("oceil","#ffe6c9"))
    S.box((3.6,.1,1.5),(1.2,4.16,1.75),m("oskirt","#fff0d0")); S.quad((-.5,4.09,1.08),(3.4,0,0),(0,0,1.34),tex("owin",1500,600,lambda c,w,h:(arts.sky("#fd943f","#ffe9c9")(c,w,h),c.scale(1,1.5),arts.city(("#ff8a6b","#f2b45c","#698fe8","#f5a15b","#f1755f"),4)(c,w,h*.72))[0],1.0))
    for x in(.62,1.74): S.box((.07,.12,1.4),(x,4.08,1.75),m("oskirt","#fff0d0"))
    part,dk,lg=m("part","#1e4cb7"),m("odesk","#c88b4e"),m("oleg","#5a3a2a")
    for x in(-2.9,0,2.9):
        S.box((2.5,.09,1.18),(x,1.15,.59),part,.02); S.box((2.52,.12,.06),(x,1.15,1.20),lg)
        S.box((.09,1.6 if x else .55,1.18),(x+1.35,.35 if x else .86,.59),part,.02)
    for x in(-2.9,2.9):
        S.box((1.7,.70,.06),(x,.62,.74),dk); S.box((.5,.06,.36),(x,.80,1.06),m("mon","#fff3d6"),.02); S.quad((x-.22,.765,.92),(.44,0,0),(0,0,.28),tex(f"scr{x}",440,280,arts.screen(int(abs(x))+(x>0)),1.0)); S.put(TU([(x,.82,.77),(x,.82,.92)],.03,8),lg)
    S.quad((-3.7,4.12,1.2),(1.2,0,0),(0,0,1.3),tex("op",700,760,arts.sign("SYNERGY","look it up","#d66102","#a8f02e","Chango","#f7715a")))
    S.box((.42,.42,.9),(3.6,3.4,.45),m("wc","#fff3d6")); S.put(lathe([(.12,.9),(.19,.98),(.19,1.35),(.12,1.42)],20,c=(3.6,3.4,0)),m("wcb","#ffa052",spec=.5,rough=.2),True); S.build()
    grp("desk","dk",T.join([rbox((1.9,.72,.06),(0,-.62,.80),.02)]),dk); grp("desk","dkl",T.join([rbox((.08,.6,.78),(s*.85,-.62,.39),.01) for s in(-1,1)]+[rbox((1.7,.04,.5),(0,-.36,.5),.01)]),lg)
    laptop(); grp("desk","mug",lathe([(.05,0),(.055,.12)],18,c=(.62,-.62,.83)),m("mug","#f7715a"),.005); grp("desk","stap",T.join([E((.035,.035,.035),(-.62+.05*i,-.60,.85+.03*(i%2)),10,8) for i in range(4)]),m("ducks","#ff7a1f"),.004,True)
    plate("desk","plate",.42,.12,tex("nplate",840,240,arts.sign("Hey You",None,"#d46002","#fff6d6","Fredoka")),(-.55,-.985,.90)); grp("desk","platb",rbox((.44,.05,.14),(-.55,-.955,.90),.01),dk,.005)
    grp("gdesk","gd",rbox((2.0,.8,.08),(0,-.62,.84),.02),m("gdk","#6b3d26")); grp("gdesk","gdf",rbox((1.9,.06,.8),(0,-.95,.42),.01),m("gdk2","#7d4a2e"),.006); grp("gdesk","gph",T.join([rbox((.22,.2,.07),(.62,-.62,.91),.02),TU([(.52,-.62,.99),(.62,-.62,1.02),(.72,-.62,.99)],.03,10)]),m("gphn","#ffcf2e"),.005)
    plate("gdesk","gplate",.5,.14,tex("gplate",1000,280,arts.sign("GREG",None,"#ffb11a","#6e1a2e","Chango","#6e1a2e")),(-.45,-.985,.96)); grp("gdesk","gpb",rbox((.52,.05,.16),(-.45,-.955,.96),.01),m("gphn","#ffcf2e"),.005)
def ST(pts,radii,seg=24,flat=1.,k=9):
    """tube through a smooth curve instead of straight pieces"""
    P=np.array([[*a,b] for a,b in zip(pts,radii)],float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for u in np.arange(k)/k: o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*u+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*u*u+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*u**3))
    o=np.array(o+[P[-1]]); return TU(o[:,:3],o[:,3],seg,flat)
def goose(name):
    r=empty(name); W,O,K=m("gw","#fffaf0"),m("gor","#ff8a1f"),m("gk","#2b1710"); g=name
    def q(n,vf,mt,ink=.008): o=T.add(name+n,T.to_mesh(name+n,vf,True),mt,r,ink); G.setdefault(g+("c" if n[0]=="c" else "h" if n[0]=="h" else ""),[]).append(o); return o
    q("body",E((.23,.36,.22),(0,0,.52),48,30),W); q("tail",ST([(0,.24,.55),(0,.37,.61),(0,.46,.68)],[.14,.085,.03],24),W)
    q("legs",T.join([TU([(s*.10,.02,.36),(s*.10,.02,.06)],.022,8) for s in(-1,1)]+[E((.075,.12,.022),(s*.10,-.05,.025),14,8) for s in(-1,1)]),O,.006)
    q("cwing",T.join([E((.05,.25,.15),(s*.22,.04,.55),34,20) for s in(-1,1)]),m("gw2","#dfe9ff"))
    def head(p,n,open_):
        x,y,z=p; q(n+"head",E((.105,.125,.105),p,40,24),W)
        zt=.05 if open_ else -.02; y2,z2=(-.20,-.10) if open_ else (-.22,-.045)
        q(n+"beak",T.join([ST([(x,y-.09,z),(x,y-.17,z+zt*.45),(x,y-.25,z+zt)],[.054,.040,.022],40),E(.022,(x,y-.25,z+zt),32,20),ST([(x,y-.09,z-.035),(x,y+(y2-.09)/2,z+(z2-.035)/2),(x,y+y2,z+z2)],[.046,.032,.018],40),E(.018,(x,y+y2,z+z2),32,20)]),O,.006); q(n+"eye",T.join([E(.026,(x+s*.078,y-.070,z+.028),20,12) for s in(-1,1)]),K,0); q(n+"brow",T.join([TU([(x+s*.032,y-.128,z+.052),(x+s*.108,y-.070,z+.090)],.013,20) for s in(-1,1)]),K,0)
    q("cneck",ST([(0,-.20,.62),(0,-.34,.82),(0,-.30,1.05),(0,-.30,1.22)],[.13,.085,.068,.075],28),W); head((0,-.33,1.27),"c",False)
    q("hneck",ST([(0,-.20,.60),(0,-.42,.70),(0,-.66,.80),(0,-.84,.86)],[.13,.085,.068,.075],28),W); head((0,-.92,.90),"h",True)
    q("htong",TU([(0,-1.0,.885),(0,-1.14,.90)],[.02,.008],8),m("gton","#ff3f6e"),0)
    q("hwing",T.join([ST([(s*.16,.02,.64),(s*.42,.06,.95),(s*.62,.10,1.22)],[.13,.19,.05],26,.35) for s in(-1,1)]),m("gw2","#dfe9ff"))
    G[name+"_r"]=r; return r
def park():
    S=T.Static("park"); S.quad((-12,-7,0),(24,0,0),(0,13,0),tex("grass",2000,1080,arts.grass)); 
    S.put((np.array([(.9+3.1*math.cos(a)*(1+.10*math.sin(3*a)),2.6+1.25*math.sin(a),.015) for a in np.arange(48)*T.TAU/48]),[tuple(range(48))]),m("pondr","#e2cda6")); S.put((np.array([(.9+2.95*math.cos(a)*(1+.10*math.sin(3*a)),2.6+1.13*math.sin(a),.03) for a in np.arange(48)*T.TAU/48]),[tuple(range(48))]),m("pond","#2fa4ff",spec=.6,rough=.08))
    for x,y in((-.3,2.4),(1.9,2.9),(2.4,2.2)): S.put((np.array([(x+.22*math.cos(a),y+.12*math.sin(a),.04) for a in np.linspace(.4,6.0,20)]),[tuple(range(20))]),m("lily","#1646b4"))
    for i,(x,y,s,a,b) in enumerate(((-4.2,3.4,1.25,"#f7715a","#f7715a"),(-2.6,4.8,1.0,"#ff9a1f","#ffb84d"),(4.9,3.6,1.3,"#1751d6","#1751d6"),(3.4,5.1,1.0,"#f7715a","#f7715a"),(-6.3,4.8,1.4,"#1646b4","#2ec97a"),(6.8,5.2,1.3,"#ff9a1f","#ffb84d"))): tree(S,x,y,s,a,b,i)
    S.box((1.5,.40,.06),(-2.5,1.25,.46),m("bench","#b9703c")); S.box((1.5,.06,.40),(-2.5,1.45,.78),m("bench","#b9703c"))
    for s in(-.6,.6): S.box((.08,.42,.46),(-2.5+s,1.27,.23),m("lampp","#193e94"))
    S.build(); plate("day","psky",46,17,tex("psky",1400,520,arts.soft(5600,2080,lambda c,w,h:(arts.sky("#4577eb","#ffe6cf")(c,w,h),arts.city(("#ff8a6b","#f2b45c","#698fe8","#698fe8","#f1755f","#d8c3a0"))(c,w,h)),.20),1.0),(0,9,5.4))
    goose("goose"); goose("goose2")
    grp("ice","cn",lathe([(.006,-.10),(.045,.07)],16),m("cone","#f2a24a"),.004,True,CH["hero"].hand[1]); G["ice"].append(T.add("ic",T.to_mesh("ic",T.join([E(.062,(0,0,.105),16,10),E(.046,(0,0,.175),14,9)]),True),m("ice","#f7715a"),CH["hero"].hand[1],.004))
    for o in G["ice"]: o.matrix_local=Matrix.Translation((0,-.050,.075))@Matrix.Rotation(-PI/2,4,"Y")
    grp("sold","sp",rbox((.08,.08,1.4),(1.05,.75,.7),.01),m("post","#fff3d6")); plate("sold","sb",1.15,.74,tex("soldp",1000,640,arts.sign("SOLD","geese: see owner","#f7715a","#fff6d6","Chango")),(1.05,.70,1.45),0,-.1)
def mansion():
    S=T.Static("hall"); gold=m("gold","#ffc21a",spec=.6,rough=.25); room(S,-5,5,-4.5,5.2,5.2,m("mwall","#d3202c"),m("mwalls","#bf1c27"),tex("mfl",1400,1360,arts.checker("#2f2a28","#efe3cd",14)),gold,m("mceil","#ffd9b0"))
    for x in(-4.3,-2.4,2.4,4.3): S.put(lathe([(.34,0),(.34,.16),(.24,.24),(.21,2.2),(.24,4.3),(.36,4.5),(.36,4.7)],24,c=(x,4.4,0)),m("col","#ffe9d0"),True)
    for i in range(12): S.box((2.6-.02*i,.30,.18),(0,4.9-.26*(11-i)+.0,.09+.18*i),m("stair","#fff0dc")); S.box((1.3,.31,.03),(0,4.895-.26*(11-i),.19+.18*i),m("carpet","#8c2430"),.0); S.box((1.3,.03,.19),(0,4.75-.26*(11-i)-.012,.10+.18*i),m("carpet","#8c2430"),.0)
    for s in(-1,1): S.put(TU([(s*1.36,2.0,.9),(s*1.36,4.9,3.0)],.06,12),gold,True); [S.put(TU([(s*1.36,2.0+.48*k,.05+.33*k),(s*1.36,2.0+.48*k,.9+.345*k)],.025,8),gold,True) for k in range(7)]
    S.box((1.5,.10,1.95),(0,5.14,3.55),gold); S.quad((-.65,5.07,2.68),(1.3,0,0),(0,0,1.75),tex("mehero",780,1050,arts.photo("hero")))
    for x in(-3.35,3.35): S.box((1.1,.10,2.3),(x,5.16,2.2),gold); S.quad((x-.47,5.09,1.13),(.94,0,0),(0,0,2.14),tex("mwin",470,1070,arts.sky("#618cef","#ffe27a","#fff6e4"),1.0))
    S.put(lathe([(.30,0),(.30,.5),(.24,.55)],20,c=(-3.1,1.7,0)),m("ped","#7d1f2b")); S.put(T.join([E((.17,.26,.16),(-3.1,1.7,.80)),TU([(-3.1,1.56,.88),(-3.1,1.48,1.05),(-3.1,1.50,1.22)],[.09,.05,.05],12),E(.075,(-3.1,1.46,1.25)),TU([(-3.1,1.40,1.25),(-3.1,1.28,1.24)],[.035,.012],8)]),gold,True)
    for x,z in((0,4.1),): S.put(TU([(x,1.0,z),(x,1.0,5.2)],.02,8),gold); [S.put(T.join([TU([(x,1.0,z),(x+.55*math.cos(a),1.0+.55*math.sin(a),z-.12),(x+.75*math.cos(a),1.0+.75*math.sin(a),z+.10)],.022,8)]),gold,True) or S.put(E(.07,(x+.75*math.cos(a),1.0+.75*math.sin(a),z+.19),12,8),m("mbulb","#fff3b8",emit=1.8),True) for a in np.arange(8)*T.TAU/8]
    S.build(); G["day"]=[]
    grp("sofa","so",T.join([rbox((2.3,.85,.34),(0,.12,.30),.10),rbox((2.3,.24,.80),(0,.52,.62),.10),rbox((.26,.85,.56),(-1.1,.12,.42),.10),rbox((.26,.85,.56),(1.1,.12,.42),.10)]),m("sofa","#a8462c")); grp("sofa","sol",T.join([rbox((.1,.1,.14),(s*1.0,y,.07)) for s in(-1,1) for y in(-.2,.4)]),gold)
    grp("table","tb",T.join([lathe([(.70,.62),(.70,.68)],36,c=(0,-.2,0)),lathe([(.30,0),(.30,.04),(.05,.10),(.05,.62)],20,c=(0,-.2,0))]),m("tabt","#ffffff",spec=.4,rough=.3))
    grp("table","trim",TU([(.70*math.cos(a),-.2+.70*math.sin(a),.65) for a in np.linspace(0,2*PI,49)],.028,10),gold,.004)
    grp("party","ball",E(.34,(0,.9,3.05),22,14),mat("ball",hexc("#cfe6ff"),spec=.9,rough=.1,metal=.6),.008); grp("party","tab",rbox((3.4,.6,.95),(0,2.0,.47),.03),m("sofa","#a8462c")); grp("party","cups",T.join([lathe([(.05,0),(.07,.16)],14,c=(-1.3+.35*i,1.9,.95)) for i in range(8)]),m("cups_","#ff3b3b"),.005)
    grp("party","bun",T.join([(np.array([(-4+.8*i+dx,3.0,3.3-.35*math.sin((i+.5)*PI/10)+dz) for dx,dz in((-.24,0),(.24,0),(0,-.42))]),[(0,1,2)]) for i in range(0,10,2)]),m("bun1","#ffe14d",emit=.9),0); grp("party","bun2",T.join([(np.array([(-4+.8*i+dx,3.0,3.3-.35*math.sin((i+.5)*PI/10)+dz) for dx,dz in((-.24,0),(.24,0),(0,-.42))]),[(0,1,2)]) for i in range(1,10,2)]),m("bun2","#a8f02e",emit=.9),0)
def bathroom():
    S=T.Static("bath"); t=tex("bt",1280,960,arts.btiles); room(S,-2.6,2.6,-3.2,1.4,2.7,t,t,tex("bfl2",900,800,arts.checker("#9d2814","#f1e6d2",12)),m("bsk","#9d2814"),m("bcl","#ffe9d0"))
    S.put(T.join([rbox((1.9,.80,.55),(1.35,.92,.38),.16)]),m("tub","#fff6ec")); S.box((1.62,.54,.06),(1.35,.92,.63),m("water","#618cef"),.02); S.put(T.join([E(.10,(1.0+.16*i,.85+.1*(i%2),.68),12,8) for i in range(6)]),m("foam","#ffffff"),True)
    S.put(T.join([E((.09,.13,.08),(1.75,.85,.73)),E(.06,(1.75,.77,.84))]),m("duck","#ffcf1a"),True); S.put(TU([(1.75,.73,.84),(1.75,.67,.835)],[.025,.012],8),m("gor","#ff8a1f"),True)
    S.put(lathe([(.14,0),(.12,.25),(.22,.40),(.23,.43)],24,1,1.2,(-1.95,.72,0)),m("tub","#fff6ec"),True); S.box((.46,.18,.42),(-1.95,1.24,.68),m("tub","#fff6ec"),.04); S.put(lathe([(.235,.43),(.235,.47)],24,1,1.2,(-1.95,.72,0)),m("seat","#d9573f"),True)
    S.box((.95,.05,.75),(.95,1.37,1.75),m("dframe","#ffb11a")); S.quad((.52,1.335,1.42),(.86,0,0),(0,0,.66),m("mirr","#c9f6ff")); S.build(); G["_"]=[]
    cw=m("cuck","#7d1029"); cx,cz=-.45,2.02                                      # cuckoo clock with split-flap numbers
    grp("wclock","wcr",T.join([rbox((.62,.10,.06),(cx,1.32,cz+z),.015) for z in(-.145,.145)]+[rbox((.07,.10,.30),(cx+x,1.32,cz),.015) for x in(-.275,.275)]+[rbox((.60,.03,.32),(cx,1.355,cz),.0)]),cw,.005)
    grp("wclock","roof",T.join([(np.array([(cx+x*u,1.24+d,cz+.17+z*u2) for d in(0,.13) for x,z,u,u2 in((-.40,0,1,1),(.40,0,1,1),(.0,.27,1,1))]),[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2),(0,3,4,1)])]),m("cuck2","#ffb11a"),.005)
    grp("wclock","shing",T.join([rbox((.09,.02,.035),(cx+x*(.33-.075*r_),1.235,cz+.185+.052*r_),.012) for r_ in range(4) for x in(-1,1)]),m("cuck3","#ff6a4a"),.003)
    grp("wclock","hatch",(np.array([(cx+.075*math.cos(t),1.232,cz+.255+.075*math.sin(t)) for t in np.arange(22)*T.TAU/22]),[tuple(range(22))]),m("hatchm","#1c0508"),0)
    grp("goosepop","gph",T.join([E((.052,.062,.050),(0,0,0),18,12),TU([(0,.02,-.02),(0,.16,-.05)],[.032,.030],12)]),m("gw","#fffaf0"),.005,True); grp("goosepop","gpb",TU([(0,-.05,-.005),(0,-.125,-.018)],[.026,.008],12),m("gor","#ff8a1f"),.004,True); grp("goosepop","gpe",T.join([E((.010,.010,.012),(x*.034,-.046,.016),8,6) for x in(-1,1)]),m("gk","#2b1710"),0,True)
    grp("pend","pn",T.join([rbox((.014,.014,.34),(0,0,-.17),.003),lathe([(.0,-.40),(.055,-.37),(.055,-.33),(.0,-.30)],22)]),m("gold","#ffc21a",spec=.6,rough=.25),.004)
    for s in("3:05","3:06","3:07"): plate("ck"+s,"wck"+s,.46,.21,tex("wck"+s,1260,575,arts.clock(s,"#ffe9e2","#801c0a","#7d1029"),1.0),(-.45,1.305,2.02))
    grp("shower","cur",(np.array([(-1.3+.05*i,-.38+.05*math.sin(i*1.1),z) for z in(.15,1.36) for i in range(53)]),[(i,i+1,54+i,53+i) for i in range(52)]),m("curt","#ffffff"),.008,True); grp("shower","rail",TU([(-1.5,-.38,1.38),(1.5,-.38,1.38)],.03,10),m("dframe","#ffb11a"),.005); grp("shower","sh",T.join([lathe([(.17,0),(.14,.05),(.03,.10)],20,c=(.05,-.05,2.35)),TU([(.05,-.05,2.42),(.05,.25,2.62),(.05,.9,2.62)],.03,10)]),m("lampp","#9b2713"),.006)
    for k in range(26): random.seed(k); o=grp("drops",f"dr{k}",TU([(0,0,0),(0,0,.10)],[.006,.012],6),m("dropm","#618cef",emit=.9),0); o["p"]=(random.uniform(-.28,.34),random.uniform(-.28,.12),random.random())
    grp("shower","cap",E((.36,.34,.24),(0,0,.20),24,12),m("capm","#a8f02e"),.008,True,CH["boss"].neck)
def momroom():
    S=T.Static("mom"); room(S,-3,3,-3.2,1.9,2.8,tex("wpm",1500,700,arts.paper_mom),m("wpms","#8fdc5c"),tex("mfl2",900,800,arts.planks("#96562f","#a9673c",5,12)),m("msk","#e23a1e"),m("mcl","#ffcf9e"))
    S.box((1.24,.08,1.24),(1.45,1.88,1.72),m("msk","#e23a1e")); S.quad((.89,1.83,1.16),(1.12,0,0),(0,0,1.12),tex("mwn",800,800,arts.sky("#3e6b1f","#103791",None,60,"#fff0b0"),1.0)); S.box((.05,.1,1.15),(1.45,1.82,1.72),m("msk","#e23a1e"))
    for i,(x,z,k,r) in enumerate(((-2.2,1.95,"bird",.05),(-1.45,2.12,"baby",-.04),(-1.55,1.35,"bird2",.06),(-.72,2.25,"bird",-.05),(2.5,1.9,"bird2",.04))): plate("deco",f"ph{i}",.60,.70,tex("ph"+k,480,560,arts.photo(k)),(x,1.86,z)); 
    S.box((.85,.45,.75),(-1.75,1.55,.37),m("cab","#70bf38")); S.put(lathe([(.11,0),(.13,.04),(.05,.10),(.06,.30)],18,c=(-1.75,1.5,.75)),m("dframe","#ffb11a"),True); S.put(lathe([(.26,.0),(.15,.28)],22,c=(-1.75,1.5,1.05)),m("mshade","#ffe48a",emit=1.2),True); S.build()
    grp("table","mt",T.join([rbox((1.9,.75,.06),(0,-.66,.78),.03)]),m("mtab","#ffcf2e")); grp("table","mtl",T.join([rbox((.09,.09,.75),(s*.8,-.66,.37),.01) for s in(-1,1)]),m("mtabl","#e09a12")); grp("table","mm",lathe([(.06,0),(.065,.13)],20,c=(-.42,-.62,.81)),m("mmug","#164dcc"),.005)
    plate("frame","bfr",.30,.35,tex("phbaby",480,560,arts.photo("baby")),(.52,-.60,1.0),-.2,-.35); grp("frame","bfb",rbox((.34,.03,.39),(0,.02,0),.01),m("msk","#e23a1e"),.005).matrix_local=Matrix.Translation((.52,-.60,1.0))@Matrix.Rotation(-.35,4,"Z")@Matrix.Rotation(-.2,4,"X")
PLACES=dict(street=street,bedroom=bedroom,office=office,park=park,mansion=mansion,bathroom=bathroom,mom=momroom)
# ------------------------------------------------------------------ cast and phones
def cast():
    cafe.build_cast(); L=T.locks
    for n,sk,tp,hc,h in(("kid2","#f6c19c","#3dbf38","#ffb52e",.70),("kid3","#7a4a30","#f7715a","#236921",.76)):
        sh=(.305,.292,.310,2.2,.02); CH[n]=T.Char(n,hexc(sk),sh,h,dict(iris=hexc("#3a2418"),browth=24,lash=n=="kid3"),top=hexc(tp),pants=hexc("#1549c3"),shoes=hexc("#ffcf2e"),cloth=cafe.hoodie("3" if n=="kid2" else "OK","#fff3e4"),
            hair=((.235,.05,-.14),.040,L(sh,[(-10,.31,-50,.19,.05),(4,.31,34,.20,.05),(28,.30,70,.10,.045)])+([E((.13,.12,.13),(s*.30,.05,.24)) for s in(-1,1)] if n=="kid3" else [])),hairc=hexc(hc))
    sh=(.300,.290,.335,2.1,.05); CH["mom"]=T.Char("mom",hexc("#f0ac86"),sh,.95,dict(iris=hexc("#36a432"),lash=True,browth=24,blush=(.95,.3,.3)),top=hexc("#164dcc"),pants=hexc("#2a8527"),shoes=hexc("#f7715a"),cloth=cafe.cardigan,
        hair=((.262,.03,-.24),.045,L(sh,[(0,.333,-52,.17,.055),(0,.333,50,.18,.055),(-44,.30,-82,-.06,.05,.02),(44,.30,82,-.06,.05,.02)])+[E((.17,.15,.16),(0,.12,.42)),E((.05,.05,.05),(-.06,-.02,.52))]),hairc=hexc("#6e3a28"),cuff=hexc("#ffcf2e"))
def phone(owner,side,name,body,ear=False,img=None):
    p=T.add(name,T.to_mesh(name,rbox((.118,.014,.225),(0,0,0),.02),False),m(name+"b",body,spec=.5,rough=.3),CH[owner].hand[side],.004)
    p.matrix_local=Matrix.Translation((0,-.047,.095)) if ear else cafe.GRIP(1 if side==-1 else -1); G.setdefault(name,[]).append(p)
    s=quad_obj(name+"s",.106,.206,mat(name+"s",tex=img or art.img(name+"s",260,500,scr_art),emit=1.0)); s.parent=p; s.location=(0,-.0076,0); G[name].append(s)
    b=quad_obj(name+"k",.100,.208,mat("pbackx",tex=art.img("pbackx",480,1000,art.phonecase))); b.parent,b.location,b.rotation_euler=p,(0,.0076,0),(0,0,PI); G[name].append(b); return p
def scr_art(c,w,h):
    art.rgb(c,"#1a54db"); c.paint()
    for i in range(6): art.rgb(c,("#ffe92e","#f7715a","#a8f02e")[i%3]); art.rr(c,16,20+i*78,w-32,64,14); c.fill(); art.dot(c,50,52+i*78,20,"#2b1710"); art.txt(c,"+$1",86,66+i*78,38,"Lilita One",col="#2b1710")
def props():
    phone("hero",-1,"ph","#f7715a"); phone("hero",1,"phear","#f7715a",True); "mom" in CH and phone("mom",1,"momph","#133b99",True)
    for n in("pony","teen","kid","gran","lap"): phone(n,-1,"ph_"+n,{"pony":"#ff6a2b","teen":"#3f72e8","kid":"#a8f02e","gran":"#f0563b","lap":"#ffcf2e"}[n])
    hh=CH["hero"].root; t=m("brass","#ffc21a",spec=.7,rough=.2)
    G["trumpet"]=[T.add("trp",T.to_mesh("trp",T.join([TU([(0,0,0),(0,-.36,.02)],.016,10),lathe([(.016,0),(.030,.10),(.085,.18),(.10,.19)],22),TU([(0,-.06,.0),(0,-.10,-.085),(0,-.24,-.085),(0,-.28,.0)],.013,8)]+[TU([(0,-.14-.035*i,-.09),(0,-.14-.035*i,.055)],.012,8) for i in range(3)])),t,CH["hero"].neck,.004)]
    me=G["trumpet"][0].data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); a=len(TU([(0,0,0),(0,-.36,.02)],.016,10)[0]); b=a+4*22; q=co[a:b].copy(); co[a:b]=np.stack([q[:,0],-.36-q[:,2],q[:,1]+.02],1); me.vertices.foreach_set("co",co.ravel()); me.update()
    G["trumpet"][0].location=(0,-.33,-.20)
    cup=T.add("cup",T.to_mesh("cup",lathe([(.045,-.08),(.06,.08)],18)),m("cups_","#ff3b3b"),CH["beard"].hand[1],.005); cup.matrix_local=Matrix.Translation((0,-.050,.075))@Matrix.Rotation(-PI/2,4,"Y"); G["cup"]=[cup]
    k=T.add("keyx",T.to_mesh("keyx",T.join([TU([(.045*math.cos(a),-.05,.17+.045*math.sin(a)) for a in np.linspace(0,6.28,14)],.012,8),TU([(0,-.05,.125),(0,-.05,.0)],.013,8),rbox((.05,.02,.02),(.03,-.05,.01),.003),rbox((.04,.02,.02),(.025,-.05,.045),.003)])),t,CH["hero"].hand[1],.004); G["key"]=[k]
# ------------------------------------------------------------------ poses
LEG={}
def legs(c,how):
    if c.name not in LEG:
        sk={"stand":[(.090,0,.62),(.098,-.004,.36),(.104,0,.12)],"sit":[(.09,.02,.60),(.10,-.16,.60),(.105,-.30,.56),(.105,-.34,.34),(.105,-.34,.14)],"floor":[(.09,.02,.62),(.10,-.20,.64),(.12,-.40,.62),(.13,-.60,.60)]}
        rd={"stand":[.092,.076,.068],"sit":[.092,.086,.078,.07,.066],"floor":[.092,.085,.076,.068]}; LEG[c.name]={"now":None}
        for h in sk: LEG[c.name][h]=[T.to_mesh("lg",TU([(s*x,y,z) for x,y,z in sk[h]],rd[h])) for s in(-1,1)]
        for v in("stand","sit","floor"):
            for me in LEG[c.name][v]: me.materials.append(c.pm); me.materials.append(T.ink_mat())
    D=LEG[c.name]
    if D["now"]==how: return
    D["now"]=how
    for i,s in enumerate((-1,1)):
        c.legs[i*3].data=D[how][i]
        for o in c.legs[i*3+1:i*3+3]:
            o.matrix_local=Matrix() if how=="stand" else Matrix.Translation((0,-.34,0)) if how=="sit" else Matrix.Translation((s*.02,-.66,.62))@Matrix.Rotation(-1.35,4,"X")
def mir(d): 
    f,p=d; return ((-f[0],f[1],f[2]),(-p[0],p[1],p[2]))
def arms(a,t=0.,sd=0.):
    b=.006*math.sin(t*1.8+sd); r=dict()
    def R(w,h="rest",d=None): r.update(R=(w[0],w[1],w[2]+b),hr=h,dirr=d)
    def L(w,h="rest",d=None): r.update(L=(-w[0],w[1],w[2]+b),hl=h,dirl=mir(d) if d else None)
    PH=((-.93,-.18,.30),(-.12,.80,.52))
    for q in a.split("+"):
        if q=="rest": R((.27,-.05,.63)); L((.27,-.05,.63))
        elif q=="phone": L((.185,-.350,1.050),"phone",PH)
        elif q=="phoneR": R((.185,-.350,1.050),"phone",PH)
        elif q=="scroll": L((.185,-.350,1.050),"phone",PH); u=.5+.5*math.sin(t*5); R((.06,-.40,1.00+.05*u),"card",((-.45,-.5,.55),(-.3,.85,-.2)))
        elif q=="wave": u=math.sin(t*9); R((.50+.05*u,-.18,1.30),"open",((.30*u+.22,-.05,1.),(0,-1,.1)))
        elif q=="shrug": R((.40,-.24,1.00),"open",((.75,-.55,.15),(0,-.2,1.))); L((.40,-.24,1.00),"open",((.75,-.55,.15),(0,-.2,1.)))
        elif q=="desk": R((.20,-.34,.92),"flat",((-.25,-1,-.10),(0,0,-1))); L((.20,-.34,.92),"flat",((-.25,-1,-.10),(0,0,-1)))
        elif q=="type": u=.010*math.sin(t*19); R((.12,-.34,.93+u),"flat",((-.12,-1,-.2),(0,0,-1))); L((.12,-.34,.93-u),"flat",((-.12,-1,-.2),(0,0,-1)))
        elif q in("typed","typel","keys"): z=.835 if q!="typel" else .845; u=.011*math.sin(t*21) if q!="keys" else 0; v=.011*math.sin(t*17+1.) if q!="keys" else 0; R((.105+.012*math.sin(t*5),-.355,z+u),"flat",((-.12,-1,-.16),(0,0,-1))); L((.105-.012*math.sin(t*4.1),-.355,z-v),"flat",((-.12,-1,-.16),(0,0,-1)))
        elif q=="putdown": L((.36,-.10,.545),"flat",((-.10,-1,-.1),(0,0,-1))); R((.13,-.32,.74),"flat",((-.6,-.8,-.05),(0,.1,-1)))
        elif q=="film": L((.46,-.34,1.20),"phone",((-.9,-.35,.25),(-.12,.75,.55)))
        elif q=="ice": R((.20,-.33,1.04),"hold",((-.85,-.40,.12),(-.25,.95,0)))
        elif q=="icehigh": R((.52,-.10,1.36),"hold",((-.85,-.40,.12),(-.25,.95,0)))
        elif q=="ear": R((.335,-.07,1.36),"flat",((-.10,-.10,1.),(-1,-.1,0)))
        elif q=="up": R((.50,-.13,1.67),"hold",((0,-.1,1.),(0,-1,0))); L((.50,-.13,1.67),"hold",((0,-.1,1.),(0,-1,0)))
        elif q=="cheeks": R((.30,-.20,1.17),"flat",((-.18,-.12,1.),(-1,.35,0))); L((.30,-.20,1.17),"flat",((-.18,-.12,1.),(-1,.35,0)))
        elif q=="glass": R((.25,-.30,1.22),"open",((.12,0,1.),(0,-1,0))); L((.25,-.30,1.22),"open",((.12,0,1.),(0,-1,0)))
        elif q=="horn": R((.09,-.42,1.33),"hold",((-.8,-.4,.2),(-.4,.9,.1))); L((.07,-.52,1.33),"hold",((-.8,-.4,.2),(-.4,.9,.1)))
        elif q=="bed": R((.27,.12,.60)); L((.27,.12,.60))
        elif q=="selfie": L((.30,-.42,1.33),"phone",((-.9,-.35,.25),(-.12,.75,.55)))
        elif q=="point": R((.22,-.46,1.02),"card",((-.05,-1,.08),(-.9,0,-.4)))
        elif q=="key": R((.10,-.46,1.10),"card",((-.05,-1,.10),(-.9,0,-.4)))
        elif q=="lap": R((.13,-.32,.74),"flat",((-.6,-.8,-.05),(0,.1,-1))); L((.13,-.32,.74),"flat",((-.6,-.8,-.05),(0,.1,-1)))
        elif q=="hug": R((.10,-.36,1.05),"flat",((-1,-.1,.2),(0,1,0))); L((.10,-.33,.95),"flat",((-1,-.1,.2),(0,1,0)))
        elif q=="run": u=math.sin(t*13); R((.30,-.10-.22*u,.92+.10*u),"hold"); L((.30,-.10+.22*u,.92-.10*u),"hold")
        elif q=="mug": R((.16,-.36,.98),"hold",((-.85,-.4,.1),(-.3,.95,0)))
        elif q=="hipR": R((.30,-.02,.78),"hold",((-.8,.3,-.4),(0,1,0)))
    return r
F=dict(flat=dict(open=(.70,.70),brow=(.05,.05),tilt=(-.3,-.3),smile=-.05,mw=.85,blush=.45),calm=dict(open=(.86,.86),brow=(.2,.2),smile=.2),smug=dict(open=(.62,.62),brow=(.45,.05),tilt=(.25,-.1),smile=.75,mw=1.0,low=.15),happy=dict(open=(.95,.95),brow=(.6,.6),smile=.9,mw=1.15,blush=.8),grin=dict(open=(1.,1.),wide=.4,brow=(.7,.7),smile=.9,mo=.55,mw=1.25,blush=.8),
    shock=dict(open=(1.,1.),wide=1.,brow=(1.1,1.1),smile=-.1,mo=.75,mw=.55,pupil=.65),stare=dict(open=(1.,1.),wide=.8,brow=(.6,.6),smile=-.15,mw=.5,pupil=.7),worry=dict(open=(.95,.95),wide=.3,brow=(.55,.55),tilt=(-1.1,-1.1),smile=-.5,mw=.75,sweat=.8),sad=dict(open=(.72,.72),brow=(.35,.35),tilt=(-1.1,-1.1),smile=-.65,mw=.75,blush=.35),
    angry=dict(open=(.72,.72),brow=(-.5,-.5),tilt=(1.1,1.1),smile=-.7,mw=.95,blush=.9),evil=dict(open=(.66,.66),brow=(-.25,-.25),tilt=(.9,.9),smile=.95,mw=1.2,mo=.35),sleep=dict(open=(0.,0.),brow=(.0,.0),smile=.1,mo=.12,mw=.5),tired=dict(open=(.42,.42),brow=(-.05,-.05),tilt=(-.5,-.5),smile=-.3,low=.6,mw=.8),suspect=dict(open=(.50,.50),brow=(-.2,.55),tilt=(.5,0.),smile=-.25,mw=.7,low=.35),
    bored=dict(open=(.48,.48),brow=(-.1,-.1),smile=-.15,low=.3,mw=.8),tender=dict(open=(.80,.80),brow=(.5,.5),tilt=(-.9,-.9),smile=.55,mw=.85,blush=.9),oh=dict(open=(1.,1.),wide=.5,brow=(.9,.9),smile=0.,mo=.45,mw=.45))
def mixf(a,b,p):
    A,B={**T.FACE0,**(F[a] if isinstance(a,str) else a)},{**T.FACE0,**(F[b] if isinstance(b,str) else b)}
    return {k:(A[k] if isinstance(A[k],str) else lerp(A[k],B[k],p)) for k in A}
SEEN=set()
_seed={}
def P(n,x=0.,y=0.,yaw=0.,a="rest",f="flat",t=0.,look=(0.,0.),head=(0.,0.,0.),lean=(0.,0.),z=0.,leg="stand",mo=None,a2=None,p=0.,hoff=(0,0,0),blinks=True,ph=None,**fx):
    c=CH[n]; sd=_seed.setdefault(n,(sum(map(ord,n))%97)*.37); SEEN.add(n); c.show(True); legs(c,leg)
    A=arms("rest+"+a,t,sd)
    if a2 and p>0:
        B=arms("rest+"+a2,t,sd)
        for s in "RL":
            k=dict(R="r",L="l")[s]; da,db=A.get("dir"+k),B.get("dir"+k); A[s]=lerp(A[s],B[s],p)
            if da and db: A["dir"+k]=(lerp(da[0],db[0],p),lerp(da[1],db[1],p))
            elif p>.45: A["dir"+k]=db
            if p>.35: A["h"+k]=B["h"+k]
    c.pose((x,y),yaw,z,(lean[0]+1.0*wob(t,sd,.27),lean[1]+1.9*wob(t,sd+9,.23)),0,(head[0]+3.0*wob(t,sd+3,.27),head[1]+2.0*wob(t,sd+5,.30),head[2]+2.6*wob(t,sd+7,.24)),hoff,math.sin(t*1.7+sd),**A)
    q=dict(F[f]) if isinstance(f,str) else dict(f); q["look"]=look; q.update(fx)
    if mo is not None: q["mo"]=mo
    if blinks: q["open"]=cafe.eyes({**T.FACE0,**q}["open"],blink(t,sd+1.1,3.1))
    c.face(**q)
    if ph: on(ph)
def gooseP(n,x,y,yaw,hiss=False,t=0.,z=0.,roll=0.): MO.goose(gooseP_,n,x=x,y=y,yaw=yaw,hiss=hiss,t=t,z=z,roll=roll)
def gooseP_(n,x,y,yaw,hiss=False,t=0.,z=0.,roll=0.):
    r=G[n+"_r"]; r.matrix_world=Matrix.Translation((x,y,z+.012*abs(math.sin(t*7))))@Matrix.Rotation(math.radians(yaw),4,"Z")@Matrix.Rotation(math.radians(roll+2.5*math.sin(t*7)),4,"Y"); on(n); k=float(hiss); on(n+("c" if k==0 else "h")); goosepose(n,k)
    if k not in(0.,1.):   # the folded wing melts away while the raised ones open
        o=bpy.data.objects; o[n+"hwing"].hide_render=k<.06; o[n+"cwing"].hide_render=k>.45; o[n+"cwing"].matrix_local=Matrix.Translation((0,.04,.55))@Matrix.Scale(clamp(1-1.6*max(k,0)),4)@Matrix.Translation((0,-.04,-.55))
    elif k==0: bpy.data.objects[n+"cwing"].matrix_local=Matrix()
_GP={}
def goosepose(n,k):
    """0 calm, 1 attacking, anything between is a real in-between, so the lunge is one movement"""
    if _GP.get(n,1.)==k or k==0: return
    for p in("neck","head","beak","eye","brow"):
        a,b=bpy.data.objects[n+"c"+p].data,bpy.data.objects[n+"h"+p].data; q=_GP.get((n,p))
        if q is None:
            A,B=np.empty(len(a.vertices)*3,np.float32),np.empty(len(b.vertices)*3,np.float32); a.vertices.foreach_get("co",A); b.vertices.foreach_get("co",B); assert len(A)==len(B),(n,p); q=_GP[(n,p)]=(A,B)
        b.vertices.foreach_set("co",q[0]+(q[1]-q[0])*k); b.update()
    w=clamp(k*1.05,.02,1.12); bpy.data.objects[n+"hwing"].matrix_local=Matrix.Translation((0,.02,.60))@Matrix.Diagonal((.55+.45*w,.6+.4*w,w,1))@Matrix.Translation((0,-.02,-.60)) if k!=1 else Matrix()
    v=clamp(k*1.6-.6,.001,1.); bpy.data.objects[n+"htong"].matrix_local=Matrix.Translation((0,-.95*k,.90))@Matrix.Scale(v,4)@Matrix.Translation((0,.95,-.90)) if k!=1 else Matrix(); _GP[n]=k
def on(*g):
    for k in g:
        for o in G.get(k,[]): o.hide_render=False
def clear():
    for k,v in G.items():
        if isinstance(v,list) and k!="_":
            for o in v: o.hide_render=True
    for c in CH.values(): c.show(False)
    for n in LIE: CH[n].root.parent=None
    SEEN.clear(); LIE.clear()
LIE=[]
def lie(n,x=.58,y=1.04,z=.74):
    """parent matrix that puts a standing pose on its back, head to the left"""
    CH[n].root.parent=BED; BED.matrix_world=Matrix.Translation((x,y,z))@Matrix(((0,0,-1,0),(1,0,0,0),(0,-1,0,0),(0,0,0,1))); LIE.append(n)
LIGHT=dict(day=((-.55,.62,-.60),5.1,(1,.90,.74),.74,"#e3e9ff",13),gold=((-.80,.45,-.35),6.2,(1,.80,.56),.70,"#ffd9c4",14),indoor=((-.62,.55,-.58),6.2,(1,.82,.56),.76,"#ffe6da",12),night=((.45,.35,-.75),3.6,(.80,.84,1.),.80,"#a3bdf2",15),glow=((.4,.4,-.7),2.0,(.80,.86,1.),.80,"#a9c4f2",20),party=((-.3,.5,-.8),2.8,(1,.72,.52),.88,"#ffd6c4",20),warm=((-.45,-.50,-.72),2.9,(1,.80,.58),.74,"#ffd2b4",12),cold=((.45,.5,-.7),4.2,(.78,.88,1.),.70,"#b9cdf4",12))
DR=AM=None
def light(name,t=0.):
    if DR: DR.sun(name)
    if AM: AM.show(name)
    d,e,c,w,wc,f=LIGHT[name]; so=cafe.SUN["sun"]; so.data.angle=0.; so.data.shadow_filter_radius=1.2; so.data.shadow_maximum_resolution=.0004; so.data.energy,so.data.color=e,c; so.matrix_world=Vector(d).to_track_quat("-Z","Y").to_matrix().to_4x4()
    if name=="party": k_=t*2.1; H3=[(1,.36,.18),(.35,.55,1),(1,.75,.15)]; h=lerp(H3[int(k_)%3],H3[(int(k_)+1)%3],smooth(clamp((k_%1-.55)/.45))); cafe.SUN["fill"].data.color=h
    elif name=="glow": cafe.SUN["fill"].data.color=(1.,.84,.66)
    else: cafe.SUN["fill"].data.color=(1,.93,.86)
    if name=="night" and AM and AM.PL[0]=="bedroom": so.data.energy,so.data.color,wc,w,f=3.9,(1,.84,.66),"#ffc9a0",.92,18      # lamp glow keeps the orange room rich after dark
    cafe.SUN["fill"].data.energy=f; b=bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value=(*T.lin(hexc(wc)),1); b.inputs[1].default_value=w
def place_in(): return AM is not None and AM.PL[0] in('street','park','mansion')
def cam(e,a,l,u=0.,e1=None,a1=None,l1=None,t=0.,shake=0.,roll=0.):
    if AM: AM.step(t)
    if e1: e=lerp(e,(e1[0]*1.35-e[0]*.35,e1[1]*1.35-e[1]*.35,e1[2]),u) if place_in() else lerp(e,e1,u)
    if a1: a=lerp(a,a1,u)
    if l1: l=lerp(l,l1,u)
    d=.022*wob(t,77,.11); e=(e[0]+d+shake*math.sin(t*61),e[1],e[2]+.5*d+shake*math.cos(t*53)); T.camera(bpy.context.scene.camera,e,a,l,roll)
    ev,av=Vector(e),Vector(a); dv=(av-ev).normalized(); pos=av-dv*2.0+Vector((0,0,.8))+dv.cross(Vector((0,0,1)))*-1.; cafe.SUN["fill"].matrix_world=Matrix.Translation(pos)@(av-pos).to_track_quat("-Z","Y").to_matrix().to_4x4()
def build(place,width,samples):
    global BED
    import face3d, gloss
    if place=="cafe": sc=cafe.build(width,samples); face3d.build(CH); gloss.gloss(); LEGX=("lap","read"); [LEG.setdefault(n,{"now":"sit","sit":[CH[n].legs[0].data,CH[n].legs[3].data]}) for n in LEGX]
    else:
        nb=lambda:None; a,b,c=cafe.build_set,cafe.build_cast,cafe.build_props; cafe.build_set,cafe.build_cast,cafe.build_props=nb,nb,nb; sc=cafe.build(width,samples); cafe.build_set,cafe.build_cast,cafe.build_props=a,b,c; cast(); face3d.build(CH)
        PLACES[place]()
        import dress; dress.dress(place); globals()['DR']=dress; import amb; amb.build(place); globals()['AM']=amb; dress.merge(); gloss.gloss()
    props(); BED=empty("lieroot")
    return sc
