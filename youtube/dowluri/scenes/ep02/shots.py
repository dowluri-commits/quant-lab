"""acting and cameras, one function per shot. t = seconds in the shot, d = its length"""
import sys, os, json, time
from world import *
import shotlist as SL
from cafe import gaze
def ev(name,n): a,b=SL.SAY[n]; return a,b
from shots_now import NOW
import hosts as HO
def say(n):
    a,b=SL.SAY[n]; t=NOW[0]
    if not a<=t<b: return 0.
    q=SL.TL["env"][n]; return .75*q[min(len(q)-1,int((t-a)*30))]
def s(t,a,b): return smooth((t-a)/(b-a))
def bk(t,a,d=.18): return back((t-a)/d) if t>a else 0.
H="hero"
def crowd(lst,t,f="stare",to=(0.,0.,1.5),mix=1.):
    for i,(n,x,y,yaw,a) in enumerate(lst):
        gy,gp,gl=gaze(CH[n],x,y,yaw,to); P(n,x,y,yaw,a,f if isinstance(f,str) else f[i%len(f)],t+i,look=lerp((0.,0.),gl,mix),head=(gy*mix,gp*mix,0.))
def day(): light("day"); on("day","deco")
def nightst(): light("night"); on("night","deco")
# ---- street
def ignore(t,d):
    day(); P(H,0,.15,0,"wave" if t<d*.55 else "shrug","happy" if t<d*.5 else "flat",t,look=(.6*math.sin(t*2),0),head=(12*math.sin(t*2),0,4)); u=t/d
    P("boss",lerp(-1.9,-.75,u),-.35,58,"rest","angry",t,look=(.7,0),z=.02*abs(math.sin(t*8)),lean=(0,3*math.sin(t*8))); P("gran",lerp(1.9,.9,u),-.15,-60,"rest","suspect",t,look=(-.8,0),z=.02*abs(math.sin(t*7)),lean=(0,3*math.sin(t*7)))
    cam((.0,-3.0,1.42),(0,.1,1.28),29,u,(.0,-2.6,1.45),t=t)
def testit(t,d): day(); on("door"); P(H,0,1.25-.5*s(t,.3,d),0,"up",("evil" if t>.4 else "flat"),t,head=(0,4,0)); cam((.35,-1.9,1.35),(0,.9,1.35),30,t/d,(.15,-1.7,1.35),t=t)
def door(t,d):
    day(); on("door"); h=.62*d; y=lerp(1.5,.02,(t/h)) if t<h else .02+.10*s(t,h,h+.3)
    hit=t>=h; P(H,0,y,0,"run" if not hit else "glass","happy" if not hit else dict(open=(.25,.35),brow=(.3,-.2),tilt=(-1,1),smile=-.3,mw=1.5,mo=.35,blush=1.),t,z=.03*abs(math.sin(t*12)) if not hit else 0,head=(0,-4 if hit else 2,10 if hit else 0),hoff=(0,-.02 if hit else 0,0),blinks=False)
    cam((.25,-2.0,1.45),(0,.0,1.42),34,t/d,(.10,-1.75,1.45),t=t,shake=.03*max(0,1-(t-h)/.35) if hit else 0)
def doorcrowd(t,d):
    day(); P(H,-.15,-1.55,176,"cheeks","worry",t,lean=(-4,5*math.sin(t*3)))
    crowd([("teen",-1.55,.35,-14,"phoneR"),("gran",-.98,.10,-6,"rest"),("boss",.66,.25,6,"hipR"),("kid",1.20,.0,14,"cheeks"),("pony",1.85,.40,20,"rest")],t,("shock","stare","suspect","grin","oh"),(-.15,-1.5,1.6),.8)
    cam((.25,-4.6,1.85),(.10,.2,1.30),25,t/d,(.2,-4.2,1.80),t=t)
def wave(t,d):
    day(); P(H,-.55,-.2,18,"wave","grin" if t<d*.72 else "worry",t,look=(.75,0),head=(16,0,5)); P("teen",.85,1.0,-14,"wave","happy",t+1,look=(-.1,.0)); P("pony",-1.25,-2.0,200,"wave","happy",t)
    cam((.15,-3.7,1.62),(.0,.1,1.30),29,t/d,(.10,-3.3,1.60),t=t)
def stranger(t,d): day(); P("teen",0,.2,0,"rest","suspect",t,look=(-.6,.1),head=(-14,0,8)); cam((-.25,-1.55,1.45),(0,.2,1.42),36,t/d,(-.2,-1.4,1.45),t=t)
def door2(t,d): light("day"); door_(t,d)
def door_(t,d):
    on("door","day","deco"); h=.55*d; hit=t>=h; y=lerp(1.4,.02,t/h) if not hit else .02; P(H,0,y,0,"rest" if not hit else "glass","tired" if not hit else "sad",t,head=(0,8 if not hit else 0,6 if hit else 0)); cam((-.3,-1.95,1.40),(0,.05,1.38),33,t/d,(-.15,-1.8,1.42),t=t,shake=.015*max(0,1-(t-h)/.3) if hit else 0)
def nobodylooks(t,d):
    light("day"); on("day","deco","door"); P(H,0,.10,0,"glass","sad",t)
    for i,(n,x0,x1,y,f) in enumerate((("teen",-2.0,1.2,1.05,"bored"),("pony",2.0,-1.0,.85,"bored"),("lap",-2.8,.2,1.35,"bored"))): u=t/d; P(n,lerp(x0,x1,u),y,90 if x1>x0 else -90,"phone",f,t+i,look=(0,.8),head=(0,16,0),z=.02*abs(math.sin(t*8+i)),ph="ph_"+n if n!="lap" else "ph_lap")
    cam((.45,-2.6,1.50),(0,.3,1.35),29,t/d,(.4,-2.4,1.5),t=t)
