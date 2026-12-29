// a320.mjs <shape>: the same A320 with the engines of the other maker, or with the other wing tips. Airlines choose both when they order.
// It wears the pictures of the shape that it was made of (`sheet` in meta.json), so it costs no memory for paint: every corner of a new part shows what the old part showed at the same place.
// The engines come from the same free model as ours, github.com/legoboyvdlp/A320-family, commit 4fc54363: IAEV2500.ac and PW1100G.ac. a320.json has them in three levels, as whole millimetres on the right side of our a320.
import { readFileSync, writeFileSync } from 'node:fs';
import { corner, corners, folder, json, line, named, normalOf, open, pieces, store, triangles, trim, write } from './shape.mjs';

const V2500 = { engine: 'v2500', maker: 'V2500 engines of International Aero Engines', fan: { r: 0.795, hub: 0.24, tip: -7.03, face: -6.8, cut: [-7.07, -6.64], blades: 22, rpm: 5465, look: 'titanium' }, reverse: { kind: 'sleeve', from: -5.4, by: 0.5 } };
const PW = { engine: 'pw', maker: 'PW1100G engines of Pratt & Whitney', fan: { r: 1.015, hub: 0.3, tip: -6.72, face: -6.46, cut: [-6.76, -6.3], blades: 20, rpm: 3281, look: 'black' }, reverse: { kind: 'sleeve', from: -5.18, by: 0.55 } };
/** `back` and `up`: how much further back and higher its engines and wings are than those of the a320. `tips`: the shape whose wing tips it gets. */
const TYPES = {
  a319v: { of: 'a319', name: 'Airbus A319 with V2500 engines', back: 0.27, ...V2500 },
  a320v: { of: 'a320', name: 'Airbus A320 with V2500 engines', ...V2500 },
  a320s: { of: 'a320', name: 'Airbus A320 with tall wing tips', tips: 'a20n' },
  a320w: { of: 'a320', name: 'Airbus A320 with V2500 engines and tall wing tips', tips: 'a20n', ...V2500 },
  a321v: { of: 'a321', name: 'Airbus A321 with V2500 engines', back: 0.8, up: -0.015, ...V2500 },
  a321f: { of: 'a321', name: 'Airbus A321 with small wing tips', back: 0.8, up: -0.015, tips: 'a320' },
  a321w: { of: 'a321', name: 'Airbus A321 with V2500 engines and small wing tips', back: 0.8, up: -0.015, tips: 'a320', ...V2500 },
  a20p: { of: 'a20n', name: 'Airbus A320neo with PW1100G engines', ...PW },
  a21p: { of: 'a21n', name: 'Airbus A321neo with PW1100G engines', back: 0.8, up: -0.015, ...PW },
};
/** Where the parts of the old engines lie in each picture, in its dots, on the left and on the right side of the aircraft. `dark` is a dot that is black in every paint, `lamp` one of the glass at the end of the wing, `tip` one that has the colour of the wing tips on each side. */
const PLACES = {
  a320: { dark: [1269, 811], lamp: [503, 970], tip: { L: [235, 920], R: [275, 920] }, cowl: { L: [[531, 598, 766, 906]], R: [[271, 338, 766, 906]] }, lip: { L: [[607, 616, 766, 885]], R: [[623, 632, 766, 885]] }, duct: { L: [[719, 737, 766, 875]], R: [[743, 761, 766, 875]] }, nozzle: { L: [[1987, 2011, 766, 822]], R: [[1987, 2011, 828, 884]] },
    pylon: { L: [[1367, 1492, 913, 938], [1815, 1940, 913, 938], [2007, 2036, 964, 972]], R: [[1499, 1624, 913, 938], [603, 728, 943, 967], [1095, 1124, 964, 972]] } },
  a321: { dark: [298, 848], lamp: [131, 978], tip: { L: [61, 847], R: [153, 847] }, cowl: { L: [[1943, 2027, 3, 178]], R: [[1943, 2027, 184, 359]] }, lip: { L: [[1975, 1986, 365, 514]], R: [[1995, 2006, 365, 514]] }, duct: { L: [[1975, 1998, 520, 656]], R: [[2007, 2030, 661, 797]] }, nozzle: { L: [[491, 522, 817, 887]], R: [[559, 590, 817, 887]] },
    pylon: { L: [[3, 160, 927, 959], [707, 863, 936, 966], [1415, 1451, 963, 971]], R: [[543, 700, 936, 967], [871, 1027, 936, 966], [3, 39, 965, 973]] } },
  a20n: { dark: [672, 788], cowl: { L: [[15, 94, 766, 926]], R: [[115, 196, 766, 926]] }, lip: { L: [[3, 15, 766, 926]], R: [[103, 115, 766, 926]] }, duct: { L: [[687, 701, 766, 894]], R: [[707, 721, 766, 894]] }, core: { L: [[739, 763, 766, 855]], R: [[775, 799, 766, 855]] }, cone: { L: [[631, 644, 905, 939]], R: [[787, 800, 905, 941]] },
    pylon: { L: [[1239, 1357, 917, 943], [1115, 1233, 917, 943], [87, 117, 957, 964]], R: [[1487, 1604, 917, 943], [1363, 1481, 917, 943], [123, 154, 957, 964]] } },
  a21n: { dark: [1979, 634], cowl: { L: [[290, 389, 3, 203]], R: [[410, 511, 3, 203]] }, lip: { L: [[275, 290, 3, 203]], R: [[395, 410, 3, 203]] }, duct: { L: [[1999, 2035, 3, 164]], R: [[1999, 2035, 170, 331]] }, core: { L: [[1975, 2005, 457, 569]], R: [[1975, 2005, 584, 686]] }, cone: { L: [[2003, 2020, 873, 916]], R: [[2027, 2044, 873, 916]] },
    pylon: { L: [[343, 491, 924, 956], [379, 527, 885, 918], [1439, 1476, 953, 961]], R: [[3, 150, 927, 959], [187, 336, 901, 934], [1271, 1309, 955, 963]] } },
};
/** Where on the old part a place of the new one looks, when that part is longer or further ahead: the back of a V2500's cowl shows what the shorter one had there. The front keeps its size, because some airlines write on it. */
const LOOKS = { 'v2500 cowl': (z) => (z < -5.2 ? z : -5.2 + (z + 5.2) * 1.15 / 1.92), 'pw cone': (z) => z + 0.35 };
/** The middle of the right engine in the a320, and how much an angle around it counts, in metres. */
const AXIS = [5.63, 1.735], AROUND = 1.1;

