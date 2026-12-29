// neo.mjs <type>: makes an A330neo out of the A330 that we have: the larger engines, the long curved wing tips and the black frame around the cockpit windows. The rest is the same aircraft.
// It wears the pictures of the old one (`sheet` in meta.json), so it costs no memory for paint. Every corner that moves keeps its place in the picture, and the new tip shows what the old one showed.
// All measures are Airbus's: "A330 Aircraft Characteristics", 2-2-0 (size), 2-3-0 (heights) and 2-12-0 (the engine).
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { bounds, folder, json, line, open, pack, packed } from './shape.mjs';

const TYPES = {
  a339: {
    of: 'a333', name: 'Airbus A330-900', notice: 'Made for the game out of our A330-300 on 29 December 2026: the engines and wing tips of the A330neo.',
    axis: { from: [9.402, 2.215], to: [9.37, 2.6] }, // of the engine: how far out, how high
    // The outside of the engine from its lip to the end of the fan cowl: where it was and how wide (radius), where it is now and how wide.
    cowl: [[-9.4, 1.36, -10.5, 1.45], [-9.2, 1.57, -10.275, 1.63], [-9, 1.62, -10.05, 1.72], [-8.4, 1.72, -9.375, 1.84], [-7.4, 1.72, -8.25, 1.87], [-6.2, 1.61, -6.9, 1.815], [-5.4, 1.55, -6, 1.665], [-4.45, 1.42, -4.93, 1.455]],
    // Behind that: the core, its nozzle and the plug.
    core: [[-4.45, 1.07, -4.93, 0.95], [-3.6, 0.82, -4.4, 0.83], [-3.2, 0.74, -4.2, 0.755], [-1.75, 0.12, -2.4, 0.12]],
    inside: [[-8.2, 1.15], [-5.4, 0.89]], // how much wider the inlet with the fan has become, and how much slimmer the core that hides in the cowl
    pylon: { wide: 0.7, front: -6.2, wing: -4.9, top: 4.25, bottom: 3.1, up: 0.3, flat: 0.5 }, // in front of the wing it goes with the cowl, below the wing its lower edge rises with the engine. `flat`: how much of its height above the cowl it loses, because the engine now hangs closer to the wing
    // The new tip from the place where the old wing is cut: how far out, front edge, rear edge, height.
    cut: 28.16, tip: [[28.14, 5.96, 8.6, 6.03], [28.6, 6.21, 8.78, 6.08], [29.05, 6.47, 9, 6.105], [29.5, 6.82, 9.23, 6.15], [29.9, 7.2, 9.5, 6.19], [30.3, 7.72, 9.77, 6.245], [30.67, 8.28, 10.03, 6.33], [31.05, 8.82, 10.32, 6.475], [31.35, 9.29, 10.57, 6.665], [31.65, 9.85, 10.85, 6.92], [31.9, 10.41, 11.12, 7.2], [32, 10.95, 11.27, 7.33]],
    painted: 2, // the station from which the tip wears what airlines paint on their wing tips
    lamps: { nav: [29.35, 6.18, 6.66], strobe: [29.75, 6.22, 7.02] },
    frame: { glass: [[1109, 1129], [1169, 1190], [1293, 1321]], black: [358, 932], at: [0, 0] }, // where the glass of the cockpit lies in the picture, from which column to which and between the rows 900 and 930, a dot that is black in every paint, and how far this nose is from that of the A330-300
    fan: { r: 1.41, hub: 0.36, blades: 20, rpm: 2700, look: 'titanium' }, reverse: { from: -6.9, by: 0.6 },
  },
  // Our A330-200 has another engine, whose cowl reaches to its end. So this one gets that of the A330-900, and only the places in the picture are its own.
  a338: {
    of: 'a332', name: 'Airbus A330-800', notice: 'Made for the game out of our A330-200 on 29 December 2026: the engines and wing tips of the A330neo, the engines from our A330-300.',
    like: 'a339', shift: [-0.09, -0.39], // how far its wing lies lower and further forward than that of the A330-900
    axis: { from: [9.31, 2.31], to: [9.37, 2.55] }, cowl: [[-9.31, 1.1, -10.89, 1.45], [-8.2, 1.41, -9.4, 1.85], [-6.6, 1.45, -7.3, 1.815], [-5.3, 1.36, -5.55, 1.5], [-5.1, 1.33, -5.32, 1.455]],
    pylon: { wide: 0.7, front: -6.6, wing: -5.3, top: 4.15, bottom: 3.2, up: 0.15, flat: 0.5 }, cut: 28.16, painted: 2,
    frame: { glass: [[1445, 1460], [1465, 1486], [1633, 1650]], black: [1946, 916], at: [2.34, -0.04] },
    // Where the parts of that engine lie in the picture of the A330-300, and what they show of ours: the cowl by its place on the engine (from where to where it goes along each), the others another spot. All in dots.
    skin: { v: [596, 888], u: [0, 801], from: [-9.13, -4.39], to: [-9.15, -3.9] },
    spots: [[[803, 852, 590, 862], [1466, 1480, 418, 440]], [[0, 24, 300, 362], [1702, 1752, 500, 616]], [[384, 400, 886, 916], [1494, 1503, 887, 910]], [[348, 380, 886, 920], [1447, 1487, 844, 888]], [[1360, 1370, 920, 935], [1498, 1499, 895, 900]], [[815, 1000, 596, 940], [1998, 2002, 754, 758]], [[1070, 1135, 840, 910], [1872, 1884, 830, 838]]],
  },
};
/** The black frame around the cockpit windows, seen from the side: along the aircraft and up. It has no corner that points inwards, and it goes through the nose from one side to the other. */
const FRAME = [[-31, 5.33], [-28.6, 5.33], [-28.42, 5.36], [-28.28, 5.46], [-28.22, 5.62], [-28.22, 5.95], [-28.29, 6.07], [-28.45, 6.14], [-28.9, 6.16], [-31, 6]];
/** The wing where it is cut, in parts of its depth: how far behind the front edge, how far above the line from edge to edge. */
const TOP = [[0, 0], [0.015, 0.021], [0.04, 0.036], [0.1, 0.057], [0.2, 0.074], [0.32, 0.083], [0.5, 0.082], [0.7, 0.06], [0.86, 0.032], [1, 0.001]], UNDER = [[0.015, -0.009], [0.05, -0.011], [0.18, -0.013], [0.4, -0.012], [0.7, -0.007]];
const FINE = [[TOP, UNDER, 1], [[0, 2, 4, 6, 8, 9].map((i) => TOP[i]), [UNDER[2], UNDER[4]], 2], [[0, 5, 9].map((i) => TOP[i]), [], 4]];

