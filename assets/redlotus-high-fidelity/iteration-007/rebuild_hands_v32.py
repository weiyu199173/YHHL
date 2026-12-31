import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();A=R/'anatomy-source';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v31.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
# Recover the exact licensed MakeHuman CC0 source topology used for this original organic mesh, with same four morph factors.
# No user reference image material is projected or embedded. Recover anatomical correspondence rather than another screen-space warp.
V=[];G={};group=''
for l in (A/'base.obj').open():
 a=l.split()
 if not a:continue
 if a[0]=='v':V.append([float(x) for x in a[1:4]])
 elif a[0]=='g':group=' '.join(a[1:])
 elif a[0]=='f':G.setdefault(group,set()).update(int(x.split('/')[0])-1 for x in a[1:])
V=np.array(V);ids=sorted(G['body']);assert len(ids)==len(body.data.vertices)==13380
for name,w in [('asian-female-young',.70),('caucasian-female-young',.30),('universal-female-young-averagemuscle-averageweight',1.),('head-oval',.23)]:
 for l in (A/(name+'.target')).open():
  a=l.split()
  if len(a)==4 and a[0].isdigit():V[int(a[0])]+=w*np.array([float(x) for x in a[1:]])
ys=V[ids,1];sc=1.7/(ys.max()-ys.min());top=ys.max();P=np.column_stack((V[:,0]*sc,-(V[:,2]-.35)*sc,.28+(V[:,1]-top)*sc));orig=P[ids]
cur=np.array([tuple(v.co) for v in body.data.vertices])
def joint(n):return P[list(G[n])].mean(0)
def norm(v):return v/max(1e-12,np.linalg.norm(v))
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def segment_dist(p,a,b):
 u=float(np.clip(np.dot(p-a,b-a)/max(1e-12,np.dot(b-a,b-a)),0,1));return np.linalg.norm(p-(a+u*(b-a))),u
