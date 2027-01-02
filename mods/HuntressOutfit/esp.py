import struct,pickle
p=struct.pack; z=lambda s:s.encode('cp1252')+b'\0'; sub=lambda t,d:t+p('<H',len(d))+d; rep,BX=pickle.load(open('built.pkl','rb')); ME=0x01000000; nid=[0x800]; cnt=0
def fid(): nid[0]+=1; return ME|nid[0]-1
def rec(t,f,b):
    global cnt; cnt+=1; return t+p('<IIIIHH',len(b),0,f,0,44,0)+b
def grp(l,b):
    global cnt; cnt+=1; return b'GRUP'+p('<I4siHHI',len(b)+24,l,0,0,0,0)+b
RACES=[int(x,16) for x in '13740,8883A,13741,8883C,97A3D,13742,8883D,67CD8,A82BA,13743,88840,13744,88844,13745,88845,10760A,13746,88794,13747,A82B9,13748,88846,13749,88884'.split(',')]
HIDE,LIGHT,CUIR,VEND,BOOT=0x6BBDD,0x6BBD3,0x6C0EC,0x8F959,0x6C0ED; GND='Armor\\Hide\\M\\CuirassLightGND.nif'; GB='Armor\\Hide\\M\\BootsLightGND.nif'
LST,LEA,FUR,IRON,SILV,BONE=0x800E4,0xDB5D2,0,0x5ACE4,0x5ACE3,0
# name, slot, armour, weight, gold, keywords, extras in the recipe, description
K=[('top',"Huntress Bodice",56,15,2.,160,[CUIR],[(LEA,2),(LST,2),(0x5ACE4,1)]),('skirt',"Huntress Corset and Ripped Skirt",49,11,3.,220,[],[(LEA,3),(LST,4),(0x5ACE4,1),(0x5ACE3,1),(0x34CD6,1)]),('panties',"Huntress Panties",52,1,.1,25,[],[(LST,2)]),('thigh',"Huntress Thigh Harness",53,3,1.5,110,[],[(LEA,2),(LST,3),(0x5ACE4,1)]),('boots',"Huntress Thigh-High Boots",37,9,2.,140,[BOOT],[(LEA,3),(LST,3)]),('choker',"Huntress Fang Choker",45,2,.2,80,[],[(LST,2),(0x5ACE3,1)])]
K=[(*k[:7],[i for i in k[7] if i[0]!=0x34CD6]) for k in K]
aa={k[0]:fid() for k in K}; ar={k[0]:fid() for k in K}; AA=AR=CO=b''; cc=[fid() for _ in K]; ct=[fid() for _ in K]
cond=lambda t,f,a:sub(b'CTDA',p('<B3xfHHIIIIi',t,1.0,f,0,a,0,0,0,-1))
for i,(n,nm,slot,rt,wt,gold,kw,mat) in enumerate(K):
    b2=p('<II',1<<(slot-30),0); mdl=z('huntersoutfit\\%s_1.nif'%n); ob=sub(b'OBND',p('<6h',*BX[n])); gnd=GB if n=='boots' else GND
    AA+=rec(b'ARMA',aa[n],sub(b'EDID',z('HuntressAA_'+n))+sub(b'BOD2',b2)+sub(b'RNAM',p('<I',0x19))+sub(b'DNAM',bytes.fromhex('0505020200000017')+p('<f',0))+sub(b'MOD2',mdl)+sub(b'MOD3',mdl)+b''.join(sub(b'MODL',p('<I',r)) for r in RACES)+(sub(b'SNDD',p('<I',0x21486)) if n=='boots' else b''))
    k_=[HIDE,LIGHT,VEND]+kw; AR+=rec(b'ARMO',ar[n],sub(b'EDID',z('Huntress_'+n))+ob+sub(b'FULL',z(nm))+sub(b'MOD2',z(gnd))+sub(b'BOD2',b2)+sub(b'RNAM',p('<I',0x19))+sub(b'KSIZ',p('<I',len(k_)))+sub(b'KWDA',p('<%dI'%len(k_),*k_))+sub(b'DESC',b'\0')+sub(b'MODL',p('<I',aa[n]))+sub(b'DATA',p('<If',gold,wt))+sub(b'DNAM',p('<I',rt*100)))
    it=sorted(mat); CO+=rec(b'COBJ',cc[i],sub(b'EDID',z('HuntressMake_'+n))+sub(b'COCT',p('<I',len(it)))+b''.join(sub(b'CNTO',p('<II',*m)) for m in it)+sub(b'CNAM',p('<I',ar[n]))+sub(b'BNAM',p('<I',0x7866A))+sub(b'NAM1',p('<H',1)))
    CO+=rec(b'COBJ',ct[i],sub(b'EDID',z('HuntressTemper_'+n))+sub(b'COCT',p('<I',1))+sub(b'CNTO',p('<II',LEA,1))+cond(0x21,659,0)+cond(0,448,0x5218E)+sub(b'CNAM',p('<I',ar[n]))+sub(b'BNAM',p('<I',0xADB78))+sub(b'NAM1',p('<H',1)))
top=grp(b'ARMO',AR)+grp(b'ARMA',AA)+grp(b'COBJ',CO); hd=sub(b'HEDR',p('<fiI',1.7,cnt,nid[0]))+sub(b'CNAM',z('Huntress Outfit'))+sub(b'MAST',z('Skyrim.esm'))+sub(b'DATA',bytes(8))
open('pkg/HuntressOutfit.esp','wb').write(b'TES4'+p('<IIIIHH',len(hd),0x200,0,0,44,0)+hd+top); print('plugin',cnt,'records, items',{k[1]:'xx%06X'%(ar[k[0]]&0xffffff) for k in K})
