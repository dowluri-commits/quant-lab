"""contact sheets of finished 3D frames: 3 moments per shot, labelled. python3 qc.py PLACE -> qc/PLACE_n.png"""
import sys,os,subprocess,glob; import shotlist as SL
E='/tmp/claude-0/s/176501027019/scratchpad/ep02/'
for pl in sys.argv[1:]:
    L=[]; miss=0
    for a,b,p,n in SL.SH:
        if p!=pl: continue
        for u in(.12,.5,.92):
            f=int(a+u*(b-a)); f-=f%2; f=max(f,a+a%2); q=f"{E}f_ep/f_{f:05d}.png"
            if os.path.exists(q): L.append((q,f"{n} {f}"))
            else: miss+=1
    for o in glob.glob(f"{E}qc/{pl}_*.png"): os.remove(o)
    for i in range(0,len(L),18):
        c=L[i:i+18]; cmd=["ffmpeg","-v","error","-y"]; fc=""
        for k,(q,t) in enumerate(c): cmd+=["-i",q]; fc+=f"[{k}]scale=640:-1,drawtext=text='{t}':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@.6[v{k}];"
        fc+="".join(f"[v{k}]" for k in range(len(c)))+(f"xstack=inputs={len(c)}:layout="+"|".join(f"{640*(k%3)}_{360*(k//3)}" for k in range(len(c))) if len(c)>1 else "copy"); cmd+=["-filter_complex",fc,"-frames:v","1",f"{E}qc/{pl}_{i//18}.png"]; subprocess.run(cmd)
    print(pl,"frames",len(L),"missing",miss)
