import bpy, math, random, json, hashlib, re
from pathlib import Path
from mathutils import Vector
R=Path.cwd();hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def gate(t):return smooth((t-.43)/.50)
def move(t,side,n):
 # Keep root, arch and swept top intact. At the end, direct strands
 # gently away from the eye with a minor arc; no arbitrary face-ray targeting.
 g=gate(t)
 return Vector((side*.0017*g, .0006*g*math.sin(math.pi*t), -.0004*g))
def match(o):
 if o.type!='MESH' or o.hide_render:return False
 return any(x in o.name for x in ('separated swept forehead lock','independently swept asymmetric wave','V151 asymmetric sculpted temple loose lock'))
stats=[];rng=random.Random(2332027)
for ix,o in enumerate([x for x in hair.all_objects if match(x)]):
 old_name=o.name;n=len(o.data.vertices);assert n%16==0
 nring=n//16; M=o.matrix_world; im=M.inverted().to_3x3();W=[M@v.co for v in o.data.vertices]
 assert tuple(o.data.polygons[0].vertices)==(0,1,17,16)
 centers=[sum(W[j*16:j*16+16],Vector())/16 for j in range(nring)]
 side=math.copysign(1.,centers[-1].x)
 # Reversible independent mesh deformation for supported solid strand cores.
 key=o.shape_key_add(name='V233 feathered distal taper',from_mix=False);base=o.data.shape_keys.key_blocks[0]
 maxd=0.;points=0
 for j,c in enumerate(centers):
  t=j/(nring-1);g=gate(t);factor=1.-.72*g;shift=move(t,side,ix)
  for k in range(16):
   i=j*16+k;delta=(W[i]-c)*(factor-1)+shift
   key.data[i].co=base.data[i].co+im@delta
   if delta.length>1e-7:points+=1;maxd=max(maxd,delta.length)
 key.value=1.
 if 'V151' in old_name:
  prefix=old_name.replace('asymmetric sculpted temple loose lock','real independent loose hair fibers')
  orig=bpy.data.objects[prefix]
 else:
  prefix=old_name.split(' coherent')[0]
  matches=[x for x in hair.all_objects if x.type=='CURVE' and x.name.startswith(prefix+' real filament overla') and not x.hide_render];assert len(matches)==1,(prefix,len(matches));orig=matches[0]
 assert orig.type=='CURVE' and all(sp.type=='POLY' for sp in orig.data.splines)
 # Preserve all original guides privately in same editable master archive.
 new=bpy.data.curves.new('V233 tapered flow fibers %02d'%ix,'CURVE');new.dimensions='3D';new.resolution_u=orig.data.resolution_u;new.bevel_depth=orig.data.bevel_depth;new.bevel_resolution=orig.data.bevel_resolution
 for m in orig.data.materials:new.materials.append(m)
 cuts=[];max_sway=0;source_pts=0;result_pts=0
 for k,old in enumerate(orig.data.splines):
  pts=old.points;assert len(pts)==nring,(orig.name,len(pts),nring)
  source_pts+=len(pts)
  # Hair strands end at different points; several full-length strands keep
  # the original overall silhouette. Long wisps separate in a controlled fan.
  cut=1. if rng.random()<.24 else rng.uniform(.73,.98)
  length=max(6,round((len(pts)-1)*cut)+1);cuts.append(length/len(pts));result_pts+=length
  sp=new.splines.new('POLY');sp.points.add(length-1);sp.material_index=old.material_index
  phase=rng.uniform(0,2*math.pi);lateral=rng.uniform(-.0015,.0015);depth=rng.uniform(-.00032,.00032)
  for j,v in enumerate(sp.points):
   t=j/(nring-1);u=j/(length-1);g=gate(t)
   p=orig.matrix_world@Vector(pts[j].co[:3]);c=centers[j]
   # Keep original root volume. Reduce distal radial core concentration;
   # retain physical curves rather than a single solid ribbon.
   delta=move(t,side,ix)+Vector((lateral*g*math.sin(math.pi*.5*u+phase),depth*g*math.sin(math.pi*u+phase), .00042*g*math.sin(math.pi*u+phase)))
   max_sway=max(max_sway,delta.length)
   p+=delta
   v.co=(*p,1);v.radius=max(.035,float(pts[j].radius)*(1.-.84*smooth((u-.69)/.31)))
 ob=bpy.data.objects.new('V233 individually feathered '+str(ix).zfill(2),new);hair.objects.link(ob)
 archive.objects.link(orig)
 for col in list(orig.users_collection):
  if col!=archive:col.objects.unlink(orig)
 orig.hide_render=True;orig.hide_viewport=True
 stats.append({'core':old_name,'independent_reversible_core_key':key.name,'core_points_modified':points,'actual_max_core_displacement_mm':maxd*1000,'old_overlay_archived':orig.name,'new_overlay':ob.name,'physical_splines':len(new.splines),'old_control_points':source_pts,'new_control_points':result_pts,'mean_relative_length':sum(cuts)/len(cuts),'max_sway_mm':max_sway*1000})
assert len(stats)==11,len(stats)
hashes={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images}
info={'parent':'V232','actual_modified_lock_meshes':len(stats),'actual_new_physical_splines':sum(x['physical_splines'] for x in stats),'actual_reversible_core_keys':len(stats),'actual_core_points_modified':sum(x['core_points_modified'] for x in stats),'actual_old_control_points':sum(x['old_control_points']for x in stats),'actual_new_control_points':sum(x['new_control_points']for x in stats),'actual_max_distal_core_displacement_mm':max(x['actual_max_core_displacement_mm']for x in stats),'details':stats,'five_original_texture_hashes':hashes,'head_face_body_hardware_unchanged':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v233.blend'),compress=True)
(R/'forelock-feather-study-v233.json').write_text(json.dumps(info,indent=2));print(json.dumps({k:v for k,v in info.items()if k!='details'}))
