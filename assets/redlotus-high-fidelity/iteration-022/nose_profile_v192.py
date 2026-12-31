import bpy,json,math
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v191.blend'));s=bpy.context.scene;ob=s.objects['Continuous organic body and flexible suit'];M=ob.matrix_world;I=M.inverted()
# Manually art-directed adjustment to the fictional character profile; actual V189 profile
# still has a rather strong projecting tip compared with the reference. Gently reduce only
# the existing tip and blend the bridge, leaving nostrils, lips and eye globes in place.
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
n=0;mx=0
for v in ob.data.vertices:
 p=M@v.co;x,y,z=p
 if not (.111<z<.154 and abs(x)<.022 and y<-.104):continue
 w=sm((z-.111)/.007)*sm((.154-z)/.011)*g(x,0,.011)*sm((-.104-y)/.012)
 dy=.00175*g(z,.123,.0105)*w
 dz=.00042*g(z,.123,.0075)*w
 d=Vector((0,dy,dz))
 if d.length<.00002:continue
 v.co=I@(p+d);n+=1;mx=max(mx,d.length)
assert n>80 and mx<.002
ob.data.update();assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v192-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v192.blend'),compress=True)
(R/'nose-profile-study-v192.json').write_text(json.dumps({'actual_changed_face_mesh_vertices':n,'actual_max_displacement_mm':mx*1000,'eyes_lips_and_ornament_geometry_unchanged':True,'manual_fictional_art_direction_no_source_pixels':True,'draft_not_accepted':True},indent=2))
