"""flat artwork for the new places (all original, cairo)"""
import math, random
import cairo, art
from art import rgb, txt, rr, dot, cat, coin
TAU=2*math.pi
def poly(c,p,col):
    rgb(c,col); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
def sky(top,bot,clouds="#ffffff",stars=0,moon=None):
    def f(c,w,h):
        g=cairo.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*art.T.hexc(top)); g.add_color_stop_rgb(1,*art.T.hexc(bot)); c.set_source(g); c.paint(); random.seed(5)
        for k in range(stars): x,y,r=random.random()*w,random.random()*h*.7,random.uniform(1.5,4.5); dot(c,x,y,r,random.choice(["#ffffff","#ffe27a","#9ff3ff"]))
        if moon: dot(c,w*.74,h*.22,h*.085,moon); dot(c,w*.72,h*.20,h*.018,"#ffb84d"); dot(c,w*.755,h*.25,h*.013,"#ffb84d")
        if clouds:
            for k in range(7):
                x,y=w*(k+.5)/7+random.uniform(-60,60),h*random.uniform(.12,.5); z=random.uniform(.5,1.1)*h*.05
                for a,b,r in((-1.6,0,.9),(-.6,-.5,1.2),(.6,-.3,1.1),(1.6,.1,.8),(0,.2,1.1)): dot(c,x+a*z,y+b*z,r*z,clouds)
    return f
def skyline(c,w,h,base=.78,cols=("#ff5d7a","#ff8f3f","#7a3ff0","#1fb4c9","#f7306d"),lit="#ffe27a",seed=3):
    random.seed(seed); x=-20
    while x<w:
        bw,bh=random.uniform(.05,.11)*w,random.uniform(.12,.42)*h; rgb(c,random.choice(cols)); c.rectangle(x,h*base-bh,bw,bh+h); c.fill()
        n=max(2,int(bw/34))
        for i in range(n):
            for j in range(int(bh/40)):
                if random.random()<.6: rgb(c,lit,.85); c.rectangle(x+8+i*bw/n,h*base-bh+14+j*40,bw/n*.45,20); c.fill()
        x+=bw+random.uniform(-6,14)
def houses(night=False):
    def f(c,w,h):
        P=[("#ff6b57","#ffd23f","#2c1a5e"),("#1fc2b0","#ff3f81","#fff3d6"),("#ffb11a","#5a2bd8","#fff3d6"),("#5f3be0","#a8f02e","#ffd0e4"),("#ff4f93","#1a4fd6","#fff3d6"),("#8fdc2b","#ff6a1f","#2c1a5e")]
        n=6; s=w/n; random.seed(2); sky("#4a1f94" if night else "#8fdcff","#6b2ba6" if night else "#c9ecff",None,14 if night else 0)(c,w,h); random.seed(2)
        for i,(a,b,d) in enumerate(P):
            x=i*s; top=h*(.03+.09*(i%3)); dk=tuple(v*(.33 if night else 1) for v in art.T.hexc(a)); dk=(dk[0],dk[1],min(1,dk[2]+(.16 if night else 0)))
            rgb(c,dk); c.rectangle(x,top,s+1,h); c.fill()
            rgb(c,b if not night else "#3a2a86")
            if i%3==0: c.rectangle(x,top,s,h*.05); c.fill()
            elif i%3==1:
                for k in range(8): c.arc(x+(k+.5)*s/8,top+h*.012,s/16,0,math.pi); c.fill()
            else: poly(c,[(x,top),(x+s/2,top-h*.09),(x+s,top)],b if not night else "#3a2a86")
            for r in range(3):
                for k in range(3):
                    wx,wy,ww,wh=x+s*(.11+.29*k),top+h*(.10+.20*r),s*.19,h*.125
                    if wy+wh>h*.70: continue
                    rgb(c,d if not night else "#1c1550"); rr(c,wx-7,wy-7,ww+14,wh+14,9); c.fill()
                    on=night and random.random()<.75; col=random.choice(["#ffe14d","#ffb52e","#8cf5ff","#ff9ed2"]) if on else ("#120d3a" if night else random.choice(["#4fc3ea","#6fd3f0","#38b0e0"]))
                    rgb(c,col); c.rectangle(wx,wy,ww,wh); c.fill()
                    if not night: rgb(c,"#ffffff",.6); c.move_to(wx+ww*.2,wy+wh); c.line_to(wx+ww*.6,wy); c.line_to(wx+ww*.8,wy); c.line_to(wx+ww*.4,wy+wh); c.fill()
                    if on and random.random()<.55: dot(c,wx+ww/2,wy+wh*.62,ww*.24,"#2c1a5e"); rgb(c,"#2c1a5e"); rr(c,wx+ww*.2,wy+wh*.8,ww*.6,wh*.2,6); c.fill()
                    rgb(c,d if not night else "#1c1550"); c.rectangle(wx+ww/2-3,wy,6,wh); c.fill()
                    if r==1 and not night: rgb(c,b); c.rectangle(wx-10,wy+wh+4,ww+20,14); c.fill(); [dot(c,wx+q*ww/4,wy+wh+2,11,random.choice(["#ff3f81","#ffd23f","#ffffff"])) for q in range(5)]
            dx=x+s*(.36 if i%2 else .12); rgb(c,b if not night else "#2a1f6e"); rr(c,dx,h*.74,s*.28,h*.3,16); c.fill(); rgb(c,d if not night else "#ffb52e"); rr(c,dx+s*.05,h*.77,s*.18,h*.08,10); c.fill(); dot(c,dx+s*.24,h*.89,7,"#ffd23f")
    return f
