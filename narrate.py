"""Supertonic 3 narration (voice 4), best of several takes per line by speech recognition -> build/voice.wav, build/timeline.json"""
import json,re,sys,difflib
from stem import *
SID,FPS=3,25
W=glob.glob('voice/new/sherpa-onnx-whisper-small/')[0];f=lambda p:sorted(glob.glob(W+p))[0]
R=s.OfflineRecognizer.from_whisper(encoder=f('*encoder.int8.onnx'),decoder=f('*decoder.int8.onnx'),tokens=f('*tokens.txt'),language='nl',num_threads=4)
def asr(y,sr):
    st=R.create_stream();st.accept_waveform(16000,librosa.resample(y.astype(np.float32),orig_sr=sr,target_sr=16000));R.decode_stream(st);return st.result.text
# (name, [(spoken, caption)])
SEG=[
("intro",[("Goedenavond, en fijne kerst!","Goedenavond, en fijne kerst!"),("Dit is jouw bitcoin update, van vrijdag vijfentwintig december.","Dit is jouw bitcoin-update van vrijdag 25 december.")]),
("price",[("Bitcoin staat nu rond de negenenveertigduizend vierhonderd dollar.","Bitcoin staat nu rond de 49.400 dollar."),("Dat is twee procent hoger dan gisteren.","Dat is 2 procent hoger dan gisteren.")]),
("day",[("Vanochtend tikte de koers bijna vijftigduizend zevenhonderd dollar aan.","Vanochtend tikte de koers bijna 50.700 dollar aan."),("Daarna zakte bitcoin weer onder de vijftigduizend.","Daarna zakte bitcoin weer onder de 50.000.")]),
("trend",[("Over zeven dagen staat bitcoin acht procent in de plus.","Over 7 dagen staat bitcoin 8 procent in de plus."),("Maar over dertig dagen is het nog steeds achttien procent verlies.","Maar over 30 dagen is het nog steeds 18 procent verlies.")]),
("mood",[("Het sentiment blijft voorzichtig.","Het sentiment blijft voorzichtig."),("De angst- en hebzuchtindex staat op twaalf: extreme angst.","De angst- en hebzuchtindex staat op 12: extreme angst.")]),
("outro",[("Dat was de markt van vandaag.","Dat was de markt van vandaag."),("Dit is informatie, geen financieel advies. Tot de volgende keer!","Dit is informatie, geen financieel advies. Tot de volgende keer!")])]
NUM={'twee':'2','zeven':'7','acht':'8','twaalf':'12','achttien':'18','dertig':'30','vijfentwintig':'25'}
def norm(x):
    x=x.lower().replace('%',' procent').replace('$','');x=re.sub(r'(?<=\d)[. ](?=\d{3})','',x);return re.sub(r'[^a-z0-9]','',' '.join(NUM.get(w,w) for w in re.findall(r"[\w]+",x)))
def trim(y,sr):
    i=np.where(np.abs(y)>.012*np.abs(y).max())[0];return y[max(0,i[0]-int(.02*sr)):i[-1]+int(.06*sr)]
audio=[];t=0;segs=[]
def add(x,sr):
    global t;audio.append(x);t+=len(x)/sr
SR=T.sample_rate;add(np.zeros(int(.9*SR)),SR)
for name,lines in SEG:
    s0=t;cl=[]
    for text,cap in lines:
        best=None
        for k in range(12):
            y,sr=say(text,SID,1.0+(-.03,0,.03,.05)[k%4]);y=trim(y,sr);h=asr(np.pad(y,(sr//4,sr//4)),sr);q=difflib.SequenceMatcher(None,norm(cap),norm(h)).ratio()
            if best is None or q>best[0]+1e-6:best=(q,y,h)
            if q==1:break
        q,y,h=best;print(f'{q:.3f} {len(y)/sr:.2f}s {h}',flush=True)
        e=np.abs(y)>.05*np.abs(y).max();y=y*.09/np.sqrt((y[e]**2).mean());n=int(.008*sr);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
        c0=t;add(y,sr);cl.append([round(c0,3),round(t,3),cap]);add(np.zeros(int(.26*sr)),sr)
    segs.append(dict(name=name,start=round(s0,3),end=round(t,3),caps=cl));add(np.zeros(int(.34*SR)),SR)
add(np.zeros(int(1.3*SR)),SR);n=int(np.ceil(t*FPS));y=np.concatenate(audio);y=np.pad(y,(0,max(0,int(n/FPS*SR)-len(y))));y*=min(1,.9/np.abs(y).max());sf.write('build/voice.wav',y,SR)
h=SR//FPS;env=np.array([np.sqrt(np.mean(y[i*h:(i+1)*h]**2)+1e-12) for i in range(n)]);env=np.minimum(1,env/np.percentile(env,95))
json.dump(dict(fps=FPS,frames=n,segs=segs,vis=[],env=[round(float(e),3) for e in env]),open('build/timeline.json','w'),ensure_ascii=False)
print('duur',round(t,2),'beeldjes',n)
