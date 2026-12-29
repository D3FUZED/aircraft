// longer.mjs <type>: makes a shape out of a shorter or longer aircraft of the same family, such as the 757-300 out of the 757-200. longer.json says where the body is cut and how much goes in between, or comes out.
// It wears the pictures of the other one (`sheet` in meta.json), so it costs no memory for paint, and nothing is painted again: the piece in between shows parts of the same picture once more. Rows with windows show a part with windows, all others the place of the cut.
// So that no letters are cut, each band of rows can have a cut of its own (`at`). Where the body isn't at its full width there yet, `round` gives the piece in between the form that the rows below have beside it.
// `leave` names the paints that a cut would spoil all the same: their aircraft keep the other shape, which the game stretches (PLAIN in looks.ts).
// Doors, holds and legs go with the part of the body that they are on: that is what `parts` says, when a door lies between two of those cuts.
import { readFileSync, writeFileSync } from 'node:fs';
import { corner, corners, folder, json, line, open, pieces, store, tips, triangles, trim, write } from './shape.mjs';

const type = process.argv[2], ALL = JSON.parse(readFileSync(new URL('longer.json', import.meta.url))), R = ALL[type]; if (!R || type === 'about') throw new Error(`Which one? ${Object.keys(ALL).filter((k) => k !== 'about').join(', ')}`);
const shape = open(R.of), { j, views } = shape, meta = json('meta.json'), old = meta[R.of], size = [old.w, old.h], count = [0, 0, 0], lists = new Map(), round = (v) => Math.round(v * 1e5) / 1e5;
const [front, rear] = R.cuts, SHIFT = [-front.long, 0, rear.long], middle = (front.long - rear.long) / 2, to = [...SHIFT, R.wing ?? 0].map((v) => v + middle);
/** On which part of the body a place lies: 0 in front of the first cut, 1 between them, 2 behind the second. Wings, engines and main legs stay on 1, or are a part of their own, 3, when `wing` says that they sit elsewhere on the longer body. The tailplane goes with the tail. `fairing`: between these two places the part under the body gets longer again, so that its end stays where it was and covers the hole in the body. */
const part = (x, z) => (Math.abs(x) > R.wide ? (z > R.tail ? 2 : 3) : z < (front.parts ?? front.at) ? 0 : z > (rear.parts ?? rear.at) ? 2 : 1), squeezed = (z) => { for (const [a, b, c] of R.squeeze ?? []) if (a < b ? z > a : z < a) return a + (z - a) * (c - a) / (b - a); return z; }, back = (x, z) => (R.fairing && Math.abs(x) < R.wide ? Math.max(0, Math.min(1, (z - R.fairing[0]) / (R.fairing[1] - R.fairing[0]))) : 0), moved = ([x, y, z], p = part(x, z)) => [x, y, round((p === 3 && Math.abs(x) < R.wide ? squeezed(z) : z) + to[p] - (p === 3 ? back(x, z) * (R.wing ?? 0) : 0))];

