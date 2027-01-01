"""Export public source A coordinates and manually identified source surface landmarks.
All annotations here refer solely to the CC0 source render, not private design art.
Camera axes match independent neutral render. Source topology intact."""
import bpy,json,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
R=Path.cwd()
bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'))
s=bpy.data.scenes['A_female_base | source-only baseline'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'neutral head subset' in o.name)
eyes=[o for o in s.objects if 'eye.' in o.name]
c=s.camera
d=bpy.context.evaluated_depsgraph_get();ev=h.evaluated_get(d);m=ev.to_mesh()
V=np.array([v.co[:] for v in m.vertices]);P=np.array([v.co[:] for v in h.data.vertices])
m.calc_loop_triangles();T=np.array([t.vertices[:] for t in m.loop_triangles]);h.data.calc_loop_triangles();BT=np.array([t.vertices[:] for t in h.data.loop_triangles]);E=np.array([e.vertices[:] for e in h.data.edges])
def vcam(view):
 loc={'front':(0,-1.3,-.022),'profile':(-1.3,0,-.022),'three-quarter':(-.92,-.92,-.022)}[view]
 c.location=loc;c.rotation_euler=(Vector((0,0,-.022))-c.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update()
def project(points):
 pts=[]
 for p in points:
  q=world_to_camera_view(s,c,Vector(p));pts.append([q.x*560,(1-q.y)*640])
 return np.array(pts)
def ray(px,py):
 m=c.matrix_world;q=c.data.view_frame(scene=s);lo=[min(k[i] for k in q)for i in [0,1]];hi=[max(k[i]for k in q)for i in [0,1]]
 o=m@Vector((lo[0]+(hi[0]-lo[0])*px/560,hi[1]-(hi[1]-lo[1])*py/640,0))
 dr=m.to_quaternion()@Vector((0,0,-1))
 ok,hit,n,index=ev.ray_cast(o,dr)
 return np.array(hit) if ok else None
# Visual source-only coordinates, surface correspondences (declared uncertainty).
fr={
 'image_left_inner_canthus':(231,275),'image_right_inner_canthus':(328,275),
 'image_left_outer_canthus':(180,272),'image_right_outer_canthus':(379,272),
 'nose_tip_center':(280,341),'image_left_alar_outer':(246,352),'image_right_alar_outer':(312,352),
 'subnasale':(280,367),'upper_lip_center':(280,413),'mouth_left_corner':(228,423),'mouth_right_corner':(331,423),
 'mouth_seam_center':(280,420),'lower_lip_center':(280,437),'chin_bottom':(280,518),
 'image_left_jaw_0':(138,391),'image_right_jaw_0':(422,391),
 'image_left_jaw_1':(156,433),'image_right_jaw_1':(404,433),
 'image_left_jaw_2':(207,493),'image_right_jaw_2':(353,493)
}
side={
 'brow_front_contour':(325,230),'nasion_bridge':(326,264),'nasal_bridge_mid':(350,304),'nose_tip':(380,337),
 'nose_base':(366,359),'subnasale':(355,367),'upper_lip_front':(358,407),'mouth_seam':(347,420),
 'lower_lip_front':(354,435),'chin_front':(332,478),'chin_bottom':(304,513)
}
out={'front':{},'side':{}}
vcam('front');fp=project(V)
for name,(x,y) in fr.items():
 # mouth seam is a narrow slit; use upper edge rather than ray through oral cavity.
 # center-line points from surface based on projection, restrict x to midsagittal
 # and choose most anterior among near-pixel candidates to avoid back or neck.
 if name in {'mouth_seam_center','chin_bottom'}:
  mask=np.abs(V[:,0])<.003
  if name=='chin_bottom':mask&=(V[:,1]<-.025)
  dd=np.linalg.norm(fp-[x,y],axis=1);dd[~mask]=1e6
  ids=np.argsort(dd)[:8];i=ids[np.argmin(dd[ids]+3*(V[ids,1]-min(V[ids,1]))/.02)]
  p=V[i]
 else:
  p=ray(x,y)
  if p is None:
   p=V[np.argmin(np.linalg.norm(fp-[x,y],axis=1))]
 out['front'][name]={'xyz':p.tolist(),'source_px':project([p])[0].tolist(),'annotation_px':[x,y]}
eyeinfo=[]
for o in eyes:
 v=np.array([x.co[:]for x in o.data.vertices]);cen=(v.max(axis=0)+v.min(axis=0))/2
 # Corneal pole coincides with forward eye center (no iris geometry in this source).
 i=np.argmin(v[:,1]);p=np.array([cen[0],v[i,1],cen[2]])
 name='image_left_pupil_center' if cen[0]<0 else 'image_right_pupil_center'
 out['front'][name]={'xyz':p.tolist(),'source_px':project([p])[0].tolist(),'annotation_px':None}
 eyeinfo.append({'name':o.name,'center':cen.tolist(),'pole':p.tolist(),'radii':((v.max(axis=0)-v.min(axis=0))/2).tolist()})
vcam('profile');sp=project(V)
for name,(x,y) in side.items():
 # Midline anatomical profile rather than potentially occluding cheek hits.
 mask=np.abs(V[:,0])<.0018
 dd=np.linalg.norm(sp-[x,y],axis=1);dd[~mask]=1e6
 j=np.argmin(dd);p=V[j]
 out['side'][name]={'xyz':p.tolist(),'source_px':sp[j].tolist(),'annotation_px':[x,y]}
p=np.array(next(q['pole']for q in eyeinfo if q['center'][0]<0))
out['side']['eye_visible_center']={'xyz':p.tolist(),'source_px':project([p])[0].tolist(),'annotation_px':None}
# neck boundary from edges with only one incident polygon
from collections import Counter
edgecounts=Counter(tuple(sorted(e))for p in h.data.polygons for e in p.edge_keys)
boundary=sorted({i for e,n in edgecounts.items()if n==1 for i in e})
np.savez_compressed(R/'source-A-public-geometry.npz',verts=P,triangles=BT,edges=E,surface_verts=V,surface_triangles=T,boundary=np.array(boundary))
json.dump({'landmarks':out,'eye_geometry':eyeinfo,'base_bounds':np.array([P.min(axis=0),P.max(axis=0)]).tolist(),'counts':{'vertices':len(P),'eval_vertices':len(V),'base_triangles':len(BT),'boundary_vertices':len(boundary)},'units':'meters, x right, y posterior, z superior'},open(R/'source-A-public-landmarks.json','w'),indent=2)
print(json.dumps({'landmarks':out,'eyes':eyeinfo,'bounds':[P.min(axis=0).tolist(),P.max(axis=0).tolist()]},indent=2))
ev.to_mesh_clear()
