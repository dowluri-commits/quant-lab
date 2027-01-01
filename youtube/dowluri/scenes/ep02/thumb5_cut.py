import os; os.environ["U2NET_HOME"]=os.path.abspath("m")
from rembg import remove,new_session
from PIL import Image
s=new_session("isnet-anime"); k=4.8
for n,f,b in(("hero","hs.png",(0,30,420,450)),("beard","hs.png",(420,50,800,450)),("woman","he.png",(255,90,560,345))):
    im=Image.open(f).convert("RGB").crop([int(v*k) for v in b]); o=remove(im,session=s); o.save(n+".png"); print(n,o.size,o.getbbox())
W=Image.new("RGB",(1800,620),(255,0,255)); x=0
for n in("hero","beard","woman"):
    o=Image.open(n+".png"); o.thumbnail((590,600)); W.paste(o,(x,0),o); x+=600
W.save("cuts.png")
