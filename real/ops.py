"""Pure-torch replacements for BasicSR's compiled ops (CPU)."""
import os,sys,types,torch,torch.nn.functional as F
R=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[R+'/BasicSR',R+'/GFPGAN']
import basicsr.ops.fused_act.fused_act as fa
import basicsr.ops.upfirdn2d.upfirdn2d as up
def flr(x,b,s=.2,k=2**.5): return F.leaky_relu(x+b.view(1,-1,*[1]*(x.ndim-2)),s)*k
fa.fused_leaky_relu=flr
class A:
    apply=staticmethod(lambda x,b,s,k:flr(x,b,s,k))
fa.FusedLeakyReLUFunction=A
