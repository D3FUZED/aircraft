// apart.mjs <type> ...: mends how a shape lies in its picture: one place served two parts, a small piece had a plain white and took no paint, a sliver ran from one part to another, a slit let the sky through. On the aircraft itself nothing moves by more than a few millimetres.
// Run it again when a shape was brought over anew: what is already right stays. Then apart.py for the picture.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { bounds, corners, folder, open, packed, triangles } from './shape.mjs';

const HIGH = 1024, WIDE = 2048, PLAIN = [[0, WIDE], [1002, HIGH]]; // the plain colours are at the foot of a picture
// `at`: which corners, by where they are (metres: across, up, along; `both` for left and right alike). `from`: only those that lie here in the picture, in dots. Then one of these:
// `to`: where they go in the picture. `skin`: every piece lies where the paint beside it lies, and so wears it (`of`: only of a part that lies in this box as a whole). `by`: how far they go up and along on the aircraft, in metres. `strays: true`: slivers that run from one part to another lie with one of them. It comes last.
const both = true, skin = true;
const WRONG = {
  cl60: [
    { both, at: [[9.55, 9.85], [1.5, 2.95], [1.6, 2.65]], from: [[2010, 2024], [20, 58]], skin, of: [[9.4, 10], [1.4, 3.1], [1.5, 3]] }, // the front edges of the winglets were bare metal, and on the real ones they are painted
    { strays: true }, // slivers from the fin to the wing and the tailplane showed a hair of every colour in between
  ],
  b190: [ // the middle of the roof and the middle of the belly shared seven rows
    { at: [[-0.01, 0.01], [0.8, 1.5], [-9, 9]], from: [[0, 1900], [259, 266]], to: (u) => [u, 259] },
    { at: [[-0.01, 0.01], [2.5, 3.3], [-9, 9]], from: [[0, 1900], [255, 262]], to: (u) => [u, 262] },
  ],
  e35l: [
    { at: [[-0.01, 0.12], [0.8, 3], [-14, 12]], from: [[0, 1905], [246, 256.5]], to: (u) => [u, 246] }, // the middle of the belly lay under the ends of the winglets
    { at: [[9.4, 11], [1.7, 3.6], [2, 4.2]], from: [[1478, 1522], [822, 866.5]], to: (u, v) => [1440 + (u - 1479) * 2.03, 902 + (v - 823) * 2.03] }, // the right winglet had a quarter of the room of the left one, too little for a sign
    { at: [[9.4, 11], [1.7, 3.6], [2, 4.2]], from: [[1674, 1718], [822, 874.5]], to: (u, v) => [1600 + (u - 1675) * 1.92, 902 + (v - 823) * 1.92] },
    { at: [[-0.3, 0.3], [2.9, 3.5], [10.7, 11.2]], from: [[80, 96], [1008, 1024]], to: () => [344, 1016] }, // the cone at the tail is bare metal, and the pipe in it bronze from the heat
    { at: [[-0.12, 0.12], [3.1, 3.5], [11, 11.6]], from: [[144, 160], [1008, 1024]], to: () => [488, 1016] },
    { at: [[-0.12, 0.12], [2.85, 3.5], [11.25, 11.45]], from: [[480, 496], [1008, 1024]], to: () => [504, 1016] }, // black inside
    { both, at: [[1.1, 3.9], [6.25, 6.85], [11.4, 13.2]], from: [[176, 192], [1008, 1024]], skin }, // covers of hinges on the tailplane, plates at the pod, the rear edge of the fin
    { both, at: [[6.5, 10.2], [1.5, 2.3], [0.6, 3.1]], from: [[176, 192], [1008, 1024]], skin }, // small plates on the wing
    { both, at: [[3.5, 7.4], [1.4, 2], [1.9, 3.1]], from: [[240, 256], [1008, 1024]], skin }, // the ends of the covers under the flaps
    { both, at: [[8.2, 8.45], [1.6, 2.1], [2.3, 2.5]], from: [[176, 192], [1008, 1024]], to: (u, v, [x]) => [(x > 0 ? 659 : 487) + (Math.abs(x) - 8.52) * 9.6, 808 + (Math.abs(x) - 8.52) * 27] }, // two of them lie over a gap between the parts of the wing
    { at: [[-0.13, 0.13], [6.1, 6.75], [10.2, 10.7]], from: [[176, 192], [1008, 1024]], skin },
    { at: [[-0.02, 0.02], [3.3, 6.2], [11.1, 12.2]], from: [[176, 192], [1008, 1024]], skin },
  ],
  pc24: [
    { both, at: [[0.05, 0.9], [0.55, 0.8], [-0.2, 0.65]], from: [[1989, 1999], [911, 920]], skin }, // rings round the wheels
    { at: [[-1, -0.5], [1.2, 2.7], [-4.4, -3.6]], from: [[1975, 1985], [911, 920]], to: (u, v, [, y, z]) => [180 + (z + 4.348) * 100, 394 - (y - 1.231) * 100] }, // the frame of the front door had one grey dot. The aerials lie in the middle of it
    { both, at: [[1.8, 5], [0.8, 1.3], [0.88, 1.1]], from: [[16, 32], [1008, 1024]], skin }, // the rear ends of the covers under the wing
    { both, at: [[0.1, 0.35], [3.8, 4], [5.4, 5.8]], from: [[1902, 1906], [866, 870]], to: (u, v, [x, , z]) => [208 + (z - 5.46) / 0.27 * 12, 318 + (Math.abs(x) - 0.11) / 0.23 * 8] }, // the aerials on the fin
  ],
  e55p: [ // plain white or grey, and on a dark aircraft the first thing that one sees: the doors on the main legs, the plates that close their wells, the fronts of the elevators
    { both, at: [[1.45, 1.97], [0.2, 0.99], [-0.12, 0.47]], from: [[48, 64], [1008, 1024]], skin },
    { both, at: [[0.74, 1.58], [0.65, 0.95], [-0.32, 0.49]], from: [[48, 64], [1008, 1024]], skin },
    { both, at: [[0.15, 2.87], [4.55, 4.95], [6.47, 7.34]], from: [[48, 64], [1008, 1024]], skin },
    { both, at: [[0, 0.12], [4.4, 5], [5.45, 7.4]], from: [[0, 32], [1008, 1024]], skin }, // the top of the fin, that one sees under the pod
    { both, at: [[1.4, 1.58], [1.8, 2], [1.25, 1.75]], from: [[1447, 1455], [863, 871]], skin }, // the scoop under the right engine lay beside the pod in the picture
    { both, at: [[1.42, 1.49], [1.7, 1.95], [2.15, 2.35]], from: [[48, 64], [1008, 1024]], skin }, // the drain under each engine
    { both, at: [[0.02, 0.07], [2.84, 3.01], [3.5, 3.76]], from: [[48, 64], [1008, 1024]], skin }, // the two small scoops in front of the fin
  ],
  pc12: [ // the neck behind the propeller and the scoop under the nose were plain white
    { at: [[-0.3, 0.3], [1.4, 1.6], [-6.6, -6.3]], from: [[80, 96], [1008, 1024]], to: () => [1219, 815] },
    { at: [[-0.12, 0.12], [0.95, 1.1], [-5.97, -5.61]], from: [[80, 96], [1008, 1024]], to: () => [1196, 816] },
    { at: [[-0.5, -0.4], [2.6, 2.7], [-3.1, -2.2]], from: PLAIN, skin }, // the gutter over the front door
    { at: [[0.92, 1.1], [0.75, 1.08], [-1.48, -0.09]], from: [[1990, 2022], [763, 798]], to: () => [877, 935] }, // a cover under the right wing lay one dot beside the end of a wing
    { both, at: [[0.13, 0.31], [3.15, 3.2], [5, 5.4]], from: PLAIN, to: (u, v, [x, , z]) => [364 + (z - 5.05) / 0.3 * 12, 521 + (Math.abs(x) - 0.14) / 0.16 * 8] }, // the aerials on the fin
    { both, at: [[-0.001, 0.018], [3.561, 3.565], [6.504, 6.508]], by: [-0.003, -0.006] }, // slits round the tab in the rudder and above it
    { both, at: [[-0.001, 0.023], [2.5605, 2.5635], [6.071, 6.075]], by: [-0.003, -0.006] },
    { both, at: [[0.043, 0.047], [3.603, 3.606], [6.37, 6.374]], by: [0.002, -0.003] },
    { both, at: [[0.08, 0.086], [3.823, 3.827], [6.238, 6.244]], by: [0.004, 0] },
    { both, at: [[0.07, 0.076], [3.796, 3.8], [6.29, 6.296]], by: [0.004, 0] },
    { both, at: [[0.042, 0.048], [3.784, 3.788], [6.446, 6.452]], by: [0.004, 0] },
    { at: [[-0.001, 0.001], [3.766, 3.77], [6.68, 6.686]], by: [0.004, 0.001] },
    { at: [[-0.001, 0.001], [3.809, 3.813], [6.266, 6.272]], by: [0.004, 0] },
  ],
};
// A shape that we don't give away has its rows in private.json, under `wrong`, as small.py has them there. `to` is a function above and one place in the picture there: a plain colour at its foot.
const PRIVATE = new URL('private.json', import.meta.url); if (existsSync(PRIVATE)) for (const [t, { wrong }] of Object.entries(JSON.parse(readFileSync(PRIVATE, 'utf8')))) if (wrong) WRONG[t] = wrong.map((r) => (r.to ? { ...r, to: () => r.to } : r));
/** Which triangles hang together, on the aircraft and in the picture. */
function islands(P, U, I) {
  const up = P.map((_, i) => i), at = new Map(), find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  P.forEach((p, i) => { const k = [...p.map((v) => Math.round(v * 250)), Math.round(U[i][0] * WIDE * 8), Math.round(U[i][1] * HIGH * 8)].join(); if (at.has(k)) up[find(i)] = find(at.get(k)); else at.set(k, i); });
  for (let k = 0; k < I.length; k += 3) { up[find(I[k + 1])] = find(I[k]); up[find(I[k + 2])] = find(I[k]); }
  return find;
}
const less = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0), far = (a, b) => Math.hypot(...less(a, b));
/** The point of a triangle that is nearest to `p`, as parts of its corners. */
function nearest(p, [a, b, c]) {
  const ab = less(b, a), ac = less(c, a), ap = less(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap); if (d1 <= 0 && d2 <= 0) return [1, 0, 0];
  const bp = less(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp); if (d3 >= 0 && d4 <= d3) return [0, 1, 0];
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) { const v = d1 / (d1 - d3); return [1 - v, v, 0]; }
  const cp = less(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp); if (d6 >= 0 && d5 <= d6) return [0, 0, 1];
  const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) { const w = d2 / (d2 - d6); return [1 - w, 0, w]; }
  const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const w = (d4 - d3) / (d4 - d3 + d5 - d6); return [0, 1 - w, w]; }
  const s = 1 / (va + vb + vc); return [1 - vb * s - vc * s, vb * s, vc * s];
}
/** Triangles that run right across the picture though they are small, and how many dots a metre usually takes. */
function slivers(P, U, I) {
  const all = []; for (let k = 0; k < I.length; k += 3) { const t = I.slice(k, k + 3), pairs = [[0, 1], [1, 2], [2, 0]].map(([e, f]) => [t[e], t[f]]), run = Math.max(...pairs.map(([e, f]) => Math.hypot((U[e][0] - U[f][0]) * WIDE, (U[e][1] - U[f][1]) * HIGH))), long = Math.max(0.001, ...pairs.map(([e, f]) => far(P[e], P[f]))); all.push([k, run, run / long]); }
  const usual = all.map((q) => q[2]).filter((v) => v > 0).sort((x, y) => x - y), mid = usual[usual.length >> 1]; return { mid, bad: all.filter(([, d, s]) => d > 40 && s > (d > 200 ? 4 : 8) * mid).map(([k]) => k) };
}
const mix = (t, f) => t[0].map((_, c) => t.reduce((s, q, i) => s + q[c] * f[i], 0));

