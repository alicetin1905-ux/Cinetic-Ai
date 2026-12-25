"""Search many random seeds; rank by blond hair + long hair at sides, show the best."""
import torch,cv2,numpy as np,sys,time
from faces import g
torch.set_num_threads(3);z=lambda q:torch.randn(512,generator=torch.Generator().manual_seed(q))
a,n=int(sys.argv[1]),int(sys.argv[2]);best=[];t=time.time()
with torch.no_grad():
    torch.manual_seed(0);m=g.style_mlp(torch.randn(2000,512)).mean(0)
    for s in range(a,a+n,6):
        w=m+.72*(g.style_mlp(torch.stack([z(q) for q in range(s,s+6)]))-m)
        im,_=g([w],input_is_latent=True,randomize_noise=False);im=((im.clamp(-1,1)+1)*127.5).permute(0,2,3,1).numpy().astype(np.uint8)
        for q,i in zip(range(s,s+6),im):
            k=cv2.resize(i,(256,256),interpolation=cv2.INTER_AREA);h=cv2.cvtColor(k,cv2.COLOR_RGB2HSV).astype(int)
            sc=0
            for r in(np.s_[150:250,30:60],np.s_[150:250,196:226],np.s_[8:28,90:166]):
                p=h[r].reshape(-1,3);sc+=((p[:,0]>9)&(p[:,0]<26)&(p[:,1]>50)&(p[:,1]<170)&(p[:,2]>120)).mean()
            best.append((sc,q,k))
        if time.time()-t>100:break
best.sort(key=lambda x:-x[0]);T=[]
for sc,q,k in best[:24]:
    k=k.copy();cv2.putText(k,str(q),(4,20),0,.6,(255,255,0),2);T.append(k)
cv2.imwrite('glam.jpg',cv2.cvtColor(np.vstack([np.hstack(T[r:r+8]) for r in(0,8,16)]),cv2.COLOR_RGB2BGR));print(len(best),time.time()-t)
