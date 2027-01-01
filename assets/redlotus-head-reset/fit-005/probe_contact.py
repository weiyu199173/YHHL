import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'fit-004/V279-dense-sculpt-editable.blend'))
for key in ['A03','A05']:
 s=next(s for s in bpy.data.scenes if s.name.startswith(key+' |'));bpy.context.window.scene=s;bpy.context.view_layer.update()
 h=next(o for o in s.objects if o.type=='MESH' and len(o.data.vertices)>3000)
 m=h.data if key=='A03' else h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
 m.calc_loop_triangles();p=np.array([v.co[:] for v in m.vertices])*1000;t=np.array([q.vertices[:] for q in m.loop_triangles]);n=np.array([v.normal[:] for v in m.vertices]);tri=t.tolist()
 b=BVHTree.FromPolygons([Vector(q) for q in p],tri,all_triangles=True)
 pairs=np.array([(i,j) for i,j in b.overlap(b) if i<j and not set(tri[i]).intersection(tri[j])])
 tc=p[t].mean(1);tn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);tn/=np.maximum(np.linalg.norm(tn,axis=1)[:,None],1e-12)
 for k,mask in [('orbL',(tc[pairs[:,0],0]>0)&(tc[pairs[:,0],1]>3)),('oral',(tc[pairs[:,0],2]<-50))]:
  ids=np.unique(pairs[mask]);vi=np.unique(t[ids]);print(key,k,len(vi),'N',np.percentile(n[vi],[0,10,50,90,100],axis=0),'faceN',np.percentile(tn[ids],[0,10,50,90,100],axis=0),'centers',np.percentile(tc[ids],[0,10,50,90,100],axis=0),flush=True) if len(vi) else None
 np.savez_compressed(R/'fit-005'/f'{key}-probe.npz',p=p,t=t,n=n,pairs=pairs)
