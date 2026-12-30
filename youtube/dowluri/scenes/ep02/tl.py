"""master timeline for the full video: narrator slices with gaps for dialogue. writes tl.json, tm.json, words.json (cafe), narr.wav"""
import json, os, re, subprocess
import numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); S="/tmp/claude-0/s/176501027019/scratchpad/"; A=HERE+"/../../audio/"; K=S+"koko/"
W=json.load(open(A+"thought_dollar_words_aligned.json")); SR=48000
r=subprocess.run(["ffmpeg","-v","error","-i",A+"thought_dollar_narrator_v01.mp3","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
X=np.frombuffer(r,np.float32).copy()
from vline import vo
SLOT={"b1": 1.63, "h1": 0.888, "g1": 0.854, "g2": 0.838, "y2": 0.795, "m2": 0.939, "mo1": 0.952, "y3": 2.668, "mo2": 3.244}      # room kept for each line, so new recordings never move the picture
def dur(n): a,sr=vo(n); return len(a)/sr
RMS=lambda t,w=.012: 20*np.log10(np.sqrt((X[max(0,int((t-w)*SR)):int((t+w)*SR)]**2).mean())+1e-7)
JOIN={924}                                               # spoken in one breath: no pause is added here
CUT={}
def cut(i):
    """the real pause between word i-1 and word i: the nearest stretch of true silence, not just a dip inside a word"""
    if i==0: return 0.
    if i in CUT: return CUT[i]
    t0=(W[i-1][2]+W[i][1])/2; n=np.arange(t0-.44,t0+.46,.005); q=np.array([RMS(t,.006) for t in n]); best=None
    for th in(-72,-62,-54):
        on=q<th; k=0
        while k<len(n):
            if on[k]:
                e=k
                while e+1<len(n) and on[e+1]: e+=1
                if (e-k)*.005>=.045: m=n[(k+e)//2] if (e-k)*.005<.12 else np.clip(t0,n[k]+.05,n[e]-.05); c=(abs(m-t0)-.25*min(.3,(e-k)*.005),float(m)); best=c if best is None or c<best else best
                k=e
            k+=1
        if best: break
    if not best: k=int(np.argmin(np.convolve(10**(q/20),np.ones(5)/5,"same"))); best=(0,float(n[k]))
    CUT[i]=best[1]; return best[1]
D={}                                                     # dialogue line -> (start,end)
seg=[]; cur=[0,0.35]                                      # (first token, new time of its first word)
off=0.35                                                 # new = old + off
def new(i,end=False): return W[i][2 if end else 1]+off
def at(i,t):
    """word i now starts at time t"""
    global off
    seg.append((cur[0],i,off)); cur[0]=i; off=t-W[i][1]
def say(n,t): D[n]=(round(t,3),round(t+dur(n),3)); return round(t+SLOT[n],3)
L={}
def line(n,i,j): L[n]=(round(new(i),3),round(new(j,1),3)); return L[n][1]
# ---- cafe, same beats as the sample
off=.35-W[0][1]
t=line("n1a",0,8); B=t+.18; at(9,B+.05); t=line("n1b",9,12); C=t+.22; at(13,C+.10); t=line("n1c",13,18)
DD=t+.30; TAP=DD+.55; DECL=TAP+.85; E=DECL+1.0; t=say("b1",E+.2); F=t+.35; at(19,F+.4); t=line("n2",19,24)
STARE=t+.3; COUGH=STARE+.45; BUZZ=COUGH+1.0; at(25,BUZZ+.3); t=line("n3",25,29); H=t+.12; NOTIF=H+.22; at(30,H+.40); t=line("n4a",30,31)
I=t+.10; at(32,I+.06); t=line("n4b",32,34); J=t+.35; at(35,J+.05); t=line("n4c",35,38); KK=t+.30; at(39,KK+.30); t=line("n5",39,50)
at(51,t+.40); t=line("n6a",51,53); M=t+.12; at(54,M+.10); t=line("n6b",54,60); N=t+.70; t=say("h1",N+.7); TITLE=t+.5; END=TITLE+2.3
T=dict(B=B,C=C,D=DD,TAP=TAP,DECL=DECL,E=E,F=F,STARE=STARE,COUGH=COUGH,BUZZ=BUZZ,G=BUZZ,H=H,NOTIF=NOTIF,I=I,J=J,K=KK,M=M,N=N,TITLE=TITLE,END=END)
for k in("b1","h1"): L[k]=D[k]
# ---- the rest
X_={}                                                    # named moments for effects
def gap(i,d): at(i,new(i)+d)
def talk(i,items,pre=.45,post=.45):
    """dialogue before word i: [(line, pause after)]"""
    t=new(i-1,1)+pre
    for n,p in items: t=say(n,t)+p
    at(i,t+post)
at(61,END+.15)
gap(109,.15); gap(117,.55); X_["door1"]=new(116,1)-.25
gap(119,.35)
talk(184,[("g1",.1)],.5,.7)
gap(190,.6); gap(217,.3); gap(220,.35); gap(246,.45); gap(266,.35); gap(273,.5); gap(313,.6); gap(336,.35); gap(338,.5); gap(367,.5); gap(385,.4)
X_["trumpet"]=new(411,1)+.1; talk(412,[("g2",.1)],1.75,.55)
gap(465,.25); gap(475,.3); gap(494,.2); gap(518,.7); gap(534,.3); gap(556,1.9); X_["fight1"]=new(555,1)-1.0; gap(573,.5); X_["fall"]=new(571,1); gap(585,.4); gap(591,.5)
gap(614,.4); talk(641,[("y2",.45)],.45,.75); gap(648,.7); gap(674,.4); gap(693,.3); gap(714,.5); gap(735,.5); gap(755,.4); gap(791,.35); gap(826,.7); gap(846,.4); gap(854,.4); gap(866,.6); gap(883,.7)
gap(892,.9)
sent=[i+1 for i in range(892,1289) if W[i][0][-1] in ".!?"]                        # the calm part breathes
big={903:.3,910:.5,932:.6,941:.8,949:.8,971:.7,990:.8,999:1.1,1021:.6,1024:.9,1027:1.0,1040:1.4,1043:.6,1045:.4,1047:1.2,1075:.6,1106:.9,1107:1.6,1129:.7,1140:.8,1152:.8,1167:1.2,1197:1.5,1207:.4,1223:1.1,1225:1.3,1275:.9,1285:.5,1288:.7}
for i in sent:
    if i==982: talk(982,[("m2",.1)],.6,.9)
    elif i==1185: talk(1185,[("mo1",.7),("y3",.65),("mo2",.2)],.5,1.0)
    else: gap(i,max(.25,big.get(i,0)))
FIN=new(1298,1); X_["goosebuzz"]=FIN+1.1; TOTAL=FIN+4.2                                    # ends on the goose, no end card
seg.append((cur[0],len(W),off))
out=np.zeros(int(TOTAL*SR)+SR,np.float32); NW=[]
for a,b,o in seg:
    c0,c1=cut(a),(cut(b) if b<len(W) else len(X)/SR)
    x=X[int(c0*SR):int(c1*SR)].copy(); k=int(.010*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k)
    p=int((c0+o)*SR)
    if p<0: x=x[-p:]; p=0
    out[p:p+len(x)]+=x
    NW+=[[W[i][0],round(W[i][1]+o,3),round(W[i][2]+o,3)] for i in range(a,b)]
sf.write(S+"ep02/narr.wav",out,SR)
def env(n):
    a,sr=vo(n); w=int(sr/30); k=len(a)//w; e=np.sqrt((a[:k*w].reshape(k,w)**2).mean(1)); return [round(float(x),3) for x in np.clip(e/(np.percentile(e,92)+1e-6),0,1)]
assert all(NW[i+1][1]>=NW[i][1]-.02 for i in range(len(NW)-1))
json.dump(dict(words=NW,say=D,env={n:env(n) for n in D},x={k:round(v,3) for k,v in X_.items()},title=round(TITLE,3),cafe_end=round(END,3),fin=round(FIN,3),total=round(TOTAL,3)),open(HERE+"/tl.json","w"))
json.dump(dict(T={k:round(v,3) for k,v in T.items()},L=L,env={n:env(n) for n in("b1","h1")}),open(HERE+"/tm.json","w"))
rng=dict(n1a=(0,9),n1b=(9,13),n1c=(13,19),n2=(19,25),n3=(25,30),n4a=(30,32),n4b=(32,35),n4c=(35,39),n5=(39,51),n6a=(51,54),n6b=(54,61))
wj={k:[NW[i] for i in range(a,b)] for k,(a,b) in rng.items()}
for n,txt in(("b1","Do you have another card?"),("h1","Make it a large.")):
    w=txt.split(); a,b=D[n]; c=np.cumsum([0]+[len(x)+1.5 for x in w]); c=a+(b-a)*c/c[-1]; wj[n]=[[x,round(c[i],3),round(c[i+1],3)] for i,x in enumerate(w)]
json.dump(wj,open(HERE+"/words.json","w"))
if __name__=="__main__": print("total %.1f s = %d:%02d"%(TOTAL,TOTAL//60,TOTAL%60),"| cafe ends",round(END,1),"| voice ends",round(FIN,1)); print(D); print(X_)
