"""thumbnails, round 4: 3D faces, bigger hero, fewer things to read. thumb4.py A|B|C WIDTH SAMPLES OUT.png"""
import sys
L_,Wd,Sm,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; place={"B":"bedroom","G":"park","H":"park"}.get(L_,"street")
SRC=open(__file__.replace("thumb4","thumb3d")).read(); i=SRC.index('if place=="street":')
sys.argv=["thumb3d.py",place,str(Wd),str(Sm),out]; exec(SRC[:i])
r=random.Random(5); J=lambda *k:[(x,y,s_,d,r.uniform(-.6,.6),r.uniform(-.7,.7),r.uniform(-.6,.6)) for x,y,s_,d in k]
WOW=dict(F["grin"],wide=1.,mo=1.,mw=1.45,pupil=.62,brow=(1.,1.))
if L_=="A":      # everyone stares at one happy, shocked person
    light("gold"); on("day","deco")
    who("gran",185,3.5,"rest","suspect",26,z=-.02,look=(.7,.0),head=(10,0,0)); who("beard",1735,3.7,"rest","suspect",-24,z=-.30,look=(-.7,.0),head=(-8,0,0))
    who(H,960,2.25,"up",WOW,0,z=-.13,look=(.0,.0),head=(0,-4,5),lean=(0,3))
    cloud3(255,215,.95,3.3,0); cloud3(1665,215,.95,3.3,1)
    bills(J((70,930,.95,2.0),(420,985,.8,2.0),(1500,985,.8,2.0),(1850,930,.95,2.0),(470,610,.55,2.7),(1450,610,.55,2.7)))
    lamp((.7,-3.1,1.9),(1,.95,.88),60,.5); lamp((-1.5,-2.4,2.2),(1,.95,.88),60,.5); lamp((2.0,-2.4,2.2),(1,.95,.88),60,.5)
elif L_=="C":    # hero left, starers right
    light("gold"); on("day","deco")
    who(H,560,2.05,"up",WOW,8,z=-.13,look=(.0,.0),head=(-6,-3,-6),lean=(0,-3))
    who("beard",1330,3.9,"rest","suspect",-26,z=-.30,look=(-.8,.0),head=(-8,0,0)); who("gran",1730,3.3,"rest","suspect",-30,z=.0,look=(-.8,.0),head=(-10,0,0))
    cloud3(1240,190,.86,3.6,0); cloud3(1700,200,.92,3.2,1)
    bills(J((70,960,.95,1.9),(1010,960,.9,2.0),(1480,1000,.8,2.0),(1010,560,.55,2.7)))
    lamp((.2,-3.1,1.9),(1,.95,.88),60,.5); lamp((-1.8,-2.4,2.2),(1,.95,.88),60,.5); lamp((2.0,-2.4,2.2),(1,.95,.88),70,.5)
elif L_ in "GH":  # losing to a goose: three things only, nothing touching
    light("gold"); on("day")
    def sky2(c,w,h):      # own backdrop: sun rays and fat clouds, no buildings behind the number
        art.rgb(c,"#1a63f0"); c.paint(); cx,cy=w*.545,h*.60
        for k in range(18):
            a=k*math.pi/9; c.move_to(cx,cy); c.line_to(cx+3000*math.cos(a),cy+3000*math.sin(a)); c.line_to(cx+3000*math.cos(a+math.pi/18),cy+3000*math.sin(a+math.pi/18)); c.close_path(); art.rgb(c,"#3f8cff"); c.fill()
        for X_,Y_,q in((.36,.655,.62),(.475,.675,.6),(.585,.67,.62),(.70,.655,.7),(.27,.66,.7)):
            for col,dy in(("#a9d2ff",10),("#ffffff",0)):
                for dx,dz,rr in((-70,10,38),(-30,-14,48),(22,-22,54),(68,6,42),(0,22,50)): art.dot(c,w*X_+dx*q,h*Y_+dz*q+dy,rr*q,col)
    for o in G["day"]:
        if o.name.startswith("psky"): o.data.materials[0]=mat("psky2",tex=art.img("psky2",2800,1040,sky2),emit=1.)
    so=cafe.SUN["sun"]; so.matrix_world=Vector((.10,.80,-.42)).to_track_quat("-Z","Y").to_matrix().to_4x4(); so.data.energy=4.9
    SC=dict(F["shock"],wide=1.,mo=1.,mw=1.55,pupil=.48,brow=(1.,1.),tilt=(-.9,-.9),sweat=.9)
    who(H,480,2.55,"up",SC,16,z=-.13,look=(.80,.02),head=(12,2,-9),lean=(-5,-10),t=1.05)
    d=3.35; X.gooseP("goose",(1455-960)/FPX*d,CY+d,-72,True,.35,z=.30,roll=0)
    text3("+$9,000,000",1330,150,215,g("#2be24a"),-.03,1,"c",1.2,CAM,1.7)
    bills(J((905,900,.85,2.1),(1790,985,.8,2.1)))
    lamp((.4,-3.1,1.9),(1,.95,.88),30,.5); lamp((-1.6,-2.4,2.2),(1,.95,.88),30,.5); lamp((2.1,-2.4,2.0),(1,.95,.88),30,.5)
else:            # 3:07 AM, who is it?
    light("night"); on("lampon","pillow")
    who(H,560,2.05,"phone",dict(F["shock"],wide=1.,mo=1.,mw=1.2,sweat=.8,pupil=.5,brow=(1.,1.)),10,z=-.13,look=(.30,-.05),head=(6,2,4)); on("ph")
    text3("3:07 AM",1400,215,250,g("#ffe21a"),-.03,1,"c",.4,CAM,2.0); text3("+$1",1400,560,400,g("#2be24a"),.05,1,"c",.9,CAM,2.0)
    text3("WHO IS IT?",1400,900,200,g("#fffaf0"),-.03,1,"c",1.6,CAM,2.0)
    lamp((-.75,-2.1,1.0),(.45,.75,1.),16,.15); lamp((1.4,-2.2,2.3),(1,.92,.82),40,.5)
camfix(1.,CY,CZ); sc.render.filepath=out; bpy.ops.render.render(write_still=True); print("saved",out)
