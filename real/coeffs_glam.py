"""image + narration -> 3DMM motion per 25fps frame (coeffs.npz)"""
import sys,os,torch,numpy as np
os.chdir('SadTalker');sys.path[:0]=['..','.'];import ops,safeload
_o=torch.load
def L(p,*a,**k):
    try:return _o(p,map_location='cpu',weights_only=True)
    except Exception:return _o(p,map_location='cpu',weights_only=False,pickle_module=safeload.mod)
torch.load=L
from src.utils.preprocess import CropAndExtract
from src.test_audio2coeff import Audio2Coeff
from src.generate_batch import get_data
from src.generate_facerender_batch import get_facerender_data
from src.utils.init_path import init_path
torch.manual_seed(11);np.random.seed(11);import random;random.seed(11)
P=init_path('checkpoints','src/config',256,False,'resize',renderer='facevid2vid');d=os.environ['CO'];os.makedirs(d,exist_ok=True)
c,pic,_=CropAndExtract(P,'cpu').generate('../glam/host_blue.png',d,'resize',source_image_flag=True,pic_size=256)
co=Audio2Coeff(P,'cpu').generate(get_data(c,os.environ['WAV'],'cpu',None,still=False),d,16,None)
x=get_facerender_data(co,pic,c,os.environ['WAV'],1,None,None,None,expression_scale=1.05,still_mode=False,preprocess='resize',size=256,facemodel='facevid2vid')
np.savez(os.environ['NPZ'],src=x['source_image'].numpy(),sem=x['source_semantics'].numpy(),tgt=x['target_semantics_list'].numpy(),n=x['frame_num']);print({k:getattr(v,'shape',v) for k,v in x.items() if k!='audio_path'})
