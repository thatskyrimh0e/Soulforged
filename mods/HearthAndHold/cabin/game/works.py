# What really works: beds, seats, workstations and storage. Record numbers are Skyrim's own keywords, sounds and effects.
import math
H=math.pi; U=87.5; K=lambda s:[int(x,16) for x in s.split()]
SIT=lambda *m,face=H,ent=1:[(x*U,y*U,z*U,face,1,ent) for x,y,z in m]
STAND=lambda y,x=0,face=0:[(x,y,0,face,1,2)]
BED=lambda *m:list(m)
WORK={ # name: shown name, markers, keywords, work bench (type,skill), flags
 'couch':('Couch',SIT((-.85,.02,.40),(0,.02,.40),(.85,.02,.40)),[],(0,255),0),'armchair':('Armchair',SIT((0,.02,.40),ent=13),[],(0,255),0),'window_seat':('Window Seat',SIT((-.55,.28,.44),(.55,.28,.44),face=0),[],(0,255),0),
 'kitchen_bench':('Bench',SIT((-.42,0,.40),(.42,0,.40),face=0,ent=2),[],(0,255),0),'log_seat':('Log',SIT((-.42,0,.46),(.42,0,.46),face=0),[],(0,255),0),'log_seat_grey':('Log',SIT((-.38,0,.44),(.38,0,.44),face=0),[],(0,255),0),'bath_bench':('Bench',SIT((0,0,.5),face=1.5*H),[],(0,255),0),
 'loftbed':('Bed',BED((37,7,44,H,2,8),(-37,7,44,H,2,4)),K('FD0E1'),(0,255),0),'bunkbed':('Bunk Bed',BED((-11,0,41,H/2,2,4)),K('FD0E1'),(0,255),0),'hammock':('Hammock',BED((-8,0,54,H/2,2,12)),K('FD0E1'),(0,255),0),
 'kitchen_hearth':('Cooking Pot',STAND(-115),K('A56D8 6E9C7 1010B2 A5CB3 FD0E1'),(1,255),2),'forge':('Blacksmith Forge',STAND(-113),K('A56D8 6E9C7 CAE0A 4F680 88105 FD0E1'),(1,10),0),'anvil':('Anvil',STAND(-50),K('6E9C7 88105 A56D8 4F680 EB60B'),(1,10),0),
 'grindstone':('Grindstone',STAND(0,-74,H/2),K('6E9C7 88108 A56D8 4F6FD FD0E1'),(2,10),0),'workbench':('Workbench',STAND(-102),K('A56D8 6E9C7 D932E FD0E1 ADB78 4F6FD'),(7,10),0),'tanning_rack':('Tanning Rack',STAND(-55),K('727A0 A56D8 6E9C7 7866A'),(1,255),0),
 'alchemy_table':('Alchemy Lab',STAND(-82),K('A56D8 2A40B 6E9C7 4F6E6 FD0E1'),(5,16),0),'enchant_table':('Arcane Enchanter',STAND(-79),K('A56D8 6E9C7 6E2A3 4F6DD FD0E1'),(3,23),0)}
WOODBOX=(0x3C86D,0x3C870); DRESS=(0xE3CB8,0xE3CB9)
STORE={'chest':('Chest',[],WOODBOX),'sea_chest':("Val's Sea Chest",[(0xF,350)],WOODBOX),'rum_barrel':('Rum Barrel',[(0x34C5D,8),(0x34C5E,8)],WOODBOX),'crates':('Crates',[],WOODBOX),'casks':('Mead Casks',[(0x34C5D,6)],WOODBOX),'wine_rack':('Wine Rack',[],DRESS),'cheese_shelf':('Cheese Shelf',[],DRESS),'kitchen_shelves':('Pantry Shelves',[],DRESS),'armor_stand':('Armor Stand',[],DRESS),'weapon_board':('Weapon Rack',[],DRESS),'sword_stand':('Sword Stand',[],DRESS),'display_case':('Display Case',[],DRESS),'music':('Music Shelf',[],DRESS)}
