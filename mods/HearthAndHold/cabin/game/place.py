# where the furniture goes: piece, (x,y,z) in cabin metres, turn (anticlockwise, radians)
PLACE=[('couch',(2.45,-3.1,0),-1.5708),('stumptable',(-.55,-3.1,.005),.4),('rug_round',(0,2.72,3.1),0),('rug_hearth',(-2.75,-2.05,0),1.5708),('loftbed',(0,5.3,3.1),0),('bunkbed',(-8.55,12.02,0),0),('bunkbed',(-4.3,12.02,0),0)]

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
PLACE+=[('bath_steam',(-12.2,10.5,.06),0),('bath_candles',(-12.2,10.5,0),0),('bath_bench',(-10.32,12.05,0),0),('bath_bucket',(-10.45,11.2,0),.5)]
FSOLID['bath_bench']=[(WOOD,bx(-.2,.2,-.5,.5,0,.55))]; FSOLID['bath_bucket']=[(WOOD,ring(.17,.17,0,.3,8))]
PLACE+=[('kitchen_hearth',(3.25,6.82,0),0),('kitchen_table',(-1.35,4.0,.02),0),('kitchen_bench',(-1.35,3.25,.02),0),('kitchen_bench',(-1.35,4.75,.02),math.pi),('kitchen_rack',(.15,6.25,2.47),0),('kitchen_shelves',(-2.6,6.83,1.50),0)]
FSOLID['kitchen_hearth']=[(3741512247,bx(-.9,.9,-.86,0,0,2.95)),(3741512247,bx(-.9,.9,-1.0,-.8,0,.11))]; FSOLID['kitchen_table']=[(WOOD,bx(-1.08,1.08,-.5,.5,0,.73))]; FSOLID['kitchen_bench']=[(WOOD,bx(-.88,.88,-.17,.17,0,.4))]; FSOLID['kitchen_shelves']=[(WOOD,bx(-1.05,1.05,-.29,0,-.02,.03)),(WOOD,bx(-1.05,1.05,-.29,0,.38,.43))]
_f=(-4.9,-15.4); PLACE+=[('fire_pit',(*_f,-.45),0)]+[(('log_seat','log_seat_grey')[i%2],(_f[0]+2.05*math.cos(a),_f[1]+2.05*math.sin(a),-.45),a+1.5708) for i,a in enumerate((.35,1.75,3.1,4.5))]
PLACE+=[('window_seat',(2.85,-6.80,0),0),('bookcase',(4.98,-5.55,0),-1.5708),('armchair',(-3.25,-5.15,0),2.6),('armchair',(-3.35,.15,0),.55),('pet_bed',(-4.25,-4.02,0),.9),('music',(4.98,-4.38,0),-1.5708)]
FSOLID.update({'fire_pit':[(3741512247,ring(1.1,1.1,0,.5))],'log_seat':[(WOOD,bx(-.97,.97,-.2,.2,0,.47))],'log_seat_grey':[(WOOD,bx(-.82,.82,-.2,.2,0,.45))],'window_seat':[(CARPET,bx(-1.22,1.22,0,.7,0,.45))],'bookcase':[(WOOD,bx(-.78,.78,-.34,0,0,2.1))],'armchair':[(CARPET,bx(-.58,.58,-.5,.25,0,.41)),(CARPET,bx(-.58,.58,.2,.53,0,1.05)),(WOOD,bx(-.58,-.43,-.55,.5,0,.64)),(WOOD,bx(.43,.58,-.55,.5,0,.64))],'music':[(WOOD,[(x-.05,y-.34,z) for x,y,z in ring(.25,.25,0,.43)])]})
PX,PY,PWZ,SHORE=3.5,2.9,-.13,2.1   # pond size, water height below the ground, width of the snowy shore
er=lambda a:1+.07*math.sin(2*a+.6)+.05*math.sin(3*a+2)+.02*math.sin(7*a)
def bowl(q): return .03-1.95*(1-min(1,q)**2.2)**.9-.9*max(0,q-1)   # depth of the pond at a share q of the way to the shore
G_=-.45; STN=3741512247   # outdoors
YPLACE=[('greenhouse',(-11.2,2.1,G_+.05),0),('back_porch',(1.75,7.45,-.03),0),('frozen_pond',(-12.6,-10.9,G_),0),('aurora_deck',(12.5,11.3,G_+3.0),0),('shrine',(1.2,15.3,G_),0),('sword_stand',(-5.02,.62,0),1.5708)]
def _y():
    F={}; L=F['greenhouse']=[(STN,bx(-2.7,2.7,-3,3,-.4,0))]
    for s in(-1,1): L+=[(WOOD,bx(*sorted((s*2.48,s*2.73)),-2.95,2.95,0,2.4)),(WOOD,bx(*sorted((s*.55,s*2.65)),-3.0,-2.8,0,2.5)),(WOOD,[(s*x,y,2.35+1.4*(2.6-x)/2.6+d) for x in(0,2.9) for y in(-3,3) for d in(0,.12)]),(WOOD,bx(*sorted((s*1.22,s*2.48)),-2.4,2.7,0,.5))]
    L+=[(WOOD,bx(-2.6,2.6,2.8,3,0,2.5)),(WOOD,bx(-.8,.8,1.72,2.7,0,.5)),(WOOD,bx(-.48,.48,.24,.86,0,.77)),(WOOD,bx(-.7,.7,-3,-2.8,2.08,3.4))]
    L=F['back_porch']=[(WOOD,bx(-3.37,3.37,0,3.27,-.35,0)),(WOOD,bx(3.37,3.72,.8,2.3,-.45,-.19)),(WOOD,bx(-3.3,3.3,3.0,3.16,0,.95)),(WOOD,bx(-2.52,-.78,1.0,1.9,.4,.53)),(WOOD,bx(-2.52,-.78,1.0,1.14,.4,1.05)),(WOOD,ring(1.3,1.3,0,0)) if 0 else (WOOD,[(1+x,1.15+y,z) for x,y,z in ring(.25,.25,0,.46,8)]),(WOOD,bx(1.87,3.2,.1,.78,0,.95)),(WOOD,[(x,y,3.28-y*.221+d) for x in(-3.5,3.5) for y in(0,3.7) for d in(0,.1)])]+[(WOOD,bx(x-.11,x+.11,2.97,3.19,0,2.4)) for x in(-3.18,0,3.18)]
    at=lambda q,k,d=0:(PX*er(k)*q*math.cos(k)+d*math.cos(k),PY*er(k)*q*math.sin(k)+d*math.sin(k)); L=F['frozen_pond']=[]; n_=16
    for k in range(n_):   # the bowl and its shore as wedges
        A=[6.2831853*(k+e)/n_ for e in(0,1)]
        for q0,q1 in((0,.45),(.45,.80),(.80,1.05)): L.append((STN,[(*at(q,t),bowl(q)+d) for t in A for q in(q0,q1) for d in(-.45,0)]))
        L.append((398949039,[(*at(1.05,t,d),z+e) for t in A for d,z in((0,.0),(.35,.05),(1.6,.02),(SHORE,-.10)) for e in(-.4,0)]))
    for a in[.5+k*1.2566 for k in range(5)]: x,y=(PX*er(a)+.55)*math.cos(a),(PY*er(a)+.55)*math.sin(a); L.append((WOOD,[(x+u,y+v,z) for u,v,z in ring(.06,.06,-.3,1.5,6)]))
    L=F['aurora_deck']=[(WOOD,bx(-2.2,2.2,-2,2,-.25,0)),(1461712277,[(x,y,z) for x in(-.65,.65) for y,z in((-2,0),(-6.7,-2.95),(-6.7,-3.3),(-2,-.35))]),(WOOD,bx(-2.15,2.15,1.8,1.9,0,1.05)),(WOOD,bx(-1.8,-.1,.1,1.6,0,.19)),(WOOD,[(x+.30,y+1.05,z) for x,y,z in ring(.19,.19,0,.36,8)]),(WOOD,[(x+1.15,y+.85,z) for x,y,z in ring(.3,.3,0,1.2,8)])]
    for s in(-1,1): L+=[(WOOD,bx(*sorted((s*2.0,s*2.12)),-1.9,1.9,0,1.05)),(WOOD,bx(*sorted((s*.70,s*2.1)),-1.9,-1.8,0,1.05)),(WOOD,[(x,y,z+d) for x in sorted((s*.68,s*.78)) for y,z in((-2,0),(-6.7,-2.95)) for d in(-.2,.95)])]+[(WOOD,bx(s*2.05-.15,s*2.05+.15,y-.15,y+.15,-3.3,-.2)) for y in(-1.85,1.85)]
    F['shrine']=[(STN,bx(-.6,.6,.25,.85,-.2,2.2)),(STN,bx(-.68,.68,-.33,.23,-.1,.6))]; F['sword_stand']=[(WOOD,bx(-.65,.65,-.30,0,0,.95))]; return F
