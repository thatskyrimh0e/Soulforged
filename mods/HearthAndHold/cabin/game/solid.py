# The solid (walk-into-able) version of the cabin, in metres, as simple convex blocks: {piece:[(material,[points])]}
import math
WOOD,STONE,STAIR,SNOWM=500811281,3741512247,1461712277,398949039
C={}
def hull(g,m,P): C.setdefault(g,[]).append((m,[tuple(map(float,p)) for p in P]))
def b(g,m,x0,x1,y0,y1,z0,z1): hull(g,m,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)])
W,H,S,LZ,LY=5.2,10.5,1.25,3.1,1.2; roof=lambda x:H-S*abs(x)
b('floor',WOOD,-5.5,5.5,-7.2,7.35,-.6,0); b('floor',STONE,-5.18,2.74,2.75,6.9,-.3,.02)
for s in(-1,1): b('walls',WOOD,*sorted((s*5.12,s*5.55)),-7.2,7.2,-.6,4.1)
F=-7.2,-6.85; K=6.85,7.25
for x in((-5.4,-.7),(.7,5.4)): b('ends',WOOD,*x,*F,-.6,3.7)
b('ends',WOOD,-.72,.72,*F,2.33,3.7); hull('ends',WOOD,[(x,y,z) for y in F for x,z in((-5.4,3.6),(5.4,3.6),(0,10.4))])
b('ends',WOOD,-5.5,-5.0,*K,-.6,4.1); b('ends',WOOD,-4.05,5.4,*K,-.6,4.1); b('ends',WOOD,-5.02,-4.03,*K,2.17,4.1); hull('ends',WOOD,[(x,y,z) for y in K for x,z in((-5.2,4),(5.2,4),(0,10.4))])
for s in(-1,1): hull('roof',WOOD,[(s*x,y,roof(x)+d) for x in(0,7.05) for y in(-8.7,7.7) for d in(0,.45)])
b('loft',WOOD,-5.2,3.62,1.05,7,2.85,LZ); b('loft',WOOD,3.6,5.2,2.1,7,2.85,LZ)
r,h=.295,LZ/16; y0=-2.3
hull('loft',STAIR,[(x,y,z) for x in(3.62,5.15) for y,z in((y0-r,0),(y0+15*r,LZ),(y0+15*r,LZ-.3),(y0+.4,0))])
def rail(x0,y0_,z0,x1,y1,z1,t=.08):
    d=math.hypot(x1-x0,y1-y0_); nx,ny=(y1-y0_)/d*t,-(x1-x0)/d*t; hull('loft',WOOD,[(x+s*nx,y+s*ny,z+k) for x,y,z in((x0,y0_,z0),(x1,y1,z1)) for s in(-1,1) for k in(0,1.08)])
rail(-5.2,LY,LZ,3.62,LY,LZ); rail(3.62,LY,LZ,3.62,2.3,LZ); rail(3.62,-2.35,.15,3.62,1.2,2.35)
for x,y,w,t in((-3.9,LY,.22,8),(3.62,LY,.22,6),(-1.5,LY,.16,2.95),(1.15,LY,.16,2.95),(3.64,-2.35,.14,1.35)): b('loft',WOOD,x-w,x+w,y-w,y+w,0,t)
fy=-2.05
b('hearth',STONE,-5.25,-4.62,fy-1.42,fy+1.42,0,6.2); b('hearth',WOOD,-5.2,-4.03,fy-1.52,fy+1.52,0,.47); b('hearth',WOOD,-5.2,-4.3,fy-1.55,fy+1.55,1.95,2.15); b('hearth',STONE,-7.2,-5.6,fy-.85,fy+.85,-1.3,10.95)
b('deck',WOOD,-6.33,6.33,-11.25,-7,-.5,-.02); hull('deck',STAIR,[(x,y,z) for x in(-1.3,1.3) for y,z in((-11.2,-.02),(-12.2,-.5),(-11.2,-.5))])
for s in(-1,1): b('deck',WOOD,s*5.35-.16,s*5.35+.16,-8.66,-8.34,-.1,3.7)
X0,X1,Xb,Y0,Y1=-9.9,-2.1,-14.2,7.35,12.9; YM=(Y0+Y1)/2; rr=lambda y:2.75+.85*((Y1-Y0)/2-abs(y-YM))
b('wingfloor',WOOD,-10.0,-1.95,7.2,13.05,-.5,0)
for a in((-14.35,-9.95,7.2,9.0),(-14.35,-9.95,12.0,13.05),(-14.35,-13.6,9,12),(-10.8,-9.95,9,12)): b('wingfloor',STONE,*a,-.5,0)
b('wingfloor',STONE,-13.7,-10.7,8.9,12.1,-1.5,-1.02)
Y=(7.17,7.52)
b('wing',WOOD,-14.4,-5.0,*Y,-.5,2.9); b('wing',WOOD,-4.05,-1.95,*Y,-.5,2.9); b('wing',WOOD,-5.02,-4.03,*Y,2.17,2.9); b('wing',WOOD,-14.4,-1.95,12.74,13.08,-.5,2.9)
for x in(X1,Xb): b('wing',WOOD,x-.16,x+.16,7.2,13.05,-.5,2.9)
b('wing',WOOD,X0-.16,X0+.16,7.2,7.76,-.1,2.9); b('wing',WOOD,X0-.16,X0+.16,8.6,13,-.1,2.9); b('wing',WOOD,X0-.16,X0+.16,7.7,8.65,2.17,2.9)
for x in(X0,X1,Xb): hull('wing',WOOD,[(x+d,y,z) for d in(-.08,.08) for y,z in((Y0,2.85),(Y1,2.85),(YM,rr(YM)))])
for s in(-1,1): hull('wing',WOOD,[(x,YM+s*q,2.75+.85*(2.775-q)+d) for x in(-14.5,-1.85) for q in(0,3.2) for d in(0,.35)])
b('winghearth',STONE,-9.95,-9.2,YM-1.05,YM+1.05,0,4.5)
for i in range(4): b('bath',STAIR,-12.75,-11.65,9.02,9.43+i*.3,-1.3,-.02-i*.25)
b('bath',STONE,-13.73,-13.11,9.75,11.25,-1.1,-.60); b('bath',STONE,-12.95,-11.45,11.48,12.08,-1.1,-.60)
for i in range(14): a=[6.2832*(i+k)/14 for k in(0,1)]; hull('bath',STONE,[(-12.2+q*math.cos(t),10.5+q*1.03*math.sin(t),z) for t in a for q in(1.33,1.7) for z in(-1.2,.22)])
b('footing',STONE,-5.5,5.5,-7.1,7.2,-1.3,-.5); b('footing',STONE,-14.3,-2,7.2,13,-1.3,-.5)

