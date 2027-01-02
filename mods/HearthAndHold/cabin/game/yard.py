# Outdoor pieces: greenhouse, back porch with a swing, frozen pond, aurora deck, shrine; and a sword stand for the fireside.
_us=open('under.py').read(); _a=_us.index('def moved('); _b=_us.index('# ---- the rooms'); _c=_us.index('def blade('); _d=_us.index("SH=rx(")
_fs=open('furn.py').read(); _k=_fs.index("if __name__=='__main__':"); _main=_fs[_k:]; exec(_fs[:_k]); PIECES.clear(); EXTRA.clear(); NORM.clear(); random.seed(99); SCALE.update({'gem':(.3,.3),'pondice':(3.2,3.2)})
exec(_us[_a:_b]); exec(_us[_c:_d]); SH=rx(math.pi/2); LT=[]; Z_=(0,0,1); exec(re.search(r'def lantern\(.*?\n(?=\S)',SRC,re.S)[0])
def snowcap(c,s,a=0): ball('snow',c,s,10,4,.35,1,rz(a))
# ---- greenhouse: 5.2 x 5.8, door in the -y end, floor at z=0, roof ridge along y
GX,GY,GH,GR=2.6,2.9,2.25,3.65
grp('greenhouse'); tiles(-GX,GX,-GY,GY,0,.72); SLP=(GR-GH)/GX
for s in(-1,1): stones((s*GX,-GY,-.35),(0,1,0),Z_,2*GY,1.05); box('logdk',(s*GX,0,.73),(.26,2*GY+.2,.07))
stones((-GX,GY,-.35),(1,0,0),Z_,2*GX,1.05); box('logdk',(0,GY,.73),(2*GX,.26,.07))
for s in(-1,1): stones((s*GX,-GY,-.35),(-s,0,0),Z_,GX-.62,1.05); box('logdk',(s*(GX+.62)/2,-GY,.73),(GX-.62,.26,.07)); log('log',(s*.62,-GY,0),(s*.62,-GY,GR-SLP*.62-.05),.09,12,3)
log('log',(-.72,-GY,2.15),(.72,-GY,2.15),.08,12,1)
for x in(-GX,GX):
    for y in(-GY,GY): log('log',(x,y,-.3),(x,y,GH+.05),.13,14,3)
    log('log',(x,-GY-.3,GH+.05),(x,GY+.3,GH+.05),.11,12,4)
    for i in range(1,6): y=-GY+i*2*GY/6; box('logdk',(x,y,1.5),(.06,.06,1.5))
    box('logdk',(x,0,1.5),(.045,2*GY,.045))
    box('glass',(x,0,1.5),(.01,2*GY-.1,1.48))
for y in(-GY,GY):
    log('log',(-GX,y,GH+.02),(GX,y,GH+.02),.09,12,3)
    for s in(-1,1): log('log',(s*(GX+.28),y,GH+.05-SLP*.28),(0,y,GR+.05),.09,12,3)
    for x in((-1.75,-1.2,1.2,1.75) if y<0 else(-1.75,-.88,0,.88,1.75)): z=GR-SLP*abs(x); box('logdk',(x,y,(.75+z)/2),(.06,.06,z-.75))
    P=[(-GX,y,.76),(GX,y,.76),(GX,y,GH),(0,y,GR),(-GX,y,GH)] if y>0 else None
    if P: put('glass',P,[(0,1,2,3,4)],[[(p[0]/3,p[2]/3) for p in P]]); put('glass',P,[(4,3,2,1,0)],[[(p[0]/3,p[2]/3) for p in P[::-1]]])
    else:
        for s in(-1,1): P=[(s*.66,y,.76),(s*GX,y,.76),(s*GX,y,GH),(s*.66,y,GR-SLP*.66)]; [put('glass',P,[f],[[(P[k][0]/3,P[k][2]/3) for k in f]]) for f in((0,1,2,3),(3,2,1,0))]
