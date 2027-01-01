"""two thumbnails drawn with the same pieces as the video"""
import sys; from g2d import *
import g2d as D_
E=S; OUT=sys.argv[1]
def new(): f=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); return f,cairo.Context(f)
def img(c,p,x,y,h,r=0.):
    i=cairo.ImageSurface.create_from_png(p); k=h/i.get_height(); c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); c.set_source_surface(i,-i.get_width()/2,-i.get_height()); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
def glow(c,x,y,r,q,a): g=cairo.RadialGradient(x,y,0,x,y,r); q=hx(q); g.add_color_stop_rgba(0,*q[:3],a); g.add_color_stop_rgba(1,*q[:3],0); c.set_source(g); c.paint()
# A: everyone is thinking about you
f,c=new(); burst(c,"#1457ff","#25a4ff",0.,700,560,26,.0); glow(c,640,560,900,"#9be8ff",.9)
for n,x,y,h,cx,cy,k,fl in(("gran_suspect",150,1090,330,175,560,1.15,0),("teen_bored",1190,1095,320,1195,640,1.0,0),("beard_suspect",1420,1100,360,1480,640,1.05,0),("boss_angry",1740,1095,350,1765,640,1.0,0)):
    bust(c,n,x,y,h); cloud(c,cx,cy,k*1.25,0.,WHITE,fn=lambda c_: None if 0 else None,label="+$1") if 0 else cloud(c,cx,cy,k*1.35,0.,{175:GOLD,1195:AQUA,1480:CC[1],1765:CC[3]}[cx],label="+$1")
img(c,E+"big/hero_shock.png",650,1200,1230)
blk(c,"+$1",1475,365,415,GREEN if 0 else hx("#5cff3c"),hx("#0b6b2e"),r=-.05); f.write_to_png(OUT+"/thumb_A.png")
# B: who thinks about you at 3:07
f,c=new(); night(c,0.,"#06206e","#1f63ff",moon=False); glow(c,1330,560,900,"#46c4ff",.6); img(c,E+"big/hero_worry.png",470,1190,1220); glow(c,820,760,520,"#7fe9ff",.28)
c.save(); c.translate(1330,560); c.rotate(.05); c.translate(-1330,-560); box(c,900,385,880,310,64,CREAM,16,20); disc(c,1055,540,105,hx("#ff3b1f")); blk(c,"?",1055,612,200,WHITE,hx("#8f1408")); blk(c,"+$1",1470,630,255,hx("#5cff3c"),hx("#0b6b2e")); c.restore()
blk(c,"3:07 AM",1340,280,235,hx("#ffe21a"),hx("#e8260f"),r=-.03); blk(c,"WHO IS IT?",1370,950,192,hx("#ff7a1a"),hx("#ff3b1f"),r=-.02); f.write_to_png(OUT+"/thumb_B.png")
