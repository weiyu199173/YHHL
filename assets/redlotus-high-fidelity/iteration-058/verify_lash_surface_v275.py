"""Actual evaluated curve sweep surface vs closest oriented body/globe/cornea surface.
This is a neutral-pose check, not collision guarantee for motion."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v275.blend'));dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
 ev=o.evaluated_get(dg);me=ev.to_mesh();P=[o.matrix_world@v.co for v in me.vertices];faces=[tuple(p.vertices)for p in me.polygons];b=BVHTree.FromPolygons(P,faces);ev.to_mesh_clear();return b
body=tree(bpy.data.objects['Continuous organic body and flexible suit'])
def ds(b,p):
 q,n,_,d=b.find_nearest(p);return (p-q).dot(n)
j=json.load(open(R/'lower-lash-build-v275.json'));out=[]
for side,g in zip(('L','R'),j['curve_groups']):
 o=bpy.data.objects[g['object']];ev=o.evaluated_get(dg);me=ev.to_mesh();P=[o.matrix_world@v.co for v in me.vertices]
 roots=np.array([r['root_world_mm']for r in g['records']])*0.001;R0=np.asarray(P);near=np.min(np.linalg.norm(R0[:,None,:]-roots[None,:,:],axis=2),axis=1)<.00009
 eye=tree(bpy.data.objects[f'V244 native isolated {side} outer cornea']);globe=tree(bpy.data.objects[f'V244 native isolated {side} inner globe'])
 b=np.array([ds(body,p)for p in P])*1000;e=np.array([ds(eye,p)for p in P])*1000;gl=np.array([ds(globe,p)for p in P])*1000
 rec={'object':o.name,'evaluated_vertices':len(P),'evaluated_polygons':len(me.polygons),'actual_root_zone_vertices':int(near.sum()),'nonroot_body_min_signed_mm':float(b[~near].min()),'all_cornea_min_signed_mm':float(e.min()),'all_globe_min_signed_mm':float(gl.min()),'root_body_min_signed_mm':float(b[near].min()),'nonroot_body_below_minus_0p01_mm_count':int((b[~near]<-.01).sum()),'cornea_below_minus_0p01mm_count':int((e<-.01).sum()),'globe_below_minus_0p01mm_count':int((gl<-.01).sum())}
 assert not any(rec[k] for k in ('nonroot_body_below_minus_0p01_mm_count','cornea_below_minus_0p01mm_count','globe_below_minus_0p01mm_count')),rec
 out.append(rec);ev.to_mesh_clear()
(R/'lower-lash-surface-proof-v275.json').write_text(json.dumps({'neutral_pose_actual_evaluated_surface_samples':out,'root_zone_definition_mm':.09,'penetration_tolerance_mm':.01,'not_dynamic_collision_guarantee':True},indent=2));print(out)
