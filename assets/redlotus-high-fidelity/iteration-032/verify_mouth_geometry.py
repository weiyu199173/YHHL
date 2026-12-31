import bpy,os,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();v=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'))
b=bpy.data.objects['Continuous organic body and flexible suit'];ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
P=[b.matrix_world@p.co for p in me.vertices];F=[tuple(x.vertices) for x in me.polygons];tree=BVHTree.FromPolygons(P,F);ev.to_mesh_clear()
# Exact macro visualization camera orientation and physical vertical FOV.
pos=Vector((.018,-1.20,.154));forward=(Vector((0,-.035,.132))-pos).normalized()
rot=forward.to_track_quat('-Z','Y')
right=rot@Vector((1,0,0));up=rot@Vector((0,1,0));fov=36./165./2.
hits=[];front=0;behind=0;miss=0
for y in range(640,667,2):
 for x in range(326,475,7):
  dx=((x+.5)/800*2-1)*(800/960)*fov
  dy=(1-(y+.5)/960*2)*fov
  direction=(forward+right*dx+up*dy).normalized()
  p,n,i,d=tree.ray_cast(pos,direction,1.8)
  if p is None:miss+=1;hits.append([x,y,None])
  else:
   # Subject's expected front lip y~-0.105m; y>-0.05 means ray penetrated front mouth skin.
   behind+=int(p.y>-.05);front+=int(p.y<=-.05);hits.append([x,y,float(p.y)])
info={'actual_source_master':v,'fixed_same_macro_pixel_roi':[326,640,474,666],'actual_ray_count':len(hits),'actual_front_surface_hits':front,'actual_deeper_surface_hits_y_gt_minus_0_05m':behind,'actual_misses':miss,'hit_world_y':hits,'not_a_clinical_mouth_test':True}
(R/f'mouth-geometry-study-v{v}.json').write_text(json.dumps(info,indent=2));print({k:v for k,v in info.items()if k!='hit_world_y'})
