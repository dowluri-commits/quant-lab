"""flat artwork for the new places (all original, cairo)"""
import math, random
import cairo, art
from art import rgb, txt, rr, dot, cat, coin
TAU=2*math.pi
def poly(c,p,col):
    rgb(c,col); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
def sky(top,bot,clouds="#ffffff",stars=0,moon=None,mx=.74):
    def f(c,w,h):
        g=cairo.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*art.T.hexc(top)); g.add_color_stop_rgb(1,*art.T.hexc(bot)); c.set_source(g); c.paint(); random.seed(5)
        for k in range(stars): x,y,r=random.random()*w,random.random()*h*.7,random.uniform(1.5,4.5); dot(c,x,y,r,random.choice(["#ffffff","#ffe27a","#618cef"]))
        if moon: dot(c,w*mx,h*.22,h*.085,moon); dot(c,w*(mx-.02),h*.20,h*.018,"#ffb84d"); dot(c,w*(mx+.015),h*.25,h*.013,"#ffb84d")
        if clouds:
            for k in range(7):
                x,y=w*(k+.5)/7+random.uniform(-60,60),h*random.uniform(.12,.5); z=random.uniform(.5,1.1)*h*.05
                for a,b,r in((-1.6,0,.9),(-.6,-.5,1.2),(.6,-.3,1.1),(1.6,.1,.8),(0,.2,1.1)): dot(c,x+a*z,y+b*z,r*z,clouds)
    return f
def skyline(c,w,h,base=.78,cols=("#ff5d7a","#ff8f3f","#1751d6","#225ce2","#f56d56"),lit="#ffe27a",seed=3):
    random.seed(seed); x=-20
    while x<w:
        bw,bh=random.uniform(.05,.11)*w,random.uniform(.12,.42)*h; rgb(c,random.choice(cols)); c.rectangle(x,h*base-bh,bw,bh+h); c.fill()
        n=max(2,int(bw/34))
        for i in range(n):
            for j in range(int(bh/40)):
                if random.random()<.6: rgb(c,lit,.85); c.rectangle(x+8+i*bw/n,h*base-bh+14+j*40,bw/n*.45,20); c.fill()
        x+=bw+random.uniform(-6,14)
def brick(c,x,y,w,h,col,seed):
    rd=random.Random(seed); bh,bw=11,27; rgb(c,tuple(v*.70 for v in col)); c.rectangle(x,y,w,h); c.fill(); c.save(); c.rectangle(x,y,w,h); c.clip()
    for j in range(int(h/bh)+1):
        for i in range(-1,int(w/bw)+1):
            k=rd.uniform(.86,1.07)*(.80 if rd.random()<.07 else 1); X,Y=x+i*bw+(bw/2 if j%2 else 0),y+j*bh; rgb(c,tuple(min(1,v*k) for v in col)); c.rectangle(X+1,Y+1,bw-2,bh-2); c.fill(); rgb(c,"#ffffff",.13); c.rectangle(X+1,Y+1,bw-2,1.6); c.fill(); rgb(c,"#2b1710",.16); c.rectangle(X+1,Y+bh-3,bw-2,2); c.fill()
    c.restore()
def plaster(c,x,y,w,h,seed):
    rd=random.Random(seed+40); c.save(); c.rectangle(x,y,w,h); c.clip()
    for k in range(260): X,Y=x+rd.random()*w,y+rd.random()*h; rgb(c,rd.choice(["#ffffff","#2b1710"]),.045); c.save(); c.translate(X,Y); c.rotate(rd.uniform(-.3,.3)); c.scale(rd.uniform(14,46),rd.uniform(3,8)); c.arc(0,0,1,0,TAU); c.fill(); c.restore()
    for k in range(3):
        X,Y=x+rd.uniform(.1,.9)*w,y+rd.uniform(.2,.9)*h; rgb(c,"#2b1710",.30); c.set_line_width(1.2); c.move_to(X,Y)
        for q in range(5): X+=rd.uniform(-9,9); Y+=rd.uniform(5,12); c.line_to(X,Y)
        c.stroke()
    c.restore()
