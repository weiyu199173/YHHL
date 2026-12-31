import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v30.blend'));s=bpy.context.scene
# V30 real front render was overly bright, particularly skin and metal; reduce physical stage light
# and preserve every mesh surface/collection and the exact named orthographic cameras.
powers={'V30 key broad cinematic softbox':(155,1.70),'V30 cyan-gray fill':(58,1.6),'V30 warm edge upper rear':(104,1.15),'V30 cool strip reflected silver':(49,1.5),'V30 low level soft front bounce':(18,1.7),'V30 rear neutral costume fill':(63,1.8)}
for n,(power,size) in powers.items():
 o=s.objects[n];o.data.energy=power;o.data.size=size
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.025,.035,.048,1);bg.inputs['Strength'].default_value=.24
s.view_settings.exposure=-.12
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
views={}
for name in ('front','side','back','portrait'):
 views[name]=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 '+name.upper()+' '))
s.camera=views['front'];s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=56;s.cycles.use_denoising=False;s.render.filepath='//v31-front.png'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v31.blend'),compress=True)
(R/'studio-study-v31.json').write_text(json.dumps({'changed_studio_lights':powers,'exposure':s.view_settings.exposure,'reason':'V30 actual front was overexposed; V31 lighting correction only, geometry unchanged','draft_not_accepted':True},indent=2))
for name in ('front','side','back','portrait'):
 s.camera=views[name];s.render.resolution_x=1100;s.render.resolution_y=1320 if name=='portrait' else 1600;s.cycles.samples=56 if name!='portrait' else 64
 s.render.filepath=str(R/('v31-'+name+'.png'));bpy.ops.render.render(write_still=True)
