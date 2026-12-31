import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v179.blend'));s=bpy.context.scene
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
mat=bpy.data.materials.new('V180 satin scarlet narrow wrist ornamental rim');mat.use_nodes=True;b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.37,.009,.020,1);b.inputs['Metallic'].default_value=.62;b.inputs['Roughness'].default_value=.29;b.inputs['Coat Weight'].default_value=.17
stats={}
# Source arm close has a narrow vivid red border at the actual wrist cuff. Derive a genuinely
# separable narrow surface band directly from existing real cuff topology, following actual
# tilted forearm axis. No physical function: digital costume trim only.
for sg,tag in [(1,'R'),(-1,'L')]:
 low=s.objects[tag+' forearm silver shell | lower_cuff'];upper=s.objects[tag+' forearm silver shell | upper_cuff'];col=low.users_collection[0];C=center(low);axis=(center(upper)-C).normalized();me=low.data;P=[low.matrix_world@v.co for v in me.vertices];ss=[(p-C).dot(axis) for p in P];mi=min(ss);ma=max(ss);assert ma-mi>.005
 nums=[poly for poly in me.polygons if .18 <= (sum(ss[k] for k in poly.vertices)/len(poly.vertices)-mi)/(ma-mi) <= .36]
 assert len(nums)>100,len(nums)
 used=sorted({k for f in nums for k in f.vertices});ids={k:i for i,k in enumerate(used)};V=[]
 for k in used:
  p=P[k];d=p-C-axis*ss[k];n=d.normalized();V.append(p+n*.0009)
 F=[tuple(ids[k] for k in f.vertices) for f in nums];name=tag+' V180 independent real lower wrist scarlet rim';me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(mat)
 for f in me.polygons:f.use_smooth=True
 sol=ob.modifiers.new('thin decorative rim thickness','SOLIDIFY');sol.thickness=.00055;sol.offset=0
 stats[tag]={'actual_original_cuff_faces_reused':len(nums),'actual_separate_rim_vertices':len(V),'actual_band_axial_width_mm':(max(ss[k] for k in used)-min(ss[k] for k in used))*1000,'actual_radial_offset_mm':.9}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v180-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v180.blend'),compress=True);(R/'lower-cuff-trim-study-v180.json').write_text(json.dumps({'actual_sides':stats,'original_cuffs_and_existing_parts_unchanged':True,'draft_not_accepted':True},indent=2))
