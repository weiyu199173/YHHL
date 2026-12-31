import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v128.blend'));s=bpy.context.scene;col=bpy.data.collections['04 Neck collar and circular ornaments'];ob=s.objects['V47 independently fitted narrow high collar'];me=ob.data
# Actual hit tracing in the test camera identified the pale-looking trapezoid as the black V47 collar,
# not uncovered skin. Keep the geometry and material independence, revise physical optical response.
m=me.materials[0];nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.009,.012,.015,1);b.inputs['Metallic'].default_value=.015;b.inputs['Roughness'].default_value=.64;b.inputs['Specular IOR Level'].default_value=.19
tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1100;noise.inputs['Detail'].default_value=2.1;noise.inputs['Roughness'].default_value=.59;nt.links.new(tc.outputs['Object'],noise.inputs['Vector'])
bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.00012;nt.links.new(noise.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
rng=nt.nodes.new('ShaderNodeMapRange');rng.inputs['To Min'].default_value=.57;rng.inputs['To Max'].default_value=.72;nt.links.new(noise.outputs['Fac'],rng.inputs['Value']);nt.links.new(rng.outputs['Result'],b.inputs['Roughness'])
seam=bpy.data.materials.new('V129 actual graphite flexible collar stitched binding');seam.use_nodes=True;p=seam.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.018,.024,.029,1);p.inputs['Metallic'].default_value=.03;p.inputs['Roughness'].default_value=.62;p.inputs['Specular IOR Level'].default_value=.20
assert len(me.vertices)==28*128
rows=[]
for j in (9,20,24):
 P=[]
 for k in range(128):
  q=ob.matrix_world@me.vertices[j*128+k].co
  d=Vector((q.x,q.y+.004,0)).normalized();P.append(q+d*.00125)
 cu=bpy.data.curves.new('V129 independent fine collar decorative binding '+str(j),'CURVE');cu.dimensions='3D';cu.bevel_depth=.00072;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=True
 for v,q in zip(sp.points,P):v.co=(*q,1)
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o);cu.materials.append(seam);rows.append(len(P))
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v129-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v129.blend'),compress=True)
(R/'collar-response-study-v129.json').write_text(json.dumps({'actual_object':'V47 independently fitted narrow high collar','ray_hit_identified_material':'V47 fitted neck black flexible leather','new_base_color':[.009,.012,.015],'new_roughness_range':[.57,.72],'new_specular_ior_level':.19,'new_independent_curve_objects':len(rows),'actual_curve_points':sum(rows),'source_skin_and_other_parts_unchanged':True,'draft_not_accepted':True},indent=2))
