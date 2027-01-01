"""Actual V47 upper boundary + evaluated organic body surface.
Build an independent flexible rear/side collar cuff and bound top hem;
nothing touches the front chin, existing collar or hardware."""
import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v259.blend'));dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['Continuous organic body and flexible suit'];collar=bpy.data.objects['V47 independently fitted narrow high collar'];assert len(collar.data.vertices)==3584
collection=next(c for c in collar.users_collection if c.name!='Previous studies • omitted from render (recoverable)')
old=collar.data;P=np.array([list(collar.matrix_world@v.co)for v in old.vertices]);top=P[-128:];prior=P[-256:-128];origin=np.array([0.,.01,0.])
theta=np.mod(np.arctan2(top[:,0],-(top[:,1]-.01)),2*math.pi);order=np.argsort(theta)
# Native boundary sampling in actual angular order; smooth interpolation with
# both sides symmetric. Only wrap the side and rear, not the chin/front.
tt=theta[order];T=top[order];A=prior[order]
tt=np.r_[tt-2*math.pi,tt,tt+2*math.pi];T=np.tile(T,(3,1));A=np.tile(A,(3,1))
def sample_native(t,arr):return np.array([np.interp(t,tt,arr[:,i])for i in range(3)])
ev=body.evaluated_get(dg);m=ev.to_mesh();vs=[body.matrix_world@v.co for v in m.vertices];polys=[tuple(p.vertices)for p in m.polygons];bvh=BVHTree.FromPolygons(vs,polys)
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def cast(t,z):
 d=Vector((math.sin(t),-math.cos(t),0));c=Vector((0,.01,z));q,n,idx,dist=bvh.ray_cast(c+.20*d,-d,.25)
 assert q is not None and abs(q.z-z)<1e-5,(t,z)
 rad=(q-c).dot(d);assert .012<rad<.12,(t,z,rad)
 return q,n,rad,d
# Actual collar's skin-supported top edge. At low anterior angles raise 0,
# at side +12-15mm, posterior +15mm. Do not approach the eye/face or ear cup.
# The extension is physically fitted relative to each sampled actual skin ray.
ncol=108;nrow=14;theta0=math.radians(52);theta1=2*math.pi-theta0
verts=[];faces=[];uvs=[];details=[];top_path=[];gaps=[];max_panel_side=0
for j in range(ncol+1):
 t=theta0+(theta1-theta0)*j/ncol;angle=min(t,2*math.pi-t);deg=math.degrees(angle)
 p=sample_native(t,T);q=sample_native(t,A);zb=float(p[2]-.0028)
 # Lower side transition has a tapered wedge; back rises less aggressively.
 rise=.015*smooth(52,105,deg)*(1-.10*smooth(135,180,deg))
 zt=float(p[2]+rise)
 # Stay safely below the side of the ear cup; posterior only extends to 114 mm.
 zt=min(zt,.1145);zt=max(zt,zb+.0015)
 # Seam blend with actual outer native surface at the existing top.
 rtop=float(np.linalg.norm((p-origin)[:2]));rprev=float(np.linalg.norm((q-origin)[:2]))
 for k in range(nrow+1):
  v=k/nrow;z=zb+(zt-zb)*v;hit,n,r,d=cast(t,z)
  oldr=rtop
  if p[2]>q[2]+1e-5:oldr=rtop+(rprev-rtop)*max(0,min(1,(p[2]-z)/(p[2]-q[2])))
  # Preserve fitted seam overlap and converge to a 1.15 mm skin gap above it.
  blend=smooth(p[2]-.0002,p[2]+.004,z)
  seamR=max(r+.00115,oldr+.00023);rr=seamR*(1-blend)+(r+.00115)*blend
  # At the anterior edge, the panel tapers into the old material and seam.
  rr=max(rr,r+.00115)
  c=Vector((0,.01,z));co=c+d*rr
  verts.append(tuple(co));uvs.append((j/ncol,v));gaps.append((rr-r)*1000)
  if k==nrow:top_path.append(tuple(co))
 details.append({'angle_deg':math.degrees(t),'old_native_top_z_mm':float(p[2]*1000),'new_cuff_top_z_mm':zt*1000,'rise_mm':float((zt-p[2])*1000)})
for j in range(ncol):
 for k in range(nrow):
  a=j*(nrow+1)+k;b=a+nrow+1
  faces.append((a,b,b+1,a+1))
mesh=bpy.data.meshes.new('V260 fitted side-to-nape flexible cuff topology');mesh.from_pydata(verts,[],faces);mesh.update()
panel=bpy.data.objects.new('V260 independent anatomical rear and side high collar cuff',mesh);collection.objects.link(panel);mesh.materials.append(old.materials[0])
for p in mesh.polygons:p.use_smooth=True
uv=mesh.uv_layers.new(name='NativeUV')
for l in mesh.loops:uv.data[l.index].uv=uvs[l.vertex_index]
solid=panel.modifiers.new('Real inward flexible 0.55mm wall','SOLIDIFY');solid.thickness=.00055;solid.offset=-1
bev=panel.modifiers.new('Sub-millimetre rounded seam edge','BEVEL');bev.width=.00018;bev.segments=2
# Independently editable true soft bound hem, along EXACT fitted upper edge.
cu=bpy.data.curves.new('V260 independent soft top welt','CURVE');cu.dimensions='3D';cu.bevel_depth=.00055;cu.bevel_resolution=2;cu.resolution_u=3
mat=bpy.data.materials.new('V260 matte textile collar top binding');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.022,.024,.027,1);bs.inputs['Roughness'].default_value=.58;bs.inputs['Specular IOR Level'].default_value=.25;cu.materials.append(mat)
s=cu.splines.new('POLY');s.points.add(len(top_path)-1)
for j,p in enumerate(top_path):
 t=j/ncol;pt=s.points[j];pt.co=(*p,1);pt.radius=.10+.90*(math.sin(math.pi*t)**.4)
hem=bpy.data.objects.new('V260 separate compliant collar upper bound seam',cu);collection.objects.link(hem)
body_zmax=max(p[2]for p in verts);assert body_zmax<=.11451;assert min(gaps)>=1.149
# Mesh topology and fit diagnostics; independent parts and original untouched.
report={'baseline':'V259','candidate':'V260','actual_source_body':body.name,'actual_source_collar':collar.name,'actual_panel_object':panel.name,'actual_hem_object':hem.name,'ring_samples':ncol+1,'row_samples':nrow+1,'actual_panel_vertices':len(verts),'actual_panel_quads':len(faces),'actual_hem_control_points':len(top_path),'native_body_surface_radial_gap_mm':[float(min(gaps)),float(np.median(gaps)),float(max(gaps))],'min_inner_wall_radial_clearance_approx_mm':float(min(gaps)-.55),'actual_max_cuff_top_z_mm':body_zmax*1000,'actual_max_rise_mm':max(x['rise_mm']for x in details),'sampled_angular_top_profile':details,'original_collar_and_hardware_unchanged':True,'front_collar_cutout_degrees':104,'actual_flexible_wall_mm':.55,'original_material':old.materials[0].name,'original_body_reference_images_not_used':True}
(R/'nape-cuff-fit-study-v260.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items()if k!='sampled_angular_top_profile'},indent=2))
ev.to_mesh_clear();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v260.blend'),compress=True)
