import sherpa_onnx as s,glob,sys,soundfile as sf,numpy as np,librosa
D=glob.glob('voice/new/sherpa-onnx-supertonic*')[0]+'/'
m=s.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin')
T=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=m,num_threads=4)))
def say(text,sid,speed=1.0,steps=16):
    g=s.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=steps;g.extra={'lang':'nl'}
    a=T.generate(text,g);return np.array(a.samples),a.sample_rate