G=-.45; sx0,sx1,sy0,sy1=10.,19.6,-3.2,2.4; sw=3.2; SH=3.0; SM=-.4
b('stable',SNOWM,9.7,19.9,-4,2.9,-.9,G+.02); b('stable',WOOD,sx0-.2,sx1+.2,sy1-.17,sy1+.17,-.5,SH+.1)
for x in(sx0,sx1): b('stable',WOOD,x-.17,x+.17,sy0,sy1,-.5,SH+.1); hull('stable',WOOD,[(x+d,y,z) for d in(-.06,.06) for y,z in((sy0,SH),(sy1,SH),(SM,SH+2.6))])
for x in(sx0+sw,sx0+2*sw): b('stable',WOOD,x-.1,x+.1,sy0,sy1,-.5,G+1.6)
for k in range(4): b('stable',WOOD,sx0+k*sw-.2,sx0+k*sw+.2,sy0-.2,sy0+.2,-.5,SH)
for k in(0,2): b('stable',WOOD,sx0+k*sw+.2,sx0+(k+1)*sw-.2,sy0-.08,sy0+.05,-.5,G+1.27)
a=-1.25; n=(-math.sin(a)*.06,math.cos(a)*.06); hull('stable',WOOD,[(sx0+sw+.25+t*math.cos(a)+q*n[0],sy0+t*math.sin(a)+q*n[1],z) for t in(0,2.7) for q in(-1,1) for z in(G,G+1.27)])
for k in range(3): c=sx0+(k+.5)*sw; b('stable',WOOD,c-1,c+1,sy1-.72,sy1-.2,G+1,G+1.37)
for s in(-1,1): hull('stable',WOOD,[(x,SM+s*q,SH+.95*(2.8-q)+d) for x in(9.4,20.2) for q in(0,3.35) for d in(0,.25)])
b('stable',WOOD,7.4,9.6,-2.6,-1.45,-.6,G+.45); b('stable',WOOD,16.9,18.9,-5.65,-4.95,-.6,G+.62); b('stable',WOOD,12.1,13.1,-4.75,-4.25,-.6,G+1.1)
for x,y in((10,-3.9),(19.3,-3.95),(18.7,-4.1)): b('stable',WOOD,x-.27,x+.27,y-.27,y+.27,-.6,G+.8)
for L in(((19.9,-3.4),(20.3,-9.2),(14.9,-9.6)),((12.5,-9.6),(9.6,-9.3),(9.3,-4.3))):
    for (x0,y0),(x1,y1) in zip(L,L[1:]): d=math.hypot(x1-x0,y1-y0); nx,ny=(y1-y0)/d*.08,-(x1-x0)/d*.08; hull('fence',WOOD,[(x+q*nx,y+q*ny,z) for x,y in((x0,y0),(x1,y1)) for q in(-1,1) for z in(-.6,G+1.25)])
