// ownbox.mjs <model.json>: the rooms behind the doors get a range of their own. This shape is stored in one range for all of it, so that body and moving parts meet; a small room then fills less than half of it.
import fs from 'node:fs';
import { MeshoptEncoder as E, MeshoptDecoder as D } from 'meshoptimizer'; await E.ready; await D.ready;
const file = process.argv[2], d = JSON.parse(fs.readFileSync(file, 'utf8')), b = Buffer.from(d.glb, 'base64'), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n).toString()), bin = b.subarray(20 + n + 8);
const X = 'EXT_meshopt_compression', views = j.bufferViews.map((v) => { const x = v.extensions[X]; if ((x.buffer ?? 0) !== 0) throw new Error('another buffer'); return bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength); });
let changed = 0;
for (const node of j.nodes) {
  if (!/^box\d$/.test(node.name)) continue; const a = j.accessors[j.meshes[node.mesh].primitives[0].attributes.POSITION], v = j.bufferViews[a.bufferView], x = v.extensions[X];
  if (j.accessors.filter((o) => o.bufferView === a.bufferView).length > 1 || x.count !== a.count || x.byteStride !== 8 || (x.filter ?? 'NONE') !== 'NONE' || a.byteOffset) throw new Error('not as expected: ' + node.name);
  if (j.nodes.filter((o) => o.mesh === node.mesh).length > 1) throw new Error('shared mesh');
  if (Math.max(...a.max) > 16000) { console.log(node.name, 'fine already'); continue; }
  const raw = new Uint8Array(a.count * 8); D.decodeGltfBuffer(raw, a.count, 8, views[a.bufferView], x.mode, x.filter); const p = new Int16Array(raw.buffer), s = node.scale[0], t = node.translation ?? [0, 0, 0];
  const at = [0, 1, 2].map((k) => { let lo = 1e9, hi = -1e9; for (let i = 0; i < a.count; i++) { lo = Math.min(lo, p[i * 4 + k]); hi = Math.max(hi, p[i * 4 + k]); } return [lo, hi]; }), half = Math.max(...at.map(([lo, hi]) => (hi - lo) / 2)), mid = at.map(([lo, hi]) => (lo + hi) / 2);
  const q = new Int16Array(p.length), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; let off = 0; const scale = s * half / 32767, where = mid.map((m, k) => m / 32767 * s + t[k]);
  for (let i = 0; i < a.count; i++) for (let k = 0; k < 3; k++) { const w = Math.max(-32767, Math.min(32767, Math.round((p[i * 4 + k] - mid[k]) / half * 8191) * 4)); q[i * 4 + k] = w; lo[k] = Math.min(lo[k], w); hi[k] = Math.max(hi[k], w); off = Math.max(off, Math.abs(w / 32767 * scale + where[k] - (p[i * 4 + k] / 32767 * s + t[k]))); }
  const all = j.nodes.filter((o) => o.mesh !== undefined && j.meshes[o.mesh].primitives[0].attributes.POSITION === j.meshes[node.mesh].primitives[0].attributes.POSITION); if (all.some((o) => !/^box\d$/.test(o.name) || o.scale[0] !== s || (o.translation ?? [0, 0, 0]).some((w, k) => w !== t[k]))) throw new Error('shared with something else'); for (const o of all) { o.scale = [scale, scale, scale]; o.translation = where; } a.min = lo; a.max = hi; views[a.bufferView] = Buffer.from(E.encodeGltfBuffer(new Uint8Array(q.buffer), a.count, 8, 'ATTRIBUTES')); changed++;
  const back = new Uint8Array(raw.length); D.decodeGltfBuffer(back, a.count, 8, views[a.bufferView], 'ATTRIBUTES'); if (Buffer.compare(Buffer.from(back), Buffer.from(q.buffer))) throw new Error('does not come back');
  console.log(all.map((o) => o.name).join(), 'range', node.scale[0].toFixed(3), 'instead of', s.toFixed(3), 'furthest off', (off * 1000).toFixed(2), 'mm', a.min, a.max);
}
if (changed) {
  let at = 0; const out = []; views.forEach((v, i) => { const x = j.bufferViews[i].extensions[X]; x.byteOffset = at; x.byteLength = v.length; const pad = Buffer.alloc((4 - v.length % 4) % 4); out.push(v, pad); at += v.length + pad.length; });
  const data = Buffer.concat(out); j.buffers[0].byteLength = data.length; let text = Buffer.from(JSON.stringify(j)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + data.length, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16); mid.writeUInt32LE(data.length, 0); mid.writeUInt32LE(0x4e4942, 4);
  d.glb = Buffer.concat([head, text, mid, data]).toString('base64'); fs.writeFileSync(file, JSON.stringify(d));
}