FSOLID.update(_y()); PLACE+=YPLACE
VAL=[('ship_wheel',(-5.03,-5.35,1.98),1.5708),('sea_chest',(-5.03,-5.35,0),1.5708),('rum_barrel',(-4.68,-6.42,0),.9),('pirate_hat',(-4.50,-2.55,2.15),1.2),('anchor',(-3.95,-6.72,0),0),('ship_bottle',(-4.55,-3.05,2.15),1.5708),('pirate_flag',(0,.97,4.02),0),('hammock',(-2.67,1.20,0),0),('parrot',(-1.55,-6.42,0),2.75),
 ('honey_toys',(-4.25,-4.02,0),.9),('honey_supper',(-3.38,-3.98,0),1.35),('honey_tower',(4.62,-6.56,0),math.pi),('honey_cabin',(2.0,5.72,3.1),0),('honey_steps',(1.62,4.50,3.1),0)]; PLACE+=VAL
FSOLID.update({'honey_tower':[(WOOD,bx(-.27,.27,-.22,.22,0,.06)),(WOOD,bx(-.08,.08,-.03,.13,0,1.6)),(CARPET,bx(-.06,.30,-.2,.14,.55,.62)),(CARPET,bx(-.29,.05,-.2,.14,.93,1.0)),(CARPET,bx(-.21,.21,-.21,.21,1.59,1.7))],'honey_cabin':[(WOOD,[(x,y,z) for y in(-.32,.32) for x,z in((-.46,0),(.46,0),(0,.86))])],'honey_steps':[(CARPET,bx(.22-.22*i-.11,.22-.22*i+.11,-.22,.22,0,(.16,.31,.45)[i])) for i in range(3)],'hammock':[(WOOD,bx(-.85,.85,-.42,.42,.60,.95))],'parrot':[(WOOD,ring(.2,.2,0,.06,8)),(WOOD,ring(.05,.05,0,1.55,6))],'sea_chest':[(WOOD,bx(-.53,.53,-.72,-.04,0,.46)),(WOOD,bx(-.5,.5,-.25,0,.4,1.05))],'rum_barrel':[(WOOD,ring(.31,.31,0,.81))],'anchor':[(WOOD,bx(-.4,.4,-.06,.06,0,1.1)),(WOOD,[(x+.46,y-.10,z) for x,y,z in ring(.2,.2,0,.18,8)])]})
def turn(P,pos,a): c,s=math.cos(a),math.sin(a); return [(pos[0]+x*c-y*s,pos[1]+x*s+y*c,pos[2]+z) for x,y,z in P]
