"""V273: independently reversible nose-surface refinement using original native CC0
delta fields and measured mixed-model anatomy, not a pasted photo or new face."""
import bpy,numpy as np,json,hashlib,os
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v272.blend'))
variant=os.environ.get('RL_VARIANT','A');o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
B=get(ks[0].data);prev={k.name:{'hash':sha(get(k.data)),'value':k.value,'relative':k.relative_key.name}for k in ks}
P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
assert len(ks)-1==48 and np.allclose(np.array(o.matrix_world),np.eye(4))
skin=np.zeros(n,bool);non=np.zeros(n,bool)
for f in m.polygons:(skin if f.material_index==1 else non)[list(f.vertices)]=True
strict=skin&~non
edges=np.asarray([e.vertices[:]for e in m.edges]);seam=skin&non;near=seam.copy();near[edges[:,0][seam[edges[:,1]]]]=True;near[edges[:,1][seam[edges[:,0]]]]=True
x,y,z=P.T;xc=x+.00055;ax=abs(xc);mask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
def sm(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3.-2.*t)
def dt(name):k=ks['Native face • '+name];return get(k.data)-get(k.relative_key.data)
base=strict.astype(float)*(~near)*(1-sm(.025,.12,mask))*sm(.110,.116,z)*(1-sm(.154,.163,z))*(1-sm(.022,.029,ax))*(1-sm(-.107,-.099,y))
# Tip and alae have separate smooth masks. Upper lip z <= .110 and inner canthus
# x > .029 or z >= .163 remain unaffected. Existing native asymmetry retained.
tip=base*sm(.116,.121,z)*(1-sm(.132,.140,z))*(1-sm(.009,.017,ax))
alar=base*sm(.112,.118,z)*(1-sm(.126,.140,z))*sm(.005,.010,ax)*(1-sm(.014,.024,ax))
bridge=base*sm(.133,.142,z)*(1-sm(.151,.160,z))*(1-sm(.010,.017,ax))
D=np.zeros_like(B)
strength={'A':(0.55,0.25,0.22,.0013,.00065,.00045),'B':(0.72,0.35,0.29,.0019,.00105,.00055)}[variant]
pw,sw,bw,retract,alar_full,lift=strength
# Restore a measured portion of nose-width reductions. The delta themselves are
# original, actual licensed morphs. Preserve their x component; don't propagate
# native z displacement into the lip / eye region.
D[:,0]+=(-pw*dt('nose-point-width-decr')[:,0]*base -sw*dt('nose-scale-horiz-decr')[:,0]*np.maximum(alar,tip) -bw*dt('nose-width2-decr')[:,0]*bridge)
# Local sculpt rounds the projected apex rather than shrinking the entire nose.
# Actual target near midline apex y=-.12169, z=.12707, alae x~10-18mm.
tip_core=tip*np.exp(-.5*(ax/.0065)**2-.5*((z-.127)/.006)**2)*sm(-.113,-.121,y)
D[:,1]+=retract*tip_core
D[:,1]-=alar_full*alar*np.exp(-.5*((ax-.011)/.005)**2)
D[:,2]+=lift*tip_core
# Preserve the actual columella/nostril edge below 114mm and pre-existing lip.
D[z<=.110]=0;D[z>=.163]=0;D[ax>=.029]=0;D[~strict]=0
nn=np.linalg.norm(D,axis=1);changed=nn>1e-7
assert changed.sum()>80 and nn.max()<.006
assert not changed[~strict].any() and not changed[z>=.163].any() and not changed[z<=.110].any() and not changed[ax>=.029].any() and not changed[mask>=.42].any()
P1=P+D;e0=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);e1=np.linalg.norm(P1[edges[:,0]]-P1[edges[:,1]],axis=1);affected=changed[edges[:,0]]|changed[edges[:,1]];ratio=e1[affected]/np.maximum(e0[affected],1e-9);assert ratio.min()>.55 and ratio.max()<1.8
m.calc_loop_triangles();tri=np.asarray([t.vertices[:]for t in m.loop_triangles]);at=changed[tri].any(axis=1)
def normals(p,t):return np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
n0=normals(P,tri[at]);n1=normals(P1,tri[at]);areas=np.linalg.norm(n0,axis=1)*np.linalg.norm(n1,axis=1);valid=areas>1e-18;cos=np.sum(n0[valid]*n1[valid],axis=1)/areas[valid];assert not (cos<0).any()
key=o.shape_key_add(name='V273 • reversible natural nasal tip alar and bridge',from_mix=False);key.data.foreach_set('co',(B+D).ravel());key.relative_key=ks[0];key.value=1.;key.slider_min=0;key.slider_max=1
assert all(sha(get(ks[k].data))==v['hash'] and ks[k].value==v['value'] for k,v in prev.items())
regions={}
for name,q in [('tip',tip>.2),('alar',alar>.2),('bridge',bridge>.2)]:
 if q.any():regions[name]={'native_points':int(q.sum()),'mean_delta_xyz_mm':(D[q].mean(0)*1000).tolist(),'max_displacement_mm':float(nn[q].max()*1000),'max_retraction_mm':float(D[q,1].max()*1000),'mean_abs_lateral_delta_mm':float(np.mean(np.abs(D[q,0]))*1000)}
r={'baseline':'V272','candidate':'V273 '+variant,'native_mesh_vertices':n,'new_native_shape_key':key.name,'old_shape_keys':prev,'changed_native_vertices':int(changed.sum()),'max_displacement_mm':float(nn.max()*1000),'max_retraction_mm':float(D[:,1].max()*1000),'max_lateral_change_mm':float(abs(D[:,0]).max()*1000),'affected_edges':int(affected.sum()),'edge_length_ratio_range':[float(ratio.min()),float(ratio.max())],'affected_triangles_valid':int(valid.sum()),'new_orientation_flips':int((cos<0).sum()),'min_triangle_normal_alignment':float(cos.min()),'strict_skin_only':True,'unchanged_lip_core_eye_non_skin_mask_and_seam':True,'actual_original_cc0_native_reverse_delta_coefficients':{'tip_width':pw,'scale_width':sw,'bridge_width':bw},'native_regions':regions,'independently_reversible':True}
(R/'nose-anatomy-study-v273.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items()if k!='old_shape_keys'},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v273.blend'),compress=True)
