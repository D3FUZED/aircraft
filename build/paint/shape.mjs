// Opens the shape of an aircraft (model.json) so that a tool can move its corners, and packs it again. sister.mjs, neo.mjs, winglet.mjs and longer.mjs use it.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { MeshoptDecoder as D } from '../../node_modules/meshoptimizer/meshopt_decoder.mjs';
import { MeshoptEncoder as E } from '../../node_modules/meshoptimizer/meshopt_encoder.js';

await D.ready; await E.ready;
export const folder = new URL('../../assets/aircraft/', import.meta.url), json = (f) => JSON.parse(readFileSync(new URL(f, folder)));
/** How a list of numbers is packed: how many there are, and how many bytes each takes. */
export const pack = (v) => v.extensions.EXT_meshopt_compression;
/** `j` says what the shape is made of, `views` are its lists of bytes, one for each of `j.bufferViews`. */
export function open(id) {
  const { notice, glb: text } = json(`${id}/model.json`), glb = Buffer.from(text, 'base64'), n = glb.readUInt32LE(12), j = JSON.parse(glb.subarray(20, 20 + n)), bin = glb.subarray(28 + n);
  return { notice, j, views: j.bufferViews.map((v) => { const x = pack(v), out = new Uint8Array(x.count * x.byteStride); D.decodeGltfBuffer(out, x.count, x.byteStride, new Uint8Array(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength)), x.mode, x.filter); return out; }) };
}
/** The file again. Every list says its own length, so it may have become longer or shorter. */
export function packed({ j, views }) {
  let read = 0, plain = 0; const parts = [];
  j.bufferViews.forEach((v, i) => {
    const x = pack(v), data = E.encodeGltfBuffer(views[i], views[i].length / x.byteStride, x.byteStride, x.mode);
    delete x.filter; x.count = views[i].length / x.byteStride; x.byteOffset = read; x.byteLength = data.length; v.byteOffset = plain; v.byteLength = views[i].length;
    const pad = new Uint8Array(Math.ceil(data.length / 4) * 4); pad.set(data); parts.push(pad); read += pad.length; plain += Math.ceil(views[i].length / 4) * 4;
  });
  j.buffers[0].byteLength = read; j.buffers[1].byteLength = plain;
  let text = JSON.stringify(j); while (Buffer.byteLength(text) % 4) text += ' ';
  const size = Buffer.byteLength(text), head = Buffer.alloc(20), next = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + size + read, 8); head.writeUInt32LE(size, 12); head.write('JSON', 16); next.writeUInt32LE(read); next.write('BIN\0', 4);
  return Buffer.concat([head, Buffer.from(text), next, ...parts]);
}
/** The lowest and the highest of a list of corners, as the file wants to know them: the numbers as they are stored, also where they stand for parts of one. */
export function bounds(a, q) { const every = (c, f, from) => { let m = from; for (let e = c; e < q.length; e += 4) m = f(m, q[e]); return m; }; a.min = [0, 1, 2].map((c) => every(c, Math.min, Infinity)); a.max = [0, 1, 2].map((c) => every(c, Math.max, -Infinity)); }
/** Puts a line about this shape into one of the lists that are written by hand, above that of the one it was made of. */
export function line(text, type, of, own) { const all = text.split('\n').filter((q) => !q.startsWith(`"${type}"`)); all.splice(all.findIndex((q) => q.startsWith(`"${of}"`)), 0, `"${type}": ${JSON.stringify(own)},`); return all.join('\n'); }

/** A nickname stands on the shape `type` where it stands on the shape `of` that it was made from. */
export function named(type, of) {
  const f = new URL('names.json', folder), rows = readFileSync(f, 'utf8').split('\n').filter((q) => !q.startsWith(`"${type}"`)), same = rows.findIndex((q) => q.startsWith(`"${of}"`)), next = rows.findIndex((q) => q.startsWith('"') && q > `"${type}"`);
  if (same >= 0) { rows.splice(next < 0 ? rows.length : next, 0, rows[same].replace(of, type)); writeFileSync(f, rows.join('\n')); }
}

