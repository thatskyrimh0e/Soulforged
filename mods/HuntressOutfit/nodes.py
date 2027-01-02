# where the body is at each measured spot, for this weight
import body as b,numpy as np,math,os
a=np.arange(0,64,2)*math.pi/32; o=[[b.T(64+k,t) for t in a] for k in range(50)]+[[b.L(6+k,t) for t in a] for k in range(70)]+[[b.FT(b.FY[0]+0 if y<b.FY[0] else min(y,b.FY[-1]),-t) for t in a] for y in(np.arange(120,180)-140)/2]
h=[[b.HI(x*.5+.03,t) for t in np.arange(32,64,2)*math.pi/32] for x in range(17)]; np.savez('nodes%s.npz'%b.WT,o=np.array(o),h=np.array(h))
