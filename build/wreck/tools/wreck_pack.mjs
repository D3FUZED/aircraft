// Last step of the wreck: lighter versions, compact numbers, meshopt, one text file.
// usage: node wreck_pack.mjs <workfolder> <path to meshoptimizer> <out.json>     in: raw.bin + raw.json (from wreck_build.py)
import fs from 'fs'; import path from 'path'; import {pathToFileURL} from 'url';
const [W, MO, OUT] = process.argv.slice(2), {MeshoptEncoder: E, MeshoptSimplifier: S} = await import(pathToFileURL(path.join(MO, 'index.js'))); await E.ready; await S.ready;
const man = JSON.parse(fs.readFileSync(W + '/raw.json')), raw = fs.readFileSync(W + '/raw.bin'), ab = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length);
const f32 = (o, n) => new Float32Array(ab, o, n), u32 = (o, n) => new Uint32Array(ab, o, n), clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const chunks = []; let off = 0; const push = b => { const o = off; chunks.push(Buffer.from(b)); off += b.length; const pad = (4 - off % 4) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); off += pad; } return o; };
const pieces = {}; let total = [0, 0, 0];
for (const p of man.pieces) {
  const nv = p.nv, P = f32(p.P, nv * 3), N = f32(p.N, nv * 3), uv = f32(p.uv, nv * 2), m = f32(p.m, nv * 2), col = f32(p.col, nv * 3), X = f32(p.X, nv * 5) /* E S mat aoFront aoBack */, F = u32(p.F, p.nf * 3), L = u32(p.L, p.nf), rec = {lod: []};
  let last = null;
  for (let l = 0; l < 3; l++) {
    let idx = []; const has3 = L.includes(3); for (let i = 0; i < p.nf; i++) { const c = L[i]; if (l === 0 ? c < 3 : l === 1 ? (c >= 1 && c < 3) : (c === 3 || c === 2 || (!has3 && !L.includes(2) && c >= 1))) idx.push(F[i * 3], F[i * 3 + 1], F[i * 3 + 2]); }
    if (!idx.length) { rec.lod.push(rec.lod.at(-1) ?? null); continue; }
    idx = new Uint32Array(idx); const err = [p.err?.[0] ?? .0015, p.err?.[1] ?? .018, p.err?.[2] ?? .09][l];
    const at = new Float32Array(nv * 5); for (let i = 0; i < nv; i++) { at.set([N[i * 3], N[i * 3 + 1], N[i * 3 + 2], X[i * 5], X[i * 5 + 3]], i * 5); }
    let [r] = S.simplifyWithAttributes(idx, P, 3, at, 5, [.012, .012, .012, .03, .012].map(w => w * [1, 2, 4][l]), null, 0, err, ['ErrorAbsolute', ...(l ? ['Prune'] : [])]);
    if (l === 2 && r.length > (p.far ?? 1e9) * 3) [r] = S.simplifySloppy(r, P, 3, null, p.far * 3, .5);
    if (!r.length) { rec.lod.push(rec.lod.at(-1) ?? null); continue; }
    const [remap, n] = E.reorderMesh(r = new Uint32Array(r), true, true); let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < nv; i++) if (remap[i] !== 0xffffffff) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], P[i * 3 + k]); hi[k] = Math.max(hi[k], P[i * 3 + k]); }
    const sc = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], .001) / 2, c = [0, 1, 2].map(k => (lo[k] + hi[k]) / 2), B = new ArrayBuffer(n * 28), D = new DataView(B);
    for (let i = 0; i < nv; i++) { const j = remap[i]; if (j === 0xffffffff) continue; const o = j * 28;
      for (let k = 0; k < 3; k++) { D.setInt16(o + k * 2, Math.round((P[i * 3 + k] - c[k]) / sc * 32767), true); D.setInt8(o + 8 + k, Math.round(clamp(N[i * 3 + k], -1, 1) * 127)); D.setUint8(o + 20 + k, Math.round(clamp(col[i * 3 + k], 0, 1) * 255)); }
      D.setUint8(o + 6, Math.round(clamp(X[i * 5 + 3], 0, 1) * 31) * 8); D.setUint8(o + 7, Math.round(clamp(X[i * 5 + 4], 0, 1) * 31) * 8); D.setUint8(o + 11, X[i * 5 + 2]);
      for (let k = 0; k < 2; k++) { D.setUint16(o + 12 + k * 2, Math.round(clamp(uv[i * 2 + k], 0, 1) * 65535), true); D.setInt16(o + 16 + k * 2, Math.round(clamp(m[i * 2 + k], -31.9, 31.9) * 1024), true); }
      D.setUint8(o + 23, Math.round(clamp(X[i * 5], 0, 1) * 63) * 4); D.setUint8(o + 24, Math.round(clamp(X[i * 5 + 1], 0, 1) * 31) * 8); }
    const v = E.encodeVertexBuffer(new Uint8Array(B), n, 28), ix = E.encodeIndexBuffer(new Uint8Array(r.buffer, r.byteOffset, r.byteLength), r.length, 4);
    rec.lod.push({v: push(v), vl: v.length, n, i: push(ix), il: ix.length, k: r.length, c: c.map(x => +x.toFixed(5)), s: +sc.toFixed(6)}); total[l] += r.length / 3;
  }
  Object.assign(rec, p.meta || {}); pieces[p.name] = rec; const q = rec.lod.map(x => x ? x.k / 3 : 0); console.log(p.name.padEnd(16), 'raw', p.nf, 'tris', q.join(' / '), 'KB', ((rec.lod.reduce((a, x) => a + (x ? x.vl + x.il : 0), 0)) / 1024).toFixed(0));
}
const bin = Buffer.concat(chunks); fs.writeFileSync(OUT, JSON.stringify({...man.info, pieces, bin: bin.toString('base64')})); console.log('one of each, triangles', total.join(' / '), 'binary KB', bin.length >> 10, 'file KB', fs.statSync(OUT).size >> 10);
