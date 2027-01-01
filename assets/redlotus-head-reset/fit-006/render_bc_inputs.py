import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-006';bpy.ops.wm.open_mainfile(filepath=str(D/'neutral-source-001/neutral-head-bases-independent-scenes.blend'))
for s in bpy.data.scenes:
 if not s.name.startswith(('B_animation','C_sculpt')):continue
 bpy.context.window.scene=s;key=s.name[0];h=next(o for o in s.objects if 'neutral head subset'in o.name)
 # Use uncluttered neutral terracotta face; real separate iris material only.
 def mat(o,color,rough):
  m=bpy.data.materials.new(o.name+' diagnostic material');m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;o.data.materials.clear();o.data.materials.append(m)
 mat(h,(.46,.27,.19),.52)
 for o in s.objects:
  if '.sclera.'in o.name:mat(o,(.7,.67,.59),.38)
  if '.iris.'in o.name:mat(o,(.043,.020,.014),.43)
 c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.25;s.render.resolution_x=680;s.render.resolution_y=760;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.cycles.seed=31
 for view,loc in [('front',(0,-1.3,-.017)),('three-quarter',(-.92,-.92,-.017)),('profile',(-1.3,0,-.017))]:
  c.location=loc;c.rotation_euler=(Vector((0,0,-.017))-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'{key}-baseline-{view}.png');bpy.ops.render.render(write_still=True)
 h.data.calc_loop_triangles();ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 p=np.array([v.co[:]for v in h.data.vertices]);q=np.array([v.co[:]for v in m.vertices]);t=np.array([a.vertices[:]for a in h.data.loop_triangles]);tq=np.array([a.vertices[:]for a in m.loop_triangles]);edges=np.array([e.vertices[:]for e in h.data.edges]);np.savez_compressed(D/f'{key}-source-geometry.npz',p=p,t=t,q=q,tq=tq,edges=edges)
 ev.to_mesh_clear()
