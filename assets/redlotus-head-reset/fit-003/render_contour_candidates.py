"""Render actual V278 independent contour candidates, including true uniform
eyeball model resizing around each original center. Source V277 unchanged."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-detachable-study.blend'))
base=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=base
h=next(o for o in base.objects if 'fitted female head'in o.name)
def clone(label):
 data=np.load(D/(label+'-geometry.npz'));q=data['vertices'];scale=float(data['eye_scale'])
 s=bpy.data.scenes.new('V278 '+label+' | anatomy candidate');s.world=base.world
 for o in base.objects:
  new=o.copy();new.name='V278 '+label+' '+o.name
  if o.type in ('MESH','CAMERA'):new.data=o.data.copy()
  s.collection.objects.link(new)
  if o.type=='CAMERA':s.camera=new
  if o==h:
   assert len(q)==len(new.data.vertices)
   for v,p in zip(new.data.vertices,q):v.co=p
   new.data.update()
  if o.type=='MESH'and 'eye.'in o.name:
   p=np.array([v.co[:]for v in new.data.vertices]);center=(p.min(0)+p.max(0))/2
   for vv,co in zip(new.data.vertices,center+(p-center)*scale):vv.co=co
   new.data.update()
 return s
labels=['contour_balanced','contour_reference','contour_reference_large_eye'];scenes={k:clone(k)for k in labels}
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.053,-.010))}
for label,s in scenes.items():
 bpy.context.window.scene=s;s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
 c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
 for n,(direction,target)in views.items():
  target=Vector(target);c.location=target+Vector(direction);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(D/(label+'-'+n+'.png'));bpy.ops.render.render(write_still=True)
  print('RENDERED',label,n,flush=True)
 target=Vector(views['front'][1]);c.location=target+Vector(views['front'][0]);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath='//render/'
bpy.context.window.scene=scenes['contour_reference_large_eye'];bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'V278-contour-candidates.blend'),compress=True)
