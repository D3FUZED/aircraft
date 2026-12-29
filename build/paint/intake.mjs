// intake.mjs <shape>: gives engines another front: a rounded edge, the duct behind it, a ring of vanes that stand still, and the cone in the middle of them, which stands still too.
// For engines of the older kind, whose first blades turn behind such vanes. What turns is drawn by the game: engines.json, with `"spinner": "fixed"` for its fan. Run it once, on a shape that has its old front.
import { writeFileSync } from 'node:fs';
import { corners, folder, json, normalOf, open, store, triangles, unit, write } from './shape.mjs';

/**
 * Metres around the middle of an engine, and from front to back as in engines.json.
 * `edge` is the foremost circle, `throat` the narrowest one, `duct` goes on from there. `disc` closes the duct for whoever draws the shape without the game's fan.
 * `own`: what belongs to the old front has its colour from a spot in the picture up to `u` and from `v` on, and ends at `back`. `spots` are those of the new parts.
 * `inside`: the rooms behind the doors, which show when a door is open, end so far from the middle of the aircraft. The workshop took the buckets for doors too and built such a room behind each: grey boards beside every engine.
 */
const TYPES = {
  // The engine's handbook (Lozitsky and others, 1988) has 26 fixed vanes, a fixed cone, 31 blades behind them, a fan of 1.455 m, and 5.448 m from the front to the end of the buckets.
  // The narrowest place follows from the 279 kg of air a second that it says: about 1.34 m, for the usual two thirds of the speed of sound.
  il76: {
    at: [[6.398, 4.208, 0], [10.754, 3.951, 2.057]], edge: [0.745, -11.83], throat: [0.67, -11.58], duct: [[0.7, -11.33], [0.7275, -11.06], [0.7275, -10.45]], disc: -10.56,
    vanes: { n: 26, from: -11.06, to: -10.86, turn: 0.2, thick: 0.014 }, cone: { r: 0.255, tip: -11.5, base: -11.08, end: -10.71, bend: 0.62 },
    inside: 4.3, own: { u: 120, v: 1005, r: 1.07, back: -10.15 }, spots: { edge: [56, 1016], duct: [136, 1016], vane: [104, 1016], cone: [104, 1016], dark: [72, 1016] },
    says: 'On 29 December 2026 the front of its engines was built anew: a rounded edge, 26 vanes that stand still, and the cone in front of them. The rooms behind the shells of the reverse thrust were taken away.',
  },
};
/** For each level: how many corners a circle has, how many steps the edge has outside and inside, how many of the places in the duct count, how many steps a vane has from the inside out, and what the cone is made of. */
const LEVELS = [{ round: 40, out: 3, in: 3, duct: [0, 1, 2], vane: 2, cone: [16, 5] }, { round: 22, out: 2, in: 1, duct: [1, 2], vane: 1, cone: [10, 3] }, { round: 10, out: 1, in: 1, duct: [], vane: 0, cone: [6, 1] }];

const type = process.argv[2], R = TYPES[type]; if (!R) throw new Error(`Which one? ${Object.keys(TYPES).join(', ')}`);
const shape = open(type), { j, views } = shape, meta = json('meta.json'), { w, h } = meta[type], lists = new Map(), count = [0, 0, 0], TAU = 2 * Math.PI;
if (shape.notice.includes(R.says)) throw new Error('It has its new front already');
const mix = (a, b, k) => a + (b - a) * k, engines = R.at.flatMap(([x, y, back]) => [[x, y, back], [-x, y, back]]);

