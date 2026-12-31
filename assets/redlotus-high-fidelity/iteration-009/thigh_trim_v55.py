import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v54.blend'));s=bpy.context.scene;body=s.objects['V38 dense anatomical sculpted flexible suit shell'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
def mat(n,c,r,metal):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
black=mat('V55 low-profile black woven decorative front band',(.022,.024,.027),.65,.13);edge=mat('V55 subtle graphite stitched band edge',(.076,.084,.090),.54,.23);red=mat('V55 subtle dark red rear seam',(.14,.018,.028),.55,.08)
def tube(n,P,r,m,col):
 if len(P)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
for sign,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10A '+label+' thigh and slanted leg band'];hidden=0
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('V24 nonhorizontal anatomical black thigh belt','fine real belt binding edge')):
   hide(o);hidden+=1
 def radial(a,z,off):
  C=Vector((sign*.09,0,z));d=Vector((sign*math.cos(a),math.sin(a),0));p,n,k,t=bt.ray_cast(C,d)
  if p is None or t<.002 or t>.144:return None
  return p+d*off
 V=[];F=[];rows=[]
 # front-only tapered ornamental strip: side anchored, no invented broad horizontal rear harness.
 for i,a in enumerate(np.linspace(-math.pi+.13,.04,102)):
  t=i/101;z=-.704+.040*math.cos(float(a));wd=.0073*(.28+.72*math.sin(math.pi*t)**.55)
  p=radial(float(a),z-wd,.0027);q=radial(float(a),z+wd,.0027)
  if p is None or q is None:continue
  rows.append((p,q))
 assert len(rows)>75,(tag,len(rows))
 for p,q in rows:V.extend([p,q])
 for i in range(len(rows)-1):F.append((i*2,i*2+2,i*2+3,i*2+1))
 me=bpy.data.meshes.new(tag+' V55 actual tapered low profile front diagonal band');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(black)
 so=o.modifiers.new('real fabric thickness','SOLIDIFY');so.thickness=.0016;so.offset=0;be=o.modifiers.new('rounded fabric bound edge','BEVEL');be.width=.0005;be.segments=3
 for i in [0,1]:tube(tag+' V55 fine front decorative binding '+str(i),[r[i] for r in rows],.00048,edge,col)
 # Add delicate real tone-on-tone rear seam along outer-side contour, not broad diagonal line across the back.
 points=[]
 for t in np.linspace(0,1,54):
  a=.67+.40*float(t);z=-.591-.237*float(t);p=radial(a,z,.0014)
  if p is not None:points.append(p)
 tube(tag+' V55 finely fitted rear outer thigh garment seam',points,.00068,red,col)
 stats[tag]={'old_full_wrap_hidden':hidden,'actual_supported_front_band_rows':len(rows),'rear_outer_seam_surface_points':len(points)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v55-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v55.blend'),compress=True)
(R/'thigh-trim-study-v55.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V55 actual back lower torso inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.14,1.45,-.58);cam.rotation_euler=(Vector((0,.035,-.68))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.86;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=36;s.render.filepath=str(R/'v55-rear-waist.png');bpy.ops.render.render(write_still=True)
