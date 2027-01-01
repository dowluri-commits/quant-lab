"""rich faces for every card: painted colour, pattern, frame, studs, light. white block letters with an ink edge"""
import math, random, cairo, zlib
PI=math.pi
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5)) if isinstance(s,str) else tuple(s)
INK=(.075,.045,.05); HEAD=None; FONT=None
COL=dict(blue="#1747d6",red="#f03a1f",green="#1fa03c",orange="#ff7a12",crimson="#c4162e",sky="#1f8df5",gold="#ffc414",night="#12307f",leaf="#5cb81e")
ROWS=("blue","red","green","orange","sky","crimson")
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(hx(a),hx(b)))
def rr(c,x,y,w,h,r): r=min(r,w/2,h/2); c.new_path(); c.arc(x+w-r,y+r,r,-PI/2,0); c.arc(x+w-r,y+h-r,r,0,PI/2); c.arc(x+r,y+h-r,r,PI/2,PI); c.arc(x+r,y+r,r,PI,1.5*PI); c.close_path()
ORD={}
def pick(s): return COL[ROWS[ORD.get(s,zlib.crc32(s.encode()))%len(ROWS)]]
def star(c,x,y,r,a): c.new_path(); [c.line_to(x+(r if k%2==0 else r*.45)*math.sin(a+k*PI/5),y-(r if k%2==0 else r*.45)*math.cos(a+k*PI/5)) for k in range(10)]; c.close_path()
def skin(c,x,y,w,h,q,r=34,pat=0,edge="#ffd21c",fr=None,ink=0.,studs=True,dull=0.):
    """one card face"""
    q=hx(COL.get(q,q) if isinstance(q,str) else q); q=mix(q,"#53688f",dull) if dull else q; m=min(w,h); fr=m*.045 if fr is None else fr; c.save()
    if ink: c.set_source_rgb(*INK); rr(c,x-ink,y-ink,w+2*ink,h+2*ink,r+ink); c.fill()
    rr(c,x,y,w,h,r); c.clip()
    g=cairo.LinearGradient(x,y,x+w*.15,y+h); g.add_color_stop_rgb(0,*mix(q,"#ffffff",.10)); g.add_color_stop_rgb(.45,*q); g.add_color_stop_rgb(1,*mix(q,INK,.38)); c.set_source(g); c.paint()
    rd=random.Random(int(w)*7+pat); cx,cy=x+w*.5,y+h*.55; c.set_source_rgba(1,1,1,.10)
    if pat%5==0:
        for k in range(16): a=k*PI/8; c.new_path(); c.move_to(cx,cy); c.line_to(cx+2*w*math.cos(a),cy+2*w*math.sin(a)); c.line_to(cx+2*w*math.cos(a+PI/16),cy+2*w*math.sin(a+PI/16)); c.close_path(); c.fill()
    elif pat%5==1:
        s=max(26,m*.17)
        for j in range(int(h/s*2)+3):
            for i in range(int(w/s)+3): c.new_path(); c.arc(x+(i-.5*(j%2))*s,y+j*s*.5-s*.2,s*.5,0,PI); c.set_line_width(s*.085); c.stroke()
    elif pat%5==2:
        s=max(22,m*.15); c.set_line_width(s*.9)
        for k in range(int((w+h)/s/2)+3): c.move_to(x+k*2*s,y-s); c.line_to(x+k*2*s-h-2*s,y+h+s); c.stroke()
    elif pat%5==3:
        for _ in range(int(w*h/9000)+8): X,Y=x+rd.random()*w,y+rd.random()*h; star(c,X,Y,rd.uniform(.05,.12)*max(120,min(m,300)),rd.random()*6); c.fill()
    else:
        s=max(30,m*.20)
        for j in range(int(h/s)+2):
            for i in range(int(w/s)+2):
                if (i+j)%2: c.new_path(); a,b=x+i*s,y+j*s; c.move_to(a,b-s*.46); c.line_to(a+s*.46,b); c.line_to(a,b+s*.46); c.line_to(a-s*.46,b); c.close_path(); c.fill()
    g=cairo.RadialGradient(x+w*.22,y,m*.05,x+w*.22,y,max(w*.7,h)); g.add_color_stop_rgba(0,1,1,.80,.30); g.add_color_stop_rgba(1,1,1,.9,0); c.set_source(g); c.paint()
    c.set_source_rgba(1,1,1,.13); c.new_path(); c.move_to(x+w*.56,y); c.line_to(x+w*.70,y); c.line_to(x+w*.70-h*.5,y+h); c.line_to(x+w*.56-h*.5,y+h); c.close_path(); c.fill()
    if fr:
        e=hx(edge); c.set_line_width(fr*2.0); g=cairo.LinearGradient(x,y,x,y+h); g.add_color_stop_rgb(0,*mix(e,"#ffffff",.45)); g.add_color_stop_rgb(.5,*e); g.add_color_stop_rgb(1,*mix(e,"#7a1c05",.45)); c.set_source(g); rr(c,x,y,w,h,r); c.stroke(); c.set_line_width(max(2,fr*.32)); c.set_source_rgba(*INK,.85); rr(c,x+fr*1.15,y+fr*1.15,w-2.3*fr,h-2.3*fr,max(2,r-fr)); c.stroke(); c.set_source_rgba(1,1,1,.55); c.set_line_width(max(1.5,fr*.20)); rr(c,x+fr*.35,y+fr*.35,w-.7*fr,h-.7*fr,r); c.stroke()
        if studs and m>220:
            d=r*.75+fr*.8
            for X in(x+d,x+w-d):
                for Y in(y+d,y+h-d):
                    c.set_source_rgb(*INK); c.new_path(); c.arc(X,Y+2,fr*.74,0,7); c.fill(); g=cairo.RadialGradient(X-fr*.2,Y-fr*.25,1,X,Y,fr*.62); g.add_color_stop_rgb(0,1,1,.85); g.add_color_stop_rgb(1,*mix(e,"#b34a00",.35)); c.set_source(g); c.new_path(); c.arc(X,Y,fr*.60,0,7); c.fill()
    c.restore()
