"""Render final actual editable scenes without changing the .blend source."""
import bpy,math
from mathutils import Vector
from pathlib import Path
import os
D=Path.cwd()/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(D/'V277-new-head-detachable-study.blend'))
def show(s,label):
 bpy.context.window.scene=s;c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
 target=Vector((0,.053,-.010));c.location=target+Vector((-1.3,0,0));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/f'{label}-profile.png');bpy.ops.render.render(write_still=True);print('RENDERED',label,'profile',flush=True)
for label,scene in [('baseline','A00 | new female source (unfitted)'),('fitted','A01 | constrained multiview fitted head'),('detachable','A02 | detachable head - planar neck interface study')]:
 show(bpy.data.scenes[scene],label)
# Close portrait in physical perspective; no false detail, filters, reference
# textures, or image synthesis. Technical light, no DOF blur hiding shape.
s=bpy.data.scenes['A02 | detachable head - planar neck interface study'];bpy.context.window.scene=s;c=s.camera;c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36
s.render.resolution_x=800;s.render.resolution_y=900;s.cycles.samples=96
target=Vector((0,-.014,-.040));direction=Vector((-.20,-.59,.015));c.location=target+direction;c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
c.data.dof.use_dof=False;s.render.filepath=str(D/'V277-face-105mm-neutral.png');bpy.ops.render.render(write_still=True);print('RENDERED 105 mm neutral portrait',flush=True)
