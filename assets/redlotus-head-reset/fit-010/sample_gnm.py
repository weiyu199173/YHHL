from gnm.shape import gnm_numpy,semantic_sampler
import numpy as np,json,hashlib
from pathlib import Path
D=Path('fit-010');f=D/'weights/gnm_head.npz';sha=hashlib.sha256(f.read_bytes()).hexdigest();assert sha=='89bfb586614cf9baf7afbbe552877d6e96ea9d1877117fb8d01ebca0b0a2fc44'
g=gnm_numpy.GNM.from_custom_file(str(f))
print('DIMS',g.identity_dim,g.expression_dim,g.num_joints,len(g.template_vertex_positions),len(g.triangles),flush=True)
sampler=semantic_sampler.IdentitySampler()
ids=sampler.sample_identity(semantic_sampler.Gender.FEMALE,semantic_sampler.Ethnicity.ASIAN,num_samples=12,rng=np.random.default_rng(20270101))
# preserve raw decoder outputs with no manual fitted morphs, neutral expression.
v=g(identity=ids)
print('VERTICES',v.shape,'bounds',v[0].min(0),v[0].max(0),flush=True)
print('props',[(k,type(getattr(g,k)).__name__)for k in dir(g)if ('group'in k or 'quad' in k or 'uv'in k or 'joint'in k) and not k.startswith('_')],flush=True)
print('groups',[(k,len(x))for k,x in [(n,g.vertex_group_indices(n)) for n in g.vertex_group_names]],flush=True)
print('npz keys',np.load(f,allow_pickle=False).files,flush=True)
arrays={'ids':ids,'vertices':v,'triangles':g.triangles,'template':g.template_vertex_positions,'quad_uvs_udim':g.quad_uvs_udim,'quads':g.quads,'quad_udim_tiles':g.quad_udim_tiles}
for k,x in [(n,g.vertex_group_indices(n)) for n in g.vertex_group_names]: arrays['group_'+k]=np.asarray(x)
np.savez_compressed(D/'V285-gnm-12-neutral-identities.npz',**arrays)
print('SAVED',flush=True)
