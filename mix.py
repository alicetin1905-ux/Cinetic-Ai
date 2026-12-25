"""Original score + effects, ducked under narration -> build/mix.wav (48k stereo)"""
import json,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
S=48000;v,sr=sf.read('build/voice.wav');v=resample_poly(v,S,sr);TL=json.load(open('build/timeline.json'));N=int(TL['frames']/TL['fps']*S);v=np.pad(v,(0,max(0,N-len(v))))[:N]
v=sosfilt(butter(2,85,'hp',fs=S,output='sos'),v);t=np.arange(N)/S;rng=np.random.default_rng(3)
L=np.zeros(N);R=np.zeros(N);f=lambda m:440*2**((m-69)/12)
def put(x,at,p=0,g=1):
    i=int(at*S)
    if i>=N or i<0:return
    x=x[:N-i];L[i:i+len(x)]+=x*g*np.sqrt((1-p)/2);R[i:i+len(x)]+=x*g*np.sqrt((1+p)/2)
beat=60/100;bar=beat*4;ch=[[45,52,57,60,64],[41,48,57,60,65],[48,55,60,64,67],[43,50,59,62,67]]
k=0
while k*bar<N/S:
    c=ch[k%4];n=int((bar+1.2)*S);x=np.arange(n)/S;e=np.minimum(1,x/.9)*np.minimum(1,(n/S-x)/1.2)
    for j,m in enumerate(c):
        for d,p in((-.06,-.6),(.06,.6)): put(e*sum(np.sin(2*np.pi*f(m+d)*h*x+j*h)/h**2 for h in(1,2,3)),k*bar,p,.035)
    n=int(.5*S);x=np.arange(n)/S
    for q in range(8):
        m=c[[0,2,3,4,2,3,1,4][q]]+12;put(np.sin(2*np.pi*f(m)*x+1.2*np.exp(-x*9)*np.sin(4*np.pi*f(m)*x))*np.exp(-x*8)*np.minimum(1,x/.004),k*bar+q*beat/2,.5*(-1)**q,.055)
    if k>0:
        for b in(0,2): 
            x=np.arange(int(.35*S))/S;put(np.sin(2*np.pi*(46*x+3.2*(1-np.exp(-x*28))))*np.exp(-x*9),k*bar+b*beat,0,.22)
        for b in range(8):
            x=np.arange(int(.05*S))/S;h=np.diff(rng.standard_normal(len(x)+1));put(h*np.exp(-x*90),k*bar+b*beat/2+beat/4,.3,.018)
    k+=1
env=np.repeat(TL['env'],int(S/TL['fps']))[:N];env=np.pad(env,(0,N-len(env)));w=int(.35*S);cs=np.cumsum(np.pad(env,(w,w)));sm=(cs[2*w:]-cs[:-2*w])/(2*w);duck=1-.6*np.clip(sm[:N]*2.2,0,1);L*=duck;R*=duck
for i,s in enumerate(TL['segs'][1:],1): # panel arrival: air sweep + glass tick
    n=int(.45*S);x=np.arange(n)/S;h=sosfilt(butter(2,[900,5200],'bp',fs=S,output='sos'),rng.standard_normal(n))*np.sin(np.pi*x/.45)**2;put(h,s['start']-.42,.4,.1)
    x=np.arange(int(.7*S))/S;put((np.sin(2*np.pi*1760*x)+.5*np.sin(2*np.pi*2637*x))*np.exp(-x*9)*np.minimum(1,x/.003),s['start']-.05,.45,.05)
fade=np.minimum(1,t/.4)*np.minimum(1,(N/S-t)/1.3)
m=np.stack([L*fade*.8+v*.8,R*fade*.8+v*.8],1);m/=max(1,np.abs(m).max()/.9);sf.write('build/mix.wav',m,S)
sf.write('build/music.wav',np.stack([L,R],1),S);print('rms voice/music',np.sqrt((v*.8)**2).mean(),np.abs(L*.8).mean())
