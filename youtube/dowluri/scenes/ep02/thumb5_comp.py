from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, math
W,H=3840,2160
def load(n,lo=150):
    o=Image.open(n+".png").convert("RGBA"); a=np.array(o).astype(float); a[...,3]=np.clip((a[...,3]-lo)/(235-lo),0,1)*255; return a
def im(a,s,flip=False):
    i=Image.fromarray(a.astype("uint8"),"RGBA"); i=i.resize((int(i.width*s),int(i.height*s)),3); return i.transpose(0) if flip else i
import cv2
def big(m):      # keep only the main shape, with a smooth edge
    n,l,st,_=cv2.connectedComponentsWithStats((cv2.erode((m>128).astype("uint8"),np.ones((7,7)))),connectivity=4); k=(l==1+st[1:,4].argmax()).astype("uint8"); k=cv2.dilate(k,np.ones((9,9)))
    return np.minimum(m,cv2.GaussianBlur(k.astype(float)*255,(0,0),2))
# woman: drop the old lettering above her hair
w=load("woman"); yy,xx=np.mgrid[:w.shape[0],:w.shape[1]]; u=w.shape[1]/600
w[...,3][(yy<210*u)&((((xx-345*u)/(185*u))**2+((yy-205*u)/(131*u))**2)>1)&(xx>150*u)&(yy<165*u)&(xx<420*u)]=0; w[...,3][(yy<74*u)|((yy<130*u)&(xx<150*u))|((yy<100*u)&(xx>420*u))]=0
# beard: opaque from the rail down
b=load("beard"); src=np.array(Image.open("hs.png").convert("RGB").crop([int(v*4.8) for v in(420,50,800,450)])); yy,xx=np.mgrid[:b.shape[0],:b.shape[1]]; v=b.shape[1]/570
cc=np.ones(b.shape[:2],bool)
for X,Y,R in((89,268,36),(101,240,25),(54,262,22),(40,284,18),(133,249,19),(157,279,25)): cc&=((xx-X*v)**2+(yy-Y*v)**2)>(R*v)**2
b[...,3][(xx<128*v)&(yy<300*v)&cc]=0; f=(xx<128*v)&(yy<335*v)&~cc; q_=src.copy(); q_[(src.min(2)<150)|((src[...,0].astype(int)-src[...,1])>25)]=(232,238,255); b[f,:3]=q_[f]; b[f,3]=255
rt=np.interp(xx/v,[10,60,240,360,500,570],[299,306,314,312,300,287]); k=((yy>rt*v)&(xx>18*v))|((yy>277*v)&(xx>42*v)&(xx<200*v)); b[k,:3]=src[k]; b[k,3]=255
h=load("hero"); yy,xx=np.mgrid[:h.shape[0],:h.shape[1]]; z=h.shape[1]/590
h[...,3][((xx>372*z)&(yy<296*z))|(xx>425*z)|((yy>340*z)&(xx<70*z)&(h[...,:3].min(2)>105))]=0
h[...,3]=big(h[...,3]); h[...,3][(yy>355*z)&(xx<27*z)]=0
cv=Image.new("RGB",(W*1,H)); d=ImageDraw.Draw(cv); mid=1760
def rays(cx,cy,c1,c2,box):
    l=Image.new("RGB",(W,H),c1); q=ImageDraw.Draw(l)
    for k in range(20):
        a=k*math.pi/10; q.polygon([(cx,cy)]+[(cx+5000*math.cos(a+e),cy+5000*math.sin(a+e)) for e in(0,math.pi/20)],fill=c2)
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(box,fill=255); cv.paste(l,(0,0),m)
rays(700,1300,"#ff2f6d","#ff5c8d",[(0,0),(mid+170,0),(mid-170,H),(0,H)]); rays(3000,1100,"#0b57e8","#2f7dff",[(mid+170,0),(W,0),(W,H),(mid-170,H)])
ImageDraw.Draw(cv).line([(mid+170,-10),(mid-170,H+10)],fill="white",width=34)
def put(i,x,y,o=16):
    a=i.split()[3]; P=60; p=Image.new("L",(i.width+2*P,i.height+2*P),0); p.paste(a,(P,P)); g=p.resize((p.width//4,p.height//4)).filter(ImageFilter.MaxFilter(2*(o//4)+1)).resize(p.size,3).filter(ImageFilter.GaussianBlur(2)).point(lambda t:255 if t>128 else 0).filter(ImageFilter.GaussianBlur(2))
    sh=g.filter(ImageFilter.GaussianBlur(30)).point(lambda t:int(t*.45)); cv.paste((10,8,30),(x-P+14,y-P+26),sh)
    cv.paste((255,255,255),(x-P,y-P),g); cv.paste(i,(x,y),i)
W1=im(w,.93); put(W1,-130,H-W1.height+6)
HE=im(h,1.0); HX,HY=1040,470; put(HE,HX,HY)
B=im(b,.90); put(B,W-B.width+4,720)
def txt(s,cx,cy,sz,col,ang,f="LilitaOne.ttf",st=34):
    F=ImageFont.truetype("/root/.fonts/"+f,sz); l=Image.new("RGBA",(2600,900),(0,0,0,0)); q=ImageDraw.Draw(l)
    q.text((1312,466),s,font=F,fill="#0c0a18",anchor="mm",stroke_width=st+12,stroke_fill="#0c0a18")
    q.text((1300,450),s,font=F,fill=col,anchor="mm",stroke_width=st,stroke_fill="#0c0a18")
    m=Image.new("L",l.size,0); ImageDraw.Draw(m).text((1300,450),s,font=F,fill=255,anchor="mm")
    l=l.rotate(ang,3); cv.paste(l,(cx-1300,cy-450),l)
txt("LOVES YOU",800,200,292,"#ffffff",3); txt("+$1",620,600,540,"#3cf23c",3)
txt("HATES YOU",3030,200,292,"#ffffff",-3); txt("+$1",2640,600,540,"#3cf23c",-3)
cv.save("t.png"); cv.resize((1280,720),3).save("t.jpg",quality=92); cv.resize((246,138),3).save("s.png")
