// sister.mjs <type>: makes a shape out of its longer or shorter sister, such as the A319 out of the A320. Then sister.py <type>, which gives it its place in the pictures of that one.
// Both share every picture, so the second shape costs no memory for paint. What lies elsewhere on the shorter body (names, windows, stripes) has a place of its own, where the picture of the other is empty.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { bounds as extent, folder, json, line, open, pack, packed } from './shape.mjs';

const type = process.argv[2], R = JSON.parse(readFileSync(new URL('sisters.json', import.meta.url)))[type];
if (!R) throw new Error('Say first in sisters.json where it is shorter');
const strips = R.strips.map((s) => ({ k: R.k, u: R.u, own: R.own, ...s }));
const shape = open(R.of), { j, views } = shape, meta = json('meta.json'), old = meta[R.of], round = (v) => Math.round(v * 1e5) / 1e5;
/** Where a place on the body lies after the change, still counted from the middle of the other one. */
const along = (z) => { const L = R.line, i = Math.max(1, L.findIndex(([a]) => z < a)), [a, b] = [L[i - 1], L[i]]; return a[1] + (z - a[0]) / (b[0] - a[0]) * (b[1] - a[1]); };
/** How much shorter the body is there: 1 is as it was. */
const steep = (z) => { const L = R.line, i = Math.max(1, L.findIndex(([a]) => z < a)); return (L[i][1] - L[i - 1][1]) / (L[i][0] - L[i - 1][0]); };
/** Everything that isn't the body keeps its form: the wings stay where they are, the tailplane goes with the tail. */
const moved = (z) => along(z) - z, wing = (z) => (z < R.behind ? 0 : moved(R.tail));
const range = (list) => list.reduce(([a, b], v) => [Math.min(a, v), Math.max(b, v)], [Infinity, -Infinity]);

const shifts = old.moves.map(() => 0), bounds = new Map(), count = [0, 0, 0], places = [];
for (const node of j.nodes) {
  const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], ix = j.accessors[p.indices], level = Number(node.name.at(-1)), move = node.name.startsWith('move');
  const wide = ix.componentType === 5125 ? Uint32Array : Uint16Array, index = new wide(views[ix.bufferView].buffer, ix.byteOffset ?? 0, ix.count);
  const pos = new Int16Array(views[at('POSITION').bufferView].buffer), nor = new Int8Array(views[at('NORMAL').bufferView].buffer), wideNormal = at('NORMAL').componentType === 5122, normal = wideNormal ? new Int16Array(nor.buffer) : nor, step = pack(j.bufferViews[at('NORMAL').bufferView]).byteStride / (wideNormal ? 2 : 1), most = wideNormal ? 32767 : 127;
  const uv = new Uint16Array(views[at('TEXCOORD_0').bufferView].buffer), part = p.attributes._PART === undefined ? null : views[at('_PART').bufferView], total = at('POSITION').count;
  const place = (i, c) => pos[i * 4 + c] / 32767 * node.scale[c] + node.translation[c], was = Array.from({ length: total }, (_, i) => place(i, 2));
  if (move) { // a door or a leg keeps its form and goes where its middle goes
    const of = old.moves.map(() => []); was.forEach((z, i) => of[part[i * 4]].push(z)); if (level === 0) of.forEach((l, i) => { const [a, b] = range(l), m = (a + b) / 2; shifts[i] = l.length ? Math.abs(m) > 3 || old.moves[i].ch !== 'G' ? moved(old.moves[i].ch === 'G' ? (m < 0 ? R.nose : R.tail) : m) : 0 : 0; });
  }
  const now = was.map((z, i) => z + (move ? shifts[part[i * 4]] : Math.abs(place(i, 0)) > R.wide ? wing(z) : moved(z)));
  // Which corners get a place of their own in the picture: those of triangles that lie whole in one of the strips of the body.
  const stripOf = (t) => strips.find(({ v }) => t.every((i) => { const y = uv[i * 2 + 1] / 65535 * R.size[1]; return y >= v[0] && y <= v[1]; }));
  const copies = new Map(), more = [];
  for (let k = 0; k < ix.count; k += 3) {
    const t = [index[k], index[k + 1], index[k + 2]], s = stripOf(t), z = t.map((i) => now[i]), mid = (z[0] + z[1] + z[2]) / 3; count[level] += 1;
    if (!s || node.name.startsWith('box') || mid < R.from[0] || mid > R.from[1] || Math.min(...z) < R.room[0] || Math.max(...z) > R.room[1]) continue;
    if (t.some((i) => Math.abs(place(i, 0)) > R.wide || Math.abs(uv[i * 2] / 65535 * R.size[0] - (s.k * was[i] + s.u)) > 5)) continue; // something else that lies there
    t.forEach((i, e) => { if (!copies.has(i)) { copies.set(i, total + more.length); more.push([i, [(s.k * now[i] + s.own) / R.size[0], uv[i * 2 + 1] / 65535 + s.down / R.size[1]]]); } index[k + e] = copies.get(i); });
  }
  now.forEach((z, i) => {
    const slope = !move && Math.abs(place(i, 0)) <= R.wide ? Math.max(0.5, steep(was[i])) : 1; pos[i * 4 + 2] = Math.max(-32767, Math.min(32767, Math.round((z + R.middle - node.translation[2]) / node.scale[2] * 32767)));
    if (slope !== 1) { const q = [0, 1, 2].map((c) => normal[i * step + c] / most); q[2] /= slope; const l = Math.hypot(...q) || 1; q.forEach((v, c) => { normal[i * step + c] = Math.round(v / l * most); }); }
  });
  if (level === 0 && !move && node.name.startsWith('body')) places.push(...now);
  if (level === 0 && move) now.forEach((z, i) => { const name = old.moves[part[i * 4]].name, b = bounds.get(name) ?? [Infinity, -Infinity]; bounds.set(name, [Math.min(b[0], z), Math.max(b[1], z)]); });
  const order = [], number = new Map(); index.forEach((i, e) => { if (!number.has(i)) { number.set(i, order.length); order.push(i); } index[e] = number.get(i); });
  for (const [name, i] of Object.entries(p.attributes)) {
    const a = j.accessors[i], size = pack(j.bufferViews[a.bufferView]).byteStride, from = views[a.bufferView], out = new Uint8Array(order.length * size);
    order.forEach((e, to) => { const [o, u] = e < total ? [e] : more[e - total]; out.set(from.subarray(o * size, (o + 1) * size), to * size); if (u && name === 'TEXCOORD_0') out.set(new Uint8Array(Uint16Array.from(u, (q) => Math.round(q * 65535)).buffer), to * size); });
    views[a.bufferView] = out; a.count = order.length;
    if (name === 'POSITION') extent(a, new Int16Array(out.buffer));
  }
  console.log(node.name, total, 'corners,', more.length, 'with a place of their own');
}
const file = packed(shape); mkdirSync(new URL(type, folder), { recursive: true });
writeFileSync(new URL(`${type}/model.json`, folder), JSON.stringify({ notice: shape.notice.replace(/^[^,]*/, R.name).replace(/$/, ` ${R.notice}`), glb: file.toString('base64') }));

