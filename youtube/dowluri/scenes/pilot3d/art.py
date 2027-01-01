"""flat artwork for the cafe: boards, street, posters, screens, terrazzo, bank card, phone (all original, drawn with cairo)"""
import math, random
import cairo
import toon3d as T
INK=T.INK
TAU=2*math.pi
def rgb(c,h,a=1.0):
    q=T.hexc(h) if isinstance(h,str) else h; c.set_source_rgba(*q,a)
def txt(c,s,x,y,size,font="Fredoka",bold=False,col="#ffffff",anchor="l",a=1.0,fit=None):
    c.select_font_face(font,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e=c.text_extents(s)
    if fit and e.width>fit: size*=fit/e.width; c.set_font_size(size); e=c.text_extents(s)
    x-= {"l":0,"c":e.width/2+e.x_bearing,"r":e.width}[anchor]; rgb(c,col,a); c.move_to(x,y); c.show_text(s); return e.width
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def dot(c,x,y,r,col,a=1.0):
    rgb(c,col,a); c.new_path(); c.arc(x,y,r,0,TAU); c.fill()
def img(name,w,h,fn,bg="#ffffff"):
    s,c=T.canvas(w,h,T.hexc(bg)); fn(c,w,h); return T.surf_to_image(name,s)

def cat(c,x,y,r,mood="flat"):
    """Biscuit, the hero's cat. on the lost-cat poster and on the phone wallpaper"""
    O,D,K="#ff8a1f","#d9580b","#3a1424"
    for s in (-1,1):
        rgb(c,O); c.move_to(x+s*r*.96,y-r*.10); c.line_to(x+s*r*.86,y-r*1.18); c.line_to(x+s*r*.20,y-r*.86); c.close_path(); c.fill()
        rgb(c,"#ff9fc2"); c.move_to(x+s*r*.80,y-r*.45); c.line_to(x+s*r*.76,y-r*.95); c.line_to(x+s*r*.42,y-r*.78); c.close_path(); c.fill()
    c.save(); c.translate(x,y); c.scale(1.08,.94); dot(c,0,0,r,O); c.restore()
    rgb(c,D); c.set_line_cap(1); c.set_line_width(r*.11)
    for k in (-1,0,1): c.move_to(x+k*r*.24,y-r*.88); c.line_to(x+k*r*.20,y-r*(.52 if k else .44)); c.stroke()
    for s in (-1,1):
        for k in (0,1): c.move_to(x+s*r*1.02,y+r*(.05+.22*k)); c.line_to(x+s*r*.72,y+r*(.10+.16*k)); c.stroke()
    dot(c,x-r*.20,y+r*.42,r*.30,"#fff1dc"); dot(c,x+r*.20,y+r*.42,r*.30,"#fff1dc")
    for s in (-1,1):
        dot(c,x+s*r*.42,y-r*.08,r*.25,"#eaff5a"); rgb(c,K); c.save(); c.translate(x+s*r*.42,y-r*.05); c.scale(.42,1); c.arc(0,0,r*.19,0,TAU); c.fill(); c.restore()
        rgb(c,O); c.rectangle(x+s*r*.42-r*.27,y-r*.36,r*.54,r*.20); c.fill(); rgb(c,K); c.set_line_width(r*.05); c.move_to(x+s*r*.42-r*.26,y-r*.16); c.line_to(x+s*r*.42+r*.26,y-r*.16); c.stroke()   # unimpressed
        c.set_line_width(r*.028)
        for k in (-1,0,1): c.move_to(x+s*r*.44,y+r*(.42+.05*k)); c.line_to(x+s*r*1.25,y+r*(.40+.17*k)); c.stroke()
    rgb(c,"#ff5d8f"); c.move_to(x-r*.10,y+r*.22); c.line_to(x+r*.10,y+r*.22); c.line_to(x,y+r*.34); c.close_path(); c.fill()
    rgb(c,K); c.set_line_width(r*.045); c.move_to(x,y+r*.34); c.line_to(x,y+r*.46); c.stroke(); c.arc(x,y+r*.62,r*.17,math.pi*1.15,math.pi*1.85); c.stroke()

def floor(c,w,h):
    n=14; random.seed(4); s=w/n
    for i in range(n):
        for j in range(n):
            b=T.hexc("#f7c9d4") if (i+j)%2 else T.hexc("#2750bd"); d=random.uniform(-.022,.022); rgb(c,tuple(x+d for x in b)); c.rectangle(i*s,j*s,s+1,s+1); c.fill()
            for k in range(7): dot(c,(i+random.random())*s,(j+random.random())*s,random.uniform(1.5,3.4),"#ffffff" if (i+j)%2==0 else "#e2688c",.35)
    rgb(c,"#1a2f78",.6); c.set_line_width(3)
    for i in range(n+1):
        c.move_to(i*s,0); c.line_to(i*s,h); c.move_to(0,i*s); c.line_to(w,i*s); c.stroke()
def tiles(c,w,h):
    """hand-painted tiles: pink glaze, now and then a painted one"""
    random.seed(9); n=20; s=w/n
    rgb(c,"#fff2ea"); c.paint()
    for j in range(int(h/s)+1):
        for i in range(n):
            x,y=i*s,j*s; d=random.uniform(-.035,.035); art=random.random()
            base="#f0628f" if art>.17 else random.choice(["#2750bd","#ffc21a","#12a594","#fff2ea"])
            rgb(c,tuple(min(1,max(0,v+d)) for v in T.hexc(base))); rr(c,x+3,y+3,s-6,s-6,6); c.fill()
            if art<=.17:
                a,b=random.choice([("#ff6a2b","#fff2ea"),("#e5265e","#ffc21a"),("#12a594","#ff6a2b")]) if base in("#fff2ea","#ffc21a") else random.choice([("#ffc21a","#fff2ea"),("#fff2ea","#ff8a1f")])
                k=random.randint(0,2); cx,cy=x+s/2,y+s/2
                if k==0:
                    for q in range(8): dot(c,cx+s*.24*math.cos(q*TAU/8),cy+s*.24*math.sin(q*TAU/8),s*.095,a)
                    dot(c,cx,cy,s*.12,b)
                elif k==1:
                    rgb(c,a)
                    for q in range(4):
                        t=q*TAU/4; c.move_to(cx,cy); c.curve_to(cx+s*.30*math.cos(t-.5),cy+s*.30*math.sin(t-.5),cx+s*.42*math.cos(t),cy+s*.42*math.sin(t),cx+s*.40*math.cos(t),cy+s*.40*math.sin(t)); c.curve_to(cx+s*.42*math.cos(t),cy+s*.42*math.sin(t),cx+s*.30*math.cos(t+.5),cy+s*.30*math.sin(t+.5),cx,cy); c.fill()
                    dot(c,cx,cy,s*.08,b)
                else:
                    c.set_line_width(s*.08)
                    for r_,q in ((.36,a),(.22,b)): rgb(c,q); c.arc(cx,cy,s*r_,0,TAU); c.stroke()
                    dot(c,cx,cy,s*.08,a)
            rgb(c,"#ffffff",.22); rr(c,x+9,y+8,s-18,5,2.5); c.fill()
def terrazzo(c,w,h):
    rgb(c,"#ecc7cf"); c.paint(); random.seed(21); cols=["#e5265e","#2750bd","#ff6a2b","#12a594","#ffc21a","#fff6f0","#fff6f0","#8c1d52"]
    for k in range(int(w*h/2600)):
        x,y=random.random()*w,random.random()*h; r=random.choice([5,7,9,12,16,21]); n=random.randint(4,6); a0=random.random()*6; rgb(c,random.choice(cols),.92); c.new_path()
        for i in range(n):
            a=a0+i*TAU/n+random.uniform(-.3,.3); q=r*random.uniform(.6,1.1); c.line_to(x+q*1.25*math.cos(a),y+q*.85*math.sin(a))
        c.close_path(); c.fill()
def board(c,w,h,title,rows,bg,head,item,price,tf="Shrikhand"):
    rgb(c,bg); c.paint()
    for k in range(-2,16): rgb(c,"#ffffff",.055); c.move_to(k*62,0); c.line_to(k*62+31,0); c.line_to(k*62-120,h); c.line_to(k*62-151,h); c.close_path(); c.fill()
    txt(c,title,w/2,98,72,tf,col=head,anchor="c",fit=w-90)
    rgb(c,price); c.set_line_width(7); c.set_line_cap(1); c.move_to(56,128)
    for k in range(20): c.line_to(56+(k+.5)*(w-112)/20,128+(9 if k%2 else -9))
    c.line_to(w-56,128); c.stroke()
    for i,(a,b) in enumerate(rows):
        y=205+i*72; txt(c,a,56,y,54,"Gochi Hand",col=item); txt(c,b,w-56,y,54,"Gochi Hand",col=price,anchor="r")
def menu1(c,w,h): board(c,w,h,"Hot Things",[("Espresso","3.50"),("Latte","6.00"),("Mocha","6.50"),("Just Milk?","4.75"),("Hot Water","2.00")],"#1b3fa8","#ffc21a","#fff6f0","#7df0d0")
def menu3(c,w,h): board(c,w,h,"Baked Things",[("Croissant","4.25"),("Muffin","4.50"),("Sad Muffin","2.25"),("Cookie","3.75"),("Crumbs","1.00")],"#0c7a6c","#ffd0de","#fff6f0","#ffc21a")
def menu2(c,w,h):
    rgb(c,"#ff5a2a"); c.paint()
    for k in range(18):
        rgb(c,"#ff8a1f"); a=k*TAU/18; c.move_to(w/2,290); c.arc(w/2,290,620,a,a+TAU/36); c.close_path(); c.fill()
    txt(c,"Today's Regret",w/2,95,70,"Shrikhand",col="#fff6f0",anchor="c",fit=w-90)
    rgb(c,"#1b3fa8"); rr(c,w/2-95,215,190,165,34); c.fill(); c.set_line_width(20); c.arc(w/2+108,285,42,-1.4,1.5); c.stroke(); rgb(c,"#ffc21a"); c.rectangle(w/2-95,275,190,34); c.fill()
    rgb(c,"#fff6f0"); c.set_line_width(10); c.set_line_cap(1)
    for k in (-50,0,50):
        c.move_to(w/2+k,190); c.curve_to(w/2+k-24,165,w/2+k+24,150,w/2+k,126); c.stroke()
    txt(c,"the overpriced one",w/2,452,54,"Gochi Hand",col="#5c0f2e",anchor="c"); txt(c,"$6.00",w/2,535,74,"Chango",col="#fff6f0",anchor="c")
def street(c,w,h):
    g=cairo.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*T.hexc("#3fb4f0")); g.add_color_stop_rgb(.75,*T.hexc("#c9f0ff")); c.set_source(g); c.paint(); random.seed(3)
    for x,y,s in ((240,90,1.),(900,60,1.3),(1500,110,.9),(1900,70,1.1)):
        for dx,dy,r in ((-50,8,30),(-10,-8,42),(40,4,34),(75,12,22)): dot(c,x+dx*s,y+dy*s,r*s,"#ffffff",.95)
    x,i=-40,0
    cols=["#ff8f6b","#ffd23f","#f56a9a","#4fc9b0","#6f8df0","#ff9a3d","#b8e05a"]
    while x<w:
        bw=random.randint(170,260); bh=random.randint(int(h*.5),int(h*.78)); rgb(c,cols[(i*3)%7]); c.rectangle(x,h*.9-bh,bw,bh); c.fill(); rgb(c,"#ffffff",.75); c.rectangle(x-6,h*.9-bh-12,bw+12,18); c.fill()
        for a in range(3):
            for j in range(5):
                yy=h*.9-bh+40+j*92
                if yy<h*.62: xx=x+22+a*(bw-30)/3; ww=(bw-30)/3-20; rgb(c,"#fffaf0"); c.rectangle(xx-5,yy-5,ww+10,66); c.fill(); rgb(c,"#2b5fa8"); c.rectangle(xx,yy,ww,56); c.fill(); rgb(c,"#9fe0ff"); c.move_to(xx,yy+34); c.line_to(xx+ww,yy+6); c.line_to(xx+ww,yy+22); c.line_to(xx,yy+50); c.close_path(); c.fill()
        aw=random.choice(["#e5265e","#1b3fa8","#0c7a6c"]); m=8
        for k in range(m): rgb(c,aw if k%2 else "#fff6f0"); c.rectangle(x+10+k*(bw-20)/m,h*.66,(bw-20)/m+1,36); c.fill()
        x+=bw; i+=1
    rgb(c,"#d9c2d6"); c.rectangle(0,h*.86,w,h*.14); c.fill(); rgb(c,"#6a5a8c"); c.rectangle(0,h*.93,w,h*.07); c.fill()
    for x in (180,760,1290,1820):
        rgb(c,"#6b2f4a"); c.rectangle(x-12,h*.55,24,h*.33); c.fill()
        for k in range(13):
            a=random.random()*6.28; r=random.random()*58; dot(c,x+r*math.cos(a),h*.47+r*.75*math.sin(a),38,random.choice(["#ff5d8f","#ff86ac","#ffb0c8"]))
