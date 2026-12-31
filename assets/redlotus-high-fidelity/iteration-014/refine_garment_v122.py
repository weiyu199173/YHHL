import bpy, math, json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v120r.blend'));s=bpy.context.scene
o=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=o.data;norms=[v.normal.copy() for v in me.vertices];attr=me.color_attributes['CostumeColor']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def pulse(z,c,w):
 # broad raised fold with narrower positive shoulder, no inward piercing of original anatomy
 return .72*G(z,c,w)+.28*G(z,c+.002,w*.43)
stats={k:{'n':0,'max_mm':0.0} for k in ['sleeves','waist_front','waist_back','upper_jacket','hips']}
n=0;mx=0;colors=0
for v,normal in zip(me.vertices,norms):
 x,y,z=v.co;X=abs(x);side=1 if x>0 else -1
 f=smooth((-.002-y)/.055);b=smooth((y+.004)/.06)
 armcx=.171+.235*max(0,-z-.06);theta=math.atan2(y+.014,X-armcx)
 arm=smooth((X-.158)/.035)*smooth((.31-X)/.035)*G(z,-.27,.093)
 # Stronger tapered bunching around lower edge of elbows, observable front and rear.
 ar=0.
 for center,w,h,phase in [(-.247,.0065,.0035,1.3),(-.269,.0072,.0043,2.1),(-.293,.0081,.0047,-.4),(-.316,.0095,.0034,.85),(-.337,.008,.0016,2.5)]:
  c=center+.009*math.sin(theta+phase+side*.24)+.004*math.sin(2*theta+phase)
  ar+=h*pulse(z,c,w)*(.46+.54*math.sin(theta+phase+.4)**2)
 ar*=arm
 flank=smooth((X-.036)/.042)*smooth((.152-X)/.028)*G(z,-.35,.094)
 wr=0.;wb=0.
 for c,w,h,tilt,ph in [(-.287,.009,.0014,-.43,.9),(-.309,.007,.0027,-.49,1.3),(-.334,.008,.0033,-.63,2.7),(-.363,.010,.0034,.38,.4),(-.394,.007,.0027,.42,1.9)]:
  wr+=h*pulse(z,c+tilt*(X-.09)+.005*math.sin(54*(X-.07)+ph+side*.24),w)
  wb+=h*.78*pulse(z,c-tilt*.68*(X-.09)+.004*math.sin(48*(X-.083)+ph),w*1.12)
 wr*=flank*f;wb*=flank*b
 cr=0.
 chestmask=f*smooth((X-.017)/.026)*smooth((.114-X)/.023)*G(z,-.14,.069)
 for c,w,h,sl,ph in [(-.097,.006,.00175,-.45,.6),(-.126,.007,.0022,-.32,1.4),(-.153,.009,.0025,.23,2.9),(-.182,.010,.0018,.40,1.7)]:
  cr+=h*pulse(z,c+sl*(X-.052)+.004*math.sin(56*X+ph+side*.18),w)
 cr*=chestmask
 hip=0.
 hipmask=smooth((X-.055)/.040)*smooth((.183-X)/.028)*G(z,-.58,.075)*(.48*f+.83*b)
 for c,w,h,sl in [(-.525,.011,.0013,-.33),(-.555,.009,.0018,.42),(-.588,.010,.0011,.27)]:
  hip+=h*pulse(z,c+sl*(X-.105),w)
 hip*=hipmask
 vals=[ar,wr,wb,cr,hip];d=min(.0054,sum(vals))
 for k,vv in zip(stats,vals):
  if vv>.00025:stats[k]['n']+=1;stats[k]['max_mm']=max(stats[k]['max_mm'],vv*1000)
 if d>.00009:
  v.co+=normal*d;n+=1;mx=max(mx,d)
  c=list(attr.data[v.index].color)
  # A shallow pigment concentration on red fabric creases (only source's actual red fabric, not dark detailing).
  if c[0]>c[1]*2.4 and c[0]>.05:
   factor=1-min(.10,d/.0054*.1);c[:3]=[x*factor for x in c[:3]];attr.data[v.index].color=c;colors+=1
me.update()
assert n>2000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v122-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v122.blend'),compress=True)
(R/'garment-crease-study-v122.json').write_text(json.dumps({'existing_shell_vertices':len(me.vertices),'changed_real_sculpt_vertices':n,'maximum_displacement_mm':mx*1000,'local_crease_regions':stats,'actual_red_vertex_color_adjustments':colors,'all_original_rigid_parts_and_base_anatomy_retained':True,'draft_not_accepted':True},indent=2))
