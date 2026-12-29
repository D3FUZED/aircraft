# The modelling kit

Python tools (bpy, numpy, scipy, pillow) that build a whole business jet from numbers: shape, movements, white picture, lamps and the rows for the game. `dev/own-jets/HOW.txt` says how to put it in place.

**Axes everywhere, the same as in the dossiers:** x metres behind the nose tip, y metres to the left, z metres above the ground. Degrees for angles, metres for all else. Make the left side; `sd` is 1 for left and -1 for right, and `side(p, sd)` mirrors a place. (`ingame.py` turns places into the game's axes, `Model.write` into FlightGear's.)

## The tools
**`dossier.py`: numbers in**
- `D = Dossier('f2th')`; `D('overall.length')` one measure; `D.rows('engines.pod', 'x', 'hw', 'hh', 'y', 'z')` a table with columns by name, whatever that dossier calls them; `D.note('body.stations')` the remark beside it.
- `belly(D)`: the rows and the section for `Fairing`. All else is taken with `D.raw(...)`.

**`core.py`: curves and parts**
- `curve('0:1.2 3:1.5')` a smooth line that never swings past its points; `straight(...)`; most tools take such a text, a list of pairs or a number.
- `part = M.part; o = part('aerials')`: an object by name. `o.tri, o.quad, o.fan, o.poly` add faces; give `out=` (a direction) and they face the right way by themselves.
- `grid` a sheet from rows of points, `lathe` a turned part, `tube` along a path, `box`, `slab` a plate with thickness, `disc`, `cdt` a net with given edges in it.
- Outlines: `rounded(x0, x1, z0, z1, r)`, `corners(L, r)` rounds any outline, `arc`, `grow(L, d)`, `dense(L, step)`.

**`loft.py`: round bodies**
- `Loft(top, bottom, half, widest, up, low, ...)`: a skin through sections. `up` and `low` say how square it is above and below its widest place: 2 is an ellipse. `round0=True` for a nose.
- `Fairing(rows, form, soft)`: the belly under the wing. `form` is its section, also a hollow one that sweeps out over the wing (Phenom); `soft` how far it melts into the body. When it prints that it folds back at the first or last of its rows, that end is too narrow for its section: harmless, but look at it from below. In the middle it is a fault.
- On the skin: `B.zy([(x, z)...])` an outline drawn from the side, `B.yu` from below, `B.yo` from above; `B.on(x, z, sd)` a place and its direction; `B.z_top(x)`, `B.z_low(x)`.

**`skin.py`: the body's net with real edges**
- `S = Skin(B)`; `S.cut(name, outline, part, look, sides, seal=.03, frame=.03)` cuts a door, a window, a well (`part=None`) or only an edge; the first cut that covers a place has it. `S.ring(x)` a joint all round, `S.line(L)` any other edge.
- `S.root(WING)`, for wing, pylons and ventral fins: a clean edge where they come out, nothing inside.
- `out = S.build(part)`; `out[name][sd]` is each outline as points, for `lining` (inside of a door), `jamb` (edge of the opening), `well`.
- `Skin(B, n=16, tol=.005)`: `n` corners from crown to keel on one side. It spends more at nose, tail and fairing by itself.

**`surface.py`: wing, tail, fins, pylons**
- `ribs([(y, x front, z front, x back, z back)...], thickness)`; `Surface(rows, bends={2: .4})`: that rib becomes a soft bend of .4 m to both sides, for winglets of any size and raked tips. Aerofoil sections, twist and kinks come with the ribs.
- `.build(part, name, (upper place, lower place), sd, edge=.08, edge_look='metal'|'rubber', edge_to=(from, to), body=B)`: the front edge is shape and not paint; the root follows the skin; `tip='round'|'flat'`. For a fin: `ribs(..., axis=2)` and `up=Y`.
- `WING.at(k, y)`, `.P(q, k, top)`, `.on(x, y, top)`: places on it. `track(...)` covers of flap tracks, `dorsal(...)` the ridge before the fin. A bullet is a small `Loft`.
- Flaps, ailerons and spoilers are lines in the picture; the game cuts them (`Page.flaps`, `Page.spoilers`).

