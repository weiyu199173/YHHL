import bpy,math,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path.cwd()/'fit-010';s=bpy.context.scene
for o in s.objects:
 if o.type=='MESH':o.hide_render=True
for o in s.objects:
 if o.type=='LIGHT':
  o.data.energy*=.22
s.world.node_tree.nodes['Background'].inputs[1].default_value=.24
s.view_settings.view_transform='AgX';s.view_settings.exposure=-.45
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.32
s.render.resolution_x=520;s.render.resolution_y=620;s.cycles.samples=48;s.cycles.use_denoising=False
# Actual original geometry. Separate material preview vs clay, no spline changes.
mat=bpy.data.materials['Iris chestnut'];p=mat.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.024,.012,.006,1)
for k in [4,5,8,11]:
 o=bpy.data.objects[f'V285 GNM identity {k:02d}'];o.hide_render=False
 saved=o.location.copy();o.location=(0,0,0)
 coords=np.array([v.co[:]for v in o.data.vertices]);t=Vector((0,-.014,float((coords[:,2].min()+coords[:,2].max())/2+.026)))
 for name,d in [('front',(0,-1.5,0)),('three-quarter',(-.82,-1.5,0))]:
  c.location=t+Vector(d);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'V285-candidate-{k:02d}-{name}.png');bpy.ops.render.render(write_still=True)
 o.hide_render=True;o.location=saved
print('REVIEW_DONE',flush=True)
