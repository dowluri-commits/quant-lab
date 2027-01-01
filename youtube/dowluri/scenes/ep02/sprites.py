"""real 3D bubbles, balls, coins for the layer on top of the scenes. sprites.py OUTDIR W SAMPLES [only]"""
import sys, math
out,Wd,Sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4].split(",") if len(sys.argv)>4 else None; sys.argv=["shots.py","still","bathroom"]
import shots as X, bpy, os
from hosts import *
from hosts import _O
import g2d
os.makedirs(out,exist_ok=True); sc=X.build("bathroom",Wd,Sm); clear(); light("day"); sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"; sc.render.resolution_x=sc.render.resolution_y=Wd
[setattr(o,"hide_render",True) for o in bpy.data.objects if o.type in("MESH","CURVE","FONT")]
if sc.world and sc.world.node_tree: b=sc.world.node_tree.nodes["Background"]; b.inputs[0].default_value=(.80,.88,1.,1); b.inputs[1].default_value=.62
for o in bpy.data.objects:
    if o.type=="LIGHT": o.hide_render=True
def L(k,loc,e,size,col):
    l=bpy.data.lights.new(k,"AREA"); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new(k,l); o.location=loc; o.matrix_world=Matrix.Translation(loc)@(Vector((0,0,0))-Vector(loc)).to_track_quat("-Z","Y").to_matrix().to_4x4(); sc.collection.objects.link(o)
L("k1",(-2.6,-4.2,4.2),185,1.2,(1,.96,.88)); L("k2",(3.6,-2.6,-.6),40,1.6,(.55,.75,1.)); L("k3",(.5,3.,3.6),45,1.5,(1,1,1))
WW=3.4; sc.camera.data.lens=60; T.camera(sc.camera,(0,-WW*60/36,0),(0,0,0),60,0)
def shot(n): sc.render.filepath=f"{out}/{n}.png"; bpy.ops.render.render(write_still=True); print("done",n,flush=True)
want=lambda n: only is None or n in only or n.rstrip("0123456789") in only
cw=mat("spw",hexc("#ffffff"),rough=.55,spec=.25)
cl=T.add("spc",T.to_mesh("spc",T.join([E(r*.0104,(a/100,0,-b_/100),36,24) for a,b_,r in g2d.PUF]+[E((.70,.34,.40),(0,.02,.10),36,24)]),True),cw,None,.050)
ball=T.add("spb",T.to_mesh("spb",E(.13,(0,0,0),30,20),True),cw,None,.055)
def txt3(s_,col,z):
    cu=bpy.data.curves.new("tq","FONT"); cu.body=s_; cu.font=bpy.data.fonts.load(os.path.expanduser("~/.fonts/Sansita-Black.ttf")); cu.size=z; cu.extrude=.085; cu.bevel_depth=.018; cu.bevel_resolution=3; cu.resolution_u=8; cu.align_x="CENTER"; cu.align_y="CENTER"; o=bpy.data.objects.new("tq",cu); o.data.materials.append(mat("tq"+col,hexc(col),rough=.25,spec=.6)); sc.collection.objects.link(o); return o
tx=txt3("+$1","#14d62f",.84); tk=txt3("+$1","#04330d",.84); tk.data.offset=.030; tk.data.extrude=.05; tk.parent=tx; tk.location=(0,0,-.05)
q=lathe([(0,-.12),(.80,-.12),(.82,-.17),(.96,-.17),(1.,-.12),(1.,.12),(.96,.17),(.82,.17),(.80,.12),(0,.12)],64); cn=T.add("spn",T.to_mesh("spn",([(x,z,y) for x,y,z in q[0]],[f[::-1] for f in q[1]]),True),mat("spg",hexc("#ffb400"),rough=.32,spec=.35),None,.075)
for p in cn.data.polygons: p.use_smooth=math.hypot(p.center.x,p.center.z)>.97
dl=[]
for s_ in(0,1): o=txt3("$","#ff5200",1.35); o.data.extrude=.05; o.parent=cn; o.matrix_local=Matrix.Rotation(PI*s_,4,"Z")@Matrix.Translation((0,-.13,0))@Matrix.Rotation(PI/2,4,"X"); dl.append(o)
ALL=[cl,ball,tx,tk,cn]+dl
def vis(*l): [setattr(o,"hide_render",o not in l) for o in ALL]
def sway(i): a=2*PI*i/16; return Matrix.Rotation(.30*math.sin(a),4,"Z")@Matrix.Rotation(.10*math.cos(a),4,"X")
for i in range(16):
    M=sway(i); cl.matrix_world=M; tx.matrix_world=M@Matrix.Translation((-.07,-.62,.20))@Matrix.Rotation(PI/2,4,"X")
    if want("puff%d"%i): vis(cl); shot("puff%d"%i)
    if want("plus%d"%i): vis(cl,tx,tk); shot("plus%d"%i)
