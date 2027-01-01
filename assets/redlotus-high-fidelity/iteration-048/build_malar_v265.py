"""V265: reversible natural midface fullness and rounded lower cheek restoration.
Use actual existing native CC0 cheek-volume deltas and original anatomical
structure, without replacing the identity, eyes, lips, implant or old keys."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v264.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
B=get(ks[0].data);prev={k.name:{'hash':sha(get(k.data)),'value':k.value,'relative':k.relative_key.name}for k in ks}
P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
assert np.allclose(np.array(o.matrix_world),np.eye(4))
skin=np.zeros(n,bool)
for f in m.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
x,y,z=P.T;ax=abs(x);mask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
def sm(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
# Preserve eyes, surrounding hardware/implant and the neutral closed mouth.
# z 143mm and above stays fixed, medial nose and lips are outside the gate.
# Keep side ear, cheek implant zone, jaw/neck junction and skin-to-suit seam.
g=skin*sm(.075,.090,z)*(1-sm(.132,.143,z))*sm(.018,.032,ax)*(1-sm(.062,.075,ax))*(1-sm(-.046,-.033,y))*(1-sm(.025,.12,mask))
g*=1-sm(.045,.065,ax)*sm(.113,.130,z)
# Native accepted CC0 bilateral cheek-volume targets, with a moderate increase.
D=np.zeros_like(B);components={}
for name in ('Native face • l-cheek-volume-incr','Native face • r-cheek-volume-incr'):
 k=ks[name];delta=(get(k.data)-get(k.relative_key.data))*.46*g[:,None]
 D+=delta;components[name]={'coefficient':.46,'native_points_nonzero':int((np.linalg.norm(delta,axis=1)>1e-7).sum()),'max_displacement_mm':float(np.linalg.norm(delta,axis=1).max()*1000)}
# The prior sculpted submalar recess is too angular in the actual frontal render.
# Restore broad adipose/soft cheek relief toward the front, not larger jaws.
sub=np.exp(-.5*((ax-.043)/.012)**2-.5*((z-.111)/.019)**2)
malar=np.exp(-.5*((ax-.041)/.013)**2-.5*((z-.130)/.013)**2)
D[:,1]-=g*(.0030*sub+.00125*malar)
# Preserve the prior narrowed mandibular silhouette: fractionally relax lateral
# expansion where cheek shape blends into the lower jaw.
D[:,0]*=.68
# Make the resulting contour softer across the face rather than pulling on mouth corners.
D[:,2]*=.7
nn=np.linalg.norm(D,axis=1);changed=nn>1e-7
assert changed.sum()>150 and nn.max()<.009
assert not changed[~skin].any() and not changed[z>=.143].any() and not changed[z<=.075].any() and not changed[ax<=.018].any() and not changed[mask>=.42].any()
edges=np.asarray([e.vertices[:]for e in m.edges]);e0=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);P1=P+D;e1=np.linalg.norm(P1[edges[:,0]]-P1[edges[:,1]],axis=1);affected=changed[edges[:,0]]|changed[edges[:,1]];ratio=e1[affected]/np.maximum(e0[affected],1e-9);assert ratio.min()>.5 and ratio.max()<2.0
# Native triangles orientation check: no local affected triangle flips.
m.calc_loop_triangles();tri=np.asarray([t.vertices[:]for t in m.loop_triangles]);at=changed[tri].any(axis=1)
def normals(p,t):return np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
n0=normals(P,tri[at]);n1=normals(P1,tri[at]);areas=np.linalg.norm(n0,axis=1)*np.linalg.norm(n1,axis=1);valid=areas>1e-18
cos=np.sum(n0[valid]*n1[valid],axis=1)/areas[valid];assert (cos<0).sum()==0,(cos.min(),(cos<0).sum())
key=o.shape_key_add(name='V265 • reversible natural midface fullness',from_mix=False);key.data.foreach_set('co',(B+D).ravel());key.relative_key=ks[0];key.value=1.;key.slider_min=0;key.slider_max=1
assert all(sha(get(ks[k].data))==v['hash'] and ks[k].value==v['value'] for k,v in prev.items())
# Actual native coordinates across midcheek height slices as anatomical measurements.
bands={}
for h in (.097,.105,.113,.121,.129,.137):
 q=skin&(abs(z-h)<.004)&(ax>.027)&(ax<.06)&(y<-.065)&(mask<.12)
 if q.sum()>0:bands[str(h)]={'native_points':int(q.sum()),'mean_anterior_depth_before_mm':float(-P[q,1].mean()*1000),'mean_anterior_depth_after_mm':float(-P1[q,1].mean()*1000),'max_native_forward_displacement_mm':float(-D[q,1].min()*1000)}
r={'baseline':'V264','candidate':'V265','native_mesh_vertices':n,'new_native_shape_key':key.name,'old_shape_keys':prev,'changed_native_vertices':int(changed.sum()),'max_displacement_mm':float(nn.max()*1000),'max_forward_relief_mm':float(-D[:,1].min()*1000),'max_lateral_change_mm':float(abs(D[:,0]).max()*1000),'affected_edges':int(affected.sum()),'edge_length_ratio_range':[float(ratio.min()),float(ratio.max())],'affected_triangles_valid':int(valid.sum()),'new_orientation_flips':int((cos<0).sum()),'min_triangle_normal_alignment':float(cos.min()),'original_cc0_components':components,'unchanged_eyes_z_ge_143mm':True,'unchanged_lip_core_and_central_nose':True,'unchanged_neck_and_non_skin':True,'native_midcheek_depth_bands':bands,'independently_reversible':True}
(R/'midface-anatomy-study-v265.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='old_shape_keys'},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v265.blend'),compress=True)
