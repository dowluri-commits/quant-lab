"""which picture is on screen when. used by the 3D workers and by the compositor"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); TL=json.load(open(HERE+"/tl.json")); W=TL["words"]; X=TL["x"]; SAY=TL["say"]; FPS=30
w=lambda i,d=-.08: W[i][1]+d
e=lambda i,d=0.: W[i][2]+d
# (start, place, shot name)
L=[(TL["cafe_end"],"2d","rules"),(w(71),"street","ignore"),(w(85),"2d","forget"),(w(96),"2d","receipt"),(w(105),"street","testit"),(w(109),"street","door"),(e(116,.05),"street","doorcrowd"),
(w(119),"street","wave"),(w(131),"street","stranger"),(w(133),"bedroom","awake"),(w(152),"office","desk"),(w(161),"office","gregpeek"),(w(172),"office","fouryears"),(w(177),"office","gregcome"),(SAY["g1"][0]-.35,"office","heyyou"),(w(184),"office","deadpan"),
(w(190),"bedroom","scroll"),(w(199),"bedroom","danger"),(w(209),"2d","wholist"),(w(217),"2d","dentist"),(w(220),"2d","alvarez"),(w(239),"bedroom","heavy"),(w(246),"2d","jordan"),(w(254),"bedroom","crush"),(w(266),"2d","zero"),(w(267),"bedroom","facedown"),
(w(273),"2d","gap1"),(w(284),"2d","gap2"),(w(301),"2d","wrong"),(w(305),"street","minds"),(w(313),"bedroom","sleep307"),(w(325),"2d","lock1"),(w(338),"bedroom","squint"),(w(343),"2d","cabo"),(w(357),"bedroom","backsleep"),(w(367),"2d","night2"),(w(377),"bedroom","night3"),
(w(385),"office","bigger"),(w(393),"2d","salary"),(w(403),"office","quit"),(SAY["g2"][0]-.45,"office","whowas"),(w(412),"office","gregmad"),(w(421),"2d","paycheck"),(w(433),"bedroom","creative"),(w(436),"2d","wifi"),(w(445),"street","neighbors"),
(w(452),"mansion","party"),(w(465),"mansion","leave"),(w(469),"bedroom","ninedays"),(w(475),"street","note"),(w(487),"street","noteread"),(w(499),"street","strut"),
(w(518,-.3),"park","goosereveal"),(w(524),"park","parkwide"),(w(529),"park","icecream"),(w(534),"park","goosestare"),(w(540),"park","sayno"),(w(547),"park","fight"),(w(556),"bedroom","buzz"),(w(573),"2d","viral"),(w(585),"bedroom","ninemil"),
(w(591),"2d","six1"),(w(602),"2d","six2"),(w(614),"street","soldhouse"),(w(619),"bedroom","radiator"),(w(630),"cafe","buycafe"),(w(635),"park","buypond"),(SAY["y2"][0]-.25,"park","ownyou"),(w(641),"park","goosethinks"),
(w(648),"2d","lasagna"),(w(662),"2d","falling"),(w(674),"mansion","eleven"),(w(684),"mansion","needthem"),(w(693),"park","rematch"),(w(701),"park","twogeese"),(w(707),"park","boredcrowd"),(w(714),"mansion","meanpost"),(w(729),"2d","threemil"),
(w(735),"2d","who"),(w(750),"2d","why"),(w(755),"2d","lovehate"),(w(767),"park","likers"),(w(781),"bathroom","showerthink"),(w(791),"mansion","evil"),(w(796),"2d","pizza"),(w(799),"2d","ohio"),(w(802),"street","truck"),(w(819),"2d","millions"),
(w(826),"mansion","morning"),(w(836),"2d","missing"),(w(846),"mansion","fiveweeks"),(w(854),"2d","mayagone"),(w(866),"2d","earth"),(w(875),"mansion","alone"),(w(883),"2d","lock2"),
(w(892),"park","angry"),(w(903),"park","tiredcrowd"),(w(910),"2d","stopped"),(w(918),"2d","blocked"),(w(932),"2d","calendar"),(w(941),"mansion","nobuzz"),(w(949),"street","door2"),(w(957),"street","nobodylooks"),(w(960),"2d","wifi2"),
(w(971),"cafe","back"),(SAY["m2"][0]-.45,"cafe","nameorder"),(SAY["m2"][1]+.35,"cafe","noname"),(w(982),"mansion","quiet1"),(w(990),"mansion","quiet2"),(w(999),"bathroom","floor"),(w(1007),"bathroom","floorwide"),(w(1021),"2d","c305"),(w(1024),"2d","c306"),(w(1027),"bathroom","waitface"),(w(1040),"2d","c307"),(w(1043),"bathroom","litup"),
(w(1047),"2d","muted"),(w(1075),"2d","bottom"),(w(1087),"2d","birds"),(w(1106,-.35),"bathroom","momname"),(w(1107),"2d","messages"),(w(1129),"2d","knees"),(w(1140),"bathroom","tears"),(w(1152),"2d","lastmsg"),(w(1167),"bathroom","call"),(w(1176),"mom","pickup"),
(SAY["y3"][0]-.3,"bathroom","askmom"),(SAY["mo2"][0]-.35,"mom","born"),(w(1185),"2d","everynight"),(w(1190),"mom","before"),(w(1197),"cafe","givekeys"),(w(1203),"2d","sorryohio"),(w(1207),"bedroom","writes"),(w(1220),"2d","hey"),
(w(1225),"street","walkers"),(w(1237),"2d","gapreal"),(w(1254),"mom","never"),(w(1267),"bedroom","onlythem"),(w(1275),"park","think"),(w(1285),"park","tell"),(TL["fin"]+.75,"2d","goosefinal"),(TL["fin"]+4.2,"2d","endcard")]
HOST=dict(viral="street",millions="street",sorryohio="street",lasagna="mansion",falling="mansion",threemil="mansion",pizza="mansion",ohio="mansion",six1="office",six2="office",salary="office",paycheck="office",night2="bedroom",c305="bathroom",c306="bathroom",c307="bathroom")
WAS2D={x[2] for x in L if x[1]=="2d"}; L=[(a,HOST.get(n,p),n) for a,p,n in L]      # drawn screens that now play on a real screen in the scene
CAST=dict(receipt=("street","gold"),forget=("street","gold"),dentist=("bathroom","indoor"),alvarez=("park","gold"),jordan=("office","indoor"),gap1=("office","indoor"),gap2=("street","gold"),wrong=("street","gold"),lovehate=("park","gold"),lock1=("bedroom","night"),cabo=("bedroom","night"),wholist=("bedroom","night"),goosefinal=("park","gold"),lock2=("mansion","cold"),wifi=("street","night"),wifi2=("street","night"),who=("mansion","indoor"),why=("mansion","indoor"),missing=("mansion","cold"),mayagone=("mansion","cold"),stopped=("mansion","cold"),blocked=("mansion","cold"),calendar=("mansion","cold"),everynight=("mom","warm"))   # drawn blocks handed over to real 3D objects
HOST.update({k:v[0] for k,v in CAST.items()}); HOST.update(rules="street",gapreal="park",endcard="park",earth="mansion",zero="bedroom",muted="bathroom",bottom="bathroom",birds="bathroom",messages="bathroom",knees="bathroom",lastmsg="bathroom",hey="park")
L=[(a,HOST.get(n,p) if p=="2d" else p,n) for a,p,n in L]; PLATE={}
assert all(a[0]<b[0] for a,b in zip(L,L[1:])),[(a,b) for a,b in zip(L,L[1:]) if a[0]>=b[0]]
SH=[(int(round(a[0]*FPS)),int(round((L[i+1][0] if i+1<len(L) else TL["total"])*FPS)),a[1],a[2]) for i,a in enumerate(L)]
if __name__=="__main__":
    from collections import Counter
    c=Counter(); 
    for a,b,p,n in SH: c[p]+=(b-a)/FPS
    print({k:round(v) for k,v in c.items()},"3D sec",round(sum(v for k,v in c.items() if k!="2d")),"shots",len(SH)); print("long:",[(n,round((b-a)/FPS,1)) for a,b,p,n in SH if b-a>210],"short:",[(n,round((b-a)/FPS,1)) for a,b,p,n in SH if b-a<27])
