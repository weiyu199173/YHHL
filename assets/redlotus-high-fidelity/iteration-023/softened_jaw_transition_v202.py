import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v201.blend'));s=bpy.context.scene
# True V200 portrait showed substantial better jaw taper, but its steep anterior/lateral
# transition caused a harsh cheek highlight. Use the exact V198 baseline vertices and broaden
# the side falloff over the true mandible depth; preserve all V200 shading and V201 hardware.
D=json.loads((R/'face-baseline-coordinates-v198.json').read_text())
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(p,old):
 x,y,z=p;X=abs(x)
 if z<.054 or z>.159 or y>=(.004 if old else .048):return Vector()
 front=sm((.004-y)/.033) if old else sm((.048-y)/.078)
 env=sm((z-.054)/.023)*sm((.159-z)/.030)
 jaw=.0067*g(z,.114,.033)*sm((X-.024)/.029)*env*front
 jaw+=.0021*g(z,.081,.024)*sm((X-.014)/.022)*env*front
 dx=-math.copysign(jaw,x)
 dx-=math.copysign(.0018*g(z,.104,.009)*g(X,.024,.009)*sm((-.093-y)/.015),x)
 dz=-.0015*g(z,.064,.009)*g(X,0,.015)*front*sm((z-.054)/.010)
 dz+=.0007*g(z,.080,.012)*g(X,.038,.014)*env*front
 dy=-.0009*g(z,.135,.012)*g(X,.058,.014)*env*front
 return Vector((dx,dy,dz))
stats={};mismatch=0
for name,item in D.items():
 ob=s.objects[name];assert len(ob.data.vertices)==item['total_vertices']
 M=ob.matrix_world;I=M.inverted();n=0;mx=0;off=0
 for idx,x,y,z in item['actual_face_coordinates_world_m']:
  p=Vector((x,y,z));old=p+field(p,True);goal=p+field(p,False);v=ob.data.vertices[idx];q=M@v.co
  # Original V199 discarded displacement below .025mm, so exact baseline agreement within 0.027mm.
  if (q-old).length>.00008:off+=1;continue
  d=goal-q
  if d.length<.000025:continue
  mx=max(mx,d.length);v.co=I@goal;n+=1
 ob.data.update();stats[name]={'actual_changed_points':n,'max_displacement_mm':mx*1000,'baseline_mismatch_count':off};mismatch+=off
assert mismatch==0 and stats['Continuous organic body and flexible suit']['actual_changed_points']>400
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v202-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v202.blend'),compress=True)
(R/'softened-jaw-transition-study-v202.json').write_text(json.dumps({'actual_exact_baseline_adjustment':stats,'actual_old_y_falloff_m':.033,'actual_new_y_falloff_m':.078,'original_skin_shader_uv_and_earcup_geometry_preserved':True,'draft_not_accepted':True},indent=2))