def poster(kind):
    def f(c,w,h):
        if kind==0:
            rgb(c,"#ffc21a"); c.paint()
            for k in range(9):
                for j in range(12): dot(c,k*w/8,j*h/11,9,"#ff6a2b",.55)
            dot(c,w/2,h*.40,w*.35,"#1b3fa8"); rgb(c,"#fff6f0"); rr(c,w*.31,h*.32,w*.34,h*.2,22); c.fill(); rgb(c,"#fff6f0"); c.set_line_width(14); c.arc(w*.68,h*.41,24,-1.5,1.5); c.stroke()
            for s in (-1,1): dot(c,w*.48+s*w*.075,h*.40,9,"#1b3fa8")
            rgb(c,"#1b3fa8"); c.set_line_width(7); c.arc(w*.48,h*.485,20,math.pi*1.2,math.pi*1.8); c.stroke()
            txt(c,"DECAF",w/2,h*.79,92,"Chango",col="#5c0f2e",anchor="c",fit=w*.84); txt(c,"is a lie",w/2,h*.92,64,"Shrikhand",col="#e5265e",anchor="c")
        elif kind==1:
            rgb(c,"#18b8c4"); c.paint(); rgb(c,"#fff6f0"); c.rectangle(0,0,w,h*.22); c.fill(); txt(c,"LOST CAT",w/2,h*.165,78,"Chango",col="#e5265e",anchor="c",fit=w*.86); cat(c,w/2,h*.50,w*.25)
            rgb(c,"#ffc21a"); c.rectangle(0,h*.72,w,h*.28); c.fill(); txt(c,"he is not lost.",w/2,h*.83,52,"Gochi Hand",col="#3a1424",anchor="c"); txt(c,"he left.",w/2,h*.94,56,"Gochi Hand",col="#3a1424",anchor="c")
        elif kind==2:
            rgb(c,"#e5265e"); c.paint()
            for k in range(7): rgb(c,"#ff5a2a"); c.set_line_width(13); c.arc(w/2,h*.44,70+k*46,0,TAU); c.stroke()
            rgb(c,"#7df0d0"); c.arc(w/2,h*.40,w*.13,0,TAU); c.fill(); c.set_line_width(28); c.move_to(w/2,h*.48); c.line_to(w/2,h*.72); c.stroke(); rgb(c,"#0c7a6c"); c.set_line_width(5)
            for k in range(-2,3): c.move_to(w/2-46,h*.40+k*16); c.line_to(w/2+46,h*.40+k*16); c.stroke()
            txt(c,"OPEN MIC",w/2,h*.17,74,"Chango",col="#fff6f0",anchor="c",fit=w*.86); txt(c,"please don't",w/2,h*.92,60,"Gochi Hand",col="#ffe35a",anchor="c")
        else:
            rgb(c,"#0c7a6c"); c.paint()
            for k in range(9): dot(c,w*.5+w*.27*math.cos(k*.7),h*.4+h*.18*math.sin(k*.7),w*.105,"#ff8fb3")
            dot(c,w*.5,h*.4,w*.16,"#ffc21a"); rgb(c,"#5c0f2e"); c.set_line_width(7)
            for s in (-1,1): dot(c,w*.5+s*22,h*.385,8,"#5c0f2e")
            c.arc(w*.5,h*.405,26,.25,math.pi-.25); c.stroke()
            txt(c,"TIP ME",w/2,h*.81,88,"Chango",col="#ffc21a",anchor="c",fit=w*.8); txt(c,"i have seen things",w/2,h*.92,46,"Gochi Hand",col="#fff6f0",anchor="c")
        rgb(c,INK); c.set_line_width(12); c.rectangle(0,0,w,h); c.stroke()
    return f
