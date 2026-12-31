import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v109r.blend'));s=bpy.context.scene
# Render-only actual physical studio comparison. Never modify or resave the character master;
# same geometry, actual lens and lights, no image backdrop, no reference composition.
old=s.objects.get('Studio floor • non-character')
if old:old.hide_render=True
stage=bpy.data.collections.new('V110 physical render-only photography stage');s.collection.children.link(stage)
ma=bpy.data.materials.new('V110 dark blue-gray seamless studio cyclorama');ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.035,.044,.055,1);b.inputs['Roughness'].default_value=.82
profile=[(-6,-1.421),(.48,-1.421)]
for i in range(1,65):
 t=math.pi*.5*i/64;profile.append((.48+1.12*math.sin(t),-1.421+1.12*(1-math.cos(t))))
profile.append((1.60,2.6));V=[];F=[]
for j,(y,z) in enumerate(profile):
 V.extend([(-6,y,z),(6,y,z)])
 if j:F.append((2*j-2,2*j-1,2*j+1,2*j))
me=bpy.data.meshes.new('V110 physical cyclorama');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);stage.objects.link(o);me.materials.append(ma)
for f in me.polygons:f.use_smooth=True
# Restrained actual colored bounce on background, not a 2D gradient.
def light(n,pos,target,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(n,d);stage.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
light('V110 soft blue physical background wash',(-1.05,.62,.24),(0,1.6,-.24),62,1.25,(.57,.77,1))
light('V110 warm ground accent',(.97,.48,-.72),(.30,1.15,-1.18),34,1.0,(1,.64,.58))
# Existing actual broad light rig remains, restrained slightly for actual studio source atmosphere.
for o in s.objects:
 if o.type!='LIGHT':continue
 if o.name.startswith('V30 cyan-gray fill'):o.data.energy*=.72
 if o.name.startswith('V30 warm edge upper rear'):o.data.energy*=.83
s.view_settings.exposure=-.12
d=bpy.data.cameras.new('V110 full actual perspective lens');c=bpy.data.objects.new(d.name,d);stage.objects.link(c)
c.location=(.27,-4.35,-.43);target=Vector((0,0,-.535));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=82;d.dof.use_dof=True;d.dof.focus_distance=(target-c.location).length;d.dof.aperture_fstop=6.3
s.camera=c;s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False
s.render.filepath=str(R/'v110-studio-actual-v109r.png');bpy.ops.render.render(write_still=True)
