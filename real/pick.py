import sys,torch,cv2,numpy as np
from faces import gen
z=lambda q:torch.randn(512,generator=torch.Generator().manual_seed(q))
for q in map(int,sys.argv[1:]): cv2.imwrite(f'f{q}.png',cv2.cvtColor(gen(z(q)[None])[0],cv2.COLOR_RGB2BGR))