function renew(body, level) {
  const { P, N, U } = body, L = LEVELS[level];
  for (const [x, y, back] of engines) {
    const far = (p) => Math.hypot(p[0] - x, p[1] - y), I = [], loose = new Map(), key = (i) => P[i].map((v) => Math.round(v * 500)).join();
    const old = (i) => U[i][0] * w < R.own.u && U[i][1] * h > R.own.v && P[i][2] < R.own.back + back && far(P[i]) < R.own.r;
    let gone = 0; for (let k = 0; k < body.I.length; k += 3) { const t = [body.I[k], body.I[k + 1], body.I[k + 2]]; if (t.every(old)) gone++; else I.push(...t); }
    if (!gone) throw new Error(`Level ${level}: nothing of the old front was found`);
    // What is left of the cowl ends in a line around the engine, and the new edge begins there.
    for (let k = 0; k < I.length; k += 3) { const t = [I[k], I[k + 1], I[k + 2]]; for (let e = 0; e < 3; e++) { const a = t[e], b = t[(e + 1) % 3]; if (Math.max(P[a][2], P[b][2]) > back + R.throat[1] + 0.12 || Math.max(far(P[a]), far(P[b])) > R.own.r) continue; const there = `${key(b)} ${key(a)}`; if (loose.has(there)) loose.delete(there); else loose.set(`${key(a)} ${key(b)}`, [a, b]); } }
    const angle = (p) => (Math.atan2(p[1] - y, p[0] - x) + TAU) % TAU, seen = new Set(), line = [...loose.values()].flat().filter((i) => !seen.has(key(i)) && seen.add(key(i))).map((i) => ({ i, a: angle(P[i]) })).sort((p, q) => p.a - q.a); if (line.length < 5) throw new Error(`Level ${level}: the cowl has no front end`);
    /** Where the cowl ends in this direction. */
    const ends = (a) => { let k = line.findIndex((q) => q.a > a); if (k < 0) k = 0; const q = line[k], p = line.at(k - 1), wide = (q.a - p.a + TAU) % TAU || TAU, f = ((a - p.a + TAU) % TAU) / wide; return [mix(far(P[p.i]), far(P[q.i]), f), mix(P[p.i][2], P[q.i][2], f)]; };
    const corner = (r, a, z, n, spot, about = [x, y]) => { P.push([about[0] + Math.cos(a) * r, about[1] + Math.sin(a) * r, z]); N.push(n); U.push([spot[0] / w, spot[1] / h]); return P.length - 1; };
    /** A triangle that can be seen from the side that its corners point to. */
    const face = (a, b, c) => { const m = normalOf(P[a], P[b], P[c]); if (Math.hypot(...m) < 1e-8) return; const s = [a, b, c].reduce((v, i) => v + N[i][0] * m[0] + N[i][1] * m[1] + N[i][2] * m[2], 0); I.push(...(s >= 0 ? [a, b, c] : [a, c, b])); };
    /** Two circles, each a list of corners with the direction that they lie in. They needn't have the same number of them. */
    const join = (p, q) => { const all = (c) => [...c, { i: c[0].i, a: c[0].a + TAU }], A = all(p), B = all(q); let i = 0, k = 0; while (i < A.length - 1 || k < B.length - 1) { if (k === B.length - 1 || (i < A.length - 1 && A[i + 1].a <= B[k + 1].a)) { face(A[i].i, A[i + 1].i, B[k].i); i++; } else { face(A[i].i, B[k + 1].i, B[k].i); k++; } } };
    /** Circles from front to back along a line of places [r, z], each the same in every direction or not. */
    const skin = (rows, n, spot, first = null, inwards = 1) => {
      const at = (k, a) => (typeof rows[k] === 'function' ? rows[k](a) : rows[k]), circles = rows.map((_, k) => Array.from({ length: n }, (_, e) => {
        const a = (e + 0.5) / n * TAU, [r, z] = at(k, a), [r0, z0] = at(Math.max(0, k - 1), a), [r1, z1] = at(Math.min(rows.length - 1, k + 1), a), l = Math.hypot(r1 - r0, z1 - z0) || 1, out = -(z1 - z0) / l * inwards, along = (r1 - r0) / l * inwards;
        return { i: corner(r, a, z + back, [Math.cos(a) * out, Math.sin(a) * out, along], spot), a };
      })); if (first) join(first, circles[0]); for (let k = 1; k < circles.length; k++) join(circles[k - 1], circles[k]); return circles;
    };
    const [re, ze] = R.edge, [rt, zt] = R.throat, bent = (k) => Math.sin(k * Math.PI / 2), flat = (k) => Math.cos(k * Math.PI / 2);
    const outside = Array.from({ length: L.out }, (_, k) => (a) => { const [r, z] = ends(a), u = (k + 1) / L.out; return [mix(re, r, flat(u)), mix(z - back, ze, bent(u))]; }), inside = Array.from({ length: L.in }, (_, k) => { const u = (k + 1) / L.in; return [mix(re, rt, bent(u)), mix(zt, ze, flat(u))]; });
    // The first circle lies on the end of the cowl, corner on corner, and is bright like the rest of the edge.
    const start = line.map(({ i, a }) => ({ i: corner(far(P[i]), a, P[i][2], [...N[i]], R.spots.edge), a }));
    // Outside and in are one skin, so that the light goes round the edge. The rows run from the outside in, and the skin looks away from its middle.
    skin([...outside, ...inside], L.round, R.spots.edge, start, 1); if (L.duct.length) skin([R.throat, ...L.duct.map((k) => R.duct[k])], L.round, R.spots.duct, null, 1);
    // From far away the dark begins right behind the edge.
    const [rd, zd] = L.duct.length ? [R.duct.at(-1)[0] + 0.01, R.disc] : R.throat, dark = Array.from({ length: L.round }, (_, e) => { const a = (e + 0.5) / L.round * TAU; return { i: corner(rd, a, zd + back, [0, 0, -1], R.spots.dark), a }; }), mid = corner(0, 0, zd + back, [0, 0, -1], R.spots.dark); dark.forEach((p, e) => face(mid, p.i, dark[(e + 1) % dark.length].i));
    // The cone, and the ring that the vanes stand on.
    const { cone: C, vanes: V } = R, [around, rows] = L.cone; skin([...Array.from({ length: rows + 1 }, (_, k) => { const u = (k / rows) ** 1.6; return [Math.max(0.002, C.r * u ** C.bend), mix(C.tip, C.base, u)]; }), ...(level < 2 ? [[C.r, C.end]] : [])], around, R.spots.cone, null, -1);
    // Each vane is a wedge: a narrow front, and two sides that bend a little to one side towards the back.
    const rv = R.duct.at(-1)[0] + 0.004; if (L.vane) for (let n = 0; n < V.n; n++) {
      const a = (n + 0.5) / V.n * TAU, c = Math.cos(a), s = Math.sin(a), deep = V.to - V.from, at = (r, t, z, m) => { P.push([x + c * r - s * t, y + s * r + c * t, z + back]); N.push(unit([-s * m[0], c * m[0], m[1]])); U.push(R.spots.vane.map((v, i) => v / (i ? h : w))); return P.length - 1; }, half = (r) => V.thick * mix(0.8, 1.15, r / rv) / 2;
      const strip = (list) => { const all = Array.from({ length: L.vane + 1 }, (_, k) => { const r = mix(C.r - 0.01, rv, k / L.vane); return list.map(([t, z, m]) => at(r, t(r), z, m)); }); for (let k = 0; k < L.vane; k++) for (let e = 0; e + 1 < list.length; e++) { face(all[k][e], all[k][e + 1], all[k + 1][e]); face(all[k][e + 1], all[k + 1][e + 1], all[k + 1][e]); } };
      const bend = (u) => Math.tan(V.turn) * deep * u * u, points = level ? [0, 1] : [0, 0.5, 1];
      strip([[(r) => -half(r), V.from, [-0.5, -1]], [(r) => half(r), V.from, [0.5, -1]]]);
      for (const m of [-1, 1]) strip(points.map((u) => [(r) => bend(u) + m * half(r) * (1 - u), V.from + deep * u, [m, -m * Math.tan(V.turn) * 2 * u]]));
    }
    body.I = I;
  }
}

/** Leaves only the rooms that lie in the body of the aircraft. */
function tidy(rooms, name) {
  const all = rooms.I, left = []; for (let k = 0; k < all.length; k += 3) { const t = [all[k], all[k + 1], all[k + 2]]; if (t.some((i) => Math.abs(rooms.P[i][0]) < R.inside)) left.push(...t); }
  if (left.length === all.length) throw new Error(`${name}: nothing lies outside`); rooms.I = left;
}

for (const node of j.nodes) {
  const ix = j.accessors[j.meshes[node.mesh].primitives[0].indices], level = Number(node.name.at(-1)); lists.set(ix, triangles(views, ix)); const kind = node.name.slice(0, -1); if (kind !== 'body' && kind !== 'box') { count[level] += lists.get(ix).length / 3; continue; }
  const body = corners(views, j, node, lists.get(ix)); if (kind === 'box') tidy(body, node.name); else renew(body, level); const n = store(shape, node, body, lists); count[level] += n;
}
const kb = write(shape, lists, type, shape.notice.match(/^[^,]*/)[0], R.says); meta[type] = { ...meta[type], tri: count, kb }; writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
console.log(type, count.join(' '), `${kb} KB`);