def wl(c,s,x,y,z,q="#ffffff",anchor="l",fit=None,edge=None,f=None,a=1.):
    """white letters with an ink edge and a small drop"""
    f=f or HEAD; FONT(c,f,z,False); e=c.text_extents(s)
    if fit and e.x_advance>fit: z*=fit/e.x_advance; FONT(c,f,z,False); e=c.text_extents(s)
    X=x-{"c":e.x_advance/2,"l":0,"r":e.x_advance}[anchor]; c.set_line_join(cairo.LINE_JOIN_ROUND); k=hx(edge or INK)
    for dy,lw in((z*.075,.19),(0,.17)): c.new_path(); c.move_to(X+dy*.4,y+dy); c.text_path(s); c.set_source_rgba(*k,a); c.set_line_width(z*lw); c.stroke_preserve(); c.fill()
    q=hx(q); g=cairo.LinearGradient(0,y-z*.75,0,y+z*.1); g.add_color_stop_rgba(0,*mix(q,"#ffffff",.35),a); g.add_color_stop_rgba(1,*mix(q,INK,.07),a); c.new_path(); c.move_to(X,y); c.text_path(s); c.set_source(g); c.fill(); return e.x_advance
def pill(c,s,x,y,h,q="#7dff4a",bg="#0c3d1c"):
    """money tag, right edge at x, centre at y"""
    FONT(c,HEAD,h*.74,False); wd=c.text_extents(s).x_advance+h*.62; skin(c,x-wd,y-h/2,wd,h,bg,h*.5,2,edge="#ffd21c",fr=h*.055,ink=h*.05,studs=False); wl(c,s,x-wd/2,y+h*.27,h*.74,q,"c"); return wd
def bill(c,x,y,w,r=0.,q="#33b54a"):
    c.save(); c.translate(x,y); c.rotate(r); h=w*.46; skin(c,-w/2,-h/2,w,h,q,h*.12,1,edge="#d8ffb0",fr=h*.055,ink=w*.022,studs=False); c.set_source_rgb(*hx("#0e5a26")); c.new_path(); c.arc(0,0,h*.30,0,7); c.fill(); wl(c,"$",0,h*.19,h*.55,"#d8ffb0","c"); c.restore()
def coin_(c,x,y,r):
    for q,k in((INK,1.10),("#e08a00",1.),("#ffd21c",.82)): c.set_source_rgb(*hx(q)); c.new_path(); c.arc(x,y+(r*.10 if k>1 else 0),r*k,0,7); c.fill()
    wl(c,"$",x,y+r*.42,r*1.15,"#fff6b8","c",None,"#a85200")
def heart(c,x,y,s,q="#ff2f2f"):
    for k,cc in((1.16,INK),(1.,q)):
        c.save(); c.translate(x,y); c.scale(s*k,s*k); c.new_path(); c.move_to(0,.9); c.curve_to(-1.5,-.1,-.95,-1.05,0,-.35); c.curve_to(.95,-1.05,1.5,-.1,0,.9); c.close_path(); c.set_source_rgb(*hx(cc)); c.fill(); c.restore()
    c.save(); c.translate(x-s*.38,y-s*.30); c.rotate(-.6); c.scale(s*.24,s*.12); c.set_source_rgba(1,1,1,.8); c.new_path(); c.arc(0,0,1,0,7); c.fill(); c.restore()
