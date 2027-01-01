"""Real V271: six existing open crest ribbons replaced by continuous closed
elliptical hair-lock volumes, retaining recoverable original native geometry
and all 900 original individually tapered curves. Derive all geometry from
actual V270 native stations; no reference pixels or replacement model."""
import bpy,numpy as np,json,math,os,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v270.blend'));DG=bpy.context.evaluated_depsgraph_get()
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def world(o,P):M=np.array(o.matrix_world);return P@M[:3,:3].T+M[:3,3]
def local(o,P):M=np.array(o.matrix_world.inverted());return P@M[:3,:3].T+M[:3,3]
def arr(d,p,w):a=np.empty(len(d)*w,dtype=np.float32);d.foreach_get(p,a);return a.reshape(-1,w)
def norm(a):
 a=np.asarray(a);return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def smooth(a,n=2):
 x=a.copy()
 for _ in range(n):
  b=x.copy();b[1:-1]=.25*x[:-2]+.5*x[1:-1]+.25*x[2:];x=b
 return x
def smoothstep(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def surface(name):
 o=bpy.data.objects[name];ev=o.evaluated_get(DG);me=ev.to_mesh();bv=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[list(p.vertices)for p in me.polygons]);ev.to_mesh_clear();return bv
body=surface('Continuous organic body and flexible suit');cap=surface('V17 true fitted continuous hair base cap')
def dist(B,p):
 q,n,_,d=B.find_nearest(Vector(p));return float((Vector(p)-q).dot(n))if q else np.nan
def archive(o):
 old=o.copy();old.name='V270 archived original '+o.name;arch.objects.link(old)
 old.hide_render=True;old.hide_viewport=True
 return old.name