def mat(n,c,r=.35,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
red=mat('V32 real fitted glove red enamel',(.38,.012,.022),.29,.48);steel=mat('V32 dark brushed finger shell seam',(.12,.15,.17),.34,.70)
black=mat('V32 black fitted glove cuff',(.022,.026,.032),.52,.19)
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def move_hidden(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def patch(name,face_indices,col,ma,offs=.0016,thickness=.0014):
 inds=sorted(set(i for k in face_indices for i in body.data.polygons[k].vertices))
 if len(inds)<5 or len(face_indices)<3:return None
 II={i:j for j,i in enumerate(inds)}
 vs=[body.data.vertices[i].co+body.data.vertices[i].normal*offs for i in inds]
 fs=[[II[i] for i in body.data.polygons[k].vertices] for k in face_indices]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(ma)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Separate fitted removable glove plate wall','SOLIDIFY');so.thickness=thickness;so.offset=0
 be=o.modifiers.new('Fine real glove plate chamfer','BEVEL');be.width=.00045;be.segments=3
 return o
stats={};contexts={}
# Left/right source name convention follows exact source coordinate sign. Restore local hand pose from true source wrist basis.
for sg,key,tag,label in [(1,'l','R','Right'),(-1,'r','L','Left')]:
 wr=joint('joint-'+key+'-hand')
 J={i:[joint(f'joint-{key}-finger-{i}-{j}') for j in range(1,5)] for i in range(1,6)}
 d=norm(J[3][-1]-wr);u0=J[5][0]-J[2][0];u=norm(u0-d*np.dot(u0,d));n=norm(np.cross(u,d))
 rel=orig-wr;t=rel@d
 mask=(sg*orig[:,0]>.36)&(t>-.035)
 anchor=(sg*orig[:,0]>.36)&(np.abs(t)<.008)
 assert anchor.sum()>10
 src=orig[anchor].mean(0);dst=cur[anchor].mean(0)
 # Target basis: descending arm and slightly inward wrist roll. Anatomical palm breadth remains source-derived.
 D=norm(np.array([sg*.04,-.075,-.996]));U0=np.array([sg*.91,.41,0.]);U=norm(U0-D*np.dot(U0,D));N=norm(np.cross(U,D))
 A0=np.column_stack((u,d,n));A1=np.column_stack((U,D,N));scale=.82
 changed=0;thumbs=0;dists=[];newpts=[]
 eligible=np.where(mask)[0]
 for i in eligible:
  p=orig[i];local=A0.T@(p-src);long=float(local[1]);lat=float(local[0])
  # Local thumb anatomical nearest-bone weighting: bend it gently toward palm instead of stretched toward the thigh.
  td=min(segment_dist(p,a,b)[0] for a,b in zip(J[1],J[1][1:]))
  od=min(segment_dist(p,a,b)[0] for j in range(2,6) for a,b in zip(J[j],J[j][1:]))
  tw=smooth((od-td+.001)/.018)*smooth((long-.018)/.045)
  if lat<0 and tw>.01:
   local[0]+=min(.013,-lat*.31)*tw;thumbs+=1
  new=dst+A1@local*scale
  # Millimetre-scale relaxed curl of finger tips as art pose, not an active skeleton.
  new[1]+=.005*smooth((long-.080)/.070)*(1-.50*tw)
  blend=smooth((t[i]+.025)/.054)
  q=cur[i]*(1-blend)+new*blend
  changed+=int(np.linalg.norm(q-cur[i])>.0001);dists.append(float(np.linalg.norm(q-cur[i])));body.data.vertices[i].co=Vector(q);newpts.append(q)
 contexts[tag]=(sg,key,J,d,u,n,wr,src,dst,mask,t,label)
 stats[tag]={'source_wrist_surface_sample_count':int(anchor.sum()),'vertices_reposed':changed,'thumb_vertices_softly_bent':thumbs,'max_displacement_mm':round(max(dists)*1000,3),'mean_displacement_mm':round(float(np.mean(dists))*1000,3),'new_wrist_anchor':list(map(float,dst))}
body.data.update()
# The old plates followed a distorted thumb pose. Hide them only in new experimental V32; previous V31 stays intact.
for tag,label in [('R','Right'),('L','Left')]:
 c=bpy.data.collections['09 '+label+' glove and individual finger panels']
 for o in list(c.objects):move_hidden(o)
 sg,key,J,d,u,n,wr,src,dst,mask,t,label=contexts[tag]
 # Dorsal surface polygon selection using original exact anatomical correspondence, then new transformed geometry.
 main=[];cuff=[];digits={}
 for poly in body.data.polygons:
  inds=list(poly.vertices)
  if not all(mask[i] for i in inds):continue
  p=np.mean(orig[inds],axis=0);long=np.dot(p-wr,d);lat=np.dot(p-wr,u);normal=poly.normal
  if normal.y>-.19:continue
  # Surface on wrist/palm. Separate actual red shape on dorsum, not a disconnected floating rectangle.
  if .019<long<.077 and abs(lat)<.033:main.append(poly.index)
  if -.002<long<.020 and abs(lat)<.030:cuff.append(poly.index)
  best=(1e9,None,None,None)
  for j in range(1,6):
   for k,(a,b) in enumerate(zip(J[j],J[j][1:])):
    dist,tt=segment_dist(p,a,b)
    if dist<best[0]:best=(dist,j,k,tt)
  dd,j,k,tt=best
  if j is not None and dd<.0135 and .10<tt<.89 and (long>.075 or j==1 and long>.028):
   digits.setdefault((j,k),[]).append(poly.index)
 mp=patch(tag+' V32 exact-anatomy dorsal scarlet glove plate',main,c,red,.002,.0017)
 cp=patch(tag+' V32 exact-anatomy fitted wrist cuff',cuff,c,black,.0018,.0016)
 count=0
 for (j,k),faces in digits.items():
  if patch(tag+' V32 independent finger '+str(j)+' phalanx '+str(k+1)+' dorsal panel',faces,c,red if k==0 else steel,.0017,.0011):count+=1
 # Ensure former hand material black, new red pieces independent.
 a=body.data.color_attributes['CostumeColor']
 for i in np.where(mask)[0]:
  w=smooth((t[i]+.005)/.045)
  p=Vector(a.data[i].color[:3]);q=Vector((.017,.020,.023));a.data[i].color=(*(p.lerp(q,w*.90)),1)
 stats[tag].update({'actual_dorsal_glove_faces':len(main),'actual_cuff_faces':len(cuff),'independent_digit_surface_panels':count})
# Save full editable model before inspecting experimental pose. Existing scene front camera stays default.
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'))
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.render.filepath='//v32-front.png';s.cycles.use_denoising=False
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v32.blend'),compress=True)
(R/'hand-study-v32.json').write_text(json.dumps({'source_body_vertices_exact_correspondence':len(ids),'source_geometry_commit':'a8bc2d54ff0ac92e78ff71431b1023eda42bf482','stats':stats,'experimental_not_yet_accepted':True},indent=2))
# Actual high detail hand close-up, physical scene rig, no concept image.
d=bpy.data.cameras.new('Experimental hand camera');cam=bpy.data.objects.new('Experimental hand camera',d);s.collection.objects.link(cam)
p=Vector((-.27,-.90,-.613));cam.location=p;cam.rotation_euler=(Vector((-.27,-.025,-.613))-p).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.24;s.camera=cam;s.render.resolution_x=700;s.render.resolution_y=900;s.cycles.samples=32;s.render.filepath=str(R/'v32-hand.png');bpy.ops.render.render(write_still=True)
