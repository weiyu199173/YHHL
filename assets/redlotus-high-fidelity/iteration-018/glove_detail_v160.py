import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v159.blend'));s=bpy.context.scene
# Purely decorative costume inlays, fitted onto the separate existing actual phalanx shells.
def mat(name,c,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
silver=mat('V160 satin dark steel fingertip cosmetic inlay',(.20,.26,.30),.65,.32)
red=mat('V160 restrained scarlet fingertip visual finish',(.40,.011,.021),.45,.30)
dg=bpy.context.evaluated_depsgraph_get();res=[]
for sg,tag in [(1,'R'),(-1,'L')]:
 for digit in range(1,6):
  for ph in (2,3):
   if ph==3 and digit not in (1,2,3):continue
   o=next(x for x in s.objects if not x.hide_render and x.name==f'{tag} V32 independent finger {digit} phalanx {ph} dorsal panel');col=o.users_collection[0]
   ev=o.evaluated_get(dg);me=ev.to_mesh();P=[ev.matrix_world@v.co for v in me.vertices];T=BVHTree.FromPolygons(P,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
   lo=[min(p[k] for p in P) for k in range(3)];hi=[max(p[k] for p in P) for k in range(3)];direction=Vector((-sg,0,0));pts=[];rows=11;cols=7;gaps=[]
   for i in range(rows):
    t=i/(rows-1);z=lo[2]+(hi[2]-lo[2])*(.22+.56*t);hits=[]
    for j in range(101):
     y=lo[1]+(hi[1]-lo[1])*j/100;p,n,k,d=T.ray_cast(Vector((sg*.70,y,z)),direction)
     if p is not None:hits.append((y,p,n))
    if len(hits)<5:break
    a,b=hits[0][0],hits[-1][0];mid=(a+b)/2;w=(b-a)*(.15+.06*math.sin(math.pi*t));row=[]
    for j in range(cols):
     y=mid+(2*j/(cols-1)-1)*w;p,n,k,d=T.ray_cast(Vector((sg*.70,y,z)),direction)
     if p is None:break
     n=n.normalized()
     if n.dot(-direction)<0:n=-n
     q=p+n*.00055;row.append(q)
    if len(row)!=cols:break
    pts.extend(row)
   if len(pts)!=rows*cols:
    res.append({'name':o.name,'status':'skipped_no_contiguous_support','actual_pts':len(pts)});continue
   F=[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(rows-1) for j in range(cols-1)]
   name=f'{tag} V160 independent fitted visual finger inlay digit {digit} phalanx {ph}';me=bpy.data.meshes.new(name);me.from_pydata(pts,[],F);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(red if ph==3 else silver)
   for f in me.polygons:f.use_smooth=True
   sol=ob.modifiers.new('small visual inlay thickness','SOLIDIFY');sol.thickness=.00035;sol.offset=0
   res.append({'name':name,'status':'fitted','actual_supported_vertices':len(pts),'actual_surface_offset_mm':.55,'original_finger_shell':o.name})
n=sum(r['status']=='fitted' for r in res);assert n>=10,n
assert len(bpy.data.images)==5
s.render.filepath='//v160-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v160.blend'),compress=True)
(R/'glove-detail-study-v160.json').write_text(json.dumps({'actual_supported_independent_inlays':n,'results':res,'original_anatomy_and_all_phalanx_shells_unchanged':True,'draft_not_accepted':True},indent=2))
