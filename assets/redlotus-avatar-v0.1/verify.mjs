import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {VRMLoaderPlugin, VRMUtils} from '@pixiv/three-vrm';
globalThis.ProgressEvent ??= class {constructor(type,opt){this.type=type;Object.assign(this,opt)}}
const base=process.argv[2]; assert(base,'Usage: node verify.mjs <export-directory>');
const clips=['Acknowledge_Nod','Greeting_Wave','Idle_Breathe','Listening','Walk_Cycle'];
const results={engine:{three:THREE.REVISION,threeVRM:'2.1.3'},files:{}}
async function load(name,vrm=false) {
  const loader=new GLTFLoader(); if(vrm)loader.register(parser=>new VRMLoaderPlugin(parser,{autoUpdateHumanBones:true}));
  const b=readFileSync(base+'/'+name); let model=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
  let skins=[], meshes=[], triangles=0; model.scene.traverse(o=>{if(o.isMesh){meshes.push(o);triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3}if(o.isSkinnedMesh)skins.push(o)});
  assert.equal(skins.length,13);assert(skins.every(s=>s.skeleton.bones.length===57));
  assert.deepEqual(model.animations.map(a=>a.name).sort(),clips);
  const mixers=[];
  if(vrm){const v=model.userData.vrm;assert(v);assert(v.humanoid);
    for(const bone of ['hips','head','leftHand','rightHand','leftFoot','rightFoot'])assert(v.humanoid.getRawBoneNode(bone),bone);
    for(const expr of ['aa','ee','ih','ou','oh','blink','blinkLeft','blinkRight','happy']){assert(v.expressionManager.getExpression(expr),expr);v.expressionManager.setValue(expr,0.75);v.update(0.016);assert.equal(v.expressionManager.getValue(expr),0.75);assert(skins.some(s=>s.morphTargetInfluences.some(x=>x>0.01)),expr+' actual bound');v.expressionManager.setValue(expr,0);v.update(0.016)}
    results.files[name]={triangles,skinnedPrimitives:skins.length,bones:skins[0].skeleton.bones.length,clips:model.animations.map(a=>({name:a.name,duration:a.duration})),vrmMeta:v.meta.name,expressions:v.expressionManager.expressions.map(x=>x.expressionName)};
  }else{
    results.files[name]={triangles,skinnedPrimitives:skins.length,bones:skins[0].skeleton.bones.length,clips:model.animations.map(a=>({name:a.name,duration:a.duration}))};
    const rot=model.scene.getObjectByName('leftLowerArm').quaternion.clone();
    model.scene.updateMatrixWorld(true);
    const geometrySamples=skins.flatMap(s=>Array.from({length:Math.ceil(s.geometry.attributes.position.count/53)},(_,k)=>{
      const i=Math.min(k*53,s.geometry.attributes.position.count-1);
      const pos=new THREE.Vector3().fromBufferAttribute(s.geometry.attributes.position,i);
      return {s,i,initial:s.applyBoneTransform(i,pos).applyMatrix4(s.matrixWorld)};
    }));
    const mixer=new THREE.AnimationMixer(model.scene); const action=mixer.clipAction(model.animations.find(a=>a.name==='Greeting_Wave'));action.play();mixer.update(.55);model.scene.updateMatrixWorld(true);assert(model.scene.getObjectByName('leftLowerArm').quaternion.angleTo(rot)>.3,'actual bone rotation changed')
    // Verify uploaded mesh geometry is actually deformed by a real skeletal animation.
    const changedSamples=geometrySamples.filter(({s,i,initial})=>{
      const pos=new THREE.Vector3().fromBufferAttribute(s.geometry.attributes.position,i);
      return s.applyBoneTransform(i,pos).applyMatrix4(s.matrixWorld).distanceTo(initial)>.001;
    }).length;
    assert(changedSamples>10,'actual skin sample positions move');
    results.files[name].skinnedBonePoseChanges=true;
    results.files[name].sampledVertices=geometrySamples.length;
    results.files[name].movedVertices=changedSamples;
  }
}
await load('redlotus-avatar.glb');await load('redlotus-avatar.vrm',true);
console.log(JSON.stringify(results,null,2));
