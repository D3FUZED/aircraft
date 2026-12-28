// What the vehicles do at a CRJ900, written from what they do at an ATR 72 and at the rear hold of a 767, whose sill is as high as that of its main hold.
//   node docking.ts <game folder>
// The places are those of the rules, so change them there (src/sim/vehicles/docks.ts, src/sim/airport/aircraft.ts) and run this again. `skin`: metres from the middle to the skin at the
// sill of its front door, and a little more, because the body gets wider above that.
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
const game = resolve(process.argv[2]!), { aircraft, dockFor } = await import(`${game}/src/sim/index.ts`), docking = `${game}/assets/ramp-vehicles/runtime/docking`;
type Job = Record<string, any> & { vehicle: string };
const t = aircraft.get('CRJ9')!, r = (v: number, n = 3): number => Math.round(v * 10 ** n) / 10 ** n + 0, skin = 1.25;
const place = (p: { x: number; y: number; h: number }) => ({ right: r(-p.y), aft: r(t.nose - p.x), turn: r((p.h * 180) / Math.PI, 2) });
const point = ([ahead, left, up]: readonly number[]) => ({ right: r(-left!), up, aft: r(t.nose - ahead!) });
const JOBS: Record<string, [kind: string, spot: string, panel?: string]> = {
  belt_loader: ['belt', 'holdRear'], bag_tug: ['bags', 'holdRear'], catering_nb: ['cater', 'serviceFront'], cleaning_van: ['clean', 'doorFront'], fuel_hydrant: ['hydrant', 'fuel', 'fuel'], lavatory: ['waste', 'waste', 'waste'], water: ['water', 'water', 'water'], tug: ['tug', 'nose'], fuel_tanker: ['fuel', 'fuel', 'fuel'],
  belt_low: ['belt', 'holdRear'], tractor_sherpa: ['bags', 'holdRear'], catering_kcs: ['cater', 'serviceFront'], van_low: ['clean', 'doorFront'], hydrant_daf: ['hydrant', 'fuel', 'fuel'], water_klm: ['water', 'water', 'water'],
};
for (const dir of ['', 'ams/']) {
  const read = (f: string): { jobs: Job[] } & Record<string, any> => JSON.parse(readFileSync(`${docking}/${dir}${f}.json`, 'utf8')), small = read('at76'), large = read('b763');
  const jobs = small.jobs.map((was): Job => {
    const [kind, spot, panel] = JOBS[was.vehicle]!, belt = kind === 'belt', { in: _, out: __, carts: ___, not_with: ____, ...job } = structuredClone(belt ? large.jobs.find((j) => j.vehicle === was.vehicle)! : was), d = dockFor(t, kind, spot)!;
    const at = place(d.at); if (kind === 'bags') return { ...job, at };
    // It has two doors in front and three holds, all on the left: the middle one stays shut.
    const out: Job = { ...job, at, ...(kind === 'tug' ? { bar: { ...job.bar, aft: r(at.aft + was.bar.aft - was.at.aft) } } : { brake_stop: place(d.from) }) };
    if (belt) Object.assign(out, { door_name: 'AFT', door: { ...job.door, name: 'C2', index: 3, secs: 6 } });
    if (kind === 'cater') out.door_name = 'R1';
    // The hoses end where its panel is. The first one goes there, a second one beside it.
    if (panel) { const p = point(t.spots[panel]!), up = job.panel; out.panel = p; out.hoses = job.hoses.map((h: any) => (h.to ? { ...h, to: { right: r(p.right + h.to.right - up.right), up: r(p.up! + h.to.up - up.up), aft: r(p.aft + h.to.aft - up.aft) } } : h)); }
    return out;
  });
  const [ahead, , sill] = t.spots.doorFront!, file = { aircraft: 'crj9', about: small.about.replace(/ in and out:.*/, ''), length: r(t.nose + t.tail, 2), span: r(t.half * 2, 2), nose_axle: r(t.nose - t.gear), main_axle: t.nose, ...(dir ? {} : { bridge_doors: [{ name: 'L1', index: 0, secs: 7, right: -skin, aft: r(t.nose - ahead), turn: 90, sill, touch: { canopy: 1, level: 1 } }] }), jobs };
  writeFileSync(`${docking}/${dir}crj9.json`, JSON.stringify(file)); console.log(dir || 'usual', jobs.map((j) => `${j.vehicle} ${j.at.right},${j.at.aft},${j.at.turn}`).join(' | '));
}
