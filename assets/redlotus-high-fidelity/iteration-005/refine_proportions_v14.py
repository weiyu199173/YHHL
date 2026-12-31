import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v13.blend'));s=bpy.context.scene
# Hand measured from private front three-view approximate ortho. Original image is AI-generated, not engineering CAD.
# Normalized human figure height 1.70m, crown and floor aligned; source reference pixel y values
# head top 251, shoulder 571, elbow 756, wrist 1004, fingertips 1142, waist 828, hip 1010, crotch 1096, knee 1350, ankle 1665, floor 1796.
# Body section anchors chosen from V13 measured stage and original reference, not a fixed business script.
src=np.array([-1.42,-1.385,-1.318,-1.16,-.934,-.661,-.609,-.528,-.507,-.428,-.301,-.248,-.066,.02,.28])
dst=np.array([-1.42,-1.385,-1.276,-1.134,-.929,-.700,-.648,-.568,-.548,-.470,-.354,-.276,-.072,.02,.28])
assert np.all(np.diff(src)>0) and np.all(np.diff(dst)>0)
def sm(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def warp(A):
 B=A.copy();x=A[:,0];z=A[:,2]
 B[:,2]=np.interp(z,src,dst)
 # leave outside dimensions (studio camera, crown, and floor) unmodified by endpoint interpolation.
 ii=(z<src[0])|(z>src[-1]);B[ii,2]=z[ii]
 shoulder=np.exp(-((z+.066)/.078)**4)*sm((np.abs(x)-.11)/.070);hip=np.exp(-((z+.55)/.135)**4)*sm((.205-np.abs(x))/.06)
 wrist=np.exp(-((z+.525)/.155)**4)*sm((np.abs(x)-.20)/.06)
 B[:,0]=x*(1-.04*shoulder+.055*hip)+np.sign(x)*.008*wrist
 B[:,1]=A[:,1]*(1+.025*hip)
 return B
processed=0;curves=0;verts=0;seen=set()
for o in s.objects:
 name=o.name.lower()
 if o.type=='MESH' and o.name!='Studio floor' and not any(t in name for t in ['ponytail','hair card','eyebrow','lashes','organic eyes']):
  # use full world transformation and preserve all editable component identity and original UV.
  if o.data in seen:o.data=o.data.copy()
  seen.add(o.data);a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3).astype(float)
  M=np.asarray(o.matrix_world,float);inv=np.linalg.inv(M);A=a@M[:3,:3].T+M[:3,3];w=warp(A);out=(w-inv[:3,3]*0)@inv[:3,:3].T+inv[:3,3]
  o.data.vertices.foreach_set('co',out.astype(np.float32).ravel());o.data.update();verts+=len(a);processed+=1
 elif o.type=='CURVE' and not any(t in name for t in ['hair','crown','scalp','tress','lash','eyebrow','marker','cheek','upper loop','rear loop','diagonal sweep','deep wrap','headband','wavy lock','side lock','temple','end grommet']):
  inv=o.matrix_world.inverted()
  def move(p):
   q=o.matrix_world@Vector(p);w=warp(np.array([q],float))[0];return(inv@Vector(w))
  for sp in o.data.splines:
   if sp.type=='BEZIER':
    for v in sp.bezier_points:
     a=move(v.co);b=move(v.handle_left);c=move(v.handle_right);v.co=a;v.handle_left=b;v.handle_right=c
   else:
    for v in sp.points:v.co=(*move(v.co[:3]),1)
  curves+=1
# No copy of private reference content. Preserve packed images and editability.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
(R/'proportion-study-v14.json').write_text(json.dumps({'source_fig_height_m':1.7,'reference_height_pixels':1545,'anchor_z_m_before':list(src),'anchor_z_m_target':list(dst),'processed_mesh_objects':processed,'processed_curve_objects':curves,'processed_vertices':verts,'status':'experimental approximate visual proportions, not verified CAD nor user accepted'},indent=2))
s.cycles.use_denoising=False;s.cycles.samples=36;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v14-front.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v14.blend'),compress=True)
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.filepath=str(R/('v14-'+name+'.png'));bpy.ops.render.render(write_still=True)