const range = (all) => all.reduce(([a, b], v) => [Math.min(a, v), Math.max(b, v)], [Infinity, -Infinity]);
/** Shorter wings: whatever is further out than `from` moves in. The tailplane keeps its size. */
const narrow = (p) => { const n = R.narrow, x = Math.abs(p[0]); return n && x > n.from && p[2] < R.tail ? [Math.sign(p[0]) * (n.from + (x - n.from) * n.by), p[1], p[2]] : p; };
/** Cuts a piece in two along a line: `of` says for each corner how far it is behind it. A corner on the same edge is made only once. */
function split(body, made, piece, of, name) {
  const over = piece.map(of), a = [], b = [], edge = [];
  piece.forEach((i, e) => {
    const f = (e + 1) % piece.length, k = piece[f]; (over[e] <= 0 ? a : b).push(i);
    if ((over[e] <= 0) === (over[f] <= 0)) return;
    const key = `${Math.min(i, k)} ${Math.max(i, k)} ${name}`; if (!made.has(key)) made.set(key, i < k ? corner(body, i, k, over[e] / (over[e] - over[f])) : corner(body, k, i, over[f] / (over[f] - over[e])));
    a.push(made.get(key)); b.push(made.get(key)); edge.push(made.get(key));
  });
  return [a, b, over[0] <= 0 ? edge : edge.reverse()];
}
/** Main legs with three axles instead of two: the second axle once more, and all three at their new distance. Its wheels may be smaller and closer together. */
function bogie(body, own) {
  const { axles, apart, wheel, close, down, x, y, legs, struts } = R.bogie, { P, N, U, I } = body, mid = (axles[0] + axles[1]) / 2, next = [], of = (i) => old.moves[own[i * 4]].name; body.like = new Map();
  const add = (i, p) => { body.like.set(P.length, i); P.push(p); N.push(N[i]); U.push(U[i]); return P.length - 1; };
  for (const name of legs) {
    const mine = []; for (let k = 0; k < I.length; k += 3) if (of(I[k]) === name) mine.push(I[k], I[k + 1], I[k + 2]);
    for (const l of pieces(P, mine)) {
      const [a, b] = range(l.map((i) => P[i][2])), n = axles.findIndex((v) => Math.abs((a + b) / 2 - v) < 0.45 && b - a < 1.6), has = new Set(l); if (!mine.some((i) => has.has(i))) continue;
      const at = (i, z) => { const p = P[i], s = Math.sign(p[0]); return [s * (x + (Math.abs(p[0]) - x) * close), y + (p[1] - y) * wheel, z + (p[2] - axles[n]) * wheel]; };
      if (n === 1) { const copy = new Map(l.map((i) => [i, add(i, at(i, mid))])); for (let k = 0; k < mine.length; k += 3) if (has.has(mine[k])) next.push(copy.get(mine[k]), copy.get(mine[k + 1]), copy.get(mine[k + 2])); }
      for (const i of l) if (of(i) === name) P[i] = n < 0 ? [P[i][0], P[i][1], mid + (P[i][2] - mid) * 2 * apart / (axles[1] - axles[0])] : at(i, mid + (n ? apart : -apart));
    }
  }
  body.I = [...I, ...next]; P.forEach((p, i) => { if ([...legs, ...struts].includes(of(body.like.get(i) ?? i))) P[i] = [p[0], p[1] - down, p[2]]; });
}
/** How wide the body is at each height, on one side, where it is cut at `z`: pairs of height and width, and the height of its top. */
function section({ P, I }, z, side) {
  const all = []; let top = -Infinity;
  for (let k = 0; k < I.length; k += 3) {
    const t = [P[I[k]], P[I[k + 1]], P[I[k + 2]]]; if (t.some((p) => Math.abs(p[0]) > R.wide) || t.reduce((s, p) => s + p[0], 0) * side < 0) continue;
    const ends = t.flatMap((p, e) => { const q = t[(e + 1) % 3]; return (p[2] <= z) === (q[2] <= z) ? [] : [[0, 1].map((c) => p[c] + (q[c] - p[c]) * (z - p[2]) / (q[2] - p[2]))]; });
    if (ends.length === 2) { all.push(ends); top = Math.max(top, ends[0][1], ends[1][1]); }
  }
  return { top, wide: (y) => all.reduce((m, [a, b]) => ((a[1] - y) * (b[1] - y) > 0 || a[1] === b[1] ? m : Math.max(m, Math.abs(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])))), 0) };
}
/** The body with longer or shorter parts between. */
function change(body) {
  const { P, N, U } = body, made = new Map(), next = [], at = new Map(), first = P.length, hull = { P: [...P], I: [] }, forms = new Map();
  const form = (z, side) => { const key = `${side} ${round(z)}`; if (!forms.has(key)) forms.set(key, section(hull, z, side)); return forms.get(key); };
  /** A corner of a band with a cut of its own, that comes from `z` and is now at `now`: as wide and as high as the body is there. Up to `foot` every row stays at its height, and above it they reach to the top. */
  const rounded = ([x, y, now], z, n, foot) => {
    const cut = R.cuts[n], place = now < cut.at + to[n] ? now - to[n] : now > cut.at + cut.long + to[n] ? now - to[n + 1] : cut.at, side = Math.sign(x) || 1; if (Math.abs(place - z) < 1e-3) return [x, y, now];
    const a = form(z, side), b = form(place, side), high = y < foot ? y : foot + (y - foot) * (b.top - foot) / (a.top - foot), was = a.wide(Math.min(y, a.top - 1e-3)); return [was > 0.05 ? x * b.wide(Math.min(high, b.top - 1e-3)) / was : x, high, now];
  };
  const put = (i, p, foot) => { const key = `${i} ${p} ${foot ?? ''}`; if (!at.has(key)) { const q = moved(P[i], p); at.set(key, P.length); P.push(foot === undefined ? q : rounded(q, P[i][2], p - 1, foot)); N.push(N[i]); U.push(U[i]); } return at.get(key); };
  const fan = (piece, p, foot) => { for (let e = 2; e < piece.length; e++) next.push(put(piece[0], p, foot), put(piece[e - 1], p, foot), put(piece[e], p, foot)); };
  /** The new piece of the body behind an edge of the cut. `show` says which part of the picture it wears: how long, from where, to where. */
  const between = (edge, cut, n, strip, band, foot) => {
    const show = band?.show ?? [[cut.long]], ends = [0]; for (const [l] of show) ends.push(ends.at(-1) + l);
    const from = to[n], own = band?.at ?? cut.at, all = [...new Set([0, ...cut.stations, ...(cut.rings ?? []).map((z) => round(z - own)), cut.long])].filter((s) => s >= 0 && s <= cut.long).sort((a, b) => a - b), ring = (i, s, k) => { const key = `${i} between ${n} ${s} ${k} ${show[k][1]} ${foot ?? ''}`; if (!at.has(key)) { const [, a, b] = show[k]; at.set(key, P.length); const q = [P[i][0], P[i][1], P[i][2] + from + s]; P.push(foot === undefined ? q : rounded(q, P[i][2], n, foot)); N.push(N[i]); U.push(a === undefined ? U[i] : [(strip.k * (a + (b - a) * (s - ends[k]) / show[k][0]) + strip.u) / size[0], U[i][1]]); } return at.get(key); };
    for (let e = 1; e < all.length; e++) { const k = ends.findIndex((v, i) => i > 0 && (all[e - 1] + all[e]) / 2 < v) - 1, [a, b] = edge, q = [ring(b, all[e - 1], k), ring(a, all[e - 1], k), ring(a, all[e], k), ring(b, all[e], k)]; next.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
  };
  // Only the hull is cut. Everything that is set on it (the wing with its fairing, aerials, lamps) stays in one piece.
  // A door of the lightest shape is a piece too, but goes with the hull.
  const whole = new Map(); for (const l of pieces(P, body.I)) {
    const [[, x], [low, high], [a, b]] = [(p) => Math.abs(p[0]), (p) => p[1], (p) => p[2]].map((f) => range(l.map((i) => f(P[i])))); if (b - a > old.len / 2) continue;
    const p = part(x, (a + b) / 2), door = old.doors.some(({ lo, hi }) => a > lo[2] - 0.15 && b < hi[2] + 0.15 && low > lo[1] - 0.15 && high < hi[1] + 0.15); for (const i of l) whole.set(i, p === 1 && !door ? 3 : p);
  }
  const { I } = body, seen = { cut: 0, plain: 0 }; for (let k = 0; k < I.length; k += 3) if (!whole.has(I[k])) hull.I.push(I[k], I[k + 1], I[k + 2]);
  for (let k = 0; k < I.length; k += 3) {
    const t = [I[k], I[k + 1], I[k + 2]]; if (whole.has(t[0])) { next.push(...t.map((i) => put(i, whole.get(t[0])))); continue; } if (t.some((i) => Math.abs(P[i][0]) > R.wide)) { next.push(...t.map((i) => put(i, part(R.wide + 1, P[i][2])))); continue; }
    const strip = R.strips.find((s) => t.every((i) => { const u = U[i][0] * size[0], v = U[i][1] * size[1]; return v > s.rows[0] - 1 && v < s.rows[1] + 1 && Math.abs(s.k * P[i][2] + s.u - u) < 4; })), side = R.strips.indexOf(strip);
    let pieces = [[t, 0]];
    for (const q of R.patches ?? []) if (q.on === side) pieces = pieces.flatMap(([piece]) => { // a place that shows another part of the picture
      let inside = [piece]; const outside = [];
      for (const [name, of] of [...q.rows.map((v, e) => [`row ${v}`, (i) => (U[i][1] * size[1] - v) * (e ? 1 : -1)]), ...q.z.map((v, e) => [`place ${v}`, (i) => (P[i][2] - v) * (e ? 1 : -1)])]) inside = inside.flatMap((w) => { const [a, b] = split(body, made, w, of, name); if (b.length > 2) outside.push(b); return a.length > 2 ? [a] : []; });
      const [a, b] = q.show, [c, d] = q.z, other = (i) => { const key = `${i} patch ${a}`; if (!made.has(key)) { made.set(key, P.length); P.push(P[i]); N.push(N[i]); U.push([(strip.k * (a + (P[i][2] - c) / (d - c) * (b - a)) + strip.u) / size[0], U[i][1]]); } return made.get(key); };
      return [...outside, ...inside.map((w) => w.map(other))].map((w) => [w, 0]);
    });
    R.cuts.forEach((cut, n) => { pieces = pieces.flatMap(([whole, p, foot]) => {
      if (p !== n) return [[whole, p, foot]];
      const bands = (cut.bands ?? []).filter((b) => b.on === side), places = [cut.at, ...bands.map((b) => b.at ?? cut.at)], low = Math.min(...places), high = Math.max(...places) + Math.max(0, -cut.long), z = whole.map((i) => P[i][2]);
      if (Math.max(...z) < low) return [[whole, n, foot]]; if (Math.min(...z) > high) return [[whole, n + 1]];
      seen[strip ? 'cut' : 'plain'] += 1; let rows = [whole];
      for (const edge of new Set(bands.flatMap((b) => b.rows))) rows = rows.flatMap((q) => split(body, made, q, (i) => U[i][1] * size[1] - edge, `row ${edge}`).slice(0, 2).filter((s) => s.length > 2));
      return rows.flatMap((q) => {
        const v = q.reduce((s, i) => s + U[i][1] * size[1], 0) / q.length, band = bands.find((b) => v > b.rows[0] && v < b.rows[1]), place = band?.at ?? cut.at, base = place === cut.at ? undefined : cut.round, [a, rest, edge] = split(body, made, q, (i) => P[i][2] - place, `cut ${place}`);
        if (cut.long > 0 && edge.length === 2) between(edge, cut, n, strip, band, base);
        const b = cut.long > 0 ? rest : rest.length ? split(body, made, rest, (i) => P[i][2] - place + cut.long, `end ${place}`)[1] : [];
        return [[a, n, foot], [b, n + 1, base]].filter(([s]) => s.length > 2);
      });
    }); });
    for (const [q, p, foot] of pieces) fan(q, p, foot);
  }
  body.I = next; return `${seen.cut} triangles cut in the picture, ${seen.plain} elsewhere, ${first} corners before`;
}
for (const cut of R.cuts) cut.stations = [...new Set((cut.bands ?? []).flatMap((b) => { let s = 0; return (b.show ?? []).map(([l]) => (s += l)); }).map(round))].filter((s) => s < cut.long - 1e-4);

// Where the piece in between isn't straight, all bands have their corners at the same places, or there are fine slits between them.
for (const cut of R.cuts) if (cut.round) { const at = [cut.at, ...cut.bands.map((b) => b.at ?? cut.at)], low = Math.min(...at); cut.rings = [...at, ...at.map((z) => z + cut.long), ...Array.from({ length: Math.ceil((cut.at + cut.long - low) / 0.5) }, (_, i) => low + i * 0.5)].map(round); }

const shifts = old.moves.map(() => 1), ends = [], done = new Map();
for (const node of j.nodes) {
  const p = j.meshes[node.mesh].primitives[0], ix = j.accessors[p.indices], level = Number(node.name.at(-1)), same = done.get(p.attributes.POSITION);
  if (same) { Object.assign(node, { scale: same.scale, translation: same.translation }); count[level] += lists.get(ix).length / 3; continue; } // two of them have the same corners: the cabin is drawn as it is from further away too
  done.set(p.attributes.POSITION, node); lists.set(ix, triangles(views, ix));
  const body = corners(views, j, node, lists.get(ix));
  if (node.name.startsWith('move')) { // a door or a leg keeps its form and goes where its middle goes
    const own = views[j.accessors[p.attributes._PART].bufferView], places = old.moves.map(() => []); body.P.forEach((q, i) => places[own[i * 4]].push(q));
    if (level === 0) places.forEach((l, i) => { if (l.length) { const [a, b] = range(l.map((q) => q[2])); shifts[i] = part(0, (a + b) / 2); if (shifts[i] === 1 && old.moves[i].ch === 'G') shifts[i] = 3; } });
    if (R.bogie) bogie(body, own);
    body.P = body.P.map((q, i) => moved(q, shifts[own[(body.like?.get(i) ?? i) * 4]]));
  } else {
    if (R.tip && node.name.startsWith('body')) { const all = R.tip.stations; trim(body, all[0][0]); tips(body, level, all, all.length - 1, () => R.tip.spot.map((v, c) => v / size[c]), R.tip.wing); }
    if (node.name.startsWith('body')) body.P = body.P.map(narrow);
    const said = change(body); if (level === 0) console.log(node.name, said); if (level === 0 && node.name.startsWith('body')) ends.push(...range(body.I.map((i) => body.P[i][2])));
  }
  count[level] += store(shape, node, body, lists);
}
const kb = write(shape, lists, type, R.name, R.notice);

// What the other files say about it. `paint` is that of the other one: nothing is painted twice.
const [nose, tail] = range(ends), of = (name) => shifts[old.moves.findIndex((m) => m.name === name)], near = (v) => Math.round(v * 100) / 100, put = (name, own) => { const f = new URL(name, folder); writeFileSync(f, line(readFileSync(f, 'utf8'), type, R.of, own)); };
const span = R.tip ? { span: near(2 * R.tip.stations.at(-1)[0]) } : R.narrow ? { span: near(2 * narrow([old.span / 2, 0, 0])[0]) } : {};
meta[type] = { ...old, ...span, len: round(tail - nose), nose: round(nose), tail: round(tail), tri: count, kb, sheet: old.sheet ?? R.of, paint: old.paint.filter((n) => !R.leave?.includes(n)), doors: old.doors.map((d) => ({ ...d, lo: moved(d.lo, of(d.name)), hi: moved(d.hi, of(d.name)) })), moves: old.moves.map((m, i) => ({ ...m, steps: m.steps.map((s) => (s.k === 'r' ? { ...s, c: moved(s.c, shifts[i]) } : s)) })) };
writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
const lights = json('lights.json'), l = lights.types[R.of], [x, y, z, h] = l.fin; lights.types[type] = { ...l, fin: [x, y, moved([0, 0, z], 2)[2], h], lamps: l.lamps.map((q) => { const p = R.tip && Math.abs(q.p[0]) > R.tip.stations[0][0] && R.tip.lamps[q.k]; return { ...q, p: moved(p ? [Math.sign(q.p[0]) * p[0], p[1], p[2]] : narrow(q.p).map((v) => Math.round(v * 1e3) / 1e3)) }; }) }; writeFileSync(new URL('lights.json', folder), JSON.stringify(lights));
const on = (v) => near(v + to[3]), e = json('engines.json')[R.of]; put('engines.json', { ...e, fan: { ...e.fan, tip: on(e.fan.tip), face: on(e.fan.face), cut: e.fan.cut.map(on) }, reverse: { ...e.reverse, from: on(e.reverse.from), ...(e.reverse.to === undefined ? {} : { to: on(e.reverse.to) }) } });
const wings = json('wings.json')[R.of], out = (w) => ({ ...w, x: w.x.map((x) => near(narrow([x, 0, 0])[0])), ...Object.fromEntries(['top', 'under', 'front'].filter((k) => w[k]).map((k) => [k, w[k].map(on)])) });
put('wings.json', R.narrow ? { flaps: wings.flaps.map(out), slats: wings.slats.map(out), spoilers: wings.spoilers.map(out) } : { like: wings.like ?? R.of, z: near(to[3] + (wings.z ?? 0)) });
const glow = json('windows.json'), w = glow[R.of]; if (w) glow[type] = { ...w, z: w.z.map((l, side) => l.flatMap((v) => { // the windows that glow at night: those that were cut out are gone
  const at = R.cuts.map((cut) => cut.bands.find((b) => b.glow && b.on === side)?.at ?? cut.at), out = (n) => Math.max(0, -R.cuts[n].long); return at.some((a, n) => v > a && v < a + out(n)) ? [] : [near(v + to[v < at[0] ? 0 : v > at[1] ? 2 : 1])]; })) };
if (w) writeFileSync(new URL('windows.json', folder), JSON.stringify(glow));
console.log(type, 'is', round(tail - nose), 'm long,', count.join('/'), 'triangles,', kb, 'KB. Doors:', meta[type].doors.map((d) => `${d.name} ${near((d.lo[2] + d.hi[2]) / 2 - nose)}`).join(', '), 'behind the nose.');
