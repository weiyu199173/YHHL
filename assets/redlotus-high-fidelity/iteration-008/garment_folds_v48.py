import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v47.blend'));s=bpy.context.scene;o=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=o.data;torso=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
# The source leather/fabric bunches around elbows and waist with irregular oblique creases. V38 established
# the exact independent high-density surface but was too smooth. Sculpt individual curved ridge fields on that actual mesh
# and retain the separate base anatomy, material color attribute, native UVs and all rigid visual pieces.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def ridge(z,center,width):return math.exp(-((z-center)/width)**2)
def band(z,c,w):return math.exp(-((z-c)/w)**2)
def foldset(z,xc,entries,phase=0):
 value=0.
 for z0,w,amp,slope,phi in entries:
  center=z0+slope*xc+.0055*math.sin(xc*49+phi+phase)
  value+=amp*ridge(z,center,w)
 return value
n=0;mx=0;total=0;counts={'front_chest':0,'side_waist':0,'rear_waist':0,'sleeve':0}
for v in me.vertices:
 P=v.co.copy();x,y,z=P;X=abs(x);front=smooth((-.006-y)/.072);back=smooth((y+.015)/.068)
 # Upper chest tensions descend slightly outward from jacket zipper. Nonperiodic shapes, local taper.
 chestmask=smooth((X-.020)/.026)*smooth((.123-X)/.044)*front*band(z,-.139,.081)
 r1=chestmask*foldset(z,X-.052,[(-.081,.008,.0015,-.42,1.0),(-.105,.009,.0019,-.28,2.0),(-.149,.010,.0014,.20,.3),(-.193,.011,.0015,-.35,2.6)],.6 if x>0 else -.4)
 # Visible waist bunched creases: source red side waist bends toward belt; black main harness remains unchanged.
 flank=smooth((X-.042)/.045)*smooth((.147-X)/.040)
 wm=flank*band(z,-.352,.070)
 r2=wm*front*foldset(z,X-.092,[(-.282,.010,.0012,-.33,1.8),(-.308,.0055,.0027,-.47,.5),(-.335,.007,.0029,-.62,1.3),(-.367,.0085,.0028,.33,2.4),(-.401,.006,.0018,-.40,3.1)],.5 if x>0 else -.6)
 r3=wm*back*foldset(z,X-.093,[(-.290,.009,.0012,.30,.9),(-.321,.007,.0021,-.31,1.2),(-.349,.008,.0028,.38,2.3),(-.389,.007,.0019,-.26,2.9)],1.1 if x>0 else .1)
 # Actual sleeve bunches around elbow. Angular variation follows local arm circumference; avoid moving rigid cap/forearm.
 cx=.173+.23*max(0,-z-.065);ang=math.atan2(y+.018,X-cx)
 am=smooth((X-.150)/.045)*smooth((.288-X)/.032)*band(z,-.246,.091)
 r4=0
 for z0,w,amp,phi in [(-.142,.009,.0012,.4),(-.176,.008,.0018,1.1),(-.206,.007,.0029,2.5),(-.229,.0055,.0036,1.8),(-.251,.0067,.0037,3.4),(-.279,.007,.0036,4.1),(-.303,.0079,.0029,2.7),(-.324,.009,.0016,1.2)]:
  center=z0+.011*math.sin(ang+phi)+.0045*math.sin(2*ang+phi*.75)
  r4+=amp*ridge(z,center,w)*(.55+.45*math.sin(ang+phi+.5)**2)
 r4*=am
 disp=min(.0039,r1+r2+r3+r4)
 if disp>.00008:v.co+=v.normal*disp;n+=1;total+=disp;mx=max(mx,disp)
 for k,r in [('front_chest',r1),('side_waist',r2),('rear_waist',r3),('sleeve',r4)]:
  if r>.0003:counts[k]+=1
me.update()
# Subtle generated leather grain/roughness distribution on this physical cloth, preserving existing shader links.
m=me.materials[0];nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Specular IOR Level'].default_value=.28
if b.inputs['Roughness'].is_linked:
 old=b.inputs['Roughness'].links[0].from_socket
 tc=nt.nodes.new('ShaderNodeTexCoord');ve=nt.nodes.new('ShaderNodeVectorMath');ve.operation='MULTIPLY';ve.inputs[1].default_value=(420,620,1550);nt.links.new(tc.outputs['Object'],ve.inputs[0])
 no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=2.2;nt.links.new(ve.outputs[0],no.inputs['Vector'])
 rng=nt.nodes.new('ShaderNodeMapRange');rng.inputs['To Min'].default_value=.88;rng.inputs['To Max'].default_value=1.15;nt.links.new(no.outputs['Fac'],rng.inputs['Value'])
 mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';nt.links.new(old,mult.inputs[0]);nt.links.new(rng.outputs['Result'],mult.inputs[1]);nt.links.new(mult.outputs[0],b.inputs['Roughness'])
# fine real shallow material pores on the existing physical mesh, not image replacement.
if b.inputs['Normal'].is_linked:
 prev=b.inputs['Normal'].links[0].from_socket
 tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1900;no.inputs['Detail'].default_value=1.8;nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
 bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.075;bu.inputs['Distance'].default_value=.000055;nt.links.new(no.outputs['Fac'],bu.inputs['Height']);nt.links.new(prev,bu.inputs['Normal']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v48-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v48.blend'),compress=True)
(R/'garment-folds-study-v48.json').write_text(json.dumps({'high_resolution_flexible_garment_vertices':len(me.vertices),'additional_real_sculpt_points':n,'additional_displacement_max_mm':mx*1000,'mean_mm':total/max(1,n)*1000,'local_crease_sample_counts':counts,'underlying_anatomy_and_independent_hardware_retained':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V48 real sculpt surface inspection');cam=bpy.data.objects.new('V48 real sculpt surface inspection',d);s.collection.objects.link(cam);cam.location=(.47,-1.16,.06);cam.rotation_euler=(Vector((0,-.025,-.275))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.72;s.camera=cam;s.render.resolution_x=950;s.render.resolution_y=1050;s.cycles.samples=40;s.render.filepath=str(R/'v48-garment.png');bpy.ops.render.render(write_still=True)