log('log',(0,-GY-.35,GR+.05),(0,GY+.35,GR+.05),.11,12,4)
for s in(-1,1):
    for i in range(7): y=-GY+i*2*GY/6; box('logdk',(s*GX/2,y,(GH+GR)/2+.03),(math.hypot(GX,GR-GH),.07,.07),ry(s*math.atan(SLP)))
    box('logdk',(s*GX/2,0,(GH+GR)/2+.03),(.05,2*GY,.05),ry(s*math.atan(SLP))); P=[(s*(GX+.1),-GY,GH-SLP*.1+.07),(s*(GX+.1),GY,GH-SLP*.1+.07),(0,GY,GR+.07),(0,-GY,GR+.07)]; [put('glass',P,[f],[[(P[k][1]/3,P[k][2]/3) for k in f]]) for f in((0,1,2,3),(3,2,1,0))]
    for i in range(6): snowcap((s*R(.9,2.5),R(-2.6,2.6),0),(.01,.01,.01)) if 0 else None
    for i in range(9): x=R(1.7,2.65); y=-GY+.3+i*.65; ball('snow',(s*x,y,GR-SLP*x+.095),(R(.25,.5),R(.3,.5),R(.03,.05)),10,4,.35,1,ry(s*math.atan(SLP)))
for i in range(12): snowcap((R(-.2,.2),-GY+i*.53,GR+.13),(R(.15,.25),R(.25,.4),R(.04,.07)))
# raised beds with real things growing
def bed(x0,x1,y0,y1):
    cx,cy=(x0+x1)/2,(y0+y1)/2; [box('deck',(cx,y,.24),(x1-x0+.06,.05,.48)) for y in(y0,y1)]; [box('deck',(x,cy,.24),(.05,y1-y0+.06,.48)) for x in(x0,x1)]; [box('logdk',(x,y,.25),(.08,.08,.52)) for x in(x0,x1) for y in(y0,y1)]
    n,m=8,14; vs=[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/m,.43+R(-.02,.03)) for j in range(m+1) for i in range(n+1)]; fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]; put('dirt',vs,fs,[[(vs[k][0],vs[k][1]) for k in f] for f in fs],True)
bed(-2.40,-1.25,-2.35,2.65); bed(1.25,2.40,-2.35,2.65); bed(-.75,.75,1.75,2.65)
def cabbage(c,s=1):
    for k in range(9): a=k*2.4; r=.05+.012*k; M=rz(a)@rx(-.35-.085*k); moved(lambda:ball('leafy',(0,0,.0),(.085*s,.018*s,.10*s),9,6,.12,.9),M,(c[0]-math.sin(a)*r*-1*s*.9,c[1]+math.cos(a)*r*-1*s*.9,c[2]+.07*s))
    ball('leafy',(c[0],c[1],c[2]+.09*s),(.095*s,.095*s,.09*s),12,8,.1)
def vine(c,h,sd):
    log('logdk',c,(c[0],c[1],c[2]+h),.012,6,2); g=random.Random(sd)
    for k in range(4): cards('herb_t',(c[0]+g.uniform(-.03,.03),c[1]+g.uniform(-.03,.03),c[2]+.05+k*h/4),7,.30,.17,1.25,sd*7+k,False)
    for k in range(9): a=g.uniform(0,6.28); z=c[2]+g.uniform(.2,.95)*h; r=g.uniform(.07,.14); ball('apple',(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z),(.034,.034,.032),9,6,.04,.95)
for i in range(6):
    y=-2.05+i*.86
    vine((-2.1,y,.44),1.15+.1*(i%2),i+1); cards('lav_t',(-1.55,y+.2,.44),11,.42,.19,.55,50+i,False); cards('herb_t',(-1.50,y-.22,.44),9,.26,.16,.95,60+i,False)
    cabbage((1.58,y,.44),1.05); cabbage((1.60,y+.43,.44),.8)
    cards(('herb_t','lav_t')[i%2],(2.10,y,.44),14,.52,.22,.50,70+i,False); cards('herb_t',(2.12,y+.42,.44),9,.30,.18,1.0,80+i,False)
