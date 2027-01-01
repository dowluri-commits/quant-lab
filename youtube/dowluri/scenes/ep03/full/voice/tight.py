"""shorten the pauses, even the level; writes narr.wav"""
import numpy as np, soundfile as sf, json, re, subprocess; from align import align, W, txt
x,sr=sf.read('vb.wav'); hop=sr//200; n=len(x)//hop; e=np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(n)]); db=20*np.log10(e); db=np.convolve(db,np.ones(5)/5,'same'); thr=np.percentile(db,97)-38; sil=db<thr
runs=[]; i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if (j-i)*.005>=.10: runs.append([i*.005,j*.005])
        i=j
    else: i+=1
_,ts,te=align('asrb.json',False); mt=list(re.finditer(r"[A-Za-z0-9$'’-]+",txt)); between=[txt[a.end():b.start()] for a,b in zip(mt,mt[1:])]+['\n']; old=new=0; out=[]; pos=0; fade=int(.006*sr)
big={'JOKE':.0}
for a,b in runs:
    g=b-a; k=min(range(len(ts)-1),key=lambda q: abs((te[q]+ts[q+1])/2-(a+b)/2)); sep=between[k]; lim=.13
    if ',' in sep: lim=.15
    if re.search(r'[.!?]',sep): lim=.19
    if '...' in sep: lim=.34
    if '\n' in sep: lim=.34
    if re.match(r'(Tuesday|Wednesday|Thursday|Friday|Saturday|Monday)',txt[mt[k+1].start():]) and '\n' in sep: lim=.50
    if a<.02: lim=.10
    if b>n*.005-.05: lim=.25
    w=min(g,lim+.10*max(0,g-lim)) ; cut=g-w; old+=g; new+=w
    if cut>.02: c0=int((a+w*.62)*sr); c1=c0+int(cut*sr); out.append((pos,c0)); pos=c1
out.append((pos,len(x))); L=[]
y=x[out[0][0]:out[0][1]].copy()
for a,b in out[1:]:
    s=x[a:b].copy(); f=np.linspace(0,1,fade); y[-fade:]=y[-fade:]*(1-f)+s[:fade]*f; y=np.concatenate([y,s[fade:]])
sf.write('tight.wav',y.astype(np.float32),sr); print('pauses',round(old,1),'->',round(new,1),'length',round(len(y)/sr,1))
subprocess.run(['ffmpeg','-v','error','-y','-i','tight.wav','-af','highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.1:g=2.5,highshelf=f=7500:g=2.5,deesser=i=.25:f=.55,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=4,acompressor=threshold=-12dB:ratio=5:attack=2:release=50,loudnorm=I=-16:TP=-1.5:LRA=7:linear=false','-ar','48000','narr.wav'],check=True)
