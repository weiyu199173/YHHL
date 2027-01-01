"""V272 B: a reversible local native soft mandibular/mental contour.
Measured V271 side-ray underchin has ~58.9mm height across y=-65..-92mm;
round that shelf with a localized smooth rise, rather than uniformly raise or sharpen
the chin. Keep actual lower lip, nose, eyes, cap, hardware and seam fixed."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v271.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
B=get(ks[0].data);prev={k.name:{'hash':sha(get(k.data)),'value':k.value,'relative':k.relative_key.name}for k in ks}
P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
assert len(ks)-1==47 and np.allclose(np.array(o.matrix_world),np.eye(4))
skin=np.zeros(n,bool);non=np.zeros(n,bool)
for f in m.polygons:(skin if f.material_index==1 else non)[list(f.vertices)]=True
strict=skin&~non
edges=np.asarray([e.vertices[:]for e in m.edges]);seam=skin&non;near=seam.copy();near[edges[:,0][seam[edges[:,1]]]]=True;near[edges[:,1][seam[edges[:,0]]]]=True
x,y,z=P.T;ax=abs(x);mask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
def sm(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3.-2.*t)
def dt(name):k=ks[name];return get(k.data)-get(k.relative_key.data)
# Upper facial anatomy and actual lip control area are physically untouched.
# Lower chin gate below z=.078; lateral jaw only at |x|>.032 above z=.078.
base=strict.astype(float)*(1-sm(.025,.12,mask))*np.where(near,.35,1.)*sm(.052,.058,z)*(1-sm(.103,.111,z))*(1-sm(-.044,-.030,y))
protect=(z>=.078)&(ax<=.032);base[protect]=0
under=base*sm(-.098,-.062,y)*(1-sm(-.062,-.049,y))*(1-sm(.063,.074,z))*(1-sm(.030,.045,ax))
front=base*(1-sm(-.084,-.067,y))*(1-sm(.073,.078,z))*(1-sm(.028,.039,ax))
lateral=base*sm(.032,.041,ax)*(1-sm(.060,.076,ax))*sm(.064,.075,z)*(1-sm(.096,.108,z))
D=np.zeros_like(B)
# Use original actual licensed chin-height deformation only in the posterior
# underchin shelf; its z component is a smooth anatomical delta.
dheight=dt('Native face • chin-height-decr')*.23*under[:,None];dheight[:,0:2]=0
D+=dheight
D[:,2]+=.0016*under
# Restore a small fraction of width at the mental sides rather than sharpening.
dwidth=dt('Native face • chin-width-decr')*(-.18)*front[:,None];dwidth[:,1:]=0;D+=dwidth
# Smooth sharp side jaw with a modest native soft-jaw lateral response.
dsoft=dt('Native face • soft-jaw-shape')*.23*lateral[:,None];dsoft[:,2]*=.35;D+=dsoft
# Gentle posterior relief of the square anterior underchin corner only.
D[:,1]+=.0009*front*np.exp(-.5*((z-.063)/.006)**2-.5*((y+.100)/.008)**2)
# A restrained soft forward cheek/jaw transition (not lip or cheekbone).
D[:,1]-=.0008*lateral*np.exp(-.5*((ax-.045)/.012)**2-.5*((z-.088)/.012)**2)
D[protect]=0;D[~strict]=0
nn=np.linalg.norm(D,axis=1);changed=nn>1e-7
assert changed.sum()>80 and nn.max()<.006
assert not changed[~strict].any() and not changed[z>=.111].any() and not changed[z<=.052].any() and not changed[protect].any() and not changed[mask>=.42].any()
P1=P+D;e0=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);e1=np.linalg.norm(P1[edges[:,0]]-P1[edges[:,1]],axis=1);affected=changed[edges[:,0]]|changed[edges[:,1]];ratio=e1[affected]/np.maximum(e0[affected],1e-9);assert ratio.min()>.5 and ratio.max()<2.
m.calc_loop_triangles();tri=np.asarray([t.vertices[:]for t in m.loop_triangles]);at=changed[tri].any(axis=1)
def normals(p,t):return np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
n0=normals(P,tri[at]);n1=normals(P1,tri[at]);areas=np.linalg.norm(n0,axis=1)*np.linalg.norm(n1,axis=1);valid=areas>1e-18;cos=np.sum(n0[valid]*n1[valid],axis=1)/areas[valid];assert not (cos<0).any()
key=o.shape_key_add(name='V272 • reversible soft submental and mandibular contour',from_mix=False);key.data.foreach_set('co',(B+D).ravel());key.relative_key=ks[0];key.value=1.;key.slider_min=0;key.slider_max=1
assert all(sha(get(ks[k].data))==v['hash'] and ks[k].value==v['value'] for k,v in prev.items())
regions={}
for name,q in [('underchin_shelf',under>.2),('anterior_mental',front>.2),('lateral_jaw',lateral>.2)]:
 if q.any():regions[name]={'native_points':int(q.sum()),'mean_delta_xyz_mm':(D[q].mean(0)*1000).tolist(),'max_displacement_mm':float(nn[q].max()*1000),'max_lift_mm':float(D[q,2].max()*1000),'mean_abs_lateral_delta_mm':float(np.mean(np.abs(D[q,0]))*1000)}
r={'baseline':'V271','candidate':'V272 B','native_mesh_vertices':n,'new_native_shape_key':key.name,'old_shape_keys':prev,'changed_native_vertices':int(changed.sum()),'max_displacement_mm':float(nn.max()*1000),'max_lift_mm':float(D[:,2].max()*1000),'max_lateral_change_mm':float(abs(D[:,0]).max()*1000),'affected_edges':int(affected.sum()),'edge_length_ratio_range':[float(ratio.min()),float(ratio.max())],'affected_triangles_valid':int(valid.sum()),'new_orientation_flips':int((cos<0).sum()),'min_triangle_normal_alignment':float(cos.min()),'strict_skin_only':True,'unchanged_lip_core_eye_nose_neck_non_skin_mask_and_seam':True,'actual_original_cc0_native_delta_coefficients':{'local_chin_height':.23,'local_restore_chin_width':-.18,'local_soft_jaw':.23},'native_regions':regions,'independently_reversible':True}
(R/'jaw-anatomy-study-v272.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items()if k!='old_shape_keys'},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v272.blend'),compress=True)