K=20
theta=np.arange(K)*2*math.pi/K
report={};fields=[]
for i in range(6):
 name=f'V67 actual outer crest glossy flowing ridge {i}';o=bpy.data.objects[name];oldm=o.data
 f=bpy.data.objects[f'V67 individual front outer crest fiber family {i}'];assert len(oldm.vertices)==684 and len(oldm.polygons)==600 and len(f.data.splines)==150
 P=world(o,arr(oldm.vertices,'co',3).reshape(76,9,3))
 # Robust actual median station center; gentle length smoothing with end anchors.
 C0=np.median(P,axis=1);C=smooth(C0,2);C[[0,-1]]=C0[[0,-1]]
 T=norm(np.gradient(C,axis=0));raw=P[:,-1]-P[:,0];A=norm(raw-T*np.sum(raw*T,axis=1)[:,None])
 # Continuous orientation using projected actual transverse shape and stable
 # radial outward direction of the same head. Across direction is signed
 # toward original right column, to retain actual native UV/groom ordering.
 radial=C-np.array([0,-.012,.21]);out=norm(radial-T*np.sum(radial*T,axis=1)[:,None])
 B=norm(np.cross(T,A));sg=np.sum(B*out,axis=1)
 B[sg<0]*=-1
 # Blend radial stable normal with actual cross basis, then transport and
 # smooth. Prevent sign flips at the original anomalous crest bends.
 N=norm(.70*B+.30*out)
 for j in range(1,76):
  if np.dot(N[j],N[j-1])<0:N[j]=out[j]
 N=norm(smooth(N,3));N=norm(N-T*np.sum(N*T,axis=1)[:,None]);A2=norm(np.cross(N,T))
 sign=np.sum(A2*raw,axis=1);global_sign=1 if np.median(sign)>=0 else -1;A2*=global_sign
 # if old rows locally flipped sign, preserve continuous frame and use per-row
 # projection for fibers below, not blind old left/right indexing.
 A=A2
 trans=np.sum((P-C[:,None,:])*A[:,None,:],axis=2)
 low=trans.min(1);high=trans.max(1);W0=.5*(high-low)
 # Preserve genuine local widths, smooth the radius field across stations.
 # No global inflation. Taper the ends of the original lock to small sections.
 actual_w=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1)
 W=smooth(np.clip(W0,.0006,actual_w*.5),3)*.88
 end=np.arange(76);taper=.42+.58*smoothstep(np.minimum(end,75-end)/5)
 W*=taper;H=np.clip(W*.39,.00024,.00125)*taper
 # Body safeguards: arc sits only modestly above actual native crest row.
 # Use support ellipse center below former sheet to bound the outer silhouette.
 O=C-N*(H*.42)[:,None]
 def make_rings():
  return O[:,None,:]+A[:,None,:]*(W[:,None]*np.cos(theta))[...,None]+N[:,None,:]*(H[:,None]*np.sin(theta))[...,None]
 rings=make_rings();adjustments=0;maxadj=0.
 # Actual closed surface all vertices checked against real body. Existing
 # hair cap may intersect underside intentionally; preserve body exterior.
 for j,row in enumerate(rings):
  vals=np.array([dist(body,p)for p in row])
  d0=np.array([dist(body,p)for p in P[j]])
  target=min(.00010,float(np.nanmin(d0)))
  if np.nanmin(vals)<target-.00003:
   shift=min(.003,max(0,target-np.nanmin(vals)))
   O[j]+=N[j]*shift;adjustments+=1;maxadj=max(maxadj,shift*1000)
 rings=make_rings()
 # Real closed mesh: all 75 adjacent stations, 20 quads around, two end caps.
 verts=rings.reshape(-1,3);faces=[]
 for j in range(75):
  for k in range(K):
   kk=(k+1)%K;faces.append([j*K+k,j*K+kk,(j+1)*K+kk,(j+1)*K+k])
 faces.extend([list(reversed(range(K))),list(range(75*K,76*K))])
 # Orient normals outward independent of chosen frame sign.
 pts=verts[faces[0]];face_normal=np.cross(pts[1]-pts[0],pts[2]-pts[0]);outward=pts.mean(0)-O[0]
 if np.dot(face_normal,outward)<0:faces=[list(reversed(x))for x in faces]
 oldname=archive(o);mesh=bpy.data.meshes.new(f'V271 native closed crest volume {i:02d}');mesh.from_pydata(local(o,verts).tolist(),[],faces);mesh.update()
 mesh.materials.append(oldm.materials[0]);uv=mesh.uv_layers.new(name='V264 longitudinal groom UV')
 # Real root-aligned UV: U circumferential (tangent across), V length.
 length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))];length/=max(length[-1],1e-12)
 for poly in mesh.polygons:
  poly.use_smooth=len(poly.vertices)==4
  ids=list(poly.vertices);cols=np.array(ids)%K;seam=0 in cols and K-1 in cols and len(ids)==4
  for li,vi in zip(poly.loop_indices,ids):
   j,k=divmod(vi,K);u=k/K
   if seam and k==0:u=1.
   uv.data[li].uv=(u,float(length[j]))
 o.data=mesh
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 o['V271_geometry']='76 x 20 closed elliptical native station mesh; former open native ribbon retained recoverably'
 o['V271_archived_source']=oldname
 # Retain all actual strand path identities (150*76) and every radius/weight.
 # Map original row positions to projected actual transverse distribution in
 # the continuous new frame; then smoothly lay along actual outer half arc.
 oldf=archive(f);f.data=f.data.copy()
 F=np.array([[f.matrix_world@Vector(p.co[:3])for p in s.points]for s in f.data.splines]).transpose(1,0,2)
 assert F.shape==(76,150,3)
 # Use original closest along actual row segments for each native strand.
 U=np.empty((76,150))
 for j,(row,fp)in enumerate(zip(P,F)):
  a=row[:-1];v=row[1:]-a;t=np.clip(np.sum((fp[:,None,:]-a)*v,2)/np.maximum(np.sum(v*v,1),1e-15),0,1)
  pr=a+t[:,:,None]*v;ds=np.linalg.norm(fp[:,None,:]-pr,axis=2);idx=ds.argmin(1);ta=t[np.arange(150),idx];U[j]=(idx+ta)/8
 # Correct rare original row orientation flips relative continuous across frame.
 flips=np.sum(raw*A,axis=1)<0;U[flips]=1-U[flips]
 med=np.median(U,axis=0);sm=smooth(U,4)
 U=np.clip(.72*sm+.28*med,0,1)
 # keep original fine distribution but avoid all shafts collapsing at edges
 U=.035+.93*U
 th=np.pi*(1-U)
 NORM=norm(A[:,None,:]*(np.cos(th)/np.maximum(W[:,None],1e-9))[...,None]+N[:,None,:]*(np.sin(th)/np.maximum(H[:,None],1e-9))[...,None])
 # Slight varied centerline clearance, physically small (70um diameter).
 clear=.000085+.000045*(.5+.5*np.sin(np.arange(150)[None,:]*2.399963+i*.7+np.arange(76)[:,None]*.13))
 G=O[:,None,:]+A[:,None,:]*(W[:,None]*np.cos(th))[...,None]+N[:,None,:]*(H[:,None]*np.sin(th))[...,None]+NORM*clear[...,None]
 # Smoothly meet original native endpoints; no jump or arbitrary new hair.
 gate=smoothstep(np.minimum(end,75-end)/4);G=F+(G-F)*gate[:,None,None];G0=G.transpose(1,0,2);F0=F.transpose(1,0,2);dd=np.linalg.norm(G0-F0,axis=2)
 for k,s in enumerate(f.data.splines):
  q=arr(s.points,'co',4);q[:,:3]=local(f,G0[k]).astype(np.float32);s.points.foreach_set('co',q.ravel())
 f.data.update_tag()
 # Proof on loaded/generated actual native geometry.
 body_dist=np.array([dist(body,p)for p in verts]);old_bd=np.array([dist(body,p)for p in P.reshape(-1,3)])
 report[name]={'original_object_archive':oldname,'original_fiber_archive':oldf,'new_native_vertices':len(mesh.vertices),'new_native_faces':len(mesh.polygons),'new_station_count':76,'new_ring_points':K,'old_native_open_vertices':684,'old_native_faces':600,'new_width_mm_range':(np.quantile(W*2000,[0,.5,1])).tolist(),'new_height_mm_range':np.quantile(H*2000,[0,.5,1]).tolist(),'new_native_UV_loops':len(uv.data),'original_fiber_name':f.name,'native_fibers_preserved':len(f.data.splines),'native_points_preserved':sum(len(s.points)for s in f.data.splines),'max_fiber_delta_mm':float(dd.max()*1000),'original_endpoints_retained_exact_pre_save':bool(np.array_equal(G[[0,-1]],F[[0,-1]])),'body_min_mm_before':float(old_bd.min()*1000),'body_min_mm_after':float(body_dist.min()*1000),'new_body_vertices_negative':int((body_dist<0).sum()),'old_body_vertices_negative':int((old_bd<0).sum()),'static_row_body_safeguard_adjustments':adjustments,'max_row_adjustment_mm':maxadj,'local_frame_flip_rows':int(flips.sum())}
 # For the independent microbundle transfer use actual source/target cross-row
 # triangulation, nearest old surface and new arc at old longitudinal station.
 fields.append((P,O,A,N,W,H))