if want("ball"): vis(ball); shot("ball")
for i in range(24):
    if want("coin%02d"%i): cn.matrix_world=Matrix.Rotation(PI*i/24,4,"Z"); vis(cn,*dl); shot("coin%02d"%i)

# every letter and number as its own lit 3D block, white, so any colour can be put on it later
GL="0123456789,$+×ABCDEFGHIJKLMNOPQRSTUVWXYZ?!.'"
if only is None or "glyphs" in only or any(n.startswith("g_") for n in only):
    WW=1.7; T.camera(sc.camera,(0,-WW*60/36,0),(0,0,0),60,0); sc.render.resolution_x=sc.render.resolution_y=int(Wd*.6)
    PT=[x for x in only or() if x[:1]=="@"]; GL=GL[int(PT[0][1]):: int(PT[0][2])] if PT else GL
    for ch in GL:
        n="g_%04x"%ord(ch)
        if not(only is None or "glyphs" in only or n in only): continue
        a=txt3(ch,"#ffffff",1.); a.data.align_x="LEFT"; a.data.align_y="TOP_BASELINE"; a.data.extrude=.11; a.data.bevel_depth=.022; bpy.context.view_layer.update(); w_=a.dimensions.x
        k=txt3(ch,"#080504",1.); k.data.align_x="LEFT"; k.data.align_y="TOP_BASELINE"; k.data.offset=.062; k.data.extrude=.06; k.data.bevel_depth=0; k.data.materials.clear(); k.data.materials.append(mat("gink",(.02,.015,.015),emit=1.))
        M=Matrix.Translation((-.5+w_/2,0,-.36))@Matrix.Rotation(.24,4,"Z")@Matrix.Rotation(-.10,4,"X")@Matrix.Translation((-w_/2,0,0))@Matrix.Rotation(PI/2,4,"X"); a.matrix_world=M; k.matrix_world=M@Matrix.Translation((.006,-.006,-.09)); vis(); a.hide_render=k.hide_render=False; shot(n); bpy.data.objects.remove(a); bpy.data.objects.remove(k)

# ---- the little characters that used to be drawn flat: dog, pizza slice, Ohio, mom's red bird
def part(n,VF,col,par,ink=.040,rough=.42,spec=.35,loc=(0,0,0),rot=(0,0,0)):
    o=T.add(n,T.to_mesh(n,VF,True),mat("s2"+col,hexc(col),rough=rough,spec=spec),par,ink); o.matrix_local=Matrix.Translation(loc)@Matrix.Rotation(rot[2],4,"Z")@Matrix.Rotation(rot[1],4,"Y")@Matrix.Rotation(rot[0],4,"X"); ALL.append(o); return o
def eyes(par,n,x,y,z,r,look=(0,0),brow=None,col="#20140f"):
    L=[]
    for k in(-1,1):
        L.append(part(n+"w%d"%k,E((r,r*.62,r*1.12),(0,0,0),28,18),"#ffffff",par,.022,.25,.5,(k*x,y,z))); a=(k*x+look[0]*r,y-r*.42,z+look[1]*r)
        L.append(part(n+"p%d"%k,E((r*.56,r*.34,r*.62),(0,0,0),22,14),col,par,0,.2,.6,a)); L.append(part(n+"g%d"%k,E((r*.17,r*.12,r*.17),(0,0,0),12,8),"#ffffff",par,0,.3,.2,(a[0]+r*.18,a[1]-r*.27,a[2]+r*.24)))
        if brow is not None: L.append(part(n+"b%d"%k,TU([(-r*.8,0,0),(0,-.02,r*.12),(r*.8,0,0)],[r*.16,r*.20,r*.14],12),"#3a1c10",par,.012,.5,.2,(k*x,y-r*.35,z+r*1.5),(0,brow*k,0)))
    return L
