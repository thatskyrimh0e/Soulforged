# python -I reel.py <pillow folder> <picture folder> <name> <shot> : looping picture + contact sheet
import sys,glob; sys.path.insert(0,sys.argv[1]); from PIL import Image
L=[Image.open(p).convert('RGB') for p in sorted(glob.glob(sys.argv[2]+'/'+sys.argv[4]+'_*.png'))]; print(len(L))
if len(L)>20: P=[i.quantize(128,dither=1) for i in L]; P[0].save(sys.argv[2]+'/'+sys.argv[3]+'.gif',save_all=True,append_images=P[1:],duration=[30,30,40]*11,loop=0)
K=L if len(L)<13 else [L[round(j*len(L)/12)] for j in range(12)]; w,h=480,round(480*L[0].height/L[0].width); S=Image.new('RGB',(4*w,-(-len(K)//4)*h))
for j,i in enumerate(K): S.paste(i.resize((w,h)),(j%4*w,j//4*h))
S.save(sys.argv[2]+'/'+sys.argv[3]+'_sheet.png')