const type = process.argv[2], R = { ...TYPES[type] }; if (!R.of) throw new Error(`Which one? ${Object.keys(TYPES).join(', ')}`);
const like = TYPES[R.like]; if (like) { const [up, on] = R.shift; Object.assign(R, { tip: like.tip.map(([x, a, b, y]) => [x, a + on, b + on, y + up]), lamps: Object.fromEntries(Object.entries(like.lamps).map(([k, [x, y, z]]) => [k, [x, y + up, z + on]])) }); }
const shape = open(R.of), { j, views } = shape, meta = json('meta.json'), old = meta[R.of], round = (v) => Math.round(v * 1e3) / 1e3, clamp = (v) => Math.max(0, Math.min(1, v));
/** Reads a list of [place, value ...] between its lines. */
const read = (L, v, c, from = 0) => { let i = L.findIndex((q) => v < q[from]); if (i < 0) i = L.length - 1; i = Math.max(1, i); const [a, b] = [L[i - 1], L[i]], f = clamp((v - a[from]) / (b[from] - a[from])); return a[c] + (b[c] - a[c]) * f; };
const [[ax, ay], [bx, by]] = [R.axis.from, R.axis.to], end = R.cowl.at(-1)[0];
/** Where a corner of the engine goes: `r` is how far it is from the axis. Gives its new place along the aircraft and how much farther out it is. */
function engine(z, r, R) {
  if (z > R.cowl.at(-1)[0]) return [read(R.core, z, 2), read(R.core, z, 3) / read(R.core, z, 1)];
  const outer = read(R.cowl, z, 3) / read(R.cowl, z, 1), q = r / read(R.cowl, z, 1), late = clamp((z + 7) / 1.5), [a, b] = [0.8 + 0.02 * late, 0.95 - 0.08 * late], f = clamp((q - a) / (b - a));
  return [read(R.cowl, z, 2), read(R.inside, z, 1) * (1 - f) + outer * f];
}
/** The pylon. The wing itself lies above `top` and doesn't move. */
function pylon(x, y, z) {
  const p = R.pylon; if (Math.abs(x - ax) > p.wide || z > 1 || Math.hypot(x - ax, y - ay) > 2.5) return null;
  const f = clamp((p.wing - z) / (p.wing - p.front)), skin = ay + read(R.cowl, Math.min(z, end), 1), high = by - ay + read(R.cowl, Math.min(z, end), 3) - read(R.cowl, Math.min(z, end), 1) - p.flat * Math.max(0, y - skin), low = p.up * clamp((p.top - y) / (p.top - p.bottom)) * clamp((1 - z) / 1.5);
  return f === 0 && low === 0 ? null : [x + bx - ax, y + high * f + low * (1 - f), z + ((z < end ? read(R.cowl, z, 2) : z) - z) * f];
}
/** Which corners hang together, by where they are. */
function pieces(P, I) {
  const up = P.map((_, i) => i), at = new Map(), find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  P.forEach((p, i) => { const k = p.map((v) => Math.round(v * 300)).join(); if (at.has(k)) up[find(i)] = find(at.get(k)); else at.set(k, i); });
  for (let k = 0; k < I.length; k += 3) { up[find(I[k + 1])] = find(I[k]); up[find(I[k + 2])] = find(I[k]); }
  const all = new Map(); P.forEach((_, i) => { const g = find(i); if (!all.has(g)) all.set(g, []); all.get(g).push(i); }); return [...all.values()];
}
/** The best a + bx + cy + dz for a list of places, for u or v. */
function fit(rows) {
  const M = Array.from({ length: 4 }, () => new Array(5).fill(0)); for (const [p, v] of rows) { const q = [1, ...p]; for (let a = 0; a < 4; a++) { for (let b = 0; b < 4; b++) M[a][b] += q[a] * q[b]; M[a][4] += q[a] * v; } } for (let a = 0; a < 4; a++) M[a][a] += 1e-7;
  for (let a = 0; a < 4; a++) { let t = a; for (let r = a; r < 4; r++) if (Math.abs(M[r][a]) > Math.abs(M[t][a])) t = r; [M[a], M[t]] = [M[t], M[a]]; for (let r = 0; r < 4; r++) if (r !== a) { const f = M[r][a] / M[a][a]; for (let c = a; c < 5; c++) M[r][c] -= f * M[a][c]; } }
  const k = M.map((r, a) => r[4] / r[a]); return ([x, y, z]) => k[0] + k[1] * x + k[2] * y + k[3] * z;
}
const normalOf = (a, b, c) => { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]); return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; }, unit = (n) => { const l = Math.hypot(...n) || 1; return n.map((v) => v / l); };

