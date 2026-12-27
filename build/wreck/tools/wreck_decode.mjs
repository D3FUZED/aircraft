// node tools/wreck_decode.mjs, in the work folder: unpacks the whole 737 into b738.json for wreck_hull.py and wreck_build.py
import fs from 'fs'; import {MeshoptDecoder} from '../lib/addons/libs/meshopt_decoder.module.js';
await MeshoptDecoder.ready;
const j=JSON.parse(fs.readFileSync(new URL('../data/b738/model.json',import.meta.url))), b=Buffer.from(j.glb,'base64'); const n=b.readUInt32LE(12), g=JSON.parse(b.subarray(20,20+n)), bin=b.subarray(20+n+8);
const views=g.bufferViews.map(v=>{const x=v.extensions?.EXT_meshopt_compression; if(!x){return bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);} const o=new Uint8Array(x.count*x.byteStride); MeshoptDecoder.decodeGltfBuffer(o,x.count,x.byteStride,bin.subarray(x.byteOffset||0,(x.byteOffset||0)+x.byteLength),x.mode,x.filter); return Buffer.from(o.buffer);});
const N={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}, S={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}, R={5120:'readInt8',5121:'readUInt8',5122:'readInt16LE',5123:'readUInt16LE',5125:'readUInt32LE',5126:'readFloatLE'}, M={5120:127,5121:255,5122:32767,5123:65535};
const acc=i=>{const a=g.accessors[i],v=views[a.bufferView],k=N[a.type],st=g.bufferViews[a.bufferView].extensions?.EXT_meshopt_compression?.byteStride||g.bufferViews[a.bufferView].byteStride||k*S[a.componentType],o=[];for(let q=0;q<a.count;q++)for(let c=0;c<k;c++){let x=v[R[a.componentType]]((a.byteOffset||0)+q*st+c*S[a.componentType]);if(a.normalized)x=Math.max(-1,x/M[a.componentType]);o.push(x);}return o;};
const out={};
for(const nd of g.nodes){if(nd.mesh==null)continue;const p=g.meshes[nd.mesh].primitives[0],pos=acc(p.attributes.POSITION),t=nd.translation,s=nd.scale;for(let i=0;i<pos.length;i++)pos[i]=pos[i]*s[i%3]+t[i%3];
 out[nd.name]={pos,nor:acc(p.attributes.NORMAL),uv:acc(p.attributes.TEXCOORD_0),idx:acc(p.indices),door:p.attributes._DOOR!=null?acc(p.attributes._DOOR):undefined};console.log(nd.name,pos.length/3,out[nd.name].idx.length/3);}
fs.writeFileSync('b738.json',JSON.stringify(out));