def terminal(state):
    """old green LCD, until it says no"""
    def f(c,w,h):
        no=state=="no"; rgb(c,"#ff1f3d" if no else "#c5ef4b"); c.paint()
        for y in range(0,h,8): rgb(c,"#7a0016" if no else "#6f9a12",.10); c.rectangle(0,y,w,3); c.fill()
        dk="#17330d"
        if no:
            rgb(c,"#fff6f0")
            for k in range(9):                                      # pixel X
                for s in (-1,1): c.rectangle(w/2-8+s*(k-4)*17-1,h*.09+k*17,19,19); c.fill()
            txt(c,"DECLINED",w/2,h*.715,146,"VT323",True,"#fff6f0","c",fit=w*.92); txt(c,"nice try though",w/2,h*.89,66,"VT323",False,"#ffe35a","c")
        else:
            txt(c,"$6.00",w/2,h*.52,200,"VT323",True,dk,"c",fit=w*.74); txt(c,"TAP CARD" if state=="ready" else "THINKING...",w/2,h*.80,86,"VT323",False,dk,"c")
            rgb(c,dk)
            for k in range(4): c.rectangle(w-86+k*17,44-9*k,12,12+9*k); c.fill()
    return f
def display(c,w,h):
    """amber and mint phosphor till"""
    rgb(c,"#062a26"); c.paint()
    for y in range(0,h,7): rgb(c,"#0f5a4e",.35); c.rectangle(0,y,w,3); c.fill()
    txt(c,"1 LARGE LATTE",34,88,84,"VT323",False,"#6dffd2"); rgb(c,"#6dffd2")
    for k in range(28): c.rectangle(34+k*20.3,118,12,6); c.fill()
    txt(c,"ouch",38,190,62,"VT323",False,"#ff7ab0"); txt(c,"TOTAL",36,h-48,82,"VT323",False,"#6dffd2"); txt(c,"$6.00",w-30,h-46,220,"VT323",True,"#ffc21a","r",fit=w*.60)