const type = process.argv[2], R = TYPES[type]; if (!R) throw new Error(`Which one? ${Object.keys(TYPES).join(', ')}`);
const shape = open(R.of), { j, views } = shape, meta = json('meta.json'), old = meta[R.of], sheet = old.sheet ?? R.of, { back = 0, up = 0 } = R, lists = new Map(), count = [0, 0, 0];
const each = (I) => Array.from({ length: I.length / 3 }, (_, k) => [I[k * 3], I[k * 3 + 1], I[k * 3 + 2]]);
/** A place as if it were on the right side of an a320. */
const home = ([x, y, z]) => [Math.abs(x), y - up, z - back];

/** The point of a triangle that is closest to `p`, as its share of each corner, and how far away it is. */
function closest(p, [a, b, c]) {
  const sub = (u, v) => u.map((q, i) => q - v[i]), dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2], clamp = (v) => Math.max(0, Math.min(1, v)), ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d00 = dot(ab, ab), d01 = dot(ab, ac), d11 = dot(ac, ac), d20 = dot(ap, ab), d21 = dot(ap, ac), det = d00 * d11 - d01 * d01;
  let best = null, far = Infinity; const see = (w) => { const q = a.map((v, i) => v * w[0] + b[i] * w[1] + c[i] * w[2]), d = Math.hypot(...sub(p, q)); if (d < far) { far = d; best = w; } };
  if (det > 1e-12) { const v = (d11 * d20 - d01 * d21) / det, w = (d00 * d21 - d01 * d20) / det; if (v >= 0 && w >= 0 && v + w <= 1) see([1 - v - w, v, w]); }
  if (!best) { const on = (u, v, k) => { const e = sub(v, u), f = clamp(dot(sub(p, u), e) / (dot(e, e) || 1)); see(k(1 - f, f)); }; on(a, b, (s, f) => [s, f, 0]); on(b, c, (s, f) => [0, s, f]); on(c, a, (s, f) => [f, 0, s]); }
  return [far, best];
}
const round = new Set(['cowl', 'lip', 'duct', 'nozzle', 'core', 'cone']);
/** A place around the engine: how far back, how far around, and a little how far out. The angle is the one next to `like`. */
const around = ([x, y, z], like = 0) => { const a = Math.atan2(y - AXIS[1], x - AXIS[0]); return [z, (a - Math.round((a - like) / (2 * Math.PI)) * 2 * Math.PI) * AROUND, Math.hypot(x - AXIS[0], y - AXIS[1]) * 0.6]; };
/** The pieces of the picture that show a part of the old engine, each with its triangles: where they are on the engine, and in the picture. */
function charts(body, kind, side) {
  const { P, U, I } = body, dot = (i) => [U[i][0] * old.w, U[i][1] * old.h], own = each(I).filter((t) => PLACES[sheet][kind][side].some(([a, b, c, d]) => t.every((i) => { const [u, v] = dot(i); return u > a - 1 && u < b + 1 && v > c - 1 && v < d + 1; })));
  const flat = own.flat().map((i) => [...dot(i).map((v) => v / 100), 0]), parts = pieces(flat, flat.map((_, i) => i)).map((l) => [...new Set(l.map((i) => Math.floor(i / 3)))].map((i) => own[i]));
  return parts.map((of) => {
    if (!round.has(kind)) return of.map((t) => ({ at: t.map((i) => home(P[i])), u: t.map((i) => U[i]) }));
    // Around the engine the angles go on from one triangle to the next, so that a piece never jumps from its one end to the other.
    const by = new Map(), angle = new Map(), key = (i) => U[i].map((v) => Math.round(v * 65535)).join(); of.forEach((t, n) => t.forEach((i) => { const k = key(i); if (!by.has(k)) by.set(k, []); by.get(k).push(n); }));
    const out = [], todo = [[0, 0]], done = new Set(); while (todo.length || out.length < of.length) { if (!todo.length) todo.push([of.findIndex((_, n) => !done.has(n)), out.at(-1)?.at[0][1] / AROUND || 0]); const [n, near] = todo.pop(); if (done.has(n)) continue; done.add(n); const t = of[n]; let like = near; const at = t.map((i) => { const k = key(i), q = around(home(P[i]), angle.get(k) ?? like); like = q[1] / AROUND; if (!angle.has(k)) angle.set(k, like); return q; }); out.push({ at, u: t.map((i) => U[i]) }); for (const i of t) for (const m of by.get(key(i))) if (!done.has(m)) todo.push([m, angle.get(key(i))]); }
    return out;
  });
}
/** What a triangle of a new part shows: all of its corners in one piece of the picture. */
function shows(kind, t, all) {
  const look = LOOKS[`${R.engine} ${kind}`], q = t.map((p) => (look ? [p[0], p[1], look(p[2])] : p)); let best = null, far = Infinity;
  for (const of of all) for (const turn of round.has(kind) ? [-2, -1, 0, 1, 2] : [0]) {
    let at = q; if (round.has(kind)) { const first = around(q[0]); at = [first, ...q.slice(1).map((p) => around(p, first[1] / AROUND))].map(([z, a, r]) => [z, a + turn * 2 * Math.PI * AROUND, r]); }
    const mid = [0, 1, 2].map((c) => (at[0][c] + at[1][c] + at[2][c]) / 3), d = Math.min(...of.map((o) => closest(mid, o.at)[0])); if (d < far) { far = d; best = [of, at]; }
  }
  const [of, at] = best; return at.map((p) => { let near = Infinity, u = null; for (const o of of) { const [d, w] = closest(p, o.at); if (d < near) { near = d; u = [0, 1].map((c) => o.u[0][c] * w[0] + o.u[1][c] * w[1] + o.u[2][c] * w[2]); } } return u; });
}