def minds(t,d): light("gold"); on("day","deco"); P(H,0,-.1,0,"rest",mixf("flat","tender",s(t,.4,1.0)),t,look=(0,-.5),head=(0,-9,4)); crowd([("gran",-1.5,1.0,-20,"rest"),("beard",1.45,1.15,20,"rest"),("read",-.85,1.35,-10,"rest"),("pony",.8,1.4,10,"rest")],t,"happy",(0,-.1,1.6)); cam((0,-2.5,1.50),(0,0,1.50),27,t/d,(0,-2.15,1.52),t=t)
def neighbors(t,d):
    light("night"); on("night","deco"); cam((-1.6+.9*t/d,-6.4,2.5),(-.4+.5*t/d,1.9,2.55),26,t=t); P(H,-.2,.5,0,"hipR","smug",t,look=(0,.0))
def note(t,d):
    day(); on("car"); y=s(t,.5,1.1); P(H,-1.05,-.12,0,"rest","smug",t,a2="point",p=y*(1-s(t,2.2,2.7)),look=(0,.8),head=(0,14,0),lean=(10*y,0)); 
    if t>1.0: on("note")
    cam((-1.55,-3.7,1.65),(-.95,-.8,1.12),33,t/d,(-1.35,-3.2,1.55),t=t)
def noteread(t,d):
    day(); on("car","note"); v=math.floor(t*1.2)%2; P("pony",-.95,-.10,0,"cheeks" if t>d*.45 else "hipR","suspect" if t<d*.45 else "worry",t,look=(.5*math.sin(t*2.5),.6),head=(12*math.sin(t*2.5),10,0)); cam((-.55,-3.4,1.62),(-.90,-.7,1.12),32,t/d,(-.65,-3.0,1.55),t=t)
def strut(t,d):
    light("gold"); on("day","deco"); x=lerp(-2.6,1.6,t/d); b=abs(math.sin(t*6.2)); P(H,x,-.55,48-22*s(t,d-1.2,d-.4),"run","smug",t*.5,z=.05*b,lean=(-5,5*math.sin(t*6.2)),look=(-.3,0)); 
    crowd([("pony",-1.0,.75,0,"rest"),("teen",.5,.9,0,"rest"),("gran",1.9,.7,0,"rest")],t,"stare",(x,-.55,1.5)); cam((x+1.5,-3.5,1.28),(x+.12,-.4,1.22),28,t=t)
def soldhouse(t,d): day(); on("sold"); P(H,.05,.15,0,"up","grin",t,z=.12*abs(math.sin(t*9)),blinks=False); cam((-.5,-3.0,1.05),(.4,.5,1.50),27,t/d,(-.4,-2.7,1.10),t=t)
def truck(t,d):
    day(); on("truck"); q=[("kid",1.05,-.62,30),("kid2",1.55,-.75,30),("kid3",2.05,-.62,30)]; x=lerp(-1.7,.42,s(t,.1,1.7)); P(H,x,-.55,20,"film","evil",t,look=(-.5,-.1),head=(-12,-3,8),lean=(0,-4),ph="ph"); crowd([(n,a,b,c,"rest" if i else "cheeks") for i,(n,a,b,c) in enumerate(q)],t,("angry","sad","shock"),(x,-.55,1.5)); P("beard",.35,.75,0,"desk","shock" if t>1 else "calm",t,look=(-.2,.4),z=.10)
    cam((-.15,-4.0,1.50),(.35,-.3,1.38),27,t/d,(.05,-3.5,1.45),t=t)
def walkers(t,d):
    light("gold"); on("day","deco"); u=t/d
    for i,(n,x0,x1,y) in enumerate((("pony",-2.9,-.35,.35),("beard",2.6,.75,.8),("gran",-3.3,-1.15,-.45),("lap",3.0,1.35,-.25))): P(n,lerp(x0,x1,u),y,75 if x1>x0 else -75,"rest","calm",t+i,z=.02*abs(math.sin(t*7+i)),look=(.3*math.sin(t+i),0))
    cam((0,-4.2,1.6),(0,.3,1.35),27,u,(0,-3.8,1.55),t=t)
