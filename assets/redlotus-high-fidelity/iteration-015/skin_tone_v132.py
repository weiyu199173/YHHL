import bpy,math,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v131.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes['Principled BSDF'];make=body.data.color_attributes['MakeupMasksV11']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Existing manually authored pigment fields on actual native vertices, no reference pixels.
# Source artwork has restrained lower-lid makeup and warm cheekbone complexion rather than black eyeliner.
counts={'less_harsh_lower_lid':0,'subtle_warm_cheek':0,'natural_lip_margin':0}
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if y>-.029 or z<.042 or z>.249 or X>.085:continue
 w=smooth((-.029-y)/.035);c=list(make.data[v.index].color)
 lower=G(X,.035,.020)*G(z,.152,.012)*w
 upper=G(X,.036,.019)*G(z,.171,.009)*w
 if c[2]>.03 and lower>.025:
  c[2]*=1-.30*lower-.07*upper;counts['less_harsh_lower_lid']+=1
 cheek=G(X,.043,.018)*G(z,.134,.024)*w
 if cheek>.035:
  c[0]=min(.63,c[0]+.16*cheek);counts['subtle_warm_cheek']+=1
 lip=G(X,.023,.010)*G(z,.087,.010)*w
 if c[1]>.03 and lip>.025:
  c[1]*=1-.12*lip;counts['natural_lip_margin']+=1
 make.data[v.index].color=c
# Find the direct licensed texture tint multiplier, retain the actual atlas and all procedural sources.
changed=[]
for nd in nt.nodes:
 if nd.type=='MIX_RGB' and nd.blend_type=='MULTIPLY':
  if nd.inputs[1].is_linked and nd.inputs[1].links[0].from_node.type=='TEX_IMAGE' and not nd.inputs[2].is_linked:
   old=tuple(nd.inputs[2].default_value);nd.inputs[2].default_value=(old[0]*.955,old[1]*.915,old[2]*.925,1);changed.append({'old':old,'new':tuple(nd.inputs[2].default_value)})
b.inputs['Subsurface Weight'].default_value=.11
assert len(changed)==1 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v132-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v132.blend'),compress=True)
(R/'skin-tone-study-v132.json').write_text(json.dumps({'actual_pigment_vertex_counts':counts,'actual_native_atlas_tint':changed,'subsurface_weight':.11,'original_texture_and_geometry_retained':True,'draft_not_accepted':True},indent=2))
