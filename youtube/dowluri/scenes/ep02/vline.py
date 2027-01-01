"""one character line, never clipped: starts just before the first sound, ends after the last one has faded"""
import os,numpy as np,soundfile as sf
D=os.path.dirname(os.path.abspath(__file__))+"/../../audio/lines/"
def vo(n):
    a,sr=sf.read(D+n+".wav",dtype="float32"); a=a if a.ndim==1 else a[:,0]; i=np.where(np.abs(a)>.01)[0]; j=np.where(np.abs(a)>.0025)[0]
    a=a[max(0,i[0]-200):min(len(a),j[-1]+int(.10*sr))].copy(); f=int(.004*sr); g=int(.07*sr); a[:f]*=np.linspace(0,1,f); a[-g:]*=np.linspace(1,0,g)**1.5; return a,sr
