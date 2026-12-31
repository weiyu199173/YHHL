import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v163.blend'));s=bpy.context.scene
# Source front and side silhouette of the four purely decorative red paths must both work. V155
# front is more centered but its active side image shows sharp hairlike rear bends at loop junctions.
# Real new independent Bezier control points retain both actual mounted endpoints and original X/Z
# front-view contour almost entirely, while distributing depth to make curved side silhouettes.
depths={
 'High elegant upper loop':[None,.043,.075,.111,.119,.143,.168,.085,None],
 'Wide diagonal rear loop':[None,.051,.091,.152,.196,.173,.134,.065,None],
 'Lower loose diagonal sweep':[None,.054,.100,.163,.191,.173,.104,.053,None],
 'Opposite deep wrap':[None,.046,.086,.144,.175,.161,.118,.057,None]}
stats={}
for name,Y in depths.items():
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='BEZIER' and len(sp.bezier_points)==9
 M=o.matrix_world;inv=M.inverted();P=[M@v.co for v in sp.bezier_points];Q=[p.copy() for p in P]
 for i in range(1,8):
  # Limit depth correction to 33 mm, enough to smooth asymmetry without pulling endpoints.
  Q[i].y+=max(-.033,min(.033,Y[i]-Q[i].y))
 # Set explicit smooth, length-limited tangents in world coordinates. In lieu of unconstrained AUTO
 # handles, this removes rear protruding pointed arcs from actual two-view geometry.
 for i,(v,q) in enumerate(zip(sp.bezier_points,Q)):
  v.co=inv@q;v.handle_left_type='FREE';v.handle_right_type='FREE'
  if i==0:
   tangent=(Q[1]-q).normalized();l=r=(Q[1]-q).length*.28
  elif i==8:
   tangent=(q-Q[7]).normalized();l=r=(q-Q[7]).length*.28
  else:
   before=q-Q[i-1];after=Q[i+1]-q;tangent=(before.normalized()+after.normalized()).normalized()
   l=min(before.length*.29,after.length*.35);r=min(after.length*.29,before.length*.35)
  v.handle_left=inv@(q-tangent*l);v.handle_right=inv@(q+tangent*r)
 stats[name]={'actual_control_points':9,'actual_anchor_displacement_mm':0,'actual_depth_adjustment_max_mm':max(abs(p.y-q.y) for p,q in zip(P,Q))*1000,'actual_front_xz_displacement_mm':0,'explicit_limited_curve_handles':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v164-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v164.blend'),compress=True)
(R/'cable-spatial-study-v164.json').write_text(json.dumps({'actual_four_existing_curves':stats,'original_mount_anchors_preserved':True,'draft_not_accepted':True},indent=2))