# ---- bedroom
def bedlie(n,f,t,look=(0,0),head=(0,0,0),cl="3:07",lamp=False,mo=None,**k): lie(n,.78 if n=="beard" else .58); P(n,0,0,0,"bed",f,t*.6,look=look,head=head,mo=mo,**k); on("inbedb" if n=="beard" else "inbed","clock","ck"+cl); lamp and on("lampon")
def awake(t,d): light("night"); bedlie("teen","stare",t,look=(.5*math.sin(t*1.3),-.1),blinks=t>1.5); [setattr(o,"hide_render",True) for o in cafe.CH["teen"].objs if o.name.startswith("teen_hp")]; cam((-.7,-.75,2.35),(-.72,.98,.75),31,t/d,(-.75,-.35,2.15),t=t,roll=-6+4*t/d)
def sit(n,a,f,t,x=.0,**k): P(n,x,.66,0,a,f,t,z=.06,leg="sit",**k); on("pillow")
def scroll(t,d): light("night"); on("lampon","clock","ck8:30"); sit(H,"scroll",mixf("calm","happy",s(t,.8,1.6)),t,look=(-.25,.8),head=(-4,13,0),ph="ph"); cam((1.0,-2.3,1.75),(-.1,.6,1.10),29,t/d,(.75,-1.9,1.65),t=t)
def danger(t,d): light("night"); on("lampon"); sit(H,"phone",mixf("happy","suspect",bk(t,.7)),t,look=(0,.75 if t<.8 else 0.),head=(0,12 if t<.8 else 0,0),ph="ph"); cam((-.1,-1.0,1.62),(0,.6,1.48),36,t/d,(-.05,-.8,1.6),t=t)
def heavy(t,d): light("warm"); on("lampon"); sit(H,"hug","tender",t,look=(.1,.5),head=(4,10,6)); cam((-.9,-1.35,1.45),(0,.6,1.28),33,t/d,(-.75,-1.2,1.45),t=t)
def crush(t,d): light("glow"); g=.7+.25*math.sin(t*4); sit(H,"scroll","stare",t,look=(-.1,g),head=(0,14+4*math.sin(t*4),0),ph="ph",blinks=False); cam((.05,-1.0,1.28),(0,.55,1.38),33,t/d,(.0,-.72,1.30),t=t)
def facedown(t,d): light("night"); on("lampon"); o=TABLEPH; o.hide_render=False; [setattr(c,"hide_render",False) for c in o.children]; o.matrix_world=Matrix.Translation((-.36,.50,.518))@Matrix.Rotation(.25,4,"Z")@Matrix.Rotation(PI/2,4,"X"); sit(H,"putdown",mixf("stare","sad",s(t,0,.4)),t,a2="lap",p=s(t,.7,1.3),look=(.0,.5-.5*s(t,1.,1.4)),head=(0,12*(1-s(t,1.,1.5)),0)); cam((-.10,-1.8,1.42),(-.06,.6,1.10),34,t/d,(-.08,-1.6,1.42),t=t)
def sleep307(t,d): light("night" if t<d*.72 else "glow"); on("lampon") if False else None; bedlie(H,"sleep" if t<d*.86 else "suspect",t,blinks=False,mo=.10+.10*math.sin(t*2.2) if t<d*.72 else 0.); cam((-1.35,-1.45,1.12),(-1.35,.7,.76),33,t/d,(-1.25,-1.1,1.05),t=t)
def squint(t,d): light("glow"); sit(H,"phone","suspect",t,look=(0,.6),head=(5,12,0),ph="ph"); on("clock","ck3:07"); cam((-.5,-1.0,1.5),(-.02,.6,1.45),36,t/d,(-.4,-.85,1.5),t=t)
def backsleep(t,d): light("night"); bedlie(H,"tired" if t<.9 else "sleep",t,head=(18*s(t,.5,1.),0,8*s(t,.5,1.)),blinks=False); cam((-.4,-.6,2.3),(-.72,1.0,.75),31,t/d,(-.5,-.5,2.2),t=t,roll=5)
def night3(t,d): light("glow"); bedlie(H,dict(F["stare"],open=(1.,.12)) if t<1.1 else "stare",t,look=(0,0),head=(-34,0,0),blinks=False); cam((-.95,-.55,1.30),(-.74,1.0,.82),34,t/d,(-.92,-.25,1.22),t=t)
def creative(t,d): light("indoor"); on("lampon"); lap(0,.20,.775); sit(H,"typel","evil",t,look=(0,.5)); cam((.75,-1.45,1.52),(0,.55,1.24),35,t/d,(.6,-1.25,1.52),t=t)
def ninedays(t,d): light("night"); bedlie("beard","worry",t,look=(.7*math.sin(t*2),-.2),blinks=False); cam((-.7,-.2,2.35),(-.72,1.0,.75),27,t/d,(-.7,.05,2.1),t=t,roll=8*math.sin(t*.6))
def buzz(t,d):
    light("night"); on("lampon"); f=SL.X["fall"]-.55; a=NOW[0]; k=1 if a<f else 0; sh=.012*math.sin(t*95)*(math.sin(t*9)>-.4); z=.565 if a<f else max(.03,.565-4.9*(a-f)**2); x=-1.95+sh-(.0 if a<f else .0); y=.62-.16*clamp((a-f+1.6)/1.6)
    o=TABLEPH; o.hide_render=False; [setattr(c,"hide_render",False) for c in o.children]; o.matrix_world=Matrix.Translation((x,y if a<f else y-.25*(a-f),z))@Matrix.Rotation(sh*4+.2,4,"Z")@Matrix.Rotation(-PI/2+(0 if a<f else 7*(a-f)),4,"X"); cam((-1.55,-.75,1.10),(-2.0,.62,.52),34,t/d,(-1.65,-.55,1.05),t=t,shake=.004)
def ninemil(t,d): light("party"); on("lampon"); sit(H,"cheeks",mixf("shock","grin",s(t,1.4,1.7)),t,z_=0,blinks=False); cam((0,-1.9,1.35),(0,.6,1.40),30,t/d,(0,-1.45,1.42),t=t)
def radiator(t,d): light("gold"); P(H,1.25,1.66,0,"rest",dict(F["happy"],open=(.30,.30),blush=1.),t,lean=(-9,0),head=(0,-8,10+4*math.sin(t*2)),blinks=False); cam((.35,-1.1,1.30),(1.20,1.6,1.12),29,t/d,(.5,-.8,1.30),t=t)
def writes(t,d): light("warm"); on("lampon"); sit(H,"scroll",mixf("worry","tender",s(t,d*.55,d*.8)),t*.6,look=(0,.75),head=(0,13,6*math.sin(t*.8)),ph="ph",sweat=0.); cam((-.95,-1.5,1.5),(0,.6,1.25),32,t/d,(-.8,-1.3,1.5),t=t)
def onlythem(t,d): light("night"); on("lampon"); sit("lap","rest","tender",t,a2="phone",p=s(t,.6,1.2),look=(0,.3),head=(0,6,0),ph="ph_lap"); cam((.6,-1.6,1.45),(0,.6,1.35),32,t/d,(.45,-1.4,1.45),t=t)
# ---- office
def odesk(t,d): light("indoor"); on("desk"); lap(); P(H,0,-.02,0,"typed","bored",t,look=(0,.5),head=(0,8,0),leg="sit",z=.10); cam((1.40,-2.15,1.86),(.02,-.12,1.16),31,t/d,(1.15,-1.95,1.74),t=t)
def gregpeek(t,d):
    light("indoor"); on("desk"); u=back((t-.25)/.35) if t>.25 else 0; P("boss",.58,1.62,0,"rest","suspect",t,look=(-.35,.55),head=(-6,10,0),z=-.62+.62*u); lap(-.42); P(H,-.42,-.02,0,"typed","bored",t,look=(.0,.5) if t<2.2 else (.8,-.2),head=(0,8,0) if t<2.2 else (12,0,0),leg="sit",z=.10); cam((-.15,-2.25,1.55),(.12,.4,1.45),30,t/d,(-.05,-1.75,1.55),t=t)
