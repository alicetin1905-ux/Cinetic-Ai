import cv2,numpy as np,onnxruntime as ort
im=cv2.imread('host.png');s=ort.InferenceSession('w/BiRefNet-portrait-epoch_150.onnx');x=cv2.resize(im,(1024,1024),interpolation=3)[...,::-1]/255.
x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
a=s.run(None,{s.get_inputs()[0].name:x})[0][0,0]
if a.min()<0 or a.max()>1:a=1/(1+np.exp(-a))
a=cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA);cv2.imwrite('alpha.png',(a*255).astype(np.uint8))
A=a[...,None];Y=np.linspace(0,1,512)[:,None,None];bg=np.array([70,34,12.])*(1-Y)+np.array([90,52,14.])*Y
# decontaminate light fringe, then sit her on a studio-blue plate
e=cv2.erode(a,np.ones((3,3)))[...,None];inn=cv2.inpaint(im,((a<.92)*255).astype(np.uint8),5,cv2.INPAINT_TELEA)
fg=im*e+inn*(1-e);out=fg*A+bg*(1-A);cv2.imwrite('host_blue.png',out.astype(np.uint8))
