import bpy,math,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v185.blend'));s=bpy.context.scene
ob=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=ob.data;m=me.materials[0];ns=m.node_tree.nodes;b=ns['Principled BSDF'];at=me.color_attributes['CostumeColor'];finish=me.color_attributes['V152ActualFabricFinish']
# Original source shows glossy scarlet fabric with black softer inserts, not uniform gloss.
# Preserve native red/black vertex palette and both existing color-driven shader maps.
def setting(n,k,v):
 x=ns[n].inputs[k];old=float(x.default_value);x.default_value=v;return [old,float(x.default_value)]
changes={}
for n,k,v in [('Map Range','To Max',.225),('Map Range.001','To Max',.70),('Principled BSDF','Coat Roughness',.20),('Bump.002','Strength',.055)]:
 changes[n+' '+k]=setting(n,k,v)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
N=[v.normal.copy() for v in me.vertices];count=0;maxd=0
for v,n in zip(me.vertices,N):
 x,y,z=v.co;X=abs(x);c=at.data[v.index].color
 if c[0]<.105 or c[0]<2.2*c[1]:continue
 sg=1 if x>0 else -1
 # Real asymmetric bend folds in red cloth only, just above elbow cuff. Preserve rigid hardware.
 env=sm((X-.154)/.030)*sm((.281-X)/.034)*sm((z+.303)/.024)*sm((-.174-z)/.028)
 env*=.50+.50*g(y,-.025,.055)
 line=-.251+.34*(X-.205)+sg*.003
 d=env*(.00125*g(z,line,.0046)-.00042*g(z,line-.006,.0039))
 line2=-.274-.24*(X-.205)-sg*.002
 d+=env*(.00128*g(z,line2,.0053)-.00048*g(z,line2-.007,.0038))
 if abs(d)>.000055:
  v.co+=n*d;count+=1;maxd=max(maxd,abs(d))
  q=list(finish.data[v.index].color);q[0]=max(0,min(1,q[0]+(.035 if d<0 else -.030)));finish.data[v.index].color=q
assert count>300;me.update()
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v186-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v186.blend'),compress=True)
(R/'suit-finish-study-v186.json').write_text(json.dumps({'actual_shader_parameter_changes':changes,'black_endpoints_and_native_color_preserved':True,'actual_additional_elbow_fold_vertices':count,'maximum_actual_fold_mm':maxd*1000,'underlying_body_and_hard_parts_unchanged':True,'draft_not_accepted':True},indent=2))
