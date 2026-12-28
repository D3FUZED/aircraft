import { aircraft, loadAirport, loadSchedule, Match } from '/PATH/TO/GAME/src/sim/index.ts';
import { docksAt } from '/PATH/TO/GAME/src/sim/vehicles/berths.ts';
import { testSetup } from '/PATH/TO/GAME/src/sim/testing.ts';
import { filesOf, readJson } from '/PATH/TO/GAME/tools/airport/files.ts';
const [id, type, ...stands] = process.argv.slice(2), f = filesOf(id!), a = readJson<any>(f.airport), w = readJson<any>(f.schedule);
const { sim } = new Match({ build: 'tool', airport: loadAirport(a), schedule: loadSchedule(w), aircraft } as any, testSetup({ airport: f.id, mode: { kind: 'shift', minutes: 30 }, flights: [] } as any));
for (const s of stands) { const st = sim.airport.stands.get(s)!; console.log(s, 'bridges', st.bridges, 'hydrant', st.hydrant, 'size', st.size); for (const d of docksAt(sim, s, type!)) console.log('  ', d.id.padEnd(20), d.at.x.toFixed(2), d.at.y.toFixed(2), (d.at.h * 180 / Math.PI).toFixed(0), 'from', d.from.x.toFixed(1), d.from.y.toFixed(1)); }