for x in(-.5,0,.5): cards('lav_t',(x,2.35,.44),12,.50,.20,.50,90+int(x*10),False)
for i in range(16): x,y=R(-.65,.65),R(1.85,2.1); h=R(.05,.11); log('wax',(x,y,.43),(x,y,.43+h),.010,6,1,.05,cap='wax'); moved(lambda:lathe('gem',(0,0,0),[(0,-.004),(.036,-.006),(.033,.012),(.016,.028),(0,.032)],10),I,(x,y,.43+h))   # glowing-cave style mushrooms
box('deck',(0,.55,.74),(.95,.62,.05)); [log('logdk',(sx*.38,.55+sy*.22,0),(sx*.38,.55+sy*.22,.72),.035,8,2) for sx in(-1,1) for sy in(-1,1)]
for x,y,s,m in((-.30,.62,1,'clay'),(-.05,.70,.85,'clay'),(.18,.66,1.1,'glaze')): lathe(m,(x,y,.765),[(0,0),(.055*s,0),(.080*s,.12*s),(.088*s,.12*s),(.088*s,.145*s),(.072*s,.145*s),(.066*s,.11*s),(0,.105*s)],16); cards(('herb_t','lav_t','herb_t')[int(x>-.1)+int(x>.1)],(x,y,.765+.10*s),9,.24,.14,.8,int(100+x*50),False)
log('logdk',(.30,.40,.785),(.14,.30,.785),.013,7,1); moved(lambda:lathe('iron',(0,0,0),[(0,0),(.035,.02),(.03,.09),(0,.14)],8),Matrix(((0,0,-1),(1,0,0),(0,-.3,0))),(.14,.30,.79)); lathe('copper',(.33,.52,.765),[(0,0),(.075,0),(.08,.13),(.05,.16),(.055,.17),(0,.165)],16); tube('copper',[(.40,.52,.80),(.50,.52,.87),(.56,.52,.96)],.011); tube('copper',[(.26,.52,.80),(.20,.52,.86),(.22,.52,.94),(.29,.52,.925)],.008)
for y in(-1.4,1.0): log('iron',(0,y,GR-.05),(0,y,GR-.75),.006,6,1,0); lantern((0,y-.17,GR-.90),(0,1,0))
# ---- back porch: x -3.4..3.4, back edge on the house wall at y=0, floor at z=0
grp('back_porch'); W_,D_=3.3,3.2
for i in range(21): box('deck',(0,.08+i*.152,-.04),(2*W_,.145,.07))
box('logdk',(0,D_,-.20),(2*W_,.14,.30)); [box('logdk',(s*W_,D_/2,-.20),(.14,D_,.30)) for s in(-1,1)]; [log('logdk',(x,y,-.55),(x,y,-.06),.10,10,1) for x in(-W_+.1,0,W_-.1) for y in(.3,1.7,D_-.1)]
box('deck',(W_+.20,1.55,-.24),(.40,1.5,.09)); box('logdk',(W_+.20,1.55,-.36),(.34,1.3,.20))
for x in(-W_+.12,0,W_-.12): log('log',(x,D_-.12,-.05),(x,D_-.12,2.42),.12,14,3)
log('log',(-W_-.25,D_-.12,2.45),(W_+.25,D_-.12,2.45),.13,14,5); log('log',(-W_-.25,.14,3.10),(W_+.25,.14,3.10),.11,12,5)
SL=math.atan2(.65,D_-.26)
for i in range(8): x=-W_+.05+i*(2*W_-.1)/7; log('logdk',(x,.02,3.22),(x,D_+.42,3.22-(D_+.4)*math.tan(SL)),.07,10,3)
LR=math.hypot(D_+.5,(D_+.5)*math.tan(SL)); CR=V((0,(D_+.5)/2,3.32-(D_+.5)/2*math.tan(SL)))
for i in range(22): box('plank',CR+V((-W_-.12+i*(2*W_+.24)/21,0,R(-.006,.006))),((2*W_+.24)/21-.01,LR,.045),rx(-SL))
ry_=lambda y:3.35-y*math.tan(SL)
for i in range(26): x,y=R(-3.2,3.2),R(.2,3.4); snowcap((x,y,ry_(y)+.01),(R(.5,.9),R(.35,.6),R(.05,.09)),R(0,3))
for x in np.linspace(-3.2,3.2,15): snowcap((x+R(-.1,.1),D_+.44,ry_(D_+.44)+.01),(.30,.14,.07))
for i in range(13): x=-3.2+i*.53+R(-.1,.1); L_=R(.12,.38); moved(lambda:lathe('glass',(0,0,0),[(.022,0),(.014,-L_*.5),(0,-L_)],6),I,(x,D_+.48,ry_(D_+.48)-.03))
for x0,x1 in((-W_+.2,-.1),(.1,W_-.2)): box('logdk',(( x0+x1)/2,D_-.12,.88),(x1-x0,.09,.07)); box('logdk',((x0+x1)/2,D_-.12,.14),(x1-x0,.07,.06)); [log('logdk',(x0+(x1-x0)*(k+.5)/9,D_-.12,.14),(x0+(x1-x0)*(k+.5)/9,D_-.12,.86),.028,8,2) for k in range(9)]
SXc=-1.65; zs=.46; y0=1.45   # the swing, wide enough for two, facing the trees
log('log',(-3.25,y0,2.82),(-.05,y0,2.82),.11,12,4)
for x in(SXc-.82,SXc+.82):
    tube('strawb',[(x,y0,2.80),(x,y0+.02,1.5),(x,y0+.05,1.02)],.017); tube('strawb',[(x,y0+.05,1.02),(x,y0-.30,zs+.02)],.014); tube('strawb',[(x,y0+.05,1.02),(x,y0+.33,zs+.02)],.014); torus('iron',(x,y0+.05,1.02),.035,.009,ry(1.57),14,5); torus('strawb',(x,y0,2.82),.125,.016,ry(1.57)@I,18,6)
