import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v92.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)'];body=s.objects['Continuous organic body and flexible suit'];garment=s.objects['V38 dense anatomical sculpted flexible suit shell']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
bt=tree(body);gt=tree(garment)
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r,m):
 ma=bpy.data.materials.new(n);ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;return ma
silver=mat('V93 fitted actual shoulder satin silver decorative plate',(.57,.62,.67),.31,.86)
dark=mat('V93 dark shoulder welt decorative trim',(.021,.023,.028),.49,.30)
def shell(n,V,F,m,col,t=.0013):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Separate costume layer','SOLIDIFY');so.thickness=t;so.offset=0
 be=o.modifiers.new('Decorative softly beveled edge','BEVEL');be.width=.0004;be.segments=3
 return o
def tube(n,P,mat,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.0007;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(mat);return o
def distances(P,D):
 result=[]
 for p in P:
  q=p+D;vals=[]
  for t in (bt,gt):
   z,n,k,d=t.find_nearest(q)
   if z is not None:vals.append((q-z).dot(n))
  if vals:result.append(min(vals))
 return np.percentile(result,[0,10,25,50,90]).tolist()
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];cap=next(o for o in col.objects if o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'))
 P=[cap.matrix_world@v.co for v in cap.data.vertices];P=P[::max(1,len(P)//1000)]
 axis=Vector((sg*.55,0,.835)).normalized();before=distances(P,Vector());best=0;after=before
 # Choose the smallest common shift meeting measured lower-tail garment clearance, not arbitrary guessing.
 for k in range(0,27,2):
  d=distances(P,axis*(k/1000));best=k;after=d
  if d[1]>=.0015:break
 D=axis*(best/1000)
 group=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V46 arched asymmetric layered shoulder | ')]
 assert len(group)==11,len(group)
 hidden=[]
 for o in group:
  if any(o.name.endswith(k) for k in ('silver_front_border','silver_rear_border','top_silver_panel','top_dark_welt_a','top_dark_welt_b')):
   hidden.append(o.name);hide(o)
  else:o.location+=D
 # Replace old rolled hems as well, preserving previous geometry for comparison.
 for o in list(col.objects):
  if o.name.startswith(tag+' V77R genuinely continuous silver'):hidden.append(o.name);hide(o)
 # Bring existing decorative cable endpoints along with upper cap, never translate whole free arc.
 adjusted=0
 for o in col.objects:
  if o.hide_render or o.type!='CURVE' or not o.name.startswith(tag+' V44 ') or not any(k in o.name for k in ('silver upper shoulder curved sweep','dark rear sleeve free decorative arc')):continue
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for i,v in enumerate(sp.points):
    w=max(0,1-i/max(1,len(sp.points)*.20))**2
    if w>0:v.co=(*(inv@(o.matrix_world@Vector(v.co[:3])+D*w)),1);adjusted+=1
 ring=s.objects.get(tag+' V44 decorative end trim start 0')
 if ring:ring.location+=D
 bpy.context.view_layer.update();st=tree(cap)
 Q=[cap.matrix_world@v.co for v in cap.data.vertices];lo,hi=min(sg*p.x for p in Q),max(sg*p.x for p in Q)
 def sample(x,y):
  p,n,k,d=st.ray_cast(Vector((x,y,.2)),Vector((0,0,-1)))
  if p is None:return None
  return p+Vector((0,0,.0016))
 def make_band(name,xrange,fn):
  rows=[]
  for j in range(65):
   u=j/64;xx=xrange[0]+(xrange[1]-xrange[0])*u
   nearby=[p for p in Q if abs(sg*p.x-xx)<.0055]
   if len(nearby)<8:continue
   ys=sorted(p.y for p in nearby);valid=[];segs=[]
   for yy in np.linspace(ys[0]-.002,ys[-1]+.002,95):
    h=sample(sg*xx,float(yy))
    if h is not None:
     if not segs or not valid:segs.append([])
     segs[-1].append(float(yy));valid.append(yy)
    else:valid=[]
   if not segs:continue
   S0=max(segs,key=len);ylo,yhi=S0[0],S0[-1]
   if yhi-ylo<.024:continue
   a,b=fn(ylo,yhi,u)
   row=[sample(sg*xx,a+(b-a)*i/12) for i in range(13)]
   if all(p is not None for p in row):rows.append((j,row))
  seg=[]
  for j,row in rows:
   if not seg or j!=seg[-1][-1][0]+1:seg.append([])
   seg[-1].append((j,row))
  if not seg:return 0
  S=max(seg,key=len)
  if len(S)<15:return 0
  V=[p for _,row in S for p in row];F=[]
  for j in range(len(S)-1):
   for i in range(12):
    a=j*13+i;f=(a,a+1,a+14,a+13);F.append(f if sg<0 else tuple(reversed(f)))
  shell(tag+' V93 actual fitted '+name,V,F,silver,col,.0013)
  for i in (0,-1):tube(tag+' V93 narrow welt '+name+str(i),[row[i]+Vector((0,0,.0005)) for _,row in S],dark,col)
  return len(V)
 # Front and rear narrow silver hems on the actual cap surface, plus upper short silver block.
 x=(lo+(hi-lo)*.10,hi-(hi-lo)*.10)
 front=make_band('front shoulder crescent',x,lambda a,b,u:(a+(b-a)*.10,a+(b-a)*.22))
 rear=make_band('rear shoulder crescent',x,lambda a,b,u:(b-(b-a)*.22,b-(b-a)*.10))
 top=make_band('upper shoulder plate',(lo+(hi-lo)*.19,lo+(hi-lo)*.52),lambda a,b,u:(a+(b-a)*.35,a+(b-a)*.65))
 assert front and rear and top,(tag,front,rear,top)
 stats[tag]={'source_cap_sample_points':len(P),'before_signed_clearance_mm_at_percentiles_0_10_25_50_90':[x*1000 for x in before],'after_signed_clearance_mm_at_same_percentiles':[x*1000 for x in after],'common_shift_mm':best,'hidden_obsolete_trim':hidden,'actual_fitted_surface_vertices':[front,rear,top],'cable_points_adjusted':adjusted}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v93r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v93r.blend'),compress=True)
(R/'shoulder-refit-study-v93r.json').write_text(json.dumps({'sides':stats,'sampled_clearance_not_complete_collision_validation':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V93 actual upper shoulder inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.54,-1.0,.12);cam.rotation_euler=(Vector((0,-.02,-.15))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.62;s.camera=cam
s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v93r-shoulder.png');bpy.ops.render.render(write_still=True)
