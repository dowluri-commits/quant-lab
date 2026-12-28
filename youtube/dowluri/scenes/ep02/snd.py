"""full mix: narrator + characters in front, a music track per chapter, room tone per place, effects tied to the picture -> mix.wav"""
import os, sys, re, json
import numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); B="/tmp/claude-0/s/176501027019/scratchpad/"; EP=B+"ep02/"
src=open(HERE+"/../pilot3d/sound.py").read(); a=src.index("SR = 48000"); b=src.index("# ---- voice")          # reuse the helpers only
import subprocess
TL=json.load(open(HERE+"/tl.json")); class_=type("TI",(),dict(T=dict(END=TL["total"]),L={})); TI=class_
exec(compile(src[a:b],"helpers","exec"))
_z=np.zeros
class npz: pass
import itertools; _c=itertools.count(); os.makedirs(EP+'bus',exist_ok=True)
def zeros2(): return np.memmap(EP+f'bus/{next(_c)}.f32',np.float32,'w+',shape=(n,2))          # on disk, not in memory
def _mv(y,k): cs=np.cumsum(np.insert(y.astype(np.float64),0,0)); i=np.arange(len(y)); h=k//2; return (cs[np.minimum(i+h,len(y))]-cs[np.maximum(i-h,0)])/k
BL,OV=40*SR,SR//2
def filt(a,H,big=20*SR*60):
    """zero-phase filter in 40 s blocks with half a second of overlap thrown away, so memory stays small"""
    a=np.asarray(a,np.float32); N=len(a); out=np.empty_like(a) if N<SR*200 else zeros2()[:N]
    for i in range(0,N,BL):
        l,r_=max(0,i-OV),min(N,i+BL+OV); m=r_-l+2*OV; g=H(np.fft.rfftfreq(m,1/SR)).astype(np.float32); z=_z((m,a.shape[1]),np.float32); z[OV:OV+r_-l]=a[l:r_]
        z=np.fft.irfft(np.fft.rfft(z,axis=0)*g[:,None],m,axis=0); j=min(N,i+BL); out[i:j]=z[OV+i-l:OV+j-l]
    return out
def lp(a,f): return filt(a,lambda F:1/np.sqrt(1+(F/f)**4))
def hp(a,f): return filt(a,lambda F:(F/f)**2/np.sqrt(1+(F/f)**4))
def eq(a,bands,shelf=None):
    def H(F):
        F=F+1e-6; g=np.zeros(len(F))
        for f,o,d in bands: g+=d*np.exp(-.5*(np.log2(F/f)/(o/2))**2)
        if shelf: g+=shelf[1]/(1+(shelf[0]/F)**3)
        return 10**(g/20)
    return filt(a,H)
def curve(pts):
    k=np.arange(0,n+480,480); return np.interp(np.arange(n,dtype=np.float32),k,np.interp(k/SR,[p[0] for p in pts],[p[1] for p in pts])).astype(np.float32)
def level(x,target=-17.,ratio=3.):
    ee=np.sqrt(np.maximum(_mv(x[:,0]**2,int(.03*SR)),0))+1e-6; l_=20*np.log10(ee); d=np.clip(l_-target,-14,12); g=-d*(1-1/ratio); g[l_<-44]=0; g=_mv(g,int(.05*SR)); return (x*db(np.clip(g,-9,6))[:,None]).astype(np.float32)
import shotlist as SL
w=SL.w; e=SL.e; X=TL["x"]; ST={nm:a/30 for a,b_,p,nm in SL.SH}; EN={nm:b_/30 for a,b_,p,nm in SL.SH}
PIL=json.load(open(HERE+"/tm.json")); q=PIL["T"]; POPS=json.load(open(HERE+"/pops.json"))
F2=lambda i:EP+f"sx/s{i}.mp3" if os.path.exists(EP+f"sx/s{i}.mp3") else SFX+f"s{i}.mp3"
R=lambda i:norm(read(F2(i)))
def shape(x,front=True):
    r=np.sqrt((x[np.abs(x[:,0])>.02]**2).mean()); x=hp(x*db(-19.5)/r,80); d=np.tanh(x*1.6)/1.6
    x=eq(x,[(260,1.3,-3.0),(3200,1.6,4.0)],(7500,2.5)); x=level(x)*db(1.5); return np.tanh(x*1.5)/1.5,d