const clamp = (v) => Math.max(0, Math.min(1, v));
/** Which corners hang together, by where they are. */
export function pieces(P, I) {
  const up = P.map((_, i) => i), at = new Map(), find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  P.forEach((p, i) => { const k = p.map((v) => Math.round(v * 300)).join(); if (at.has(k)) up[find(i)] = find(at.get(k)); else at.set(k, i); });
  for (let k = 0; k < I.length; k += 3) { up[find(I[k + 1])] = find(I[k]); up[find(I[k + 2])] = find(I[k]); }
  const all = new Map(); P.forEach((_, i) => { const g = find(i); if (!all.has(g)) all.set(g, []); all.get(g).push(i); }); return [...all.values()];
}
export const normalOf = (a, b, c) => { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]); return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; }, unit = (n) => { const l = Math.hypot(...n) || 1; return n.map((v) => v / l); };
/** The corners of a body, in metres: where they are, which way they look, where they lie in the picture, and the triangles. */
export function corners(views, j, node, index) {
  const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], n = at('POSITION').count, pos = new Int16Array(views[at('POSITION').bufferView].buffer), wide = at('NORMAL').componentType === 5122, nor = new (wide ? Int16Array : Int8Array)(views[at('NORMAL').bufferView].buffer), step = pack(j.bufferViews[at('NORMAL').bufferView]).byteStride / (wide ? 2 : 1), uv = new Uint16Array(views[at('TEXCOORD_0').bufferView].buffer), all = (of) => Array.from({ length: n }, (_, i) => of(i));
  return { P: all((i) => [0, 1, 2].map((c) => pos[i * 4 + c] / 32767 * node.scale[c] + node.translation[c])), N: all((i) => [0, 1, 2].map((c) => nor[i * step + c] / (wide ? 32767 : 127))), U: all((i) => [uv[i * 2] / 65535, uv[i * 2 + 1] / 65535]), I: [...index], step, wide };
}
export const triangles = (views, ix) => new (ix.componentType === 5125 ? Uint32Array : Uint16Array)(views[ix.bufferView].buffer, ix.byteOffset ?? 0, ix.count);
/**
 * A wing where it is cut, in parts of its depth: how far behind the front edge, how far above the line from edge to edge (`tilt` turns that line, `lean` is how much the wing rises there).
 * Give ten places above and five below: from further away only some of them are used.
 */
const A330 = { top: [[0, 0], [0.015, 0.021], [0.04, 0.036], [0.1, 0.057], [0.2, 0.074], [0.32, 0.083], [0.5, 0.082], [0.7, 0.06], [0.86, 0.032], [1, 0.001]], under: [[0.015, -0.009], [0.05, -0.011], [0.18, -0.013], [0.4, -0.012], [0.7, -0.007]], tilt: 0.045 / 2.64, lean: 0.09 };
const FEWER = [[null, null, 1], [[0, 2, 4, 6, 8, 9], [2, 4], 2], [[0, 5, 9], [], 4]];
/** The point between two corners, `f` of the way from the first to the second, as a new corner. */
export const corner = ({ P, N, U }, i, k, f) => { P.push(P[i].map((v, c) => v + (P[k][c] - v) * f)); N.push(unit(N[i].map((v, c) => v + (N[k][c] - v) * f))); U.push(U[i].map((v, c) => v + (U[k][c] - v) * f)); return P.length - 1; };
/** Cuts both wings off, this far out. */
export function trim(body, cut) {
  const { P, I } = body, next = [];
  for (let k = 0; k < I.length; k += 3) {
    const t = [I[k], I[k + 1], I[k + 2]], over = t.map((i) => Math.abs(P[i][0]) - cut), out = over.filter((v) => v > 0).length; if (out === 3) continue; if (!out) { next.push(...t); continue; }
    const kept = []; for (let e = 0; e < 3; e++) { const f = (e + 1) % 3; if (over[e] <= 0) kept.push(t[e]); if ((over[e] <= 0) !== (over[f] <= 0)) kept.push(corner(body, t[e], t[f], over[e] / (over[e] - over[f]))); }
    for (let e = 2; e < kept.length; e++) next.push(kept[0], kept[e - 1], kept[e]);
  }
  body.I = next;
}
/**
 * Puts new tips on: rings around the wing, one for each station (how far out, front edge, rear edge, height, and how thick beside the wing itself). `painted` is the first one that wears what airlines paint on their tips.
 * `spot` says what a corner shows: on which side, which face (`top` and `under` before that station, `in` and `out` behind it), how far along the tip and along its depth, and its place.
 */
