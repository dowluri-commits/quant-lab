"""one place for all timings of the pilot"""
import wave, json, os
import numpy as np
K='/tmp/claude-0/s/176501027019/scratchpad/koko/'
import soundfile as sf
def load(n):
    a,sr=sf.read(K+n+'.wav'); i=np.where(np.abs(a)>0.01)[0]
    return a[max(0,i[0]-200):i[-1]+1200],sr
D={n:len(load(n)[0])/load(n)[1] for n in 'n1a n1b n1c b1 n2 n3 n4a n4b n4c n5 n6a n6b h1'.split()}
L={}; 
def put(n,t): L[n]=(round(t,3),round(t+D[n],3)); return t+D[n]
t=put('n1a',0.35); B=t+0.18; t=put('n1b',B+0.05); C=t+0.22; t=put('n1c',C+0.08)
DD=t+0.30; TAP=DD+0.55; DECL=TAP+0.95; E=DECL+1.15; t=put('b1',E+0.25)
F=t+0.35; t=put('n2',F+0.45); STARE=t+0.35; COUGH=STARE+0.45; BUZZ=COUGH+1.05; G=BUZZ
t=put('n3',BUZZ+0.35); H=t+0.12; NOTIF=H+0.22; t=put('n4a',H+0.40); I=t+0.10; t=put('n4b',I+0.05); J=t+0.35; t=put('n4c',J+0.05)
KK=t+0.30; t=put('n5',KK+0.30); t=put('n6a',t+0.45); M=t+0.12; t=put('n6b',M+0.10); N=t+0.75; t=put('h1',N+0.75); TITLE=t+0.55; END=TITLE+2.2
T=dict(B=B,C=C,D=DD,TAP=TAP,DECL=DECL,E=E,F=F,STARE=STARE,COUGH=COUGH,BUZZ=BUZZ,G=G,H=H,NOTIF=NOTIF,I=I,J=J,K=KK,M=M,N=N,TITLE=TITLE,END=END)
def env(n):
    a,sr=load(n); w=int(sr/30); k=len(a)//w; e=np.sqrt((a[:k*w].reshape(k,w)**2).mean(1)); return [round(float(x),3) for x in np.clip(e/ (np.percentile(e,92)+1e-6),0,1)]
if __name__=='__main__':
    json.dump(dict(T={k:round(v,3) for k,v in T.items()},L=L,env={n:env(n) for n in ('b1','h1')}),open('tm.json','w'),indent=0)
    print({k:round(v,2) for k,v in T.items()}); print(L)
