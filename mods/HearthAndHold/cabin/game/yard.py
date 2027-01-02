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
# ---- pond, about 7 m across, open water you can swim in; ground is z=0, water at z=WZ, a stony bowl under it and a snowy shore that hides the dug-out ground
from place import PX,PY,er,PWZ,bowl as pbowl,SHORE
grp('frozen_pond'); n=40; rings=[0,.22,.45,.65,.80,.90,.97,1.03,1.08]; at=lambda q,j:(PX*er(6.2831853*j/n)*q*math.cos(6.2831853*j/n),PY*er(6.2831853*j/n)*q*math.sin(6.2831853*j/n))
def skin(m,Q,zf,k0):
    vs=[(*at(q,j),zf(q)+(.05*noise.noise(V((*at(q,j),3.)))if 0<q<1 else 0)) for q in Q for j in range(n)]; put(m,vs,[(i*n+j,i*n+n+j,i*n+n+(j+1)%n,i*n+(j+1)%n) for i in range(len(Q)-1) for j in range(n)],[[(vs[k][0],vs[k][1]) for k in(i*n+j,i*n+n+j,i*n+n+(j+1)%n,i*n+(j+1)%n)] for i in range(len(Q)-1) for j in range(n)],True)
skin('dirt',[.001]+rings[1:],pbowl,0)
vs=[]
for d,z in((0,.0),(.35,.05),(.9,.045),(1.6,.02),(SHORE,-.10)): vs+=[(PX*er(t)*1.05*math.cos(t)+d*math.cos(t),PY*er(t)*1.05*math.sin(t)+d*math.sin(t),z+.02*noise.noise(V((d,t*3,7.)))) for t in[6.2831853*j/n for j in range(n)]]
fs=[(i*n+j,i*n+n+j,i*n+n+(j+1)%n,i*n+(j+1)%n) for i in range(4) for j in range(n)]; put('snow',vs,fs,[[(vs[k][0],vs[k][1]) for k in f] for f in fs],True)
REAL[0]=True; a=0
while a<6.2:
    s=R(.20,.48); c=(PX*er(a)*1.03*math.cos(a),PY*er(a)*1.03*math.sin(a)); z=R(.5,.8)*s; ball('rock',(*c,z*.3),(s*1.05,s*.72,z),9,6,.35,.7,rz(a+1.57)); random.random()<.75 and snowcap((c[0],c[1],z*1.18),(s*.80,s*.55,z*.28),a+1.57); a+=(s*1.55)/(PX*er(a))
REAL[0]=False
for i in range(7): a=R(0,6.28); q=R(.84,.95); ball('pondice',(PX*er(a)*q*math.cos(a),PY*er(a)*q*math.sin(a),PWZ+.006),(R(.25,.6),R(.2,.4),.022),9,4,.3,.5,rz(a))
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
# ---- Val Serano's corner: a pirate lives here
def cutlass():   # lies along x, point to +x
    vs=[];n=18;L=.80
    for i in range(n+1):
        t=i/n; x=L*t; z=.13*t*t; w=(.026+.012*math.sin(math.pi*min(1,t*1.1)))*(1 if t<.85 else max(.03,(1-t)/.15))
        for a,b_ in((w,0),(0,.006),(-w,0),(0,-.006)): vs.append((x,b_,z+a))
    fs=[(i*4+j,i*4+4+j,i*4+4+(j+1)%4,i*4+(j+1)%4) for i in range(n) for j in range(4)]; f=fs[0]; q=(V(vs[f[2]])-V(vs[f[0]])).cross(V(vs[f[3]])-V(vs[f[1]])); ou=(V(vs[f[0]])+V(vs[f[2]]))/2-V((vs[f[0]][0],0,0)); fs=fs if q.dot(ou)>0 else [g[::-1] for g in fs]; put('silver',vs,fs,[[(vs[k][0],(k%4)*.02) for k in g] for g in fs])
    log('leather',(-.005,0,0),(-.14,0,-.012),.017,8,3,.05,cap='leather'); ball('gold',(-.155,0,-.014),(.024,.022,.024),9,7); ball('gold',(0,0,0),(.016,.055,.062),12,8); tube('gold',[(.0,0,-.055),(-.05,0,-.085),(-.11,0,-.075),(-.155,0,-.02)],.009)
