import bpy,math,json,collections
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v29.blend'));s=bpy.context.scene
# Preserve the complete editable V29 geometry. Anatomical collections are an organizational layer, not joined meshes.
def new_collection(n,parent):
 c=bpy.data.collections.new(n);parent.children.link(c);return c
character=new_collection('RED LOTUS • editable character',s.collection)
archive=new_collection('Previous studies • omitted from render (recoverable)',s.collection);archive.hide_render=True;archive.hide_viewport=True
studio=new_collection('STUDIO • separate render environment',s.collection)
cams=new_collection('Cameras • orthographic & close-up',studio)
lights=new_collection('Physical studio lighting',studio)
bodycol=new_collection('00 Organic body and flexible suit',character)
facecol=new_collection('01 Face, eyes & forehead ornament',character)
haircol=new_collection('02 Hair • discrete sculpted locks and individual fibers',character)
headcol=new_collection('03 Round headphones and crown decorative cables',character)
neckcol=new_collection('04 Neck collar and circular ornaments',character)
torsocol=new_collection('05 Torso • jacket, harness, belly casing, spine',character)
waistcol=new_collection('06 Waist & pelvis accessories',character)
othercol=new_collection('11 Other separate visual details',character)
regions={}
for tag,label in [('L','Left'),('R','Right')]:
 regions[tag]={
  'shoulder':new_collection('07 '+label+' shoulder, sleeve & elbow ornament',character),
  'arm':new_collection('08 '+label+' forearm & wrist costume panels',character),
  'hand':new_collection('09 '+label+' glove and individual finger panels',character),
  'thigh':new_collection('10A '+label+' thigh and slanted leg band',character),
  'knee':new_collection('10B '+label+' knee & shin shell',character),
  'boot':new_collection('10C '+label+' boot and ankle decorative trim',character)}
def ctr(o):
 if o.type not in ('MESH','CURVE'):return Vector(o.location)
 return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def classify(o):
 n=o.name.lower();p=ctr(o);tag='L' if n.startswith('l ') or (not n.startswith('r ') and p.x<0) else 'R'
 if o.name=='Continuous organic body and flexible suit':return bodycol
 if any(k in n for k in ('hair','ponytail','scalp','tress','forelock','flyaway','nape','filament','gathered','swept','brush flow')) and not any(k in n for k in ('cable','shell','headband')):return haircol
 if any(k in n for k in ('eyebrow','eyelash','organic eyes','independent brows','independent lashes','forehead','cheek','wetline','face marker','brow')):return facecol
 if any(k in n for k in ('earcup','headband','headgear','crown','headset','upper loop','deep wrap','diagonal rear loop','loose diagonal sweep','wide diagonal','cable head','red cable')) and p.z>-.10:return headcol
 if any(k in n for k in ('collar','neck','upper throat')):return neckcol
 if any(k in n for k in ('boot','toe','heel','lace','foot')) or p.z<-1.27:return regions[tag]['boot']
 if any(k in n for k in ('shin','calf','knee','ankle','lower leg','under-knee')) or p.z<-0.90:return regions[tag]['knee']
 if any(k in n for k in ('thigh','diagonal belt','anatomical seam silver thread','leg band','leg panel','leg seam')) or (p.z<-.67 and abs(p.x)<.21):return regions[tag]['thigh']
 if any(k in n for k in ('glove','finger','knuckle','palm','dorsal hand','thumb')):return regions[tag]['hand']
 if any(k in n for k in ('forearm','wrist','arm silver lip')):return regions[tag]['arm']
 if any(k in n for k in ('shoulder','pauldron','elbow','sleeve','upper arm','upper-arm')):return regions[tag]['shoulder']
 if any(k in n for k in ('waist','hip','pouch','pelvis','waistband','belt','lower buckle')):return waistcol
 if any(k in n for k in ('abdomen','torso','chest','jacket','spine','harness','zipper','back plate','belly','lower core','rib','front case','rear core','rear armor')):return torsocol
 if p.z>.075:return headcol
 if p.z>-.10 and abs(p.x)<.135:return neckcol
 if abs(p.x)>.215 and p.z<-.55:return regions[tag]['hand']
 if abs(p.x)>.18 and -.55<p.z<-.26:return regions[tag]['arm']
 if abs(p.x)>.15 and -.26<p.z<-.04:return regions[tag]['shoulder']
 if abs(p.x)<.18 and -.43<p.z<-.07:return torsocol
 return othercol
def move(o,c):
 old=[x.name for x in o.users_collection]
 if c not in o.users_collection:c.objects.link(o)
 for oldc in tuple(o.users_collection):
  if oldc!=c:oldc.objects.unlink(o)
 return old