// What the other files say about it. `paint` is that of the other one: nothing is painted twice.
const [nose, tail] = range(places).map((z) => z + R.middle), index = (name) => old.moves.findIndex((m) => m.name === name), by = (z) => round(z + R.middle);
meta[type] = { ...old, len: round(tail - nose), nose: round(nose), tail: round(tail), tri: count.map(Math.round), kb: Math.round(file.length / 1024), sheet: R.of,
  doors: old.doors.map((d) => { const s = shifts[index(d.name)]; return { ...d, lo: [d.lo[0], d.lo[1], by(d.lo[2] + s)], hi: [d.hi[0], d.hi[1], by(d.hi[2] + s)] }; }),
  moves: old.moves.map((m, i) => ({ ...m, steps: m.steps.map((s) => (s.k === 'r' ? { ...s, c: [s.c[0], s.c[1], by(s.c[2] + shifts[i])] } : s)) })) };
writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
const onto = ([x, y, z]) => [x, y, round((Math.abs(x) > R.wide ? z + wing(z) : along(z)) + R.middle)];
const lights = json('lights.json'), l = lights.types[R.of], [x, y, z, h] = l.fin; lights.types[type] = { ...l, fin: [x, y, onto([9, 0, z])[2], h], lamps: l.lamps.map((q) => ({ ...q, p: onto(q.p) })) }; writeFileSync(new URL('lights.json', folder), JSON.stringify(lights));
const near = (v) => Math.round((v + R.middle) * 100) / 100, put = (name, own) => { const f = new URL(name, folder); writeFileSync(f, line(readFileSync(f, 'utf8'), type, R.of, own)); };
const e = json('engines.json')[R.of]; put('engines.json', { ...e, fan: { ...e.fan, tip: near(e.fan.tip), face: near(e.fan.face), cut: e.fan.cut.map(near) }, reverse: { ...e.reverse, from: near(e.reverse.from), to: near(e.reverse.to) } });
put('wings.json', { like: R.of, z: near(0) });
console.log(type, 'is', round(tail - nose), 'm long. Doors:', meta[type].doors.map((d) => `${d.name} ${round((d.lo[2] + d.hi[2]) / 2 - nose)}`).join(', '), 'behind the nose. Next: sister.py', type);
