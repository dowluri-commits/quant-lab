"""flat artwork for the cafe: boards, street, posters, screens (all original, drawn with cairo)"""
import math, random
import cairo
import toon3d as T
INK=T.INK
def rgb(c,h,a=1.0):
    q=T.hexc(h) if isinstance(h,str) else h; c.set_source_rgba(*q,a)
def txt(c,s,x,y,size,font="Montserrat",bold=True,col="#ffffff",anchor="l",a=1.0):
    c.select_font_face(font,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e=c.text_extents(s); x-= {"l":0,"c":e.width/2+e.x_bearing,"r":e.width}[anchor]; rgb(c,col,a); c.move_to(x,y); c.show_text(s); return e.width
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def img(name,w,h,fn,bg="#ffffff"):
    s,c=T.canvas(w,h,T.hexc(bg)); fn(c,w,h); return T.surf_to_image(name,s)

def floor(c,w,h):
    n=14; random.seed(4); s=w/n
    for i in range(n):
        for j in range(n):
            k=(i+j)%2; b=T.hexc("#e9dcc3") if k else T.hexc("#b9785a"); d=random.uniform(-.018,.018); rgb(c,tuple(x+d for x in b)); c.rectangle(i*s,j*s,s+1,s+1); c.fill()
    rgb(c,"#8d5a45",.55); c.set_line_width(3)
    for i in range(n+1):
        c.move_to(i*s,0); c.line_to(i*s,h); c.move_to(0,i*s); c.line_to(w,i*s); c.stroke()
def tiles(c,w,h):
    random.seed(9); bw,bh=w/16,h/14
    for j in range(15):
        for i in range(-1,17):
            d=random.uniform(-.03,.03); b=T.hexc("#2f7d78"); rgb(c,tuple(x+d for x in b)); x=i*bw+(bw/2 if j%2 else 0); rr(c,x+3,j*bh+3,bw-6,bh-6,5); c.fill()
            rgb(c,"#ffffff",.07); c.rectangle(x+8,j*bh+8,bw-18,4); c.fill()
def menu1(c,w,h):
    txt(c,"HOT DRINKS",w/2,95,66,"Bebas Neue",col="#f6c453",anchor="c")
    rgb(c,"#f6c453"); c.set_line_width(4); c.move_to(60,120); c.line_to(w-60,120); c.stroke()
    for i,(a,b) in enumerate([("Espresso","3.50"),("Latte","6.00"),("Mocha","6.50"),("Just Milk?","4.75"),("Hot Water","2.00")]):
        y=195+i*72; txt(c,a,60,y,48,"Patrick Hand",False,"#fdf6e8"); txt(c,b,w-60,y,48,"Patrick Hand",True,"#f6c453","r")
        rgb(c,"#ffffff",.25); c.set_dash([4,10]); c.set_line_width(3); c.move_to(300,y-8); c.line_to(w-170,y-8); c.stroke(); c.set_dash([])
def menu2(c,w,h):
    txt(c,"TODAY'S SPECIAL",w/2,95,62,"Bebas Neue",col="#f6c453",anchor="c")
    rgb(c,"#fdf6e8"); rr(c,w/2-95,215,190,170,30); c.fill(); c.set_line_width(20); c.arc(w/2+108,285,42,-1.4,1.5); c.stroke()
    c.set_line_width(9)
    for k in (-50,0,50):
        c.move_to(w/2+k,190); c.curve_to(w/2+k-24,165,w/2+k+24,150,w/2+k,122); c.stroke()
    txt(c,"The Overpriced One",w/2,455,46,"Patrick Hand",True,"#fdf6e8","c"); txt(c,"$6.00",w/2,535,70,"Bebas Neue",col="#ff7a59",anchor="c")
def menu3(c,w,h):
    txt(c,"PASTRIES",w/2,95,66,"Bebas Neue",col="#f6c453",anchor="c"); rgb(c,"#f6c453"); c.set_line_width(4); c.move_to(60,120); c.line_to(w-60,120); c.stroke()
    for i,(a,b) in enumerate([("Croissant","4.25"),("Muffin","4.50"),("Sad Muffin","2.25"),("Cookie","3.75"),("Crumbs","1.00")]):
        y=195+i*72; txt(c,a,60,y,48,"Patrick Hand",False,"#fdf6e8"); txt(c,b,w-60,y,48,"Patrick Hand",True,"#f6c453","r")
def street(c,w,h):
    g=cairo.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*T.hexc("#9fd8f2")); g.add_color_stop_rgb(.7,*T.hexc("#fff0cf")); c.set_source(g); c.paint(); random.seed(3)
    x=-40
    cols=["#e59a6b","#d9775d","#f0c27a","#a9c5b4","#c98b73","#e8b58b"]
    while x<w:
        bw=random.randint(170,260); bh=random.randint(int(h*.5),int(h*.78)); rgb(c,random.choice(cols)); c.rectangle(x,h*.9-bh,bw,bh); c.fill(); rgb(c,"#ffffff",.25); c.rectangle(x-6,h*.9-bh-12,bw+12,18); c.fill()
        for i in range(3):
            for j in range(5):
                yy=h*.9-bh+40+j*92
                if yy<h*.62: rgb(c,"#5d7f93",.75); c.rectangle(x+22+i*(bw-30)/3,yy,(bw-30)/3-20,56); c.fill(); rgb(c,"#fff6dd",.5); c.rectangle(x+22+i*(bw-30)/3,yy,(bw-30)/3-20,9); c.fill()
        rgb(c,random.choice(["#c8463c","#2f7d78","#f2b134"])); c.rectangle(x+10,h*.66,bw-20,34); c.fill(); x+=bw
    rgb(c,"#b8a79a"); c.rectangle(0,h*.86,w,h*.14); c.fill(); rgb(c,"#8d8388"); c.rectangle(0,h*.93,w,h*.07); c.fill()
    for x in (180,760,1290,1820):
        rgb(c,"#7a4c34"); c.rectangle(x-12,h*.55,24,h*.33); c.fill()
        for k in range(11):
            a=random.random()*6.28; r=random.random()*58; rgb(c,random.choice(["#f0913a","#e8742c","#f6b445"])); c.arc(x+r*math.cos(a),h*.47+r*.75*math.sin(a),38,0,6.3); c.fill()