def fouryears(t,d): light("indoor"); on("desk"); lap(); P(H,0,-.02,0,"keys","bored",t,look=(0,0),leg="sit",z=.10); cam((0,-1.75,1.52),(0,0,1.48),33,t/d,(0,-1.55,1.52),t=t)
def gregcome(t,d): light("indoor"); on("desk"); P("boss",lerp(1.9,.92,s(t,0,d*.8)),-.02,lerp(-70,-38,s(t,0,d)),"rest","calm",t,look=(-.5,.2),z=.02*abs(math.sin(t*8))); lap(-.15); P(H,-.15,-.02,0,"keys","stare",t,look=(.85,-.2),head=(16*s(t,.3,.9),0,0),leg="sit",z=.10); cam((-.4,-2.9,1.60),(.3,.1,1.35),30,t/d,(-.3,-2.6,1.58),t=t)
def heyyou(t,d): light("indoor"); P("boss",0,.2,0,"rest",dict(F["worry"],sweat=.6),t,a2="point",p=bk(t,.45,.25),look=(.55*(t<.9),-.2*(t<.9)),head=(0,0,5),mo=say("g1")); cam((-.12,-1.7,1.56),(0,.2,1.60),33,t/d,(-.1,-1.55,1.56),t=t)
def deadpan(t,d): light("indoor"); on("desk"); lap(); P(H,0,-.02,0,"keys","flat",t,look=(0,0),head=(0,2,0),leg="sit",z=.10); cam((0,-1.5,1.50),(0,0,1.50),lerp(36,46,s(t,0,d)),t=t)
def bigger(t,d): light("gold"); on("desk"); lap(); P(H,0,.35,0,"rest","smug",t,a2="hipR",p=1.); cam((.5,-2.9,.95),(0,.2,1.35),29,t/d,(.3,-2.4,1.0),t=t)
def quit(t,d):
    light("indoor"); on("desk"); T0=SL.X["trumpet"]-SL.w(403); u=s(t,T0-.72,T0-.36); blow=T0<t<T0+1.3; P(H,0,-.62,38*u,"up" if t<T0-.7 else "rest","grin" if t<T0-.4 else dict(F["angry"],mo=0.,mw=.6,blush=1.,open=(.1,.1) if blow else (.8,.8)),t,a2="horn" if t>=T0-.7 else None,p=u,z=.83,head=(0,-4*blow+3*math.sin(t*30)*blow,0),lean=(6*blow,0),blinks=False)
    if t>T0-.38: on("trumpet")
    crowd([("lap",-1.7,1.9,0,"rest"),("pony",1.5,1.8,0,"rest")],t,"shock" if t>1 else "calm",(0,-.6,2.3)); cam((-.9,-3.9,1.75),(0,-.3,1.72),27,t/d,(-.6,-3.3,1.85),t=t,shake=.012*blow)
def whowas(t,d): light("indoor"); on("gdesk"); P("boss",0,.05,0,"desk","suspect",t,look=(.7,-.1) if t<.7 else (0,0),head=(14*(t<.7),0,0),mo=say("g2"),z=.0); cam((.15,-2.1,1.55),(0,0,1.52),33,t/d,(.1,-1.9,1.55),t=t)
def gregmad(t,d): light("party" if False else "indoor"); on("gdesk"); P("boss",0,.05,0,"desk","worry",t,a2="cheeks",p=s(t,.8,1.2),look=(.7*math.sin(t*3+.2),.1),head=(8*math.sin(t*4),0,6*math.sin(t*3)),lean=(0,4*math.sin(t*4)),blinks=False); cam((0,-2.2,1.55),(0,0,1.55),31,t/d,(0,-1.7,1.58),t=t)
# ---- park
CR=[("kid",-1.7,2.0,0,"rest"),("teen",-.9,2.4,0,"phoneR"),("pony",2.2,1.9,0,"rest"),("gran",2.9,1.5,0,"rest")]
def goosereveal(t,d): light("gold"); on("day"); gooseP("goose",0,0,lerp(-78,-32,bk(t,.75,.3)),False,t); cam((.12,-2.0,.85),(0,-.1,1.02),lerp(32,44,s(t,.9,1.5)),s(t,.9,1.5),a1=(0,-.1,1.13),t=t)
def parkwide(t,d): light("day"); on("day","ice"); P(H,-.9,.1,10,"ice","happy",t,look=(.2,.4)); gooseP("goose",1.7,.3,-75,False,t); cam((.3,-5.4,1.9),(.2,.6,1.15),29,t/d,(.25,-4.7,1.75),t=t)
def icecream(t,d): light("day"); on("day","ice"); P(H,0,0,0,"ice","grin",t,look=(.35,.65),head=(8,9,6)); cam((.35,-1.75,1.42),(.03,0,1.36),33,t/d,(.25,-1.5,1.42),t=t)
def goosestare(t,d): light("gold"); on("day"); gooseP("goose",0,0,-30,False,t); cam((0,-1.9,1.22),(-.12,-.3,1.24),lerp(42,95,s(t,.2,d)),t=t)
def sayno(t,d): light("day"); on("day","ice"); P(H,-.45,.1,20,"ice",mixf("worry","suspect",s(t,.6,.9)),t,a2="icehigh",p=bk(t,.55,.3),look=(.6,.6),head=(12,10,0)); gooseP("goose",.95,-.05,-68,float(np.interp(t,[.98,1.02,1.06,1.10,1.14,1.18,1.22,1.27,1.33,1.40],[0,-.05,-.09,.06,.42,.84,1.07,1.05,.99,1.])),t); cam((.15,-3.3,1.35),(.2,.1,1.10),30,t/d,(.18,-2.9,1.35),t=t)
def fight(t,d):
    light("day"); on("day"); f=SL.X["fight1"]-SL.w(547); g=max(0,t-.5); a=g*3.1; r=.62; x,y=1.15*math.sin(a*.8),.35*math.cos(a*.8); P(H,x,y,-90*math.cos(a*.8) if t<f+1.2 else 0,"up","shock",t,z=.10*abs(math.sin(t*12)),lean=(6,7*math.sin(t*12)),blinks=False,look=(.4*math.sin(t*8),0)); gooseP("goose",x-1.42*math.cos(a*.8),y+.10-.85*(1-abs(math.cos(a*.8))),90*clamp(.5+1.6*math.cos(a*.8))*2-90,True,t*1.6,z=.25*abs(math.sin(t*7)))
    crowd(CR,t,("grin","stare","shock","oh"),(x,y,1.4)); cam((.05,-4.1,1.45),(0,.2,1.15),30,t=t*3,shake=.02)