export function tips(body, level, all, first, spot, wing = A330) {
  const { P, N, U, I } = body, [above, below, every] = FEWER[level], top = above ? above.map((i) => wing.top[i]) : wing.top, under = below ? below.map((i) => wing.under[i]) : wing.under;
  const stations = all.filter((_, i) => i % every === 0 || i === first || i === all.length - 1), run = [0]; for (let i = 1; i < stations.length; i++) run.push(run[i - 1] + Math.hypot(stations[i][0] - stations[i - 1][0], stations[i][3] - stations[i - 1][3]));
  const painted = stations.indexOf(all[first]);
  for (const side of [1, -1]) for (const [face, ring] of [['top', top], ['under', [top[0], ...under, top.at(-1)]]]) for (const [a, b, kind] of [[0, painted, face], [painted, stations.length - 1, face === 'top' ? 'in' : 'out']]) {
    const first = P.length;
    for (let i = a; i <= b; i++) {
      const [x, z0, z1, y, thick = 1] = stations[i], [l, m] = [stations[Math.max(0, i - 1)], stations[Math.min(stations.length - 1, i + 1)]], lean = i === 0 ? wing.lean : Math.atan2(m[3] - l[3], m[0] - l[0]), deep = z1 - z0;
      for (const [c, up] of ring) { const h = up * deep * thick, q = [x - Math.sin(lean) * h, y + wing.tilt * c * deep + Math.cos(lean) * h, z0 + c * deep]; P.push([q[0] * side, q[1], q[2]]); U.push(spot(side, kind, (run[i] - run[painted]) / (run.at(-1) - run[painted]), c, q)); N.push([0, 0, 0]); }
    }
    const w = ring.length; for (let i = 0; i < b - a; i++) for (let c = 0; c < w - 1; c++) { const q = [first + i * w + c, first + i * w + c + 1, first + (i + 1) * w + c + 1, first + (i + 1) * w + c]; for (const t of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) { const m = normalOf(...t.map((k) => P[k])); if (Math.hypot(...m) < 1e-7) continue; const good = (face === 'top') === (m[1] > 0); I.push(...(good ? t : [t[0], t[2], t[1]])); for (const k of t) N[k] = N[k].map((v, e) => v + (good ? m[e] : -m[e])); } }
    for (let i = first; i < P.length; i++) N[i] = unit(N[i]);
  }
}
/** Puts everything back into the lists of the file, with only the corners that are still used. `lists` keeps the triangles until `write`. */
/** Packs a body again. `like` in it says for a corner that is new of which other one it has the rest from, such as the number of its door or leg. */
export function store({ j, views }, node, body, lists) {
  const { P, N, U, step } = body, p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], ix = j.accessors[p.indices], most = body.wide ? 32767 : 127; let { I } = body;
  const number = new Map(), order = []; I = I.map((i) => { if (!number.has(i)) { number.set(i, order.length); order.push(i); } return number.get(i); });
  const range = [0, 1, 2].map((c) => order.reduce(([a, b], i) => [Math.min(a, P[i][c]), Math.max(b, P[i][c])], [Infinity, -Infinity])), mid = range.map(([a, b]) => (a + b) / 2), size = Math.max(...range.map(([a, b]) => (b - a) / 2)); node.scale = [size, size, size]; node.translation = mid;
  const list = (name, make) => { const a = at(name), bytes = pack(j.bufferViews[a.bufferView]).byteStride, out = make(order.length, bytes); views[a.bufferView] = new Uint8Array(out.buffer); a.count = order.length; if (name === 'POSITION') bounds(a, out); };
  list('POSITION', (l) => { const q = new Int16Array(l * 4); order.forEach((i, e) => { for (let c = 0; c < 3; c++) q[e * 4 + c] = Math.round((P[i][c] - mid[c]) / size * 32767); }); return q; });
  list('NORMAL', (l) => { const q = new (body.wide ? Int16Array : Int8Array)(l * step); order.forEach((i, e) => { for (let c = 0; c < 3; c++) q[e * step + c] = Math.round(N[i][c] * most); }); return q; });
  list('TEXCOORD_0', (l) => { const q = new Uint16Array(l * 2); order.forEach((i, e) => { for (let c = 0; c < 2; c++) q[e * 2 + c] = Math.round(clamp(U[i][c]) * 65535); }); return q; });
  for (const [name, i] of Object.entries(p.attributes)) if (!['POSITION', 'NORMAL', 'TEXCOORD_0'].includes(name)) { const a = j.accessors[i], bytes = pack(j.bufferViews[a.bufferView]).byteStride, from = views[a.bufferView]; const of = order.map((e) => body.like?.get(e) ?? e); if (of.some((e) => e * bytes >= from.length)) throw new Error(`New corners have no ${name}`); list(name, (l) => { const q = new Uint8Array(l * bytes); of.forEach((e, to) => q.set(from.subarray(e * bytes, (e + 1) * bytes), to * bytes)); return q; }); }
  const wide = lists.get(ix).constructor; if (order.length > 65535 && wide === Uint16Array) throw new Error('Too many corners'); lists.set(ix, wide.from(I));
  return I.length / 3;
}
/** Writes the shape of a type. The lists of triangles can share one list of bytes. */
export function write(shape, lists, type, name, notice) {
  const { views } = shape;
  for (const b of new Set([...lists.keys()].map((a) => a.bufferView))) { let from = 0; const all = [...lists].filter(([a]) => a.bufferView === b); for (const [a, q] of all) { a.byteOffset = from; a.count = q.length; from += q.byteLength; } const out = new Uint8Array(from); for (const [a, q] of all) out.set(new Uint8Array(q.buffer, q.byteOffset, q.byteLength), a.byteOffset); views[b] = out; }
  const file = packed(shape); mkdirSync(new URL(type, folder), { recursive: true });
  writeFileSync(new URL(`${type}/model.json`, folder), JSON.stringify({ notice: shape.notice.replace(/^[^,]*/, name).replace(/$/, ` ${notice}`), glb: file.toString('base64') })); return Math.round(file.length / 1024);
}
