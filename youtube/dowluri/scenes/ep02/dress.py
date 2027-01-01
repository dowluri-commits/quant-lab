"""the detail layer: surface texture, corner and contact shade, sunlight patterns and set dressing for every place"""
import math, random, os
import bpy, numpy as np
from mathutils import Matrix, Vector
import world as Q, arts, art, toon3d as T
from world import m, E, TU, rbox, lathe, tex, grp, G
PI=math.pi; TAU=2*PI; R=random.Random
COL=("#f7715a","#ffb11a","#1c55dc","#1751d6","#a8f02e","#ff7a1f","#1549c1","#fff0dc","#1646b4","#f7715a")
J=T.join
# ---- surface texture: a tiling map projected from three sides and multiplied over the colour
def tile(kind,n=768):
    rs=np.random.default_rng(len(kind)*7+3); fx=np.fft.fftfreq(n)[:,None]*n; fy=np.fft.fftfreq(n)[None]*n
    def noise(lo,hi,sx=1.,sy=1.):
        r=np.hypot(fx*sx,fy*sy); f=np.fft.fft2(rs.normal(size=(n,n)))*np.exp(-(r/hi)**2)*(1-np.exp(-(r/lo)**2)); z=np.fft.ifft2(f).real; return z/z.std()
    if kind=="wood": a=.94+.055*noise(3,60,1.,14.)+.03*noise(1,8,1.,5.)
    elif kind=="cloth": y,x=np.mgrid[:n,:n]; a=.95+.035*np.sin(x*TAU/6)*np.sin(y*TAU/6)+.03*noise(1,9)+.006*noise(60,200)
    elif kind=="stone": a=.92+.06*noise(1,10)+.015*noise(20,90)-.10*np.clip(noise(4,30)-1.7,0,1)
    else: a=.96+.030*noise(1,6)+.007*noise(30,120)
    a=np.clip(a,.62,1.12); im=bpy.data.images.new("tl_"+kind,n,n,alpha=False,float_buffer=True); px=np.ones((n,n,4),np.float32); px[...,:3]=a[...,None]; im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(px.ravel()); im.pack(); return im
_T={}
def pattern(kind,w=1024):
    """coloured relief patterns, multiplied over the base colour and wrapped around the object"""
    import cairo
    def f(c,W,H):
        rd=R(5); c.set_source_rgb(1,1,1); c.paint()
        if kind=="quilt":
            q=("#ffffff","#ffd98a","#f7715a","#618cef","#bcfff2","#c8f59a"); s=W/6
            for i in range(6):
                for j in range(6):
                    k=(i*2+j*5+(i*j)%3)%6; art.rgb(c,q[k]); c.rectangle(i*s,j*s,s,s); c.fill(); art.rgb(c,q[(k+3)%6]); X,Y=(i+.5)*s,(j+.5)*s; u=(i+j)%3
                    if u==0: [art.dot(c,X+s*.24*a,Y+s*.24*b,s*.085,q[(k+3)%6]) for a in(-1,0,1) for b in(-1,0,1)]
                    elif u==1: arts.poly(c,[(X,Y-s*.36),(X+s*.36,Y),(X,Y+s*.36),(X-s*.36,Y)],q[(k+3)%6]); arts.poly(c,[(X,Y-s*.18),(X+s*.18,Y),(X,Y+s*.18),(X-s*.18,Y)],q[(k+1)%6])
                    else: [(c.rectangle(i*s+s*(.10+.22*a),j*s+4,s*.10,s-8),c.fill()) for a in range(4)]
            c.set_source_rgba(.2,.06,.3,.55); c.set_line_width(4); c.set_dash([11,8]); [(c.move_to(i*s,0),c.line_to(i*s,H),c.move_to(0,i*s),c.line_to(W,i*s),c.stroke()) for i in range(7)]
        elif kind=="tuft":
            s=W/8; c.set_line_width(9)
            for i in range(-1,9):
                for j in range(-1,9): X,Y=(i+.5*(j%2))*s,j*s; g=cairo.RadialGradient(X+s*.5,Y,2,X+s*.5,Y,s*.75); g.add_color_stop_rgba(0,1,1,1,.0); g.add_color_stop_rgba(1,.25,.10,.40,.22); c.set_source(g); c.rectangle(X,Y-s,s,2*s); c.fill()
            c.set_source_rgba(.22,.08,.36,.42)
            for k in range(-16,17): c.move_to(k*s,0); c.line_to(k*s+H/2,H); c.move_to(k*s,H); c.line_to(k*s+H/2,0)
            c.stroke()
            for i in range(-1,9):
                for j in range(17): art.dot(c,(i+.5*(j%2))*s,j*s/1.0,s*.075,"#ffd98a")
        elif kind=="damask":
            s=W/4
            for i in range(-1,5):
                for j in range(5):
                    X,Y=(i+.5+.5*(j%2))*s,(j+.5)*s; c.save(); c.translate(X,Y); 
                    for sg in(-1,1):
                        c.set_source_rgba(.02,.16,.24,.36); c.move_to(0,-s*.46); c.curve_to(sg*s*.34,-s*.30,sg*s*.02,-s*.12,sg*s*.30,0); c.curve_to(sg*s*.40,s*.18,sg*s*.10,s*.26,0,s*.46); c.close_path(); c.fill()
                        c.set_source_rgba(1,.86,.45,1); c.set_line_width(5); c.move_to(sg*s*.06,s*.20); c.curve_to(sg*s*.30,s*.16,sg*s*.30,-s*.12,sg*s*.12,-s*.10); c.stroke(); art.dot(c,sg*s*.12,-s*.08,8,"#ffe0a0")
                    art.dot(c,0,0,s*.06,"#ffe0a0"); c.restore()
        elif kind=="inlay":        # table top: sunburst, checker ring, stars. centre sits at world (0,-.2)
            for X in(.143*W,1.143*W):
                for Y in(0,H):
                    c.save(); c.translate(X,Y); r=W*.5
                    art.rgb(c,"#1549d8"); c.arc(0,0,r*1.02,0,7); c.fill()
                    for k in range(48): art.rgb(c,"#ffffff" if k%2 else "#1238a8"); c.move_to(0,0); c.arc(0,0,r*.93,k*TAU/48,(k+1)*TAU/48); c.close_path(); c.fill()
                    art.rgb(c,"#e8321c"); c.arc(0,0,r*.80,0,7); c.fill()
                    for k in range(24): art.rgb(c,"#ffd21c" if k%2 else "#ff7a12"); c.move_to(0,0); c.arc(0,0,r*.74,k*TAU/24,(k+1)*TAU/24); c.close_path(); c.fill()
                    art.rgb(c,"#1549d8"); c.arc(0,0,r*.36,0,7); c.fill()
                    arts.poly(c,[((r*.30 if k%2==0 else r*.13)*math.sin(k*PI/8),-(r*.30 if k%2==0 else r*.13)*math.cos(k*PI/8)) for k in range(16)],"#ffffff")
                    for k in range(12): art.dot(c,r*.77*math.cos(k*TAU/12),r*.77*math.sin(k*TAU/12),r*.028,"#ffe92e")
                    c.restore()
        elif kind=="zig":          # turned-back edge of the quilt: zigzags
            art.rgb(c,"#ffd21c"); c.paint(); s=W/12
            for j in range(7):
                art.rgb(c,("#ff7a12","#ffffff","#e8321c")[j%3]); c.set_line_width(H*.028); c.set_line_join(1); c.move_to(-s,(j+.5)*H/6)
                for i in range(27): c.line_to((i-1)*s*.5,(j+.5)*H/6+(H*.030 if i%2 else -H*.030))
                c.stroke()
        elif kind=="pstripe":      # pillow: candy stripes with little stars
            art.rgb(c,"#fff7e2"); c.paint(); s=W/8
            for i in range(8):
                art.rgb(c,"#1f55e0" if i%2 else "#fff7e2"); c.rectangle(i*s,0,s,H); c.fill()
                art.rgb(c,"#ff5a2a"); c.rectangle(i*s-7,0,14,H); c.fill()
                for j in range(8): arts.poly(c,[((i+.5)*s+(s*.24 if k%2==0 else s*.10)*math.sin(k*PI/5),(j+.5*(i%2)+.25)*s-(s*.24 if k%2==0 else s*.10)*math.cos(k*PI/5)) for k in range(10)],"#ffd21c" if i%2 else "#2f9bff")
        elif kind=="ducks":        # shower curtain: rubber ducks on waves
            art.rgb(c,"#e8321c"); c.paint(); s=W/4
            for j in range(8):
                art.rgb(c,"#ff7a12" if j%2 else "#c81e14"); c.set_line_width(H*.022); c.move_to(-20,j*H/8)
                for i in range(65): c.line_to(i*W/64,j*H/8+math.sin(i*TAU/8)*H*.012)
                c.stroke()
            for j in range(4):
                for i in range(-1,5):
                    c.save(); c.translate((i+.5+.5*(j%2))*s,(j+.5)*s); c.scale(s*.0036*(1 if j%2 else -1),s*.0036)
                    for q,k in(("#2a1a12",9),("#ffdf1c",0)):
                        art.rgb(c,q); c.save(); c.scale(1,.62); c.arc(0,38,62+k,0,7); c.restore(); c.fill(); c.arc(36,-26,34+k,0,7); c.fill(); c.move_to(-40-k,30); c.line_to(-86-k*1.5,-8-k); c.line_to(-30,8-k); c.close_path(); c.fill()
                    art.rgb(c,"#ff7a12"); c.save(); c.translate(76,-20); c.scale(1,.5); c.arc(0,0,17,0,7); c.restore(); c.fill(); art.dot(c,44,-36,6,"#2a1a12"); art.rgb(c,"#ffb400"); c.set_line_width(7); c.arc(-8,14,26,.2,2.8); c.stroke(); c.restore()
        elif kind=="sprinkle":     # ice cream truck paint
            art.rgb(c,"#1f9bff"); c.paint(); c.set_line_cap(1); q=("#ffffff","#ffe92e","#ff3b2a","#7be01e","#ff8a12","#1238c8"); pts=[]
            while len(pts)<74:
                x,y=rd.uniform(0,W),rd.uniform(0,H)
                if all(min(abs(x-a),W-abs(x-a))**2+min(abs(y-b),H-abs(y-b))**2>(W*.092)**2 for a,b in pts): pts.append((x,y))
            for k,(x,y) in enumerate(pts):
                a=rd.uniform(0,PI); l=W*.017
                for ox in(-W,0,W):
                    for oy in(-H,0,H): art.rgb(c,q[k%6]); c.set_line_width(W*.017); c.move_to(x+ox-l*math.cos(a),y+oy-l*math.sin(a)); c.line_to(x+ox+l*math.cos(a),y+oy+l*math.sin(a)); c.stroke()
        elif kind=="glass":        # car windows: sky, clouds and a glint
            g=cairo.LinearGradient(0,0,0,H*.5)
            for a,k in((0,"#0f3fd0"),(.5,"#2f9bff"),(1,"#9fe0ff")): g.add_color_stop_rgb(a,*[int(k[z:z+2],16)/255 for z in(1,3,5)])
            g.set_extend(cairo.EXTEND_REFLECT); c.set_source(g); c.paint()
            for i in range(-6,8): c.set_source_rgba(1,1,1,.55 if i%2 else .30); c.set_line_width(W*(.05 if i%2 else .018)); c.move_to(i*W*.25,H); c.line_to(i*W*.25+H*.6,0); c.stroke()
    n="pt_"+kind; im=art.img(n,w,w,f); return im
