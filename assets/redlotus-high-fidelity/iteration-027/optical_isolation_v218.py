import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v217.blend'))
outer=bpy.data.materials['V215 thin optical cornea • bounded Fresnel reflection'];inner=bpy.data.materials['Separate organic eyes']
c=next(n for n in outer.node_tree.nodes if n.type=='MATH' and n.operation=='MINIMUM');p=next(n for n in inner.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
sockets=['Specular IOR Level','Coat Weight','Transmission Weight','Sheen Weight','Metallic','Emission Strength']
old={n:{'value':float(p.inputs[n].default_value),'linked':p.inputs[n].is_linked} for n in sockets}
for name in sockets:
 v=p.inputs[name]
 for l in list(v.links):inner.node_tree.links.remove(l)
 v.default_value=0.
c.inputs[1].default_value=0.
assert len(bpy.data.images)==5
info={'parent':'V217','purpose':'isolate source of broad iris highlights; disable original optical reflections and transmission without changing base color or geometry','original_sockets':old,'outer_reflection_limit':0,'diagnostic_only':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v218.blend'),compress=True);(R/'optical-isolation-v218.json').write_text(json.dumps(info,indent=2))