const bodies = j.nodes.map((node) => { const ix = j.accessors[j.meshes[node.mesh].primitives[0].indices], level = Number(node.name.at(-1)); lists.set(ix, triangles(views, ix)); return { node, ix, level, body: node.name.startsWith('body') ? corners(views, j, node, lists.get(ix)) : null }; });
const fine = bodies.find((b) => b.body && b.level === 0).body, engines = R.engine && JSON.parse(readFileSync(new URL('a320.json', import.meta.url)))[R.engine];
const seen = R.engine && Object.fromEntries(['L', 'R'].map((side) => [side, Object.fromEntries(Object.keys(PLACES[sheet]).filter((k) => !['dark', 'lamp', 'tip'].includes(k)).map((k) => [k, charts(fine, k, side)]))]));

/** Takes the old engines off, with what holds them, and puts the new ones on. */
function swap(body, level) {
  const { P, N, U } = body, gone = new Set();
  for (const all of pieces(P, body.I)) { const q = all.map((i) => home(P[i])), z = q.map((p) => p[2]); if (Math.max(...q.map((p) => Math.hypot(p[0] - AXIS[0], p[1] - AXIS[1]))) < 1.62 && (Math.max(...z) < -1.1 || Math.min(...z) < -6.4)) for (const i of all) gone.add(i); }
  const I = each(body.I).filter((t) => !gone.has(t[0])).flat(), { p, n, of } = engines[level], at = new Map(), dark = PLACES[sheet].dark;
  for (const [side, s] of [['L', -1], ['R', 1]]) for (const [kind, list] of Object.entries(of)) for (const t of each(list)) {
    const q = t.map((i) => [0, 1, 2].map((c) => p[i * 3 + c] / 1000)), plain = kind === 'dark' || kind === 'band', u = plain ? q.map(() => [dark[0] / old.w, dark[1] / old.h]) : shows(kind, q, seen[side][kind]);
    const now = t.map((i, e) => { const key = [side, i, ...u[e].map((v) => Math.round(v * 65535))].join(); if (!at.has(key)) { at.set(key, P.length); P.push([q[e][0] * s, q[e][1] + up, q[e][2] + back]); N.push([n[i * 3] / 127 * s, n[i * 3 + 1] / 127, n[i * 3 + 2] / 127]); U.push(u[e]); } return at.get(key); });
    I.push(...(s > 0 ? now : [now[0], now[2], now[1]]));
  }
  body.I = I;
}