[box('deck',(SXc,y0-.24+i*.155,zs),(1.72,.145,.045)) for i in range(4)]; [box('logdk',(SXc+x,y0,zs-.045),(.07,.66,.05)) for x in(-.7,.7)]
[box('deck',(SXc,y0-.335-.035*i,zs+.17+i*.155),(1.66,.035,.135),rx(.22)) for i in range(3)]; [box('logdk',(SXc+x,y0-.375,zs+.27),(.06,.05,.60),rx(.22)) for x in(-.72,0,.72)]; [box('logdk',(SXc+x,y0-.02,zs+.27),(.06,.58,.05)) for x in(-.80,.80)]
cush('linen',(SXc,y0-.01,zs+.065),(.78,.285,.045),I,.15,.5,n=40,k=8,wr=.007); [cush(m,(SXc+x,y0-.20,zs+.27),(.19,.075,.18),rz(a)@rx(-.25),.95,.5,wr=.01,n=24,k=10) for m,x,a in(('woolblue',-.52,.1),('knit',.50,-.1))]
fur('furgrey',drape((SXc+.03,y0+.12,0),I,.13,.09,zs+.125),.42,.46,.075,.8,.08,seed=201)
lathe('log' if 0 else 'deck',(1.0,1.15,0),[(0,0),(.22,0),(.20,.06),(.19,.38),(.27,.42),(.27,.46),(0,.46)],18); [mug((1.0+dx,1.15+dy,.46)) for dx,dy in((-.11,.02),(.12,-.05))]
[log('log' if k%3 else 'logdk',(2.35+R(-.02,.02),.20+.0*k,.10+.155*j),(2.35+R(-.02,.02),.72,.10+.155*j),.078,9,1) for j in range(1) for k in range(1)]
for j in range(6):
    for k in range(8-j%2): log('log',(1.95+k*.165+(j%2)*.08,.20,.09+j*.145),(1.95+k*.165+(j%2)*.08+R(-.01,.01),.74+R(-.04,.04),.09+j*.145),R(.066,.080),9,1)   # firewood by the wall
