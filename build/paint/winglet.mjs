// winglet.mjs <type>: puts curved tips on the wings of a 767, as many airlines had them put on theirs. The rest is the same aircraft.
// It wears the pictures of the one without (`sheet` in meta.json), so it costs no memory for paint. The tip shows a plain spot of the fin, so it has the colour that the airline has there, and the wing up to it stays grey.
// Measures: each tip is 11 feet high and makes its wing five and a half feet longer (sustainablebrands.com, "UPS debuts winglets on 767 aircraft"), so 50.9 metres from tip to tip. The curve between is by eye.
import { readFileSync, writeFileSync } from 'node:fs';
import { corners, folder, json, line, open, store, tips, triangles, trim, write } from './shape.mjs';

const TYPES = {
  b763w: { of: 'b763', name: 'Boeing 767-300 with curved wing tips', notice: 'Made for the game out of our 767-300 on 29 December 2026: with the curved tips that many airlines had put on its wings.' },
  b76wf: { of: 'b76f', name: 'Boeing 767-300 freighter with curved wing tips', notice: 'Made for the game out of our 767-300 freighter on 29 December 2026: with the curved tips that some airlines had put on its wings.' },
};
/** The wing where it is cut, measured on our 767: as thick below as above. */
const WING = { top: [[0, 0], [0.007, 0.015], [0.028, 0.029], [0.06, 0.041], [0.12, 0.051], [0.2, 0.054], [0.48, 0.047], [0.7, 0.039], [0.87, 0.027], [1, 0]], under: [[0.006, -0.014], [0.05, -0.037], [0.2, -0.054], [0.48, -0.047], [0.87, -0.026]], tilt: 0, lean: 0.1 };
/** The cut: how far out, front edge, rear edge, height, and how much both edges go back for each metre outwards. */
const CUT = { at: [23.4, 5.211, 7.618, 5.612], back: [0.638, 0.393] };
/** The curve: its radius, and how steep the tip stands behind it. Then the tip: how long it goes on straight, where its edges are at its upper end, and how much of it is rounded off in front. */
const BEND = { r: 1.72, to: 76 * Math.PI / 180, steps: 8 }, TIP = { long: 2.13, front: 9, rear: 9.95, thin: 0.75, round: [[0.4, 0], [0.8, 0], [0.93, 0.05], [0.985, 0.2], [1, 0.42]] };
const PAINTED = 3; // the station from which the tip wears the colour of the fin
const GREY = [249.5, 975], FIN = [1952, 56]; // the wing near its tip, and a plain spot of the fin, in the picture

const [x0, front, rear, y0] = CUT.at, bend = BEND.to - WING.lean, curve = BEND.r * bend, whole = curve + TIP.long, stations = [];
/** From a place and a slope to another place, `s` of the way along the tip: the edges go on as the wing's do and bend backwards. */
const edge = (s, from, slope, to) => { const f = s / whole; return from + slope * s + (to - from - slope * whole) * f * f; };
const add = (s, x, y, cut = 0) => { const a = edge(s, front, CUT.back[0], TIP.front), b = edge(s, rear, CUT.back[1], TIP.rear); stations.push([x, a + cut * (b - a), b, y, 1 + (TIP.thin - 1) * s / whole]); };
for (let i = 0; i <= BEND.steps; i++) { const a = WING.lean + bend * i / BEND.steps; add(curve * i / BEND.steps, x0 + BEND.r * (Math.sin(a) - Math.sin(WING.lean)), y0 + BEND.r * (Math.cos(WING.lean) - Math.cos(a))); }
const [xb, , , yb] = stations.at(-1); for (const [f, cut] of TIP.round) add(curve + TIP.long * f, xb + Math.cos(BEND.to) * TIP.long * f, yb + Math.sin(BEND.to) * TIP.long * f, cut);

const type = process.argv[2], R = TYPES[type]; if (!R) throw new Error(`Which one? ${Object.keys(TYPES).join(', ')}`);
const shape = open(R.of), { j, views } = shape, meta = json('meta.json'), old = meta[R.of], count = [0, 0, 0], lists = new Map(), dot = ([u, v]) => [u / old.w, v / old.h];
for (const node of j.nodes) {
  const ix = j.accessors[j.meshes[node.mesh].primitives[0].indices], level = Number(node.name.at(-1)); lists.set(ix, triangles(views, ix));
  if (!node.name.startsWith('body')) { count[level] += ix.count / 3; continue; }
  const body = corners(views, j, node, lists.get(ix)); trim(body, x0); tips(body, level, stations, PAINTED, (_, kind) => dot(kind === 'top' || kind === 'under' ? GREY : FIN), WING); count[level] += store(shape, node, body, lists);
}
const kb = write(shape, lists, type, R.name, R.notice);

// What the other files say about it.
const round = (v) => Math.round(v * 1e3) / 1e3, span = Math.round(200 * stations.at(-1)[0]) / 100, put = (name, own) => { const f = new URL(name, folder); writeFileSync(f, line(readFileSync(f, 'utf8'), type, R.of, own)); };
meta[type] = { ...old, span, tri: count, kb, sheet: R.of }; writeFileSync(new URL('meta.json', folder), JSON.stringify(meta));
/** The lamps at the front edge stay there, only the edge has moved: the first one at the end of the wing, the one that flashes a hand further out. */
const lamp = { nav: stations[1], strobe: stations[2] }, lights = json('lights.json'), l = lights.types[R.of];
lights.types[type] = { ...l, lamps: l.lamps.map((q) => { const to = Math.abs(q.p[0]) > x0 && lamp[q.k]; return to ? { ...q, p: [Math.sign(q.p[0]) * round(to[0]), round(to[3]), round(to[1] - 0.02)] } : q; }) }; writeFileSync(new URL('lights.json', folder), JSON.stringify(lights));
put('engines.json', json('engines.json')[R.of]); const wings = json('wings.json')[R.of]; put('wings.json', wings.like ? wings : { like: R.of });
const words = new URL('names.json', folder), rows = readFileSync(words, 'utf8').split('\n').filter((q) => !q.startsWith(`"${type}"`)), same = rows.findIndex((q) => q.startsWith(`"${R.of}"`));
if (same >= 0) { const next = rows.findIndex((q) => q.startsWith('"') && q > `"${type}"`); rows.splice(next < 0 ? rows.length : next, 0, rows[same].replace(R.of, type)); writeFileSync(words, rows.join('\n')); }
console.log(type, 'has a span of', span, 'm, its tips end', (stations.at(-1)[3] - y0).toFixed(2), 'm above the wing, and it has', count.join('/'), 'triangles.');
