import bpy
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v27.blend'));s=bpy.context.scene
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.filepath=str(R/'v27-portrait.png')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v27.blend'),compress=True)
bpy.ops.render.render(write_still=True)