PATT=dict(pilw=("pstripe",1.6),blanf=("zig",2.2),blan=("quilt",1.15),sofa=("tuft",1.0),mwall=("damask",.62),mwalls=("damask",.62),tabt=("inlay",.714),curt=("ducks",1.25),tbody=("sprinkle",.55),cwin=("glass",.8))
KIND=dict(wood=("bench","trunk","step","hboard","bframe","odesk","cab","mtab","mtabl","shelfw","post","dframe","bskirt","crate","pianow","gdk","gdk2"),cloth=("sofa","blan","blanf","pilw","mattr","curt","carpet","rug","part","towel","velv","cush"),stone=("road","kerb","col","stair","rock","ped","planter","mfl"))
def surface(o):
    for sl in o.material_slots:
        mt=sl.material
        if not mt or mt.get("dt") or mt.name in("INK",) or not mt.node_tree: continue
        mt["dt"]=1; nt=mt.node_tree; b=next((x for x in nt.nodes if x.type in("BSDF_DIFFUSE","BSDF_PRINCIPLED")),None)
        if b is None: continue
        nm=mt.name.split(".")[0]; pk=PATT.get(nm); k=pk[0] if pk else next((k for k,v in KIND.items() if nm in v),"plain"); _T.setdefault(k,None); _T[k]=_T[k] or (pattern(k) if pk else tile(k))
        s=b.inputs[0]; ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=_T[k]; ti.projection="BOX"; ti.projection_blend=.15; g=nt.nodes.new("ShaderNodeNewGeometry"); mp=nt.nodes.new("ShaderNodeVectorMath"); mp.operation="SCALE"; mp.inputs[3].default_value=pk[1] if pk else dict(plain=.55,wood=.8,cloth=1.6,stone=.6)[k]
        nt.links.new(g.outputs["Position"],mp.inputs[0]); nt.links.new(mp.outputs[0],ti.inputs[0]); mu=nt.nodes.new("ShaderNodeMix"); mu.data_type="RGBA"; mu.blend_type="MULTIPLY"; mu.inputs[0].default_value=1.
        if s.is_linked: f=s.links[0].from_socket; nt.links.new(f,mu.inputs[6])
        else: mu.inputs[6].default_value=s.default_value[:]
        nt.links.new(ti.outputs[0],mu.inputs[7]); nt.links.new(mu.outputs[2],s)
# ---- soft shade in corners and under things
def shade(kind,a,col="#10307a"):
    n=f"sh_{kind}_{a}"; 
    if n in _T: return _T[n]
    im=bpy.data.images.new(n,256,256,alpha=True); y,x=np.mgrid[:256,:256]/255.; f=(1-y)**2.2 if kind=="lin" else np.clip(1-np.hypot(x-.5,y-.5)*2,0,1)**1.35; px=np.zeros((256,256,4),np.float32); px[...,3]=f*a; im.pixels.foreach_set(px.ravel()); im.pack()
    mt=bpy.data.materials.new(n); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=im; ti.extension="EXTEND"; e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*T.lin(T.hexc(col)),1); t=nt.nodes.new("ShaderNodeBsdfTransparent"); x=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs["Alpha"],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); mt.surface_render_method="BLENDED"; mt["dt"]=1; _T[n]=mt; return mt