def coin(c,x,y,r,turn=1.0):
    c.save(); c.translate(x,y); c.scale(max(.12,abs(turn)),1); dot(c,0,0,r,INK); dot(c,0,0,r*.90,"#ff9a1f"); dot(c,0,0,r*.72,"#ffd21f")
    rgb(c,"#fff3a0"); c.set_line_width(r*.10); c.arc(0,0,r*.60,math.pi*1.05,math.pi*1.55); c.stroke(); txt(c,"$",0,r*.40,r*1.12,"Lilita One",col="#8a3a00",anchor="c"); c.restore()
def phone(p):
    """p 0..1 = notification slide-in. cracked glass, 3 percent battery, Biscuit as wallpaper"""
    def f(c,w,h):
        rgb(c,"#12b5c9"); c.paint(); c.save(); c.translate(w/2,h*.78)
        for k in range(16): rgb(c,"#0b98b8"); a=k*TAU/16; c.move_to(0,0); c.arc(0,0,1100,a,a+TAU/32); c.close_path(); c.fill()
        c.restore(); cat(c,w/2,h*.76,205)
        rgb(c,"#e5265e"); rr(c,w*.18,h*.955,w*.64,60,20); c.fill()
        txt(c,"8:41",w/2,150,138,"Chango",col="#fff6f0",anchor="c"); txt(c,"tuesday. still broke.",w/2,197,42,"Gochi Hand",col="#3a1424",anchor="c")
        rgb(c,"#fff6f0"); c.set_line_width(4); rr(c,w-92,20,54,26,6); c.stroke(); rgb(c,"#ff1f3d"); c.rectangle(w-87,25,8,16); c.fill(); txt(c,"3%",w-150,43,30,"Fredoka",True,"#fff6f0")
        if p>0:
            y=T.lerp(-260,216,T.back(p,1.3)); rgb(c,"#3a1424",.95); rr(c,30,y+9,w-52,236,26); c.fill(); rr(c,24,y,w-52,236,26); rgb(c,"#ffe92e"); c.fill_preserve(); rgb(c,INK); c.set_line_width(7); c.stroke()
            coin(c,102,y+80,56); txt(c,"+$1.00",176,y+108,94,"Lilita One",col="#0b7d3e"); txt(c,"Maya (barista)",50,y+176,46,"Fredoka",True,"#3a1424"); txt(c,"thought about you",50,y+218,38,"Fredoka",False,"#8c1d52")
        rgb(c,"#ffffff",.75); random.seed(6); c.set_line_width(2.6); ox,oy=w-26,h*.60                     # the crack
        for k in range(9):
            a=1.75+k*.33; x,y=ox,oy; c.move_to(x,y)
            for j in range(4): a2=a+random.uniform(-.35,.35); l=random.uniform(26,70); x+=l*math.cos(a2); y+=l*math.sin(a2)*.9; c.line_to(x,y)
            c.stroke()
    return f
