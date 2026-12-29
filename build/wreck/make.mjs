// What the game shows of emergencies besides fire: a small set of people and equipment from the full ones in
// assets/people-emergency. Nothing of it is fetched before the first emergency that needs it.
//   NM=<folder with node_modules that has sharp, meshoptimizer and three> node assets/emergency/source/make.mjs
import { copyFileSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { deflateRawSync, inflateRawSync } from 'node:zlib';
import { small } from '../../people-emergency/tools/people/small.mjs';

const full = resolve(import.meta.dirname, '../../people-emergency/data'), out = resolve(import.meta.dirname, '../runtime'); mkdirSync(join(out, 'people'), { recursive: true });

await small({
  looks: 'fire,medic_m,medic_f,officer,cabin_f,pilot,ramp_m,pax_*', props: 'nozzle,medpack,torch,radio,backpack,handbag', pictures: 56, out: join(out, 'people'),
  clips: [
    'walk,walk~2,walk~f,walk~hurry,run,run~f,flee,flee~2,flee~f,jog,jog~f,limp,limp~f,walk_cough,walk_search,walk_push,push_stand,stairs_down,slide,slide_arms,land',
    'sit_knees,sit_head,sit_back,wait,wait_look,phone,photo,cold,shock,cough,talk,idle',
    'hose,hose_walk,radio,point,wave_on,this_way,look_down,kneel_treat,kneel_talk,comfort',
    'lie_hurt,lie_side,lie_curled,lie_neat,still_back,still_front,still_side',
    'sit_chair,rise_chair,shuffle_turn,sit_edge,legs_up,lie_raised,rail_down,help_rise,help_turn,help_sit,help_lay,blanket_off,lift_legs,bed_down,bed_up,stand_two',
  ].join(','),
});

/** Slides, hoses and tape need no shapes: js/gear draws them by itself. */
const KINDS = ['stretcher', 'aisle_chair', 'blanket_lap', 'blanket_fold', 'med_bag', 'cone', 'light_tower', 'tent', 'tape_post', 'blanket_drop', 'cover_a', 'cover_b', 'cover_c', 'backpack', 'handbag', 'shoes', 'case_cabin', 'case_medium', 'case_large', 'case_soft', 'case_open', 'duffel', 'clothes_a', 'clothes_b'];
const gear = JSON.parse(readFileSync(join(full, 'gear.json'), 'utf8')), bin = inflateRawSync(Buffer.from(gear.bin, 'base64')), parts = []; let at = 0;
const keep = ([from, size]) => { const now = [at, size]; parts.push(bin.subarray(from, from + size)); at += size; return now; };
// Without the finest shape of each, for the same reason as with the people: the next one takes its place.
const coarse = (lods) => { const l = lods.slice(1).map((x) => ({ ...x, vb: keep(x.vb), ib: keep(x.ib) })); return [l[0], ...l]; };
const kinds = Object.fromEntries(KINDS.map((k) => { const x = gear.kinds[k]; if (!x) throw new Error(`no equipment called ${k}`); return [k, { ...x, states: Object.fromEntries(Object.entries(x.states).map(([n, s]) => [n, { ...s, lods: coarse(s.lods) }])) }]; }));
writeFileSync(join(out, 'gear.json'), JSON.stringify({ ...gear, kinds, bin: deflateRawSync(Buffer.concat(parts), { level: 9 }).toString('base64') }));
for (const f of ['gear.webp', 'gear-surface.webp']) copyFileSync(join(full, f), join(out, f));

/** The broken aircraft, again without the finest shape of each piece that has another one. */
// Like every aircraft, it says itself where it comes from and what anybody may do with it.
const { notice: of } = JSON.parse(readFileSync(resolve(import.meta.dirname, '../../aircraft/b738/model.json'), 'utf8')), notice = [
  ['Boeing 737-800, for', 'A broken Boeing 737-800, for'], [/colours of Alaska.*?drawn by/, 'white paint drawn by'],
  [/turned into glTF.*?laid out again\./, 'cut open, bent, burnt and broken into parts, with rows of seats inside, wings and engines drawn again.'],
  ['This file and the pictures beside it', 'This file and wreck.webp'],
].reduce((s, [a, b]) => { if (s.search(a) < 0) throw new Error('The notice of the 737-800 has changed'); return s.replace(a, b); }, of);
const wreck = JSON.parse(readFileSync(join(full, 'wreck.json'), 'utf8')), raw = Buffer.from(wreck.bin, 'base64'), bits = [], had = new Map(); let end = 0;
const cut = (from, size) => { const k = `${from} ${size}`; if (!had.has(k)) { had.set(k, end); bits.push(raw.subarray(from, from + size), Buffer.alloc(-size & 3)); end += size + (-size & 3); } return had.get(k); };
for (const x of Object.values(wreck.pieces)) x.lod = [x.lod[1] ?? x.lod[0], ...x.lod.slice(1)].map((l) => l && { ...l, v: cut(l.v, l.vl), i: cut(l.i, l.il) });
writeFileSync(join(out, 'wreck.json'), JSON.stringify({ notice, ...wreck, bin: Buffer.concat(bits).toString('base64') })); copyFileSync(join(full, 'wreck.webp'), join(out, 'wreck.webp'));
for (const f of ['people/people.json', 'people/people.webp', 'people/clips.json', 'gear.json', 'gear.webp', 'gear-surface.webp', 'wreck.json', 'wreck.webp']) console.log(f, Math.round(statSync(join(out, f)).size / 1024), 'KB');