grp('ship_wheel'); [(moved(cutlass,ry(-1.5708)@(I if s<0 else rx(math.pi)),(s*.84,-.06,-.36)),[box('iron',(s*.84,-.03,z),(.05,.06,.02)) for z in(-.395,.05)]) for s in(-1,1)]
def wh():
    torus('deck',(0,0,0),.42,.036,n=40,k=10); torus('gold',(0,0,.034),.42,.010,n=40,k=6); torus('logdk',(0,0,0),.20,.018,n=28); lathe('logdk',(0,0,0),[(.0,-.05),(.10,-.05),(.11,0),(.10,.045),(0,.05)],20); lathe('gold',(0,0,.045),[(.07,0),(.055,.02),(.02,.03),(0,.032)],16)
    for i in range(8):
        a=i*.7854; M=rz(a)@ry(1.5708); moved(lambda:lathe('deck',(0,0,0),[(0,.08),(.018,.08),(.022,.16),(.014,.20),(.024,.30),(.018,.40),(.018,.45),(.013,.47),(.026,.52),(.024,.57),(.012,.61),(0,.615)],10),M); ball('gold',(.42*math.cos(a+.39),.42*math.sin(a+.39),.036),(.013,.013,.010),7,5)
moved(wh,SH,(0,-.16,0)); log('iron',(0,0,0),(0,-.13,0),.03,8,1,0)
grp('sea_chest')   # open and spilling over; back at y=0
CW,CD,CH=.50,.30,.40
[box('plank',(0,y,CH/2+.03),(2*CW,.035,CH)) for y in(-.07,-.07-2*CD)]; [box('plank',(s*(CW-.018),-.07-CD,CH/2+.03),(.035,2*CD,CH)) for s in(-1,1)]; box('logdk',(0,-.07-CD,.03),(2*CW+.05,2*CD+.06,.06))
for x in(-.42,.42): [box('iron',(x,y,CH/2+.03),(.06,.012,CH+.01)) for y in(-.048,-.092-2*CD)]
[box('iron',(s*(CW+.003),y,CH/2+.03),(.012,.06,CH+.01)) for s in(-1,1) for y in(-.12,-.62)]; box('gold',(0,-.095-2*CD,.34),(.13,.016,.14)); [torus('strawb',(s*(CW+.02),-.07-CD,.27),.075,.013,ry(1.5708),14,6) for s in(-1,1)]
k=10; RL=CD+.01   # lid, tipped back against the wall
def lid():
    for q_,m in((RL,'plank'),(RL-.03,'logdk')):
        v=[(x,RL-q_*math.cos(math.pi*i/k)-RL,q_*.62*math.sin(math.pi*i/k)) for x in(-CW,CW) for i in range(k+1)]
        for i in range(k): f=(i,i+1,k+2+i,k+1+i); f=f if m=='plank' else f[::-1]; n_=(V(v[f[2]])-V(v[f[0]])).cross(V(v[f[3]])-V(v[f[1]])); out=V((0,-math.cos(math.pi*(i+.5)/k),math.sin(math.pi*(i+.5)/k))); ok=(n_.dot(out)>0)==(m=='plank'); f=f if ok else f[::-1]; put(m,v,[f],[[(v[j][0],(j%(k+1))*.09) for j in f]])
    for s in(-1,1): P=[(s*CW,-RL*math.cos(math.pi*i/k),RL*.62*math.sin(math.pi*i/k)) for i in range(k+1)]; f=tuple(range(k+1)); [put('plank',P,[g],[[(P[i][1],P[i][2]) for i in g]]) for g in(f,f[::-1])]
    [box('iron',(x,-(RL+.006)*math.cos(math.pi*(i+.5)/k),(RL+.006)*.62*math.sin(math.pi*(i+.5)/k)),(.06,.100,.010),rx(math.atan2(.62*math.cos(math.pi*(i+.5)/k),math.sin(math.pi*(i+.5)/k)))) for x in(-.42,.42) for i in range(k)]
