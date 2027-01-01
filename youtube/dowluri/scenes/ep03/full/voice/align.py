import json,re,difflib,sys
txt=open('/home/user/quant-lab/youtube/dowluri/script/stronger_FULL_voiceover_v02.txt').read(); W=re.findall(r"[A-Za-z0-9$'’-]+",txt); n=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
def split(R):
    o=[]
    for w,a,b,p in R:
        q=[x for x in re.split(r"[^A-Za-z0-9$'’]+",w) if x]; [o.append((x,a+(b-a)*i/len(q),a+(b-a)*(i+1)/len(q),p)) for i,x in enumerate(q)]
    return o
def align(fn,show=True):
    R=split(json.load(open(fn))); A=[n(w) for w in W]; B=[n(r[0]) for r in R]; t=[None]*len(W); e=[None]*len(W)
    for op,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if op=='equal':
            for d in range(j-i): t[i+d],e[i+d]=R[k+d][1],R[k+d][2]
        else:
            if show: print(op,W[i:j],[r[0] for r in R[k:l]],round(R[min(k,len(R)-1)][1],1))
            if l>k and j>i:
                a,b=R[k][1],R[l-1][2]
                for d in range(j-i): t[i+d]=a+(b-a)*d/(j-i); e[i+d]=a+(b-a)*(d+1)/(j-i)
    for i in range(len(t)):
        if t[i] is None: q=next(j for j in range(i,len(t)) if t[j] is not None); t[i]=e[i]=t[q]
    return W,t,e
if __name__=='__main__': align(sys.argv[1])
