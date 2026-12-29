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