[log('iron',(x,D_-.12,2.30),(x,D_-.12,2.06),.006,6,1,0) for x in(-1.6,1.6)]; [lantern((x,D_-.12-.17,1.90),(0,1,0)) for x in(-1.6,1.6)]
# ---- frozen pond, about 7.5 m across; ice at z=.03, ground is z=0
grp('frozen_pond'); n=56; er=lambda a:1+.07*math.sin(2*a+.6)+.05*math.sin(3*a+2)+.02*math.sin(7*a); PX,PY=3.9,3.1; vs=[(0,0,.03)]; rg=5
for i in range(1,rg+1): vs+=[(PX*er(6.2831853*j/n)*math.cos(6.2831853*j/n)*i/rg,PY*er(6.2831853*j/n)*math.sin(6.2831853*j/n)*i/rg,.03) for j in range(n)]
fs=[(0,1+j,1+(j+1)%n) for j in range(n)]+[(1+(i-1)*n+j,1+i*n+j,1+i*n+(j+1)%n,1+(i-1)*n+(j+1)%n) for i in range(1,rg) for j in range(n)]; put('pondice',vs,fs,[[(vs[k][0],vs[k][1]) for k in f] for f in fs])
REAL[0]=True; a=0
while a<6.2:
    s=R(.20,.48); c=(PX*er(a)*1.03*math.cos(a),PY*er(a)*1.03*math.sin(a)); z=R(.5,.8)*s; ball('rock',(*c,z*.3),(s*1.05,s*.72,z),9,6,.35,.7,rz(a+1.57)); random.random()<.75 and snowcap((c[0],c[1],z*1.18),(s*.80,s*.55,z*.28),a+1.57); a+=(s*1.55)/(PX*er(a))
REAL[0]=False
for i in range(15): a=R(0,6.28); q=R(.35,.93); snowcap((PX*q*math.cos(a),PY*q*math.sin(a),.032),(R(.3,.8),R(.2,.5),R(.012,.03)),R(0,3))
def post(x,y,a,h=1.55):   # shepherd's-crook lantern post; lantern hangs towards the ice
    log('logdk',(x,y,-.4),(x,y,h),.055,10,3); c,s=math.cos(a),math.sin(a); tube('iron',[(x,y,h-.25),(x+.02*c,y+.02*s,h+.10),(x+.16*c,y+.16*s,h+.24),(x+.32*c,y+.32*s,h+.16),(x+.34*c,y+.34*s,h+.04)],.013); lantern((x+.34*c-.0,y+.34*s-.17,h-.12),(0,1,0)); ball('snow',(x,y,h+.01),(.075,.075,.04),8,4); snowcap((x,y,.0),(.28,.28,.08))
for k in range(5): a=.5+k*1.2566; post((PX*er(a)+.55)*math.cos(a),(PY*er(a)+.55)*math.sin(a),a+math.pi)
# ---- aurora deck: 4.4 x 4.0 platform, floor at z=0, ground 3.0 below, steps come up at the -y side
grp('aurora_deck'); AX,AY,AH=2.2,2.0,3.0
for i in range(27): box('deck',(0,-AY+.075+i*.1485,-.04),(2*AX,.140,.07))
for y in(-AY+.12,0,AY-.12): log('log',(-AX-.15,y,-.19),(AX+.15,y,-.19),.11,12,3)
for x in(-AX+.15,AX-.15):
    for y in(-AY+.15,AY-.15): log('log',(x,y,-AH-.5),(x,y,-.10),.15,14,4); log('logdk',(x*.985,y*.97,-1.15),(x*.52,y*.97,-.25),.065,10,2); log('logdk',(x*.97,y*.985,-1.15),(x*.97,y*.45,-.25),.065,10,2); log('log',(x,y,-.05),(x,y,1.08),.10,12,2); snowcap((x,y,1.09),(.12,.12,.05))
