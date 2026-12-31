import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v178.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def tree(ob):
 dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
stats={}
# True V177 arm crop: side silver plate is visibly too narrow and tapering versus the original
# broader silver dorsal guard. Rebuild that one independent plate with real underlying shell
# support, not a flat floating slab. Keep rear/front separate armor and actual new medallion.
for sg,tag in [(1,'R'),(-1,'L')]:
 old=s.objects[tag+' long fitted brushed outer forearm accent'];edge=s.objects[tag+' long fitted brushed outer forearm accent separate edge border'];shell=s.objects[tag+' forearm silver shell | inner_shell'];col=old.users_collection[0];OT=tree(old);ST=tree(shell);D=Vector((-sg,0,0))
 def hit(T,y,z):return T.ray_cast(Vector((sg*.76,y,z)),D)[0]
 P=[old.matrix_world@Vector(v) for v in old.bound_box];y0=min(p.y for p in P);y1=max(p.y for p in P);z0=min(p.z for p in P);z1=max(p.z for p in P)
 # Find longest real visible continuous side-facing region; AABB extreme may not be a surface hit.
 runs=[];run=[]
 for j in range(201):
  z=z0+(z1-z0)*j/200; hits=sum(hit(OT,y0+(y1-y0)*k/160,z) is not None for k in range(161))
  if hits>=8:run.append(z)
  else:
   if run:runs.append(run)
   run=[]
 if run:runs.append(run)
 run=max(runs,key=len);assert len(run)>80,(tag,len(run));z0,z1=run[1],run[-2]
 rows=66;cols=41;V=[];F=[];widths=[];actual_extension=0;fallback=0
 for i in range(rows):
  z=z0+(z1-z0)*i/(rows-1);ys=[]
  for j in range(220):
   y=y0+(y1-y0)*j/219
   if hit(OT,y,z) is not None:ys.append(y)
  assert len(ys)>5,(tag,z,len(ys))
  a,b=ys[0],ys[-1];mid=(a+b)/2;w=(b-a)/2;target=w*1.34
  # Real outer guard support must exist throughout each new cross-section. Back off the extension
  # locally rather than creating a floating row. All sample points are evaluated actual surface.
  for shrink in (1,.92,.84,.76):
   aa=mid-target*shrink;bb=mid+target*shrink
   if all(hit(OT,aa+(bb-aa)*k/40,z) is not None or hit(ST,aa+(bb-aa)*k/40,z) is not None for k in range(41)):break
  else:aa=a;bb=b;fallback+=1
  widths.append(((b-a)*1000,(bb-aa)*1000))
  for k in range(cols):
   y=aa+(bb-aa)*k/(cols-1);p=hit(OT,y,z)
   if p is not None:q=p+Vector((sg*.00035,0,0))
   else:
    t=hit(ST,y,z);assert t is not None,(tag,i,k,y,z)
    valid=[yy for yy in ys if hit(ST,yy,z) is not None];assert valid,(tag,i,k)
    yold=min(valid,key=lambda yy:abs(yy-y));po=hit(OT,yold,z);so=hit(ST,yold,z)
    assert po is not None and so is not None,(tag,i,k)
    off=max(.001,min(.022,sg*(po.x-so.x)))
    q=t+Vector((sg*(off+.00035),0,0));actual_extension+=1
   V.append(q)
 for i in range(rows-1):
  for j in range(cols-1):
   a=i*cols+j;b=a+1;face=(a,b,b+cols,a+cols)
   F.append(face if sg>0 else tuple(reversed(face)))
 name=tag+' V179 broad truly fitted independent side silver forearm sleeve';me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();new=bpy.data.objects.new(name,me);col.objects.link(new);me.materials.append(old.data.materials[0])
 for f in me.polygons:f.use_smooth=True
 sol=new.modifiers.new('independent visual silver panel thickness','SOLIDIFY');sol.thickness=.0011;sol.offset=-1
 # Dark fine side bead follows actual newly fitted boundary. Old decorative edges recoverable.
 for k,label in [(0,'front'),(cols-1,'rear')]:
  cu=bpy.data.curves.new(tag+' V179 real side guard border '+label,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00085;cu.bevel_resolution=3;cu.materials.append(edge.data.materials[0]);sp=cu.splines.new('POLY');sp.points.add(rows-1)
  for i,v in enumerate(sp.points):v.co=(*(V[i*cols+k]+Vector((sg*.0003,0,0))),1)
  ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
 bpy.context.view_layer.update();NT=tree(new);nref=0;miss=0
 inlays=[ob for ob in s.objects if not ob.hide_render and ob.name.startswith(tag+' V176 independent conformal Bob forearm cosmetic inlay')];assert len(inlays)==8
 for ob in inlays:
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co;h0=hit(OT,p.y,p.z);h1=hit(NT,p.y,p.z)
   if h0 is None or h1 is None:miss+=1;continue
   q=p+Vector((h1.x-h0.x,0,0));v.co=inv@q;nref+=1
  ob.data.update()
 assert miss<10,(tag,miss,nref)
 hide(old);hide(edge)
 stats[tag]={'actual_replacement_supported_vertices':len(V),'actual_new_extension_supported_vertices':actual_extension,'actual_width_average_mm':[sum(x for x,y in widths)/len(widths),sum(y for x,y in widths)/len(widths)],'actual_rows_without_extension':fallback,'actual_existing_medallion_vertices_refitted':nref,'actual_inlay_misses':miss,'original_front_and_rear_armor_preserved':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v179-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v179.blend'),compress=True);(R/'forearm-wrap-study-v179.json').write_text(json.dumps({'actual_sides':stats,'draft_not_accepted':True},indent=2))