def buypond(t,d): light("gold"); on("day","sold"); P(H,.1,.2,0,"hipR","smug",t,look=(-.4,.3)); gooseP("goose",-1.15,.1,62,False,t); cam((-.3,-3.7,1.35),(0,.4,1.12),29,t/d,(-.25,-3.3,1.35),t=t)
def ownyou(t,d): light("gold"); on("day","sold"); P(H,.35,.1,-35,"rest","smug",t,a2="point",p=bk(t,.1,.25),look=(-.5,.6),head=(-14,14,0),lean=(-10,0),mo=say("y2")); gooseP("goose",-.75,-.15,70,False,t); cam((-.35,-2.6,1.30),(-.05,.0,1.18),32,t/d,(-.3,-2.35,1.30),t=t)
def goosethinks(t,d): light("gold"); on("day"); gooseP("goose",.12,0,-44+12*s(t,.8,1.1),False,t); cam((.30,-1.9,1.12),(0,-.1,1.10),44,t/d,(.25,-1.7,1.12),t=t)
def rematch(t,d): light("day"); on("day"); x=.35*math.sin(t*5); P(H,-.55+x,.1,35,"up","evil",t,look=(.5,.4),z=.05*abs(math.sin(t*10))); gooseP("goose",.93+x,.05,-70,True,t); crowd(CR[:3],t,"calm",(0,0,1.2)); cam((.1,-3.5,1.25),(.05,.2,1.10),30,t/d,(.1,-3.1,1.25),t=t)
def twogeese(t,d): light("day"); on("day"); x=.25*math.sin(t*6); P(H,x,.2,0,"up","worry",t,look=(math.copysign(.8,math.sin(t*5)),.4),z=.05*abs(math.sin(t*10))); gooseP("goose",1.42+x,.0,-65,True,t); gooseP("goose2",-1.42+x,.0,65,True,t+.4); crowd(CR[1:3],t,"bored",(0,0,1.2)); cam((0,-3.4,1.3),(0,.2,1.10),30,t/d,(0,-3.1,1.3),t=t)
def boredcrowd(t,d): light("day"); on("day"); crowd([("kid",-1.1,.1,0,"rest"),("teen",-.4,.3,0,"phone"),("pony",.40,.2,0,"rest"),("gran",1.05,.05,0,"rest")],t,"bored",(0,-3,1.3),.6); on("ph_teen"); cam((0,-3.1,1.42),(0,.1,1.32),30,t/d,(0,-2.8,1.42),t=t)
def likers(t,d):
    light("gold"); on("day"); u=t/d; P("pony",lerp(-1.1,1.0,u),.0,70 if t>1.7 else 20,"rest","happy" if t<1.9 else "calm",t,look=(0,-.5) if t<1.7 else (.2,0),head=(0,-8 if t<1.7 else 0,0),z=.02*abs(math.sin(t*7))*(t>1.7)); cam((lerp(-.9,.6,u),-2.6,1.45),(lerp(-.9,.6,u),0,1.32),30,t=t)
