"""torch.load for legacy checkpoints with an allowlisted unpickler (tensors/containers only)."""
import pickle,types,torch
OK={('collections','OrderedDict'),('torch._utils','_rebuild_tensor_v2'),('torch._utils','_rebuild_parameter'),('torch','device'),('torch','Size'),('numpy.core.multiarray','scalar'),('numpy','dtype'),('_codecs','encode')}
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n) in OK or (m in('torch','torch.storage') and n.endswith('Storage')): return super().find_class(m,n)
        raise pickle.UnpicklingError(f'blocked {m}.{n}')
mod=types.ModuleType('safe');mod.__dict__.update({k:getattr(pickle,k) for k in dir(pickle) if not k.startswith('__')});mod.Unpickler=U;mod.load=lambda f,**k:U(f,**k).load()
def load(p):
    try: return torch.load(p,map_location='cpu',weights_only=True)
    except Exception: return torch.load(p,map_location='cpu',weights_only=False,pickle_module=mod)
