# where the furniture goes: piece, (x,y,z) in cabin metres, turn (anticlockwise, radians)
PLACE=[('couch',(2.45,-3.1,0),-1.5708),('stumptable',(-.55,-3.1,.005),.4),('rug_round',(0,2.72,3.1),0),('rug_hearth',(-2.75,-2.05,0),1.5708),('loftbed',(0,5.3,3.1),0),('frontdoor',(-.60,-6.84,.01),1.85),('bunkbed',(-8.55,12.02,0),0),('bunkbed',(-4.3,12.02,0),0)]

import math
WOOD,CARPET=500811281,1286705471
def bx(x0,x1,y0,y1,z0,z1): return [(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
def ring(rx,ry,z0,z1,n=12): return [(rx*math.cos(6.28318*i/n),ry*math.sin(6.28318*i/n),z) for i in range(n) for z in(z0,z1)]
# solid shapes for each piece (rugs stay walk-through)
FSOLID={'loftbed':[(CARPET,bx(-1.1,1.1,-1.2,1.1,0,.5)),(WOOD,bx(-1.25,1.25,1.08,1.32,0,1.38)),(WOOD,bx(-1.25,1.25,-1.33,-1.12,0,.62))],'frontdoor':[(WOOD,bx(0,1.17,-.05,.06,0,2.3))],
 'stumptable':[(WOOD,ring(.76,.69,0,.2)),(WOOD,ring(.82,.74,.2,.46))],
 'couch':[(CARPET,bx(-1.5,1.5,-.5,.2,0,.41)),(CARPET,bx(-1.5,1.5,.2,.5,0,.93)),(WOOD,bx(-1.62,-1.3,-.54,.5,0,.66)),(WOOD,bx(1.3,1.62,-.54,.5,0,.68))],
 'bunkbed':[(CARPET,bx(-1.12,1.12,-.58,.58,0,.46)),(CARPET,bx(-1.12,1.12,-.58,.58,1.30,1.57)),(WOOD,bx(-1.15,-1.0,-.6,.6,0,2.15)),(WOOD,bx(1.0,1.15,-.6,.6,0,2.15)),(WOOD,bx(.5,1.02,-.75,-.6,0,1.8))]}
for g,s in(('gate_left',1),('gate_right',-1)): FSOLID[g]=[(WOOD,bx(*sorted((0,s*1.58)),-.05,.05,0,2.2))]
FSOLID['gate_pillar']=[(3741512247,bx(-.47,.47,-.47,.47,0,2.35))]; FSOLID['yard_wall']=[(3741512247,bx(-1.75,1.75,-.28,.28,-.3,1.25))]
_g=-.45+.76; PLACE+=[('horse_banner',(-4.50,-2.05,4.55),1.5708),('stall_plaque',(11.6,-3.285,_g),0),('stall_plaque',(18.0,-3.285,_g),0),('stall_plaque',(13.45+1.35*math.cos(-1.25)+.085*math.sin(-1.25),-3.2+1.35*math.sin(-1.25)-.085*math.cos(-1.25),_g),-1.25)]
PLACE+=[('bath_water',(-12.2,10.5,.06),0),('bath_steam',(-12.2,10.5,.06),0),('bath_candles',(-12.2,10.5,0),0),('bath_bench',(-10.32,12.05,0),0),('bath_bucket',(-10.45,11.2,0),.5)]
FSOLID['bath_bench']=[(WOOD,bx(-.2,.2,-.5,.5,0,.55))]; FSOLID['bath_bucket']=[(WOOD,ring(.17,.17,0,.3,8))]
PLACE+=[('kitchen_hearth',(3.25,6.82,0),0),('kitchen_table',(-1.35,4.0,.02),0),('kitchen_bench',(-1.35,3.25,.02),0),('kitchen_bench',(-1.35,4.75,.02),0),('kitchen_rack',(.15,6.25,2.47),0),('kitchen_shelves',(-2.6,6.83,1.50),0)]
FSOLID['kitchen_hearth']=[(3741512247,bx(-.9,.9,-.86,0,0,2.95)),(3741512247,bx(-.9,.9,-1.0,-.8,0,.11))]; FSOLID['kitchen_table']=[(WOOD,bx(-1.08,1.08,-.5,.5,0,.73))]; FSOLID['kitchen_bench']=[(WOOD,bx(-.88,.88,-.17,.17,0,.4))]; FSOLID['kitchen_shelves']=[(WOOD,bx(-1.05,1.05,-.29,0,-.02,.03)),(WOOD,bx(-1.05,1.05,-.29,0,.38,.43))]
_f=(-4.9,-15.4); PLACE+=[('fire_pit',(*_f,-.45),0)]+[(('log_seat','log_seat_grey')[i%2],(_f[0]+2.05*math.cos(a),_f[1]+2.05*math.sin(a),-.45),a+1.5708) for i,a in enumerate((.35,1.75,3.1,4.5))]
PLACE+=[('window_seat',(2.85,-6.80,0),0),('bookcase',(4.98,-5.55,0),-1.5708),('armchair',(-3.25,-5.15,0),2.6),('armchair',(-3.35,.15,0),.55),('pet_bed',(-4.25,-4.02,0),.9),('music',(4.98,-4.38,0),-1.5708)]
FSOLID.update({'fire_pit':[(3741512247,ring(1.1,1.1,0,.5))],'log_seat':[(WOOD,bx(-.97,.97,-.2,.2,0,.47))],'log_seat_grey':[(WOOD,bx(-.82,.82,-.2,.2,0,.45))],'window_seat':[(CARPET,bx(-1.22,1.22,0,.7,0,.45))],'bookcase':[(WOOD,bx(-.78,.78,-.34,0,0,2.1))],'armchair':[(CARPET,bx(-.58,.58,-.5,.25,0,.41)),(CARPET,bx(-.58,.58,.2,.53,0,1.05)),(WOOD,bx(-.58,-.43,-.55,.5,0,.64)),(WOOD,bx(.43,.58,-.55,.5,0,.64))],'music':[(WOOD,[(x-.05,y-.34,z) for x,y,z in ring(.25,.25,0,.43)])]})
def turn(P,pos,a): c,s=math.cos(a),math.sin(a); return [(pos[0]+x*c-y*s,pos[1]+x*s+y*c,pos[2]+z) for x,y,z in P]
