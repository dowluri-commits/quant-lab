"""things that never stop moving: leaves, birds, ducks, bubbles, money, steam, paper planes. all driven by time, so any frame can be drawn alone"""
import math, random
import bpy, numpy as np
from mathutils import Matrix
import toon3d as T, art
from world import m, E, TU, G
TAU=2*math.pi; L=[]; PL=[None]
Mt,Mr,Ms=Matrix.Translation,Matrix.Rotation,Matrix.Scale
def new(name,vf,mt,sm=False,ink=0): o=T.add(name,T.to_mesh(name,vf,sm),mt,None,ink); o.visible_shadow=False; return o
def leaf(w,l): a=np.linspace(0,TAU,9)[:-1]; return (np.array([(w*math.sin(t)*(1-.25*math.cos(t)),l*math.cos(t),.25*w*abs(math.sin(t))) for t in a]),[tuple(range(8))])
def sprite(kind):
    """soft camera-facing picture with its own transparency"""
    n=256; y,x=np.mgrid[:n,:n]/(n-1.)*2-1; r=np.hypot(x,y); px=np.ones((n,n,4),np.float32)
    if kind=="steam": px[...,:3]=(1.,.97,.93); px[...,3]=.17*np.clip(1-r,0,1)**1.5
    else:
        rim=np.exp(-((r-.88)/.07)**2); hl=np.exp(-((np.hypot((x+.38)*1.,(y-.42)*1.6))/.16)**2); h2=np.exp(-((np.hypot(x-.40,y+.45))/.09)**2); a=np.arctan2(y,x)
        px[...,0]=.72+.28*np.sin(a*2); px[...,1]=.90; px[...,2]=1.; w=np.clip(hl+h2,0,1)[...,None]; px[...,:3]=px[...,:3]*(1-w)+w; px[...,3]=np.clip(.10*(r<.9)+.62*rim+.95*hl+.7*h2,0,1)*(r<.99)
    im=bpy.data.images.new("spr_"+kind,n,n,alpha=True); im.pixels.foreach_set(px.ravel()); im.pack(); mt=bpy.data.materials.new("spr_"+kind); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=im; ti.extension="EXTEND"; e=nt.nodes.new("ShaderNodeEmission"); t=nt.nodes.new("ShaderNodeBsdfTransparent"); s=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs[0],e.inputs[0]); nt.links.new(ti.outputs[1],s.inputs[0]); nt.links.new(t.outputs[0],s.inputs[1]); nt.links.new(e.outputs[0],s.inputs[2]); nt.links.new(s.outputs[0],o.inputs[0]); mt.surface_render_method="BLENDED"; return mt
def card(name,mt):
    o=new(name,(np.array([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)]),[(0,1,2,3)]),mt); u=o.data.uv_layers.active or o.data.uv_layers.new(name="UV"); u.data.foreach_set("uv",np.array([((0,0),(1,0),(1,1),(0,1))[l.vertex_index] for l in o.data.loops],np.float32).ravel()); return o
def fall(n,cols,box,sz,sp,seed=1,vf=None,mts=None,every=True):
    """n flat things tumbling down through a box (x0,x1,y0,y1,ztop)"""
    r=random.Random(seed); x0,x1,y0,y1,zt=box
    for i in range(n):
        q=cols[i%len(cols)] if cols else None; o=new(f"fl{seed}_{i}",vf or leaf(sz*.5,sz),mts[i%len(mts)] if mts else m("am"+q,q)); L.append((o,"fall",(r.uniform(x0,x1),r.uniform(y0,y1),r.random()*zt,zt,sp*r.uniform(.7,1.3),r.random()*TAU,r.uniform(.12,.34),r.uniform(1.1,2.6))))
