import bpy,json
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='recovered-master-v262.blend')
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
d=[]
for o in hair.all_objects:
 if o.name.startswith(('V165 independent rear','V25 high gathered','V25 loose long','V113 physical rear','V113 natural separate rear')) and (o.type=='MESH' or o.type=='CURVE'):
  m=o.data
  v=[o.matrix_world@q.co for q in m.vertices] if o.type=='MESH' else []
  if o.type=='MESH':
   p=m.polygons
   info={'vertices':len(v),'faces':len(p),'first_faces':[list(x.vertices) for x in p[:6]],'last_faces':[list(x.vertices) for x in p[-4:]],'p0':[list(q) for q in v[:28]],'materials':[m.name for m in m.materials]}
  else:
   s=m.splines[0]
   ps=s.bezier_points if s.type=='BEZIER' else s.points
   info={'splines':len(m.splines),'first_spline_type':s.type,'first_spline_points':len(ps),'first_spline_co':[list(o.matrix_world@Vector(p.co[:3]))for p in ps[:6]],'materials':[m.name for m in m.materials],'depth':m.bevel_depth}
  info['name']=o.name;d.append(info)
json.dump(d,open('inspect-v263.json','w'),indent=2)
