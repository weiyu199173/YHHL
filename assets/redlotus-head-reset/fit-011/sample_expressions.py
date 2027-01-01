from gnm.shape import gnm_numpy,semantic_sampler
import numpy as np,json,hashlib
from pathlib import Path
D=Path('fit-011');prev=np.load('fit-010/V285-gnm-12-neutral-identities.npz');g=gnm_numpy.GNM.from_custom_file('fit-010/weights/gnm_head.npz')
identity=prev['ids'][7];neutral=g(identity=identity);assert np.allclose(neutral,prev['vertices'][7],atol=1e-7)
sampler=semantic_sampler.ExpressionSampler();rng=np.random.default_rng(286)
spec=[('NEUTRAL',None,0),('SOFT_SMILE',semantic_sampler.Expression.HAPPY,.38),('HAPPY',semantic_sampler.Expression.HAPPY,.72),('SMILE_WIDE',semantic_sampler.Expression.SMILE_WIDE,.72),('SURPRISE',semantic_sampler.Expression.SURPRISE,.65),('SQUINT',semantic_sampler.Expression.SQUINT,.55),('PUCKER',semantic_sampler.Expression.PUCKER,.58)]
samples=[];coeffs=[];names=[];report=[]
for name,typ,scale in spec:
 e=np.zeros(g.expression_dim,np.float32) if typ is None else sampler.sample_expression(typ,num_samples=1,rng=rng)[0]*scale
 v=g(identity=identity,expression=e)
 delta=np.linalg.norm(v-neutral,axis=1)
 report.append({'expression':name,'weight':float(scale),'delta_max_mm':float(delta.max()*1000),'delta_mean_mm':float(delta.mean()*1000),'coords_sha256':hashlib.sha256(v.tobytes()).hexdigest()});names.append(name);samples.append(v);coeffs.append(e)
 print(report[-1],flush=True)
np.savez_compressed(D/'V286-08-native-expression-states.npz',names=np.array(names),identity=identity,expression=np.array(coeffs),vertices=np.array(samples),neutral=neutral,quads=prev['quads'],quad_uvs_udim=prev['quad_uvs_udim'])
json.dump({'model':'GNM Head v4 / same raw identity 08','method':'actual official semantic expression sampler, seed 286, dialed intensity','states':report},open(D/'V286-expression-geometry-proof.json','w'),indent=2)
print('DONE',flush=True)
