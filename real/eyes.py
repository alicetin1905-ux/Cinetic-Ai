import cv2,numpy as np
im=cv2.imread('m3.png');h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32);Y,X=np.mgrid[:512,:512]
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);out=im.astype(np.float32)
for cx,cy in((190.8,237.8),(319.5,238.2)):
    d=np.hypot(X-cx,Y-cy);m=np.clip((13.2-d)/2.5,0,1)*np.clip((d-3.5)/2.5,0,1)*np.clip((Y-228.5)/3,0,1)
    sat=1-np.clip((g-150.)/40,0,1);m=(m*sat*.55)[...,None]
    l=np.clip(g.astype(np.float32)*1.15+10,0,255)[...,None];blue=l*np.array([1.5,1.02,.55]);out=out*(1-m)+np.clip(blue,0,255)*m
cv2.imwrite('host.png',out.astype(np.uint8));cv2.imwrite('eyes.png',cv2.resize(out.astype(np.uint8)[195:285,140:370],None,fx=4,fy=4,interpolation=3))
