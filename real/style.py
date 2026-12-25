"""g0.png -> glam/host.png: lighter golden blond, blue eyes, evening make-up (fictional face)"""
import cv2,numpy as np,torch,safeload
from facexlib.parsing.parsenet import ParseNet
im=cv2.imread('g0.png');n=ParseNet(512,512,32,64,19,norm_type='bn',relu_type='LeakyReLU',ch_range=[32,256]);n.load_state_dict(safeload.load('w/parsing_parsenet.pth'));n.eval()
with torch.no_grad():P=n(torch.tensor(im[...,::-1]/127.5-1.).permute(2,0,1)[None].float())[0][0].argmax(0).numpy().astype(np.uint8)
np.save('glam/parse.npy',P);print({k:int((P==k).sum()) for k in np.unique(P)})
sm=lambda m,s:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
o=im.astype(np.float32);Y,X=np.mgrid[:512,:512];g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
hair=sm(P==13,2.5);l=g[...,None]/255;h=(255*np.clip(l*1.22+.035,0,1)**.86)*np.array([.70,.905,1.10]);o=o*(1-.72*hair)+np.clip(h,0,255)*.72*hair
eye=[]
for lab in (4,5):
    ys,xs=np.where(P==lab)
    if len(xs)<20:continue
    cx0,cy0=xs.mean(),ys.mean();b=cv2.GaussianBlur(g,(0,0),4)+.6*np.hypot(X-cx0,(Y-cy0)*2);b[P!=lab]=1e4;cy,cx=np.unravel_index(b.argmin(),b.shape);eye.append((cx,cy))
    d=np.hypot(X-cx,Y-cy);m=np.clip((13.2-d)/2.5,0,1)*np.clip((d-3.5)/2.5,0,1)*(1-np.clip((g-150)/40,0,1));m=(m*sm(P==lab,.8)[...,0]*.74)[...,None]
    o=o*(1-m)+np.clip((g[...,None]*1.32+22)*np.array([1.45,1.03,.6]),0,255)*m
    # soft smoky shadow above the lid
    s=np.exp(-(((X-cx)/27)**2+((Y-(ys.min()-3))/8)**2))[...,None]*(sm(P==1,1.5))*.2;o=o*(1-s)+np.array([60,62,84])*s
print('eyes',eye)
lip=sm((P==11)|(P==12),1.3);o=o*(1-.42*lip)+np.clip(g[...,None]*np.array([.80,.70,1.42]),0,255)*.42*lip
cv2.imwrite('glam/host.png',np.clip(o,0,255).astype(np.uint8));cv2.imwrite('glam/cmp.jpg',np.hstack([im,np.clip(o,0,255).astype(np.uint8)]))