def rl(a,b_):
    a,b_=V(a),V(b_); d=(b_-a); L=d.length; n=max(2,round(L/.28)); log('logdk',a+V((0,0,.95)),b_+V((0,0,.95)),.055,10,3); log('logdk',a+V((0,0,.16)),b_+V((0,0,.16)),.04,8,3); [log('logdk',a+d*((k+.5)/n)+V((0,0,.16)),a+d*((k+.5)/n)+V((0,0,.95)),.024,8,2) for k in range(n)]; [snowcap(a+d*((k+.5)/6)+V((0,0,1.0)),(L/12*1.1 if abs(d.x)>abs(d.y) else .055,.055 if abs(d.x)>abs(d.y) else L/12*1.1,.025)) for k in range(6)]
q_=AX-.15; r_=AY-.15; rl((-q_,r_,0),(q_,r_,0)); rl((-q_,-r_,0),(-q_,r_,0)); rl((q_,-r_,0),(q_,r_,0)); rl((-q_,-r_,0),(-.75,-r_,0)); rl((.75,-r_,0),(q_,-r_,0)); [log('log',(s*.75,-r_,-.05),(s*.75,-r_,1.05),.075,12,2) for s in(-1,1)]
NS=16; RS=AH/NS
for k in range(1,NS): box('deck',(0,-AY-(k-.5)*.30,-k*RS-.03),(1.30,.33,.06)); random.random()<.6 and snowcap((R(-.4,.4),-AY-(k-.5)*.30,-k*RS+.0),(.28,.10,.014))
for s in(-1,1): log('log',(s*.68,-AY+.05,-.16),(s*.68,-AY-NS*.30,-AH-.12),.09,12,5); log('logdk',(s*.72,-AY-.1,.90),(s*.72,-AY-NS*.30+.1,-AH+1.02),.05,10,4); [log('logdk',(s*.72,-AY-t*.30,-t*RS-.15),(s*.72,-AY-t*.30,-t*RS+.93),.035,8,2) for t in(5,10,15)]
cush('woolblue',(-.95,.85,.10),(.85,.75,.10),I,.3,.5,n=44,k=8,wr=.012,pipe='woolblue'); fur('furcream',lambda a,b:((-.95+a,.75+b,.20+.01*math.sin(a*5)),(0,0,1)),.72,.60,.085,.9,.08,seed=211); [cush(m,(x,1.42,.33),(.24,.09,.22),rz(a)@rx(-.35),.95,.5,wr=.012,n=26,k=10) for m,x,a in(('linen',-1.35,.1),('knit',-.80,-.05),('woolrust',-.35,-.2))]
for a in(0,2.09,4.19): log('logdk',(1.15+.38*math.cos(a+.5),.85+.38*math.sin(a+.5),0),(1.15,.85,1.12),.022,8,3)   # telescope
TM=rx(-.85); Tc=V((1.15,.85,1.20)); moved(lambda:(lathe('copper',(0,0,0),[(0,-.45),(.032,-.45),(.032,-.18),(.045,-.18),(.045,.20),(.060,.20),(.060,.62),(.070,.62),(.070,.68),(.055,.68),(.050,.60),(0,.60)],18),[torus('silver',(0,0,z),r,.006) for z,r in((-.18,.046),(.20,.062),(.45,.062))],lathe('glass',(0,0,.655),[(.05,0),(0,.01)],14)),TM,Tc); ball('iron',(1.15,.85,1.14),(.045,.045,.05),10,7)
lathe('deck',(.30,1.05,0),[(0,0),(.17,0),(.16,.30),(.21,.33),(.21,.36),(0,.36)],16); mug((.24,1.05,.36)); mug((.38,1.10,.36)); [lantern((s*q_,-r_-.17+.0,1.20),(0,1,0)) for s in(-1,1)]
# ---- woodland shrine: a standing stone with a silver moon and star; z=0 is the ground
grp('shrine',True)
for k in range(11): a=k*.571; ball('rock',(1.75*math.cos(a),1.55*math.sin(a),.02),(.34,.26,.10),9,5,.3,.6,rz(a))
for k in range(9): ball('rock',(R(-1.1,1.1),R(-1.15,-.1),.0),(R(.28,.42),R(.22,.34),.05),9,4,.25,.6,rz(R(0,3)))
vs=[];H_=2.35; ns=14
for i in range(11):
    t=i/10; w=.62*(1-.38*t**2.2); d=.30*(1-.42*t); o=.05*math.sin(t*4)
    for j in range(ns): a=6.2831853*j/ns; sg=lambda v,p_:math.copysign(abs(v)**p_,v); q=1+.06*noise.noise(V((math.cos(a)*2,math.sin(a)*2,t*5))); vs.append((w*q*sg(math.cos(a),.55)+o,.55+d*q*sg(math.sin(a),.55),H_*t-.1))