/** The corners of a body, in metres: where they are, which way they look, where they lie in the picture, and the triangles. */
function corners(views, j, node, index) {
  const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], n = at('POSITION').count, pos = new Int16Array(views[at('POSITION').bufferView].buffer), wide = at('NORMAL').componentType === 5122, nor = new (wide ? Int16Array : Int8Array)(views[at('NORMAL').bufferView].buffer), step = pack(j.bufferViews[at('NORMAL').bufferView]).byteStride / (wide ? 2 : 1), uv = new Uint16Array(views[at('TEXCOORD_0').bufferView].buffer), all = (of) => Array.from({ length: n }, (_, i) => of(i));
  return { P: all((i) => [0, 1, 2].map((c) => pos[i * 4 + c] / 32767 * node.scale[c] + node.translation[c])), N: all((i) => [0, 1, 2].map((c) => nor[i * step + c] / (wide ? 32767 : 127))), U: all((i) => [uv[i * 2] / 65535, uv[i * 2 + 1] / 65535]), I: [...index], step, wide };
}
const triangles = (views, ix) => new (ix.componentType === 5125 ? Uint32Array : Uint16Array)(views[ix.bufferView].buffer, ix.byteOffset ?? 0, ix.count);
/** Is this piece an engine, without its pylon? */
const isEngine = (P, all, [ax, ay]) => { const side = Math.sign(P[all[0]][0]) || 1, z = all.map((i) => P[i][2]); return Math.max(...all.map((i) => Math.hypot(P[i][0] - side * ax, P[i][1] - ay))) < 1.85 && Math.max(...z) < -1.5 && Math.min(...z) > -9.8; };
const donor = like && open(like.of), size = like && meta[like.of];
let skins = null; // the finest shape says it for all
/** The engines of the other type, each corner at its new place, and what it shows of our picture. `mine` is the old engine: its cowl says where on it which dot lies. */
function given(level, mine) {
  const node = donor.j.nodes.find((q) => q.name === `body${level}`), D = corners(donor.views, donor.j, node, triangles(donor.views, donor.j.accessors[donor.j.meshes[node.mesh].primitives[0].indices])), keep = new Set(pieces(D.P, D.I).filter((all) => isEngine(D.P, all, like.axis.from)).flat()), out = [];
  const turn = ([x, y], [ax, ay]) => Math.atan2(y - ay, Math.abs(x) - ax) * 1.4, near = (a, to) => a - Math.round((a - to) / (2.8 * Math.PI)) * 2.8 * Math.PI, K = R.skin, along = (z) => K.to[0] + (z - K.from[0]) / (K.from[1] - K.from[0]) * (K.to[1] - K.to[0]);
  // The cowl lies in the picture in several pieces. All corners of a triangle have to show the same piece.
  skins ??= pieces(mine.flat().map((c) => [c.u[0] * old.w / 100, c.u[1] * old.h / 100, 0]), mine.flat().map((_, i) => i)).map((l) => [...new Set(l.map((i) => Math.floor(i / 3)))].map((i) => mine[i])).map((l) => ({ side: Math.sign(l[0][0].p[0]), of: l.map((t) => { const q = t.map(({ p, u }) => [p[2], turn(p, R.axis.from), ...u]); for (const c of [1, 2]) q[c][1] = near(q[c][1], q[0][1]); return { t: q, z: (q[0][0] + q[1][0] + q[2][0]) / 3, a: (q[0][1] + q[1][1] + q[2][1]) / 3 }; }) }));
  const closest = (of, z, a) => { let best = null, far = Infinity; for (const q of of) { const d = Math.hypot(q.z - z, near(q.a, a) - a); if (d < far) { far = d; best = q; } } return [far, best]; };
  for (let k = 0; k < D.I.length; k += 3) {
    const t = [D.I[k], D.I[k + 1], D.I[k + 2]]; if (!keep.has(t[0])) continue; const side = Math.sign(D.P[t[0]][0]), dots = t.map((i) => [D.U[i][0] * size.w, D.U[i][1] * size.h]), mid = [0, 1].map((c) => (dots[0][c] + dots[1][c] + dots[2][c]) / 3); let show;
    if (mid[1] > K.v[0] && mid[1] < K.v[1] && mid[0] < K.u[1]) {
      const place = t.map((i) => [along(D.P[i][2]), turn(D.P[i], like.axis.from)]); for (const c of [1, 2]) place[c][1] = near(place[c][1], place[0][1]); const z = (place[0][0] + place[1][0] + place[2][0]) / 3, a = (place[0][1] + place[1][1] + place[2][1]) / 3, { of } = skins.filter((q) => q.side === side).sort((p, q) => closest(p.of, z, a)[0] - closest(q.of, z, a)[0])[0];
      show = place.map(([z, a]) => { const [, q] = closest(of, z, a), s = near(q.a, a) - q.a, [p0, p1, p2] = q.t, det = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1]), e = ((z - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (a - s - p0[1])) / det, f = ((p1[0] - p0[0]) * (a - s - p0[1]) - (z - p0[0]) * (p1[1] - p0[1])) / det; return [2, 3].map((c) => p0[c] + e * (p1[c] - p0[c]) + f * (p2[c] - p0[c])); });
    } else {
      const spot = R.spots.find(([r]) => mid[0] >= r[0] && mid[0] <= r[1] && mid[1] >= r[2] && mid[1] <= r[3]); if (!spot) throw new Error(`No spot in the picture for ${mid}`); const [r, q] = spot;
      show = dots.map(([u, v]) => [(q[0] + clamp((u - r[0]) / (r[1] - r[0])) * (q[1] - q[0])) / old.w, (q[2] + clamp((v - r[2]) / (r[3] - r[2])) * (q[3] - q[2])) / old.h]);
    }
    out.push(t.map((i, e) => { const [x, y, z] = D.P[i], [ax, ay] = like.axis.from, [to, s] = engine(z, Math.hypot(x - side * ax, y - ay), like); return { p: [side * bx + (x - side * ax) * s, by + (y - ay) * s, to + R.shift[1]], n: D.N[i], u: show[e] }; }));
  }
  return out;
}

