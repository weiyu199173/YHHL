"""V256: reversible native organic lip/philtrum refinement from actual V255 mesh.
All other existing shape keys, native topology, UV, materials and physical pieces preserved."""
import bpy, numpy as np, json, hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v255.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
B=get(ks[0].data);prev={k.name:{'hash':sha(get(k.data)),'value':k.value,'relative':k.relative_key.name} for k in ks}
P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
# Native mesh unit metres; actual object transform identity verified.
assert np.allclose(np.array(o.matrix_world),np.eye(4))
skin=np.zeros(n,bool)
for f in m.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
mask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
x,y,z=P.T
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
# Bound to native oral region. Treat the whole mouth as a deformable organ,
# not independent lip paint. Use actual native sculpt targets for both lip
# volumes, plus restoration of the upper vermilion Cupid's bow.
w=skin*smooth(.072,.081,z)*(1-smooth(.106,.113,z))*(1-smooth(.024,.039,np.abs(x)))*(1-smooth(-.087,-.070,y))
morphs=[
 ('Native face • mouth-lowerlip-volume-decr',-.33),
 ('Native face • mouth-upperlip-volume-decr',-.28),
 ('Native face • mouth-cupidsbow-incr',.30),
 ('Native face • mouth-scale-horiz-decr',-.10)]
D=np.zeros_like(B);components={}
for name,value in morphs:
 k=ks[name];delta=(get(k.data)-get(k.relative_key.data))*value*w[:,None];D+=delta
 components[name]={'coefficient':value,'native_points_nonzero':int((np.linalg.norm(delta,axis=1)>1e-6).sum()),'max_displacement_mm':float(np.linalg.norm(delta,axis=1).max()*1000)}
# A true shallow central philtrum groove, bounded to the skin above the upper
# vermilion, flanked by gently raised ridges. This is geometry, not makeup.
field=skin*smooth(.0975,.099,z)*(1-smooth(.107,.112,z))*(1-smooth(-.095,-.08,y))*(1-smooth(.009,.014,abs(x)))*(1-smooth(.06,.20,mask))
central=np.exp(-.5*(x/.0028)**2)
ridges=np.exp(-.5*((abs(x)-.0049)/.0021)**2)
D[:,1]+=field*(.00085*central-.00055*ridges)
nn=np.linalg.norm(D,axis=1);changed=nn>1e-7
assert changed.sum()>100 and nn.max()<.005 and not changed[~skin].any()
assert not changed[z>.113].any() and not changed[z<.072].any()
key=o.shape_key_add(name='V256 • independent oral anatomy and philtrum relief',from_mix=False)
key.data.foreach_set('co',(B+D).ravel());key.relative_key=ks[0];key.value=1.0;key.slider_min=0;key.slider_max=1
assert all(sha(get(ks[k].data))==v['hash'] and ks[k].value==v['value'] for k,v in prev.items())
# Real shape metrics using native evaluated key mix (before subdivision).
core=(mask>=.42)&skin
def stats(p):
 q=p[core];return {'lip_native_core_bounds_m':[q.min(0).tolist(),q.max(0).tolist()],'lip_width_mm':float(np.ptp(q[:,0])*1000),'lip_height_mm':float(np.ptp(q[:,2])*1000),'lip_frontmost_y_mm':float(q[:,1].min()*1000),'lip_central_front_y_mm':float(q[abs(q[:,0])<.005,1].min()*1000)}
# Confirm no new degeneracies or inverted edges in actual affected faces.
edges=np.asarray([e.vertices[:] for e in m.edges]);e0=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);P1=P+D;e1=np.linalg.norm(P1[edges[:,0]]-P1[edges[:,1]],axis=1)
affected=changed[edges[:,0]]|changed[edges[:,1]];ratio=e1[affected]/np.maximum(e0[affected],1e-9)
print('affected',changed.sum(),'max mm',nn.max()*1000,'edge ratio',ratio.min(),ratio.max(),'before',stats(P),'after',stats(P1))
assert ratio.min()>.25 and ratio.max()<3.0
# Original texture and geometry facts retained.
report={'baseline':'V255','candidate':'V256','new_native_shape_key':key.name,'old_shape_keys':prev,'native_mesh_vertices':n,'changed_native_vertices':int(changed.sum()),'max_displacement_mm':float(nn.max()*1000),'affected_edges':int(affected.sum()),'affected_edge_length_ratio_range':[float(ratio.min()),float(ratio.max())],'components':components,'original_skin_materials_and_native_uv_unchanged':True,'non_skin_vertices_changed':int(changed[~skin].sum()),'before':stats(P),'after':stats(P1),'independently_reversible':True}
(R/'oral-anatomy-study-v256.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v256.blend'),compress=True)
