# where the furniture goes: piece, (x,y,z) in cabin metres, turn (anticlockwise, radians)
PLACE=[('couch',(2.45,-3.1,0),-1.5708),('stumptable',(-.55,-3.1,.005),.4),('rug_round',(0,2.72,3.1),0),('rug_hearth',(-2.75,-2.05,0),1.5708),('bunkbed',(-8.55,12.02,0),0),('bunkbed',(-4.3,12.02,0),0)]

import math
WOOD,CARPET=500811281,1286705471
def bx(x0,x1,y0,y1,z0,z1): return [(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
def ring(rx,ry,z0,z1,n=12): return [(rx*math.cos(6.28318*i/n),ry*math.sin(6.28318*i/n),z) for i in range(n) for z in(z0,z1)]
# solid shapes for each piece (rugs stay walk-through)
FSOLID={'stumptable':[(WOOD,ring(.76,.69,0,.2)),(WOOD,ring(.82,.74,.2,.46))],
 'couch':[(CARPET,bx(-1.5,1.5,-.5,.2,0,.41)),(CARPET,bx(-1.5,1.5,.2,.5,0,.93)),(WOOD,bx(-1.62,-1.3,-.54,.5,0,.66)),(WOOD,bx(1.3,1.62,-.54,.5,0,.68))],
 'bunkbed':[(CARPET,bx(-1.12,1.12,-.58,.58,0,.46)),(CARPET,bx(-1.12,1.12,-.58,.58,1.30,1.57)),(WOOD,bx(-1.15,-1.0,-.6,.6,0,2.15)),(WOOD,bx(1.0,1.15,-.6,.6,0,2.15)),(WOOD,bx(.5,1.02,-.75,-.6,0,1.8))]}
def turn(P,pos,a): c,s=math.cos(a),math.sin(a); return [(pos[0]+x*c-y*s,pos[1]+x*s+y*c,pos[2]+z) for x,y,z in P]