UN=[]; CO=[]
def under(S,x,y,w,d,a=.55,z=.012): UN.append((x,y,w,d,a,z))
def corners(S,x0,x1,y0,y1,zt,a=.42): CO.append((x0,x1,y0,y1,zt,a))
def bake():
    """soft contact shade as part of the surfaces: a top-down map for everything that faces up near the floor, a height ramp for the walls"""
    if not UN and not CO: return
    n=1024; R_=12.; g=(np.arange(n)+.5)/n*2*R_-R_; X,Y=np.meshgrid(g,g); A=np.zeros((n,n))
    for x,y,w,d,a,z in UN:
        if z<.3: r=np.hypot((X-x)/(w/2),(Y-y)/(d/2)); A=1-(1-A)*(1-a*np.clip(1-r,0,1)**1.35)
    for x0,x1,y0,y1,zt,a in CO:
        A=1-(1-A)*(1-a*np.clip(1-(y1-Y)/1.1,0,1)**2.2*(Y<y1+.1))
        for q in(X-x0,x1-X): A=1-(1-A)*(1-a*.8*np.clip(1-q/.8,0,1)**2.2*(q>-.1))
    px=np.ones((n,n,4),np.float32); tint=np.array([.10,.13,.13]); px[...,:3]=1-A[...,None]*(1-tint); im=bpy.data.images.new("shademap",n,n,alpha=False,float_buffer=True); im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(px.ravel()); im.pack()
    fl,wa=set(),set()
    for o in bpy.data.objects:
        if o.type!="MESH" or o.parent or o.name.startswith(("gobo","goose")): continue
        for q in o.data.polygons:
            if q.area<3.: continue
            c=o.matrix_world@q.center; k=o.material_slots[q.material_index].material if q.material_index<len(o.material_slots) else None
            if k is None or k.name=="INK": continue
            if abs(q.normal.z)>.9 and c.z<.06: fl.add(k)
            elif CO and abs(q.normal.z)<.1 and abs(o.matrix_world.translation.z)<.01 and c.y<CO[0][3]+.2 and c.y>CO[0][2]-.2: wa.add(k)
    for k,wall in [(k,0) for k in fl]+[(k,1) for k in wa-fl]:
        nt=k.node_tree; b=next((x for x in nt.nodes if x.type in("BSDF_DIFFUSE","BSDF_PRINCIPLED")),None)
        if b is None: continue
        ge=nt.nodes.new("ShaderNodeNewGeometry"); mu=nt.nodes.new("ShaderNodeMix"); mu.data_type="RGBA"; mu.blend_type="MULTIPLY"; mu.inputs[0].default_value=1.; s_=b.inputs[0]
        if s_.is_linked: nt.links.new(s_.links[0].from_socket,mu.inputs[6])
        else: mu.inputs[6].default_value=s_.default_value[:]
        if not wall:
            v=nt.nodes.new("ShaderNodeVectorMath"); v.operation="MULTIPLY_ADD"; v.inputs[1].default_value=(1/(2*R_),)*3; v.inputs[2].default_value=(.5,)*3; ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=im; ti.extension="EXTEND"; nt.links.new(ge.outputs["Position"],v.inputs[0]); nt.links.new(v.outputs[0],ti.inputs[0]); f=ti.outputs[0]
        else:
            zt,a=CO[0][4:]; sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(ge.outputs["Position"],sp.inputs[0]); mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=0.; mr.inputs[2].default_value=zt; nt.links.new(sp.outputs[2],mr.inputs[0]); cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp; e.interpolation="EASE"
            for pos,v in((0.,1-a*.9),(min(.45,.9/zt),1.),(max(.55,1-.75/zt),1.),(1.,1-a*.9)):
                q=e.elements[0] if pos==0. else e.elements[1] if pos==1. else e.elements.new(pos); q.color=(v,min(1,v*1.02),min(1,v*1.02),1)
            nt.links.new(mr.outputs[0],cr.inputs[0]); f=cr.outputs[0]
        nt.links.new(f,mu.inputs[7]); nt.links.new(mu.outputs[2],s_)
# ---- sunlight patterns: an unseen frame between the sun and the set
def gobo(kind,names,ctr=(0,0,1.),dist=9.,seed=1):
    """kind: blinds | panes | tall | leaves. one per light direction, switched on by light()"""
    r=R(seed); V=[]
    def b(x,y,w,h): V.append(rbox((w,h,.03),(x,y,0),.0))
    if kind=="leaves":
        for i in range(330):
            x,y=r.uniform(-8,8),r.uniform(-7,7)
            if abs(x)<1.7 and abs(y)<1.5 and r.random()<.75: continue
            a=r.uniform(0,TAU); q=r.uniform(.10,.24); [V.append((np.array([(x+z+q*math.cos(t)*math.cos(a+z)-q*.42*math.sin(t)*math.sin(a+z),y+v+q*math.cos(t)*math.sin(a+z)+q*.42*math.sin(t)*math.cos(a+z),0) for t in np.arange(10)*TAU/10]),[tuple(range(10))])) for z,v in((0,0),(r.uniform(-.3,.3),r.uniform(-.3,.3)),(r.uniform(-.3,.3),r.uniform(-.3,.3)),(r.uniform(-.4,.4),r.uniform(-.4,.4)))]
    else:
        w,h,gx,gy=dict(blinds=(2.1,2.3,.55,.7),panes=(1.5,1.7,.8,.8),tall=(1.35,3.2,.95,.7))[kind]
        for i in range(-5,6): b(i*(w+gx)+(w+gx)/2,0,gx,18)
        for j in range(-4,5): b(0,j*(h+gy)+(h+gy)/2,26,gy)
        if kind=="blinds": [b(0,-9+.20*k,26,.085) for k in range(90)]
        else: [b(i*(w+gx),0,.07,18) for i in range(-5,6)]; [b(0,j*(h+gy)+f*h,26,.07) for j in range(-4,5) for f in((0,) if kind=="panes" else(-.25,0,.25))]
    me=T.to_mesh("gobo_"+names[0],J(V),False); o=T.add("gobo_"+names[0],me,m("goboM","#000000"),None,0); d=Vector(Q.LIGHT[names[0]][0]).normalized(); o.matrix_world=Matrix.Translation(Vector(ctr)-d*dist)@d.to_track_quat("-Z","Y").to_matrix().to_4x4(); o.visible_camera=False
    for n in names: GOB[n]=o
GOB={}
def sun(name):
    for o in set(GOB.values()): o.hide_render=True
    if name in GOB: GOB[name].hide_render=False