/** The wings of all of them are the same up to here, how far out in metres. The tips begin there, and from `PAINTED` on they stand up and have the airline's colour. */
const END = 16.293, PAINTED = { a320: 16.87, a20n: 16.93 };
/** The triangles beyond a place on the wing. Those that cross it are cut there. */
function beyond(body, T, cut) {
  const next = [], far = (i) => Math.abs(body.P[i][0]) - cut;
  for (const t of T) { const over = t.map(far), out = over.filter((v) => v > 0).length; if (out === 3) { next.push(t); continue; } if (!out) continue; const kept = []; for (let e = 0; e < 3; e++) { const f = (e + 1) % 3; if (over[e] > 0) kept.push(t[e]); if ((over[e] > 0) !== (over[f] > 0)) kept.push(corner(body, t[e], t[f], over[e] / (over[e] - over[f]))); } for (let e = 2; e < kept.length; e++) next.push([kept[0], kept[e - 1], kept[e]]); }
  return next;
}
const other = R.tips && open(R.tips), others = R.tips && other.j.nodes.filter((n) => n.name.startsWith('body')).map((n) => corners(other.views, other.j, n, triangles(other.views, other.j.accessors[other.j.meshes[n.mesh].primitives[0].indices])));
/** Takes the tips off the wings and puts those of the other shape on. Near the wing they go on with its colours, further out they have the colour that the airline's old tips had. */
function retip(body, level) {
  const { P, N, U } = body, from = others[level], { dark, lamp, tip } = PLACES[sheet], dot = ([u, v]) => [u / old.w, v / old.h], most = (t, of) => Math.max(...t.map((i) => Math.abs(of[i][0]))), least = (t, of) => Math.min(...t.map((i) => Math.abs(of[i][0])));
  body.I = each(body.I).filter((t) => least(t, P) < END - 0.02).flat(); trim(body, END);
  const wing = each(body.I).filter((t) => most(t, P) > 15.4).map((t) => ({ at: t.map((i) => P[i]), up: normalOf(...t.map((i) => P[i]))[1] > 0, u: t.map((i) => U[i]) }));
  const end = beyond(from, each(from.I), END), ps = end.flat().map((i) => from.P[i]), groups = pieces(ps, ps.map((_, i) => i)).map((l) => [...new Set(l.map((i) => Math.floor(i / 3)))].map((i) => end[i]));
  const place = ([x, y, z]) => [x, y + up, z + back], add = (t, u) => body.I.push(...t.map((i) => { P.push(place(from.P[i])); N.push(from.N[i]); U.push(u); return P.length - 1; }));
  for (const T of groups) {
    const q = T.flat().map((i) => from.P[i]), size = [0, 1, 2].map((c) => Math.max(...q.map((p) => p[c])) - Math.min(...q.map((p) => p[c])));
    if (size[0] < 0.5) { for (const t of T) add(t, dot(size[2] > 0.12 && size[0] < 0.1 && size[1] < 0.05 ? dark : lamp)); continue; }
    for (const t of beyond(from, T, PAINTED[R.tips])) add(t, dot(tip[from.P[t[0]][0] < 0 ? 'L' : 'R']));
    const inner = { ...from, I: T.flat() }; trim(inner, PAINTED[R.tips]);
    // A triangle near the wing has one colour: that of the closest place on the wing that looks the same way, but not of its edges.
    for (const t of each(inner.I)) { const p = t.map((i) => place(from.P[i])), n = normalOf(...p); if (Math.hypot(...n) < 1e-8) continue; const mid = [0, 1, 2].map((c) => (p[0][c] + p[1][c] + p[2][c]) / 3), at = [Math.sign(mid[0]) * 16.1, mid[1], Math.max(1.6, Math.min(2.8, mid[2] - back)) + back]; let far = Infinity, u = null; for (const w of wing) { if (w.up !== n[1] > 0 || Math.sign(w.at[0][0]) !== Math.sign(mid[0])) continue; const [d, s] = closest(at, w.at); if (d < far) { far = d; u = [0, 1].map((c) => w.u[0][c] * s[0] + w.u[1][c] * s[1] + w.u[2][c] * s[2]); } } add(t, u); }
  }
}

