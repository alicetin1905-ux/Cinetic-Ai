"""Synthesise narration + phoneme-timed visemes -> build/voice.wav, build/timeline.json"""
import glob,json,subprocess,sys,os,re,numpy as np,soundfile as sf
from piper_tts import PiperVoice
from piper_tts.config import SynthesisConfig
m=glob.glob('voice/vits*/nl*.onnx')[0]
SEG=[
("intro",["Goedenavond, en fijne kerst!","Dit is je bitcoin update van vrijdag vijfentwintig december."],["Goedenavond, en fijne kerst!","Dit is je bitcoin-update van vrijdag 25 december."]),
("price",["Bitcoin staat nu rond de negenenveertigduizend vierhonderd dollar.","Dat is twee procent hoger dan gisteren."],["Bitcoin staat nu rond de 49.400 dollar.","Dat is 2 procent hoger dan gisteren."]),
("day",["Vanochtend tikte de koers bijna vijftigduizend zevenhonderd dollar aan.","Daarna zakte hij weer onder de vijftigduizend."],["Vanochtend tikte de koers bijna 50.700 dollar aan.","Daarna zakte hij weer onder de 50.000."]),
("trend",["Over zeven dagen staat bitcoin acht procent in de plus.","Maar over dertig dagen is het nog steeds achttien procent verlies."],["Over 7 dagen staat bitcoin 8 procent in de plus.","Maar over 30 dagen is het nog steeds 18 procent verlies."]),
("mood",["Het sentiment blijft voorzichtig.","De angst en hebzucht index staat op twaalf. Dat is extreme angst."],["Het sentiment blijft voorzichtig.","De angst- en hebzuchtindex staat op 12: extreme angst."]),
("outro",["Dat was de markt van vandaag.","Dit is informatie, geen financieel advies. Tot de volgende keer!"],["Dat was de markt van vandaag.","Dit is informatie, geen financieel advies. Tot de volgende keer!"]),
]
MAP={}
for v,s in {'aa':'aɑɐʌ','E':'eɛəæ','I':'iɪj','O':'oɔɒ','U':'uʊyøœʏw','PP':'pbm','FF':'fvʋ','DD':'td','SS':'sz','CH':'ʃʒ','kk':'kɡgɣxŋhɦχ','nn':'nlɲ','RR':'rɾʀʁ'}.items():
    for c in s: MAP[c]=v
voice=PiperVoice.load(m); sr=voice.config.sample_rate
cfg=SynthesisConfig(length_scale=1.06,noise_scale=.6,noise_w_scale=.7)
audio=[np.zeros(int(.9*sr))]; t=.9; segs=[]; vis=[]; aligned=0
for name,lines,caps in SEG:
    s0=t; cl=[]
    for line,cap in zip(lines,caps):
        c0=t
        for ch in voice.synthesize(line,cfg,include_alignments=True):
            a=ch.audio_float_array; al=ch.phoneme_alignments
            if al:
                aligned+=1; x=0
                for p in al:
                    d=p.num_samples/sr
                    for c in p.phoneme:
                        if c in MAP: vis.append([round(t+x,3),round(d,3),MAP[c]])
                    x+=d
            else:
                ph=[c for c in ch.phonemes]; w=[1.5 if c in 'aeiouɑɛɔ' else .8 if c in MAP else .5 if c in ' ,.!ː' else 0 for c in ph]; k=len(a)/sr/sum(w); x=0
                for c,q in zip(ph,w):
                    if c in MAP: vis.append([round(t+x,3),round(q*k,3),MAP[c]])
                    x+=q*k
            audio.append(a); t+=len(a)/sr
            audio.append(np.zeros(int(.16*sr))); t+=int(.16*sr)/sr
        cl.append([round(c0,3),round(t-.1,3),cap])
    segs.append(dict(name=name,start=round(s0,3),end=round(t,3),caps=cl))
    audio.append(np.zeros(int(.38*sr))); t+=int(.38*sr)/sr
audio.append(np.zeros(int(1.5*sr))); t+=1.5
y=np.concatenate(audio); y=y/np.abs(y).max()*.8
sf.write('build/voice.wav',y,sr)
FPS=30;n=int(np.ceil(t*FPS)); h=sr//FPS
env=[float(np.sqrt(np.mean(y[i*h:(i+1)*h]**2)+1e-12)) if i*h<len(y) else 0 for i in range(n)]
mx=np.percentile(env,95); env=[round(min(1,e/mx),3) for e in env]
json.dump(dict(fps=FPS,frames=n,segs=segs,vis=vis,env=env),open('build/timeline.json','w'),ensure_ascii=False)
print('duration',t,'frames',n,'aligned chunks',aligned); [print(s) for s in segs]
