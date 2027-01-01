import sys,json,subprocess,numpy as np; from faster_whisper import WhisperModel
from concurrent.futures import ThreadPoolExecutor
f=sys.argv[1]; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('small.en',compute_type='int8',cpu_threads=1,num_workers=4); n=8; L=len(x)
cut=[0]
for i in range(1,n):
    c=int(L*i/n); w=np.array([np.abs(x[j:j+3200]).mean() for j in range(c-64000,c+64000,800)]); cut.append(c-64000+800*int(w.argmin())+1600)
cut.append(L)
def go(i):
    s,_=m.transcribe(x[cut[i]:cut[i+1]],beam_size=5,word_timestamps=True,condition_on_previous_text=False); return [(w.word.strip(),w.start+cut[i]/16000,w.end+cut[i]/16000,w.probability) for q in s for w in q.words]
with ThreadPoolExecutor(4) as p: R=sum(p.map(go,range(n)),[])
json.dump(R,open(sys.argv[2],'w')); print(len(R),'words, mean conf',round(np.mean([r[3] for r in R]),3),'low',[(r[0],round(r[1],1)) for r in R if r[3]<.35][:40])