for (const type of process.argv.slice(2)) {
  if (!WRONG[type]) { console.log(type, 'has nothing to mend'); continue; }
  const { notice, j, views } = open(type), done = new Set(); let moved = 0, shifted = 0, given = 0;
  for (const node of j.nodes) {
    if (node.mesh === undefined) continue;
    const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], a = at('TEXCOORD_0'); if (done.has(a.bufferView)) continue; done.add(a.bufferView);
    const list = triangles(views, j.accessors[p.indices]), { P, U } = corners(views, j, node, list), I = [...list], uv = new Uint16Array(views[a.bufferView].buffer), pos = new Int16Array(views[at('POSITION').bufferView].buffer);
    const place = (i, to) => { const q = [Math.round(to[0] / WIDE * 65535), Math.round(to[1] / HIGH * 65535)]; if (Math.hypot(q[0] / 65535 * WIDE - U[i][0] * WIDE, q[1] / 65535 * HIGH - U[i][1] * HIGH) < 0.05) return; uv.set(q, i * 2); moved++; };
    for (const r of WRONG[type]) {
      const hit = P.map((_, i) => i).filter((i) => { if (!r.at) return false; const [u, v] = [U[i][0] * WIDE, U[i][1] * HIGH], q = r.both ? [Math.abs(P[i][0]), P[i][1], P[i][2]] : P[i]; return r.at.every(([lo, hi], c) => q[c] >= lo && q[c] <= hi) && (!r.from || u > r.from[0][0] && u < r.from[0][1] && v > r.from[1][0] + 0.02 && v < r.from[1][1]); });
      if (r.to) for (const i of hit) place(i, r.to(U[i][0] * WIDE, U[i][1] * HIGH, P[i]));
      if (r.by) for (const i of hit) { pos[i * 4 + 1] += Math.round(r.by[0] / node.scale[1] * 32767); pos[i * 4 + 2] += Math.round(r.by[1] / node.scale[2] * 32767); shifted++; }
      if (r.skin && hit.length) {
        const { bad, mid } = slivers(P, U, I), cross = new Set(bad), find = islands(P, U, I.filter((_, i) => !cross.has(i - i % 3))), size = new Map(), mine = new Set(hit.map(find)), all = [];
        for (let k = 0; k < I.length; k += 3) { if (cross.has(k)) continue; const t = I.slice(k, k + 3), [x, y, z] = t.map((i) => [U[i][0] * WIDE, U[i][1] * HIGH]), wide = Math.abs((y[0] - x[0]) * (z[1] - x[1]) - (z[0] - x[0]) * (y[1] - x[1])) / 2, g = find(t[0]); size.set(g, (size.get(g) ?? 0) + wide); if (wide > 0.05 && !mine.has(g) && x[1] < 1000) all.push([g, t]); }
        const out = new Set(r.of ? all.filter(([, t]) => t.some((i) => r.of.some(([lo, hi], c) => { const q = c ? P[i][c] : Math.abs(P[i][0]); return q < lo || q > hi; }))).map(([g]) => g) : []);
        const paint = all.filter(([g]) => size.get(g) > 500 && !out.has(g)).map(([, t]) => t), beside = (p, of) => { let best = [Infinity]; for (const t of of) { const q = t.map((i) => P[i]); if (Math.min(...q.map((c) => far(c, p))) > best[0] + 3) continue; const f = nearest(p, q), d = far(mix(q, f), p); if (d < best[0]) best = [d, mix(t.map((i) => U[i]), f)]; } return best; };
        if (paint.length) for (const g of mine) { // the corner that lies nearest to the paint leads, and the others stay near it, also where the paint next to them has its place elsewhere
          const own = hit.filter((i) => find(i) === g), [, [u, v]] = own.map((i) => beside(P[i], paint)).sort((x, y) => x[0] - y[0])[0], room = Math.max(30, 3 * mid * Math.max(...own.map((i) => far(P[i], P[own[0]])))), near = paint.filter((t) => t.some((i) => Math.hypot((U[i][0] - u) * WIDE, (U[i][1] - v) * HIGH) < room));
          for (const i of own) { const [, to] = beside(P[i], near); if (to) place(i, [to[0] * WIDE, to[1] * HIGH]); }
        }
      }
      if (r.strays) { // a sliver from one island to another: one of its corners stays, and the others get a second place in the picture, beside that one
        const { bad, mid } = slivers(P, U, I), skip = new Set(bad), good = [], more = []; for (let k = 0; k < I.length; k += 3) if (!skip.has(k)) good.push(I.slice(k, k + 3));
        for (const k of bad) {
          const t = I.slice(k, k + 3), long = Math.max(far(P[t[0]], P[t[1]]), far(P[t[1]], P[t[2]]), far(P[t[2]], P[t[0]])), all = t.map((i, e) => {
            const [u, v] = U[i], room = Math.max(30, 3 * mid * long), near = good.filter((q) => q.some((c) => Math.hypot((U[c][0] - u) * WIDE, (U[c][1] - v) * HIGH) < room)); let cost = near.length ? 0 : Infinity;
            const to = t.map((c, f) => { if (f === e || !near.length) return null; let best = [Infinity]; for (const q of near) { const w = q.map((x) => P[x]), m = nearest(P[c], w), d = far(mix(w, m), P[c]); if (d < best[0]) best = [d, mix(q.map((x) => U[x]), m)]; } cost += best[0] + (Math.hypot((best[1][0] - U[c][0]) * WIDE, (best[1][1] - U[c][1]) * HIGH) > 1 ? 0.0001 : 0); return best[1]; }); return { cost, to };
          }), { cost, to } = all.sort((x, y) => x.cost - y.cost)[0], now = to.map((q, e) => q ?? U[t[e]]), wide = (w) => Math.max(...[[0, 1], [1, 2], [2, 0]].map(([e, f]) => Math.hypot((w[e][0] - w[f][0]) * WIDE, (w[e][1] - w[f][1]) * HIGH))); if (cost > 0.2 || wide(now) > 0.5 * wide(t.map((i) => U[i]))) continue;
          to.forEach((q, e) => { if (q && Math.hypot((q[0] - U[t[e]][0]) * WIDE, (q[1] - U[t[e]][1]) * HIGH) > 1) more.push([k + e, t[e], Math.round(q[0] * 65535), Math.round(q[1] * 65535)]); });
        }
        if (more.length) {
          const n = a.count; for (const name of Object.keys(p.attributes)) { const b = at(name), old = views[b.bufferView], step = old.length / b.count, out = new Uint8Array(old.length + more.length * step); out.set(old); more.forEach(([, i], e) => out.set(old.subarray(i * step, (i + 1) * step), (n + e) * step)); views[b.bufferView] = out; b.count = n + more.length; }
          const now = new Uint16Array(views[a.bufferView].buffer); more.forEach(([k, , u, v], e) => { now.set([u, v], (n + e) * 2); list[k] = n + e; }); given += more.length;
        }
      }
    }
    const q = at('POSITION'); if (shifted) bounds(q, new Int16Array(views[q.bufferView].buffer));
  }
  if (moved || shifted || given) writeFileSync(new URL(`${type}/model.json`, folder), JSON.stringify({ notice, glb: packed({ j, views }).toString('base64') }));
  console.log(type, moved, 'corners moved in the picture,', shifted, 'on the aircraft,', given, 'new');
}