def pavers(c,w,h):
    random.seed(3); n=16; s=w/n; rgb(c,"#c98aa6"); c.paint()
    for j in range(int(h/s)+1):
        for i in range(-1,n): d=random.uniform(-.03,.03); rgb(c,tuple(v+d for v in art.T.hexc("#f3b7c6" if random.random()<.8 else "#ffd3a8"))); rr(c,i*s+(s/2 if j%2 else 0)+2,j*s+2,s-4,s-4,5); c.fill()
def grass(c,w,h):
    rgb(c,"#7ed321"); c.paint(); random.seed(8)
    for k in range(900): x,y=random.random()*w,random.random()*h; rgb(c,random.choice(["#6abf17","#93e436","#5aad12"])); c.set_line_width(4); c.move_to(x,y); c.line_to(x+random.uniform(-8,8),y-random.uniform(10,24)); c.stroke()
    for k in range(110): x,y=random.random()*w,random.random()*h; q=random.choice(["#ff4f93","#ffffff","#ffcf1a","#ff7a1f"]); [dot(c,x+7*math.cos(a),y+7*math.sin(a),5,q) for a in(0,1.57,3.14,4.71)]; dot(c,x,y,4,"#7a2bd8")
def paper_bed(c,w,h):                                                         # fish wearing hats
    rgb(c,"#4a2fb8"); c.paint(); random.seed(1)
    for j in range(7):
        for i in range(10):
            x,y=(i+(.5 if j%2 else 0))*w/9.5,(j+.5)*h/7; q=random.choice(["#ff6a4d","#21c7c1","#ffc61a","#ff5fa8"]); c.save(); c.translate(x,y); c.scale(-1 if (i+j)%3==0 else 1,1); c.rotate(-.1)
            c.save(); c.scale(1.5,1); dot(c,0,0,21,q); c.restore(); poly(c,[(-24,0),(-50,-20),(-50,20)],q); dot(c,15,-5,6,"#ffffff"); dot(c,17,-5,3,"#1c1040"); poly(c,[(-6,-20),(20,-20),(7,-46)],"#fff0d8"); dot(c,7,-47,5,"#ff3f81"); c.restore()
def planks(a,b,seed=2,n=11):
    def f(c,w,h):
        random.seed(seed)
        for i in range(n):
            y=0
            while y<h:
                l=random.uniform(.18,.4)*h; d=random.uniform(-.035,.035); rgb(c,tuple(min(1,max(0,v+d)) for v in art.T.hexc(a if random.random()<.75 else b))); c.rectangle(i*w/n+2,y+2,w/n-4,l-4); c.fill(); y+=l
    return f
def checker(a,b,n=12):
    def f(c,w,h):
        s=w/n
        for i in range(n):
            for j in range(int(h/s)+1): rgb(c,a if (i+j)%2 else b); c.rectangle(i*s,j*s,s+1,s+1); c.fill()
    return f
def btiles(c,w,h):
    random.seed(7); n=16; s=w/n; rgb(c,"#fff0dc"); c.paint()
    for j in range(int(h/s)+1):
        for i in range(n):
            x,y=i*s,j*s; q=random.random(); rgb(c,"#ff7b2e" if j%4==3 else "#19b5c4" if q<.85 else "#ffcf2e"); rr(c,x+3,y+3,s-6,s-6,7); c.fill()
            if q>=.85 and j%4!=3: dot(c,x+s/2,y+s/2,s*.27,"#ff4f7b"); dot(c,x+s/2,y+s/2,s*.12,"#fff0dc")
def paper_mom(c,w,h):
    rgb(c,"#ff8a5c"); c.paint(); random.seed(4)
    for j in range(8):
        for i in range(11):
            x,y=(i+(.5 if j%2 else 0))*w/10.5,(j+.5)*h/8; rgb(c,"#0f8a78"); c.set_line_width(5); c.move_to(x,y+34); c.curve_to(x+8,y+15,x-8,y+8,x,y); c.stroke(); dot(c,x-10,y+22,7,"#0f8a78"); [dot(c,x+13*math.cos(a*TAU/6),y-4+13*math.sin(a*TAU/6),10,"#ffe0c2" if (i+j)%2 else "#ffd23f") for a in range(6)]; dot(c,x,y-4,8,"#c22c5a")