fs=[(i*ns+j,i*ns+(j+1)%ns,i*ns+ns+(j+1)%ns,i*ns+ns+j) for i in range(10) for j in range(ns)]; put('rock',vs,fs,[[(j*.17,-i*.235),((j+1)*.17,-i*.235),((j+1)*.17,-(i+1)*.235),(j*.17,-(i+1)*.235)] for i in range(10) for j in range(ns)],True); top_=vs[-ns:]; put('rock',top_,[tuple(range(ns))],[[(p[0],p[1]) for p in top_]]); snowcap((.0,.55,H_-.10),(.44,.22,.10))
REAL[0]=False
def moon(u,v):   # crescent, flat against the stone
    a=.75+4.78*u; ro=.27; c=(0,0); th=.115*math.sin(math.pi*u)**.8+.002; r=ro-th*v; return (r*math.cos(a)+.03,.225,1.50+r*math.sin(a))
moon2=lambda u,v:moon(1-u,v); sheet('silver',moon2,30,3,.03)
st=[((.115 if k%2==0 else .045)*math.sin(k*.6283),(.115 if k%2==0 else .045)*math.cos(k*.6283)) for k in range(10)]; vs=[(.10,.17,1.52)]+[(.10+x,.205,1.52+z) for x,z in st]; fs=[(0,1+k,1+(k+1)%10) for k in range(10)]
for f in fs: q=(V(vs[f[1]])-V(vs[f[0]])).cross(V(vs[f[2]])-V(vs[f[0]])); f=f if q.y<0 else f[::-1]; put('silver',vs,[f],[[(vs[k][0],vs[k][2]) for k in f]])
box('rock',(0,-.05,.52),(1.35,.55,.16)); [box('rock',(s*.48,-.03,.22),(.26,.44,.46)) for s in(-1,1)]; [snowcap((s*.60,.05,.60),(.13,.18,.03)) for s in(-1,1)]
for x,y,h in((-.50,-.15,.20),(-.38,.02,.13),(-.58,.03,.10),(.50,-.14,.16),(.38,.03,.22),(.56,.05,.11)): log('wax',(x,y,.595),(x,y,.60+h),.030,10,2,.06,cap='wax'); ball('wax',(x,y,.603),(.055,.05,.012),10,4,.3); ball('glow',(x,y,.635+h),(.011,.011,.032),7,6)
for a,r,z,h in((.3,1.45,.06,.15),(1.0,1.5,.06,.11),(2.3,1.5,.06,.16),(2.9,1.45,.06,.12),(3.6,1.5,.06,.14),(5.8,1.5,.06,.13)): x,y=r*math.cos(a),r*math.sin(a)*.9; log('wax',(x,y,z),(x,y,z+.05+h),.036,10,2,.06,cap='wax'); ball('glow',(x,y,z+.087+h),(.011,.011,.032),7,6)
bowl((0,-.08,.60),'silver',.15,.075); [ball('apple',(.06*math.cos(k*1.57),-.08+.06*math.sin(k*1.57),.675),(.043,.043,.04),12,8,.05,.95) for k in range(4)]; cards('lav_t',(-.18,-.22,.60),7,.24,.12,1.35,221,False); loaf((.22,-.20,.645),.4,.75); [lathe('gem',(x,y,.598),[(0,0),(.018,0),(.03,.04),(.024,.08),(0,.12)],6) for x,y in((-.14,.10),(.16,.10))]
[sheet(m,lambda u,v,x0=x0:(x0+.075*(u-.5)+.03*math.sin(v*6+x0*9),.20-.05*math.sin(v*3),2.12-.62*v-.02*abs(u-.5)),3,10,.005) for m,x0 in(('woolblue',-.38),('woolrust',.27))]
# ---- Kaidan's sword stand, for the wall by the fireside chair; back at y=0
grp('sword_stand'); box('logdk',(0,-.16,.04),(1.25,.30,.08)); [box('logdk',(s*.42,-.14,.48),(.07,.10,.82)) for s in(-1,1)]; box('deck',(0,-.10,.50),(.80,.03,.22)); box('deck',(0,-.10,.24),(.80,.025,.06))
def nod(L,sc):   # a long curved blade (or its scabbard), lying along x
    vs=[];n=22
    for i in range(n+1):
        t=i/n; x=-L/2+L*t; z=.085*(4*(t-.5)**2); w=(.022 if not sc else .030)*(1 if t<.93 or sc else max(.02,(1-t)/.07)); d=.006 if not sc else .019
        for a,b_ in((w,0),(0,d),(-w,0),(0,-d)): vs.append((x,b_,z+a))
    fs=[(i*4+j,i*4+4+j,i*4+4+(j+1)%4,i*4+(j+1)%4) for i in range(n) for j in range(4)]; f=fs[0]; q=(V(vs[f[2]])-V(vs[f[0]])).cross(V(vs[f[3]])-V(vs[f[1]])); ou=(V(vs[f[0]])+V(vs[f[2]]))/2-V((vs[f[0]][0],0,.085)); fs=fs if q.dot(ou)>0 else [g[::-1] for g in fs]; put('leather' if sc else 'silver',vs,fs,[[(vs[k][0],(k%4)*.02) for k in g] for g in fs]); e=[vs[k] for k in range(-4,0)]; put('leather' if sc else 'silver',e,[(0,1,2,3),(3,2,1,0)],[[(0,0),(.02,0),(.02,.02),(0,.02)]]*2)
