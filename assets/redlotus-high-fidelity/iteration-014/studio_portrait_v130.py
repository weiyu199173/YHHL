import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v129.blend'));s=bpy.context.scene
# Alternate actual photographic view of EXACT V129 geometry. No master change / source pixel projection.
char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.45:o.hide_render=True
stage=bpy.data.collections.new('V130 temporary physical portrait stage');s.collection.children.link(stage)
# A real matte studio wall with an area-light wash, not a 2D overlay or a synthetic background image.
ma=bpy.data.materials.new('V130 dark neutral blue-gray background');ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.021,.032,.039,1);b.inputs['Roughness'].default_value=.88
me=bpy.data.meshes.new('V130 physical wall');me.from_pydata([(-3,1.25,-2),(3,1.25,-2),(3,1.25,2),(-3,1.25,2)],[],[(0,1,2,3)]);me.update();o=bpy.data.objects.new(me.name,me);stage.objects.link(o);me.materials.append(ma)
def adj(name,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(name));o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.size=size;o.data.color=color
 if o.data.shape=='RECTANGLE':o.data.size_y=size*1.15
def area(n,pos,target,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(n,d);stage.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
adj('V30 key broad',(-.67,-.95,.67),(0,-.04,.15), 32,.45,(1.0,.88,.79))
adj('V30 cyan-gray fill',(1.02,-1.00,.29),(0,-.02,.13),7,.67,(.76,.88,1.))
adj('V30 warm edge',(.30,.72,.59),(0,.02,.15),28,.34,(1.,.47,.43))
adj('V30 cool strip',(-.70,.40,.32),(0,0,.12),12,.28,(.68,.85,1.))
adj('V30 low level',(0,-1.08,-.41),(0,-.02,.07),3,.60,(.91,.86,.82))
adj('V30 rear neutral',(1.1,1.04,.03),(0,.02,.08),11,.65,(.85,.91,1.))
area('V130 physical cool wash',(-.65,.61,.43),(-.3,1.25,.25),13,.80,(.51,.80,1.))
area('V130 physical warm low wash',(.60,.72,-.36),(.30,1.25,-.44),9,.67,(1,.54,.48))
s.view_settings.exposure=-.13
# Long physical camera lens; shallow but restrained depth of field, focused on eyes.
d=bpy.data.cameras.new('V130 genuine physical close portrait lens');c=bpy.data.objects.new(d.name,d);stage.objects.link(c);c.location=(.035,-1.16,.166);target=Vector((0,-.035,.133));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=97;d.dof.use_dof=True;d.dof.focus_distance=(Vector((0,-.102,.165))-c.location).length;d.dof.aperture_fstop=5.6;s.camera=c
s.render.resolution_x=1080;s.render.resolution_y=1320;s.cycles.samples=64;s.cycles.use_denoising=False;s.render.filepath=str(R/'v130-studio-portrait-v129.png');bpy.ops.render.render(write_still=True)
