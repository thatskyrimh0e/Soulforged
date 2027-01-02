# The hidden level under the cabin (its own indoor space), in metres; origin = middle of the armory floor line, +y is further in.
import math
from place import bx,ring
WOOD,STONE,STAIR=500811281,3741512247,1461712277
UC={}
def b(g,m,x0,x1,y0,y1,z0,z1): UC.setdefault(g,[]).append((m,bx(x0,x1,y0,y1,z0,z1)))
def h(g,m,P): UC.setdefault(g,[]).append((m,P))
HX,Y0,Y1=4.6,-3.8,6.2; DY0,DY1,DH=.5,2.1,2.25; SX=11.2; RY0,RY1=-2.6,5.2; RH=2.95; VS,VT=2.6,4.6; N=16; RUN,RISE=.3,3.0/16; LY0,LY1=-10.3,Y0-N*RUN
vault=lambda x:VS+(VT-VS)*math.sqrt(max(0,1-(x/HX)**2))
g='hide_stairs'; b(g,STONE,-1.3,1.3,LY0,LY1,2.6,3.0); h(g,STAIR,[(x,y,z) for x in(-1.05,1.05) for y,z in((LY1,3.0),(Y0+RUN*.9,0),(Y0,-.3),(LY1,2.6))])
for s in(-1,1): b(g,STONE,*sorted((s*1.0,s*1.3)),LY0,Y0,-.3,5.9)
b(g,STONE,-1.3,1.3,LY0-.3,LY0,2.6,5.9); h(g,STONE,[(x,y,z+d) for x in(-1.3,1.3) for y,z in((LY1,5.55),(Y0,2.55)) for d in(0,.3)]); b(g,STONE,-1.3,1.3,LY0,LY1,5.55,5.85)
g='hide_armory'; b(g,STONE,-HX-.3,HX+.3,Y0,Y1,-.3,0)
for s in(-1,1):
    for a,c,z in((Y0,DY0,0),(DY1,Y1,0),(DY0,DY1,DH)): b(g,STONE,*sorted((s*HX,s*(HX+.3))),a,c,z,VS+.3)
    b(g,STONE,*sorted((s*1.0,s*(HX+.2))),Y0-.3,Y0,0,VT+.2)
b(g,STONE,-1.05,1.05,Y0-.3,Y0,2.5,VT+.2); b(g,STONE,-HX-.2,HX+.2,Y1,Y1+.3,0,VT+.2)
XS=[-HX*math.cos(math.pi*i/10) for i in range(11)]
for p,q in zip(XS,XS[1:]): h(g,STONE,[(x,y,vault(x)+d) for x in(p,q) for y in(Y0,Y1) for d in(0,.3)])
for y in(-3.55,-.6,3.1,5.95):
    for s in(-1,1): b(g,STONE,*sorted((s*(HX-.28),s*HX)),y-.24,y+.24,0,VS)
for g,s in(('hide_cellar',-1),('hide_workshop',1)):
    X=lambda a,c:sorted((s*a,s*c)); b(g,STONE,*X(HX+.25,SX+.1),RY0,RY1,-.3,0); b(g,STONE,*X(SX,SX+.3),RY0,RY1,0,RH); b(g,STONE,*X(HX+.3,SX),RY0-.3,RY0,0,RH); b(g,STONE,*X(HX+.3,SX),RY1,RY1+.3,0,RH); b(g,WOOD,*X(HX+.3,SX),RY0,RY1,RH,RH+.2)
