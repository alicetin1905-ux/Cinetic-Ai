"""talk.py START END STEP THREADS -> host/fNNNN.jpg + host/aNNNN.png (resumable)"""
import sys,os,time,torch,numpy as np,cv2,yaml,torch.nn.functional as F
a,b,st,th=map(int,sys.argv[1:5]);torch.set_num_threads(th);torch.set_flush_denormal(True);BF=os.environ.get('BF')=='1'
R=os.path.dirname(os.path.abspath(__file__));HO=os.environ.get('HO',R);os.chdir(R+'/SadTalker');sys.path[:0]=[R,'.'];import ops,safeload
_o=torch.load
def L(p,*q,**k):
    try:return _o(p,map_location='cpu',weights_only=True)
    except Exception:return _o(p,map_location='cpu',weights_only=False,pickle_module=safeload.mod)
torch.load=L
from src.facerender.animate import AnimateFromCoeff
from src.facerender.modules.make_animation import keypoint_transformation as KT
from src.utils.init_path import init_path
from gfpgan.archs.gfpganv1_clean_arch import GFPGANv1Clean
A=AnimateFromCoeff(init_path('checkpoints','src/config',256,False,'resize',renderer='facevid2vid'),'cpu')
G=GFPGANv1Clean(out_size=512,num_style_feat=512,channel_multiplier=2,decoder_load_path=None,fix_decoder=False,num_mlp=8,input_is_latent=True,different_w=True,narrow=1,sft_half=True).eval()
G.load_state_dict(L('gfpgan/weights/GFPGANv1.4.pth')['params_ema'])
z=np.load(R+'/glam/coeffs.npz');src=torch.tensor(z['src']).float();sem=torch.tensor(z['sem']).float();tgt=torch.tensor(z['tgt'][0]).float();N=int(z['n'])
al=torch.tensor(cv2.imread(R+'/glam/alpha.png',0)/255.).float()[None,None]
os.makedirs(HO+'/host',exist_ok=True);g=A.generator;T=[0,0]
with torch.no_grad():
    kc=A.kp_extractor(src);ks=KT(kc,A.mapping(sem))
    o=g.first(src)
    for d in g.down_blocks:o=d(o)
    o=g.second(o);_,c,h,w=o.shape;f3=g.resblocks_3d(o.view(1,g.reshape_channel,g.reshape_depth,h,w))
    for i in range(a,min(b,N),st):
        p=f'{HO}/host/f{i:04d}.jpg'
        if os.path.exists(p):continue
        t=time.time();ac=torch.autocast('cpu',torch.bfloat16,enabled=BF);kd=KT(kc,A.mapping(tgt[i:i+1]));
        with ac:dm=g.dense_motion_network(feature=f3,kp_driving=kd,kp_source=ks)
        dm={k:v.float() for k,v in dm.items()}
        D=dm['deformation'];x=g.deform_input(f3,D);x=x.view(1,-1,*x.shape[3:])
        with ac:x=g.fourth(g.third(x))
        oc=dm['occlusion_map']
        if oc.shape[2:]!=x.shape[2:]:oc=F.interpolate(oc,size=x.shape[2:],mode='bilinear')
        
        with ac:im=g.decoder(x.float()*oc)
        im=im.float();T[0]+=time.time()-t;t=time.time()
        big=F.interpolate(im,size=(512,512),mode='bicubic').clamp(0,1);
        with ac:e,_=G(big*2-1,return_rgb=False,randomize_noise=False)
        e=e.float()
        e=((e.clamp(-1,1)+1)/2*.85+big*.15);T[1]+=time.time()-t
        grid=F.interpolate(D[...,:2].mean(1).permute(0,3,1,2),size=(512,512),mode='bilinear',align_corners=False).permute(0,2,3,1)
        m=F.grid_sample(al,grid,padding_mode='border',align_corners=False)
        cv2.imwrite(f'{HO}/host/a{i:04d}.png',(m[0,0].numpy()*255).astype(np.uint8));cv2.imwrite(p,(e[0].permute(1,2,0).numpy()[...,::-1]*255).astype(np.uint8),[1,96])
print('render/enhance s',T)
