"""thumbnails as real 3D scenes. thumb3d.py street|bedroom WIDTH SAMPLES OUT.png"""
import sys, math, random
place,Wd,Sm,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; sys.argv=["shots.py","still",place]
import shots as X, hosts as HO, bpy
from hosts import *
from hosts import _O, _hide
sc=X.build(place,Wd,Sm); X.TABLEPH=X.tableph(); clear(); X.TABLEPH.hide_render=True; [setattr(c,"hide_render",True) for c in X.TABLEPH.children]; X.NOW[0]=40.
CY,CZ=-3.4,1.25; CAM=(0.,CY,CZ); g=lambda q:rgbm(q)
def who(n,X_,d,a,f,yaw=0,top=None,**k):
    """stand someone at pixel column X_, d metres away"""
    P(n,(X_-960)/FPX*d,CY+d,yaw,a,f,k.pop("t",1.3),blinks=False,**k)
def cloud3(X_,Y,k,d,i):
    v=T.join([E(r,(x,y,z),20,14) for x,y,z,r in((0,0,0,.30),(-.30,.02,-.03,.22),(.30,.02,-.03,.23),(-.16,.0,.17,.22),(.17,.0,.18,.21),(-.14,.0,-.15,.20),(.15,.0,-.16,.20))])
    o=T.add(f"cl{i}",T.to_mesh(f"cl{i}",v,True),mat("clw",hexc("#fffdf6"),rough=.8,emit=.9),None,.016); o.visible_shadow=False; put(o,X_,Y,k,d,0,0,CAM)
    for j,(dx,dy,r) in enumerate(((.05,.40,.075),(.0,.54,.045))): b=T.add(f"cd{i}{j}",T.to_mesh(f"cd{i}{j}",E(r,(0,0,0),14,10),True),mat("clw"),None,.012); b.visible_shadow=False; put(b,X_+dx*k*FPX/d,Y+dy*k*FPX/d,k,d,0,0,CAM)
    text3("+$1"+" "*i,X_,Y+8,.34*k*FPX/d,g("#1fd63a"),0,1,"c",.6,CAM,d-.42*k)
def bills(L):
    def f(c,w,h): art.rgb(c,"#25c04a"); c.paint(); art.rgb(c,"#e9ffe0"); c.set_line_width(16); c.rectangle(22,22,w-44,h-44); c.stroke(); art.dot(c,w/2,h/2,88,"#e9ffe0"); c.select_font_face("Chango"); c.set_font_size(98); e=c.text_extents("$1"); c.move_to(w/2-e.width/2-e.x_bearing,h/2-e.height/2-e.y_bearing); art.rgb(c,"#0f8a30"); c.show_text("$1")
    fm=mat("bl3",tex=art.img("bl3",512,240,f),emit=.92)
    for i,(x,y,s_,d,rx,ry,rz) in enumerate(L):
        o=solid(f"b3{i}",.42,.20,.01,.006,fm,mat("bls",hexc("#1b9a3c"))); o.data.materials[1]=fm; b=solid(f"b3k{i}",.436,.216,.012,.004,mat("cinkm",(.03,.02,.02),emit=1.),mat("cinkm")); b.parent=o; b.location=(0,.004,0)
        o.matrix_world=Matrix.Translation(((x-960)/FPX*d,CY+d,CZ-(y-540)/FPX*d))@Matrix.Rotation(rz,4,"Z")@Matrix.Rotation(rx,4,"X")@Matrix.Rotation(ry,4,"Y")@Matrix.Scale(s_,4)
def lamp(loc,col,e,r=.3): l=bpy.data.lights.new("tl","POINT"); l.energy=e; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new("tl",l); o.location=loc; bpy.context.scene.collection.objects.link(o)
if place=="street":
    light("gold"); on("day","deco")
    who("gran",150,3.9,"rest","suspect",26,z=-.10,look=(.6,.0),head=(10,0,0)); who("beard",520,4.5,"rest","suspect",16,z=-.36,look=(.5,.0))
    who("teen",1425,4.5,"rest","bored",-18,z=-.28,look=(-.6,.0)); who("pony",1775,3.9,"rest","shock",-24,z=-.12,look=(-.6,-.1),head=(-8,0,0))
    who(H,965,2.78,"up",dict(F["grin"],wide=1.,mo=.85,mw=1.35,pupil=.7,brow=(1.,1.)),-4,z=-.06,look=(.0,-.05),head=(4,-3,6),lean=(0,3))
    cloud3(190,165,.70,3.6,0); cloud3(560,150,.62,4.0,1); cloud3(1385,150,.62,4.0,2); cloud3(1735,165,.70,3.6,3)
    text3("+$1    ",345,960,265,g("#2be24a"),.08,1,"c",.2,CAM,1.9); text3("+$1     ",1610,960,265,g("#2be24a"),-.08,1,"c",2.4,CAM,1.9)
    r=random.Random(5); bills([(x,y,s_,d,r.uniform(-.6,.6),r.uniform(-.7,.7),r.uniform(-.6,.6)) for x,y,s_,d in((50,830,.8,2.1),(640,1000,.8,2.05),(1290,1010,.8,2.05),(1868,880,.8,2.1),(690,700,.6,2.7),(1235,730,.6,2.7))])
    lamp((.7,-3.1,1.9),(1,.95,.88),70,.5); lamp((-1.5,-2.4,2.2),(1,.95,.88),60,.5); lamp((2.2,-2.0,2.2),(1,.95,.88),50,.5)
else:
    light("night"); on("lampon","pillow")
    who(H,560,2.25,"phone",dict(F["shock"],wide=1.,mo=.6,sweat=.8,pupil=.6),10,z=-.13,look=(.35,.25),head=(6,2,4)); on("ph")
    text3("3:07 AM",1370,235,235,g("#ffe21a"),-.03,1,"c",.4,CAM,2.0)
    import g2d
    def face(c): g2d.rgb(c,"#fff8ec"); c.paint(); g2d.disc(c,150,140,98,"#ff3a1c"); g2d.lab(c,"?",150,198,170,g2d.WHITE,g2d.F.HEAD,b=False); g2d.lab(c,"+$1",590,212,210,"#17b83a",g2d.F.HEAD,b=False)
    o,b,im=card("thb",900,280,face,g("#fff8ec"),60,60,1.); d=2.0; put(o,1390,540,.96*1000*d/FPX,d,.05,-.10,CAM); b.hide_render=False
    text3("WHO IS IT?",1375,900,190,g("#fffaf0"),-.03,1,"c",1.6,CAM,2.0)
    lamp((-.75,-2.1,1.0),(.45,.75,1.),16,.15); lamp((1.4,-2.2,2.3),(1,.92,.82),40,.5)
camfix(1.,CY,CZ); sc.render.filepath=out; bpy.ops.render.render(write_still=True); print("saved",out)
