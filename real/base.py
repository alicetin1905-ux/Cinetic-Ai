"""base.py IMAGE ALPHA WAV16 OUT START END THREADS: head motion only -> OUT/bNNNN.npz (256px frame + matte)"""
import sys,os,torch,numpy as np,cv2,torch.nn.functional as F
R=os.path.dirname(os.path.abspath(__file__));co,alp,out=[os.path.abspath(p) for p in sys.argv[1:4]];a,b,th=map(int,sys.argv[4:7])
torch.set_num_threads(th);torch.set_flush_denormal(True);os.chdir(R+'/SadTalker');sys.path[:0]=[R,'.'];import ops,safeload
_o=torch.load
def L(p,*q,**k):
    try:return _o(p,map_location='cpu',weights_only=True)
    except Exception:return _o(p,map_location='cpu',weights_only=False,pickle_module=safeload.mod)
torch.load=L
from src.facerender.animate import AnimateFromCoeff
from src.facerender.modules.make_animation import keypoint_transformation as KT
from src.utils.init_path import init_path
A=AnimateFromCoeff(init_path('checkpoints','src/config',256,False,'resize',renderer='facevid2vid'),'cpu')
z=np.load(co);src,sem,tgt=torch.tensor(z['src']).float(),torch.tensor(z['sem']).float(),torch.tensor(z['tgt'][0]).float()
al=torch.tensor(cv2.imread(alp,0)/255.).float()[None,None];os.makedirs(out,exist_ok=True);g=A.generator
with torch.no_grad():
    kc=A.kp_extractor(src);ks=KT(kc,A.mapping(sem));o=g.first(src)
    for d in g.down_blocks:o=d(o)
    o=g.second(o);_,c,h,w=o.shape;f3=g.resblocks_3d(o.view(1,g.reshape_channel,g.reshape_depth,h,w))
    for i in range(a,min(b,len(tgt))):
        p=f'{out}/b{i:04d}.npz'
        if os.path.exists(p):continue
        kd=KT(kc,A.mapping(tgt[i:i+1]))
        with torch.autocast('cpu',torch.bfloat16):
            dm=g.dense_motion_network(feature=f3,kp_driving=kd,kp_source=ks)
        D=dm['deformation'].float();x=g.deform_input(f3,D);x=x.view(1,-1,*x.shape[3:]);oc=dm['occlusion_map'].float()
        with torch.autocast('cpu',torch.bfloat16):x=g.fourth(g.third(x))
        if oc.shape[2:]!=x.shape[2:]:oc=F.interpolate(oc,size=x.shape[2:],mode='bilinear')
        with torch.autocast('cpu',torch.bfloat16):im=g.decoder(x.float()*oc)
        m=F.grid_sample(al,F.interpolate(D[...,:2].mean(1).permute(0,3,1,2),size=(512,512),mode='bilinear').permute(0,2,3,1),padding_mode='border')
        np.savez(p+'.tmp.npz',im=(im.float()[0].clamp(0,1).permute(1,2,0).numpy()*255).astype(np.uint8),a=(m[0,0].numpy()*255).astype(np.uint8));os.replace(p+'.tmp.npz',p)
