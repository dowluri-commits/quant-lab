import json,numpy as np,soundfile as sf; from align import align,W
x,sr=sf.read('narr.wav'); hop=sr//200; n=len(x)//hop; db=20*np.log10(np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(n)])); db=np.convolve(db,np.ones(3)/3,'same'); thr=np.percentile(db,97)-30
_,t,e=align('asrn.json',False); o=[]
for i,a in enumerate(t):
    k=int(a/.005); j=k
    while j<min(n-1,k+90) and db[j]<thr: j+=1
    if j-k<4:      # inside speech: step back to a nearby gap if the word really began there
        pass
    a2=j*.005 if j<k+90 else a; o.append(max(a2,o[-1]+.02 if o else 0))
json.dump(dict(t=[round(q,3) for q in o],end=round(len(x)/sr+.9,2)),open('/home/user/quant-lab/youtube/dowluri/audio/ep03_words.json','w')); i=[k for k in range(len(W)) if 250<o[k]<253]; print([(W[k],round(o[k],2)) for k in i], np.diff(o).max())