def angry(t,d): light("party" if False else "gold"); on("day"); crowd([("boss",-.85,.25,-8,"up"),("beard",.95,.35,8,"up"),("gran",-.1,-.25,0,"up"),("teen",.45,.9,0,"up"),("pony",-.45,.95,0,"up")],t,"angry",(0,-3,1.4),.7); cam((0,-3.7,1.15),(0,.2,1.35),29,t/d,(0,-3.0,1.2),t=t,shake=.006)
def tiredcrowd(t,d): light("gold" if t<.5 else "cold"); on("day"); [P(n,x,y,yaw,"rest",mixf("angry","tired",s(t,.2+.12*i,.9+.12*i)),t+i,head=(0,10*s(t,.3,1.1),0),lean=(-4*s(t,.3,1.1),0)) for i,(n,x,y,yaw) in enumerate((("boss",-.85,.25,-8),("beard",.95,.35,8),("gran",-.1,-.25,0),("teen",.45,.9,0),("pony",-.45,.95,0)))]; cam((0,-3.1,1.35),(0,.2,1.32),29,t/d,(0,-3.3,1.4),t=t)
def think(t,d): light("gold"); on("day"); P(H,0,.0,0,"rest",mixf("calm","tender",s(t,.5,1.2)),t,look=(0,-.0),head=(0,0,5)); gooseP("goose",.95,.35,-20,False,t*.4); cam((-.25,-2.5,1.45),(.12,0,1.32),32,t/d,(-.2,-2.0,1.48),t=t)
def tell(t,d): light("gold"); on("day"); P(H,0,.0,0,"rest","happy" if t>2.4 else "tender",t,a2="wave" if t>3.6 else None,p=s(t,3.6,4.0),head=(0,0,6)); gooseP("goose",.95,.35,-20,False,t*.4); cam((.0,-1.95,1.48),(.05,0,1.42),33,t/d,(.1,-3.4,1.5),(.2,.2,1.2),29,t=t)
# ---- mansion
def party(t,d): light("party",t); on("party","cup"); P("beard",.45,.1,-22,"mug",mixf("calm","worry",s(t,2.4,2.8)),t,look=(-.6,0),head=(-14,0,0)); P(H,-.45,.0,28,"rest",mixf("happy","shock",s(t,.6,.8)),t,a2="point",p=bk(t,.7,.25),look=(.6,-.1),head=(16,0,0),mo=.35*abs(math.sin(t*9))*(1.1<t<2.9)); crowd([("pony",-1.7,1.5,20,"up"),("teen",1.7,1.4,-20,"up"),("read",.0,1.55,0,"up")],t*1.5,"grin",(0,0,1.5),.3); cam((-.1,-2.9,1.5),(0,.2,1.42),30,t/d,(0,-2.5,1.5),t=t)
def leave(t,d): light("party",t+2); on("party","cup"); P("beard",0,.2,0,"mug","stare",t,look=(.8,0),head=(16,0,0),blinks=False); P(H,lerp(.8,2.3,t/d),-.2,90,"rest","smug",t,z=.03*abs(math.sin(t*9))); cam((.2,-2.5,1.5),(.25,.2,1.45),30,t=t)
def eleven(t,d): light("day"); P(H,0,1.0,0,"up" if t>1. else "rest","grin",t); cam((0,-3.9,1.3),(0,2.0,2.15),21,t/d,(0,-3.0,1.4),t=t)
def needthem(t,d): light("indoor"); P(H,0,.0,0,"cheeks","worry",t,look=(.6*math.sin(t*3+.25),0),head=(10*math.sin(t*3),0,0),blinks=False); cam((0,-1.9,1.5),(0,0,1.47),31,t/d,(0,-1.5,1.5),t=t)
def sofa(a,f,t,**k): on("sofa"); P(H,0,-.05,0,a,f,t,z=.03,leg="sit",**k)
def meanpost(t,d): light("night"); sofa("scroll",mixf("tired","evil",s(t,2.2,2.8)),t,look=(0,.7),head=(0,12,0),ph="ph"); cam((.9,-2.6,1.5),(0,0,1.12),30,t/d,(.55,-2.0,1.45),t=t)
def evil(t,d): light("party",t); P(H,0,.0,0,"scroll","evil",t,look=(-.15,.75 if t<d*.45 else .05),head=(-5,11-9*s(t,d*.38,d*.55),5),lean=(0,-3),ph="ph"); cam((-.1,-2.2,1.45),(.02,0,1.27),31,t/d,(-.05,-1.7,1.35),t=t,roll=-5)
def morning(t,d): light("gold"); sofa("scroll",mixf("calm","worry",s(t,1.4,2.2)),t,look=(0,.75),head=(0,12,0),ph="ph",sweat=0.); cam((-.9,-2.4,1.5),(0,0,1.15),30,t/d,(-.7,-2.0,1.45),t=t)
def fiveweeks(t,d): light("gold"); sofa("lap",mixf("worry","sad",s(t,.0,.6)),t,look=(0,.4),head=(0,8,0),sweat=0.); cam((0,-1.5,1.45),(0,0,1.42),35,t/d,(0,-1.25,1.45),t=t)
def alone(t,d): light("cold"); sofa("lap","sad",t,look=(0,.5),head=(0,12,0)); cam((0,-3.2,1.7),(0,.6,1.7),24,t/d,(0,-4.3,2.4),t=t)
def nobuzz(t,d):
    light("cold"); on("table"); sofa("lap","sad",t,look=(0,.7),head=(0,14,0)); CH[H].root.location.y=.75; [setattr(o,"location",(0,.80,0)) for o in G["sofa"]]; o=TABLEPH; o.hide_render=False; [setattr(c,"hide_render",False) for c in o.children]; o.matrix_world=Matrix.Translation((0,-.32,.69))@Matrix.Rotation(-PI/2,4,"X"); cam((0,-2.1,1.65),(0,.2,.98),29,t/d,(0,-1.8,1.55),t=t)
def quiet1(t,d): light("cold"); P(H,0,.6,0,"rest","sad",t,look=(0,.3)); cam((0,-4.2,3.6),(0,1.4,1.2),21,t/d,(0,-4.2,3.0),t=t)
def quiet2(t,d): light("cold"); sofa("lap","sad",t,look=(.4,.2),head=(10,6,0)); [setattr(o,"location",(0,0,0)) for o in G["sofa"]]; cam((-1.3,-2.6,1.2),(.1,.1,1.1),29,t/d,(-1.1,-2.3,1.2),t=t)
# ---- bathroom
def fl(a,f,t,**k): P(H,-.45,.72,0,a,f,t,z=-.52,leg="floor",**k); on("wclock")
def floor(t,d): light("cold"); on("ck3:05"); fl("lap","sad",t,look=(0,.4)); cam((1.4,-2.3,1.25),(-.2,.7,.85),27,t/d,(1.2,-2.1,1.2),t=t)
def floorwide(t,d): light("cold"); on("ck3:05"); u=s(t,2.0,2.6); fl("lap",mixf("sad","stare",u),t,look=(0,-.75*u),head=(0,-12*u,0)); cam((-.45,-2.3,.85),(-.45,.8,1.25),24,t/d,(-.45,-1.95,.9),t=t)
def waitface(t,d): light("cold"); on("ck3:06"); fl("lap",mixf("stare","sad",s(t,1.2,2.)),t,look=(0,-.4+.7*s(t,1.4,2.4)),head=(0,-8+16*s(t,1.4,2.4),0)); cam((-.45,-.85,1.0),(-.45,.7,1.00),34,t/d,(-.45,-.6,1.02),t=t)
def litup(t,d): light("glow"); on("ck3:07"); fl("phone",mixf("stare","tender",s(t,.4,1.2)),t,look=(0,.6),head=(0,10,0),ph="ph"); cam((-.95,-.9,1.10),(-.47,.7,.95),34,t/d,(-.85,-.7,1.1),t=t)
def momname(t,d): light("glow"); fl("phone",mixf("stare","tender",s(t,.6,1.4)),t,look=(0,.5),head=(0,8,0),ph="ph",blinks=t>1.); cam((-.45,-.80,1.02),(-.45,.7,1.02),36,t/d,(-.45,-.40,1.04),t=t)
def tears(t,d): light("glow"); fl("phone","tender",t,look=(0,.55),head=(0,9,5),ph="ph",smile=-.2,low=.5); cam((.25,-.7,1.05),(-.43,.7,.98),35,t/d,(.15,-.55,1.05),t=t)
def call(t,d): light("cold"); on("ck3:07"); fl("rest","worry",t,a2="ear",p=s(t,.2,.8),look=(.4,-.1),ph="phear",sweat=0.); cam((.55,-1.3,1.1),(-.4,.7,.95),32,t/d,(.4,-1.1,1.1),t=t)
def askmom(t,d): light("cold"); on("ck3:07"); fl("ear","worry",t,look=(-.3,.0),head=(-4,2,4),ph="phear",mo=say("y3"),sweat=0.); cam((-.75,-.95,1.08),(-.42,.7,1.0),35,t/d,(-.7,-.8,1.08),t=t)
def showerthink(t,d):
    light("day"); on("shower","drops"); P("boss",0,-.02,0,"rest","angry",t,a2="cheeks" if False else None,look=(.2,-.5) if t<1.4 else (0,0),head=(0,-6 if t<1.4 else 0,0)); CH["boss"].arm
    for o in CH["boss"].objs:
        if o.name.startswith(("boss_arm","boss_hand","boss_cuff","boss_torso","boss_shoe","boss_sole","boss_leg")): o.hide_render=True
    for o in G["drops"]: p=o["p"]; o.location=(p[0]+.03,p[1]-.05,2.33-1.15*((t*1.6+p[2])%1))
    cam((.1,-2.1,1.62),(0,0,1.58),31,t/d,(.05,-1.75,1.62),t=t)