def build(place):
    PL[0]=place; r=random.Random(3)
    if place=="park": fall(30,("#f7715a","#ffc04d","#f7715a","#618cef"),(-4,4.5,-1.8,4.5,3.4),.055,.42,1); birds(4,(7.6,3.7)); fly(4)
    elif place=="street": fall(22,("#ffb545","#46b56e","#ff8a4d"),(-5,5,-1.5,1.6,3.6),.055,.45,1); birds(3,(1.7,4.3)); pigeons()
    elif place=="mansion":
        mt=T.mat("bill",tex=art.img("bill",256,120,lambda c,w,h:(art.rgb(c,"#3fbf74"),c.paint(),art.rgb(c,"#d9ffe4"),c.set_line_width(7),c.rectangle(10,10,w-20,h-20),c.stroke(),art.dot(c,w/2,h/2,34,"#d9ffe4"),art.txt(c,"$1",w/2,h/2+16,46,"Chango",True,"#12378d"))),emit=.75)
        v=(np.array([(x,y,.018*math.sin(x*30)) for y in(-.045,.045) for x in np.linspace(-.095,.095,5)]),[(i,i+1,6+i,5+i) for i in range(4)]); uv=[(i/4,j) for j in(0,1) for i in range(5)]
        for i in range(26):
            o=new(f"bill{i}",v,mt); me=o.data; u=me.uv_layers.active or me.uv_layers.new(name="UV"); u.data.foreach_set("uv",np.array([uv[l.vertex_index] for l in me.loops],np.float32).ravel()); L.append((o,"fall",(r.uniform(-3.4,3.4),r.uniform(-.2,3.6),r.random()*4.2,4.2,.38*r.uniform(.7,1.3),r.random()*TAU,r.uniform(.15,.4),r.uniform(1.,2.2))))
    elif place=="bathroom":
        mt=sprite("bub")
        for i in range(24): o=card(f"bub{i}",mt); L.append((o,"rise",(r.uniform(-1.9,2.1),r.uniform(-.3,1.1),r.random()*2.2,2.3,r.uniform(.16,.34),r.random()*TAU,r.uniform(.018,.055))))
    elif place=="office":
        v=(np.array([(0,-.17,0),(-.085,.10,.02),(0,.10,-.03),(.085,.10,.02)]),[(0,1,2),(0,2,3)])
        for i in range(2): o=new(f"plane{i}",v,m("plane%d"%i,("#fff6e4","#618cef")[i]),False,.004); L.append((o,"plane",(i*3.1,2.3+.25*i,2.0+i*.5)))
        fall(8,("#fff6e4","#ffe14d"),(-3.6,3.6,1.6,3.6,2.7),.07,.30,2)
    if place in("mom","office"): steam(((-.42,-.62,.95),(-.72,-.52,1.02)) if place=="mom" else ((.62,-.62,.97),))
def birds(n,yz):
    for i in range(n):
        w=[new(f"bird{i}{s}",(np.array([(0,-.05,0),(s*.16,-.02,.0),(s*.30,.05,0),(s*.13,.05,0),(0,.05,0)]),[(0,1,2,3,4)]),m("birdm","#153682")) for s in(-1,1)]; L.append((w,"bird",(i,yz)))
def fly(n):
    for i in range(n):
        q=("#ff7a1f","#618cef","#ffe14d","#f7715a")[i]; w=[new(f"bfly{i}{s}",(np.array([(0,-.02,0),(s*.05,-.055,0),(s*.075,-.01,0),(s*.03,.005,0),(s*.055,.04,0),(0,.03,0)]),[(0,1,2,3,4,5)]),m("am"+q,q)) for s in(-1,1)]; L.append((w,"bfly",(i,)))
def pigeons():
    for i,(x,y) in enumerate(((-3.1,.5),(-2.7,.9),(3.9,.7))):
        b=new(f"pig{i}",T.join([E((.055,.10,.06),(0,0,.10),14,9),TU([(0,.08,.11),(0,.17,.12)],[.03,.012],8),TU([(-.02,0,.05),(-.02,0,0)],.006,5),TU([(.02,0,.05),(.02,0,0)],.006,5)]),m("pigm","#6e91e3"),True,.004); h=new(f"pigh{i}",T.join([TU([(0,0,0),(0,-.02,.07)],[.032,.024],8),E(.034,(0,-.025,.085),12,8)]),m("pigh","#255bda"),True,.004); k=new(f"pigk{i}",TU([(0,-.05,.085),(0,-.085,.078)],[.010,.003],6),m("gor","#ff8a1f"),True); L.append(((b,h,k),"pig",(i,x,y)))