moved(lid,rx(-1.72),(0,-.10,CH+.35))
cush('gold',(0,-.07-CD,.305),(.455,.255,.14),I,.45,.9,n=40,k=12,wr=.035)
coin=lambda x,y,z,a,b_:moved(lambda:lathe('gold',(0,0,0),[(0,-.004),(.022,-.004),(.022,.004),(0,.004)],8),rz(a)@rx(b_),(x,y,z))
for i in range(380): x,y=R(-.43,.43),R(-.235,.235); coin(x,y-.37,.335+.125*(1-abs(x/.47)**2.5)*(1-abs(y/.27)**2.5)+R(-.005,.02),R(0,6),R(-.7,.7))
for i in range(24): x,y=R(-.62,.66),R(-1.02,-.74); coin(x,y,.006,R(0,6),R(-.05,.05))
for i in range(4): [coin(.30+.055*(i%2),-.86-.05*(i//2),.006+j*.0085,0,0) for j in range((7,4,5,9)[i])]
for x,y,s in((-.25,-.48,1),(.12,-.32,1.2),(.28,-.50,.9),(-.05,-.55,.8)): lathe('gem',(x,y,.44),[(0,-.02),(.018*s,0),(.028*s,.018),(.018*s,.032),(0,.034)],8)
lathe('silver',(-.16,-.28,.43),[(0,0),(.05,0),(.045,.012),(.012,.03),(.012,.08),(.045,.11),(.055,.17),(.050,.17),(.040,.115),(0,.10)],16); tube('wax',[(.02+.42*t,-.66-.05*math.sin(t*9),(.47+.02*math.sin(t*14)) if t<.7 else .47-(t-.7)*.9) for t in[i/30 for i in range(31)]],.008,6)
def hat(c,a):   # a tricorn
    def f():
        ball('leather',(0,0,.045),(.122,.135,.125),18,10,0,.8)
        def brim(u,v,d=0):   # turned up on three sides
            t=6.2831853*u; up=(.5+.5*math.cos(3*t))**.8; r=.10+(.235*(1-.24*up)+.03*(1-up)-.10)*v**(1+.5*up); return (r*math.cos(t),r*math.sin(t),.022+.125*up*v**1.6-.004*(1-up)*v)
        sheet('leather',brim,72,7,.009)
        tube('gold',[brim(j/72,1) for j in range(73)],.007,6); cards('lav_t',(-.03,.10,.07),5,.24,.11,.55,301,False)
    moved(f,rz(a),c)
grp('rum_barrel'); barrel((0,0,0),.31,.80,'log'); lathe('deck',(0,0,.80),[(0,-.03),(.255,-.03),(.255,.0),(0,.0)],22)
sheet('linen',lambda u,v:(-.20+.40*u,-.17+.30*v,.806+.03*max(0,abs(u-.5)*2-.75)**1.0*4*.5+.002*math.sin(u*20)),16,8,.004); tube('leather',[(-.14,-.10,.811),(-.08,-.02,.811),(-.02,-.06,.811),(.04,.03,.811),(.10,.05,.811)],.0025,4); [box('woolrust',(.10,.05,.812),(.045,.010,.004),rz(a)) for a in(.785,-.785)]
moved(lambda:lathe('gold',(0,0,0),[(0,0),(.020,0),(.020,.10),(.024,.10),(.024,.11),(.025,.11),(.025,.20),(.029,.20),(.029,.21),(.030,.21),(.030,.31),(.034,.31),(.034,.335),(.026,.335),(0,.325)],14),rz(.5)@ry(1.5708),(-.13,-.16,.838))
lathe('gold',(.13,-.06,.812),[(0,0),(.040,0),(.043,.018),(.036,.018),(0,.012)],16); box('woolrust',(.13,-.06,.828),(.055,.007,.003),rz(.7))
lathe('glaze',(-.09,.15,.80),[(0,0),(.052,0),(.056,.03),(.054,.11),(.020,.17),(.018,.23),(.023,.235),(0,.24)],16); log('deck',(-.09,.15,1.03),(-.09,.15,1.06),.014,8,1,0); lathe('gold',(.05,.17,.80),[(0,0),(.035,0),(.01,.02),(.01,.05),(.034,.07),(.036,.115),(.031,.115),(.02,.07),(0,.065)],14); hat((.14,.16,.80),.5) if 0 else None
from mathutils.geometry import tessellate_polygon
def flat2(m,P,y0,y1=None):   # a cut-out shape facing -y, with a thin edge
    y1=y0+.006 if y1 is None else y1; A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))); P=P if A>0 else P[::-1]; n=len(P); T=tessellate_polygon([[V((x,z,0)) for x,z in P]])
    vs=[(x,y0,z) for x,z in P]; fs=[]
    for t in T: t=tuple(t); q=(V(vs[t[1]])-V(vs[t[0]])).cross(V(vs[t[2]])-V(vs[t[0]])); fs.append(t if q.y<0 else t[::-1])
    put(m,vs,fs,[[(vs[k_][0],vs[k_][2]) for k_ in f] for f in fs]); v2=vs+[(x,y1,z) for x,z in P]; fs=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; put(m,v2,fs,[[(k_%n*.02,k_//n*.006) for k_ in f] for f in fs])
def oval(cx,cz,a,b_,n=22,t=0): return [(cx+a*math.cos(6.2831853*i/n)*math.cos(t)-b_*math.sin(6.2831853*i/n)*math.sin(t),cz+a*math.cos(6.2831853*i/n)*math.sin(t)+b_*math.sin(6.2831853*i/n)*math.cos(t)) for i in range(n)]
grp('pirate_flag'); FW,FH=.98,1.22   # top edge at z=0
def fl(u,v): x=-FW+2*FW*u; return (x+.012*math.sin(v*5),.016*math.sin(x*7+v*1.5)*(.4+v)+.01*math.sin(v*6+x*3),-.03-FH*v-.035*math.sin(math.pi*((u*4)%1))*(1-v)**4*-1+(.05*abs(math.sin(u*19))+.035*abs(math.sin(u*47)))*max(0,v-.9)*10*.8)
sheet('blackcloth',fl,64,14,.007); log('logdk',(-1.08,.0,.0),(1.08,.0,.0),.026,10,4); [ball('gold',(s*1.10,0,0),(.045,.045,.045),12,8) for s in(-1,1)]; [torus('strawb',(-FW+.03+i*(2*FW-.06)/8,0,-.005),.036,.007,ry(1.5708),12,5) for i in range(9)]; [tube('strawb',[(s*.80,0,0),(s*.80,.07,.05),(s*.80,.13,.06)],.012) for s in(-1,1)]
yf=-.036; zc=-.43   # skull
sk=[(.20*math.sin(t)*(1+.04*math.cos(2*t)),zc+.205*math.cos(t)) for t in[-2.05+4.10*i/30 for i in range(31)]]; sk+=[(.150,zc-.150),(.118,zc-.165),(.112,zc-.235),(.085,zc-.262),(-.085,zc-.262),(-.112,zc-.235),(-.118,zc-.165),(-.150,zc-.150)]; flat2('silvercloth',sk,yf)
for s in(-1,1): flat2('blackcloth',oval(s*.085,zc-.035,.058,.052,20,s*.25),yf-.004)
for s in(-1,1): flat2('blackcloth',[(s*.005,zc-.085),(s*.030,zc-.140),(s*.008,zc-.132)],yf-.004)
for x in(-.062,-.031,0,.031,.062): flat2('blackcloth',[(x-.0035,zc-.262),(x+.0035,zc-.262),(x+.0035,zc-.190),(x-.0035,zc-.190)],yf-.004)
flat2('blackcloth',[(-.10,zc-.192),(.10,zc-.192),(.10,zc-.186),(-.10,zc-.186)],yf-.004)
for s in(-1,1):   # crossed cutlasses under the skull
    L_=.80; a=.50; ca,sa=math.cos(a),math.sin(a); o=(-s*.37,-1.08); tr=lambda p:(o[0]+s*(p[0]*ca-p[1]*sa),o[1]+p[0]*sa+p[1]*ca); up_=[(L_*i/14,.10*(i/14)**2+.022) for i in range(14)]; lo_=[(L_*i/14,.10*(i/14)**2-.024) for i in range(13)]; y_=yf-.002-.008*(s>0); flat2('silvercloth',[tr(p) for p in up_+[(L_,.105)]+lo_[::-1]],y_); flat2('silvercloth',[tr(p) for p in((-.015,-.075),(.015,-.075),(.015,.065),(-.015,.065))],y_-.003); flat2('silvercloth',[tr(p) for p in((-.15,-.014),(0,-.014),(0,.014),(-.15,.014))],y_); flat2('silvercloth',[tr(p) for p in oval(-.155,0,.022,.022,12)],y_)
n0={k_:len(v_) for k_,v_ in PIECES.items()}
for s in(-1,1): horse((s*.64,yf-.008,-.47),.40,s,.010)
for (g_,m),P in list(PIECES.items()):
    if g_=='pirate_flag' and m in('silver','leather'): PIECES.setdefault((g_,'silvercloth' if m=='silver' else 'woolrust'),[]).extend(P); del PIECES[g_,m]
# hammock: hangs between two posts about 2 m apart (posts at x=-1.23 and +1.17), lowest point near z=.6
grp('hammock'); HL=.80
def hm(u,v): t=2*u-1; s=1-t*t; w=.10+.36*s**.7; q=2*v-1; return (HL*t,w*q,.60+.50*abs(t)**1.8+.20*q*q*(.35+.65*s)+.006*math.sin(u*40)*(1-s))
for k in range(11): sheet(('linen','woolblue','linen','woolrust')[k%4],lambda u,v,k=k:hm(u,(k+v)/11),26,2,.009)
for s in(-1,1):
    K_=(s*.97,0,1.24); [tube('strawb',[hm(.5+.5*s,i/8),tuple((V(hm(.5+.5*s,i/8))*.45+V(K_)*.55)+V((0,0,-.008))),K_],.006,5) for i in range(9)]; tube('strawb',[K_,(s*1.02,0,1.34),(s*1.06,0,1.44)],.018); torus('iron',(K_[0]+s*.012,0,K_[2]+.015),.030,.007,SH,14,6); log('deck',(s*.875,-.20,1.13),(s*.875,.20,1.13),.016,8,2)
for x,r in((-1.23,.235),(1.17,.175)): [torus('strawb',(x,0,1.42+j*.034),r,.017,n=26,k=6) for j in range(3)]
cush('woolrust',(-.50,0,.86),(.13,.20,.055),ry(.62),.7,.55,n=28,k=10,wr=.01); cush('knit',(-.44,.03,.90),(.10,.15,.045),ry(.55)@rz(.2),.8,.55,n=24,k=10,wr=.01)
def bl(u,v): X=.50+.38*u; p=V(hm(X,min(1,max(0,-.0+v*1.0)))); q=(v-.5)*2; return tuple(p+V((0,0,.035+.012*math.sin(u*9+v*5)))) if v<.90 else (p.x,p.y+(v-.90)*.6,p.z+.035-(v-.90)*2.6)
for k in range(8): sheet(('woolblue','linen')[k%2],lambda u,v,k=k:bl((k+u)/8,v),2,20,.010)
# parrot on a perch; looks towards -y
grp('parrot'); lathe('logdk',(0,0,0),[(.21,0),(.21,.03),(.17,.05),(.05,.07),(.032,.12),(.026,.60),(.036,.64),(.026,.68),(.024,1.16),(0,1.17)],18); log('log',(-.27,0,1.17),(.27,0,1.17),.022,10,4,.05); [(torus('iron',(s*.29,0,1.19),.050,.005,n=18,k=5),lathe('copper',(s*.29,0,1.13),[(0,0),(.030,.005),(.050,.06),(.044,.06),(.026,.014),(0,.012)],16)) for s in(-1,1)]; [ball('straw' if i%2 else 'woolrust',(.29+R(-.025,.025),R(-.025,.025),1.165),(.010,.008,.006),6,4) for i in range(14)]
TB=rx(-.30)   # body leans back a little
cush('featred',(0,.020,1.335),(.064,.070,.125),TB,.95,.9,n=24,k=16,wr=.003); ball('featred',(0,-.012,1.455),(.050,.052,.055),18,12); ball('featred',(0,-.026,1.492),(.050,.056,.047),20,14)
for s in(-1,1):
    ball('linen',(s*.030,-.050,1.487),(.023,.028,.024),12,8); ball('featgold',(s*.0475,-.055,1.497),(.0075,.009,.009),9,7); ball('soot',(s*.0515,-.056,1.497),(.0048,.006,.006),8,6)
bk=[(0,-.066,1.499),(0,-.090,1.500),(0,-.108,1.489),(0,-.117,1.470),(0,-.115,1.450)]; rs_=(.024,.021,.0155,.009,.002); [log('wax',bk[i],bk[i+1],rs_[i],10,1,0,rs_[i+1],cap='wax') for i in range(4)]; [ball('wax',bk[i],(rs_[i],)*3,10,7) for i in(1,2,3)]; log('soot',(0,-.066,1.474),(0,-.104,1.462),.017,9,1,0,.006,cap='soot')
def feat(m,a,b_,w,th=.005,roll=0):   # one long feather from a to b
    a,b_=V(a),V(b_); d=b_-a; q=d.to_track_quat('Z','Y').to_matrix()@rz(roll); moved(lambda:ball(m,(0,0,0),(w,th,d.length/2),8,10),q,(a+b_)/2)
def plume(c,r,M,rows,n,l,w,keep=lambda p:True):   # small overlapping feathers all over a rounded shape
    for i in range(rows):
        t=1.25-2.35*i/(rows-1); k_=max(5,round(n*math.cos(t)**.7))
        for j in range(k_):
            a_=6.2831853*(j+.5*(i%2))/k_; e_=lambda q:V((r[0]*math.cos(q)*math.cos(a_),r[1]*math.cos(q)*math.sin(a_),r[2]*math.sin(q))); p=e_(t)
            if not keep(p): continue
            no=V((p.x/r[0]**2,p.y/r[1]**2,p.z/r[2]**2)).normalized(); dn=e_(t-.08)-p; dn=(dn-no*dn.dot(no)).normalized(); dn=(dn+no*.10+V((R(-.06,.06),R(-.06,.06),0))).normalized(); sd=no.cross(dn).normalized(); nn_=dn.cross(sd); B_=Matrix((sd,nn_,dn)).transposed()
            moved(lambda:ball('featred',(0,0,0),(w,.0035,l/2),6,6),M@B_,V(c)+M@(p+dn*l*.32+no*.001))
plume((0,.020,1.335),(.064,.070,.125),TB,11,15,.046,.0125); plume((0,-.012,1.455),(.050,.052,.055),I,6,13,.034,.0105); plume((0,-.026,1.492),(.050,.056,.047),I,6,13,.022,.0085,lambda p:p.y>-.018 or (p.z>.030 and p.y>-.04))
for s in(-1,1):   # folded wings: red shoulder, gold band, blue flight feathers
    cush('featred',(s*.056,.022,1.378),(.018,.050,.070),TB@ry(s*-.10),.95,.9,n=18,k=10,wr=.002); plume((s*.056,.022,1.378),(.018,.050,.070),TB@ry(s*-.10),8,13,.036,.0105,lambda p,s=s:p.x*s>-.004)
    for i in range(6): y=-.022+i*.018; feat('featgold',(s*.069,y+.006,1.385-.004*i),(s*.066,y+.040,1.275-.006*i),.0135,.0065,1.57)
    for i in range(7): y=-.006+i*.0155; feat('featblue',(s*.064,y+.018,1.325-.005*i),(s*(.050-.004*i),y+.070+.006*i,1.175-.016*i),.0125,.0055,1.57)
    for i in range(3): feat('featblue',(s*.022*(i*.5+.3),.060,1.27),(s*.016*(i*.6+.3),.150+.008*i,.98-.0*i),.013,.005)
for x,L_ in((0,.50),(-.014,.44),(.014,.44),(-.026,.36),(.026,.36)): feat('featred',(x,.055,1.26),(x*1.1,.055+.28*L_+.015,1.26-L_),.014,.005)
for s in(-1,1): log('featred',(s*.028,.010,1.235),(s*.028,-.002,1.196),.019,8,1,0,.011,cap='featred'); [tube('soot',[(s*.028+k_*.010,.004,1.200),(s*.028+k_*.013,-.020,1.197),(s*.028+k_*.014,-.030,1.180)],.0055,5) for k_ in(-1,0,1)]; tube('soot',[(s*.028,.004,1.200),(s*.028,.024,1.190)],.0055,5)
tube('gold',[(.028+.016*math.cos(t),.004+.016*math.sin(t),1.207) for t in[6.2831853*i/12 for i in range(13)]],.0035,5)
grp('pirate_hat'); hat((0,0,0),0)
grp('anchor'); tube('iron',[(0,0,.14),(0,-.0,1.10)],.032,8); torus('iron',(0,0,1.18),.075,.016,SH,18,7); log('deck',(-.30,0,.98),(.30,0,.98),.035,10,3,.02); tube('iron',[(.38*math.sin(t),0,.50-.40*math.cos(t)) for t in[-1.15+2.3*i/16 for i in range(17)]],.030,8)
for s in(-1,1): moved(lambda:lathe('iron',(0,0,0),[(0,-.03),(.075,-.02),(.060,.06),(0,.17)],4),Matrix(((1,0,0),(0,.45,0),(0,0,1))),(s*.345,0,.335))
tube('strawb',[(.05*math.cos(i*.6)+.0,.05*math.sin(i*.6),.60+i*.014) for i in range(24)],.014); [torus('strawb',(.46,-.10,.022+.036*k),.20-.006*k,.020,n=30,k=7) for k in range(5)]; tube('strawb',[(.05,-.05,.60),(.16,-.12,.35),(.28,-.16,.19)],.016)
grp('ship_bottle'); [box('logdk',(s*.13,0,.035),(.03,.13,.07)) for s in(-1,1)]; box('logdk',(0,0,.012),(.34,.14,.024)); moved(lambda:lathe('glass',(0,0,0),[(0,-.21),(.085,-.20),(.098,-.17),(.098,.12),(.035,.20),(.028,.28),(.034,.285),(.030,.29),(0,.29)],22),ry(1.5708),(0,0,.155)); log('deck',(.27,0,.155),(.31,0,.155),.026,10,1,0)
sheet('woolblue',lambda u,v:(-.17+.28*u,-.055+.11*v,.100+.006*math.sin(u*18)*math.cos(v*9)),16,8,.004)
vs=[];n=10
for i in range(n+1):
    t=i/n; x=-.10+.19*t; w=.026*(1-(2*t-1.0)**2*(.25 if t<.5 else 1))+.001; zt=.138+.016*(2*t-1)**2; vs+=[(x,-w,zt),(x,0,.104),(x,w,zt)]
fs=[(i*3+j,i*3+3+j,i*3+4+j,i*3+1+j) for i in range(n) for j in(0,1)]; [put('deck',vs,[g for g in(f,f[::-1])],[[(vs[k_][0]*3,vs[k_][2]*3) for k_ in g] for g in(f,f[::-1])]) for f in fs]
for x,h_,w in((-.055,.085,.034),(.0,.105,.042),(.05,.085,.034)):
    log('logdk',(x,0,.13),(x,0,.135+h_),.0022,5,1,0)
    for z0,z1,q in((.145,.145+h_*.45,1),(.150+h_*.48,.135+h_*.92,.75)): sheet('linen',lambda u,v:(x+(u-.5)*2*w*q*.80+.012*math.sin(math.pi*v)*.6,(u-.5)*2*w*q*.6-.012*math.sin(math.pi*v)*.8,z0+(z1-z0)*v),6,5,.001)
log('logdk',(.085,0,.145),(.135,0,.165),.002,5,1,0); box('soot',(.0,-.008,.243),(.001,.018,.010)) if 0 else None
# ---- Honey the cat: tower by the window, supper mat, toys, and her own little cabin upstairs
LET={'H':[[(0,0),(0,1)],[(.6,0),(.6,1)],[(0,.5),(.6,.5)]],'O':[[(.33+.33*math.cos(6.2831853*i/16),.5+.5*math.sin(6.2831853*i/16)) for i in range(17)]],'N':[[(0,0),(0,1),(.6,0),(.6,1)]],'E':[[(.55,0),(0,0),(0,1),(.55,1)],[(0,.5),(.45,.5)]],'Y':[[(0,1),(.3,.5),(.6,1)],[(.3,.5),(.3,0)]]}
def letters(t,c,h,m='gold',r=None):   # upright writing facing -y, centred on c
    w=h*.92; x=c[0]-(len(t)*w-.30*h)/2
    for ch in t: [tube(m,[(x+p[0]*h,c[1],c[2]+(p[1]-.5)*h) for p in L_],r or h*.085,6) for L_ in LET[ch]]; x+=w
def paw(c,s,m='gold'): moved(lambda:(ball(m,(0,0,-.25*s),(.42*s,.10*s,.34*s),12,8),[ball(m,(x*s,0,z*s),(.15*s,.09*s,.19*s),9,7) for x,z in((-.48,.20),(-.17,.46),(.17,.46),(.48,.20))]),I,c)
def mouse(c,a=0,m='linen'): moved(lambda:(cush(m,(0,0,.022),(.045,.024,.022),I,.95,.85,n=16,k=8,wr=.002),[ball('woolrust',(.026,s*.014,.042),(.005,.010,.011),8,6) for s in(-1,1)],[ball('soot',(.038,s*.009,.028),(.0035,)*3,6,5) for s in(-1,1)],ball('woolrust',(.046,0,.022),(.005,)*3,6,5),tube('woolrust',[(-.04,0,.018),(-.07,.012,.010),(-.10,-.004,.006),(-.13,.012,.005)],.003,5)),rz(a),c)
def yarn(c,r,m): ball(m,c,(r,r,r),16,11); [torus(m,c,r*1.01,r*.07,rz(R(0,3))@rx(R(0,3)),22,5) for i in range(11)]; tube(m,[(c[0]+r*.7,c[1],c[2]-r*.9),(c[0]+r*1.6,c[1]+r*.6,c[2]-r*.95),(c[0]+r*2.2,c[1]-r*.4,c[2]-r*.95),(c[0]+r*3,c[1]+r*.3,c[2]-r*.95)],r*.07,5)
grp('honey_toys'); yarn((.20,-.10,.175),.060,'woolrust'); mouse((-.12,-.16,.125),.7); yarn((.60,.22,.05),.050,'woolblue'); mouse((.58,-.10,0),2.2,'knit')
grp('honey_tower'); box('logdk',(0,0,.03),(.54,.44,.06)); log('log',(0,.05,.05),(0,.05,1.60),.065,12,5,.05); [torus('strawb',(0,.05,.10+i*.021),.072,.0125,n=18,k=5) for i in range(20)]; [torus('strawb',(0,.05,.98+i*.021),.070,.0125,n=18,k=5) for i in range(14)]
for x,y,z,r,m in((.12,-.03,.56,.175,'woolblue'),(-.12,-.03,.94,.170,'woolrust')): lathe('deck',(x,y,z),[(0,0),(r-.01,0),(r,.012),(r-.01,.026),(0,.026)],24); cush(m,(x,y,z+.040),(r-.015,r-.015,.020),I,1,.6,n=26,k=6,wr=.003); log('logdk',(0,.05,z-.16),(x*1.0,y,z),.022,8,2)
[tube('straw',[(r_*math.cos(6.2831853*i/26),.0+r_*math.sin(6.2831853*i/26),z) for i in range(27)],.019,7) for z,r_ in((1.625,.185),(1.655,.200),(1.685,.208),(1.712,.208))]; lathe('deck',(0,0,1.595),[(0,0),(.19,0),(.19,.02),(0,.02)],22); cush('linen',(0,0,1.645),(.175,.175,.035),I,1,.6,n=26,k=8,wr=.004); fur('furcream',lambda a,b:((a,b,1.672+.25*(a*a+b*b)),(0,0,1)),.155,.155,.045,1,.03,seg=26,seed=401)
tube('strawb',[(-.19,-.13,.94),(-.19,-.135,.80),(-.19,-.13,.70)],.003,5); moved(lambda:mouse((-.0,0,0)),ry(1.3),(-.20,-.13,.655)); box('deck',(0,-.222,.055),(.34,.016,.10)); letters('HONEY',(0,-.234,.055),.058)
grp('honey_supper'); box('woolblue',(0,0,.005),(.52,.28,.010)); [box('linen',(0,s*.118,.0065),(.50,.014,.010)) for s in(-1,1)]
for x in(-.125,.125): lathe('glaze',(x,0,.010),[(0,0),(.095,0),(.085,.050),(.078,.050),(.070,.016),(0,.014)],22)
lathe('wax',(-.125,0,.046),[(.077,0),(0,.001)],20)
for dx,dy,a in((-.012,.018,.5),(.016,-.02,-.3)): moved(lambda:(cush('silver',(0,0,0),(.058,.019,.015),I,.95,.9,n=16,k=8,wr=.001),[flat_ for flat_ in()],moved(lambda:lathe('silver',(0,0,0),[(.004,0),(.026,.032)],4),Matrix(((0,0,-1),(1,0,0),(0,.22,0))),(-.050,0,0)),[ball('soot',(.043,s*.010,.008),(.0035,)*3,6,5) for s in(-1,1)]),rz(a),(.125+dx,dy,.050+.014*(a<0)))
box('deck',(0,.165,.055),(.30,.018,.11)); letters('HONEY',(0,.152,.055),.055)
grp('honey_cabin')   # a tiny copy of the real cabin: A-frame, logs, warm inside
CW_,CH_,CDp=.42,.78,.62; sl=math.atan2(CH_,CW_); box('deck',(0,0,.02),(2*CW_+.10,CDp+.12,.04))
LS=math.hypot(CW_+.04,CH_)
for s in(-1,1):
    for i in range(8): t=(i+.5)/8; c=V((s*(CW_+.04)*(1-t),0,.04+(CH_+.05)*t)); box('logdk' if i%2 else 'plank',c+V((s*.012,0,.008)),(LS/8+.018,CDp+.10,.016),ry(s*(sl))) 
    log('log',(s*(CW_+.06),-CDp/2-.03,.03),(-s*.045,-CDp/2-.03,CH_+.14),.024,10,3); log('log',(s*(CW_+.06),CDp/2+.03,.03),(-s*.045,CDp/2+.03,CH_+.14),.024,10,3); ball('snow',(s*.115,0,CH_-.10),(.105,CDp/2+.05,.022),14,5,.25,1,ry(s*sl))
ball('snow',(0,0,CH_+.085),(.055,CDp/2+.08,.030),12,5,.2)
hw=lambda z:(CW_)*(1-z/(CH_+.02))
for z in np.arange(.07,CH_-.04,.058): w=hw(z); log('log',(-w,CDp/2-.01,z),(w,CDp/2-.01,z),.030,8,2,.03)   # back wall
for z in np.arange(.07,CH_-.04,.058):   # front wall with a round-topped doorway
    w=hw(z); d=.165 if z<.34 else .165*math.sqrt(max(0,1-((z-.34)/.13)**2)) if z<.47 else 0
    if d>0 and w>d+.02: [log('log',(s*d,-CDp/2+.02,z),(s*w,-CDp/2+.02,z),.030,8,1,.03) for s in(-1,1)]
    elif d==0: log('log',(-w,-CDp/2+.02,z),(w,-CDp/2+.02,z),.030,8,2,.03)
tube('deck',[(-.175,-CDp/2-.012,.05),(-.175,-CDp/2-.012,.34)]+[(-.175*math.cos(t),-CDp/2-.012,.34+.145*math.sin(t)) for t in[math.pi*i/12 for i in range(1,12)]]+[(.175,-CDp/2-.012,.34),(.175,-CDp/2-.012,.05)],.014,8)
paw((0,-CDp/2-.022,.60),.055); cush('woolblue',(0,0,.085),(.30,.27,.045),I,.5,.6,n=34,k=8,wr=.006,pipe='linen'); fur('furcream',lambda a,b:((a,b,.128),(0,0,1)),.24,.22,.05,.9,.04,seg=32,seed=411)
for s in(-1,1): log('logdk',(s*.30,-CDp/2-.055,.04),(s*.30,-CDp/2-.055,.19),.011,7,1)
box('deck',(.0+.0,-CDp/2-.065,.105) if 0 else (0,-CDp/2-.052,.020),(.66,.03,.065)); letters('HONEY',(0,-CDp/2-.071,.020),.044)
lathe('iron',(.36,-CDp/2-.085,.0),[(0,0),(.035,0),(.03,.010),(0,.010)],12); log('wax',(.36,-CDp/2-.085,.01),(.36,-CDp/2-.085,.075),.018,9,1,.05,cap='wax'); ball('glow',(.36,-CDp/2-.085,.103),(.008,.008,.022),7,6)
grp('honey_steps')   # three soft steps, climbing towards -x
for i,h_ in enumerate((.15,.30,.44)): x=.22-.22*i; box('logdk',(x,0,h_/2-.01),(.21,.44,h_-.02)); cush(('woolblue','linen','woolrust')[i],(x,0,h_),(.105,.215,.022),I,.2,.5,n=26,k=6,wr=.003)
paw((.22,-.224,.070),.032); paw((0,-.224,.18),.045); yarn((.40,-.14,.042),.042,'woolrust'); mouse((.44,.14,0),-1)
if __name__=='__main__': exec(_main.replace('furn.pkl','yard.pkl').replace("if __name__=='__main__':","if 1:",1))
