"""lips.py BASE WAV16 OUT START END THREADS [OFFSET_MS]: Wav2Lip mouth from the audio itself + GFPGAN -> OUT/f*.jpg, a*.png"""
import sys,os,glob,torch,numpy as np,cv2,librosa,torch.nn.functional as F
R=os.path.dirname(os.path.abspath(__file__));base,wav,out=[os.path.abspath(p) for p in sys.argv[1:4]];a,b,th=map(int,sys.argv[4:7]);off=float(sys.argv[7])/1000 if len(sys.argv)>7 else 0
torch.set_num_threads(th);torch.set_flush_denormal(True);os.chdir(R+'/SadTalker');sys.path[:0]=[R];import ops,safeload
from gfpgan.archs.gfpganv1_clean_arch import GFPGANv1Clean
sys.path.insert(0,R+'/Wav2Lip');from models import Wav2Lip
sd=safeload.load(R+'/w/wav2lip_gan.pth')['state_dict'];W=Wav2Lip();W.load_state_dict({k.replace('module.',''):v for k,v in sd.items()});W.eval()
G=GFPGANv1Clean(out_size=512,num_style_feat=512,channel_multiplier=2,decoder_load_path=None,fix_decoder=False,num_mlp=8,input_is_latent=True,different_w=True,narrow=1,sft_half=True).eval();G.load_state_dict(safeload.load(R+'/w/GFPGANv1.4.pth')['params_ema'])
# mel exactly as Wav2Lip was trained: 16 kHz, 800/200, preemphasis .97, 55-7600 Hz, symmetric +-4
y,_=librosa.load(wav,sr=16000);y=np.append(y[0],y[1:]-.97*y[:-1]);S=np.abs(librosa.stft(y,n_fft=800,hop_length=200,win_length=800))
S=librosa.filters.mel(sr=16000,n_fft=800,n_mels=80,fmin=55,fmax=7600)@S;S=20*np.log10(np.maximum(1e-5,S))-20;mel=np.clip(8*(S+100)/100-4,-4,4).astype(np.float32)
fs=sorted(glob.glob(base+'/b*.npz'));N=len(fs);os.makedirs(out,exist_ok=True)
# face box follows eyes/nose via template tracking on a fixed reference, smoothed
X0,X1,Y0,Y1=[int(v) for v in os.environ.get('BOX','46 190 66 238').split()]
ref=cv2.cvtColor(np.load(fs[0])['im'],cv2.COLOR_RGB2GRAY)
def pos(i):
    g=cv2.cvtColor(np.load(fs[min(max(i,0),N-1)])['im'],cv2.COLOR_RGB2GRAY);r=cv2.matchTemplate(g,T,cv2.TM_CCOEFF_NORMED);_,_,_,l=cv2.minMaxLoc(r);return l[0]-tx,l[1]-ty
src=cv2.cvtColor(cv2.resize(cv2.imread(os.environ['HOST']),(256,256),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
tx,ty,tw,th_=70,95,118,75;T=src[ty:ty+th_,tx:tx+tw];P=np.array([pos(i) for i in range(a-3,min(b,N)+3)],float);P=np.stack([np.convolve(np.pad(P[:,k],3,'edge'),np.ones(7)/7,'valid') for k in(0,1)],1)[3:-3]
yy,xx=np.mgrid[:96,:96]
with torch.no_grad():
    for n,i in enumerate(range(a,min(b,N))):
        p=f'{out}/f{i:04d}.jpg'
        if os.path.exists(p):continue
        z=np.load(fs[i]);im=z['im'].astype(np.float32);dx,dy=P[n].round().astype(int);x0,x1,y0,y1=max(0,X0+dx),min(256,X1+dx),max(0,Y0+dy),min(256,Y1+dy)
        f=cv2.resize(im[y0:y1,x0:x1],(96,96),interpolation=cv2.INTER_AREA)[...,::-1]/255.;mk=f.copy();mk[48:]=0
        s=int(max(0,(i/25+off)*80));m=mel[:,s:s+16]
        if m.shape[1]<16:m=mel[:,-16:]
        r=W(torch.tensor(m.copy())[None,None],torch.tensor(np.concatenate([mk,f],2).transpose(2,0,1).copy())[None].float())[0].permute(1,2,0).numpy()[...,::-1]*255
        h,w=y1-y0,x1-x0;r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
        Y,Xx=np.mgrid[:h,:w];Y=Y/h;Xx=Xx/w;k=np.clip((Y-.54)/.09,0,1)*np.clip((.995-Y)/.05,0,1)*np.clip((Xx-.10)/.10,0,1)*np.clip((.90-Xx)/.10,0,1);k=k[...,None]
        im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+r*k
        t=torch.tensor(im/255.).permute(2,0,1)[None].float();big=F.interpolate(t,size=(512,512),mode='bicubic').clamp(0,1)
        with torch.autocast('cpu',torch.bfloat16):e,_=G(big*2-1,return_rgb=False,randomize_noise=False)
        e=(e.float().clamp(-1,1)+1)/2*.88+big*.12
        cv2.imwrite(f'{out}/a{i:04d}.png',z['a']);cv2.imwrite(p,(e[0].permute(1,2,0).numpy()[...,::-1]*255).astype(np.uint8),[1,96])