let looks = null; const count = [0, 0, 0], lists = new Map(); // where the old tip has its places in the picture: read once, from the finest shape
for (const node of j.nodes) {
  const p = j.meshes[node.mesh].primitives[0], at = (name) => j.accessors[p.attributes[name]], ix = j.accessors[p.indices], level = Number(node.name.at(-1));
  lists.set(ix, triangles(views, ix)); if (!node.name.startsWith('body')) { count[level] += ix.count / 3; continue; }
  const body = corners(views, j, node, lists.get(ix)), { P, N, U, step } = body, most = body.wide ? 32767 : 127, n = P.length; let { I } = body;

  // 1. The engines.
  const engines = new Set();
  for (const all of pieces(P, I)) {
    const own = isEngine(P, all, R.axis.from), side = Math.sign(P[all[0]][0]) || 1; if (own && like) { for (const i of all) engines.add(i); continue; }
    for (const i of all) {
      const [x, y, z] = P[i];
      if (own) { const [to, s] = engine(z, Math.hypot(x - side * ax, y - ay), R); P[i] = [side * bx + (x - side * ax) * s, by + (y - ay) * s, to]; }
      else { const q = pylon(Math.abs(x), y, z); if (q) P[i] = [Math.sign(x) * q[0], q[1], q[2]]; }
    }
  }
  if (like) {
    const rest = [], cowl = []; for (let k = 0; k < I.length; k += 3) { const t = [I[k], I[k + 1], I[k + 2]]; if (!engines.has(t[0])) rest.push(...t); else if (t.every((i) => U[i][0] * old.w > 1475 && !(U[i][0] * old.w > 1660 && U[i][0] * old.w < 1850) && (U[i][1] * old.h < 680) && Math.hypot(Math.abs(P[i][0]) - ax, P[i][1] - ay) > 0.93 * read(R.cowl, P[i][2], 1) - 0.2) && Math.min(...t.map((i) => P[i][2])) < -3.6) cowl.push(t.map((i) => ({ p: P[i], u: U[i] }))); }
    I = rest; const at = new Map(); for (const c of given(level, cowl).flat()) { const k = [...c.p, ...c.n, ...c.u].map((v) => Math.round(v * 1e4)).join(); if (!at.has(k)) { at.set(k, P.length); P.push(c.p); N.push(c.n); U.push(c.u); } I.push(at.get(k)); }
  }

  // 2. What the old tip showed, on each side: the wing up to it from above and below, and the tip itself from inside and outside.
  if (!looks) {
    looks = {}; for (const side of [1, -1]) {
      const faces = { top: [], under: [], in: [], out: [] };
      for (let k = 0; k < I.length; k += 3) { const t = [I[k], I[k + 1], I[k + 2]]; if (t.some((i) => P[i][0] * side < R.cut + 0.2)) continue; const m = normalOf(...t.map((i) => P[i])), l = Math.hypot(...m); if (l < 1e-5) continue; const [a, b] = [m[0] * side / l, m[1] / l], base = t.every((i) => P[i][0] * side < 29.12), kind = base ? (b > 0.8 ? 'top' : b < -0.8 ? 'under' : null) : a < -0.7 && b > 0.4 ? 'in' : a > 0.7 && b < -0.3 ? 'out' : null; if (kind) faces[kind].push(...t); }
      looks[side] = Object.fromEntries(Object.entries(faces).map(([kind, of]) => {
        // The largest piece that hangs together in the picture: small ones beside it belong to something else.
        const dots = of.map((i) => [U[i][0] * old.w / 100, U[i][1] * old.h / 100, 0]), size = (l) => l.reduce((m, i) => m + (i % 3 ? 0 : Math.hypot(...normalOf(...[i, i + 1, i + 2].map((k) => P[of[k]])))), 0), best = pieces(dots, of.map((_, i) => i)).sort((a, b) => size(b) - size(a))[0].map((i) => of[i]);
        const here = (i) => [Math.abs(P[i][0]), P[i][1], P[i][2]], [u, v] = [0, 1].map((c) => fit(best.map((i) => [here(i), U[i][c]]))), off = Math.max(...best.map((i) => Math.hypot((u(here(i)) - U[i][0]) * old.w, (v(here(i)) - U[i][1]) * old.h)));
        const ys = best.map((i) => P[i][1]), [lo, hi] = [Math.min(...ys), Math.max(...ys)], edge = (y) => { const near = best.filter((i) => Math.abs(P[i][1] - y) < 0.09); return [Math.max(...near.map((i) => Math.abs(P[i][0]))), Math.min(...near.map((i) => P[i][2])), Math.max(...near.map((i) => P[i][2]))]; };
        console.log(R.of, side, kind, best.length, 'corners, place in the picture off by at most', off.toFixed(1), 'dots', ...(kind === 'in' || kind === 'out' ? ['from', lo.toFixed(2), edge(lo).map((q) => q.toFixed(2)).join(), 'to', hi.toFixed(2), edge(hi).map((q) => q.toFixed(2)).join()] : []));
        return [kind, { at: (q) => [u(q), v(q)], lo, hi, low: edge(lo), high: edge(hi) }];
      })); Object.assign(looks[side].out, { ...looks[side].in, at: looks[side].out.at }); // the edges are those of one tip
    }
  }
  const spot = (side, kind, s, c, q) => { const L = looks[side][kind]; if (kind === 'top' || kind === 'under') return L.at(q); const f = 0.03 + 0.94 * s, e = 0.03 + 0.94 * c, m = (a, b) => a + (b - a) * f, z0 = m(L.low[1], L.high[1]), z1 = m(L.low[2], L.high[2]); return L.at([m(L.low[0], L.high[0]), m(L.lo, L.hi), z0 + (z1 - z0) * e]); };

  // 3. The old wing ends at the cut.
  const next = [], corner = (i, k, f) => { P.push(P[i].map((v, c) => v + (P[k][c] - v) * f)); N.push(unit(N[i].map((v, c) => v + (N[k][c] - v) * f))); U.push(U[i].map((v, c) => v + (U[k][c] - v) * f)); return P.length - 1; };
  for (let k = 0; k < I.length; k += 3) {
    const t = [I[k], I[k + 1], I[k + 2]], over = t.map((i) => Math.abs(P[i][0]) - R.cut), out = over.filter((v) => v > 0).length; if (out === 3) continue; if (!out) { next.push(...t); continue; }
    const kept = []; for (let e = 0; e < 3; e++) { const f = (e + 1) % 3; if (over[e] <= 0) kept.push(t[e]); if ((over[e] <= 0) !== (over[f] <= 0)) kept.push(corner(t[e], t[f], over[e] / (over[e] - over[f]))); }
    for (let e = 2; e < kept.length; e++) next.push(kept[0], kept[e - 1], kept[e]);
  }
  I = next;

  // 4. The new tip: rings around the wing, one for each station.
  const [top, under, every] = FINE[level], stations = R.tip.filter((_, i) => i % every === 0 || i === R.painted || i === R.tip.length - 1), run = [0]; for (let i = 1; i < stations.length; i++) run.push(run[i - 1] + Math.hypot(stations[i][0] - stations[i - 1][0], stations[i][3] - stations[i - 1][3]));
  const painted = stations.indexOf(R.tip[R.painted]);
  for (const side of [1, -1]) for (const [face, ring] of [['top', top], ['under', [top[0], ...under, top.at(-1)]]]) for (const [a, b, kind] of [[0, painted, face], [painted, stations.length - 1, face === 'top' ? 'in' : 'out']]) {
    const first = P.length;
    for (let i = a; i <= b; i++) {
      const [x, z0, z1, y] = stations[i], [l, m] = [stations[Math.max(0, i - 1)], stations[Math.min(stations.length - 1, i + 1)]], lean = i === 0 ? 0.09 : Math.atan2(m[3] - l[3], m[0] - l[0]), deep = z1 - z0;
      for (const [c, up] of ring) { const h = up * deep, q = [x - Math.sin(lean) * h, y + 0.045 * c * deep / 2.64 + Math.cos(lean) * h, z0 + c * deep]; P.push([q[0] * side, q[1], q[2]]); U.push(spot(side, kind, (run[i] - run[painted]) / (run.at(-1) - run[painted]), c, q)); N.push([0, 0, 0]); }
    }
    const w = ring.length; for (let i = 0; i < b - a; i++) for (let c = 0; c < w - 1; c++) { const q = [first + i * w + c, first + i * w + c + 1, first + (i + 1) * w + c + 1, first + (i + 1) * w + c]; for (const t of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) { const m = normalOf(...t.map((k) => P[k])); if (Math.hypot(...m) < 1e-7) continue; const good = (face === 'top') === (m[1] > 0); I.push(...(good ? t : [t[0], t[2], t[1]])); for (const k of t) N[k] = N[k].map((v, e) => v + (good ? m[e] : -m[e])); } }
    for (let i = first; i < P.length; i++) N[i] = unit(N[i]);
  }

  // 5. The frame around the cockpit windows: the skin is cut along it, and what is inside shows a black dot.
  const { glass, black, at: [on, high] } = R.frame, ring = FRAME.filter((_, i) => level < 2 || [0, 1, 3, 5, 7, 8, 9].includes(i)).map(([z, y]) => [z + on, y + high]), rear = Math.max(...ring.map((q) => q[0])), skin = [], dark = new Map(), glassy = (i) => { const [u, v] = [U[i][0] * old.w, U[i][1] * old.h]; return level < 2 && v > 900 && v < 930 && glass.some(([a, b]) => u > a && u < b); }; // from far away the glass is as black as its frame
  const shut = (i) => { if (!dark.has(i)) { P.push(P[i]); N.push(N[i]); U.push([black[0] / old.w, black[1] / old.h]); dark.set(i, P.length - 1); } return dark.get(i); }, fan = (q) => { for (let e = 2; e < q.length; e++) skin.push(q[0], q[e - 1], q[e]); };
  const cuts = new Map(), between = (i, k, f) => { const id = i < k ? `${i},${k}` : `${k},${i}`; if (!cuts.has(id)) cuts.set(id, corner(i, k, f)); return cuts.get(id); };
  for (let k = 0; k < I.length; k += 3) {
    const t = [I[k], I[k + 1], I[k + 2]]; if (Math.min(...t.map((i) => P[i][2])) > rear || t.every(glassy)) { skin.push(...t); continue; }
    let inside = t; const away = [];
    for (let e = 0; e < ring.length && inside.length; e++) {
      const [a, b] = [ring[e], ring[(e + 1) % ring.length]], far = inside.map((i) => (b[0] - a[0]) * (P[i][1] - a[1]) - (b[1] - a[1]) * (P[i][2] - a[0])), kept = [], gone = [];
      inside.forEach((i, c) => { const d = (c + 1) % inside.length; (far[c] >= 0 ? kept : gone).push(i); if ((far[c] >= 0) !== (far[d] >= 0)) { const q = between(i, inside[d], far[c] / (far[c] - far[d])); kept.push(q); gone.push(q); } });
      if (gone.length > 2) away.push(gone); inside = kept.length > 2 ? kept : [];
    }
    if (!inside.length) { skin.push(...t); continue; } away.forEach(fan); fan(inside.map(shut));
  }
  I = skin;

  // 6. Everything back into the lists, with only the corners that are still used.
  const number = new Map(), order = []; I = I.map((i) => { if (!number.has(i)) { number.set(i, order.length); order.push(i); } return number.get(i); }); count[level] += I.length / 3;
  const range = [0, 1, 2].map((c) => order.reduce(([a, b], i) => [Math.min(a, P[i][c]), Math.max(b, P[i][c])], [Infinity, -Infinity])), mid = range.map(([a, b]) => (a + b) / 2), size = Math.max(...range.map(([a, b]) => (b - a) / 2)); node.scale = [size, size, size]; node.translation = mid;
  const list = (name, make) => { const a = at(name), bytes = pack(j.bufferViews[a.bufferView]).byteStride, out = make(order.length, bytes); views[a.bufferView] = new Uint8Array(out.buffer); a.count = order.length; if (name === 'POSITION') bounds(a, out); };
  list('POSITION', (l) => { const q = new Int16Array(l * 4); order.forEach((i, e) => { for (let c = 0; c < 3; c++) q[e * 4 + c] = Math.round((P[i][c] - mid[c]) / size * 32767); }); return q; });
  list('NORMAL', (l) => { const q = new (body.wide ? Int16Array : Int8Array)(l * step); order.forEach((i, e) => { for (let c = 0; c < 3; c++) q[e * step + c] = Math.round(N[i][c] * most); }); return q; });
  list('TEXCOORD_0', (l) => { const q = new Uint16Array(l * 2); order.forEach((i, e) => { for (let c = 0; c < 2; c++) q[e * 2 + c] = Math.round(clamp(U[i][c]) * 65535); }); return q; });
  const wide = lists.get(ix).constructor; if (order.length > 65535 && wide === Uint16Array) throw new Error('Too many corners'); lists.set(ix, wide.from(I));
  console.log(node.name, n, 'corners became', order.length);
}
// The lists of triangles can share one list of bytes.
for (const b of new Set([...lists.keys()].map((a) => a.bufferView))) { let from = 0; const all = [...lists].filter(([a]) => a.bufferView === b); for (const [a, q] of all) { a.byteOffset = from; a.count = q.length; from += q.byteLength; } const out = new Uint8Array(from); for (const [a, q] of all) out.set(new Uint8Array(q.buffer, q.byteOffset, q.byteLength), a.byteOffset); views[b] = out; }
const file = packed(shape); mkdirSync(new URL(type, folder), { recursive: true });
writeFileSync(new URL(`${type}/model.json`, folder), JSON.stringify({ notice: shape.notice.replace(/^[^,]*/, R.name).replace(/$/, ` ${R.notice}`), glb: file.toString('base64') }));

