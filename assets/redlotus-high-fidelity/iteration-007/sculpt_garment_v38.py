import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v37.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];char=bpy.data.collections['RED LOTUS • editable character']
col=bpy.data.collections.new('00B Independent high-resolution sculpted flexible garment');char.children.link(col)
# Capture the same actual anatomically fitted base at its render subdivision level. Preserve native UV/color,
# then make a separate sculpted suit surface; hide neither original body nor the rig-ready underlying mesh.
mods=[m for m in body.modifiers if m.type=='SUBSURF'];old=[m.levels for m in mods]
for m in mods:m.levels=m.render_levels
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
attr=me.color_attributes.get('CostumeColor');assert attr is not None and attr.domain=='POINT'
uv=me.uv_layers.get('NativeUV');assert uv is not None
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def band(z,c,w):return math.exp(-((z-c)/w)**2)
def crest(a):return math.pow(max(0,.5+.5*math.cos(a)),3.1)
def inside(p):
 x,y,z=p;X=abs(x)
 # Only visible fabric. The recovered glove pose, face, neck and footwear remain independent.
 return -.985<z<-.061 and not (X>.195 and z<-.525)
polys=[]
for poly in me.polygons:
 if poly.material_index!=0:continue
 if all(inside(me.vertices[i].co) for i in poly.vertices):polys.append(poly)
ids=sorted(set(i for p in polys for i in p.vertices));idx={i:j for j,i in enumerate(ids)};V=[];F=[];C=[];displacements=[];ridgecounts={'chest':0,'waist':0,'sleeves':0,'hips_thighs':0}
for i in ids:
 v=me.vertices[i];p=v.co.copy();n=v.normal;x,y,z=p;X=abs(x);front=smooth((-.008-y)/.075);back=smooth((y+.012)/.07)
 # Taut upper jacket folds, away from center zipper, belly plate and neck. Direction follows curved torso.
 torso=smooth((X-.048)/.036)*smooth((.153-X)/.030)
 chest=torso*band(z,-.166,.068)*(front+.65*back)
 phase=(z+.165)*149+30*X+13*y+(-.7 if x>0 else .4)
 r1=.00105*chest*(.73*crest(phase)+.27*crest(phase*1.67+1.0))
 # Curved bunches above the waist, source folds are irregular and oblique. More pronounced at side/flank.
 waist=torso*(band(z,-.355,.077)+.50*band(z,-.287,.046))*(.85*front+1.0*back)
 p2=(z+.35)*173+X*63+19*y+(.7 if x>0 else -1.)
 r2=.00195*waist*(.69*crest(p2)+.31*crest(p2*1.55+.85))
 # Bunched sleeve at elbows, asymmetrically phased around actual upper arm, not rigid forearm shells.
 arm=smooth((X-.151)/.048)*smooth((.29-X)/.027)*(band(z,-.243,.067)+.62*band(z,-.305,.046))
 p3=(z+.28)*168+X*41+38*y+(1.55 if x>0 else .2)
 r3=.0025*arm*(.68*crest(p3)+.32*crest(p3*1.7+.5))
 # Broad taut lower-garment areas: fine subtle folds around hips/upper knee, not random total-body bumps.
 leg=smooth((X-.032)/.045)*smooth((.190-X)/.036)
 hip=leg*band(z,-.575,.060)*(.55*front+.70*back)
 knee=leg*band(z,-.865,.048)*(.82*front+.55*back)
 p4=(z+.64)*160+X*54+25*y+(.6 if x>0 else -.2)
 r4=.00085*(hip+knee)*(crest(p4))
 # Taper shell offset at garment boundaries, preserve all prior hardware surface placement. No negative
 # displacement can pierce the original underneath mesh. These are real geometric folds for future baking.
 base=.00048
 d=base+min(.0032,r1+r2+r3+r4)
 q=p+n*d;V.append(q);C.append(tuple(attr.data[i].color));displacements.append(d)
 for k,r in [('chest',r1),('waist',r2),('sleeves',r3),('hips_thighs',r4)]:
  if r>.00018:ridgecounts[k]+=1
for poly in polys:F.append([idx[i] for i in poly.vertices])
# Independent high detail real sculpted clothing, retain exact interpolated original vertex color and native UV.
gm=bpy.data.meshes.new('V38 dense anatomical sculpted flexible suit shell');gm.from_pydata(V,[],F);gm.update();o=bpy.data.objects.new(gm.name,gm);col.objects.link(o)
mat=body.data.materials[0].copy();mat.name='V38 fine leather fabric with sculpted folds';b=mat.node_tree.nodes.get('Principled BSDF');b.inputs['Specular IOR Level'].default_value=.33
gm.materials.append(mat);ca=gm.color_attributes.new(name='CostumeColor',type='FLOAT_COLOR',domain='POINT')
for j,c in enumerate(C):ca.data[j].color=c
ua=gm.uv_layers.new(name='NativeUV')
for p,q in zip(gm.polygons,polys):
 p.use_smooth=True
 for i,j in zip(p.loop_indices,q.loop_indices):ua.data[i].uv=uv.data[j].uv
# No baked reference image; all fabric shape is actual editable world surface.
o['anatomical_region']=col.name;o['source_body']='Continuous organic body and flexible suit';o['purpose']='High-poly independent visible costume sculpt; retain underlying anatomy for future retopology and weights'
ev.to_mesh_clear()
for m,l in zip(mods,old):m.levels=l
bpy.context.view_layer.update()
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v38-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v38.blend'),compress=True)
(R/'garment-study-v38.json').write_text(json.dumps({'real_shell_vertices':len(V),'real_shell_faces':len(F),'actual_surface_displacement_mm_min':min(displacements)*1000,'actual_surface_displacement_mm_max':max(displacements)*1000,'real_crease_sample_counts':ridgecounts,'native_uv_and_costume_vertex_color_retained':True,'underlying_body_retained':True,'draft_not_accepted':True},indent=2))
# Real close view for checking jacket surface and how it fits around existing trim.
d=bpy.data.cameras.new('V38 real jacket inspection');cam=bpy.data.objects.new('V38 real jacket inspection',d);s.collection.objects.link(cam);cam.location=(.34,-1.33,.01);cam.rotation_euler=(Vector((0,-.02,-.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.72
s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1050;s.cycles.samples=48;s.render.filepath=str(R/'v38-garment.png');bpy.ops.render.render(write_still=True)