# Snapshot transforms and topology totals of every existing character-geometry object before reorganization.
geometry={o.name:(tuple(round(a,9) for row in o.matrix_world for a in row),len(o.data.vertices) if o.type=='MESH' else len(o.data.splines),bool(o.hide_render)) for o in s.objects if o.type in ('MESH','CURVE')}
counts=collections.Counter();oldhidden=0
for o in list(s.objects):
 if o.type=='LIGHT':move(o,lights);continue
 if o.type=='CAMERA':move(o,cams);continue
 if o.type not in ('MESH','CURVE'):continue
 # Do not promote objects hidden solely through an existing hidden collection.
 if o.hide_render or (o.users_collection and all(c.hide_render for c in o.users_collection)):
  o.hide_render=True;o.hide_viewport=True;move(o,archive);oldhidden+=1;continue
 c=classify(o);old=move(o,c);o['anatomical_region']=c.name;o['original_component_group']=';'.join(old)[:240];counts[c.name]+=1
# All visible mesh/curve world transforms and topology remain unchanged.
for name,(mx,num,hidden) in geometry.items():
 o=s.objects.get(name);assert o is not None,name
 assert tuple(round(a,9) for row in o.matrix_world for a in row)==mx,name
 assert (len(o.data.vertices) if o.type=='MESH' else len(o.data.splines))==num,name
# Separate physical lights and stage; they are not part of character's editable digital asset.
def light(name,at,target,energy,size,color,shape='DISK',size_y=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape=shape;d.size=size
 if size_y is not None and shape=='RECTANGLE':d.size_y=size_y
 o=bpy.data.objects.new(name,d);lights.objects.link(o);o.location=at;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
for o in list(lights.objects):o.hide_render=True;o.hide_viewport=True
light('V30 key broad cinematic softbox',(-1.95,-2.45,1.85),(0,0,-.28),265,1.45,(1,.93,.87),'RECTANGLE',2.2)
light('V30 cyan-gray fill',(2.05,-2.15,.85),(0,0,-.35),108,1.60,(.80,.90,1.0),'RECTANGLE',2.0)
light('V30 warm edge upper rear',(.45,2.1,1.55),(0,0,.01),175,1.15,(1.0,.64,.66))
light('V30 cool strip reflected silver',(-2.0,.95,.30),(0,0,-.40),94,1.5,(.78,.88,1.0),'RECTANGLE',.7)
light('V30 low level soft front bounce',(0,-2.2,-.65),(0,0,-.65),45,1.7,(.92,.88,.88))
light('V30 rear neutral costume fill',(1.1,2.6,-.25),(0,0,-.65),100,1.8,(.87,.91,1.0),'RECTANGLE',1.6)
# Soft physically shaded studio floor, excluded from character collection. Strict orthographic cameras keep exact alignment.
ma=bpy.data.materials.new('V30 studio charcoal matte ground');ma.use_nodes=True;b=ma.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.021,.027,.035,1);b.inputs['Roughness'].default_value=.72
me=bpy.data.meshes.new('Studio ground plane');me.from_pydata([(-15,-15,-1.421),(15,-15,-1.421),(15,15,-1.421),(-15,15,-1.421)],[],[(0,1,2,3)]);me.materials.append(ma);o=bpy.data.objects.new('Studio floor • non-character',me);studio.objects.link(o)
# Uniform camera-independent dark background and subtle environment fill. Keep actual studio lights and no image substitution.
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.055,.070,.090,1);bg.inputs['Strength'].default_value=.35
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.view_settings.exposure=.12
def camera(name,loc,target,ortho=False):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);cams.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.clip_start=.01;d.clip_end=50
 if ortho:d.type='ORTHO';d.ortho_scale=2.02
 else:d.type='PERSP';d.lens=70
 return o
views={}
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54))]:
 views[name]=camera('V30 '+name.upper()+' • exact orthographic',loc,target,True)
p=camera('V30 PORTRAIT • optical close-up',(.065,-.96,.197),(0,-.025,.132));p.data.dof.use_dof=True;p.data.dof.focus_distance=(p.location-Vector((0,-.078,.16))).length;p.data.dof.aperture_fstop=5.6;views['portrait']=p
hero=camera('V30 HERO • 3/4 character view',(2.3,-3.2,.15),(0,0,-.55));hero.data.lens=60
# Old original camera remains preserved but is not chosen for report.
s.camera=views['front'];s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=64;s.cycles.use_denoising=False;s.render.filepath='//v30-front.png'
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images);assert not bpy.data.texts and not bpy.data.libraries
# Clear only genuinely empty legacy collections after regrouping, preserving all existing objects.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v30.blend'),compress=True)
(R/'asset-organization-v30.json').write_text(json.dumps({'visible_character_mesh_curve_objects_by_region':dict(counts),'hidden_previous_study_objects':oldhidden,'preexisting_geometry_object_count':len(geometry),'all_preexisting_mesh_curve_world_transforms_and_topology_unchanged':True,'named_cameras':5,'new_physical_studio_lights':6,'no_rig_or_bake_yet':True,'draft_not_accepted':True},indent=2))
for name in ('front','side','back','portrait'):
 s.camera=views[name]
 if name=='portrait':s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=64
 else:s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=56
 s.render.filepath=str(R/('v30-'+name+'.png'));bpy.ops.render.render(write_still=True)