// What the other files say about it.
const span = 2 * R.tip.at(-1)[0]; meta[type] = { ...old, span, tri: count, kb: Math.round(file.length / 1024), sheet: R.of }; writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
const lights = json('lights.json'), l = lights.types[R.of]; lights.types[type] = { ...l, lamps: l.lamps.map((q) => { const to = Math.abs(q.p[0]) > 25 && R.lamps[q.k]; return to ? { ...q, p: [Math.sign(q.p[0]) * to[0], to[1], to[2]] } : q; }) }; writeFileSync(new URL('lights.json', folder), JSON.stringify(lights));
const put = (name, own) => { const f = new URL(name, folder); writeFileSync(f, line(readFileSync(f, 'utf8'), type, R.of, own)); }, e = json('engines.json')[(like ?? R).of], own = like ?? R, near = (z) => Math.round((engine(z, 0, like ?? R)[0] + (R.shift?.[1] ?? 0)) * 100) / 100;
put('engines.json', { ...e, fan: { ...e.fan, ...own.fan, at: [[bx, by]], tip: near(e.fan.tip), face: near(e.fan.face), cut: e.fan.cut.map(near) }, reverse: { ...e.reverse, ...own.reverse, from: Math.round((own.reverse.from + (R.shift?.[1] ?? 0)) * 100) / 100 } });
const wings = json('wings.json')[R.of]; put('wings.json', wings.like ? wings : { like: R.of });
const words = new URL('names.json', folder), rows = readFileSync(words, 'utf8').split('\n').filter((q) => !q.startsWith(`"${type}"`)), same = rows.findIndex((q) => q.startsWith(`"${R.of}"`));
if (same >= 0) { const next = rows.findIndex((q) => q.startsWith('"') && q > `"${type}"`); rows.splice(next < 0 ? rows.length : next, 0, rows[same].replace(R.of, type)); writeFileSync(words, rows.join('\n')); } // a nickname stands where it stands on the other one
console.log(type, 'has a span of', span, 'm and', count.join('/'), 'triangles.');
