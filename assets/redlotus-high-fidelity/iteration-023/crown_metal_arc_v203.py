import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v202.blend'));s=bpy.context.scene;o=s.objects['Curved headband'];col=o.users_collection[0]
D=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(D);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
# Original rear view has a silver metallic crown arch with dark edges and the center
# partly covered by gathered hair. Current real rear image shows a mostly black tube.
# Fit two actual independent metallic strips to the existing curved band, leaving
# center root and black structural band intact; no source raster.
def mat(n,c,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
silver=mat('V203 satin brushed crown rear cosmetic silver',(.48,.54,.60),.75,.29)
graph=mat('V203 thin dark crown arc surround',(.032,.039,.048),.53,.38)
def hit(x,z):return T.ray_cast(Vector((x,.5,z)),Vector((0,-1,0)))
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 rows=[]
 for j in range(101):
  t=j/100;x=sg*(.021+.057*t)
  rr=[]
  for k in range(401):
   z=.168+(.307-.168)*k/400;p,n,i,d=hit(x,z)
   if p is not None:rr.append(z)
  assert len(rr)>8,(tag,x,len(rr))
  # topmost contiguous actual rear-visible cross-section of the band
  runs=[];run=[]
  for z in rr:
   if run and z-run[-1]>.00036:runs.append(run);run=[]
   run.append(z)
  if run:runs.append(run)
  run=max(runs,key=lambda a:a[-1]);assert len(run)>8
  rows.append((x,run[0],run[-1]))
 def patch(n,frac,offset,material):
  V=[];F=[];N=17
  for j,(x,lo,hi) in enumerate(rows):
   t=j/(len(rows)-1);mid=(lo+hi)/2
   # retain a dark rounded border and leave the root center uncovered
   w=(hi-lo)*frac*(.48+.52*math.sin(math.pi*t)**.45)/2
   for k in range(N):
    z=mid+w*(2*k/(N-1)-1);p,nrm,i,d=hit(x,z);assert p is not None,(tag,j,k,x,z)
    V.append(p+Vector((0,offset,0)))
  for j in range(len(rows)-1):
   for k in range(N-1):
    a=j*N+k;b=a+1;F.append((a,b,b+N,a+N))
  me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);me.materials.append(material)
  for f in me.polygons:f.use_smooth=True
  so=ob.modifiers.new('independent cosmetic shell thickness','SOLIDIFY');so.thickness=.00055;so.offset=0
  be=ob.modifiers.new('rounded metal strip edge','BEVEL');be.width=.0002;be.segments=3
  return {'actual_supported_vertices':len(V),'actual_offset_mm':offset*1000}
 stats[tag]={'support':o.name,'actual_dark_surround':patch(tag+' V203 separate dark rear crown strip border',.72,.00075,graph),'actual_silver_arc':patch(tag+' V203 separate conformal satin silver crown arc',.56,.00138,silver),'actual_band_intersection_span_mm':[min(hi-lo for x,lo,hi in rows)*1000,max(hi-lo for x,lo,hi in rows)*1000]}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v203-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v203.blend'),compress=True)
(R/'crown-metal-arc-study-v203.json').write_text(json.dumps({'actual_sides':stats,'original_black_band_earcups_crown_hair_and_cables_preserved':True,'draft_not_accepted':True},indent=2))
