import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v87.blend'));s=bpy.context.scene
eye=s.objects['Separate organic eyes'];body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament']
# Native licensed eye atlas: two independent iris centers in UV, from actual atlas inspection;
# remap just near the irises, preserve sclera outer seams and eye globe topology.
centers=[Vector((724/1024,1-305/1024)),Vector((299/1024,1-727/1024))]
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
uv=eye.data.uv_layers.active.data;n=0;maxd=0
for u in uv:
 p=Vector(u.uv);c=min(centers,key=lambda c:(p-c).length);d=p-c;r=d.length
 if r>.235:continue
 q=c+d*(1+.16*(1-smooth((r-.130)/.105)))
 u.uv=q;n+=1;maxd=max(maxd,(q-p).length)
assert n>0
# Slightly lower central upper lid, temple side remains unchanged. Reduce previously exaggerated aperture.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.025 or z<.155 or z>.190 or X>.070:return Vector()
 f=smooth((-.025-y)/.048)
 dz=-.00062*math.exp(-((X-.033)/.017)**4-((z-.178)/.009)**2)*smooth((z-.165)/.007)*f
 return Vector((0,0,dz))
def mesh(o):
 inv=o.matrix_world.inverted();num=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.000025:v.co=inv@(p+d);num+=1
 o.data.update();return num
stats={'actual_upper_lid_vertices':mesh(body)}
for o in face.objects:
 if o.hide_render or o==eye or not any(k in o.name.lower() for k in ('eyelid','lash')):continue
 if o.type=='MESH':stats[o.name]=mesh(o)
 elif o.type=='CURVE':
  inv=o.matrix_world.inverted();count=0
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000025:v.co=(*(inv@(p+d)),1);count+=1
  if count:stats[o.name]=count
# Lower surface specularity just slightly; the atlas remains intact.
mat=eye.data.materials[0];bs=mat.node_tree.nodes.get('Principled BSDF');old=bs.inputs['Roughness'].default_value
if not bs.inputs['Roughness'].is_linked:bs.inputs['Roughness'].default_value=max(.22,old)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v88-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v88.blend'),compress=True)
(R/'iris-expression-study-v88.json').write_text(json.dumps({'actual_uv_loops_remapped':n,'max_uv_shift':maxd,'atlas_iris_center_uv':[list(x) for x in centers],'central_iris_uv_multiplier':1.16,'maximum_upper_lid_displacement_mm':.62,'associated_geometry_points':stats,'unchanged_eye_globes':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V88 straight frontal face actual inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=840;s.render.resolution_y=840;s.cycles.samples=30;s.render.filepath=str(R/'v88-frontal-face-study.png');bpy.ops.render.render(write_still=True)
