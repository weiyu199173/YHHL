"""Actual surface raycast displacement map (not an aesthetic render). At
each front-view source mesh hit, interpolate the real source-to-selected
vertex displacement. No private reference imagery or target annotations."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path.cwd()/'fit-004';g=np.load(D/'dense-source-geometry-local.npz');P=g['vertices'];T=g['triangles'];Q=np.load(D/'soft_balanced-dense-sculpt.npz')['vertices'].astype(float)*1000
disp=Q-P
tree=BVHTree.FromPolygons([Vector(v)for v in P],T.tolist(),all_triangles=True,epsilon=0)
xs=np.linspace(-65,65,520);zs=np.linspace(30,-115,580);values=np.full((len(zs),len(xs)),np.nan);shade=np.zeros_like(values)
for i,z in enumerate(zs):
 for j,x in enumerate(xs):
  hit,n,k,_=tree.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200)
  if hit is None:continue
  inds=T[k];a,b,c=P[inds];v=np.array(hit);u=b-a;w=c-a;q=v-a
  uu=u@u;uw=u@w;ww=w@w;den=uu*ww-uw*uw
  t=(ww*(q@u)-uw*(q@w))/max(den,1e-18);s=(uu*(q@w)-uw*(q@u))/max(den,1e-18)
  dd=(1-t-s)*disp[inds[0]]+t*disp[inds[1]]+s*disp[inds[2]]
  values[i,j]=np.linalg.norm(dd)
  shade[i,j]=max(.12,float(n.dot(Vector((-.35,-.72,.40)).normalized())))
np.savez_compressed(D/'displacement-map-data.npz',values=values,shade=shade)
