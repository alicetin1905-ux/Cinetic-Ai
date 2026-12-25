import cv2,numpy as np,onnxruntime as ort
im=cv2.imread('glam/host.png');s=ort.InferenceSession('w/u2net_human_seg.onnx');x=cv2.resize(im,(320,320),interpolation=3)[...,::-1]/255.
x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
a=s.run(None,{s.get_inputs()[0].name:x})[0][0,0]
if a.min()<0 or a.max()>1:a=1/(1+np.exp(-a))
a=(a-a.min())/(a.max()-a.min());a=cv2.resize(a,(512,512),interpolation=cv2.INTER_CUBIC).clip(0,1)
P=np.load('glam/parse.npy');q=cv2.GaussianBlur((P!=0).astype(np.float32),(0,0),1.6);a=np.maximum(q,a*cv2.GaussianBlur(cv2.dilate((P!=0).astype(np.float32),np.ones((9,9))),(0,0),3)).clip(0,1);cv2.imwrite('glam/alpha.png',(a*255).astype(np.uint8))
A=a[...,None];Y=np.linspace(0,1,512)[:,None,None];bg=np.array([70,34,12.])*(1-Y)+np.array([90,52,14.])*Y
# decontaminate light fringe, then sit her on a studio-blue plate
e=cv2.erode(a,np.ones((3,3)))[...,None];inn=cv2.inpaint(im,((a<.92)*255).astype(np.uint8),5,cv2.INPAINT_TELEA)
fg=im*e+inn*(1-e);out=fg*A+bg*(1-A);cv2.imwrite('glam/host_blue.png',out.astype(np.uint8))
