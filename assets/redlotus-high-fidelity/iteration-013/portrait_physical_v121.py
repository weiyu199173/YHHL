import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v120r.blend'));s=bpy.context.scene
# Alternate genuine physical close-up only. No asset, geometry or stored master is modified; no source pixels.
# Out-of-crop lower region temporarily omitted for memory as in ordinary close inspection.
for o in s.objects:
 if o.type in ('MESH','CURVE') and not o.hide_render and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.45:o.hide_render=True
def adjust(name,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(name));o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.size=size;o.data.color=color
 if o.data.shape=='RECTANGLE':o.data.size_y=size*1.10
# Smaller real key/catchlight and softer warm tone / cool rim emulate the source's stage, not a face filter.
adjust('V30 key broad',(-.82,-1.25,.79),(0,-.035,.16),39,.48,(1.0,.88,.80))
adjust('V30 cyan-gray fill',(1.05,-1.12,.30),(0,-.02,.13),9,.65,(.86,.94,1.))
adjust('V30 warm edge',(.24,.86,.64),(0,.02,.16),23,.39,(1.,.51,.52))
adjust('V30 cool strip',(-.72,.44,.28),(0,0,.12),10,.32,(.72,.88,1.))
adjust('V30 low level',(0,-1.25,-.35),(0,-.02,.07),5,.65,(.91,.86,.83))
adjust('V30 rear neutral',(1.1,1.3,.05),(0,.02,.09),13,.70,(.87,.91,1.))
s.view_settings.exposure=-.10
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.camera.data.dof.use_dof=True;s.camera.data.dof.aperture_fstop=4.5
s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath=str(R/'v121-source-light-portrait.png');bpy.ops.render.render(write_still=True)
