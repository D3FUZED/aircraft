// dump.mjs <assets/aircraft> <folder>: the closest level of every aircraft of the game as plain numbers: for each corner x,y,z,u,v (float32) and for each triangle its part.
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module'; import { pathToFileURL } from 'node:url';
const [A, O] = process.argv.slice(2), R = A + '/../..';
const { MeshoptDecoder: M } = await import(pathToFileURL(R + '/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js').href); await M.ready;
for (const t of readdirSync(A)) { const f = `${A}/${t}/model.json`; if (!existsSync(f)) continue;
  const b = Buffer.from(JSON.parse(readFileSync(f)).glb, 'base64'), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), views = {};
  const view = (i) => views[i] ??= (() => { const v = j.bufferViews[i], x = v.extensions?.EXT_meshopt_compression; if (!x) return bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
    const out = new Uint8Array(x.count * x.byteStride); M.decodeGltfBuffer(out, x.count, x.byteStride, new Uint8Array(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength)), x.mode, x.filter); return Buffer.from(out.buffer); })();
  const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, S = { 5120: [1, 'readInt8', 127], 5121: [1, 'readUInt8', 255], 5122: [2, 'readInt16LE', 32767], 5123: [2, 'readUInt16LE', 65535], 5125: [4, 'readUInt32LE', 1], 5126: [4, 'readFloatLE', 1] };
  const acc = (i) => { const a = j.accessors[i], v = j.bufferViews[a.bufferView], k = N[a.type], [s, g, m] = S[a.componentType], step = v.byteStride ?? v.extensions?.EXT_meshopt_compression?.byteStride ?? s * k, d = view(a.bufferView), o = new Float64Array(a.count * k);
    for (let e = 0; e < a.count; e++) for (let c = 0; c < k; c++) o[e * k + c] = Math.max(a.normalized ? -1 : -Infinity, d[g]((a.byteOffset ?? 0) + e * step + c * s) / (a.normalized ? m : 1)); return o; };
  const out = [], part = [];
  for (const nd of j.nodes) { if (!/^(body|move)0$/.test(nd.name)) continue;
    for (const p of j.meshes[nd.mesh].primitives) { const P = acc(p.attributes.POSITION), U = acc(p.attributes.TEXCOORD_0), I = acc(p.indices), Q = p.attributes._PART === undefined ? null : acc(p.attributes._PART), s = nd.scale ?? [1, 1, 1], tr = nd.translation ?? [0, 0, 0];
      const x = j.meshes[nd.mesh].primitives[0].material, uv = j.materials[x]?.pbrMetallicRoughness?.baseColorTexture?.extensions?.KHR_texture_transform;
      for (const i of I) out.push(P[i * 3] * s[0] + tr[0], P[i * 3 + 1] * s[1] + tr[1], P[i * 3 + 2] * s[2] + tr[2], U[i * 2], U[i * 2 + 1]);
      for (let k = 0; k < I.length; k += 3) part.push(Q ? 1 + Q[I[k]] : 0); } }
  writeFileSync(`${O}/${t}.f32`, new Uint8Array(Float32Array.from(out).buffer)); writeFileSync(`${O}/${t}.part`, Uint8Array.from(part)); console.log(t, part.length, 'triangles');
}