# ---- mom
def momsit(a,f,t,**k): on("table","deco"); P("mom",0,.02,0,a,f,t,z=.02,leg="sit",**k)
def pickup(t,d): light("warm"); p=s(t,.15,.5); momsit("rest",mixf("worry","tender",s(t,.6,1.2)),t,a2="ear",p=p,look=(.2,0),ph="momph",mo=say("mo1"),sweat=0.); on("frame"); cam((-.75,-2.45,1.48),(0,0,1.18),31,t/d,(-.55,-2.0,1.45),t=t)
def born(t,d): light("warm"); momsit("ear","tender",t,look=(.35,.35) if t<2.4 else (0,0),head=(6,5,4),ph="momph",mo=say("mo2"),smile=.7); on("frame"); cam((.2,-1.75,1.40),(.12,0,1.30),32,t/d,(.15,-1.45,1.40),t=t)
def before(t,d): light("warm"); momsit("desk","tender",t,look=(.7,.35),head=(16,8,0)); on("frame"); cam((-.3,-2.2,1.35),(.2,-.1,1.12),32,t/d,(.0,-1.8,1.32),t=t)
def never(t,d): light("warm"); momsit("desk","tender",t,look=(-.4,-.35),head=(-8,-6,4),smile=.35); cam((.8,-2.2,1.42),(0,0,1.22),31,t/d,(.6,-1.9,1.42),t=t)
# ---- cafe (the sample's set)
def cafebase(t,hide=True):
    cafe.frame(cafe.M+.3); light("indoor"); cafe.SUN["sun"].data.energy=5.0; cafe.SUN["sun"].matrix_world=Vector((-.80,.50,-.27)).to_track_quat("-Z","Y").to_matrix().to_4x4(); cafe.SUN["sun"].data.color=(1,.80,.54)
    for c in CH.values(): c.show(False)
    for k in("card","card0","card1","phone","pscr","pback","phone2","phone3","watch","bag"): cafe.PR[k].hide_render=True
def buycafe(t,d): cafebase(t); P(H,.35,-1.62,180,"up","grin",t,z=.08*abs(math.sin(t*9)),blinks=False); P("maya",-.55,-1.58,180,"desk","stare",t,look=(.85,0),head=(-24,0,0)); crowd2(t,"shock"); cam((-.1,1.35,1.62),(-.05,-1.5,1.36),28,t/d,(-.08,1.0,1.6),t=t)
def crowd2(t,f):
    for n,y in(("lap",2.02),("read",4.12)): P(n,-2.35,y,0,"type" if n=="lap" else "rest",f,t,z=0,leg="sit",look=(.5,.2))
def cback(t,d): cafebase(t); crowd2(t,"bored"); u=s(t,0,d*.9); P(H,lerp(.25,.05,u),lerp(2.2,.25,u),0,"rest","sad",t,z=.02*abs(math.sin(t*7)),look=(0,.2)); cam((-.55,-1.9,1.62),(.05,.8,1.30),27,t/d,(-.45,-1.75,1.6),t=t)
def nameorder(t,d): cafebase(t); P("maya",.02,-1.60,180,"desk","bored",t,look=(0,0),mo=say("m2")); cam((.42,-.02,1.60),(.05,-1.60,1.40),34,t/d,(.36,-.12,1.6),t=t)
def noname(t,d): cafebase(t); crowd2(t,"bored"); P(H,.0,.0,0,"rest",mixf("stare","sad",s(t,.1,.7)),t,look=(0,.0)); cam((0,-1.6,1.52),(0,0,1.47),34,t=t)
def givekeys(t,d): cafebase(t); P("maya",.42,-.25,-28,"rest",mixf("oh","happy",s(t,.9,1.3)),t,a2="cheeks",p=s(t,.8,1.2),look=(-.6,.1),head=(-14,0,0)); P(H,-.42,-.25,28,"key","tender",t,look=(.6,.1),head=(14,0,4)); on("key"); crowd2(t,"happy"); cam((-.05,-2.7,1.5),(0,.0,1.32),30,t/d,(0,-2.35,1.5),t=t) if False else cam((.1,-2.55,1.95),(0,0,1.30),29,t/d,(.08,-2.3,1.9),t=t)
ALIAS=dict(desk="odesk",back="cback")
MO.install(lambda n:(LEG.get(n) or {}).get("now") or "stand"); _BK=[None]
def frame(f):
    a,b=next((x[0],x[1]) for x in SL.SH if x[0]<=f<x[1])
    if _BK[0]!=a: t0=time.time(); MO.bake(a,b,frame_); _BK[0]=a; print("bake",a,b-a,round(time.time()-t0,1),flush=True)
    MO.seek(f); return frame_(f)
def frame_(f):
    a,b,place,name=next(x for x in SL.SH if x[0]<=f<x[1]); clear(); TABLEPH.hide_render=True; [setattr(c,"hide_render",True) for c in TABLEPH.children]; NOW[0]=f/30; (HO.HOSTS.get(name) or globals()[ALIAS.get(name,name)])((f-a)/30,(b-a)/30); return name
