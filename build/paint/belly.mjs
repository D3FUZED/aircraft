// belly.mjs <type>: gives the underside of a model room of its own in the picture, for an airline that has its name there. Once for each model, and then belly.py <type>.
// Only the A380 needed it so far: seen from the side, its flat underside is a line in the picture. The new room is what no other part of its picture uses.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { MeshoptDecoder as D } from '../../node_modules/meshoptimizer/meshopt_decoder.mjs';
import { MeshoptEncoder as E } from '../../node_modules/meshoptimizer/meshopt_encoder.js';

// along: metres from the middle of the aircraft (front, rear), wide and high: how far from the middle line and how high a triangle of the underside may lie, doors: the parts that close it.
// left, right: where the front of each half begins in the picture, in points; top: the middle line; k: points for a metre along and across.
const ROOM = { a388: { along: [-14.1, 11.3], wide: 3.35, high: 3.3, doors: /^gear_cover_[mr]_/, left: 6, right: 1030, top: 926, from: -20.8, k: [29.5, 18.5], size: [2048, 1024] } };

await D.ready; await E.ready;
const type = process.argv[2], R = ROOM[type], file = new URL(`../../assets/aircraft/${type}/model.json`, import.meta.url);
if (!R) throw new Error('Say first in ROOM where in the picture there is room');
const model = JSON.parse(readFileSync(file)), moves = JSON.parse(readFileSync(new URL('../../assets/aircraft/meta.json', import.meta.url)))[type].moves;
const glb = Buffer.from(model.glb, 'base64'), n = glb.readUInt32LE(12), j = JSON.parse(glb.subarray(20, 20 + n)), bin = glb.subarray(28 + n);
const pack = (v) => v.extensions.EXT_meshopt_compression;
const views = j.bufferViews.map((v) => { const x = pack(v), out = new Uint8Array(x.count * x.byteStride); D.decodeGltfBuffer(out, x.count, x.byteStride, new Uint8Array(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength)), x.mode, x.filter); return out; });
const changed = new Set(), moved = [], nodes = j.nodes.filter((q) => /^(body|move)\d$/.test(q.name)), found = [];
/** How high the triangle `q` is above the point x, z. Null where it isn't above or under it. */
const height = ([a, b, c], x, z) => { const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]), u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d, v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d; return Math.min(u, v, 1 - u - v) < 0 || !d ? null : u * a[1] + v * b[1] + (1 - u - v) * c[1]; };
for (const node of nodes) {
  const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], ix = j.accessors[p.indices], index = new Uint16Array(views[ix.bufferView].buffer, ix.byteOffset ?? 0, ix.count);
  const pos = new Int16Array(views[at('POSITION').bufferView].buffer), part = p.attributes._PART === undefined ? null : views[at('_PART').bufferView];
  const v = (i) => [0, 1, 2].map((c) => pos[i * 4 + c] / 32767 * node.scale[c] + node.translation[c]);
  for (let k = 0; k < ix.count; k += 3) {
    const tri = [...index.subarray(k, k + 3)], [a, b, c] = tri.map(v), all = [a, b, c], x = all.map((q) => Math.abs(q[0])), y = all.map((q) => q[1]), z = all.map((q) => q[2]);
    if (part ? !R.doors.test(moves[part[tri[0] * 4]].name) : Math.max(...x) > R.wide + 0.8 || Math.max(...y) > R.high + 1) continue;
    if (Math.max(...z) < R.along[0] || Math.min(...z) > R.along[1] || Math.min(...x) > R.wide || Math.min(...y) > R.high) continue;
    const s = [0, 1, 2].map((i) => b[i] - a[i]), t = [0, 1, 2].map((i) => c[i] - a[i]), down = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]];
    if (down[1] > -0.25 * Math.hypot(...down)) continue;
    found.push({ node, k, tri, all });
  }
}
for (const node of nodes) {
  const p = j.meshes[node.mesh].primitives[0], ix = j.accessors[p.indices], index = new Uint16Array(views[ix.bufferView].buffer, ix.byteOffset ?? 0, ix.count), U = j.accessors[p.attributes.TEXCOORD_0], uv = new Uint16Array(views[U.bufferView].buffer), copies = new Map(), more = [];
  for (const { k, tri, all } of found.filter((q) => q.node === node)) {
    const mid = [0, 1, 2].map((e) => (all[0][e] + all[1][e] + all[2][e]) / 3), over = (q) => { const y = height(q.all, mid[0], mid[2]); return y !== null && y < mid[1] - 0.4; };
    if (found.some((q) => q.node.name.at(-1) === node.name.at(-1) && over(q))) continue; // the ceiling of the room for the wheels: a door lies under it
    const right = mid[0] > 0, old = tri.map((i) => [uv[i * 2] / 65535, uv[i * 2 + 1] / 65535]), now = all.map((q) => [((right ? R.right : R.left) + (q[2] - R.from) * R.k[0]) / R.size[0], (R.top + (right ? q[0] : -q[0]) * R.k[1]) / R.size[1]]);
    if (old.every((q, i) => Math.hypot(q[0] - now[i][0], q[1] - now[i][1]) < 0.001)) throw new Error('This model has it already');
    tri.forEach((i, e) => { // a corner that the side shares keeps its old place there, so the underside gets one of its own
      const key = `${i} ${right}`; if (!copies.has(key)) { copies.set(key, U.count + more.length); more.push([i, now[e]]); } index[k + e] = copies.get(key); });
    if (node.name.endsWith('0')) moved.push([old, now]);
  }
  const order = [], number = new Map(); // corners in the order in which the triangles ask for them, or the file grows by a tenth
  index.forEach((i, e) => { if (!number.has(i)) { number.set(i, order.length); order.push(i); } index[e] = number.get(i); });
  for (const [name, i] of Object.entries(p.attributes)) {
    const a = j.accessors[i], step = pack(j.bufferViews[a.bufferView]).byteStride, from = views[a.bufferView], out = new Uint8Array(order.length * step);
    order.forEach((e, to) => { const [old, now] = e < a.count ? [e] : more[e - a.count]; out.set(from.subarray(old * step, (old + 1) * step), to * step); if (now && name === 'TEXCOORD_0') out.set(new Uint8Array(Uint16Array.from(now, (q) => Math.round(q * 65535)).buffer), to * step); });
    views[a.bufferView] = out; a.count = order.length; changed.add(a.bufferView);
  }
  changed.add(ix.bufferView); console.log(node.name, more.length, 'more corners');
}
let read = 0, plain = 0; const parts = [];
j.bufferViews.forEach((v, i) => {
  const x = pack(v), data = changed.has(i) ? E.encodeGltfBuffer(views[i], views[i].length / x.byteStride, x.byteStride, x.mode) : new Uint8Array(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength));
  if (changed.has(i)) delete x.filter; x.count = views[i].length / x.byteStride; x.byteOffset = read; x.byteLength = data.length; v.byteOffset = plain; v.byteLength = views[i].length;
  const pad = new Uint8Array(Math.ceil(data.length / 4) * 4); pad.set(data); parts.push(pad); read += pad.length; plain += Math.ceil(views[i].length / 4) * 4;
});
j.buffers[0].byteLength = read; j.buffers[1].byteLength = plain;
let text = JSON.stringify(j); while (Buffer.byteLength(text) % 4) text += ' ';
const size = Buffer.byteLength(text), head = Buffer.alloc(20), next = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + size + read, 8); head.writeUInt32LE(size, 12); head.write('JSON', 16); next.writeUInt32LE(read); next.write('BIN\0', 4);
model.glb = Buffer.concat([head, Buffer.from(text), next, ...parts]).toString('base64');
mkdirSync(new URL('work/geo', import.meta.url), { recursive: true }); writeFileSync(new URL(`work/geo/${type}.belly.json`, import.meta.url), JSON.stringify(moved)); writeFileSync(file, JSON.stringify(model));
console.log(moved.length, 'triangles of the underside have their own place now.', 'Next: belly.py', type);
