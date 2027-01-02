# The walk: four even beats (left hind, left fore, right hind, right fore), 1.1 seconds a stride, at the game's own walking speed.
import numpy as np; from gait import keys,rad
T,V,FR=1.1,125.11,34   # seconds per stride, game units per second, frames (30 a second)
ON={'LH':.425,'LF':.675,'RH':.925,'RF':.175}; DUTY={'F':.60,'H':.625}
REST={'LF':(-12.2,43.2,5.2),'RF':(12.2,43.2,5.2),'LH':(-10.2,-60.3,7.0),'RH':(10.2,-60.3,7.0)}
MID={'F':42.5,'H':-53.5}; TOE={'F':np.array([0,8.,-5.2]),'H':np.array([0,8.,-7.])}; LIFT={'F':7.,'H':6.5}
C=lambda ph,at,n=1:np.cos(2*np.pi*n*(ph-at))
class Walk:
    hock=.92; loc={'HorseTail1':np.array([0,-6.053,-39.142]),'SaddleBone':np.array([1.674,-26.514,5.997])}; name='walkforward'
    sounds=[(ON['RF'],'FootFront'),(ON['LH'],'FootBack'),(ON['LF'],'FootFront'),(ON['RH'],'FootBack'),(ON['LH'],'SyncRight'),(ON['LF'],'SyncLeft')]
    def __init__(s,sk):
        s.q0=sk['q']; s.K={}
        for f in 'FH':
            b=DUTY[f]; w=lambda x:b+(1-b)*x   # w(0) is lift-off, w(1) is landing
            if f=='F': s.K[f]=dict(hoof=keys([(0,2),(.05,0),(.5*b,0),(.80*b,0),(.91*b,-14),(b,-44),(w(.18),-78),(w(.42),-66),(w(.72),-14),(w(.88),7)]),pastern=keys([(0,3),(.14*b,7),(.5*b,13),(.74*b,5),(.9*b,-20),(b,-46),(w(.2),-74),(w(.45),-52),(w(.75),-12),(w(.92),0)]),carpus=keys([(0,0),(.5*b,-1.5),(.84*b,1),(b,19),(w(.34),57),(w(.5),52),(w(.86),2)]),scapula=keys([(0,13),(.5*b,1),(b*.95,-4.5),(w(.25),-5),(w(.72),8),(w(.93),13)]))
            else: s.K[f]=dict(hoof=keys([(0,3),(.05,0),(.5*b,0),(.80*b,0),(.91*b,-13),(b,-42),(w(.2),-60),(w(.45),-42),(w(.75),-4),(w(.9),8)]),pastern=keys([(0,-4),(.14*b,5),(.5*b,11),(.74*b,3),(.9*b,-19),(b,-42),(w(.2),-58),(w(.45),-38),(w(.75),-10),(w(.92),-5)]))
            s.K[f]['lift']=keys([(0,0),(b,0),(w(.3),1),(w(.62),.52),(w(.86),.26)] if f=='F' else [(0,0),(b,0),(w(.34),1),(w(.7),.62),(w(.88),.3)])
    def leg(s,L,ph):
        f=L[1]; b=DUTY[f]; u=(ph-ON[L])%1; g={k:v(u) for k,v in s.K[f].items()}; st=V*T; p=np.array(REST[L],float); e=b/2
        if u<b: p[1]=MID[f]+st*(e-u)
        else:
            t=(u-b)/(1-b); a,c=MID[f]-st*e,MID[f]+st*e; m=-st*(1-b); p[1]=(2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m+(-2*t**3+3*t*t)*c+(t**3-t*t)*m   # leaves and meets the ground at ground speed
        h=rad(g['hoofpitch' if 'hoofpitch' in g else 'hoof']); k=min(1,u/b) if u<b else max(0,1-(u-b)/(1-b)/.5); o=TOE[f]   # the heel rolls up over the toe, which stays put
        r=np.array([0,o[1]*np.cos(h)-o[2]*np.sin(h),o[1]*np.sin(h)+o[2]*np.cos(h)]); k=k*k*(3-2*k) if u>=b else (1 if u>.05 else 0); p=p+(o-r)*k; p[2]+=LIFT[f]*g['lift']; g['hoofpitch']=np.degrees(h); g['hoof']=p
        p[0]*=1-.0*k; return g
    def body(s,ph):
        LHm,LFm=ON['LH']+DUTY['H']/2,ON['LF']+DUTY['F']/2
        zb=1.35*C(ph,LHm,2); zf=1.25*C(ph,LFm,2); pitch=np.degrees((zf-zb)/87.5); yaw=-2.2*C(ph,ON['LH']+.03); roll=2.6*C(ph,LHm); rf=1.6*C(ph,LFm); nod=-C(ph,LFm-.03,2); sw=C(ph,LHm-.05)
        d={'move':np.array([.9*C(ph,LHm)*-1,2.5,-3.6+zb]),'Horse_COM':(pitch,.25*roll,.3*yaw),'HorsePelvis':(.7*C(ph,LHm-.12,2),.75*roll,.7*yaw)}
        for k,b in enumerate(('HorseSpine1','HorseSpine2','HorseSpine3','HorseSpine4','HorseRibcage')): d[b]=(.25*C(ph,LHm-.12+.03*k,2),(rf-.25*roll)/5,-.62*yaw/5)
        N=('HorseNeck1','HorseNeck2','HorseNeck3','HorseNeck4')
        for k,(b,a,m) in enumerate(zip(N,(1,4.5,5.5,5),(1.7,.9,.55,.35))): d[b]=(a-pitch*(k==0)+m*nod,-rf/4,.45*C(ph,ON['LH']+.1+.03*k)*1)
        d['HorseScull']=(-43-1.5*nod,0,-.9*C(ph,ON['LH']+.2)); d['HorseJaw']=(16,0,0)
        d['HorseTail1']=(50+1.2*C(ph,LHm+.1,2),2.4*C(ph,LHm+.06),0)
        for k,(b,a,m) in enumerate((('HorseTail2',25,2.6),('HorseTail3',13,3.4),('HorseTail4',5,4.2))): d[b]=(a+1.3*C(ph,LHm+.2+.09*k,2),0,m*C(ph,LHm+.16+.10*k))
        for b,a in (('HorseLEar',1),('HorseREar',-1)): d[b]=(1.5*nod,0,0)
        for b in('HorseMane_Upper01','HorseMane_Lower01'): d[b]=(0,1.5*sw,0)
        return d