for (const { node, ix, level, body } of bodies) {
  if (!body) { count[level] += ix.count / 3; continue; }
  if (R.engine) swap(body, level);
  if (R.tips) retip(body, level);
  count[level] += store(shape, node, body, lists);
}
const kb = write(shape, lists, type, R.name, `Made for the game out of our ${R.name.split(' with')[0]} on 29 December 2026: with ${[R.engine && `the ${R.maker}`, R.tips && 'the other wing tips'].filter(Boolean).join(' and ')} from the same free model.`);

// What the other files say about it.
const near = (v) => Math.round(v * 1e3) / 1e3, put = (name, own) => { const f = new URL(name, folder); writeFileSync(f, line(readFileSync(f, 'utf8'), type, R.of, own)); };
meta[type] = { ...old, ...(R.tips && { span: meta[R.tips].span }), tri: count, kb, sheet }; writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
// The lamps at the ends of the wings go with the tips.
const lights = json('lights.json'), tipLamp = (l) => Math.abs(l.p[0]) > 16; lights.types[type] = R.tips ? { ...lights.types[R.of], lamps: [...lights.types[R.of].lamps.filter((l) => !tipLamp(l)), ...lights.types[R.tips].lamps.filter(tipLamp).map((l) => ({ ...l, p: [l.p[0], near(l.p[1] + up), near(l.p[2] + back)] }))] } : lights.types[R.of]; writeFileSync(new URL('lights.json', folder), JSON.stringify(lights));
const was = json('engines.json')[R.of], further = (q) => near(q + back);
put('engines.json', R.engine ? { fan: { at: was.fan.at, ...R.fan, tip: further(R.fan.tip), face: further(R.fan.face), cut: R.fan.cut.map(further) }, reverse: { ...R.reverse, from: further(R.reverse.from) } } : was);
const wings = json('wings.json')[R.of]; put('wings.json', wings.like ? wings : { like: R.of });
named(type, R.of);
const glow = json('windows.json'); if (glow[R.of]) { glow[type] = glow[R.of]; writeFileSync(new URL('windows.json', folder), JSON.stringify(glow)); }
console.log(type, 'has', count.join('/'), 'triangles and', kb, 'KB');
