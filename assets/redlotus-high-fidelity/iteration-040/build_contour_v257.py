"""V257: reversible anatomically localized cheek and jaw contour. No change to
ocular, lip, nasal, implant, neck, or non-skin geometry. CC0 base & existing
controllers preserved. Original reference used visually, no projected texture."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v256.blend'))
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
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
# Protect central features and the physical cheek implant/ear and the collar.
# Entire eye region z>=.143, lower neck z<=.058, central nose x<.020,
# lip-bearing mesh and jaw-to-neck underside (y>=-.038) remain fixed.
g=skin*smooth(.058,.075,z)*(1-smooth(.125,.143,z))*smooth(.020,.031,ax)*(1-smooth(-.051,-.038,y))*(1-smooth(.025,.12,mask))
# Implant on right cheek extends down to z~.133. Conservatively taper both side
# contours for |x|>.053 above .127. Bend soft anatomy beneath its placement.
g*=1-smooth(.053,.071,ax)*smooth(.119,.133,z)
# A moderately more oval contour: max 4.6 mm per side, strongest in lower
# masseter region; leave center philtrum/eyes as is. Submalar relief is modeled
# in depth rather than baked shading, and malar rise is a broad low-amplitude bump.
jaw=np.exp(-.5*((z-.098)/.022)**2)*smooth(.030,.048,ax)
malar=np.exp(-.5*((ax-.043)/.012)**2-.5*((z-.126)/.013)**2)
submalar=np.exp(-.5*((ax-.048)/.014)**2-.5*((z-.104)/.013)**2)
D=np.zeros_like(B)
D[:,0]=-np.sign(x)*g*jaw*.0046
D[:,1]=g*(.0025*submalar-.0021*malar)
# Smooth lower-outer cheek raising, not centered chin or mouth.
D[:,2]=g*.0016*np.exp(-.5*((z-.086)/.017)**2)*smooth(.026,.041,ax)
nn=np.linalg.norm(D,axis=1);changed=nn>1e-7
assert changed.sum()>100 and nn.max()<.006
assert not changed[~skin].any() and not changed[z>=.143].any() and not changed[z<=.058].any() and not changed[ax<=.020].any() and not changed[mask>=.42].any()
# Verify local edge quality after deformation, no folds from degenerate edges.
edges=np.asarray([e.vertices[:]for e in m.edges]);e0=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);P1=P+D;e1=np.linalg.norm(P1[edges[:,0]]-P1[edges[:,1]],axis=1);affected=changed[edges[:,0]]|changed[edges[:,1]];ratio=e1[affected]/np.maximum(e0[affected],1e-9);assert ratio.min()>.5 and ratio.max()<2
key=o.shape_key_add(name='V257 • reversible malar and mandibular contour',from_mix=False);key.data.foreach_set('co',(B+D).ravel());key.relative_key=ks[0];key.value=1.;key.slider_min=0;key.slider_max=1
assert all(sha(get(ks[k].data))==v['hash'] and ks[k].value==v['value'] for k,v in prev.items())
# Native anterior facial widths in actual horizontal slabs.
bands={}
for h in (.08,.09,.10,.11,.12,.13,.14,.15):
 q=skin&(abs(z-h)<.004)&(y<-.047)
 if q.sum()>2:bands[str(h)]={'native_points':int(q.sum()),'width_before_mm':float(np.ptp(P[q,0])*1000),'width_after_mm':float(np.ptp(P1[q,0])*1000)}
r={'baseline':'V256','candidate':'V257','native_mesh_vertices':n,'new_native_shape_key':key.name,'old_shape_keys':prev,'changed_native_vertices':int(changed.sum()),'max_displacement_mm':float(nn.max()*1000),'max_inward_per_side_mm':float(abs(D[:,0]).max()*1000),'max_depth_relief_mm':float(abs(D[:,1]).max()*1000),'affected_edges':int(affected.sum()),'edge_length_ratio_range':[float(ratio.min()),float(ratio.max())],'unchanged_eyes_z_ge_143mm':True,'unchanged_core_lip':True,'unchanged_central_nose':True,'unchanged_neck_and_non_skin':True,'native_anterior_face_width_bands':bands,'independently_reversible':True}
(R/'contour-anatomy-study-v257.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='old_shape_keys'},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v257.blend'),compress=True)
