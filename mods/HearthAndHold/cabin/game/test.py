# 1 walk a pretend player through every room  2 read the files back independently
import sys,os,glob,struct,math,numpy as np; from scipy.spatial import ConvexHull; from solid import C; from place import PLACE,FSOLID,turn
C={**C,**{'%s %d'%(g,i):[(m,turn(P,q,a)) for m,P in FSOLID[g]] for i,(g,q,a) in enumerate(PLACE) if g in FSOLID}}
EQ=[(g,m,ConvexHull(np.array(P)).equations) for g,L in C.items() for m,P in L]
def inside(q): return [g for g,m,E in EQ if (E[:,:3]@q+E[:,3]<1e-6).all()]
def down(x,y,z):   # floor under a point
    best=None
    for g,m,E in EQ:
        a=E[:,0]*x+E[:,1]*y+E[:,3]; c=E[:,2]; lo,hi=-99,99
        for A,c_ in zip(a,c):
            if abs(c_)<1e-9: 
                if A>1e-6: lo=99
            elif c_>0: hi=min(hi,-A/c_)
            else: lo=max(lo,-A/c_)
        if lo<hi and hi<=z+1e-6 and (best is None or hi>best[0]): best=(hi,g)
    return best or (-.45,'snow')
RAD=.27; TALL=1.5; STEP=.3   # player in cabin metres (x1.25 in game)
def walk(name,P):
    z=down(P[0][0],P[0][1],P[0][2])[0]; x,y=P[0][:2]; err=None
    for tx,ty in P[1:]:
        n=max(1,int(math.hypot(tx-x,ty-y)/.05)); 
        for i in range(1,n+1):
            a,b=x+(tx-x)*i/n,y+(ty-y)*i/n; nz=down(a,b,z+STEP)[0]
            if nz<z-.35: err='falls at %.2f %.2f from %.2f to %.2f'%(a,b,z,nz); break
            z=nz
            for k in range(8):
                for h in(.4,.9,TALL):
                    c=inside(np.array((a+RAD*math.cos(k*.785),b+RAD*math.sin(k*.785),z+h)))
                    if c: err='blocked at %.2f %.2f %.2f by %s'%(a,b,z+h,c)
            if err: break
        if err: break
        x,y=tx,ty
    print('OK ' if not err else 'BAD',name,err or 'ends at height %.2f'%z); return not err
ok=[walk('upstairs to Honey and the bed',[(.0,2.2,3.5),(2.4,2.6),(2.45,4.6)]),walk('to the pirate corner',[(0,-5,1),(-1.9,-4.5),(-2.0,-5.8),(-2.35,-6.3),(-2.9,-6.35)]),walk('past the hammock to the kitchen',[(0,-.5,1),(-.9,1.2),(-.9,2.4),(-3.3,2.5),(-3.3,5.5)]),walk('into the greenhouse and around',[(-11.2,-4,0),(-11.2,1.2),(-10.35,1.6),(-10.35,2.7),(-10.35,3.2)]),walk('round the back onto the porch',[(8,5,0),(8,9),(5.3,9),(2.2,9.3),(1.6,9.9),(-.6,9.9)]),walk('over the pond',[(-9,-10.6,0),(-13.6,-10.6),(-13.6,-8.5)]),walk('up to the aurora deck',[(12.5,5.2,0),(12.5,12.5),(12.5,13.0),(13.4,12.8)]),walk('up to the shrine',[(-4.5,16,0),(-4.5,19.8)]),walk('snow to front door',[(0,-15,0),(0,-12),(0,-7),(0,-4)]),walk('great room, kitchen',[(0,-5,1),(1.15,-4.6),(1.15,-1.2),(2,0),(2.4,2),(1.9,5.55),(3.25,5.4),(1.9,5.55),(-4.5,5.55)]),walk('between couch, table and fire',[(0,-5,1),(1.15,-4.6),(1.15,-1.6),(-.5,-1.2),(-2.25,-1.6),(-2.25,-4.4),(0,-5)]),walk('reading nook, books and music',[(0,-5.4,1),(2.4,-5.55),(3.9,-5.5),(3.95,-3.5)]),walk('around the fire pit',[(0,-15,0),(-1.9,-16.6),(-3.0,-16.9)]),walk('kitchen to follower room',[(-4.5,5.5,1),(-4.52,6.3),(-4.52,8.2),(-5,10.2),(-8.8,10.2)]),walk('follower room to bath',[(-5,10,1),(-8.5,8.18),(-11,8.18),(-10.5,8.4)]),walk('into the pool and back out by the steps',[(-12.2,8.3,1),(-12.2,10.5),(-12.2,11.3),(-12.2,10.5),(-12.2,8.3)]),walk('snow to stable yard and open stall',[(6,-13,0),(13.7,-12),(13.7,-8),(15.1,-5),(15.2,-3.2),(14.8,0)]),walk('up the stairs, across the loft',[(4.38,-3.2,1),(4.38,2.6),(3.9,3.2),(-1.9,3.4),(-1.9,6),(-1.9,3.4),(-1.9,3.4),(-1.9,6)])]
for n,a,b in(('hammock',(-2.67,2.3),(-2.67,1.2)),('parrot',(-1.55,-5.5),(-1.55,-6.42)),('sea chest',(-4,-5.35),(-5,-5.35)),('greenhouse glass',(-11.2,1),(-15.5,1)),('porch rail',(1.75,9),(1.75,12)),('shrine stone',(-4.5,19),(-4.5,21.5)),('left wall',(-3,5),(-7,5)),('right wall',(3,-5),(7,-5)),('front glass',(3,-5),(3,-9)),('back wall',(0,5),(0,9)),('loft rail',(0,3),(0,-1)),('wing end',(-13.3,8),(-16,8)),('stable side',(11,0),(8,0)),('fence',(17,-7),(17,-12)),('couch',(1.2,-3),(2.6,-3)),('table',(1.1,-3),(-.5,-3)),('bunk bed',(-8.6,10.5),(-8.6,12)),('loft bed',(0,3),(0,5)),('open door',(-1.6,-6),(0,-6)),('kitchen table',(-1.35,2.6),(-1.35,4)),('cooking hearth',(3.25,5),(3.25,6.6)),('armchair',(-2,-4.2),(-3.25,-5.15)),('bookcase',(4,-5.5),(4.9,-5.5)),('fire pit',(-3.5,-17),(-4.9,-15.4)),('fireplace',(-2,-2),(-5.2,-2))):
    z=3.2 if n in('loft rail','loft bed') else .05 if n not in('stable side','fence','fire pit') else -.5; hit=any(inside(np.array((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z+(.3 if n in('armchair','fire pit','sea chest') else .35 if n in('couch','table','bunk bed','loft bed','kitchen table') else .8)))) for t in np.linspace(0,1,300)); print('OK ' if hit else 'BAD','stops you:',n); ok.append(hit)