def stone(c,x,y,w,h,col):
    n=5; rd=random.Random(int(x)); 
    for j in range(5):
        for i in range(-1,n+1): k=rd.uniform(.62,.76); bw,bh=w/n,h/5; X,Y=max(x,x+i*bw+(bw/2 if j%2 else 0)),y+j*bh; e=min(x+w,x+(i+1)*bw+(bw/2 if j%2 else 0)); rgb(c,tuple(v*k+.05 for v in col)); (e-X>4) and (rr(c,X+1,Y+1,e-X-2,bh-2,3),c.fill())
def edge(c,x,y,w,h):
    for X,s in((x,1),(x+w,-1)): g=cairo.LinearGradient(X,0,X+s*w*.10,0); g.add_color_stop_rgba(0,.10,.03,.22,.42); g.add_color_stop_rgba(1,.10,.03,.22,0); c.set_source(g); c.rectangle(x,y,w,h); c.fill()
    g=cairo.LinearGradient(0,y,0,y+h*.10); g.add_color_stop_rgba(0,.10,.03,.22,.40); g.add_color_stop_rgba(1,.10,.03,.22,0); c.set_source(g); c.rectangle(x,y,w,h*.10); c.fill()
def pane(c,x,y,w,h,night,on):
    g=cairo.LinearGradient(0,y,0,y+h*.5); g.add_color_stop_rgba(0,.06,.03,.22,.55); g.add_color_stop_rgba(1,.06,.03,.22,0); c.set_source(g); c.rectangle(x,y,w,h); c.fill(); q=random.Random(int(x*7+y)); k=q.choice(["#f7715a","#ffe27a","#fff0dc","#658deb"])
    for s in(0,1):
        rgb(c,k,.92 if not night else .30); X=x if s==0 else x+w; d=1 if s==0 else -1; c.move_to(X,y); c.line_to(X+d*w*.34,y); c.curve_to(X+d*w*.30,y+h*.4,X+d*w*.12,y+h*.6,X+d*w*.10,y+h); c.line_to(X,y+h); c.fill()
        rgb(c,"#2b1710",.16); c.set_line_width(1.6); [(c.move_to(X+d*w*(.07+.08*j),y),c.line_to(X+d*w*(.03+.03*j),y+h),c.stroke()) for j in range(3)]
def door(c,x,y,w,h):
    rgb(c,"#2b1710",.22); c.set_line_width(2.5)
    for a,b in((.12,.42),(.55,.42)): rr(c,x+w*a,y+h*b,w*.33,h*.42,5); c.stroke()
    rgb(c,"#ffffff",.25); c.set_line_width(2); rr(c,x+3,y+3,w-6,h,13); c.stroke()