voice=zeros2(); dry=zeros2()
x,sr=sf.read(EP+"narr.wav",dtype='float32'); x=np.stack([x,x],1)[:n]; v,d=shape(x); voice[:len(v)]+=v; dry[:len(d)]+=d
for k,(a_,b_) in SL.SAY.items():
    x,sr=sf.read(B+f"koko/{k}.wav"); x=x if x.ndim==1 else x[:,0]; i=np.where(np.abs(x)>.02*np.abs(x).max())[0]; x=x[max(0,i[0]-200):i[-1]+int(.12*sr)]
    x=np.interp(np.arange(0,len(x)-1,sr/SR),np.arange(len(x)),x); x=np.stack([x,x],1); v,d=shape(x)
    if k in("mo1","mo2"): v=eq(v,[(1500,2.,3.)],(5000,-9.)); v=hp(v,220)                              # mom is on the phone
    put(voice,verb(v,.08,.25),a_,-.5); put(dry,d,a_)
# ---- music, one track per chapter
mus=zeros2()
def music(i,start,at,end,lev=-30,fi=.05,fo=.35):
    p=EP+f"mus/{i}.mp3"; p=p if os.path.exists(p) else SFX+f"m{i}.mp3"; a=norm(read(p,False)); L_=int((end-at)*SR); a=a[int(start*SR):]
    if len(a)<L_: k=int(.6*SR); m0=fade(a,.01,.6); out=np.zeros((L_+k,2)); t=0
    if len(a)<L_:
        while t<L_: s_=m0[:max(0,len(out)-t)]; out[t:t+len(s_)]+=s_; t+=len(m0)-k
        a=out
    a=a[:L_]; a=a*db(lev)/np.sqrt((a**2).mean()); put(mus,fade(a,fi,fo),at)
