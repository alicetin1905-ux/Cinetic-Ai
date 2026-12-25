import sys,torch,numpy as np,cv2
sys.path[:0]=['BasicSR','GFPGAN']
import ops
from safeload import load
from basicsr.archs.stylegan2_arch import StyleGAN2Generator as G
g=G(512,512,8,channel_multiplier=1);sd=load('w/StyleGAN2_512_Cmul1_FFHQ_B12G4_scratch_800k.pth');print(sd.keys());g.load_state_dict(sd['params_ema']);g.eval()
def gen(zs,trunc=.65,wp=None):
    with torch.no_grad():
        torch.manual_seed(0);m=g.style_mlp(torch.randn(2000,512)).mean(0,keepdim=True)
        w=g.style_mlp(zs);w=m+trunc*(w-m)
        im,_=g([w],input_is_latent=True,randomize_noise=False)
    return ((im.clamp(-1,1)+1)*127.5).permute(0,2,3,1).numpy().astype(np.uint8)
if __name__=='__main__':
    import time
    a,n=int(sys.argv[1]),int(sys.argv[2]);T=[];t=time.time()
    for s in range(a,a+n,6):
        ims=gen(torch.stack([torch.randn(512,generator=torch.Generator().manual_seed(q)) for q in range(s,s+6)]))
        for q,i in zip(range(s,s+6),ims):
            i=cv2.resize(i,(190,190),interpolation=cv2.INTER_AREA).copy();cv2.putText(i,str(q),(4,16),0,.5,(255,255,0),1);T.append(i)
    print(time.time()-t);C=10;T+= [T[0]*0]*(-len(T)%C)
    cv2.imwrite(f'faces{a}.jpg',cv2.cvtColor(np.vstack([np.hstack(T[k:k+C]) for k in range(0,len(T),C)]),cv2.COLOR_RGB2BGR))
