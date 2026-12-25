import torch,cv2,numpy as np
from faces import g
torch.set_num_threads(3);z=lambda q:torch.randn(512,generator=torch.Generator().manual_seed(q))
with torch.no_grad():
    torch.manual_seed(0);m=g.style_mlp(torch.randn(2000,512)).mean(0)
    w=lambda q,t=.7:m+t*(g.style_mlp(z(q)[None])[0]-m)
    S={q:w(q) for q in(165,122,155,81,214,1068,137,119,114)}
    B=lambda **k:sum(v*S[int(n[1:])] for n,v in k.items())
    # (structure, mid features, colour)
    C=[(B(s81=.6,s165=.4),B(s81=.5,s165=.5),S[165]),(B(s155=.6,s122=.4),B(s155=.6,s165=.4),S[165]),(B(s137=.6,s122=.4),B(s137=.5,s165=.5),S[1068]),(B(s81=.5,s122=.5),B(s81=.6,s122=.4),S[1068]),
       (B(s155=.5,s137=.5),B(s155=.5,s81=.5),S[1068]),(B(s119=.5,s122=.5),B(s119=.5,s155=.5),S[165]),(B(s122=.5,s214=.2,s81=.3),B(s81=.5,s155=.5),S[214]),(B(s137=.4,s214=.3,s122=.3),B(s155=.6,s81=.4),B(s1068=.5,s165=.5)),
       (B(s114=.4,s81=.6),B(s81=.6,s114=.4),S[1068]),(B(s137=.5,s81=.5),B(s137=.3,s81=.4,s155=.3),B(s214=.5,s1068=.5)),(B(s155=.4,s81=.4,s122=.2),B(s81=.5,s155=.5),B(s165=.7,s1068=.3)),(B(s165=.4,s137=.3,s81=.3),B(s81=.7,s165=.3),B(s165=.5,s1068=.5))]
    n=g.num_latent;T=[]
    for i,(x,y,c) in enumerate(C):
        L=torch.stack([x if k<5 else y if k<8 else c for k in range(n)])[None];im,_=g([L],input_is_latent=True,randomize_noise=False)
        im=((im[0].clamp(-1,1)+1)*127.5).permute(1,2,0).numpy().astype(np.uint8)[...,::-1].copy();cv2.imwrite(f'g{i}.png',im);im=cv2.resize(im,(400,400),interpolation=3);cv2.putText(im,str(i),(6,30),0,1,(0,255,255),2);T.append(im)
cv2.imwrite('glamix.jpg',np.vstack([np.hstack(T[r:r+4]) for r in(0,4,8)]))