def prism(P,th,bev):
    import bmesh; bm=bmesh.new(); v=[bm.verts.new((x,0,-y)) for x,y in P]; f=bm.faces.new(v); bm.normal_update(); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[g for g in r["geom"] if isinstance(g,bmesh.types.BMVert)],vec=(0,th,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=4,profile=.6,affect="EDGES"); me=bpy.data.meshes.new("pr"); bm.to_mesh(me); bm.free(); return me
def pme(n,me,col,par,ink=.05,loc=(0,0,0),rough=.45): o=T.add(n,me,mat("s2"+col,hexc(col),rough=rough,spec=.35),par,ink); o.matrix_local=Matrix.Translation(loc); ALL.append(o); return o
def group(n): o=bpy.data.objects.new(n,None); sc.collection.objects.link(o); return o
def frame_(w,px=None): global WW; WW=w; T.camera(sc.camera,(0,-WW*60/36,0),(0,0,0),60,0); sc.render.resolution_x=sc.render.resolution_y=px or Wd
if any(want(q) for q in("dog0","pizza","ohio","sohio","bird0")):
    if want("dog0"):
        frame_(3.4); g=group("dog"); g.location=(0,0,.28); A="#f39a35"; B="#8f4320"; C_="#ffe9c4"
        base=[part("dgb",E((.80,.62,.80),(0,.20,-1.28),36,24),A,g),part("dgc",E((.44,.30,.52),(0,-.30,-1.26),30,20),C_,g,0),part("dgh",E((.78,.66,.70),(0,0,0),40,28),A,g),part("dgs",E((.17,.10,.46),(0,-.555,.14),26,20),C_,g,0,.45),part("dgz",E((.40,.34,.27),(0,-.60,-.22),34,24),C_,g),part("dgn",E((.15,.11,.105),(0,-.93,-.10),24,16),"#22130d",g,0,.18,.7),part("dgk",TU([(.52*math.cos(a),.52*math.sin(a)*.9,0) for a in np.linspace(0,2*PI,40)],.085,12),"#1f55e0",g,.03,.35,.5,(0,.04,-.74)),part("dgt",E((.12,.05,.12),(0,-.52,-.90),20,14),"#ffc21a",g,.022,.2,.7)]+eyes(g,"dg",.30,-.56,.17,.185,(0,-.05),.16)+[part("dgp%d"%k,E((.24,.20,.15),(k*.34,-.42,-1.62),22,14),C_,g) for k in(-1,1)]
        for j,mo in enumerate((0,.25,.5,.75,1.)):
            jaw=[part("dgj%d"%j,E((.30,.27,.13),(0,-.50,-.36-.26*mo),28,18),C_,g)]+([part("dgm%d"%j,E((.27,.25,.05+.16*mo),(0,-.55,-.34-.13*mo),26,16),"#7d1220",g,0),part("dgu%d"%j,E((.16,.22,.05),(0,-.64,-.38-.24*mo),20,12),"#ff6f8f",g,0)] if mo else [])
            ear=[part("dge%d%d"%(j,k),E((.17,.13,.44),(0,0,-.34),26,18),B,g,.040,.5,.25,(k*.70,-.02,.40),(0,-k*(.30+.34*mo),0)) for k in(-1,1)]
            vis(*base,*jaw,*ear); shot("dog%d"%j)
    if want("pizza"):
        frame_(2.6); g=group("pz"); g.matrix_world=Matrix.Rotation(.24,4,"Z")@Matrix.Rotation(-.08,4,"X"); L=[pme("pzb",prism([(0,1.0),(-.74,-.50),(-.40,-.68),(0,-.74),(.40,-.68),(.74,-.50)],.20,.05),"#e8963a",g),pme("pzc",prism([(0,.88),(-.62,-.42),(-.34,-.56),(0,-.61),(.34,-.56),(.62,-.42)],.10,.045),"#ffcf1f",g,0,(0,-.075,0),.3),part("pzr",TU([(-.80,.08,.52),(-.42,.05,.74),(0,.04,.81),(.42,.05,.74),(.80,.08,.52)],[.13,.155,.16,.155,.13],18),"#c96a22",g,.045)]
        L+=[part("pzp%d"%i,E((r,.055,r),(x,-.10,z),24,12),"#d92a1c",g,.018,.35) for i,(x,z,r) in enumerate(((-.42,.36,.125),(.44,.34,.12),(.03,-.56,.105),(.0,.50,.085)))]+[part("pzl%d"%i,E((.05,.035,.022),(x,-.11,z),12,8),"#2f9b2a",g,0) for i,(x,z) in enumerate(((-.12,.40),(.24,-.32),(-.26,-.14)))]
        L+=eyes(g,"pz",.19,-.14,.08,.135,(0,-.12),.38)+[part("pzm",TU([(.13*math.cos(a),-.02,.12*math.sin(a)) for a in np.linspace(PI*.15,PI*.85,12)],.024,10),"#4a1410",g,0,.5,.2,(0,-.12,-.36)),part("pzt",E((.045,.035,.07),(.30,-.20,-.10),16,12),"#3fb2ff",g,.012,.1,.9)]; vis(*L); shot("pizza")
    if want("ohio") or want("sohio"):
        for nm,mood,q in(("ohio",-1,"#ff5a2a"),("sohio",1,"#ff5a2a")):
            if not want(nm): continue
            frame_(2.7); g=group(nm); g.matrix_world=Matrix.Rotation(-.22,4,"Z")@Matrix.Rotation(-.08,4,"X"); L=[pme(nm+"b",prism(g2d.OHIO,.34,.07),q,g,.05)]
            L+=eyes(g,nm,.31,-.05,.12,.20,(0,-.18 if mood<0 else 0),.38 if mood<0 else -.12)
            L+=[part(nm+"m",TU([(.19*math.cos(a),-.02,.17*math.sin(a)) for a in (np.linspace(PI*.15,PI*.85,14) if mood<0 else np.linspace(PI*1.12,PI*1.88,14))],.034,10),"#5a1010",g,0,.5,.2,(0,-.06,-.50 if mood<0 else -.20)),part(nm+"s",T.join([E((.045,.03,.045),(x,-.02,z),10,8) for x,z in((-.62,-.42),(.62,.22),(-.66,.52),(.40,-.62))]),"#ffd21c",g,.010)]+([part(nm+"t",E((.06,.045,.095),(.50,-.14,-.13),16,12),"#3fb2ff",g,.014,.1,.9)] if mood<0 else []); vis(*L); shot(nm)
    if want("bird0"):
        frame_(2.6,int(Wd*.8)); g=group("bd"); R_="#f0341f"
        L=[part("bdb",E((.62,.52,.56),(0,.05,-.22),36,24),R_,g),part("bdt",E((.40,.20,.40),(.14,-.36,-.30),30,20),"#ffd9a0",g,0),part("bdh",E((.42,.40,.40),(.26,-.05,.42),34,24),R_,g),part("bdk",T.join([TU([(.70,-.16,.44),(.86,-.20,.40),(1.0,-.23,.33)],[.115,.075,.02],14)]),"#ff9a12",g,.030),part("bdw",E((.36,.10,.24),(-.18,-.50,-.18),30,18),"#b81c12",g,.030,.45,.3,(0,0,0),(0,.35,0)),part("bdq",T.join([TU([(-.50,.05,-.18),(-.86,.05,-.06-.12*k),(-1.10,.05,.04-.20*k)],[.12,.10,.05],12) for k in range(3)]),"#b81c12",g),part("bdc",T.join([TU([(.22-.05*k,-.05,.78),(.16-.10*k,-.05,.95-.03*k),(.05-.14*k,-.05,1.04-.08*k)],[.06,.05,.02],10) for k in range(3)]),"#b81c12",g,.026),part("bdf",T.join([TU([(x,-.05,-.72),(x+.02,-.10,-1.0)],.030,8) for x in(-.12,.14)]+[TU([(x+.02,-.10,-1.0),(x+.14,-.24+.12*j,-1.03)],.024,8) for x in(-.12,.14) for j in range(3)]),"#ff9a12",g,.014)]
        L+=[part("bdw1",E((.115,.07,.125),(.44,-.38,.50),22,16),"#ffffff",g,.018,.25,.5),part("bdp1",E((.065,.045,.075),(.47,-.435,.50),18,12),"#20140f",g,0,.2,.6),part("bdg1",E((.022,.015,.022),(.485,-.475,.53),10,8),"#ffffff",g,0)]
        for i,(yaw,rl) in enumerate(((.10,.0),(-.55,.10),(PI-.45,0),(.75,-.16))): g.matrix_world=Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(rl,4,"Y"); vis(*L); shot("bird%d"%i)
