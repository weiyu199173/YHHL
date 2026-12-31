import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v143.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V144 real satin separate upper lateral shin cosmetic plate',(.49,.55,.60),.34,.72);rail=mat('V144 real narrow lower silver anterior calf rail',(.38,.45,.50),.42,.68);edge=mat('V144 graphite panel edge',(.028,.035,.042),.48,.42)
def mesh(n,A,m,col,thick):
 J,K,_=A.shape;V=A.reshape(-1,3);F=[(j*K+k,j*K+k+1,(j+1)*K+k+1,(j+1)*K+k) for j in range(J-1) for k in range(K-1)]
 me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent ornamental surface thickness','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('Rounded edge','BEVEL');be.width=.0005;be.segments=3
 return len(V),len(F)
def tube(n,P,m,col,r=.0009):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
# Source side lower shin has broad upper silver diagonal cuff plus a narrow anterior descending strip,
# not a full height giant triangular silver slab. Reuse the existing actual support-fitted grid rather
# than detached synthetic panels; retain underlying independent graphite gasket and red side accent.
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell'];old=next(o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V97R source angled upper and narrow anterior silver calf shap'))
 hem=s.objects[tag+' V97R actual upper silver hem'];base=s.objects[tag+' V97R distinct black side support gasket'];assert not base.hide_render
 A=np.array([tuple(old.matrix_world@v.co) for v in old.data.vertices]);assert len(A)==65*37;A=A.reshape(65,37,3)
 # Upper 20 rows cover ~70mm of calf. Pull lower boundary outward slightly to make a real angled cuff.
 U=A[45:,:,:].copy();L=A[:49,:12,:].copy()
 U[:,:,0]+=sg*.0005;L[:,:,0]+=sg*.0001
 uf=mesh(tag+' V144 separate broad angled upper silver calf decorative plate',U,silver,col,.0023)
 lf=mesh(tag+' V144 separate narrow anterior lower silver calf rail',L,rail,col,.0018)
 tube(tag+' V144 actual upper calf dark lower boundary',[Vector(q)+Vector((sg*.0005,0,0)) for q in U[0,:,:]],edge,col)
 tube(tag+' V144 actual upper calf silver edge',[Vector(q)+Vector((sg*.0010,0,0)) for q in U[-1,:,:]],silver,col)
 tube(tag+' V144 actual lower rail dark border',[Vector(q)+Vector((sg*.0008,0,0)) for q in L[:,-1,:]],edge,col,.0007)
 hide(old);hide(hem)
 stats[tag]={'previous_full_silver_plate_archived':True,'actual_existing_dark_support_retained':base.name,'real_upper_vertices':uf[0],'real_upper_faces':uf[1],'real_lower_rail_vertices':lf[0],'real_lower_rail_faces':lf[1],'grid_geometry_reused_without_source_pixels':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v144-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v144.blend'),compress=True)
(R/'split-shin-study-v144.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
