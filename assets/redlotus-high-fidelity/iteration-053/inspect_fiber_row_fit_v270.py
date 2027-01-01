import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'));out={}
for i in range(6):
 o=bpy.data.objects[f'V67 actual outer crest glossy flowing ridge {i}'];P=np.array([o.matrix_world@v.co for v in o.data.vertices]).reshape(76,9,3)
 f=bpy.data.objects[f'V67 individual front outer crest fiber family {i}'];F=np.array([[f.matrix_world@__import__('mathutils').Vector(p.co[:3])for p in s.points]for s in f.data.splines]).transpose(1,0,2)
 dist=[];u=[]
 for row,fp in zip(P,F):
  a=row[:-1];d=row[1:]-a;t=np.clip(np.sum((fp[:,None,:]-a)*d,2)/np.maximum(np.sum(d*d,1),1e-15),0,1);Q=a+t[:,:,None]*d;ds=np.linalg.norm(fp[:,None,:]-Q,axis=2);idx=ds.argmin(1);dist.extend(ds[np.arange(len(fp)),idx]*1000);u.append(((idx+t[np.arange(len(fp)),idx])/8).tolist())
 dist=np.array(dist);U=np.array(u)
 out[str(i)]={'quantile_mm':np.quantile(dist,[0,.1,.5,.9,.95,1]).tolist(),'fraction_gt_1mm':float((dist>1).mean()),'u_quantiles':np.quantile(U,[0,.1,.5,.9,1]).tolist(),'median_u_difference_longitudinal':float(np.median(np.abs(np.diff(U,axis=0))))}
print(out);(R/'v67-fiber-rowfit-v269.json').write_text(json.dumps(out,indent=2))
