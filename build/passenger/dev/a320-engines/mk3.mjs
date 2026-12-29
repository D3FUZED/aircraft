// raw triangles with names (mk1.py) -> three levels of one engine: rings around its axis, read off the free model, and its pylon with fewer triangles.
// Frame: the shape a320 or a20n, the right engine (x > 0). Whole millimetres.
import fs from 'node:fs';
import { MeshoptSimplifier as M } from '/work/lm/node_modules/meshoptimizer/meshopt_simplifier.js';
await M.ready;
const S = '/work/x2/', UP = 4.02;
const R = {
  // lip: how deep the bare metal is; duct: where the fan begins; then what comes out behind the cowl
  v2500: { ax: [5.63, -2.285], lip: 0.3, duct: -6.62, disc: 0.8, cowl: [0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.8, 1], tail: null,
    rest: [{ k: 'nozzle', of: /^Exhaust/, out: 1, z: [-3.27, -2.9, -2.48], under: -3.45, deep: 0.9 }] },
  pw: { ax: [5.63, -2.345], lip: 0.32, duct: -6.36, disc: 1.0, cowl: [0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.8, 1], tail: null,
    rest: [{ k: 'core', of: /Inner$/, low: 0.46, z: [-4.15, -3.8, -3.6, -3.42] }, { k: 'band', z: [-3.42, -3.06], r: [0.485, 0.44] }, { k: 'dark', z: [-3.06, -3.2], r: [0.42, 0.3] }, { k: 'cone', of: /^Exhaust3/, out: 1, z: [-3.3, -2.9, -2.6], end: -2.48 }] },
};
const TAU = Math.PI * 2, sub = (a, b) => a.map((v, i) => v - b[i]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const out = {};
for (const [id, q] of Object.entries(R)) {
  const [ax, ay] = q.ax, raw = JSON.parse(fs.readFileSync(`${S}${id}.json`)).map(([k, n, t]) => ({ k, n, t: [t[0], t[2], t[1]] }));
  /** All places where the skin stands in this direction, this far back. */
  const hits = (list, z, a) => { const d = [Math.cos(a), Math.sin(a)], rs = []; for (const { t } of list) { const s = t.map((p) => p[2] - z); if (s.every((v) => v > 0) || s.every((v) => v < 0)) continue; const c = []; for (let e = 0; e < 3; e++) { const f = (e + 1) % 3; if ((s[e] >= 0) !== (s[f] >= 0)) { const m = s[e] / (s[e] - s[f]); c.push([0, 1].map((i) => t[e][i] + (t[f][i] - t[e][i]) * m - q.ax[i])); } } if (c.length < 2) continue; const [u, v] = c, w = [v[0] - u[0], v[1] - u[1]], det = d[0] * -w[1] + d[1] * w[0]; if (Math.abs(det) < 1e-9) continue; const r = (u[0] * -w[1] + u[1] * w[0]) / det, m = (d[0] * u[1] - d[1] * u[0]) / det; if (r > 0.02 && m >= -1e-3 && m <= 1.001) rs.push(r); } return rs; };
  const skin = raw.filter((t) => t.k === 'cowl' || t.k === 'lip'), lip = raw.filter((t) => t.k === 'lip'), inner = raw.filter((t) => t.k === 'inner' || t.k === 'lip'), rad = (p) => Math.hypot(p[0] - ax, p[1] - ay);
  // Strakes and masts stick out of the skin: they come as they are, and the rings go under them.
  const small = [], smooth = [];
  { const up = skin.map((_, i) => i), at = new Map(), find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; skin.forEach(({ t }, i) => t.forEach((p) => { const w = p.map((v) => Math.round(v * 500)).join(); if (at.has(w)) up[find(i)] = find(at.get(w)); else at.set(w, i); })); const g = new Map(); skin.forEach((t, i) => { const f = find(i); if (!g.has(f)) g.set(f, []); g.get(f).push(t); });
    for (const l of g.values()) { const z = l.flatMap((t) => t.t.map((p) => p[2])), a = l.flatMap((t) => t.t.map((p) => Math.atan2(p[1] - ay, p[0] - ax))); const wide = Math.max(...a) - Math.min(...a); (wide < 1.2 ? small : smooth).push(l); if (wide < 1.2) console.log(id, 'small', l.length, 'z', Math.min(...z).toFixed(2), Math.max(...z).toFixed(2), 'angle', Math.min(...a).toFixed(2), Math.max(...a).toFixed(2), 'r', Math.min(...l.flatMap((t) => t.t.map(rad))).toFixed(2), Math.max(...l.flatMap((t) => t.t.map(rad))).toFixed(2)); } }
  const main = smooth.flat();
  // The front edge, and where the cowl ends, in each direction.
  const N = 96, dirs = Array.from({ length: N }, (_, i) => i / N * TAU), span = (list, a) => { let lo = Infinity, hi = -Infinity; for (let z = -7.6; z < -2.2; z += 0.01) if (hits(list, z, a).length) { lo = Math.min(lo, z); hi = z; } return [lo, hi]; };
  const front = dirs.map((a) => span(lip, a)[0]), tail = dirs.map((a) => span(main, a)[1]);
  console.log(id, 'front', Math.min(...front).toFixed(2), Math.max(...front).toFixed(2), 'tail', tail.map((v) => v.toFixed(2)).join(' '));
  const ring = (list, a) => { const f = ((a / TAU * N) % N + N) % N, i = Math.floor(f), m = f - i; return list[i] * (1 - m) + list[(i + 1) % N] * m; };
  const most = (list, z, a) => { const h = hits(list, z, a); return h.length ? Math.max(...h) : null; }, least = (list, z, a) => { const h = hits(list, z, a).filter((r) => r > 0.6); return h.length ? Math.min(...h) : null; };
  const levels = [];
  [[36, null], [18, [0, 2, 4, 5, 7]], [10, [0, 3, 7]]].forEach(([round, pick], level) => {
    const P = [], Nn = [], of = {}; const put = (k, rows, flip) => { // rows of corners around the axis; `flip` when we look at it from inside
      const list = of[k] ??= [], w = round + 1, first = P.length, n = rows.length; for (const row of rows) for (const p of row) P.push(p);
      const sum = Array.from({ length: n * w }, () => [0, 0, 0]); for (let i = 0; i < n - 1; i++) for (let c = 0; c < round; c++) { const s = [i * w + c, i * w + c + 1, (i + 1) * w + c + 1, (i + 1) * w + c]; for (const t of [[s[0], s[1], s[2]], [s[0], s[2], s[3]]]) { const m = cross(sub(P[first + t[1]], P[first + t[0]]), sub(P[first + t[2]], P[first + t[0]])); if (Math.hypot(...m) < 1e-7) continue; for (const e of t) sum[e] = sum[e].map((v, j) => v + (flip ? -m[j] : m[j])); list.push(...(flip ? [t[0], t[2], t[1]] : t).map((e) => first + e)); } }
      for (let i = 0; i < n; i++) { const a = sum[i * w], b = sum[i * w + round], m = a.map((v, j) => v + b[j]); sum[i * w] = m; sum[i * w + round] = m; } for (const m of sum) { const l = Math.hypot(...m) || 1; Nn.push(m.map((v) => v / l)); } };
    const angles = Array.from({ length: round + 1 }, (_, i) => Math.PI / 2 + i / round * TAU), at = (r, a, z) => [ax + Math.cos(a) * r, ay + Math.sin(a) * r, z];
    const row = (f) => angles.map((a) => { const [r, z] = f(a); return at(r, a, z); });
    const cowl = pick ? pick.map((i) => q.cowl[i]) : q.cowl, edge = [[0.02, 0.07, 0.16, q.lip], [0.05, q.lip], [q.lip]][level], tip = (a) => { const z = ring(front, a) + 0.004; return [(most(lip, z, a) + least(lip, z, a)) / 2, ring(front, a)]; };
    const near = (f, a) => { for (let d = 0; d < 1; d += 0.01) for (const s of [d, -d]) { const v = f(a + s); if (v !== null && Number.isFinite(v)) return v; } throw new Error(`${id}: nothing there ${f}`); };
    const o = (d) => (a) => { const z = ring(front, a) + d; return [near((b) => most(main, z, b), a), z]; }, i = (d) => (a) => { const z = ring(front, a) + d; return [near((b) => least(inner, z, b), a), z]; };
    put('lip', [tip, ...edge.map(o)].map(row), true);
    put('lip', [tip, ...edge.map((d) => Math.min(d, q.lip - 0.02)).map(i)].map(row), false);
    put('cowl', cowl.map((f) => row((a) => { const z0 = ring(front, a) + q.lip, z = z0 + (ring(tail, a) - 0.012 - z0) * f; return [near((b) => most(main, z, b), a), z]; })), true);
    if (level < 2) put('duct', [q.lip - 0.02, null].map((d) => row((a) => { const z = d === null ? q.duct : ring(front, a) + d; return [near((b) => least(inner, z, b), a), z]; })), false);
    const plate = (z, r, flip, k = 'dark') => put(k, [row(() => [r, z]), row(() => [0.001, z])], flip); plate(level < 2 ? q.duct : -7.0, q.disc + (level < 2 ? 0.03 : 0.08), false);
    // The inside of the cowl at its end, as far as somebody can see in.
    if (id === 'pw') { put('dark', [0, 1].map((d) => row((a) => { const z = ring(tail, a) - 0.012; return d ? [1, -4.4] : [near((b) => most(main, z, b), a) - 0.02, z]; })), false); plate(-4.4, 1.02, true); }
    for (const x of q.rest) {
      const z = level === 2 && x.z.length > 2 ? [x.z[0], x.z.at(-1)] : x.z, list = x.of && raw.filter((t) => x.of.test(t.n) && (id === 'v2500' || t.t.every((p) => rad(p) < 1)));
      if (list) for (const v of z) console.log(id, x.k, v, dirs.filter((_, i) => i % 8 === 0).map((a) => (x.low ? Math.min(...hits(list, v, a).filter((r) => r > x.low)) : most(list, v, a))?.toFixed(2) ?? '-').join(' '));
      put(x.k, z.map((v, e) => row((a) => [x.r ? x.r[x.z.indexOf(v)] : Math.max(0.012, near((b) => (x.low ? Math.min(...hits(list, v, b).filter((r) => r > x.low)) : most(list, v, b)), a)), v])), !(x.k === 'dark'));
      if (x.under) { const [f, l] = [z[0], z.at(-1)], r = (v) => (a) => near((b) => most(list, v, b), a); put(x.k, [x.under, f].map((v) => row((a) => [r(f)(a), v])), true); put('dark', [0, x.deep].map((d) => row((a) => [r(l)(a) - (d ? 0.1 : 0.012), l - d])), false); plate(l - x.deep, 0.62, true); }
      if (x.end) put(x.k, [z.at(-1), x.end].map((v, e) => row((a) => [e ? 0.01 : near((b) => most(list, v, b), a), v])), true);
      if (x.plate) plate(z.at(-1), x.r.at(-1), true);
    }
    if (level < 2) for (const l of small) { const list = of.cowl; for (const { t } of l) { const m = cross(sub(t[1], t[0]), sub(t[2], t[0])), s = Math.hypot(...m) || 1; for (const p of t) { list.push(P.length); P.push(p); Nn.push(m.map((v) => v / s)); } } }
    // The pylon.
    { const T = raw.filter((t) => t.k === 'pylon'), at = new Map(), pos = [], nor = [], I = []; for (const { t } of T) { const m = cross(sub(t[1], t[0]), sub(t[2], t[0])), l = Math.hypot(...m); if (l < 1e-8) continue; for (const p of t) { const w = p.map((v) => Math.round(v * 500)).join(), u = m.map((v) => v / l); let e = (at.get(w) ?? []).find((e) => nor[e].reduce((s, v, i) => s + v / Math.hypot(...nor[e]) * u[i], 0) > 0.7); if (e === undefined) { e = pos.length; pos.push(p); nor.push([0, 0, 0]); at.set(w, [...(at.get(w) ?? []), e]); } nor[e] = nor[e].map((v, i) => v + m[i]); I.push(e); } }
      const flat = nor.map((m) => { const l = Math.hypot(...m) || 1; return m.map((v) => v / l); }), [J] = M.simplifyWithAttributes(new Uint32Array(I), new Float32Array(pos.flat()), 3, new Float32Array(flat.flat()), 3, [0.3, 0.3, 0.3], null, [270, 90, 30][level] * 3, [0.02, 0.05, 1][level], ['Permissive', 'Prune']);
      const list = of.pylon = [], seen = new Map(); for (const e of J) { if (!seen.has(e)) { seen.set(e, P.length); P.push(pos[e]); Nn.push(flat[e]); } list.push(seen.get(e)); } }
    levels.push({ p: P.flatMap((p) => [p[0], p[1] + UP, p[2]].map((v) => Math.round(v * 1000))), n: Nn.flatMap((m) => m.map((v) => Math.round(v * 127))), of });
    console.log(id, level, P.length, 'corners', Object.entries(of).map(([k, l]) => `${k} ${l.length / 3}`).join(', '), 'sum', Object.values(of).reduce((m, l) => m + l.length / 3, 0));
  });
  out[id] = levels;
}
fs.writeFileSync(`${S}engines.json`, JSON.stringify(out)); console.log(JSON.stringify(out).length);
