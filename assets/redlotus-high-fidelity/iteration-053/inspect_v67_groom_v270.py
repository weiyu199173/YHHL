import bpy,json,numpy as np
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];report={}
for o in hair.all_objects:
 if not (o.name.startswith('V67 actual outer crest glossy flowing ridge')or o.name.startswith('V67 individual front outer crest fiber family')or o.name.startswith('V258 independent surface microbundles V67')):continue
 m=o.data
 if o.type=='MESH':
  ring=int(m.polygons[0].vertices[2]-m.polygons[0].vertices[1]);assert len(m.vertices)%ring==0
  P=np.array([o.matrix_world@v.co for v in m.vertices]);rings=P.reshape(-1,ring,3);C=rings.mean(1);D=np.linalg.norm(rings-C[:,None,:],axis=2)
  report[o.name]={'vertices':len(m.vertices),'polygons':len(m.polygons),'ring_size':ring,'ring_count':len(C),'ring_radius_mm_range':[float(D.min()*1000),float(np.median(D)*1000),float(D.max()*1000)],'real_centers_mm':(C*1000).round(4).tolist(),'material':m.materials[0].name,'native_uv':list(m.uv_layers.keys())}
 else:
  counts=[len(s.points)for s in m.splines];report[o.name]={'splines':len(m.splines),'native_points':sum(counts),'bevel_diameter_um':m.bevel_depth*2*1e6,'material_slots':[x.name for x in m.materials],'points_per_spline_range':[min(counts),max(counts)]}
(R/'v67-groom-inventory-v269.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:{x:y for x,y in v.items()if x!='real_centers_mm'}for k,v in report.items()},indent=2))
