# Puts the test horse in its own new MO2 folder and switches it on. Touches no other mod. python -I install.py <built folder>
import sys,os,shutil,hashlib,subprocess,time
S=sys.argv[1]; M='E:/Skyrim/mods/Warmblood Horses (Test)'; PR='E:/Skyrim/profiles/ENB - Rudy'; BK='D:/andjiehsahckds/horse/list backup'
t=subprocess.run(['tasklist'],capture_output=True,text=True).stdout.lower(); assert not any(x in t for x in('modorganizer.exe','skyrimse.exe','skse64_loader.exe')),'MO2 or Skyrim is open - nothing changed'
F={'horse.nif':'meshes/actors/horse/character assets/horse.nif','horsemane.nif':'meshes/actors/horse/character assets/horsemane.nif','tex/horse_bay.dds':'textures/creatures/horse/roach/horse_bay.dds','tex/horse_n.dds':'textures/creatures/horse/roach/horse_n.dds'}
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
for a in F: assert os.path.getsize(S+'/'+a)>1000,a
for a,b in F.items(): os.makedirs(os.path.dirname(M+'/'+b),exist_ok=True); shutil.copyfile(S+'/'+a,M+'/'+b); assert sha(S+'/'+a)==sha(M+'/'+b); print('ok',b)
p=PR+'/modlist.txt'; raw=open(p,'rb').read(); nl=b'\r\n' if b'\r\n' in raw else b'\n'; L=raw.split(nl); me=b'+Warmblood Horses (Test)'
if me in L: print('already switched on')
else:
    os.makedirs(BK,exist_ok=True); shutil.copyfile(p,BK+'/modlist before warmblood %s.txt'%time.strftime('%H%M%S')); i=1 if L[0].startswith(b'#') else 0; N=L[:i]+[me]+[x for x in L[i:] if x!=b'-Warmblood Horses (Test)']; open(p,'wb').write(nl.join(N)); R=open(p,'rb').read().split(nl); assert [x for x in R if x!=me]==[x for x in L if x!=b'-Warmblood Horses (Test)']; print('switched on at the top; every other line unchanged,',len(L),'lines')