# plugin: walk every group and record
d=open('out/HearthHoldCabin.esp','rb').read(); seen={}; ids=set(); uses=[]
def go(o,e):
    while o<e:
        t=d[o:o+4]; n=struct.unpack_from('<I',d,o+4)[0]
        if t==b'GRUP': assert n>=24; go(o+24,o+n); o+=n; continue
        f=struct.unpack_from('<I',d,o+12)[0]; assert f not in ids,hex(f); ids.add(f); seen[t]=seen.get(t,0)+1; q=o+24; end=q+n
        while q<end:
            s,l=d[q:q+4],struct.unpack_from('<H',d,q+4)[0]; 
            if s==b'XLKR': uses.append(struct.unpack_from('<I',d,q+10)[0])
            if s in(b'NAME',b'BTXT',b'XTEL') or s==b'TNAM' and struct.unpack_from('<H',d,q+4)[0]==4: uses.append(struct.unpack_from('<I',d,q+6)[0])
            if s==b'VHGT': assert l==1096
            if s==b'VNML': assert l==3267
            if s==b'MODL': assert os.path.exists('out/meshes/'+d[q+6:q+5+l].decode().replace('\\','/')),'missing mesh'
            q+=6+l
        assert q==end; o=end
    assert o==e
go(0,len(d)); bad=[hex(u) for u in uses if u>>24 and u not in ids]; print('plugin',{k.decode():v for k,v in seen.items()},'dangling',bad,'outside refs',{hex(u) for u in uses if not u>>24}); ok.append(not bad)
# meshes: own reader of the header + shapes; collision through PyFFI (someone else's reader)
T=0; moving=[]
for f in sorted(glob.glob('out/meshes/hearthhold/cabin/*.nif')):
    b=open(f,'rb').read(); o=b.index(b'\n')+1; v,e,u,nb,bs=struct.unpack_from('<IBIII',b,o); o+=17
    for _ in range(3): o+=1+b[o]
    nt,=struct.unpack_from('<H',b,o); o+=2; ty=[]
    for _ in range(nt): l,=struct.unpack_from('<I',b,o); ty.append(b[o+4:o+4+l].decode()); o+=4+l
    ix=struct.unpack_from('<%dH'%nb,b,o); o+=2*nb; sz=struct.unpack_from('<%dI'%nb,b,o); o+=4*nb; ns,_=struct.unpack_from('<II',b,o); o+=8
    for _ in range(ns): o+=4+struct.unpack_from('<I',b,o)[0]
    o+=4
    for i,s in zip(ix,sz):
        if ty[i]=='BSTriShape':
            q=o+4+4+4+4+12+36+4+4+16+12; ds,nT,nV,dl=struct.unpack_from('<QHHI',b,q); q+=16; assert dl==nV*32+nT*6 and q+dl+4==o+s; a=np.frombuffer(b,'<u2',nT*3,q+nV*32); assert a.max()<nV; w=np.frombuffer(b,'<f4',nV*8,q).reshape(-1,8)[:,:3]; assert np.isfinite(w).all(); T+=nT
        if ty[i] in('BSEffectShaderPropertyFloatController','BSLightingShaderPropertyFloatController'): assert s==34 and ty[ix[struct.unpack_from('<i',b,o+22)[0]]]==ty[i][:-15],(f,s); moving.append(f[f.rindex('/')+1:])
        if ty[i]=='BSShaderTextureSet':
            q=o+4
            for _ in range(9):
                l,=struct.unpack_from('<I',b,q); t=b[q+4:q+4+l].decode().replace('\\','/'); q+=4+l; assert not t or os.path.exists('out/'+t),t
        o+=s
    assert o+8==len(b),f
print('meshes read back fine,',T,'triangles; moving:',moving); print('ALL GOOD' if all(ok) else 'PROBLEMS')
