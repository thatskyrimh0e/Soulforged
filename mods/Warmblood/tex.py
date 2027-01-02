# The coat in the game's picture format. python -I tex.py <tools folder> <pictures folder> <out folder>
import sys; sys.path.insert(0,sys.argv[1]); import numpy as np,struct,etcpak,os; from PIL import Image
dec=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); enc=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-6)**(1/2.4)-.055)
def dds(p,f,srgb):
    h,w=f.shape[:2]; M=[]; f=f.astype('f4')
    while True:
        im=f.copy()
        if srgb: im[...,:3]=enc(im[...,:3])
        else: k=im[...,:3]*2-1; im[...,:3]=k/np.maximum(np.linalg.norm(k,axis=-1,keepdims=True),1e-6)*.5+.5
        im=(np.clip(im,0,1)*255+.5).astype('u1'); y,x=im.shape[:2]
        if y<4 or x<4: im=np.pad(im,((0,max(0,4-y)),(0,max(0,4-x)),(0,0)),'edge')
        M.append(etcpak.compress_bc7(np.ascontiguousarray(im).tobytes(),im.shape[1],im.shape[0]))
        if y==1 and x==1: break
        if y>1: f=(f[0::2]+f[1::2])/2
        if x>1: f=(f[:,0::2]+f[:,1::2])/2
    open(p,'wb').write(b'DDS '+struct.pack('<7I',124,0xA1007,h,w,len(M[0]),1,len(M))+b'\0'*44+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+struct.pack('<5I',98,3,0,1,0)+b''.join(M)); print(p,w,h,len(M),'sizes')
if __name__=='__main__':
    I,O=sys.argv[2:4]; os.makedirs(O,exist_ok=True); g=lambda n:np.asarray(Image.open(I+'/'+n+'.png').convert('RGBA'),'f4')/255
    c=g('Warmblood_Bay'); c[...,:3]=dec(c[...,:3])*.62; c[...,3]=1; dds(O+'/horse_bay.dds',c,True); n=g('Warmblood_Bay_n'); n[...,3]*=.38; dds(O+'/horse_n.dds',n,False)
