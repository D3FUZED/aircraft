# rules.py <game folder>: the CRJ900 and CRJ1000 in the rules. Run once on a fresh main
import sys,re
R=sys.argv[1]+'/'
def ed(f,*pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
s=open(R+'src/sim/airport/aircraft.ts').read()
s=re.sub(r"  CRJ9: \{ doorFront.*\n","",s)
s=re.sub(r"  CRJX: \{ doorFront.*\n","  CRJX: { doorFront: [16.18, 1.73], serviceFront: [16.06, 1.76], holdFront: [9.18, 1.31], holdRear: [-8.14, 2.31] },\n",s)
open(R+'src/sim/airport/aircraft.ts','w').write(s)
ed('src/sim/airport/aircraft.ts',
("  L410: { nose: 5.9, tail: 8.5, half: 10, spots: { doorFront: [-1.96, 0.96, 0.98], holdFront: [4.48, -0.72, 1.49], fuel: [-0.33, -1.55, 1.1] } },\n",
"""  L410: { nose: 5.9, tail: 8.5, half: 10, spots: { doorFront: [-1.96, 0.96, 0.98], holdFront: [4.48, -0.72, 1.49], fuel: [-0.33, -1.55, 1.1] } },
  // One door for passengers, with steps in it, and one for the galley across from it. All its holds open on the left: bags go in at the back, below the engine. Its fuel goes in where the front
  // edge of the right wing meets the body, waste comes out behind that wing, and water goes in at the front on the right. The makers say on which side each of them is, not exactly where.
  CRJ9: { nose: 19.4, tail: 16.8, half: 12.45, spots: {
    doorFront: [14.69, 1.3, 1.73], serviceFront: [14.57, -1.3, 1.76], holdFront: [9.04, 0.7, 1.3], holdRear: [-6.92, 1.15, 2.3], fuel: [3.5, -1.6, 1.5], water: [13.3, -0.95, 1.4], waste: [-3.9, -1.1, 1.45] } },
"""),
("['E295', 'E295'], ['CRJ', 'E75L']","['E295', 'E295'], ['CRJ', 'CRJ9']"),
("  B742: [[11.7, 2.8, 10.7, 1.85], [20.85, -6.6, 1.9, 1.85]], B744: [[11.7, 2.8, 10.7, 1.85], [20.85, -6.6, 1.9, 1.85]],\n};",
 "  B742: [[11.7, 2.8, 10.7, 1.85], [20.85, -6.6, 1.9, 1.85]], B744: [[11.7, 2.8, 10.7, 1.85], [20.85, -6.6, 1.9, 1.85]],\n  // Beside the tail, and high enough for a belt loader below them.\n  CRJ9: [[2.28, -10.33, -6.43, 0.76]], CRJX: [[2.28, -11.5, -7.6, 0.76]],\n};"),
("  row('CRJ9', 'CRJ900', 'C', 'M', 36.4, 24.9, 17.3, 3.0, 76, 71, 74),\n  row('CRJX', 'CRJ1000', 'C', 'M', 39.1, 26.2, 18.8, 3.0, 100, 72, 75),\n",
 "  { ...row('CRJ9', 'CRJ900', 'C', 'M', 36.2, 24.9, 17.3, 2.1, 76, 71, 74), steps: true, tall: true },\n  { ...row('CRJX', 'CRJ1000', 'C', 'M', 39.1, 26.2, 18.8, 2.1, 100, 72, 75), steps: true, tall: true },\n"),
("/** Is its large cargo door behind the wing?",
"""/** Do its bags go in ahead of the wing? On such a small one the passengers' door is behind the wing, and its nose is short. */
export const bagsAhead = (t: Pick<AircraftType, 'spots'>): boolean => ((t.spots.holdRear ?? t.spots.holdFront)?.[0] ?? 0) > 0;
/** Can a jet bridge go down to its door? Not to one that is hardly a metre up. */
export const bridged = (t: Pick<AircraftType, 'spots'>): boolean => (t.spots.doorFront?.[2] ?? 0) > LOWEST;
/** Metres above the ground. The door of a CRJ is 1.73 m up and jet bridges reach it, those of the ATR 72 and the L-410 are below 1 m. */
const LOWEST = 1.5;
/** Is its large cargo door behind the wing?"""),
)
ed('src/sim/airport/stands.ts',
("import { aircraft, type AircraftType } from './aircraft.ts';","import { aircraft, bridged, type AircraftType } from './aircraft.ts';"),
("  if (t.steps && s.bridges) return false;","  if (t.steps && s.bridges && !bridged(t)) return false;"))
ed('src/sim/ground/fittings.ts',
("=> roundWing(t) && !(t.wide","=> !!t.spots.doorRear && roundWing(t) && !(t.wide"),)
ed('src/sim/vehicles/berths.ts',
("import { doorBehind, ENGINE,","import { bagsAhead, doorBehind, ENGINE,"),
("!(d.kind === 'bags' && t.steps && straightBehind","!(d.kind === 'bags' && bagsAhead(t) && straightBehind"),
("    if (belt && t.steps) {","    if (belt && bagsAhead(t)) {"),
("[...(turns && !t.steps ? [d, tip, front]","[...(turns && !bagsAhead(t) ? [d, tip, front]"),
("['cater', 'serviceRear'], ['fuel', 'fuel'], ['clean',","['cater', t.spots.serviceRear ? 'serviceRear' : 'serviceFront'], ['fuel', 'fuel'], ['clean',"),
)
ed('src/sim/vehicles/docks.ts',
("import { doorBehind, doorMoved,","import { bagsAhead, doorBehind, doorMoved,"),
("  // The two below have a high wing and steps in their own door, on the left behind the wing.","  // The next two have a high wing and steps in their own door, on the left behind the wing."),
("fuel: [10.08, -6.23, -155], fuelFrom: [16.15, -4.07, 180] },\n","""fuel: [10.08, -6.23, -155], fuelFrom: [16.15, -4.07, 180] },
  // The catering truck and the water truck stand side by side ahead of the right wing, so whoever brings fuel stays further out, in line with the wing tip. The cleaners' van is behind the front door, because there is no other. `stairs` is where some would stand there.
  CRJ9: { belt: [-6.92, 4.97, -90], bags: [-14.5, 10.6, 180], caterFront: [14.37, -5.7, 90], stairs: [14.69, 5, -90], clean: [8, 6.4, 0], hydrant: [4.5, -12, 180], waste: [-4.3, -5.6, -90], water: [11.2, -4.6, 90], tug: [25.2, 0, 180], fuel: [6.6, -12.5, 180], fuelFrom: [12.6, -12.5, 180] },
"""),
("  if ((kind === 'cater' || kind === 'caterTall') ? !m.caterRear :","  const meals = m.caterRear ?? m.caterFront;\n  if ((kind === 'cater' || kind === 'caterTall') ? !meals :"),
(": atDoor(m.caterRear!, 'serviceRear');",": atDoor(meals!, 'serviceRear');"),
("y: t.steps ? t.half + 2.2 : stairs().y + 8","y: door[0] < 0 ? t.half + 2.2 : stairs().y + 8"),
("if (kind === 'bags' && !t.wide && !t.steps && spot","if (kind === 'bags' && !t.wide && !bagsAhead(t) && spot"),
("  // Beside the short tail of an aircraft with its own steps there is less room","  // Beside the short tail of a small one there is less room"),
("back && kind === 'waste' && t.steps ? 4","back && kind === 'waste' && bagsAhead(t) ? 4"),
("(t.steps ? -0.43 * t.half : t.spots.fuel![1])","(t.spots.fuel![1] > -2 ? -0.43 * t.half : t.spots.fuel![1])"),
)
ed('tools/docks.ts',
("/** A turboprop has its doors the other way round, and the last one is loaded through its tail. */\nconst OTHER = /^(AT7|IL76|C208|L410)/;","/** Turboprops have their doors the other way round, the Il-76 is loaded through its tail, and a CRJ has no doors at the back. */\nconst OTHER = /^(AT7|IL76|C208|L410|CRJ)/;"),
)
s=open(R+'tools/docks.ts').read()
s=s.replace("const swap = (file: string, begin: string, rows: string): void =>","const swap = (file: string, begin: string, rows: string, hand = byHand): void =>").replace("rows + kept(s.slice(a, b), byHand)","rows + kept(s.slice(a, b), hand)").replace(".join(', ')} },\\n`; }).join(''));\n}",".join(', ')} },\\n`; }).join(''), all.filter((t) => OTHER.test(t.id)).map((t) => t.id));\n}")
open(R+'tools/docks.ts','w').write(s)