def bird(c,x,y,s,blur=False):
    """one of mom's birds"""
    for k in range(4 if blur else 1):
        a=.35 if blur else 1.; o=k*s*.09
        c.save(); c.translate(x+o,y); rgb(c,"#ff6a4d",a); c.save(); c.scale(1.2,1); c.arc(0,0,s*.5,0,TAU); c.restore(); c.fill(); rgb(c,"#ffd9b0",a); c.arc(s*.12,s*.14,s*.30,0,TAU); c.fill(); rgb(c,"#ff6a4d",a); c.arc(s*.42,-s*.42,s*.31,0,TAU); c.fill()
        rgb(c,"#ffb21f",a); c.move_to(s*.70,-s*.48); c.line_to(s*1.0,-s*.38); c.line_to(s*.70,-s*.30); c.fill(); rgb(c,"#241338",a); c.arc(s*.50,-s*.48,s*.06,0,TAU); c.fill(); rgb(c,"#4a2618",a); c.set_line_width(s*.07); c.move_to(s*.36,-s*.70); c.curve_to(s*.36,-s*.9,s*.5,-s*.95,s*.58,-s*.9); c.stroke(); rgb(c,"#d9432e",a); c.move_to(-s*.1,-s*.1); c.curve_to(-s*.6,0,-s*.8,s*.25,-s*1.0,s*.05); c.line_to(-s*.3,s*.35); c.fill(); c.restore()
def photo(kind):
    def f(c,w,h):
        rgb(c,"#fff8ea"); c.paint(); c.rectangle(w*.08,h*.07,w*.84,h*.70); rgb(c,{"bird":"#8fe0f0","bird2":"#c7f08a","baby":"#ffd9e6","hero":"#7a3ff0"}[kind]); c.fill()
        if kind.startswith("bird"): bird(c,w*.45,h*.46,w*.30,kind=="bird2"); txt(c,"BIRD!!" if kind=="bird" else "also bird",w/2,h*.92,h*.11,"Gochi Hand",col="#c22c5a",anchor="c")
        else:
            x,y,r=w/2,h*.47,w*.24; dot(c,x,y,r,"#f3b08a"); rgb(c,"#4a2618"); c.set_line_width(r*.24); c.set_line_cap(1); c.move_to(x,y-r*.95); c.curve_to(x-r*.1,y-r*1.5,x+r*.5,y-r*1.6,x+r*.5,y-r*1.25); c.stroke()
            for s in(-1,1): dot(c,x+s*r*.38,y-r*.08,r*.30,"#ffffff"); dot(c,x+s*r*.38,y-r*.04,r*.16,"#1fa08f"); dot(c,x+s*r*.38,y-r*.04,r*.08,"#241338"); dot(c,x+s*r*.66,y+r*.36,r*.16,"#ff7b7b",.6)
            if kind=="baby": dot(c,x,y+r*.52,r*.17,"#1fc2b0"); dot(c,x,y+r*.52,r*.08,"#ffd23f"); txt(c,"3:07 AM",w/2,h*.92,h*.12,"Gochi Hand",col="#c22c5a",anchor="c")
            else: rgb(c,"#241338"); c.set_line_width(r*.08); c.arc(x,y+r*.3,r*.3,.3,2.5); c.stroke(); poly(c,[(x-r*.6,y-r*1.0),(x+r*.6,y-r*1.0),(x+r*.75,y-r*1.6),(x+r*.3,y-r*1.25),(x,y-r*1.75),(x-r*.3,y-r*1.25),(x-r*.75,y-r*1.6)],"#ffcf1a"); txt(c,"ME",w/2,h*.92,h*.13,"Shrikhand",col="#c22c5a",anchor="c")
    return f
def sign(l1,l2=None,bg="#ff2f6e",fg="#fff6d6",font="Lilita One",edge="#ffd23f"):
    def f(c,w,h):
        rgb(c,edge); c.paint(); rgb(c,bg); rr(c,w*.03,h*.05,w*.94,h*.90,h*.08); c.fill()
        txt(c,l1,w/2,h*(.64 if not l2 else .50),h*(.42 if not l2 else .34),font,col=fg,anchor="c",fit=w*.84)
        if l2: txt(c,l2,w/2,h*.80,h*.22,"Fredoka",True,col=fg,anchor="c",fit=w*.84)
    return f
def clock(s,col="#ff3b5c",bg="#1a0f2e"):
    def f(c,w,h): rgb(c,bg); c.paint(); txt(c,s,w/2,h*.74,h*.80,"VT323",col=col,anchor="c",fit=w*.86)
    return f
def screen(k):
    def f(c,w,h):
        rgb(c,("#10b3a3","#ff7b2e","#3b1fa8")[k%3]); c.paint()
        if k%3==0:
            for i,v in enumerate((.3,.5,.35,.7,.45,.85)): rgb(c,"#ffe14d" if i%2 else "#ff3f81"); c.rectangle(w*(.1+.14*i),h*(.9-v*.7),w*.1,h*v*.7); c.fill()
        elif k%3==1: rgb(c,"#fff3d6"); [(c.rectangle(w*.1,h*(.15+.13*j),w*random.Random(j).uniform(.4,.8),h*.06),c.fill()) for j in range(6)]
        else: txt(c,"Cat videos",w/2,h*.55,h*.2,"Chango",col="#a8f02e",anchor="c"); txt(c,"(work)",w/2,h*.75,h*.13,"Gochi Hand",col="#fff3d6",anchor="c")
    return f