def canopy(S,balls,a,b,seed=1,dens=330):
    """leafy tree crown: dark cores covered in small overlapping leaves"""
    rs=np.random.default_rng(seed+50); ca,cb=np.array(T.hexc(a)),np.array(T.hexc(b)); H=lambda v:"#%02x%02x%02x"%tuple(int(255*min(1,max(0,q))) for q in v); cols=[H(ca*.72),H(ca),H(ca*.45+cb*.55),H(cb*1.04+.05)]; core=H(ca*.58)
    ctr=np.mean([p for _,p in balls],0); V=[[],[],[],[]]
    for r,p in balls:
        S.put(E(r*.93,p,20,12),m("core"+core,core),True); n=int(dens*(r/.5)**2); d=rs.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; P=np.array(p)+d*r*rs.uniform(.93,1.07,(n,1))
        u=np.cross(d,rs.normal(size=(n,3))); u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(d,u); tilt=rs.uniform(.15,.75,(n,1)); u=u*np.cos(tilt)+d*np.sin(tilt); L=rs.uniform(.06,.105,(n,1))*max(.8,r/.5); w=L*rs.uniform(.38,.55,(n,1)); q=np.clip((d[:,2]*.9+rs.normal(size=n)*.45+1.2)/2.4*4,0,3.99).astype(int)
        A=np.stack([P-u*L*.4,P+v*w+u*L*.25,P+u*L,P-v*w+u*L*.25],1)
        for k in range(4): V[k].append(A[q==k])
    for k in range(4): z=np.concatenate(V[k]).reshape(-1,3); S.put((z,[(4*j,4*j+1,4*j+2,4*j+3) for j in range(len(z)//4)]),m("lv"+cols[k],cols[k]))
# ---- things to fill a room with
def books(S,x,y,z,w,rd,h=.30,d=.20,ax=0):
    q=0.
    while q<w-.03:
        t=rd.uniform(.028,.062); hh=h*rd.uniform(.66,.98); k=rd.random(); c=(x+q+t/2,y,z+hh/2) if not ax else (x,y+q+t/2,z+hh/2); s=(t*.92,d*rd.uniform(.75,1.),hh) if not ax else (d*rd.uniform(.75,1.),t*.92,hh)
        if k<.86: q0=rd.choice(COL); S.put(rbox(s,c,.006),m(q0,q0)); k<.4 and S.put(rbox((s[0]*1.03,s[1]*1.02,hh*.10),(c[0],c[1],z+hh*.74),.0),m("#fff0dc","#fff0dc"))
        q+=t if k<.86 else .07
def pot(S,x,y,z=0.,s=1.,kind=0,seed=1):
    rd=R(seed); S.put(lathe([(.10*s,0),(.15*s,.22*s),(.165*s,.22*s),(.165*s,.26*s),(.13*s,.26*s)],20,c=(x,y,z)),m(f"pot{seed%3}",("#f7715a","#ffb11a","#1549c1")[seed%3]),True)
    for i in range(9 if kind==0 else 14):
        a=i*2.4+rd.random()*.5; l=rd.uniform(.35,.62)*s; e=rd.uniform(.12,.30)*s*(1 if kind==0 else .7); p=[(x,y,z+.24*s),(x+e*.5*math.cos(a),y+e*.5*math.sin(a),z+.24*s+l*.75),(x+e*1.35*math.cos(a),y+e*1.35*math.sin(a),z+.24*s+l*(.80 if kind==0 else 1.05))]
        S.put(Q.ST(p,[.018*s,.050*s,.006*s],8,.35,5),m(f"lf{i%2}",("#1646b4","#3fcf6a")[i%2]),True)
def jar(S,x,y,z,rd,s=1.): q=rd.choice(COL); S.put(lathe(rd.choice(([(.045,0),(.05,.10),(.02,.14),(.022,.18)],[(.05,0),(.055,.12),(.055,.13)],[(.02,0),(.07,.06),(.05,.13),(.03,.16)])) if s==1. else [(.045*s,0),(.05*s,.10*s),(.02*s,.14*s),(.022*s,.18*s)],16,c=(x,y,z)),m(q,q),True)
def shelf(S,x,y,w,rows,z0=0.,rh=.40,seed=1,d=.30,col="#e33112",back="#8f1f0b"):
    """bookcase against the back wall, filled"""
    rd=R(seed); f=m("shw"+col,col); H=rows*rh; S.box((w,.03,H),(x+w/2,y+d/2-.015,z0+H/2),m("shb"+back,back),0)
    for i in range(rows+1): S.box((w+.06,d,.035),(x+w/2,y,z0+i*rh),f,.006)
    for s in(0,1): S.box((.04,d,H),(x+s*w,y,z0+H/2),f,.006)
    for i in range(rows):
        z=z0+i*rh+.018; q=.05
        while q<w-.25:
            k=rd.random()
            if k<.55: ww=min(w-q-.05,rd.uniform(.25,.5)); books(S,x+q,y,z,ww,rd,rh*.86,d*.7); q+=ww+.03
            elif k<.75: c=rd.choice(COL); S.box((.26,d*.8,rh*.55),(x+q+.13,y,z+rh*.275),m(c,c),.015); S.box((.09,.02,.05),(x+q+.13,y-d*.40,z+rh*.34),m("#fff0dc","#fff0dc")); q+=.31
            else: [jar(S,x+q+.07+.13*j,y-.02,z,rd) for j in range(2)]; q+=.28
def frame(S,x,y,z,w,h,t,fr="gold",ax=0):
    """picture; ax=0 back wall, -1 left wall, 1 right wall"""
    f=m(fr,"#ffc21a"); b=.045
    if ax==0: S.box((w+2*b,.05,h+2*b),(x,y,z),f,.01); S.quad((x-w/2,y-.031,z-h/2),(w,0,0),(0,0,h),t)
    else: S.box((.05,w+2*b,h+2*b),(x,y,z),f,.01); S.quad((x-ax*.031,y-w/2 if ax<0 else y+w/2,z-h/2),(0,w if ax<0 else -w,0),(0,0,h),t)
def curtain(S,x,y,z0,z1,w,c,n=7):
    k=n*8; V=[(x-w/2+w*i/k,y-.05-.045*math.sin(i/8*TAU),z) for z in(z0,z1) for i in range(k+1)]; S.put((np.array(V),[(i,i+1,k+2+i,k+1+i) for i in range(k)]),m(c,c),True)
def rug(S,x,y,w,d,a,b,c):
    S.box((w,d,.02),(x,y,.012),m("rug"+a,a),.01); S.box((w-.16,d-.16,.006),(x,y,.024),m("rug"+b,b),0); S.box((w-.34,d-.34,.006),(x,y,.028),m("rug"+c,c),0)
    n=int(w/.07); S.put(J([rbox((.022,.07,.008),(x-w/2+.035+i*.07,y+s*(d/2+.03),.012),0) for i in range(n) for s in(-1,1)]),m("fringe","#fff0dc"))
def lights(S,p0,p1,n,sag=.18,swags=3):
    p0,p1=np.array(p0,float),np.array(p1,float); P=[p0+(p1-p0)*u-np.array([0,0,sag*abs(math.sin(u*PI*swags))]) for u in np.linspace(0,1,n*3+1)]; S.put(TU(P,.007,6),m("wire","#2b1710"))
    for i,p in enumerate(P[1::3]): q=("#ffe14d","#f7715a","#618cef","#a8f02e")[i%4]; S.put(E(.032,tuple(p-np.array([0,0,.035])),10,7),m("bulb"+q,q,emit=1.7),True)
def papers(S,x,y,z,n,rd,w=.21,h=.29):
    for i in range(n): S.box((w,h,.005),(x+rd.uniform(-.015,.015),y+rd.uniform(-.015,.015),z+.005*i),m(("#fff6e4","#ffe9b8","#d9f6ff")[i%3],("#fff6e4","#ffe9b8","#d9f6ff")[i%3]),0,rd.uniform(-.2,.2))
def notes(S,x0,x1,y,z0,z1,n,rd):
    for i in range(n): x,z=rd.uniform(x0,x1),rd.uniform(z0,z1); q=("#ffe14d","#f7715a","#618cef","#b9f56b")[i%4]; s=rd.uniform(.075,.11); S.quad((x,y-.001*i,z),(s,0,.01*rd.uniform(-1,1)),(0,0,s),m(q,q)); S.quad((x+.015,y-.001*i-.002,z+s*.55),(s*.65,0,0),(0,0,.008),m("wire","#2b1710")); S.quad((x+.015,y-.001*i-.002,z+s*.35),(s*.45,0,0),(0,0,.008),m("wire","#2b1710"))
# ---- places
def d_street(S):
    rd=R(4); s=17/6; H=5.2; tops=[.03+.09*(i%3) for i in range(6)]; fr=["#236921","#fff3d6","#fff3d6","#ffd0e4","#fff3d6","#236921"]; ac=["#ffd23f","#f7715a","#1549c3","#a8f02e","#1549c1","#ff6a1f"]
    for i in range(6):
        x0=-8.5+i*s; f=m("hf"+fr[i],fr[i]); a=m("ha"+ac[i],ac[i])
        for r_ in range(3):
            for k in range(3):
                wx,wz=x0+s*(.11+.29*k),H*(1-(tops[i]+.10+.20*r_)); ww,wh=s*.19,H*.125
                if (tops[i]+.10+.20*r_+.125)>.70: continue
                S.put(J([rbox((ww+.16,.09,.07),(wx+ww/2,1.97,wz+.035),.01),rbox((ww+.24,.16,.06),(wx+ww/2,1.95,wz-wh-.03),.01)]+[rbox((.07,.09,wh),(wx+q*ww,1.97,wz-wh/2),.01) for q in(0,1)]+[rbox((.035,.05,wh),(wx+ww/2,1.975,wz-wh/2),0)]),f)
                if r_==1 or(r_==2 and (i+k)%3==0):
                    S.box((ww+.10,.20,.15),(wx+ww/2,1.88,wz-wh-.13),a,.02)
                    for q in range(11): S.put(E(rd.uniform(.035,.06),(wx+rd.uniform(0,ww),1.84+rd.uniform(-.05,.06),wz-wh-.02+rd.uniform(-.02,.07)),8,6),m(("#f7715a","#ffd23f","#fff0f6","#319d2e","#2ec97a")[q%5],("#f7715a","#ffd23f","#fff0f6","#319d2e","#2ec97a")[q%5]),True)
        S.box((s-.02,.14,.10),(x0+s/2,1.95,H*(1-.70)),f,.01); S.box((.10,.10,4.6),(x0+s-.02,1.95,2.3),m("pipe","#0e307e"),.03)
        dx=x0+s*(.36 if i%2 else .12)+s*.14; S.box((s*.34,.12,.10),(dx,1.95,1.42),f,.02)      # door hood and awning
        for q in range(8): S.put((np.array([(dx-.62+.155*q,1.98,1.86),(dx-.62+.155*(q+1),1.98,1.86),(dx-.66+.165*(q+1),1.50,1.60),(dx-.66+.165*q,1.50,1.60),(dx-.66+.165*q,1.50,1.50),(dx-.66+.165*(q+1),1.50,1.50)]),[(0,1,2,3),(3,2,5,4)]),a if q%2 else m("#fff6e4","#fff6e4"))
        S.put(E(.035,(dx+.22,1.93,.72),10,7),m("gold","#ffc21a",spec=.6,rough=.25),True)
    lights(S,(-8,1.2,3.75),(8,1.2,3.75),40,.35,5)
    for x,q in((-2.85,"#ff3b4d"),): S.put(lathe([(.13,0),(.13,.05),(.10,.07),(.10,.42),(.13,.44),(.13,.48),(.09,.52),(.05,.60),(.0,.62)],18,c=(x,-.9,0)),m("hyd",q),True); S.put(J([E((.06,.06,.06),(x+t*.12,-.9,.34),10,7) for t in(-1,1)]),m("gold","#ffc21a"),True)
    x=3.05; S.box((.46,.40,.70),(x,1.55,.62),m("mailb","#1549c1"),.06); S.put(J([rbox((.06,.06,.3),(x+a*.17,1.55+b*.13,.15),.01) for a in(-1,1) for b in(-1,1)]),m("wire","#2b1710")); S.box((.30,.02,.05),(x,1.34,.82),m("wire","#2b1710"),.005)
    S.put(lathe([(.17,0),(.21,.60),(.22,.62),(.22,.68),(.10,.76)],20,c=(-3.05,1.52,0)),m("bin","#319d2e"),True)
    for x,y in((5.6,1.3),(-5.6,1.3)): Q.tree(S,x,y,1.15,"#319d2e","#2ec97a",int(x)); S.box((.9,.9,.10),(x,y,.05),m("planter","#eb7a66"),.03); under(S,x,y,2.6,1.6,.5)
    for i in range(26): x,y=rd.uniform(-7,7),rd.uniform(-1.4,1.7); S.put((np.array([(x+.05*math.cos(t+i)*(1.6 if k%2 else 1),y+.035*math.sin(t+i),.006+.006*(k%2)) for k,t in enumerate(np.arange(6)*TAU/6)]),[tuple(range(6))]),m("leaf%d"%(i%3),("#ff9a1f","#2ec97a","#ffd23f")[i%3]))
    S.put((np.array([(1.9+.36*math.cos(t),-3.2+.30*math.sin(t),-.112) for t in np.arange(28)*TAU/28]),[tuple(range(28))]),m("manh","#287126"))
    for x in(-3.6,-1.1,2.2,4.6): under(S,x+.35,1.75,1.7,.8,.45)
    gobo("leaves",("day",),(0,0,1.),11,3)
def d_bedroom(S):
    rd=R(9); corners(S,-3.2,3.0,-3.2,2.1,2.9); under(S,-.3,.95,3.6,2.4,.6); rug(S,.6,-.75,2.5,1.5,"#ffa052","#ffd23f","#1c55dc")
    S.box((1.75,.24,.04),(-.75,1.97,2.02),m("shelfw","#ffd23f"),.01); books(S,-1.55,1.95,2.04,.62,rd,.27,.17); [jar(S,-.82+.15*i,1.93,2.04,rd) for i in range(3)]; S.put(J([lathe([(.05,0),(.05,.02),(.012,.04),(.012,.09),(.06,.13),(.075,.22)],16,c=(-.30,1.93,2.04))]),m("gold","#ffc21a",spec=.6,rough=.25),True); pot(S,.0,1.93,2.04,.55,0,4)
    lights(S,(-3.1,2.0,2.62),(2.9,2.0,2.62),26,.16,4)
    for x in(.33,2.17): curtain(S,x,1.98,.95,2.48,.42,"#ff7a1f",3)
    S.put(TU([(.05,1.95,2.50),(2.45,1.95,2.50)],.022,8),m("gold","#ffc21a",spec=.6,rough=.25))
    S.put(J([E((.24,.07,.28),(2.62,1.72,.36),20,14),E((.18,.07,.20),(2.62,1.72,.68),20,14)]),m("guit","#ff7a1f",spec=.5,rough=.3),True); S.box((.06,.04,.75),(2.62,1.74,1.15),m("trunk","#b1560d"),.01); S.box((.10,.05,.17),(2.62,1.74,1.58),m("wire","#2b1710"),.02); S.put(E((.075,.03,.075),(2.62,1.655,.58),14,9),m("wire","#2b1710"),True)
    for x,y,a in((-.9,-.35,.3),(-.62,-.5,.9)): S.put(J([rbox((.13,.32,.05),(x,y,.03),.02,a),E((.075,.13,.09),(x,y-.02,.09),14,9)]),m("shoe","#ffa052"),True)
    S.box((.46,.46,.05),(1.55,-.55,.055),m("pizb","#fff0dc"),.01,.4); S.put((np.array([(1.55,-.55,.086),(1.72,-.40,.086),(1.75,-.62,.086)]),[(0,1,2)]),m("dframe","#ffb11a")); papers(S,.35,-1.25,.04,4,rd)
    frame(S,-3.17,.2,1.75,.62,.85,tex("bp1",620,850,arts.sign("GOOSE","world tour","#1751d6","#ffe14d","Chango","#ffa052")),"dframe",-1); frame(S,2.97,.5,1.8,.7,.9,tex("bp2",700,900,arts.sign("MAYBE","tomorrow","#ffa052","#fff6d6","Shrikhand","#1c55dc")),"dframe",1); shelf(S,2.2,-0.6+0,.0,0) if 0 else None
    jar(S,-2.18,.62,.545,rd,.6); gobo("panes",("night","glow","cold"),(0,.8,1.0),9)
def d_office(S):
    rd=R(5); corners(S,-4.2,4.2,-3.4,4.2,2.9); shelf(S,-2.25,4.0,1.55,5,0,.42,3,.32,"#9c2510","#4a0d1b"); S.box((.62,.55,.75),(-3.55,3.75,.38),m("prn","#fff3d6"),.04); S.box((.56,.5,.22),(-3.55,3.75,.86),m("prn2","#d66102"),.04); papers(S,-3.55,3.45,.77,5,rd); S.quad((-3.7,3.49,.84),(.2,0,0),(0,0,.09),m("scrg","#618cef",emit=1.))
    for x in(-2.1,.0,2.1):
        for y in(-1.2,1.4,3.2): S.box((1.05,.50,.05),(x*1.35,y,2.87),m("cfr","#fff0d0"),.01); S.quad((x*1.35-.46,y+.19,2.84),(.92,0,0),(0,-.38,0),m("clt","#fffbe8",emit=2.2))
    for i in range(15): S.box((.018,7.6,.012),(-4.2+.6*i,.4,2.895),m("cgr","#e8b48f"),0)
    for j in range(13): S.box((8.4,.018,.012),(0,-3.4+.6*j,2.895),m("cgr","#e8b48f"),0)
    for x in(-2.9,0,2.9): notes(S,x-1.15,x+1.05,1.098,.92,1.10,9,rd); under(S,x,1.0,2.9,1.2,.45); papers(S,x+.95,1.09,1.235,3,rd,.1,.07) if 0 else None
    for x in(-2.9,2.9):
        S.box((.42,.15,.02),(x,.45,.78),m("kb","#fff3d6"),.006); papers(S,x+.60,.55,.775,7,rd); papers(S,x-.62,.6,.775,3,rd); jar(S,x+.36,.72,.77,rd); pot(S,x-.70,.80,.77,.42,1,int(x)+4); S.quad((x-.3,1.095,.86),(.17,0,0),(0,0,.21),tex("p1b",340,420,arts.photo("bird"))) if 0 else None; S.box((.36,.36,.06),(x,-.15,.50),m("chair","#d66102"),.03); S.box((.40,.06,.50),(x,-.36,.86),m("chair","#d66102"),.03); S.put(lathe([(.03,.0),(.03,.48)],10,c=(x,-.15,0)),m("wire","#2b1710")); under(S,x,-.1,1.1,1.1,.5)
    pot(S,-3.75,2.5,0,1.9,0,1); pot(S,3.75,1.9,0,1.8,1,2); under(S,-3.75,2.5,1.3,1.3); under(S,3.75,1.9,1.3,1.3)
    frame(S,-4.17,.6,1.75,1.1,.8,tex("of1",1100,800,arts.sign("TEAMWORK","it is mandatory","#1c55dc","#fff6d6","Chango","#ffb11a")),"dframe",-1); frame(S,4.17,.6,1.75,.9,1.1,tex("of2",900,1100,arts.sign("HANG IN","there is a meeting","#f7715a","#fff6d6","Shrikhand","#d66102")),"dframe",1)
    for y in(-1.6,2.3): S.box((.30,.9,1.3),(-4.03,y,.65),m("cabf","#ffb11a"),.02); [S.box((.03,.80,.36),(-3.87,y,.26+.42*k),m("cabd","#ff7a1f"),.01) or S.box((.03,.20,.04),(-3.845,y,.34+.42*k),m("wire","#2b1710"),.005) for k in range(3)]; books(S,-4.03,y-.4,1.30,.8,rd,.28,.2,1)
    S.put((np.array([(3.55+.26*math.cos(t),4.13,2.35+.26*math.sin(t)) for t in np.arange(28)*TAU/28]),[tuple(range(28))[::-1]]),m("#fff0dc","#fff0dc")); S.put(J([TU([(3.55,4.11,2.35),(3.55,4.11,2.53)],.012,6),TU([(3.55,4.11,2.35),(3.68,4.11,2.29)],.014,6)]),m("wire","#2b1710"))
    for q in range(17): S.box((3.42,.05,.022),(1.2,4.03,1.62+.05*q),m("slat2","#fff3e4"),0)
    gobo("blinds",("indoor","day"),(0,1.,1.2),9)
def d_park(S):
    rs=np.random.default_rng(6); n=11000; x=rs.uniform(-7,7,n); y=rs.uniform(-3.6,5.2,n); k=((x-.9)/3.35)**2+((y-2.6)/1.5)**2>1.08; x,y=x[k],y[k]; n=len(x); a=rs.uniform(0,TAU,n); h=rs.uniform(.045,.115,n); w=rs.uniform(.006,.012,n); lx,ly=rs.uniform(-.04,.04,(2,n)); ca,sa=np.cos(a)*w,np.sin(a)*w
    for g,q in enumerate(("#4a9a20","#6fb83a","#93cc58","#357a1c")):
        i=np.arange(g,n,4); V=np.stack([np.stack([x[i]-ca[i],y[i]-sa[i],0*i],1),np.stack([x[i]+ca[i],y[i]+sa[i],0*i],1),np.stack([x[i]+lx[i],y[i]+ly[i],h[i]],1)],1).reshape(-1,3); S.put((V,[(3*j,3*j+1,3*j+2) for j in range(len(i))]),m(q,q))
    rd=R(3)
    for i in range(130):
        x,y=rd.uniform(-6.5,6.5),rd.uniform(-2.6,5.)
        if ((x-.9)/3.4)**2+((y-2.6)/1.55)**2<1.1 or(abs(x)<1.5 and y<1.2 and i%4): continue
        z=rd.uniform(.08,.16); q=("#f7715a","#fff6ff","#ffcf1a","#1751d6","#ff7a1f")[i%5]; S.put(TU([(x,y,0),(x,y,z)],.006,5),m("#3c9410","#3c9410")); S.put(J([E((.022,.022,.010),(x+.026*math.cos(t),y+.026*math.sin(t),z),7,5) for t in np.arange(5)*TAU/5]),m(q,q),True); S.put(E(.014,(x,y,z+.008),7,5),m("#ffb11a","#ffb11a"),True)
    for i in range(30): t=i*TAU/30+rd.uniform(-.05,.05); q=1+.10*math.sin(3*t); s=rd.uniform(.09,.19); S.put(E((s*1.3,s,s*.75),(.9+3.12*math.cos(t)*q,2.6+1.26*math.sin(t),.04),12,8),m("rk%d"%(i%3),("#6c90e4","#d8c9ee","#6d91e3")[i%3]),True)
    for i in range(22): t=rd.uniform(.3,2.9); q=1+.10*math.sin(3*t); x,y=.9+2.95*math.cos(t)*q,2.6+1.16*math.sin(t); S.put(TU([(x,y,0),(x+.03,y,rd.uniform(.5,.85))],.010,6),m("#1646b4","#1646b4")); i%2 and S.put(E((.028,.028,.09),(x+.03,y,.75),8,6),m("trunk","#a92b14"),True)
    for x,y,s in((2.0,2.5,1.),(2.35,2.65,.62),(2.62,2.55,.62)): S.put(J([E((.17*s,.11*s,.09*s),(x,y,.09*s),16,10),E(.07*s,(x-.13*s,y,.23*s),12,8)]),m("duckb","#ffd83a"),True); S.put(E((.05*s,.025*s,.016*s),(x-.21*s,y,.22*s),8,6),m("gor","#ff8a1f"),True)
    for i in range(13): x=-7+1.15*i; canopy(S,[(rd.uniform(.38,.62),(x+rd.uniform(-.4,.4),5.9+rd.uniform(-.2,.2),rd.uniform(.15,.55))) for j in range(3)],"#16804a","#46b56e",i,170)
    for i in range(30): x=-7.2+.5*i; S.box((.10,.04,.72),(x,5.25,.36),m("fence","#fff3e4"),.02)
    for z in(.25,.55): S.box((15,.03,.07),(0,5.28,z),m("fence","#fff3e4"),.01)
    for x,y in((-3.7,2.2),(4.5,1.8)): S.put(J([TU([(x,y,0),(x,y,2.2)],.04,10),lathe([(.14,0),(.10,.12),(.05,.2)],16,c=(x,y,0))]),m("lampp","#133c9b"),True); S.put(E((.16,.16,.19),(x,y,2.36),18,12),m("lglo","#fff6cf",emit=.9),True); S.put(lathe([(.2,0),(.03,.14)],16,c=(x,y,2.50)),m("lampp","#133c9b"),True); under(S,x,y,.9,.9)
    for i in range(9): S.put(E((.30,.20,.03),(-1.9+.55*i+.1*math.sin(i*2),-1.35+.12*math.sin(i*1.3),.012),14,8),m("rk%d"%(i%3),("#6c90e4","#d8c9ee","#6d91e3")[i%3]),True) if 0 else None
    under(S,-2.5,1.25,2.2,1.1); [S.box((1.5,.015,.012),(-2.5,1.08+.12*i,.495),m("trunk","#a92b14"),0) for i in range(3)]
    for x,y,s in((-4.2,3.4,1.25),(-2.6,4.8,1.),(4.9,3.6,1.3),(3.4,5.1,1.),(-6.3,4.8,1.4),(6.8,5.2,1.3)): under(S,x,y,2.6*s,1.7*s,.5,.018); [S.put(E(rd.uniform(.10,.20)*s,(x+rd.uniform(-.85,.85)*s,y-rd.uniform(.25,.62)*s,(1.5+rd.uniform(-.2,.95))*s),12,8),m("tl%d"%j,("#ffd0e4","#ffe07a","#c1fff3")[0 if abs(x) in(4.2,3.4) else 1 if abs(x) in(2.6,6.8) else 2]),True) for j in range(4)] if 0 else None
    S.box((1.1,.8,.02),(-4.3,.4,.03),m("rug#f7715a","#f7715a"),.01,.2); S.box((.35,.25,.22),(-4.4,.5,.15),m("shelfw","#ffd23f"),.03,.2)
    for x,z,s in((-6,7.6,1.),(-1.5,8.6,.8),(4.6,7.9,1.15)): S.put(J([E(r_*s,(x+a*s,8.4,z+b*s),18,12) for a,b,r_ in((-1.2,0,.55),(-.45,.3,.75),(.5,.2,.70),(1.2,-.02,.5))]),m("cloud3","#ffffff",emit=.55),True)
    gobo("leaves",("day","gold"),(0,0,1.),11,8)
def d_mansion(S):
    rd=R(2); gold=m("gold","#ffc21a",spec=.6,rough=.25); corners(S,-5,5,-4.5,5.2,5.2,.40); rug(S,0,.15,4.2,2.6,"#164dcc","#ffc21a","#1b54d9"); under(S,0,.1,3.3,1.7,.6,.034)
    for x in(-3.35,3.35):
        for s in(-1,1): curtain(S,x+s*.62,5.08,.55,3.55,.55,"velv#1b54d9" if 0 else "#1b54d9",3)
        S.put(TU([(x-1.,5.0,3.6),(x+1.,5.0,3.6)],.04,10),gold,True); curtain(S,x,4.98,3.30,3.62,1.9,"#4c7be8",9)
    for x in(-4.3,-2.4,2.4,4.3): under(S,x,4.3,1.2,1.1,.6); S.put(J([lathe([(.25,2.0),(.27,2.05),(.25,2.1)],24,c=(x,4.4,0)),lathe([(.37,0),(.37,.05)],24,c=(x,4.4,0)),lathe([(.30,4.25),(.40,4.4),(.40,4.5)],24,c=(x,4.4,0))]),gold,True)
    ph=("hero","bird","bird2")
    for s in(-1,1):
        for j,y in enumerate((-2.6,-.9,.8,2.5)): frame(S,s*4.96,y,2.35,.95,1.2,tex(f"mh{j%3}",620,780,arts.photo(ph[j%3])),"gold",s); S.put(E((.05,.05,.07),(s*4.86,y+.85,2.2),12,8),m("mbulb","#fff3b8",emit=1.8),True); S.put(lathe([(.02,0),(.05,.10)],12,c=(s*4.86,y+.85,2.02)),gold,True)
        for y in np.arange(-4,5,1.7): S.box((.03,1.45,.85),(s*4.975,y,.62),gold,.01); S.box((.035,1.33,.73),(s*4.965,y,.62),m("mwalls","#bf1c27"),0)
        pot(S,s*1.95,3.3,0,2.3,0,3 if s>0 else 4); under(S,s*1.95,3.3,1.3,1.2)
        # treasure
        for i in range(46): a,q=rd.uniform(0,TAU),rd.random()**.6*.62; S.put(lathe([(.062,0),(.062,.018)],14,c=(s*2.75+q*math.cos(a),1.2+q*.7*math.sin(a),.02+.34*max(0,1-q/.62)+rd.uniform(0,.03))),gold)
        S.put(E((.50,.36,.30),(s*2.75,1.2,.02),20,12),gold,True); S.put(J([E((.24,.20,.25),(s*3.45,1.35,.22),18,12),E((.08,.08,.06),(s*3.45,1.35,.50),12,8)]),m("sack","#e0a85a"),True); S.quad((s*3.45-.09,1.12,.13),(.18,0,0),(0,0,.2),tex("dsack",200,220,arts.sign("$",None,"#e0a85a","#ae1c26","Chango","#e0a85a"))); under(S,s*2.95,1.25,2.2,1.3,.55)
        S.put(lathe([(.16,0),(.16,.05),(.03,.10),(.03,1.45),(.14,1.50),(.14,1.53)],16,c=(s*1.75,2.05,0)),gold,True); [S.put(J([lathe([(.022,1.53),(.022,1.70)],10,c=(s*1.75+dx,2.05,0))]),m("#fff6e4","#fff6e4")) or S.put(E((.018,.018,.04),(s*1.75+dx,2.05,1.75),8,6),m("flame","#ffd23f",emit=2.4),True) for dx in(-.10,0,.10)]
    for x in(-3.35,3.35): S.box((.09,.08,2.2),(x,5.05,2.2),gold,0); S.box((1.0,.08,.08),(x,5.05,2.2),gold,0)
    [S.put(E((.21,.10,.21),(dx,.33,.68),18,12),m(q,q),True) for dx,q in((-.72,"#ffb11a"),(.74,"#618cef"))] if 0 else None
    S.box((9.9,.10,.12),(0,5.12,1.05),gold,.02); S.box((9.9,.14,.20),(0,5.10,5.05),gold,.03); gobo("tall",("indoor","cold","gold","day"),(0,1.2,1.6),11)
def d_bathroom(S):
    rd=R(8); corners(S,-2.6,2.6,-3.2,1.4,2.7,.38); rug(S,.55,-.25,1.4,.75,"#ffcf2e","#ffd152","#fff0dc"); under(S,1.35,.8,2.4,1.5,.55); under(S,-1.95,.72,.9,1.1,.55)
    for z in(1.42,1.86): S.box((.72,.20,.035),(-1.95,1.29,z),m("shelfw","#ffd23f"),.008); [jar(S,-2.22+.135*i,1.27,z+.018,rd) for i in range(5)]
    S.put(TU([(-1.38,1.31,1.52),(-.98,1.31,1.52)],.014,8),m("gold","#ffc21a",spec=.6,rough=.25)); S.box((.34,.05,.62),(-1.18,1.29,1.23),m("towel","#ff7a1f"),.02); S.box((.345,.055,.06),(-1.18,1.29,1.02),m("#fff0dc","#fff0dc"),.01)
    S.box((2.0,.10,.04),(1.35,1.33,1.12),m("shelfw","#ffd23f"),.008); [jar(S,.55+.17*i,1.31,1.14,rd) for i in range(4)]; pot(S,2.05,1.28,1.14,.55,0,7); pot(S,-2.25,-.2,0,1.5,1,5); under(S,-2.25,-.2,1.,1.)
    S.put(J([TU([(1.35-.95+.12,.95,.62),(.52,.95,.85),(.62,.95,.85)],.022,8)]),m("gold","#ffc21a",spec=.6,rough=.25),True); S.put(lathe([(.055,0),(.055,.11)],16,c=(-1.62,1.2,.95)),m("#fff6e4","#fff6e4"),True); S.box((1.05,.03,.85),(.95,1.375,1.75),m("dframe","#ffb11a"),.03)
    S.put(J([E(rd.uniform(.05,.10),(.62+rd.uniform(0,1.45),.70+rd.uniform(0,.42),.68),12,8) for i in range(26)]),m("foam","#ffffff"),True)
    frame(S,2.57,-.2,1.7,.7,.9,tex("bap",700,900,arts.sign("WASH","your feelings","#1751d6","#ffe14d","Shrikhand","#ffd152")),"dframe",1); frame(S,-2.57,.2,1.75,.6,.8,tex("ph"+"bird",480,560,arts.photo("bird")),"gold",-1); gobo("panes",("indoor","cold","glow","day"),(0,.7,1.1),9)
def d_mom(S):
    rd=R(12); corners(S,-3,3,-3.2,1.9,2.8,.42); shelf(S,2.02,1.68,.90,3,0,.40,7,.30,"#63a931","#3f6b1f"); pot(S,2.25,1.66,1.22,.62,0,2); jar(S,2.62,1.62,1.22,rd); [jar(S,-1.98+.13*i,1.42,.75,rd) for i in range(1)]
    for x in(.70,2.20): curtain(S,x,1.80,.95,2.42,.40,"#ffd23f",3)
    S.put(TU([(.42,1.76,2.45),(2.48,1.76,2.45)],.022,8),m("gold","#ffc21a",spec=.6,rough=.25)); S.box((1.40,.20,.05),(1.45,1.80,1.08),m("msk","#4e8527"),.01); pot(S,1.15,1.78,1.10,.42,1,6); pot(S,1.75,1.78,1.10,.42,0,1)
    lights(S,(-2.9,1.80,2.66),(.4,1.80,2.66),16,.12,3); under(S,-1.75,1.4,1.4,.9,.5); rug(S,0,-.3,2.8,1.8,"#1751d6","#ffb11a","#70bf38")
    for i,(x,z,k) in enumerate(((-2.55,1.42,"baby"),(-.10,1.60,"bird2"),(-.70,1.50,"baby"),(-.15,2.22,"bird"))): frame(S,x,1.86,z,.38,.46,tex("ph"+k,480,560,arts.photo(k)),"gold")
    frame(S,-2.97,.3,1.75,.7,.85,tex("phbird",480,560,arts.photo("bird")),"gold",-1); frame(S,2.97,.3,1.75,.7,.85,tex("phbaby",480,560,arts.photo("baby")),"gold",1)
    S.put(lathe([(.10,0),(.14,.07),(.13,.13),(.05,.18),(.02,.21)],20,c=(-.72,-.52,.81)),m("tea","#f7715a",spec=.5,rough=.3),True); S.put(Q.ST([(-.60,-.52,.87),(-.52,-.52,.90),(-.48,-.52,.98)],[.022,.018,.012],10),m("tea","#f7715a",spec=.5,rough=.3),True)
    S.put(lathe([(.05,0),(.14,.015),(.15,.025)],22,c=(-.02,-.86,.81)),m("#fff6e4","#fff6e4"),True); S.put(J([lathe([(.045,0),(.045,.018)],14,c=(-.02+.05*math.cos(a),-.86+.05*math.sin(a),.835+.012*i)) for i,a in enumerate(np.arange(5)*TAU/5)]),m("cook","#c9823a"),True)
    S.put(E((.10,.10,.09),(.80,-.50,.89),18,12),m("yarn","#1751d6"),True); S.put(J([TU([(.72,-.52,.95),(.95,-.42,1.12)],.008,6),TU([(.88,-.54,.95),(.68,-.42,1.12)],.008,6)]),m("gold","#ffc21a"))
    gobo("panes",("warm",),(0,.6,1.2),9) if 0 else None
def dress(place):
    f=globals().get("d_"+place)
    if f: S=T.Static("dress_"+place); f(S); S.build()
    skip={s.material for c in Q.CH.values() for o in c.root.children_recursive if hasattr(o,"material_slots") for s in o.material_slots if s.material and s.material.name!="INK"}
    for o in list(bpy.data.objects):
        if o.type=="MESH" and not any(s.material in skip for s in o.material_slots) and not o.name.startswith(("gobo","goose")): surface(o)
    bake()
# ---- speed: every plain-coloured material shares one shader; the colour itself moves onto the mesh. looks identical, compiles far less per frame
_SH={}
def plaincol(mt):
    """(key, colour) when the material is just one flat colour (plus our surface texture), else None"""
    if mt is None or mt.name=="INK" or not mt.node_tree or mt.surface_render_method=="BLENDED" or mt.use_backface_culling or mt.get("shared"): return None
    n=mt.node_tree.nodes; b=[x for x in n if x.type in("BSDF_DIFFUSE","BSDF_PRINCIPLED","EMISSION")]; rest=sorted(x.type for x in n if x not in b and x.type!="OUTPUT_MATERIAL")
    if len(b)!=1 or b[0].outputs[0].links[0].to_node.type!="OUTPUT_MATERIAL": return None
    b=b[0]; s=b.inputs[0]
    if rest==[]: 
        if s.is_linked: return None
        c,til=s.default_value[:3],None
    elif rest==sorted(["TEX_IMAGE","NEW_GEOMETRY","VECT_MATH","MIX"]):
        mu=next(x for x in n if x.type=="MIX"); ti=next(x for x in n if x.type=="TEX_IMAGE"); 
        if mu.inputs[6].is_linked: return None
        c,til=mu.inputs[6].default_value[:3],(ti.image.name,round(next(x for x in n if x.type=="VECT_MATH").inputs[3].default_value,3))
    else: return None
    if b.type=="EMISSION":
        if b.inputs["Strength"].is_linked: return None
        k=b.inputs["Strength"].default_value; return ("E",til),[v*k for v in c]
    if any(q.is_linked for q in b.inputs if q!=s): return None
    p=(round(b.inputs["Roughness"].default_value,2),)+((round(b.inputs["Metallic"].default_value,2),round(b.inputs["Specular IOR Level"].default_value,2)) if b.type=="BSDF_PRINCIPLED" else ())
    return (b.type,til,p),list(c)
def shared(key,mt):
    if key not in _SH:
        n=mt.copy(); n.name="sh_"+str(len(_SH)); n["shared"]=1; nt=n.node_tree; at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name="flatcol"; b=next(x for x in nt.nodes if x.type in("BSDF_DIFFUSE","BSDF_PRINCIPLED","EMISSION")); mu=next((x for x in nt.nodes if x.type=="MIX"),None)
        nt.links.new(at.outputs["Color"],mu.inputs[6] if mu else b.inputs[0])
        if b.type=="EMISSION": b.inputs["Strength"].default_value=1.
        _SH[key]=n
    return _SH[key]
def merge():
    done={}
    for o in bpy.data.objects:
        if o.type!="MESH" or not o.data.polygons: continue
        me=o.data
        if me.name in done: continue
        if me.users>1 and any(s.link=="OBJECT" for s in o.material_slots): continue
        done[me.name]=1; hit={i:plaincol(s.material) for i,s in enumerate(o.material_slots)}; hit={i:h for i,h in hit.items() if h}
        if not hit: continue
        mi=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get("material_index",mi); lt=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get("loop_total",lt)
        tab=np.ones((max(len(o.material_slots),int(mi.max())+1),4),np.float32)
        for i,(k,c) in hit.items(): tab[i,:3]=c; o.material_slots[i].material=shared(k,o.material_slots[i].material)
        at=me.attributes.new("flatcol","FLOAT_COLOR","CORNER"); at.data.foreach_set("color",np.repeat(tab[mi],lt,axis=0).ravel())