def steam(ps):
    mt=sprite("steam")
    for j,p in enumerate(ps):
        for i in range(9): o=card(f"stm{j}{i}",mt); L.append((o,"steam",(p,i/9)))
def step(t):
    if PL[0]=='office':
        for o,k,a in L:
            if k=='steam': o.hide_render=G['desk'][0].hide_render
    for o,k,a in L:
        if k=="fall":
            x,y,z0,zt,sp,ph,sw,rt=a; z=(z0-sp*t)%zt+.02; o.matrix_world=Mt((x+sw*math.sin(t*rt+ph),y+.4*sw*math.cos(t*rt*.7+ph),z))@Mr(ph+t*rt,4,"Z")@Mr(1.1*math.sin(t*rt+ph),4,"X")@Mr(.9*math.cos(t*rt*1.3+ph),4,"Y")
        elif k=="rise": x,y,z0,zt,sp,ph,s=a; z=(z0+sp*t)%zt; o.matrix_world=Mt((x+.10*math.sin(t*1.1+ph),y+.05*math.cos(t+ph),.35+z))@Ms(s*min(1,z*5,(zt-z)*9),4)
        elif k=="bird":
            i,(y,z)=a; u=((t*.085+i*.31+.1)%1)*12-6; f=math.sin(t*11+i*2)*.75
            for w,s in zip(o,(-1,1)): w.matrix_world=Mt((u,y-.1*i,z+.22*i+.08*math.sin(t*2+i)))@Mr(math.radians(100),4,"Z")@Mr(-s*f,4,"Y")@Ms(1.1,4)
        elif k=="bfly":
            i=a[0]; x=(-2.9,2.6,.4,3.2)[i]+.5*math.sin(t*.9+i*2); y=(.6,.9,1.6,.2)[i]+.3*math.cos(t*.7+i); f=abs(math.sin(t*13+i))*1.25
            for w,s in zip(o,(-1,1)): w.matrix_world=Mt((x,y,.55+.25*math.sin(t*1.7+i*3)))@Mr(t*.8+i,4,"Z")@Mr(-s*f,4,"Y")
        elif k=="pig":
            i,x,y=a; q=max(0,math.sin(t*2.3+i*1.9)); pk=(q**3)*abs(math.sin(t*9)); base=Mt((x+.10*math.sin(t*.8+i),y,0))@Mr(.9+i*1.7+.5*math.sin(t*.6+i),4,"Z"); o[0].matrix_world=base
            for w in o[1:]: w.matrix_world=base@Mt((0,-.075,.12))@Mr(1.5*pk,4,"X")
        elif k=="plane": p0,y,z=a; u=((t*.16+p0*.21)%1); x=-4.5+9*u; o.matrix_world=Mt((x,y,z+.28*math.sin(u*9+p0)))@Mr(math.pi/2,4,"Z")@Mr(-.35*math.cos(u*9+p0),4,"X")@Mr(.25*math.sin(t*2),4,"Y")
        elif k=="steam": p,ph=a; u=(t*.24+ph)%1; s=.030+.085*u; o.matrix_world=Mt((p[0]+.03*math.sin(u*7+ph*9),p[1],p[2]+.30*u))@Ms(s*min(1,u*6,(1-u)*2.2),4)@Matrix.Diagonal((1,1,1.35,1))
def show(light):
    off=light in("cold","night","glow")
    for o,k,a in L:
        for w in(o if isinstance(o,(tuple,list)) else (o,)):
            if w.name.startswith("bill"): w.hide_render=off
            elif k in("bird","bfly"): w.hide_render=k=="bird" or light in("night","cold","glow")
