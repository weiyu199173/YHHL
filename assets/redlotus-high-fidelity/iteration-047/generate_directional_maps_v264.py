"""Original mathematically generated seamless directional hair maps.
No image input, no reference pixel use. Linear color ramps encoded to sRGB.
Normal maps are tangent-space OpenGL (+Y)."""
import math,numpy as np,json,hashlib
from pathlib import Path
from PIL import Image
R=Path.cwd();out=R/'maps-v264';out.mkdir(exist_ok=True)
data=json.load(open('cap-inventory-v264.json'));prefixes={'V17 true fitted':'cap','V91 anatomically fitted':'cap','V52 contoured':'lock','V67 actual outer':'lock','V165 independent rear':'lock','V25 high gathered':'lock'}
families={}
for o in data:
 for prefix,kind in prefixes.items():
  if o['name'].startswith(prefix):
   m=o['materials'][0];families[m['name']]=dict(m,kind=kind)
assert len(families)==6
def linear_to_srgb(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
def save(name,arr):
 a=np.clip(np.round(arr*255.),0,255).astype(np.uint8);p=out/name;Image.fromarray(a,'RGB').save(p,optimize=True);return {'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'dimensions':[a.shape[1],a.shape[0]]}
maps={};normal={}
for kind,W,H,n,seed in [('cap',2048,1024,160,26401),('lock',1024,1024,34,26402)]:
 rng=np.random.default_rng(seed);u=np.arange(W,dtype=np.float64)[None,:]/W;v=np.arange(H,dtype=np.float64)[:,None]/H
 # Smooth periodic u advection yields coherent swept fine streaks rather than isotropic noise.
 adv=u+.0008*np.sin(2*np.pi*(v*1.7)+2*np.pi*u*2)+.0004*np.sin(2*np.pi*(v*4.1)-2*np.pi*u*5)
 h=np.zeros((H,W),np.float64);tonal=np.zeros_like(h)
 for m in range(18):
  f=int(rng.integers(int(n*.65),int(n*1.55)));ph=float(rng.uniform(0,2*np.pi));t=float(rng.uniform(0.3,1.3))
  h+=np.sin(2*np.pi*f*adv+ph)*(0.7+.3*np.sin(2*np.pi*v*t+ph))/math.sqrt(18)
 for m in range(12):
  f=int(rng.integers(max(4,int(n*.11)),max(9,int(n*.55))));ph=float(rng.uniform(0,2*np.pi))
  tonal+=np.sin(2*np.pi*f*adv+ph)*(0.78+.22*np.sin(2*np.pi*v*1.2+ph))/math.sqrt(12)
 h/=max(np.std(h),1e-8);tonal/=max(np.std(tonal),1e-8)
 dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*.5
 dy=np.gradient(h,axis=0)
 nx=-.21*dx/max(np.std(dx),1e-8);ny=.035*dy/max(np.std(dy),1e-8)
 N=np.stack([nx,ny,np.ones_like(nx)],axis=2);N/=np.linalg.norm(N,axis=2,keepdims=True)
 normal[kind]=save(f'v264-{kind}-directional-normal.png',(N*.5+.5))
 # Use original material hue, moderate cross-fiber variation, low amplitude along-fiber variation.
 tone=np.clip(.88+.105*tonal+.065*h,.56,1.20)
 maps[kind]=(tone,normal[kind])
result={'source':'original deterministic mathematical surface generator; no input images','generator':'generate_directional_maps_v264.py','normal_maps':normal,'families':{}}
for i,(name,m) in enumerate(sorted(families.items())):
 kind=m['kind'];tone=maps[kind][0];base=np.array(m['color'][:3])
 scale=.86 if kind=='cap' else .91
 rgb=linear_to_srgb(np.maximum(0.,base[None,None,:]*tone[:,:,None]*scale))
 info=save(f'v264-{i:02d}-{kind}-albedo.png',rgb)
 result['families'][name]={'source_material':m,'albedo':info,'normal':normal[kind],'target_roughness':max(m['roughness']+.09,.47 if kind=='lock' else .57),'target_specular':m['spec']*.76,'normal_strength':.62 if kind=='cap' else .48}
json.dump(result,open('directional-map-provenance-v264.json','w'),indent=2)
print('original maps',len(normal)+len(families),sum(p.stat().st_size for p in out.iterdir()))