def tooth(c,x,y,s):
    for k,cc in((1.14,INK),(1.,"#ffffff")):
        c.save(); c.translate(x,y); c.scale(s*k,s*k); c.new_path(); c.move_to(-.75,-.55); c.curve_to(-.6,-1.05,-.15,-.85,0,-.70); c.curve_to(.15,-.85,.6,-1.05,.75,-.55); c.curve_to(.9,.05,.5,.25,.45,.95); c.curve_to(.35,1.15,.15,1.05,.12,.45); c.curve_to(.05,.25,-.05,.25,-.12,.45); c.curve_to(-.15,1.05,-.35,1.15,-.45,.95); c.curve_to(-.5,.25,-.9,.05,-.75,-.55); c.close_path(); c.set_source_rgb(*hx(cc)); c.fill(); c.restore()
    for i in(-1,1): c.set_source_rgb(*INK); c.new_path(); c.arc(x+i*s*.28,y-s*.28,s*.10,0,7); c.fill()
    c.set_line_width(s*.08); c.new_path(); c.arc(x,y+s*.16,s*.16,PI*1.15,PI*1.85); c.stroke()
def wall_(c):
    """lock screen picture, 540x1080: the pond at sunset, with the goose"""
    g=cairo.LinearGradient(0,0,0,700)
    for a,q in((0,"#1233b8"),(.38,"#e8321c"),(.72,"#ff8a12"),(1,"#ffd52b")): g.add_color_stop_rgb(a,*hx(q))
    c.set_source(g); c.paint()
    for r,a in((300,.16),(230,.22),(165,1.)): c.set_source_rgba(*hx("#ffe75a"),a); c.new_path(); c.arc(270,690,r,0,7); c.fill()
    rd=random.Random(5); x=-10
    while x<560:
        ww=rd.randint(44,86); h=rd.randint(90,250); c.set_source_rgb(*hx(("#7a1226","#94182a","#5f0f2c")[rd.randint(0,2)])); c.rectangle(x,700-h,ww,h+10); c.fill(); c.set_source_rgb(*hx("#ffd84a")); [(c.rectangle(x+9+i*17,700-h+14+j*24,8,12),c.fill()) for i in range(int(ww/17)-0) for j in range(int(h/24)) if rd.random()<.55 and x+17+i*17<x+ww-4]; x+=ww
    g=cairo.LinearGradient(0,700,0,1080); g.add_color_stop_rgb(0,*hx("#ff9a1c")); g.add_color_stop_rgb(.25,*hx("#1f8df5")); g.add_color_stop_rgb(1,*hx("#0d2a9c")); c.set_source(g); c.rectangle(0,700,540,380); c.fill()
    c.set_line_cap(1)
    for i in range(26): y=716+i*13.5; w=rd.uniform(30,150)*(1-i/40); X=270+rd.uniform(-1,1)*(40+i*9); c.set_source_rgba(*hx("#fff0a0" if i%3 else "#7fd0ff"),.75); c.set_line_width(4+i*.14); c.new_path(); c.move_to(X-w/2,y); c.line_to(X+w/2,y); c.stroke()
    c.save(); c.translate(275,905); c.scale(1.5,1.5)
    for q,k in((INK,12),("#ffffff",0)):
        c.set_source_rgb(*hx(q)); c.set_line_width(max(k,1)); c.new_path(); c.save(); c.scale(1,.46); c.arc(12,0,76,0,7); c.restore(); c.fill_preserve(); c.stroke(); c.set_line_width(24+k); c.new_path(); c.move_to(-46,-8); c.curve_to(-92,-40,-40,-70,-56,-104); c.stroke(); c.new_path(); c.arc(-58,-112,19+k*.5,0,7); c.fill()
    c.set_source_rgb(*hx("#ff8a12")); c.new_path(); c.move_to(-72,-120); c.line_to(-104,-106); c.line_to(-70,-100); c.close_path(); c.fill(); c.set_source_rgb(*INK); c.new_path(); c.arc(-62,-116,4.4,0,7); c.fill(); c.set_line_width(5); c.new_path(); c.move_to(-72,-128); c.line_to(-52,-122); c.stroke(); c.restore()
def city(c,x0,x1,y,k=1.):
    """skyline with lit windows standing on y"""
    rd=random.Random(11); x=x0
    while x<x1:
        ww=rd.randint(44,86)*k; h=rd.randint(70,200)*k; c.set_source_rgb(*hx(("#1b2f8f","#24206e","#7a1226","#152a78")[rd.randint(0,3)])); c.rectangle(x,y-h,ww,h); c.fill(); c.set_source_rgb(*hx("#ffd84a")); [(c.rectangle(x+9*k+i*17*k,y-h+14*k+j*24*k,8*k,12*k),c.fill()) for i in range(int(ww/17/k)) for j in range(int(h/24/k)) if rd.random()<.5 and x+(17+i*17)*k<x+ww-4*k]; x+=ww
