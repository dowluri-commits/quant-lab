"""livelier narrator: small clean speed-up (also lifts the voice), wider pitch melody, tighter pauses, bright and even sound"""
import parselmouth as P, numpy as np, soundfile as sf, sys, scipy.signal as ss
from parselmouth.praat import call
from fractions import Fraction
RS,ST,EX,TP,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
x,sr=sf.read('vo0.wav'); fr=Fraction(1/RS).limit_denominator(400); y=ss.resample_poly(x,fr.numerator,fr.denominator)
s=P.Sound(y,sr); m=call(s,"To Manipulation",.01,80*RS,420*RS); pt=call(m,"Extract pitch tier"); n=call(pt,"Get number of points"); T=np.array([call(pt,"Get time from index",i+1) for i in range(n)]); F=np.array([call(pt,"Get value at index",i+1) for i in range(n)]); med=np.median(F); d=12*np.log2(F/med)
loc=np.array([np.median(d[max(0,i-25):i+26]) for i in range(n)]); d=np.where(np.abs(d-loc)>9,loc,d); k=ss.savgol_filter(np.clip(d,-6,9),9,2); G=F*2**((ST+EX*k)/12)
call(pt,"Remove points between",0,s.duration); [call(pt,"Add point",float(a),float(b)) for a,b in zip(T,G)]; call([m,pt],"Replace pitch tier"); dt=call("Create DurationTier","d",0,s.duration); call(dt,"Add point",0,1/TP); call([m,dt],"Replace duration tier"); z=call(m,"Get resynthesis (overlap-add)").values[0]
sf.write(out,z.astype(np.float32),sr); p=P.Sound(z,sr).to_pitch_ac(time_step=.01,pitch_floor=80,pitch_ceiling=500).selected_array['frequency']; v=p[p>0]; h=P.Sound(z,sr).to_harmonicity(); print(out,len(z)/sr,'f0',np.median(v),'sd',np.std(12*np.log2(v/np.median(v))),'hnr',h.values[h.values>-100].mean())
