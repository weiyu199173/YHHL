import bpy,json,numpy as np
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v273.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];me=body.data;mat=me.materials[1];nt=mat.node_tree;ks=me.shape_keys.key_blocks
def a(d,attr,w):x=np.empty((len(d),w),np.float32);d.foreach_get(attr,x.ravel());return x
P=a(ks[0].data,'co',3)
for k in ks[1:]:
 if k.value:P+=(a(k.data,'co',3)-a(k.relative_key.data,'co',3))*k.value
skin=np.zeros(len(P),bool)
for f in me.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
x,y,z=P.T;q=skin&(abs(x)<.039)&(z>.075)&(z<.111)&(y<-.094)
attrs={}
for v in me.color_attributes:
 b=a(v.data,'color',4);attrs[v.name]={'domain':v.domain,'data_type':v.data_type,'n':len(b)}
 if len(b)==len(P):attrs[v.name]['lip_roi_percentiles_RGBA']=np.percentile(b[q],[0,25,50,75,100],axis=0).tolist()
data={'native_skin_material':mat.name,'native_lip_roi_points':int(q.sum()),'attributes':attrs,'nodes':[],'links':[]}
for n in nt.nodes:
 row={'name':n.name,'label':n.label,'type':n.type,'inputs':{}}
 for i in n.inputs:
  if hasattr(i,'default_value'):
   try:v=i.default_value;row['inputs'][i.name]=list(v)if hasattr(v,'__iter__')and not isinstance(v,str)else v
   except:pass
 if n.type=='ATTRIBUTE':row['attribute']=n.attribute_name
 if n.type=='TEX_IMAGE':row['image']=n.image.name if n.image else None
 if n.type=='VALTORGB':row['ramp']=[{'position':x.position,'color':list(x.color)}for x in n.color_ramp.elements]
 data['nodes'].append(row)
for l in nt.links:data['links'].append({'from_node':l.from_node.name,'from_socket':l.from_socket.name,'to_node':l.to_node.name,'to_socket':l.to_socket.name})
(R/'lip-surface-inventory-v273.json').write_text(json.dumps(data,indent=2,default=lambda x:list(x) if hasattr(x,"__len__") else str(x)));print(mat.name,len(nt.nodes),int(q.sum()),len(attrs))
