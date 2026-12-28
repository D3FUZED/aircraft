import { writeFileSync } from 'node:fs';
const R = '/PATH/TO/GAME/';
const { aircraft, loadAirport, loadSchedule, Match } = await import(R + 'src/sim/index.ts');
const B = await import(R + 'src/sim/vehicles/berths.ts');
const { parkedAt } = await import(R + 'src/sim/airport/stands.ts');
const { testSetup } = await import(R + 'src/sim/testing.ts');
const { filesOf, readJson } = await import(R + 'tools/airport/files.ts');
const { laneOf } = await import(R + 'src/sim/vehicles/lanes.ts').catch(() => ({}));
const [id, type, kind, tr = '0', ...stands] = process.argv.slice(2), f = filesOf(id!), a = readJson<any>(f.airport), w = readJson<any>(f.schedule);
const { sim } = new Match({ build: 'tool', airport: loadAirport(a), schedule: loadSchedule(w), aircraft } as any, testSetup({ airport: f.id, mode: { kind: 'shift', minutes: 30 }, flights: [] } as any));
const col: Record<string, string> = { solid: '#c44', walls: '#333', barred: '#fa0', closed: '#f0f', soft: '#8c8', light: '#ff9', open: 'none' };
for (const st of stands) {
  const s = sim.airport.stands.get(st)!, t = aircraft.get(type!)!, p = parkedAt(s, t), docks = B.docksAt(sim, st, type), d = docks.find((x: any) => x.kind === kind);
  const c = Math.cos(p.h), n = Math.sin(p.h), see = ([x, y]: any): string => { const dx = x - p.x, dy = y - p.y; return `${(-(dy * c - dx * n) * 10 + 500).toFixed(1)},${(-(dx * c + dy * n) * 10 + 500).toFixed(1)}`; };
  const parts = B.berthAtStand(sim, st, type, d).parts(+tr, null, null);
  let o = `<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" style="background:#fff">`;
  for (const [k, ring] of parts) o += `<polygon points="${ring.map(see).join(' ')}" fill="${col[k] ?? '#0ff'}" fill-opacity=".35" stroke="${col[k] ?? '#0ff'}"><title>${k}</title></polygon>`;
  for (const e of sim.airport.roadEdges.values()) { const l = e.line.pts ?? e.line; o += `<polyline points="${l.map(see).join(' ')}" fill="none" stroke="#00f" stroke-dasharray="6 4"/>`; }
  for (const k of docks) { const q = B.corners(B.rect(sim, k.kind, { x: 0, y: 0, h: 0 })); const m = (z: any) => { const cc = Math.cos(z.h), ss = Math.sin(z.h); return B.corners(B.rect(sim, k.kind, { x: p.x + c * z.x - n * z.y, y: p.y + n * z.x + c * z.y, h: p.h + z.h })).map(see).join(' '); }; o += `<polygon points="${m(k.at)}" fill="#08f" fill-opacity=".5" stroke="#04a"/><polygon points="${m(k.from)}" fill="none" stroke="#04a" stroke-dasharray="3 3"/><text font-size="13" x="${-k.at.y * 10 + 480}" y="${-k.at.x * 10 + 500}">${k.kind}</text>`; }
  o += `<text x="10" y="20">${st} ${type} ${kind} level ${tr}</text></svg>`;
  writeFileSync(`${process.env.OUT}/${st}-${type}.svg`, o);
}
