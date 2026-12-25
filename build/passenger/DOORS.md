# Doors: how they are built and how to use them


## Which files
- `../../page/meta.json` (same as `../../page-next/meta.json`): the finished doors, per type. This is what a page or the game reads.
- `../../page/kit.js`: draws them. `doorNames(moves)`, `doorSeconds(moves, name)`, `partMatrix(part, value)` are exported.
- `finish.py` + `doorspec.json`: make them. All numbers a person may want to change (gap, angle, seconds, hinge) are in `doorspec.json` (its keys `thin` and `keep` are not about doors, see README, Changes): `default` per kind, then per type (`like` copies another type), `all` for every door of a kind, `doors` for one door.
- `dev/fin.sh <types>`: runs `finish.py`, builds the three detail levels, copies to the page. `finish.py` works from `full/<type>/orig`, which is in `arrays.tgz` (unpack inside `full/`), so doors can be changed without building the aircraft again.
- `../../doors-research.md`: how each real door moves, stage by stage, with source links and what is not sure.

## Format of a moving part (`moves` in meta.json)
`{name, ch, steps, door?, arm?, lin?, secs?, hide?}`
- `steps`: list, first one outermost. `k: 'r'` turns about axis `a` through point `c` (degrees), `k: 't'` slides along `a` (metres). `v` is a list of `[value 0..1, amount]`, straight lines between.
- `ch`: L, R, C (hold doors, also those on the left side) or G (landing gear: 0 down, 1 up).
- `door: 'L1'`: this part belongs to that door and follows its value (hinge arm, struts, guide). `arm: 1`: only drawn close up.
- `lin: 1`: the steps already hold the real pace, so raise the value evenly from 0 to 1 over `secs` seconds. Do not ease it again.
- `secs`: real time to open in seconds, on the panel only. Closing takes about the same.
- Coordinates: metres, x right, y up, z to the tail, origin on the ground at mid length.
- Value 0 is not always "no movement": landing gear is stored stretched, and value 0 lifts it to the standing height. Always apply the steps, also for parts that are at rest.
- `doors` in meta.json: `{name, lo, hi, side, kind, way}`. `lo`/`hi` = box of the closed door, `side` 1 right, -1 left.

## How each kind moves (`way`)
| way | types | motion |
|---|---|---|
| `cock` | 737, 757 | front edge goes in, door tilts, swings out through its own hole and turns 180 degrees, rests flat ahead of the doorway, inside facing out |
| `carry` | Airbus, 777, 787, Embraer | lifts a little, moves out on an arm, then forward, stays parallel to the hull, painted side out |
| `ceiling` | 767 | goes in and up into the ceiling, nothing outside |
| `hinge` | hold doors | about the top edge, outward and up on wide bodies and the A320 family; 737 and most bulk doors inward and up |
| `keep` | ATR 72 | stairs fold down |

## Seconds
Only the A350 hold doors have a source. All other times are estimates.

## After an emergency opening
- 737: the cabin doors have no power help. The path and the end position are the same: turned 180 degrees, held by the gust lock ahead of the doorway. Certification asks for fully open within 10 seconds, so play it faster (our estimate: 2 to 3 seconds).
- The slide pack sits on the lower inside half of the door. When the slide goes out it leaves the pack cover, so the cover on the open door is empty and the slide hangs from the door sill. We have no empty cover as a model.
- Airbus, 757, 767, 777, 787: gas pressure helps to open the door, same path and end position as far as we found.
- Hold doors are not part of an evacuation.

## Known flaws
Small dark notch at the 777 and 767 bulk door, a kink at the A380 rear hold door near the wing fairing, A380 middle doors and the A320 family bulk door are only painted, the final angle of several hold doors is partly calculated.