moved(lambda:nod(1.12,False),I,(.14,-.235,.80)); lathe('iron',(0,0,0),[(0,-.006),(.052,-.006),(.052,.006),(0,.006)],18); P_=PIECES['sword_stand','iron'][-1]; P_[0][:]=[(z-.425,-.235+y,.87+x) for x,y,z in P_[0]]; log('woolrust',(-.43,-.235,.872),(-.76,-.235,.945),.019,8,4,.04,cap='woolrust'); ball('copper',(-.77,-.235,.948),(.02,.022,.022),8,6)
moved(lambda:nod(1.16,True),I,(.05,-.235,.52)); [box('copper',(x,-.235,.52+.085*4*((x-.05)/1.16)**2),(.035,.046,.068)) for x in(-.48,.05,.58)]; [box('logdk',(s*.42,-.235,z),(.06,.13,.035)) for s in(-1,1) for z in(.835,.505)]; [box('logdk',(s*.42,-.29,z+.025),(.06,.025,.07)) for s in(-1,1) for z in(.835,.505)]
box('rock',(.25,-.20,.105),(.24,.09,.05),rz(.15)); cush('linen',(-.10,-.19,.10),(.12,.08,.02),rz(.3),.4,.6,n=20,k=6,wr=.01); lathe('clay',(-.36,-.20,.08),[(0,0),(.035,0),(.045,.05),(.02,.08),(.022,.10),(0,.10)],12)
if __name__=='__main__': exec(_main.replace('furn.pkl','yard.pkl').replace("if __name__=='__main__':","if 1:",1))
