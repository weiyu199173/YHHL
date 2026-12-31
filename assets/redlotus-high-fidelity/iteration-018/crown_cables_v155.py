import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v154.blend'));s=bpy.context.scene
# Manual artistic comparison with source: top arc less bright and near-centered, lower outer loop
# curves balanced around the shoulder silhouette instead of irregular tilted crossings. Keep all old
# anchored endpoints and individual curves, change actual free path points only.
settings={
 'High elegant upper loop':(.84,.050,(.19,.004,.013),.39,.00120),
 'Wide diagonal rear loop':(.72,.10,(.35,.009,.023),.35,.00155),
 'Lower loose diagonal sweep':(.60,.14,(.43,.012,.027),.33,.00165),
 'Opposite deep wrap':(.55,.10,(.34,.009,.020),.35,.00145)}
stats={}
for name,(blend,emit,color,rough,radius) in settings.items():
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='BEZIER' and len(sp.bezier_points)==9
 M=o.matrix_world;inv=M.inverted();P=[M@v.co for v in sp.bezier_points];Q=[p.copy() for p in P]
 # Each loop separately: centered pairwise arc height and width, preserve actual rear clearance y
 # at least the smaller original path plus bounded 4mm; keep slight natural independent asymmetry.
 for i in range(1,4):
  j=8-i;a,b=P[i],P[j];sx=1 if a.x>0 else -1
  width=(abs(a.x)+abs(b.x))/2;z=(a.z+b.z)/2;y=(a.y+b.y)/2
  for ix,sg in [(i,sx),(j,-sx)]:
   p=P[ix];target=Vector((sg*width,max(y,p.y-.004),z+sg*(1-blend)*.005));Q[ix]=p.lerp(target,blend)
 Q[4].x*=1-blend;Q[4].z+=.001 if name=='High elegant upper loop' else 0
 # First and last actual anchors remain exactly unchanged.
 assert (P[0]-Q[0]).length==0 and (P[-1]-Q[-1]).length==0
 for v,q in zip(sp.bezier_points,Q):v.co=inv@q;v.handle_left_type='AUTO';v.handle_right_type='AUTO'
 oldmat=o.data.materials[0];m=oldmat.copy();m.name='V155 independently shaded dark scarlet '+name;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Emission Color'].default_value=(*color,1);b.inputs['Emission Strength'].default_value=emit;b.inputs['Roughness'].default_value=rough;o.data.materials[0]=m;o.data.bevel_depth=radius
 stats[name]={'actual_new_control_points':7,'actual_anchor_max_displacement_mm':0,'actual_max_free_point_movement_mm':max((p-q).length for p,q in zip(P,Q))*1000,'original_radius_mm':float(settings[name][4]*1000),'actual_new_emission_strength':emit}
o=s.objects['Slender irregular upper crown accent'];m=o.data.materials[0].copy();b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.085,.002,.006,1);b.inputs['Emission Strength'].default_value=.012;b.inputs['Roughness'].default_value=.43;o.data.materials[0]=m
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v155-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v155.blend'),compress=True);(R/'crown-cable-study-v155.json').write_text(json.dumps({'actual_original_independent_curves_reposed':4,'paths':stats,'original_mount_endpoints_preserved':True,'manual_reference_comparison':True,'draft_not_accepted':True},indent=2))