def poster(kind):
    def f(c,w,h):
        if kind==0:
            rgb(c,"#f4a340"); c.paint(); rgb(c,"#c8463c"); c.arc(w/2,h*.42,w*.32,0,6.3); c.fill(); rgb(c,"#fdf6e8"); rr(c,w*.32,h*.34,w*.36,h*.2,20); c.fill(); c.set_line_width(14); c.arc(w*.7,h*.43,24,-1.5,1.5); c.stroke(); txt(c,"BUT FIRST,",w/2,h*.76,46,"Bebas Neue",col="#3a1d18",anchor="c"); txt(c,"COFFEE",w/2,h*.9,80,"Bebas Neue",col="#3a1d18",anchor="c")
        elif kind==1:
            rgb(c,"#fdf6e8"); c.paint(); txt(c,"LOST CAT",w/2,h*.17,70,"Bebas Neue",col="#c8463c",anchor="c"); rgb(c,"#4a4046"); c.arc(w/2,h*.48,w*.2,0,6.3); c.fill()
            for s in (-1,1): c.move_to(w/2+s*w*.19,h*.44); c.line_to(w/2+s*w*.17,h*.27); c.line_to(w/2+s*w*.05,h*.36); c.close_path(); c.fill()
            rgb(c,"#f6c453")
            for s in (-1,1): c.arc(w/2+s*w*.08,h*.46,w*.045,0,6.3); c.fill()
            txt(c,"he is not lost",w/2,h*.78,38,"Patrick Hand",True,"#3a2a28","c"); txt(c,"he left",w/2,h*.89,38,"Patrick Hand",True,"#3a2a28","c")
        elif kind==2:
            rgb(c,"#2b3f63"); c.paint(); txt(c,"OPEN MIC",w/2,h*.2,70,"Bebas Neue",col="#f6c453",anchor="c"); rgb(c,"#e8eaf2"); c.arc(w/2,h*.42,w*.13,0,6.3); c.fill(); c.set_line_width(26); c.move_to(w/2,h*.5); c.line_to(w/2,h*.74); c.stroke(); txt(c,"THURSDAY 8PM",w/2,h*.9,44,"Bebas Neue",col="#fdf6e8",anchor="c")
        else:
            rgb(c,"#7fb7a3"); c.paint(); rgb(c,"#fdf6e8")
            for k in range(9): c.arc(w*.5+w*.27*math.cos(k*.7),h*.4+h*.18*math.sin(k*.7),w*.1,0,6.3); c.fill()
            rgb(c,"#f6c453"); c.arc(w*.5,h*.4,w*.15,0,6.3); c.fill(); txt(c,"PLEASE TIP",w/2,h*.83,66,"Bebas Neue",col="#22413a",anchor="c")
        rgb(c,INK); c.set_line_width(12); c.rectangle(0,0,w,h); c.stroke()
    return f