def plate(k,t): clear(); TABLEPH.hide_render=True; [setattr(c,'hide_render',True) for c in TABLEPH.children]; NOW[0]=t; HO.PLATES[sys.argv[2]][k](t); return k
def heads(sc):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); r={}
    for n in SEEN|{g for g in("goose","goose2") if g in G and not G[g][0].hide_render}:
        if n in CH: q=CH[n].neck.matrix_world; p,tp=q.translation,q@Vector((0,0,CH[n].sh[2]*1.12))
        else: q=G[n+"_r"].matrix_world; p,tp=q@Vector((0,-.33,1.27)),q@Vector((0,-.33,1.42))
        u,v=w2c(sc,sc.camera,p),w2c(sc,sc.camera,tp)
        if u.z>0: r[n]=[round(u.x*1920),round((1-u.y)*1080),round(abs(v.y-u.y)*1080)]
    return r
def tableph():
    o=T.add("tph",T.to_mesh("tph",rbox((.118,.014,.225),(0,0,0),.02),False),m("tphb","#ff2f86",spec=.5,rough=.3),None,.004); q=quad_obj("tphs",.106,.206,mat("phs",tex=art.img("phs",260,500,scr_art),emit=1.0)); q.parent=o; q.location=(0,-.0076,0); return o
def _room():
    """leave cleanly (code 75) once memory has crept up; the wrapper starts a fresh process"""
    r=int(open("/proc/self/statm").read().split()[1])*4096/1e6; _room.b=min(getattr(_room,"b",r) if _room.k>4 else r,1e9); _room.k+=1
    if _room.k>6 and(r>_room.b+650 or r>3300): print("fresh start at",int(r),"MB",flush=True); os._exit(75)
_room.k=0
if __name__=="__main__":
    # shots.py still PLACE W SAMPLES OUT [names] | shots.py work PLACES W SAMPLES OUT PARITY
    mode,places,Wd,Sm,out=sys.argv[1],sys.argv[2].split(","),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(out,exist_ok=True); place=places[0]; t0=time.time()
    if mode=="still":
        want=[(q+"@.62").split("@")[:2] for q in sys.argv[6].split(",")] if len(sys.argv)>6 else [(n,".62") for a,b,p,n in SL.SH if p==place]; SP={n:(a,b) for a,b,p,n in SL.SH if p==place}
        jobs=[(SP[n][0]+int((SP[n][1]-SP[n][0])*float(u)),f"{out}/{place}_{n}"+("" if u==".62" else f"_{int(float(u)*100):02d}")) for n,u in want if n in SP]
    elif mode=='plate': jobs=[((k,i/5),f'{out}/{k}_{i:03d}') for k in HO.PLATES.get(place,{}) for i in range(41)]; jobs=jobs[::int(sys.argv[6])] if len(sys.argv)>6 else jobs
    else: par=int(sys.argv[6]); jobs=[(f,f"{out}/f_{f:05d}") for a,b,p,n in SL.SH if p==place and (len(sys.argv)<8 or n in sys.argv[7].split(",")) for f in range(a,b) if par==2 or f%2==par]
    X_=os.environ.get("EXT","png"); jobs=[j for j in jobs if mode=="still" or not os.path.exists(j[1]+"."+X_)]
    if mode=='work' and os.environ.get('SPARSE'): jobs=[j for j in jobs if j[0]%30==0]      # quick first look at every shot
    if not jobs and place!="port": sys.exit()
    sc=build("park" if place=="port" else place,Wd,Sm); TABLEPH=tableph(); print("build",round(time.time()-t0,1),flush=True)
    if place=="port":                                      # cut-out busts for the drawn screens
        sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"; sc.render.resolution_x=sc.render.resolution_y=int(os.environ.get("PRES",560))
        J="hero:flat,shock,smug,sad,evil,tender,worry,grin,angry maya:happy,bored,tender boss:angry,worry,suspect gran:tender,suspect teen:bored,happy,angry beard:suspect,angry,worry pony:happy,angry,bored kid:angry,happy kid2:sad,happy kid3:shock,angry lap:smug,bored,tired,angry read:happy,tired,shock mom:tender,worry goose:x gooseb:x herob:grin,sad,smug,evil"
        for q in os.environ.get("PJOBS",J).split():
            n,fs=q.split(":")
            for f in fs.split(","):
                clear(); light("day"); b=n in("herob","gooseb"); k=dict(herob="hero",gooseb="goose").get(n,n)
                if k=="goose": gooseP("goose",0,0,-28 if not b else -60,False,0.); hd=1.22; z=hd-.12 if not b else .75
                else: c=CH[k]; P(k,0,0,-8,"rest" if not b else {"grin":"up","sad":"rest","smug":"hipR","evil":"selfie"}[f],f,1.,blinks=False); bpy.context.view_layer.update(); hd=c.neck.matrix_world.translation.z; z=hd-.03 if not b else .92
                if b and f=="evil": on("ph")
                keep=set(); 
                for o in bpy.data.objects:
                    if o.type=="MESH" and not any(o.name.startswith(x) for x in((k,)+(("ph",) if b else ()))): o.hide_render=True
                w=(1.17 if k!="goose" else .72) if not b else 2.15
                sc.camera.data.lens=60; T.camera(sc.camera,(.0,-(w*60/36)-.0,z),(0,0,z),60,0); sc.render.filepath=f"{out}/{n}_{f}.png"; bpy.ops.render.render(write_still=True); print("done",n,f,flush=True)
        sys.exit()
    if X_=="jpg": sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=97
    for f,p in jobs:
        if mode in("work","plate"):
            if os.path.exists(p+"."+X_): continue
            _room()
            try: os.close(os.open(p+".lock",os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            print("claim",p,flush=True)
        t1=time.time(); n=frame(f) if mode!='plate' else plate(*f); mode!='plate' and json.dump(heads(sc),open(p+".json","w")); sc.render.filepath=p+".tmp."+X_; bpy.ops.render.render(write_still=True); os.replace(p+".tmp."+X_,p+"."+X_); old=f"{os.environ.get('OLD','/nope')}/f_{f if isinstance(f,int) else 0:05d}.png"; os.path.exists(old) and os.remove(old); print("done",n,f,round(time.time()-t1,1),flush=True)
