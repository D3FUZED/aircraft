// Where can a type stop so that everybody gets to it? node sweep.ts <airport> <type> <stand> <short...>
const R = '/PATH/TO/GAME/';
const { aircraft, loadAirport, loadSchedule, Match } = await import(R + 'src/sim/index.ts');
const { lostAtStand, throughBays, testSetup } = await import(R + 'src/sim/testing.ts');
const { filesOf, readJson } = await import(R + 'tools/airport/files.ts');
const [id, type, stand, ...at] = process.argv.slice(2), f = filesOf(id!), w = readJson<any>(f.schedule);
for (const x of at) {
  const a = readJson<any>(f.airport), s = a.stands.find((s: any) => s.id === stand); s.short = { ...s.short, [type!]: +x };
  const { sim } = new Match({ build: 'tool', airport: loadAirport(a), schedule: loadSchedule(w), aircraft } as any, testSetup({ airport: f.id, mode: { kind: 'shift', minutes: 30 }, flights: [] } as any));
  console.log(stand, type, x, 'nose wheel at', (+x + 2.1).toFixed(2), [...lostAtStand(sim, stand, type), ...throughBays(sim, stand, type)].join(', ') || 'fine');
}