music(6,0,0,q["DECL"]+.02,-30,.02,.03); music(595,0,q["NOTIF"]+.1,q["M"]+.05,-31,.6,.25); music(6,12.,q["M"],w(105),-29,.02,.5)
music(9,0,w(105),X["door1"],-30,.1,.02); music(9,8,X["door1"]+1.2,SL.SAY["g1"][0]-.4,-30,.5,.15); music(602,0,w(190),w(266),-30,.6,.12)
music(595,20,w(273),w(313),-30,.3,.8); music(506,0,w(313)+.3,w(385),-31,.8,.3); music(635,0,w(385),X["trumpet"]-.25,-29,.1,.04); music(635,24,w(412),w(518)-.45,-28.5,.1,.05)
music(76,0,w(529),w(556)-.05,-28,.5,.2); music(72,0,w(573),w(648),-28,.15,.3); music(602,30,w(648),w(714),-30,.2,.4); music(357,8,w(714),w(735),-30,.4,.4); music(357,30,w(780),w(826)-.1,-29,.6,.08)
music(168,0,w(826),w(892),-30,1.2,1.); music(22,0,w(892),w(990),-31,1.,1.4); music(599,0,w(1106)-.2,w(1197),-28.5,1.6,1.4); music(839,0,w(1197),TL["fin"]+.8,-28.5,1.2,.6); music(6,0,X["goosebuzz"]+.8,n/SR,-25,.05,1.6)
# ---- room tone per place
amb=zeros2()
def room(i,at,end,lev,fc=5200,off=2.):
    a=norm(read(F2(i),False)); a=a[int(off*SR):] if len(a)>(off+6)*SR else a; L_=int((end-at)*SR); a=np.tile(a,(L_//len(a)+1,1))[:L_]; a=lp(a,fc); a*=db(lev)/np.sqrt((a**2).mean()); put(amb,fade(a,.12,.12),at)
S,BZ=q["STARE"],q["BUZZ"]; C0=TL["cafe_end"]
g0=curve([(0,1.25),(q["DECL"],1.25),(q["DECL"]+.25,.55),(S-.1,.5),(S+.35,.06),(BZ+1.0,.06),(BZ+1.8,.6),(q["K"],.6),(q["K"]+.3,.22),(q["M"]-.05,.22),(q["M"]+.2,1.1),(C0,1.),(C0+.1,1)]); c_=zeros2(); s444=norm(read(F2(444) if 0 else SFX+"s444.mp3",False))[SR*8:]; L_=int(C0*SR); s444=lp(np.tile(s444,(L_//len(s444)+1,1))[:L_],5200); s444*=db(-31)/np.sqrt((s444**2).mean()); c_[:L_]=s444; amb+=c_*g0[:,None]
PLB=dict(street=(1210,-37),park=(1210,-34),office=(2532,-40),bedroom=(1782,-41),cafe=(462,-36))
i=0
while i<len(SL.SH):                                         # join neighbouring shots of one place
    a_,b_,p,nm=SL.SH[i]; j=i
    while j+1<len(SL.SH) and SL.SH[j+1][2]==p: j+=1
    if p in PLB and nm not in("radiator","creative","neighbors","buycafe"): room(PLB[p][0],a_/30,SL.SH[j][1]/30,PLB[p][1])
    i=j+1
room(3022,ST["party"],EN["leave"],-33); room(1874,ST["showerthink"],EN["showerthink"],-33); room(1782,ST["neighbors"],EN["neighbors"],-38); room(1048,ST["floor"],w(1040),-31,8000,0.); room(1048,ST["sleep307"],w(324),-37,8000,0.); room(3022,ST["truck"],EN["truck"],-38)
# duck under speech
en=np.sqrt(np.maximum(0,_mv(dry[:,0]**2,int(.05*SR)))); del dry; on=(en>db(-38)).astype(float); step=480; o2=on[:n-n%step].reshape(-1,step).max(1); la,rel=int(.14*SR)//step,int(.38*SR)//step
hold=np.array([o2[max(0,i-rel):i+la+1].max() for i in range(len(o2))]); kk=np.hanning(17); duck=np.interp(np.arange(n),np.arange(len(hold))*step,np.convolve(np.pad(hold,8,"edge"),kk/kk.sum(),"valid"))[:,None]
duck=duck.astype(np.float32); del en
_late=[]
def out_(a,i,j,x):
    if _late: a[_late[0]:_late[1]]=_late[2]
    _late[:]=[i,j,x]
def fl(a):
    a[_late[0]:_late[1]]=_late[2]; _late.clear()
def under(a,drop,scoop,wide=1.):
    for i in range(0,n,BL):                                  # block by block, in place
        l,r_=max(0,i-OV),min(n,i+BL+OV); j=min(n,i+BL); x=np.array(a[l:r_]); m=x.mean(1,keepdims=True); x=(m*(.82-wide)+x*wide).astype(np.float32); y=eq(x,[(2200,3.2,-scoop)])*np.float32(db(-drop)); x=x[i-l:j-l]; y=y[i-l:j-l]; k=duck[i:j]; out_(a,i,j,x*(1-k)+y*k)
    fl(a); return a
mus=under(mus,7.,9.,1.35); amb=under(amb,8.,8.,1.3)
# ---- effects
fx=zeros2(); L=PIL["L"]; swh=speed(R(1490),1.); pop,coin,cut=R(2358),R(2069),lambda a,d,o=.2:fade(a[:int(d*SR)],.001,o)
def buzz(t,g=-21,pan=0.,ds=(0,.40),d=.28):
    for k_ in ds: u=np.arange(int(d*SR))/SR; y=np.sign(np.sin(2*np.pi*152*u))*.5+np.sin(2*np.pi*152*u); y=lp(np.stack([y,y],1),700)*np.clip(np.minimum(u,d-u)/.02,0,1)[:,None]; put(fx,y,t+k_,g,pan)
def honk(t,g=-19,f=1.,pan=0.,d=.26):
    u=np.arange(int(d*SR))/SR; f0=f*(330+90*np.sin(np.pi*np.clip(u/d,0,1))-60*u/d); ph=np.cumsum(f0)/SR; y=(2*(ph%1)-1)+.6*(2*((ph*1.007)%1)-1)+rng.normal(size=len(u))*.12; y*=np.clip(u/.012,0,1)*np.clip((d-u)/.06,0,1); y=np.stack([y,y],1); y=hp(eq(y,[(900,.8,10),(1900,.7,8),(3400,.8,4)],(4500,-10)),300); put(fx,norm(y),t,g,pan)
def cash(t,g=-24,r=1.,pan=0.): put(fx,speed(coin,r),t,g,pan)
def pp(t,g=-26,r=1.,pan=0.): put(fx,speed(pop,r),t,g,pan)
def sw(t,g=-25,r=1.,pan=0.): put(fx,cut(speed(swh,r),.6),t-.10,g,pan)
def boom(t,g=-15): put(fx,tone(95,45,.55,(1,.25),dec=6),t,g)
def thud(t,g=-13): put(fx,cut(R(498),.6),t,g); boom(t,g+1)
def riser(t0,t1,g=-30): m=int((t1-t0)*SR); y=lp(rng.normal(size=(m,2)),3500)*(np.linspace(0,1,m)[:,None]**2.4); put(fx,fade(y,.01,.02),t0,g)
# cafe (as in the sample)
pp(L["n1a"][0]+1.35,-25); pp(q["B"]+.30,-27,1.3); put(fx,tone(420,250,.13,(1,.2)),q["C"]+1.02,-24); put(fx,tone(180,120,.05,(1,.4),dec=40),q["TAP"],-17); put(fx,tone(1320,1320,.11,(1,.15),dec=8),q["TAP"]+.05,-24)
put(fx,fade(R(946)[:int(1.3*SR)],.001,.3),q["DECL"],-15); boom(q["DECL"]); [put(fx,tone(900,1500,.06,(1,.1),dec=25),t,-29,p) for t,p in((q["F"]+.37,-.4),(q["F"]+1.07,.4),(q["F"]+1.87,0),(S+.58,.4),(S+1.18,0))]
put(fx,lp(R(2228),5000)[:int(1.*SR)],q["COUGH"],-21,-.35); buzz(BZ,-21,-.15); put(fx,R(2354),q["NOTIF"]+.05,-19); cash(q["NOTIF"]+.30,-23); put(fx,R(2344),q["K"]+2.05,-26); boom(q["K"]+2.12,-20)
for i_,t in enumerate(POPS): pp(t,-25,1+.07*i_); cash(t+.05,-29,1+.05*i_)
sw(q["TITLE"],-19); [boom(q["TITLE"]+d_,g_) for d_,g_ in((.16,-13),(.38,-19))]
# drawn shots arrive with a swish, 3D cuts stay clean
for a_,b_,p,nm in SL.SH:
    if nm in SL.WAS2D and nm not in("wrong","why","c306","c307","bottom","messages","knees","birds","lastmsg","everynight","muted"): sw(a_/30,-27,1+.12*((a_//7)%4),(-.3,.3)[a_%2])
for t in[w(k_) for k_ in(71,152,273,518,591,714,826,892,949,1197,1225)]: sw(t,-22,.8)
for k_ in(65,67,69): thud(w(k_),-20)
[put(fx,t_,w(87),-24) for t_ in[tone(700,240,.22,(1,.1),dec=6)]]; cash(w(94),-20); [ (pp(ST["receipt"]+.12+.28*k_,-24,1+.08*k_),cash(ST["receipt"]+.15+.28*k_,-29,1.1)) for k_ in range(4)]
t=X["door1"]; thud(t,-9); put(fx,cut(R(784),.5),t,-15); put(fx,tone(1400,1330,.5,(1,.5,.3),dec=7),t+.01,-26); put(fx,cut(R(1212),2.),t+.25,-28) if 0 else None
for k_ in range(11): cash(w(117)+.10*k_,-25,1+.04*k_,(-.4,.4)[k_%2])
[cash(w(k_),-22) for k_ in(132,138,445,641+3)]; [ (pp(w(161)+.5+.045*k_,-30,1+.03*k_)) for k_ in range(19)]; put(fx,cut(R(605),2.2,.5),e(189)-.05,-24)
[cash(w(k_),-21) for k_ in(218,219)]; [cash(w(249)-.1+.042*k_,-28,1+.012*k_) for k_ in range(18)]; thud(w(253),-15); boom(w(266),-13); put(fx,tone(160,120,.06,(1,.3),dec=30),w(269),-20); boom(w(281),-18); thud(w(304)-.02,-10); put(fx,fade(R(946)[:int(.8*SR)],.001,.3),w(304),-21)
for k_,g_ in((325,-18),(373,-21),(887,-19)): buzz(w(k_)-.25,g_-2); put(fx,R(2354),w(k_),g_)
[put(fx,cut(R(2354),.5),ST["cabo"]+.18*k_,-29,(-.3,.3)[k_%2]) for k_ in range(10)]; boom(w(335),-18); [thud(w(k_),-18) for k_ in(399,402)]; put(fx,R(2354),w(370),-24)
t=X["trumpet"]; put(fx,cut(R(980),1.4,.2),t,-7); put(fx,cut(R(478),1.6,.6),t+1.35,-30); [cash(ST["gregmad"]+.05*k_,-29,1+.01*k_) for k_ in range(30)]; sw(ST["paycheck"]+.9,-22); boom(ST["paycheck"]+1.2,-17)
put(fx,cut(R(2532),1.5,.2),w(439)-.05,-22); [cash(w(445)+.065*k_,-27,1+.012*k_,(-.6,0,.6)[k_%3]) for k_ in range(31)]; [cash(w(496)+.05*k_,-28,1+.01*k_) for k_ in range(22)]
t=w(518); boom(t+.5,-12); riser(t-.9,t+.45,-27); honk(t+.95,-15); honk(ST["goosestare"]+.5,-20,.9); honk(w(546)+.3,-14); f1=X["fight1"]
for k_,d_ in enumerate((-.1,.35,.7,1.2,1.65,2.1,2.5,2.9)): t_=ST["fight"]+.5+max(0,d_); (t_<EN["fight"]-.1) and (honk(t_,-18,1+.12*(k_%3),(-.4,.4)[k_%2]),put(fx,cut(R(784),.35),t_+.18,-21,(.3,-.3)[k_%2]))
put(fx,cut(R(478),2.,.8),ST["fight"]+1.,-31); t=ST["buzz"]
while t<X["fall"]-.6: buzz(t,-22,0,(0,)); t+=.36
buzz(X["fall"]-.6,-19,0,(0,),.5); thud(X["fall"]+.02,-13); [cash(ST["viral"]+.09*k_,-29,1+.008*k_) for k_ in range(34)]; put(fx,cut(R(429) if os.path.exists(F2(429)) else R(444),3.,1.2),w(585),-26); boom(w(585),-11); [cash(w(585)+.07*k_,-25,1+.01*(k_%9),(-.5,.5)[k_%2]) for k_ in range(24)]
boom(w(605),-15); [pp(w(605)+.5*2**(-k_/9)*k_*.35,-28,1+.03*k_) for k_ in range(14)]; [ (thud(ST[k_]+.1,-17),cash(ST[k_]+.25,-22)) for k_ in("soldhouse","buycafe","buypond")]; put(fx,cut(R(2834) if os.path.exists(F2(2834)) else R(1048),.4),ST["radiator"]+.3,-32); honk(ST["ownyou"]+1.35,-20); honk(ST["goosethinks"]+.9,-18)
put(fx,tone(900,120,2.6,(1,.2),dec=.9),w(668),-25); boom(w(672),-13); [honk(ST[k_]+d_,-19,f_,p_) for k_,d_,f_,p_ in(("rematch",.4,1,.3),("rematch",1.4,1.1,.3),("twogeese",.3,1,.4),("twogeese",.6,1.2,-.4),("twogeese",1.3,1,.4))]; [cash(w(698)+.05*k_,-27) for k_ in range(12)]
put(fx,cut(R(1376),1.6,.3),ST["meanpost"]+.6,-24); riser(w(728)-1.0,w(731),-26); boom(w(731),-10); [cash(w(729)+.045*k_,-26,1+.01*k_) for k_ in range(34)]; thud(w(754),-14); boom(w(757),-20); boom(w(761),-18); [pp(w(766)-.2+.06*k_,-27,1+.03*k_) for k_ in range(26)]
[cash(w(787)-.3+.2*k_,-24,1+.03*k_) for k_ in range(8)]; [thud(ST[k_]+.08,-18) for k_ in("pizza","ohio")]; put(fx,cut(R(1433),.5),ST["truck"]+1.3,-22); [ (boom(w(k_),g_),[cash(w(k_)+.05*j,-26,1+.01*j,(-.5,.5)[j%2]) for j in range(m_)]) for k_,g_,m_ in((819,-15,8),(821,-12,14),(823,-8,30))]
[put(fx,tone(420-20*k_,330-20*k_,.12,(1,.1),dec=14),w(842)+.10*k_,-28) for k_ in range(7)]; put(fx,tone(500,180,.6,(1,.1),dec=4),w(863),-25); [ (thud(w(k_),-18)) for k_ in(921,924,927)]; [boom(w(k_),g_) for k_,g_ in((933,-18),(936,-20),(939,-22))]
t=ST["door2"]+.55*(EN["door2"]-ST["door2"]); thud(t,-13); put(fx,tone(1400,1330,.5,(1,.5,.3),dec=7),t+.01,-28); put(fx,cut(R(2782),1.6,.5),w(1027)+.4,-24); [put(fx,tone(90,60,.16,(1,.3),dec=14),t_,-20) for t_ in np.arange(w(1027)+.2,w(1040)-.1,.95) for t_ in(t_,t_+.24)]
put(fx,tone(150,140,.10,(1,.4),dec=30),w(1041)-.1,-18); buzz(w(1043)-.1,-22); put(fx,R(2354),w(1043)+.1,-19); [put(fx,tone(180,140,.09,(1,.4),dec=22),w(k_),-18) for k_ in(1063,1066)]; put(fx,cut(R(2354),.5),w(1069),-26)
m=int((w(1081)-w(1075))/.055); [put(fx,tone(1500,1200,.018,(1,),dec=80),w(1075)+.055*k_,-36) for k_ in range(m)]; [pp(w(k_),-27,.9+.05*(k_%4)) for k_ in(1081,1094,1095,1096,1097,1114,1119,1122,1129,1136,1159,1163)]; [pp(w(1100)+.35*k_,-28) for k_ in range(3)]
for k_ in(0,1.05): put(fx,tone(440,440,.45,(1,.0),dec=1.)+tone(480,480,.45,(1,.0),dec=1.),ST["call"]+1.25+k_,-33) if ST["call"]+1.25+k_<ST["pickup"]-.3 else None
put(fx,tone(300,200,.04,(1,.5),dec=40),ST["pickup"]+.25,-26); [put(fx,tone(880*(1+.02*k_),880*(1+.02*k_),.12,(1,.2),dec=16),w(1187)-.3+.04*k_,-37) for k_ in range(29)]
[cash(t_,-24) for t_ in(w(1199),)]; put(fx,cut(R(1376),2.2,.4),ST["writes"]+.5,-28); pp(w(1222),-22); cash(w(1223),-20); [pp(w(k_),-24) for k_ in(1246,1248,1251)]
g_=X["goosebuzz"]; buzz(g_-.1,-17); put(fx,R(2354),g_,-15); cash(g_+.1,-17); honk(g_+.95,-11); honk(g_+1.4,-13,1.15); sw(ST["endcard"],-19); boom(ST["endcard"]+.12,-13)
fx*=(1-.35*duck)                                           # effects lean back a little while someone talks
on=on>0; r=lambda *z:round(10*np.log10(np.mean([np.mean(sum(np.array(a[i:i+BL]) for a in z)[on[i:i+BL]]**2) for i in range(0,n,BL) if on[i:i+BL].any()])+1e-12),1)
print("voice",r(voice),"music+room",r(mus,amb),"effects",r(fx)); pk=0.
with sf.SoundFile(EP+"mix.wav","w",SR,2,"FLOAT") as f:
    for i in range(0,n,BL):
        x=np.array(voice[i:i+BL])+mus[i:i+BL]+amb[i:i+BL]+fx[i:i+BL]; x=np.tanh(x*1.02)/1.02; t=np.arange(i,i+len(x)); x*=np.clip((n-t)/(.8*SR),0,1)[:,None].astype(np.float32); pk=max(pk,float(np.abs(x).max())); f.write(x)
print("peak",round(pk,2),"len",n/SR)
