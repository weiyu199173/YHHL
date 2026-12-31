import bpy,json,numpy as np
from pathlib import Path
R=Path.cwd();o=bpy.data.objects['Separate organic eyes'];me=o.data;groups=json.loads((R/'eye-optics-inventory-v244.json').read_text())['components'];verts=np.array([o.matrix_world@v.co for v in me.vertices]);uv=me.uv_layers['NativeUV'];im=bpy.data.images['brown_eye.png'];pix=np.array(im.pixels[:]).reshape(im.size[1],im.size[0],4)
print('image size',list(im.size), 'alpha quantiles',np.quantile(pix[:,:,3],[0,.01,.1,.5,.9,1]).tolist())
out=[]
for g in groups:
 ids=set(g['indices']);chosen=[p for p in me.polygons if all(i in ids for i in p.vertices)]
 rows=[]
 for p in chosen:
  for li in p.loop_indices:
   vi=me.loops[li].vertex_index;u,v=uv.data[li].uv
   px=pix[min(im.size[1]-1,max(0,int(v*(im.size[1]-1)))),min(im.size[0]-1,max(0,int(u*(im.size[0]-1))))]
   rows.append([vi,u,v,*px])
 a=np.array(rows);front=verts[list(ids),1].min();select=a[verts[a[:,0].astype(int),1]<front+.003]
 out.append({'vertex_count':len(ids),'poly_count':len(chosen),'material_indices':sorted(set(p.material_index for p in chosen)),'uv_bounds':[[float(a[:,i].min()),float(a[:,i].max())]for i in [1,2]],'sampled_alpha_quantiles':np.quantile(a[:,6],[0,.1,.5,.9,1]).tolist(),'front_uv_range':[[float(select[:,i].min()),float(select[:,i].max())]for i in [1,2]],'front_rgba_mean':select[:,3:].mean(0).tolist()})
print(json.dumps(out,indent=2))
(R/'eye-uv-study-v244.json').write_text(json.dumps(out,indent=2))