# Refit existing small V258 microbundle only where near actual old ribbon row
# surface; no arbitrary extra paths. Nearest old row segment to each point.
for o in list(bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].all_objects):
 if not o.name.startswith('V258 independent surface microbundles V67'):continue
 oldname=archive(o);o.data=o.data.copy();C=0;maxd=0
 for s in o.data.splines:
  q=arr(s.points,'co',4);P0=world(o,q[:,:3]);Q=P0.copy()
  for k,p in enumerate(P0):
   best=None
   for i,(P,O,A,N,W,H)in enumerate(fields):
    a=P[:,:-1];v=P[:,1:]-a;t=np.clip(np.sum((p-a)*v,axis=2)/np.maximum(np.sum(v*v,axis=2),1e-15),0,1);pro=a+t[...,None]*v;ds=np.linalg.norm(p-pro,axis=2);j,h=np.unravel_index(ds.argmin(),ds.shape);d=float(ds[j,h])
    if best is None or d<best[0]:best=(d,i,j,h,t[j,h],pro[j,h])
   d,i,j,h,u,pr=best
   if d>.002:continue
   P,O,A,N,W,H=fields[i];r=(h+u)/8
   if np.dot(P[j,-1]-P[j,0],A[j])<0:r=1-r
   th=math.pi*(1-(.035+.93*r));nn=norm(A[j]*math.cos(th)/max(W[j],1e-9)+N[j]*math.sin(th)/max(H[j],1e-9))
   new=O[j]+A[j]*W[j]*math.cos(th)+N[j]*H[j]*math.sin(th)+nn*.00012
   Q[k]=p+(new-pr)*min(1,max(0,(.002-d)/.001))
  delta=np.linalg.norm(Q-P0,axis=1);C+=int((delta>1e-6).sum());maxd=max(maxd,float(delta.max()*1000));q[:,:3]=local(o,Q).astype(np.float32);s.points.foreach_set('co',q.ravel())
 o.data.update_tag();report[o.name]={'original_archive':oldname,'native_microbundle_splines':len(o.data.splines),'native_moved_points':C,'max_delta_mm':maxd}
out={'baseline':'V270','candidate':'V271 A','scope':'Actual six independently editable closed 76x20 elliptical native lock volumes; original V270 open mesh and all curves recoverable; rebuild UV root-aligned; original 900 strands retained; no reference textures','objects':report}
(R/'rounded-v67-study-v271.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v271.blend'),compress=True)