**`engine.py`**
- `L = pod(rows)`; `Engine(part, L, name, sd, lean=…)`, then in a chain `.cover(x, bands=)`, `.lip(back, deep, throat)`, `.duct(rows, fan=, cut=, blades, rpm)`, `.nozzle`, `.core`, `.cone`, `.mixer`. `pylon(part, PYL, B, L, sd=)`.
- `.duct` with rows of five numbers bends: the S-duct of the Falcon 900, with `inside=B` so that its lower half goes into the body.
- `facts([engine], mid, reverse)`: the row for `engines.json`, with `sleeve` or `doors`.

**`gear.py`**
- `wheel(...)` with the corners you want (24 to 28; use `ROUND=whole`), `oleo`, `links`, `fork`, `trailing` (Citation, Falcon, Phenom), `hose`; two wheels are two calls.
- `well(part, outline, ceiling)`: dark, with walls that lean inwards. `telescope(M, name, top, low, leg)`: a stay that stays on its leg in every position.

**`small.py`**: `blade, pad, dome, pitot, vane, wiper, lamp, glass_cover, wicks, handle, step`, and `stairs(M, 'L1', ...)`: steps drawn as they stand when the door is open, put back into the shut door. A drain mast is a `blade`.

**`model.py`**: names, movements, files
- `M.turn(parts, 'door/L1', [(0, 0), (1, 95)], a, b, tip, to)` turns round the line a to b; `tip` and `to`: which place sets off where, so that left and right need no signs. `M.slide(...)`. Doors: 0 shut, 1 open. Gear, `'gear/0'` nose, `'gear/1'` left, `'gear/2'` right: **0 up, 1 down**; parts are made with the gear down and the doors shut. The movement that is written first is the outermost.
- Names decide: `doorL1…` moves with that door, `gear…` and `wheel…` go away with the gear, `geardoor…` are its doors, all else is body.
- `M.place('wingLt', 60)` asks for pixels, `M.layout()` lays the picture out, `M.write('.')`, `M.config('.', doors, (length, span))` the settings and `doorspec.json`.

**`paint_kit.py`**: the white picture, in metres
- `p = Painter(M)`; `p['bodyL'].line(p.on_body(S, B.zy(L), 1), .01, LINE)`; `.fill, .ring, .dot, .rivets`; `on_wing`, `on_fin`. Joints .01, seals .03 to .04.
- Metal, dull metal, glass and rubber aren't painted: they get their colour from a small second picture with a light sky above and a dark ground below.
- Places: `bodyL/R`, `finL/R`, `engLo/Li/Ro/Ri`, `wingLt/Lb/Rt/Rb`, `tail…`. No text goes in: `text` stops.

**`look.py`**: `picture(M, Cam(eye, aim, fov), 'a.png')`, with `state={'gear': 0, 'door': 1}`, `clay=True` (the best way to see dents), `paint=folder`, `back='red'` (what shows its back). `around(M, '3/4')`, `sheet([...], out)`. `wrong(M)` lists parts that show their back from outside: a hole, a turned sheet or a ceiling that comes through. `holes(M)` open edges.

**`ingame.py`**: `G = Page(M)`; `G.lamp(kind, place, direction, degrees, colour, pair)` finds the skin and says so when there is none; `G.lamps(file, T, fin_foot)`; `G.flaps`, `G.spoilers`, `G.windows`, `G.spot(p)` for `facts.json`; `row(file, T, value)` writes a line into `engines.json`, `wings.json` or `windows.json`.

## Watch out
- `dev/<type>/shape.py` takes seconds, and `look.py` makes a picture of what it built without a browser. Look often, from all sides, also from below.
- The nearest shape may have about 18,000 triangles. A type with many parts has to save: wheels with fewer corners, `n=14` for the skin, fewer `cols` in wings.
- The name of the folder in `dev/` is the name of the type.
- Read what the tools print. They tell when a wing starts outside the body, a fairing folds, a duct ends inside the fan's cut, a lamp finds no skin or a movement finds no part.
- A wing's first rib must lie well inside the body (y about .3), or `root` can't cut.
- A well's ceiling: 7 cm under the upper skin at least. `wrong(M)` finds one that comes through.
- Steps that lie inside the shut door must stay behind its skin: look with `wrong(M, {'door': 0})`.
- `import bpy` comes before `mathutils`. `core.py` does it; import `core` first.
- These axes are left-handed: a cross product points inwards. Use `out=` and `flat_sign`.
