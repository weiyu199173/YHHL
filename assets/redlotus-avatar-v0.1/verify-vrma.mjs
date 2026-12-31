import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {VRMLoaderPlugin} from '@pixiv/three-vrm';
import {VRMAnimationLoaderPlugin,createVRMAnimationClip} from '@pixiv/three-vrm-animation';
globalThis.ProgressEvent ??= class {constructor(type,opt){this.type=type;Object.assign(this,opt)}}
function ab(p){const b=readFileSync(p);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
const modelLoader=new GLTFLoader().register(parser=>new VRMLoaderPlugin(parser,{autoUpdateHumanBones:true}));
const model=await modelLoader.parseAsync(ab(process.argv[2]+'/redlotus-avatar.vrm'),'');
const v=model.userData.vrm;
const motionLoader=new GLTFLoader().register(parser=>new VRMAnimationLoaderPlugin(parser));
const motion=await motionLoader.parseAsync(ab(process.argv[3]),'');
assert(motion.userData.vrmAnimations.length>0);
const clip=createVRMAnimationClip(motion.userData.vrmAnimations[0],v);
assert(clip.tracks.length>10)
const mixer=new THREE.AnimationMixer(v.scene);
const names=['hips','head','leftUpperArm','rightUpperArm','leftUpperLeg','rightUpperLeg'];
const before=names.map(n=>v.humanoid.getRawBoneNode(n).quaternion.clone());
mixer.clipAction(clip).play();mixer.update(0.72);v.update(.72);
const dif=names.map((n,i)=>v.humanoid.getRawBoneNode(n).quaternion.angleTo(before[i]));
assert(dif.some(d=>d>.01),'VRMA applied to avatar raw skeleton');
console.log(JSON.stringify({existingRepoMotion:'动作资产/待机站立.vrma',loader:'@pixiv/three-vrm-animation@3.5.1',duration:clip.duration,tracks:clip.tracks.length,rawBoneChangesRadians:names.map((n,i)=>[n,dif[i]])},null,2));