def soft(w0,h0,fn,haze=.2):
    """draws large, then shrinks: a soft out-of-focus backdrop with a little air in front"""
    def f(c,w,h):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w0,h0); k=cairo.Context(s); fn(k,w0,h0); c.save(); c.scale(w/w0,h/h0); c.set_source_surface(s,0,0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore(); g=cairo.LinearGradient(0,h*.2,0,h*.86); g.add_color_stop_rgba(0,.80,.91,1,0); g.add_color_stop_rgba(1,.88,.94,1,haze*2); c.set_source(g); c.paint()
    return f
def city(cols,seed=9):
    # hazy layered downtown with real windows, ledges, water tanks and billboards
    def f(c,w,h):
        rd=random.Random(seed)
        for L,(lo,hi,bw0,bw1,mixv,base) in enumerate(((.34,.60,.030,.055,.55,.84),(.20,.44,.034,.062,.28,.85),(.09,.26,.040,.070,.06,.86))):
            x=-w*.02
            while x<w:
                bw,bh=rd.uniform(bw0,bw1)*w,rd.uniform(lo,hi)*h; y=h*base-bh; q=[v*(1-mixv)+z*mixv for v,z in zip(art.T.hexc(rd.choice(cols)),(.72,.88,1.))]; g=cairo.LinearGradient(x,0,x+bw,0); g.add_color_stop_rgb(0,*[min(1,v*1.10) for v in q]); g.add_color_stop_rgb(.68,*q); g.add_color_stop_rgb(1,*[v*.74 for v in q]); c.set_source(g); c.rectangle(x,y,bw,h-y); c.fill()
                k=rd.randrange(4); lt=[min(1,v*1.22) for v in q]; dk=[v*.52 for v in q]
                rgb(c,lt); c.rectangle(x-3,y-5,bw+6,9); c.fill()
                if k==0: rgb(c,dk); c.rectangle(x+bw*.58,y-h*.030,bw*.20,h*.026); c.fill(); poly(c,[(x+bw*.55,y-h*.030),(x+bw*.68,y-h*.046),(x+bw*.81,y-h*.030)],dk); [c.rectangle(x+bw*(.60+.13*j),y-h*.006,3,h*.006) or c.fill() for j in range(2)]
                elif k==1: rgb(c,q); c.rectangle(x+bw*.2,y-h*.035,bw*.6,h*.035); c.fill(); rgb(c,dk); c.rectangle(x+bw*.49,y-h*.095,3,h*.06); c.fill(); dot(c,x+bw*.50,y-h*.096,5,"#ff4f4f")
                elif k==2 and L==2: rgb(c,"#2b1710"); c.rectangle(x+bw*.1,y-h*.075,bw*.8,h*.055); c.fill(); rgb(c,rd.choice(["#ffa052","#ffd23f","#1c55dc"])); c.rectangle(x+bw*.12,y-h*.072,bw*.76,h*.049); c.fill(); dot(c,x+bw*.30,y-h*.048,h*.016,"#fff6e4"); rgb(c,"#fff6e4"); [c.rectangle(x+bw*.48,y-h*(.062-.013*j),bw*(.32-.06*j),h*.006) or c.fill() for j in range(3)]
                n=max(3,int(bw/21)); a=bw*.88/n; m_=int((h*base-y-12)/25); st=rd.randrange(3)
                for i in range(n):
                    for j in range(m_):
                        X,Y=x+bw*.06+i*a,y+16+j*25; r=rd.random(); rgb(c,"#fff3b8" if r<.16 else [v*(.50+.12*rd.random()) for v in q] if r<.8 else (.62,.88,1.)); c.rectangle(X,Y,a*(.62 if st else .84),15 if st!=1 else 18); c.fill()
                        if L: rgb(c,lt,.8); c.rectangle(X-1,Y+16,a*(.62 if st else .84)+2,2); c.fill()
                x+=bw+rd.uniform(-4,10)
            g=cairo.LinearGradient(0,h*.35,0,h*.86); g.add_color_stop_rgba(0,1,.95,.90,0); g.add_color_stop_rgba(1,1,.93,.86,.32-.08*L); c.set_source(g); c.rectangle(0,h*.3,w,h*.7); c.fill()
    return f
def houses(night=False):
    def f(c,w,h):
        c.scale(2,2); w,h=w/2,h/2
        P=[("#c4553f","#efc15a","#266624"),("#42b83e","#c8463f","#fbf0d8"),("#e0a745","#1e4cb7","#fbf0d8"),("#245bda","#d9a13a","#fbf0d8"),("#d9705f","#31892e","#fbf0d8"),("#7fa05a","#d9682f","#f7ecd2")]
        n=6; s=w/n; random.seed(2); sky("#0e3285" if night else "#618cef","#103996" if night else "#c9ecff",None,14 if night else 0)(c,w,h); random.seed(2)
        for i,(a,b,d) in enumerate(P):
            x=i*s; top=h*(.03+.09*(i%3)); dk=tuple(v*(.33 if night else 1) for v in art.T.hexc(a)); dk=(dk[0],dk[1],min(1,dk[2]+(.16 if night else 0)))
            rgb(c,dk); c.rectangle(x,top,s+1,h); c.fill()
            brick(c,x,top,s+1,h*.72-top,dk,i) if i%2==0 else plaster(c,x,top,s+1,h*.72-top,i); stone(c,x,h*.70,s+1,h*.30,dk); edge(c,x,top,s+1,h)
            rgb(c,b if not night else "#0e2f7c")
            if i%3==0: c.rectangle(x,top,s,h*.05); c.fill()
            elif i%3==1:
                for k in range(8): c.arc(x+(k+.5)*s/8,top+h*.012,s/16,0,math.pi); c.fill()
            else: poly(c,[(x,top),(x+s/2,top-h*.09),(x+s,top)],b if not night else "#0e2f7c")
            for r in range(3):
                for k in range(3):
                    wx,wy,ww,wh=x+s*(.11+.29*k),top+h*(.10+.20*r),s*.19,h*.125
                    if wy+wh>h*.70: continue
                    rgb(c,d if not night else "#236920"); rr(c,wx-7,wy-7,ww+14,wh+14,9); c.fill()
                    on=night and random.random()<.75; col=random.choice(["#ffe14d","#ffb52e","#7ada76","#f7715a"]) if on else ("#2b1710" if night else random.choice(["#658dec","#648dec","#527fe8"]))
                    rgb(c,col); c.rectangle(wx,wy,ww,wh); c.fill()
                    if not night: rgb(c,"#ffffff",.6); c.move_to(wx+ww*.2,wy+wh); c.line_to(wx+ww*.6,wy); c.line_to(wx+ww*.8,wy); c.line_to(wx+ww*.4,wy+wh); c.fill()
                    if on and random.random()<.55: dot(c,wx+ww/2,wy+wh*.62,ww*.24,"#236921"); rgb(c,"#236921"); rr(c,wx+ww*.2,wy+wh*.8,ww*.6,wh*.2,6); c.fill()
                    pane(c,wx,wy,ww,wh,night,on)
                    rgb(c,d if not night else "#236920"); c.rectangle(wx+ww/2-3,wy,6,wh); c.fill()
                    if r==1 and not night: rgb(c,b); c.rectangle(wx-10,wy+wh+4,ww+20,14); c.fill(); [dot(c,wx+q*ww/4,wy+wh+2,11,random.choice(["#f7715a","#ffd23f","#ffffff"])) for q in range(5)]
            dx=x+s*(.36 if i%2 else .12); rgb(c,b if not night else "#236a21"); rr(c,dx,h*.74,s*.28,h*.3,16); c.fill(); rgb(c,d if not night else "#ffb52e"); rr(c,dx+s*.05,h*.77,s*.18,h*.08,10); c.fill(); dot(c,dx+s*.24,h*.89,7,"#ffd23f"); door(c,dx,h*.74,s*.28,h*.26)
    return f
def pavers(c,w,h):
    random.seed(3); n=16; s=w/n; rgb(c,"#a89a86"); c.paint()
    for j in range(int(h/s)+1):
        for i in range(-1,n): d=random.uniform(-.03,.03); rgb(c,tuple(v+d for v in art.T.hexc("#d6c7ae" if random.random()<.8 else "#c9b394"))); rr(c,i*s+(s/2 if j%2 else 0)+2,j*s+2,s-4,s-4,5); c.fill()
def grass(c,w,h):
    rgb(c,"#58a52a"); c.paint(); random.seed(8)
    for k in range(420): x,y,q=random.random()*w,random.random()*h,random.uniform(30,110); g=cairo.RadialGradient(x,y,0,x,y,q); u=random.choice([(.30,.62,.13),(.50,.78,.22),(.22,.50,.16),(.62,.80,.30)]); g.add_color_stop_rgba(0,*u,.35); g.add_color_stop_rgba(1,*u,0); c.set_source(g); c.paint() if 0 else (c.arc(x,y,q,0,TAU),c.fill())
    for k in range(900): x,y=random.random()*w,random.random()*h; rgb(c,random.choice(["#4f9c20","#7cc443","#418a1a"])); c.set_line_width(4); c.move_to(x,y); c.line_to(x+random.uniform(-8,8),y-random.uniform(10,24)); c.stroke()
    for k in range(110): x,y=random.random()*w,random.random()*h; q=random.choice(["#f7715a","#ffffff","#ffcf1a","#ff7a1f"]); [dot(c,x+7*math.cos(a),y+7*math.sin(a),5,q) for a in(0,1.57,3.14,4.71)]; dot(c,x,y,4,"#1549c3")
def paper_bed(c,w,h):                                                         # fish wearing hats
    rgb(c,"#ff7d33"); c.paint(); random.seed(1)
    for j in range(7):
        for i in range(10):
            x,y=(i+(.5 if j%2 else 0))*w/9.5,(j+.5)*h/7; q=random.choice(["#fff3dc","#2353c4","#ffd21f","#b3191f"]); c.save(); c.translate(x,y); c.scale(-1 if (i+j)%3==0 else 1,1); c.rotate(-.1)
            c.save(); c.scale(1.5,1); dot(c,0,0,21,q); c.restore(); poly(c,[(-24,0),(-50,-20),(-50,20)],q); dot(c,15,-5,6,"#ffffff"); dot(c,17,-5,3,"#113079"); poly(c,[(-6,-20),(20,-20),(7,-46)],"#fff0d8"); dot(c,7,-47,5,"#ffa052"); c.restore()
def planks(a,b,seed=2,n=11):
    def f(c,w,h):
        random.seed(seed); rgb(c,tuple(v*.45 for v in art.T.hexc(a))); c.paint()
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
    random.seed(7); n=22; s=w/n; rgb(c,"#dcecff"); c.paint()
    for j in range(int(h/s)+1):
        for i in range(n):
            x,y=i*s,j*s; q=random.random(); rgb(c,"#f0401c" if j%6==4 else "#6db8ff" if q<.93 else "#ffffff"); rr(c,x+3,y+3,s-6,s-6,7); c.fill()
            if q>=.93 and j%6!=4: dot(c,x+s/2,y+s/2,s*.26,"#e0835a"); dot(c,x+s/2,y+s/2,s*.12,"#ffd21f")
def paper_mom(c,w,h):
    rgb(c,"#4cc22e"); c.paint(); random.seed(4)
    for j in range(8):
        for i in range(11):
            x,y=(i+(.5 if j%2 else 0))*w/10.5,(j+.5)*h/8; rgb(c,"#1d7a1c"); c.set_line_width(5); c.move_to(x,y+34); c.curve_to(x+8,y+15,x-8,y+8,x,y); c.stroke(); dot(c,x-10,y+22,7,"#1d7a1c"); [dot(c,x+13*math.cos(a*TAU/6),y-4+13*math.sin(a*TAU/6),10,"#ff4326" if (i+j)%2 else "#ffe92e") for a in range(6)]; dot(c,x,y-4,8,"#ffffff" if (i+j)%2 else "#ff5a36")
def bird(c,x,y,s,blur=False):
    """one of mom's birds"""
    for k in range(4 if blur else 1):
        a=.35 if blur else 1.; o=k*s*.09
        c.save(); c.translate(x+o,y); rgb(c,"#ff6a4d",a); c.save(); c.scale(1.2,1); c.arc(0,0,s*.5,0,TAU); c.restore(); c.fill(); rgb(c,"#ffd9b0",a); c.arc(s*.12,s*.14,s*.30,0,TAU); c.fill(); rgb(c,"#ff6a4d",a); c.arc(s*.42,-s*.42,s*.31,0,TAU); c.fill()
        rgb(c,"#ffb21f",a); c.move_to(s*.70,-s*.48); c.line_to(s*1.0,-s*.38); c.line_to(s*.70,-s*.30); c.fill(); rgb(c,"#2b1710",a); c.arc(s*.50,-s*.48,s*.06,0,TAU); c.fill(); rgb(c,"#4a2618",a); c.set_line_width(s*.07); c.move_to(s*.36,-s*.70); c.curve_to(s*.36,-s*.9,s*.5,-s*.95,s*.58,-s*.9); c.stroke(); rgb(c,"#d9432e",a); c.move_to(-s*.1,-s*.1); c.curve_to(-s*.6,0,-s*.8,s*.25,-s*1.0,s*.05); c.line_to(-s*.3,s*.35); c.fill(); c.restore()
def photo(kind):
    def f(c,w,h):
        rgb(c,"#fff8ea"); c.paint(); c.rectangle(w*.08,h*.07,w*.84,h*.70); rgb(c,{"bird":"#a0d879","bird2":"#c7f08a","baby":"#ffd9e6","hero":"#1751d6"}[kind]); c.fill()
        if kind.startswith("bird"): bird(c,w*.45,h*.46,w*.30,kind=="bird2"); txt(c,"BIRD!!" if kind=="bird" else "also bird",w/2,h*.92,h*.11,"Gochi Hand",col="#ea3f21",anchor="c")
        else:
            x,y,r=w/2,h*.47,w*.24; dot(c,x,y,r,"#f3b08a"); rgb(c,"#4a2618"); c.set_line_width(r*.24); c.set_line_cap(1); c.move_to(x,y-r*.95); c.curve_to(x-r*.1,y-r*1.5,x+r*.5,y-r*1.6,x+r*.5,y-r*1.25); c.stroke()
            for s in(-1,1): dot(c,x+s*r*.38,y-r*.08,r*.30,"#ffffff"); dot(c,x+s*r*.38,y-r*.04,r*.16,"#61a432"); dot(c,x+s*r*.38,y-r*.04,r*.08,"#2b1710"); dot(c,x+s*r*.66,y+r*.36,r*.16,"#ff7b7b",.6)
            if kind=="baby": dot(c,x,y+r*.52,r*.17,"#73c23a"); dot(c,x,y+r*.52,r*.08,"#ffd23f"); txt(c,"3:07 AM",w/2,h*.92,h*.12,"Gochi Hand",col="#ea3f21",anchor="c")
            else: rgb(c,"#2b1710"); c.set_line_width(r*.08); c.arc(x,y+r*.3,r*.3,.3,2.5); c.stroke(); poly(c,[(x-r*.6,y-r*1.0),(x+r*.6,y-r*1.0),(x+r*.75,y-r*1.6),(x+r*.3,y-r*1.25),(x,y-r*1.75),(x-r*.3,y-r*1.25),(x-r*.75,y-r*1.6)],"#ffcf1a"); txt(c,"ME",w/2,h*.92,h*.13,"Shrikhand",col="#ea3f21",anchor="c")
    return f
def sign(l1,l2=None,bg="#f7715a",fg="#fff6d6",font="Lilita One",edge="#ffd23f"):
    def f(c,w,h):
        rgb(c,edge); c.paint(); rgb(c,bg); rr(c,w*.03,h*.05,w*.94,h*.90,h*.08); c.fill()
        txt(c,l1,w/2,h*(.64 if not l2 else .50),h*(.42 if not l2 else .34),font,col=fg,anchor="c",fit=w*.84)
        if l2: txt(c,l2,w/2,h*.80,h*.22,"Fredoka",True,col=fg,anchor="c",fit=w*.84)
    return f
DG={"1":[("l",(.24,.26),(.54,.09),(.54,.92))],"2":[("c",(.20,.30),(.24,-.02),(.84,.0),(.76,.36)),("l",(.76,.36),(.20,.90),(.82,.90))],"4":[("l",(.64,.92),(.64,.09),(.14,.66),(.86,.66))],"9":[("e",.5,.33,.33,.255),("c",(.28,.92),(.64,.86),(.83,.58),(.83,.33))],"0":[("e",.5,.5,.36,.42)],"3":[("a",.46,.29,.29,.215,-150,92),("a",.46,.70,.33,.235,-92,155)],"5":[("l",(.80,.09),(.26,.09),(.22,.45)),("a",.45,.66,.34,.27,-128,150)],"6":[("e",.5,.67,.33,.255),("c",(.72,.08),(.36,.14),(.17,.42),(.17,.67))],"7":[("l",(.14,.09),(.84,.09),(.40,.93))],"8":[("e",.5,.28,.27,.20),("e",.5,.70,.34,.235)]}
def digit(c,k,x,y,w,h,cols):
    """my own numerals: one fat rounded stroke with a thin bright line running inside it"""
    c.save(); c.set_line_cap(1); c.set_line_join(1)
    for q,lw in cols:
        rgb(c,q); c.set_line_width(lw*h)
        for p in DG[k]:
            c.new_path()
            if p[0]=="l": [c.line_to(x+a*w,y+b*h) for a,b in p[1:]]
            elif p[0]=="c": (a,b),(a1,b1),(a2,b2),(a3,b3)=p[1:]; c.move_to(x+a*w,y+b*h); c.curve_to(x+a1*w,y+b1*h,x+a2*w,y+b2*h,x+a3*w,y+b3*h)
            else:
                a0,a1=(0,360) if p[0]=="e" else p[5:]
                for t in range(41): t=math.radians(a0+(a1-a0)*t/40); c.line_to(x+(p[1]+p[3]*math.cos(t))*w,y+(p[2]+p[4]*math.sin(t))*h)
                if p[0]=="e": c.close_path()
            c.stroke()
    c.restore()
def clock(s,flap="#f4f1d0",ink="#8c1230",body="#113078"):
    """split-flap clock with hand-made numerals"""
    def f(c,w,h):
        g=cairo.LinearGradient(0,0,0,h); a=art.T.hexc(body); g.add_color_stop_rgb(0,*[v*1.5 for v in a]); g.add_color_stop_rgb(1,*[v*.7 for v in a]); c.set_source(g); c.paint(); k=h*.10; fw=(w-5.6*k)/3.35; X=(w-(3.35*fw+2.7*k))/2
        for ch in s:
            if ch==":": [dot(c,X+fw*.17,h*(.36+.28*q),h*.055,"#ff6a4a") for q in(0,1)]; X+=fw*.35+k*.6; continue
            rgb(c,"#2b1710",.7); rr(c,X+4,k*1.0+6,fw,h-2*k,h*.09); c.fill(); g=cairo.LinearGradient(0,k,0,h-k); q=art.T.hexc(flap)
            for z,v in((0,.93),(.49,1.),(.5,.80),(.62,.95),(1,.99)): g.add_color_stop_rgb(z,*[min(1,t*v) for t in q])
            c.set_source(g); rr(c,X,k,fw,h-2*k,h*.09); c.fill(); digit(c,ch,X+fw*.13,h*.215,fw*.74,h*.57,((ink,.225),("#ff6a4a",.045))); rgb(c,"#2b1710",.85); c.rectangle(X,h*.5-1.5,fw,3.5); c.fill(); [ (rgb(c,"#113078"),rr(c,X+z*fw-5,h*.5-h*.05,10,h*.10,4),c.fill()) for z in(0,1)]; X+=fw+k*.7
    return f
def screen(k):
    def f(c,w,h):
        rgb(c,("#174bc3","#ff7b2e","#113997")[k%3]); c.paint()
        if k%3==0:
            for i,v in enumerate((.3,.5,.35,.7,.45,.85)): rgb(c,"#ffe14d" if i%2 else "#f7715a"); c.rectangle(w*(.1+.14*i),h*(.9-v*.7),w*.1,h*v*.7); c.fill()
        elif k%3==1: rgb(c,"#fff3d6"); [(c.rectangle(w*.1,h*(.15+.13*j),w*random.Random(j).uniform(.4,.8),h*.06),c.fill()) for j in range(6)]
        else: txt(c,"Cat videos",w/2,h*.55,h*.2,"Chango",col="#a8f02e",anchor="c"); txt(c,"(work)",w/2,h*.75,h*.13,"Gochi Hand",col="#fff3d6",anchor="c")
    return f

def worksheet(c,w,h):
    """what is on the hero's work screen"""
    rgb(c,"#1238a8"); c.paint(); rgb(c,"#ffd21c"); c.rectangle(0,0,w,h*.14); c.fill(); txt(c,"FINAL_final_v9",w*.04,h*.105,h*.085,"Chango",col="#1238a8")
    for j in range(7):
        for i in range(5): rgb(c,("#ffffff","#ff7a12","#7fe03a","#ffffff","#ffffff")[(i*2+j)%5]); rr(c,w*(.04+.19*i),h*(.20+.11*j),w*.165,h*.075,8); c.fill()
def lid(c,w,h):
    """laptop lid: cobalt with fat diagonal stripes and stickers"""
    rgb(c,"#e8321c"); c.paint()
    for i in range(-3,8): poly(c,[(i*w*.18,h),(i*w*.18+w*.07,h),(i*w*.18+w*.07+h*.6,0),(i*w*.18+h*.6,0)],"#c81e14")
    c.save(); c.translate(w*.28,h*.44); c.rotate(-.12); rgb(c,"#ffffff"); rr(c,-w*.21,-h*.27,w*.42,h*.54,30); c.fill(); rgb(c,"#ffd21c"); rr(c,-w*.195,-h*.245,w*.39,h*.49,24); c.fill()
    for i,t in enumerate(("DO NOT","PERCEIVE","ME")): txt(c,t,0,h*(-.10+.145*i),h*.135,"Chango",col="#1238a8",anchor="c",fit=w*.35)
    c.restore(); c.save(); c.translate(w*.70,h*.52); c.rotate(.10)                                     # goose sticker
    for g,col in((.040,"#ffffff"),(.014,"#1d1420"),(0,"#ffffff")):                 # one clean silhouette: border, ink, body
        rgb(c,col); c.set_line_cap(1); c.set_line_join(1); c.save(); c.translate(.05*h,.20*h); c.scale(1.35,1); c.arc(0,0,(.155+g)*h,0,TAU); c.restore(); c.fill(); poly(c,[(.16*h,(.13-g)*h),((.33+g)*h,(.03-g)*h),(.24*h,(.27+g)*h)],col)
        rgb(c,col); c.set_line_width((.115+2*g)*h); c.move_to(-.06*h,.17*h); c.curve_to(-.15*h,.02*h,.02*h,-.08*h,-.03*h,-.24*h); c.stroke(); dot(c,-.04*h,-.245*h,(.088+g)*h,col)
        if g: poly(c,[(-.09*h,(-.285-g)*h),((-.25-1.6*g)*h,-.215*h),(-.09*h,(-.18+g)*h)],col)
    poly(c,[(-.10*h,-.285*h),(-.25*h,-.215*h),(-.10*h,-.18*h)],"#ff8a12"); dot(c,-.05*h,-.262*h,.017*h,"#1d1420"); rgb(c,"#1d1420"); c.set_line_width(10); c.move_to(-.095*h,-.315*h); c.line_to(-.012*h,-.285*h); c.stroke(); c.set_line_width(6); c.move_to(.0,.17*h); c.curve_to(.08*h,.30*h,.22*h,.24*h,.23*h,.13*h); c.stroke()
    c.restore(); dot(c,w*.89,h*.18,h*.095,"#ffffff"); dot(c,w*.89,h*.18,h*.08,"#7fe03a"); [dot(c,w*.89+s*h*.028,h*.165,h*.011,"#1d1420") for s in(-1,1)]; rgb(c,"#1d1420"); c.set_line_width(6); c.arc(w*.89,h*.185,h*.040,.4,2.74); c.stroke()
    poly(c,[(w*.47,h*.70),(w*.53,h*.70),(w*.505,h*.80),(w*.55,h*.80),(w*.47,h*.97),(w*.49,h*.85),(w*.45,h*.85)],"#2f7bff")