def phonecase(c,w,h):
    """slices and a worn smiley sticker"""
    rgb(c,"#ff2f86"); c.paint(); random.seed(3)
    for x,y,r in ((80,90,64),(330,60,46),(400,250,60),(60,330,50),(230,470,66),(420,520,50),(70,640,60),(330,730,64),(110,890,54),(400,930,58)):
        dot(c,x,y,r,"#ffe92e"); dot(c,x,y,r*.84,"#fff8b0")
        for k in range(8): a=k*TAU/8; rgb(c,"#ffd21f"); c.move_to(x+r*.10*math.cos(a+.39),y+r*.10*math.sin(a+.39)); c.arc(x,y,r*.74,a+.10,a+.68); c.close_path(); c.fill()
    rgb(c,INK); rr(c,34,34,150,220,40); c.fill(); dot(c,109,92,42,"#12b5c9"); dot(c,109,92,26,"#0a2a3a"); dot(c,109,190,42,"#12b5c9"); dot(c,109,190,26,"#0a2a3a"); dot(c,99,82,9,"#ffffff"); dot(c,99,180,9,"#ffffff")
    x,y=w*.64,h*.36; dot(c,x,y,98,"#fff6f0"); dot(c,x,y,86,"#19c37d")
    for s in (-1,1): dot(c,x+s*30,y-18,11,INK)
    rgb(c,INK); c.set_line_width(10); c.set_line_cap(1); c.move_to(x-38,y+32); c.line_to(x+38,y+26); c.stroke()
