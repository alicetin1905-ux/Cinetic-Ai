"""mouth opening per frame vs speech envelope: best lag + correlation"""
import sys,cv2,numpy as np,glob,soundfile as sf
d,wav=sys.argv[1:3];L=sorted(glob.glob(d+'/f*.jpg'));y,sr=sf.read(wav)
h=sr/25;env=np.array([np.sqrt(np.mean(y[int(i*h):int((i+1)*h)]**2)+1e-9) for i in range(len(L))])
m=[]
for p in L:
    k=cv2.imread(p)[340:430,195:325];g=cv2.cvtColor(k,cv2.COLOR_BGR2HSV).astype(float);bgr=k.astype(float)
    m.append(((g[...,2]<75)|((g[...,1]<75)&(g[...,2]>130)&(np.abs(np.mgrid[:90,:130][1]-65)<35))).mean())
m=np.array(m);z=lambda a:(a-a.mean())/a.std();mm,e=z(m),z(np.log(env))
for l in range(-10,11):
    a=mm[max(0,l):len(mm)+min(0,l)];b=e[max(0,-l):len(e)+min(0,-l)];print(l*40,'ms',round(float((a*b).mean()),2),end=' | ')
print('\nmondopening std',m.std().round(4))
