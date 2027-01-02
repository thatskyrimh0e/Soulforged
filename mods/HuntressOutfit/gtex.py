# Pictures in the game's format. Torn edges keep their coverage at a distance.
import numpy as np,etcpak,struct,os,shutil,json
from concurrent.futures import ProcessPoolExecutor as PP
O='pkg/textures/huntersoutfit/'; enc=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-6)**(1/2.4)-.055)
GAIN={'blk':1.0,'sblk':1.0,'rag1':1.05}
def dds(n,a,cut=False):
    f=np.clip(a,0,1).astype('f4')*255; h,w=f.shape[:2]; M=[]; cov=(f[...,3]>100).mean() if cut else 0
    while True:
        im=f.copy()
        if cut and im.shape[0]>8 and M:
            lo,hi=.3,6.
            for _ in range(14): m=(lo+hi)/2; lo,hi=(m,hi) if (im[...,3]*m>100).mean()<cov else (lo,m)
            im[...,3]*=lo
        im=np.clip(im+.5,0,255).astype('u1'); y,x=im.shape[:2]
        if y<4: im=np.pad(im,((0,4-y),(0,4-x),(0,0)),'edge')
        M.append(etcpak.compress_bc7(im.tobytes(),im.shape[1],im.shape[0]))
        if y==1: break
        f=(f[0::2]+f[1::2])/2; f=(f[:,0::2]+f[:,1::2])/2
    open(O+n+'.dds','wb').write(b'DDS '+struct.pack('<7I',124,0xA1007,h,w,len(M[0]),1,len(M))+b'\0'*44+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+struct.pack('<5I',98,3,0,1,0)+b''.join(M))
def go(n):
    if n in('thread','dark'): c=np.ones((16,16,4)); c[...,:3]=enc(np.array((.20,.15,.10) if n=='thread' else (.006,.005,.005))); dds(n,c); k=np.ones((16,16,4))*(.5,.5,1,.05); dds(n+'_n',k); return n
    z=np.load('tx/'+n+'.npz'); c=z['c'].copy(); cut=n[:3]=='rag' or n in('fdark','fbar'); rgb=c[...,:3]*GAIN.get(n,1)
    if cut:   # colour under the holes, so edges do not go dark
        al=c[...,3:]; from_=rgb*al; w=al.copy()
        for s in(1,2,4,8,16,32): from_=from_+sum(np.roll(from_,d,a) for d in(s,-s) for a in(0,1)); w=w+sum(np.roll(w,d,a) for d in(s,-s) for a in(0,1)); m=np.maximum(w.max(),1e-6); from_/=m; w/=m
        rgb=np.where(al>.5,rgb,from_/np.maximum(w,1e-6))
    c[...,:3]=enc(np.clip(rgb,0,1)); dds(n,c,cut); r=z['r'][...,0]; nn=z['n'].copy(); nn[...,1]=1-nn[...,1]; sp=np.clip((1-r)**1.3*1.25,0,1); dds(n+'_n',np.dstack([nn,sp]))
    if float(z['me']): m=np.clip((1-r)*1.15,0,1)[::4,::4]; dds(n+'_m',np.dstack([m,m,m,np.ones_like(m)]))
    return n
if __name__=='__main__':
    shutil.rmtree(O,True); os.makedirs(O)
    with PP(4) as p: print(*p.map(go,[f[:-4] for f in sorted(os.listdir('tx'))]+['thread','dark']))
