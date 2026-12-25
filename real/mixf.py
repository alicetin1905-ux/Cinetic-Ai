import torch,cv2,numpy as np
from faces import g
z=lambda q:torch.randn(512,generator=torch.Generator().manual_seed(q))
with torch.no_grad():
    torch.manual_seed(0);m=g.style_mlp(torch.randn(2000,512)).mean(0)
    W=lambda q,t=.65:m+t*(g.style_mlp(z(q)[None])[0]-m)
    a,b,c,d,e=W(122),W(165),W(50),W(206),W(214)
    C=[(.6*a+.4*c,b),(.55*a+.25*c+.2*d,b),(.5*a+.3*c+.2*b,c),(.45*a+.35*d+.2*c,c),(.5*a+.5*c,.5*b+.5*c),(.4*a+.3*c+.3*b,1.25*(b-m)+m),(.6*a+.4*d,1.2*(c-m)+m),(.35*a+.35*c+.3*d,.6*b+.5*c-.1*m)]
    n=g.num_latent;T=[]
    for i,(x,y) in enumerate(C):
        L=torch.stack([x if k<8 else y for k in range(n)])[None]
        im,_=g([L],input_is_latent=True,randomize_noise=False);im=((im[0].clamp(-1,1)+1)*127.5).permute(1,2,0).numpy().astype(np.uint8)[...,::-1]
        cv2.imwrite(f'm{i}.png',im);T.append(im)
cv2.imwrite('mix.jpg',np.vstack([np.hstack(T[:4]),np.hstack(T[4:])]))
