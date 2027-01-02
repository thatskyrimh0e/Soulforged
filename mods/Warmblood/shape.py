# Reshapes a Skyrim-skeleton horse toward a modern warmblood. Works on points only; joints stay where the game expects them.
import numpy as np
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def pr(x,pts): # smooth curve through (x, value) pairs
    X,Y=np.array(pts,float).T; x=np.clip(x,X[0],X[-1]); i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2); d=np.gradient(Y,X); h=X[i+1]-X[i]; t=(x-X[i])/h
    return (2*t**3-3*t**2+1)*Y[i]+(t**3-2*t**2+t)*h*d[i]+(-2*t**3+3*t**2)*Y[i+1]+(t**3-t**2)*h*d[i+1]
G=lambda x,c,w: np.exp(-((x-c)/w)**2)
AX=np.array((.64,.77)); NO=np.array((-.77,.64)); N0=np.array((54.4,99.1))          # along the neck, and up through the crest
HA=np.array((.60,-.80)); HN=np.array((.80,.60)); H0=np.array((96.,157.))            # down the face, and out through the forehead
class Warp:
    def __init__(s,P):   # P: body points, used only to find the middle of each leg
        s.c={}
        for nm,m in(('f',P[:,1]>25),('h',P[:,1]<-35)):
            for sg in(-1,1):
                zz=np.arange(0,76,3.); r=[]
                for z in zz:
                    q=P[m&(P[:,0]*sg>4)&(abs(P[:,2]-z)<4)&(P[:,1]<60)]; r.append([(q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2] if len(q)>3 else [np.nan]*2)
                r=np.array(r)
                for k in(0,1): g=~np.isnan(r[:,k]); r[:,k]=np.interp(zz,zz[g],r[g,k]); r[1:-1,k]=(r[:-2,k]+2*r[1:-1,k]+r[2:,k])/4
                s.c[nm,sg]=(zz,r)
    def __call__(s,P):
        P=np.array(P,float); x,y,z=P.T; torso=sm(66,84,z)*sm(66,50,y)
        # legs: finer bone, with knees, hocks and fetlocks still showing
        F=[(0,1.0),(6,.98),(11,.86),(17,.90),(23,.80),(31,.79),(36,.87),(41,.90),(47,.86),(56,.90),(66,.97),(74,1)]; H=[(0,1.0),(6,.98),(11,.86),(17,.90),(23,.80),(33,.80),(40,.86),(47,.91),(54,.90),(62,.97),(72,1.0),(78,1)]
        for (nm,sg),(zz,r) in s.c.items():
            m=((y>25) if nm=='f' else (y<-35))&(x*sg>0)&(z<(74 if nm=='f' else 78))&(y<66); k=pr(z[m],F if nm=='f' else H)
            for a,i in((0,0),(1,1)): c=np.interp(z[m],zz,r[:,i]); P[m,a]=c+(P[m,a]-c)*(k if a else 1-(1-k)*.85)
        # topline: withers, a level back, a long rounded croup
        top=pr(y,[(-76,0),(-66,.6),(-54,.6),(-42,.4),(-30,1.2),(-18,3.0),(-6,4.2),(4,4.3),(13,4.2),(22,4.0),(30,3.6),(38,2.8),(46,1.6),(54,.6),(62,0)]); P[:,2]+=top*sm(98,122,z)*sm(66,48,y)
        # belly: athletic, rising to the flank
        P[:,2]+=pr(y,[(-44,0),(-34,2.4),(-22,2.6),(-8,1.9),(8,1.2),(22,.8),(34,0)])*sm(98,80,z)*sm(-46,-34,y)*sm(38,30,y)
        # width: less barrel and hip, fuller loin
        fx=pr(y,[(-76,.95),(-62,.85),(-48,.84),(-34,.90),(-20,1.02),(-8,.98),(8,.95),(24,.95),(40,.94),(56,.93),(66,.95)]); P[:,0]*=1+(fx-1)*sm(64,86,z)*sm(74,60,y)
        # quarters: point of buttock up high, then a clean sweep down to the gaskin
        b=sm(-52,-70,y); P[:,1]+=b*(6.0*G(z,88,13)-1.2*G(z,111,7)-2.6*G(z,67,8)); P[:,0]*=1-.07*sm(-45,-60,y)*G(z,82,10)
        # neck: arched crest, slim throat, cleaner underline
        q=P[:,1:]-N0; a=q@AX; h=q@NO; nk=sm(0,34,a)*sm(64,50,a)*sm(38,52,y+.35*(z-120)); up=sm(4,26,h); dn=sm(2,-12,h)
        P[:,1:]+=(nk*(up*(.6+2.6*G(a,33,17))+dn*(2.4*G(a,26,16))))[:,None]*NO; P[:,0]*=1-nk*(.10+.05*G(a,44,12))
        # chest: shallower and softer between the forelegs
        f=sm(40,56,y)*sm(70,78,z)*sm(20,15,abs(x)); P[:,2]+=5.2*f*sm(95,77,z)                                   # breast lifts clear of the legs
        P[:,1]+=f*(-5.0*G(z,80,10)+1.0*G(z,101,8))                                                             # and tucks back under, fullest at the point of shoulder
        b=sm(46,58,y)*G(z,93,11); P[:,1]+=b*(1.5*G(abs(x),6.5,3.6)-1.9*G(x,0,2.0)); P[:,0]*=1-.05*b            # two chest muscles with a furrow between
        # head: dry and refined - less jowl, finer muzzle
        q=P[:,1:]-H0; a=q@HA; h=q@HN; hd=sm(88,98,y)*sm(-4,6,a)*sm(-46,-34,h); P[:,1:]-=(hd*np.minimum(0,h+15)*.10*sm(36,20,a))[:,None]*HN; P[:,0]*=1-hd*(.05*G(a,16,12)+.07*G(a,38,9))
        # ears: slightly finer
        e=sm(158.5,163,z)*(y>90); sg=np.sign(x); P[:,0]-=e*(abs(x)-7.0)*sg*.12
        return P
CHAIN={'HorseNeck1':None,'HorseNeck2':'HorseNeck1','HorseNeck3':'HorseNeck2','HorseNeck4':'HorseNeck3','HorseScull':'HorseNeck4','HorseJaw':'HorseScull','HorseLowerLip':'HorseJaw','HorseFrontLip':'HorseScull','HorseL_UpperLip':'HorseScull','HorseR_UpperLip':'HorseScull','HorseLEar':'HorseScull','HorseREar':'HorseScull','HorseL_Eyelid':'HorseScull','HorseR_Eyelid':'HorseScull','HorseMane_Upper01':'HorseNeck4','HorseMane_Upper02':'HorseMane_Upper01','HorseMane_Lower01':'HorseNeck3','HorseMane_Lower02':'HorseMane_Lower01','HorseTail1':None,'HorseTail2':'HorseTail1','HorseTail3':'HorseTail2','HorseTail4':'HorseTail3'}
STANCE={'HorseNeck1':(4,0),'HorseNeck2':(7,3),'HorseNeck3':(7,4),'HorseNeck4':(6,5),'HorseScull':(-46,8),'HorseJaw':(17.5,0),'HorseTail1':(50,0),'HorseTail2':(25,0),'HorseTail3':(13,0),'HorseTail4':(5,0)}
def stance(arm,S=STANCE):
    # the imported bones are not linked to each other, so carry each turn down the chain by hand
    from mathutils import Matrix as M; import math; D={}
    for n,p in CHAIN.items():
        b=arm.pose.bones.get(n)
        if not b: D[n]=D.get(p,M()); continue
        W=arm.matrix_world; h=W@b.bone.head_local; rx,rz=S.get(n,(0,0)); T=M.Translation(h); D[n]=D.get(p,M())@T@M.Rotation(math.radians(rz),4,'Z')@M.Rotation(math.radians(rx),4,'X')@T.inverted(); b.rotation_mode='QUATERNION'; b.matrix=W.inverted()@D[n]@W@b.bone.matrix_local