def terminal(state):
    def f(c,w,h):
        bg={"ready":"#e9f3ea","wait":"#e9eef6","no":"#d8302f"}[state]; rgb(c,bg); c.paint()
        if state=="no":
            rgb(c,"#ffffff"); c.set_line_width(34); c.set_line_cap(1)
            for a,b in ((-1,1),(1,-1)): c.move_to(w/2-58,h*.33+58*a); c.line_to(w/2+58,h*.33-58*a); c.stroke()
            txt(c,"DECLINED",w/2,h*.73,96,"Bebas Neue",col="#ffffff",anchor="c"); txt(c,"insufficient funds",w/2,h*.89,34,"Montserrat",True,"#ffd9d4","c")
        else:
            txt(c,"$6.00",w/2,h*.46,130,"Bebas Neue",col="#20303a",anchor="c"); txt(c,"TAP CARD" if state=="ready" else "PROCESSING...",w/2,h*.78,46,"Montserrat",True,"#3f6f8f","c")
    return f
def display(c,w,h):
    rgb(c,"#17303a"); c.paint(); txt(c,"1  LARGE LATTE",36,82,46,"Montserrat",True,"#d9f1ea"); rgb(c,"#d9f1ea",.4); c.rectangle(36,112,w-72,4); c.fill()
    txt(c,"TOTAL",36,h-50,54,"Bebas Neue",col="#d9f1ea"); txt(c,"$6.00",w-36,h-46,150,"Bebas Neue",col="#ffd34d",anchor="r")
def phone(p):
    """p 0..1 = notification slide-in"""
    def f(c,w,h):
        g=cairo.LinearGradient(0,0,w,h); g.add_color_stop_rgb(0,*T.hexc("#3b2f6b")); g.add_color_stop_rgb(.55,*T.hexc("#a0467a")); g.add_color_stop_rgb(1,*T.hexc("#f29a5c")); c.set_source(g); c.paint()
        txt(c,"8:41",w/2,142,122,"Montserrat",True,"#ffffff","c",.96); txt(c,"Tuesday, still broke",w/2,190,34,"Montserrat",True,"#ffffff","c",.8)
        if p>0:
            y=T.lerp(-260,222,T.back(p,1.3)); rr(c,28,y,w-56,236,40); rgb(c,"#ffffff",.96); c.fill()
            rgb(c,"#27ae60"); rr(c,56,y+34,100,100,26); c.fill(); txt(c,"$",106,y+111,82,"Bebas Neue",col="#ffffff",anchor="c")
            txt(c,"+$1.00",180,y+102,84,"Montserrat",True,"#1c8f4c"); txt(c,"Maya (barista)",56,y+178,40,"Montserrat",True,"#2a2230"); txt(c,"thought about you",56,y+218,33,"Montserrat",True,"#7a7080")
    return f
def case(c,w,h):
    rgb(c,"#fff3d8"); c.paint()