def card(c,w,h):
    """Bank of Oops"""
    rgb(c,"#c8f52a"); c.paint(); c.set_line_width(h*.085)
    for k,q in enumerate(("#ff2f86","#ff8a1f","#1b3fa8")):
        rgb(c,q); c.move_to(-20,h*(.52+k*.15))
        for i in range(12): c.line_to(i*w/10,h*(.52+k*.15)+(h*.07 if i%2 else -h*.07))
        c.stroke()
    txt(c,"BANK OF OOPS",w*.06,h*.20,h*.17,"Chango",col="#3a1424",fit=w*.86)
    rgb(c,"#ffc21a"); rr(c,w*.07,h*.28,w*.18,h*.21,8); c.fill_preserve(); rgb(c,INK); c.set_line_width(4); c.stroke(); c.move_to(w*.07,h*.385); c.line_to(w*.25,h*.385); c.move_to(w*.16,h*.28); c.line_to(w*.16,h*.49); c.stroke()
def loyalty(c,w,h):
    rgb(c,"#ff8a1f"); c.paint(); rgb(c,"#fff6f0"); rr(c,16,16,w-32,h-32,18); c.fill(); txt(c,"10th coffee FREE",w/2,82,60,"Shrikhand",col="#e5265e",anchor="c",fit=w*.84)
    for k in range(10):
        x,y=w*(.14+.18*(k%5)),h*(.50+.27*(k//5)); rgb(c,"#1b3fa8"); c.set_line_width(5); c.new_path(); c.arc(x,y,34,0,TAU); c.stroke()
        if k==0: rgb(c,"#e5265e"); c.set_line_width(11); c.move_to(x-19,y-17); c.line_to(x+19,y+17); c.move_to(x+19,y-17); c.line_to(x-19,y+17); c.stroke()
def sheet(path):
    """every piece on one page, to check the lettering"""
    L=[(menu1,744,564),(menu2,744,564),(menu3,744,564),(display,630,420),(terminal("ready"),448,400),(terminal("wait"),448,400),(terminal("no"),448,400),(phone(1),520,1000),(phonecase,480,1000),(card,540,340),(loyalty,560,340)]+[(poster(k),420,554) for k in range(4)]+[(lambda c,w,h:tiles(c,1500,740),1500,740),(lambda c,w,h:terrazzo(c,900,500),900,500),(street,2048,640)]
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,3300,3700); c=cairo.Context(s); x=y=m=0
    for f,w,h in L:
        if x+w>3300: x=0; y+=m+20; m=0
        c.save(); c.translate(x,y); c.rectangle(0,0,w,h); c.clip(); f(c,w,h); c.restore(); x+=w+20; m=max(m,h)
    s.write_to_png(path)
