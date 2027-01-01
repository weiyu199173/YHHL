"""Independent actual mesh comparison, unchanged same neutral lighting and
camera. Preserve A00/A01/A02 and create new separate anatomical scenes.
No private references, old mesh, cosmetic textures or hair."""
import bpy,json,numpy as np,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-detachable-study.blend'))
base=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=base
head=next(o for o in base.objects if 'fitted female head'in o.name)
def clone(label,name):
 scene=bpy.data.scenes.new(name);scene.world=base.world
 for o in base.objects:
  new=o.copy();new.name=label+' '+o.name
  if o.type in ('MESH','CAMERA'):new.data=o.data.copy()
  scene.collection.objects.link(new)
  if o.type=='CAMERA':scene.camera=new
  if o==head:sculpt=new
 v=np.load(D/(label+'-geometry.npz'))['vertices'];assert len(v)==len(sculpt.data.vertices)
 for q,co in zip(sculpt.data.vertices,v):q.co=co
 sculpt.data.update()
 return scene
trials=['defined','relaxed','relaxed_profile_hold'];scenes={x:clone(x,'V278 '+x+' | geometry only')for x in trials}
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.053,-.010))}
for label,s in [('baseline',base)]+list(scenes.items()):
 bpy.context.window.scene=s;s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
 c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
 for n,(direction,target)in views.items():
  target=Vector(target);c.location=target+Vector(direction);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(D/(label+'-'+n+'.png'));bpy.ops.render.render(write_still=True)
  print('RENDERED',label,n,flush=True)
 # reset front camera
 target=Vector(views['front'][1]);c.location=target+Vector(views['front'][0]);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath='//render/'
# This intermediate file is local only; final chosen scene will be kept in
# standalone reviewed deliverable; baseline unchanged in final.
bpy.context.window.scene=scenes['relaxed_profile_hold']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'V278-all-anatomy-trials-local.blend'),compress=True)