# furniture of the hidden level
UPLACE=[('secret_door',(0,LY0+.06,3.0),0),('horse_banner',(0,Y1-.14,2.75),0),('crest',(-1.95,Y1-.10,2.35),0),('crest',(1.95,Y1-.10,2.35),0),('weapon_board',(-2.65,Y0+.14,1.45),3.14159),('weapon_board',(2.65,Y0+.14,1.45),3.14159),('runner',(0,1.2,.012),0),('display_case',(0,-.75,0),0),('display_case',(0,3.5,0),0),('chandelier',(0,1.35,4.45),0),('chest',(-1.55,5.72,0),0),('chest',(1.55,5.72,0),0),('weapon_board',(4.50,4.52,1.45),-1.5708),('chest',(4.15,4.52,0),-1.5708)]
UPLACE+=[('armor_stand',(-4.05,y,0),1.5708) for y in(-2.75,-1.45,3.9,5.15)]+[('armor_stand',(4.05,y,0),-1.5708) for y in(-2.75,-1.45)]
UPLACE+=[('sconce',(s*(HX-.29),y,1.75),-s*1.5708) for s in(-1,1) for y in(-.6,3.1)]+[('sconce',(-3.3,Y1-.09,1.7),0),('sconce',(3.3,Y1-.09,1.7),0),('sconce',(.98-.06,-6.6,3.25),-1.5708),('sconce',(-.98+.06,-9.3,4.75),1.5708)]
UPLACE+=[('casks',(-10.55,2.9,0),1.5708),('casks',(-10.55,-.6,0),1.5708),('wine_rack',(-7.0,RY1-.1,0),0),('wine_rack',(-9.0,RY1-.1,0),0),('crates',(-6.0,-1.95,0),.15),('cheese_shelf',(-8.45,RY0+.10,0),3.14159),('cask_table',(-7.45,1.9,0),.3),('kitchen_rack',(-7.6,-.3,2.47),0),('sconce',(-5.0,3.7,1.8),-1.5708),('sconce',(-5.0,-1.0,1.8),-1.5708)]
UPLACE+=[('forge',(10.35,3.6,0),-1.5708),('anvil',(8.45,3.3,0),1.2),('grindstone',(8.4,-1.45,0),1.5708),('workbench',(7.3,RY1-.12,0),0),('tanning_rack',(6.0,-2.15,0),3.14159),('alchemy_table',(10.75,-.35,0),-1.5708),('enchant_table',(8.0,1.1,0),.35),('sconce',(5.0,3.7,1.8),1.5708),('sconce',(5.0,-1.0,1.8),1.5708)]
UF={'secret_door':[(WOOD,bx(-.8,.8,-.06,.06,0,2.2))],'display_case':[(WOOD,bx(-.72,.72,-.36,.36,0,1.07))],'chest':[(WOOD,bx(-.47,.47,-.29,.29,0,.62))],'weapon_board':[(WOOD,bx(-1.25,1.25,-.14,.1,-.75,.75))],'armor_stand':[(STONE,ring(.46,.46,0,.16)),(WOOD,bx(-.25,.25,-.15,.15,.16,1.75))],
 'casks':[(WOOD,bx(-1.5,1.5,-.5,.55,0,1.0)),(WOOD,bx(-1.0,1.0,-.5,.55,1.0,1.85))],'wine_rack':[(WOOD,bx(-.85,.85,-.42,0,0,1.95))],'crates':[(WOOD,bx(-.75,.1,-.4,.4,0,.72)),(WOOD,bx(-.6,-.02,-.3,.3,.72,1.24)),(WOOD,bx(.12,.72,-.35,.35,0,.5))],'cheese_shelf':[(WOOD,bx(-1.0,1.0,-.42,0,0,1.9))],
 'cask_table':[(WOOD,ring(.52,.52,0,.84)),(WOOD,[(x+.85,y+.1,z) for x,y,z in ring(.2,.2,0,.5,8)]),(WOOD,[(x-.75,y+.5,z) for x,y,z in ring(.2,.2,0,.5,8)])],
 'forge':[(STONE,bx(-1.0,1.0,-.6,.75,0,.85)),(STONE,bx(-1.0,1.0,.3,.75,.85,2.9))],'anvil':[(WOOD,ring(.27,.27,0,.55)),(WOOD,bx(-.33,.33,-.12,.12,.5,.85))],'grindstone':[(WOOD,bx(-.75,.45,-.28,.28,0,.62)),(STONE,bx(-.4,.4,-.07,.07,.4,1.1))],'workbench':[(WOOD,bx(-1.1,1.1,-.75,0,0,.9))],'tanning_rack':[(WOOD,bx(-.8,.8,-.15,.15,0,1.75))],'alchemy_table':[(WOOD,bx(-.9,.9,-.62,0,0,.92))],'enchant_table':[(WOOD,ring(.62,.62,0,.88))]}
