# Painting an airline

One short file, `airlines/<Name>.json`, describes the paint of an airline. `kit.py` puts it on every type, because everything is placed by where it lies on a real aircraft and not by where it is in the picture. The tools read the game's own files only. When to use this, and what comes before and after, is in [the guide for aircraft](../../docs/new-aircraft.md#c-new-colours-on-a-model-that-we-have).

Once: `bash setup.sh` (it needs Python, Node and Playwright with its browser). Run everything from this folder, with `PY=work/venv/bin/python`. What can be made again is in `work/`, and Git leaves that out: photos, finished pictures, fonts, signs from collections.

| Do | Command |
|---|---|
| Get photos to look at | `python3 photos.py work/photos/<Name> list "<registration> (aircraft)"` shows what Wikimedia Commons has in a category, and `python3 photos.py work/photos/<Name> page <address>` gets the photo from one of those pages. Slowly, and it stops when Commons refuses |
| Photos on one sheet | `$PY montage.py work/photos/<Name>/sheet.jpg work/photos/<Name>/[0-9]*.jpg` |
| Look for a drawing | `ls ../../src/client/timetable/logos | grep <CODE>`, `ls work/npm/node_modules/flyt-wingsuit-{logo/logos/full,symbol/logos/symbol} | grep -i <name>`, and `$PY sign.py <out.png> flyt:<name> symbol:<name> game:<CODE>` shows them |
| Paint | `$PY kit.py <Name> [type...]` writes `work/out/<type>/<Name>.webp` |
| All again, after a model changed | `bash setup.sh`, then `$PY kit.py all` |
| A new model | `$PY kit.py test <type>`, then `$PY check.py work/test.jpg test --types <type>`: every part has a colour of its own, so a part that was measured wrongly shows at once |
| Cabin windows that glow at night | `$PY winrow.py <type>` finds the height of the row, then `$PY windows.py <type> <height> [height of the upper deck] put` measures every window and writes them to `windows.json`. On `b77w`, `b789` and `b738` it finds what was measured before within 6 cm, all but two windows of the 777, and one to four dark spots more on each side: compare both sides |
| Put into the game | `node put.ts <Name>`, then the line in `PAINT` that it asks for |
| The registration | Paint none: [the game writes it](#the-registration). `$PY marks.py <type>` finds the place for it, after every new picture |
| Places for nicknames | `$PY names.py [type...]`, see [The paint for nicknames](#the-paint-for-nicknames) |
| Read a colour off a picture of the game | `$PY near.py <type> <Name> 'L1,1;L1,13' '-0.7;0.9'`: at each of these places behind the front door and at each of these heights |
| Judge | `$PY check.py work/photos/<Name>/check.jpg <Name> work/photos/<Name>/2.jpg work/photos/<Name>/5.jpg`: photos on top, both sides of every type under them. `$PY side.py work/<out.png> <type>/<Name>` is larger, with nose and tail close up. `$PY side.py --grid work/<out.png> <type>/Default` puts the numbers of the descriptions over it: behind `L1`, up the body, and `s` and `t` on the fin. Read a place off there instead of guessing it. `$PY side.py --roof work/<out.png> <type>/<Name>` shows it from above and from below, `--round` from all six sides, and `--round --grid` has the places on wings and tailplane too. Of a [small aircraft](#the-small-aircraft) `check.py` shows all six by itself |

## The file

```json
{"on":["a21n","b739"],
 "body":"#ffffff", "fin":"#00387b", "engine":"#00387b", "tip":"#ffffff",
 "shapes":[{"below":[[0,-0.5],[0.15,-0.42],[0.5,-0.24],[1,0]],"color":"#00387b"},
           {"on":"tail","poly":[[-0.6,-0.9],[0.3,0.6],[1.3,1.5],[1.5,-1.2]],"smooth":false,"color":"#00d66c"}],
 "titles":[{"logo":"game:KLM","x":["L1",1.0],"v":0.72,"h":1.05,"color":"#ffffff"}],
 "emblems":[{"logo":"game:KLM","at":[0.5,0.42],"h":0.28}],
 "enginesigns":[{"logo":"game:KLM","x":1.35,"v":0.25,"h":0.62}],
 "types":{"wide":{"titles":[...]},"a320":{"tip":"#cc0000"}}}
```

- **Colours** as the photo shows them in daylight, but clean: whites `#fdfdfd`, not the grey of a cloudy day. Take the airline's own colour where the drawing has it. `body`, `fin`, `engine`, `tip` (the upright ends of the wings), `tipin` (their inner side only).
- **Along the body**: `0` nose to `1` tail, or `["L1",2]`: 2 metres behind the front door. Metres are those of an A320 and grow with wider aircraft. Other starting points: `nose`, `tail`, `L2` (rear door), `wing`, `wing0`, `wing1`, `mid`, `fin` (where the front edge of the fin meets the body), `finend` (where its rear edge does).
- **Up the body** (`shapes`): `-1` underside, `0` the row of windows, `1` the top. The floor of the doors is about `-0.45`.
- **On the fin and the tail** (`"on":"fin"` or `"tail"`, which is fin and body together): `[s,t]`, `s` 0 front edge to 1 rear edge, `t` 0 where the fin meets the body to 1 its top. Below 0 it goes on down the body: the row of windows is near `-0.25`.
- **`shapes`** are painted one over the other, in order. Each has `color` and one of: `below`, `above` (a line from nose to tail), `between` (two lines), `behind`, `before` (a line from top to bottom), `poly` (an outline). `"smooth":false` for straight edges and corners. `alpha` for see-through. Black with `"alpha":-2` is an eraser: it makes what is below it lighter, until the grey outline of a door is gone. `side`: `left` or `right` only. A gradual change: `"color":a,"to":b,"grad":[from,until],"way":"x"` (or `"y"`), and `"to":"none"` fades out. `"xv":true` lets a shape on `tail` use the places of the body.
- **`titles`**: `logo` or `text` (with `font`, `weight`, `italic`, `spacing`, `slant`), `x`, `align` (`front`: `x` is the end nearest to the nose; `back`; `middle`), `v` metres above the row of windows (windows are 0.35 high, so a title above them starts near 0.3), `h` its height in metres, `maxw` its largest share of the length. `"flip":true` mirrors a sign on the right side, for a bird or a globe that faces forward on both. `right:{...}` for what is different on the right side. A sign and words next to each other: `{"row":[{"logo":..,"h":..,"v":..},{"text":..,"h":..,"v":..}],"gap":0.3,"x":..}`: on the right side the order as one reads it stays, as on real aircraft.
- **`emblems`** on the fin: `at` `[s,t]`, `h` its height as a share of the fin's height, `rot`, `"flip":true` when the bird flies forward on both sides, `"on":"tail"` when it runs down over the body.
- **`enginesigns`**: `x` from the front of the cover, `v` above its middle, `h`, all in radii of the engine; `face` `out`, `in` or `both`; `flip`. **`engineshapes`**: `behind`, `before`, `below`, `poly`, same measure. **`tipsigns`**: `side`, `face`, `at` (0 bottom to 1 top), `h` as a share. Level stripes on an upright tip are `shapes` with `"on":"tip"` and `"between":[[[-9,0.5],[9,0.5]],[[-9,0.6],[9,0.6]]]`: only the height counts, 0 below and 1 its top (`HorizonRetro`).
- **`belly`**: what one sees from below, as Emirates has it. `poly` with `[place along the body, metres to the left wing]`, or a sign with `x` its front end, `v` metres to the left wing, `h`. The picture of a model may have only a line for the underside, because it was laid out from the side: then the letters become stripes. `node belly.mjs <type>` gives it room of its own where the picture is empty (say where in `ROOM`, and in `BELOW` of `kit.py`), and `$PY belly.py <type>` copies what every airline has there, so that none looks different. Both once for each model, then `bash setup.sh`. The `a388` has it.
- **`panes`**: `false` paints the cabin windows over, for a freighter on a passenger model. `b77f`, `b74f` and `b48f` have none, so it does nothing there. A list of places, `[[["L1",0.8],["L1",5.55]]]`, does it only from here to there: `UnitedStates` has windows closed that an airline has. **`plates`**: `false` paints over the sign of the engine's maker, for an airline with its own sign there. Only the white `a388` has one (`PLATES` in `kit.py`).
- **`wing`, `tailplane`, `spinner`, `pylon`, `strakes`, `fintop`**: colours of more parts, [on the small aircraft](#the-small-aircraft) only.
- **`over`**: the name of a picture that came with the model, such as `"over":"AlaskaAirlines"`. Then only what this description names is painted, on top of that one: a special livery that keeps the airline's own tail. Paint the old name away first with a shape in the colour that `near.py` reads beside it.
- **`types`**: what is different on one type or group: `small` (every [small aircraft](#the-small-aircraft)), `pilatus` (pc12, pc24), `a32x` (a320, a321, a20n, a21n), `b73x`, `b78`, `b77` (b772, b77w, b77f), `b747` (b74f, b48f), `ejet`, `a33x`, `wide` (the 747s and `b77f` too), `bcs` (both A220s: bcs1, bcs3), `cargo` (every freighter: at7f, b75f, b76f, b77f, b74f, b48f). First the groups in this order, then the type itself, which has the last word. A list there replaces the whole list: repeat every other title or sign in it.
- **`given`**: types whose picture came with the model and is better than ours, such as `["b48f"]` for Cargolux. They stay in `on`. `kit.py <Name>` and `kit.py all` leave them out and say so, and `put.ts` refuses to put ours over them. `kit.py <Name> <type>` still paints one into `work/`, to compare. To replace such a picture, take the type out of `given` first.
- **Drawings**: `game:<CODE>` (the logos of the flight list), `flyt:<file>` (whole logos with the name), `symbol:<file>` (signs only), `file:<file>` in `signs/`. `color` paints all of it in one colour, `recolor` `{"#old":"#new"}` changes one, `part` `[x0,y0,x1,y1]` takes a piece, `erase` `[[x0,y0,x1,y1]]` clears one, `stretch` 1.1 makes it wider.
- **Fonts**: free ones only, `ls work/fonts`, `amiri` and `cairo` for Arabic. For words that no drawing has, such as "Cargo". Never a font of your own computer, and no `<text>` in an SVG: on the next computer it looks different.

## The registration

Every flight has the registration of the aircraft that really flew it (`reg` in `data/schedules/`), and the game writes it on the skin itself (`marks.js` in `assets/aircraft`). So a picture has none. Only where it goes and in what colour is worked out beforehand, for every picture, into `assets/aircraft/marks.json`.

1. **After a new picture or a new shape:** `$PY marks.py <type>...` (half a minute; without a type all of them). It takes the first free spot of `SPOTS`: behind the rear door above the windows, at their height, ahead of that door, below the windows, or over the door. A spot is free where the skin has one colour on both sides and neither the tailplane nor an engine stands before it. It says so when it finds none. Then look at it: `src/client/view/registrations.test.ts` only says that each has a place.
2. **The airline writes it somewhere else,** and that is a part of its look: a line in `marks.own.json`, `"at"` with the name of a spot, and `"color"`. `"on": false` is for an aircraft that has its registration in the picture, such as the three that measure landing systems.
3. **A picture that came with a model and carries one:** look for the letters with `side.py --grid`, write down the boxes, and `$PY bare.py <boxes.json> --try out.jpg` shows both sides before and after. Without `--try` it takes them off for good and notes in `marks.own.json` where they stood, how high and in what colour. Only once for each picture: `bare.json` has the boxes of the 110 that it has been done for.

What went wrong: on twelve types the first spot was behind the tailplane, which is no part of the painted skin, so nobody saw the letters from the side. A faded grey taken from an old picture is too pale on a clean one. And the letters stand level although the skin climbs towards the tail.

## What went wrong before

The first 130 airlines ran into these:

- **Something faces the wrong way.** `flip` needs a drawing that is right with the nose to the LEFT. If the logo looks to the right, put a mirrored copy in `signs/` first. And the two sides can differ in words: Aeroflot has Russian on the left and Latin letters on the right, Royal Air Maroc swaps Arabic and Latin, and Chinese airlines mostly write from the nose to the tail, so on the right the characters stand in reverse order. Use `right`.
- **Dark specks on the roof, or at the end of the tail.** Small aerials and bits of the tail cone count as fin and take its colour. Give `fin` the colour of the body and paint the real fin with a `poly` on `fin` or `tail`.
- **A white strip between fin and body, or a front edge that bends.** Below `t` 0 a point goes straight down. A shape that crosses that line needs a point of its own at `t` 0, and one that ends there should go on to -0.1.
- **Round corners that should be sharp:** `"smooth":false`, with many points where it is a curve.
- **A tail with a pattern** (stripes, a bird, facets) is easiest as one SVG in `signs/`, laid on as an emblem with `"on":"tail"` and `flip`. Gradients work in it.
- **The fin of the model is not as wide as the real one,** most of all on `b77w` where it stands in for a 747 of passengers. Read `s` between the front and rear edge of the fin in the photo, and make the sign smaller until nothing is cut off.
- **Measure from door to door,** not from nose to tail: in a photo the ends are out of proportion. A freighter has no second door in front of the wing. Take the front door and its height there: from sill to top it is 1.2 of our metres on a 777 and 747, and the row of windows is six tenths up from the sill.
- **Signs on engines** fall off the back of the cover on `b38m` and `b788` when `x` is above 2.5, fourteen letters just fit at `h` 0.24, and on `a359` they are cut in half. Both engines of the `b738` share one place in the picture.
- **Signs on wing tips** land beside their middle on some types, and differently on each side, because a few stray points count as tip. Look close up, and use one entry for each side and face, with `dx` in metres: `-0.9` on the outside of `a21n`, `9.9` on the outside right of `b738` and `b739`. A pattern that covers the whole tip is easiest as one very wide drawing. Words along a tip don't work.
- **No name fits on `b739` and `b39m`** 10.5 to 11.1 metres behind the front door, and on `b788` it gets blurry above `v` 0.8.
- **`L1` is the rear edge of the front door, and `L2` the front edge of the rear door.** Measure from those edges, or a name sits half a metre too far back. On `at76`, `L1` is the cargo door.
- **Parts that share a place in the picture.** On `a21n` the main wheels take the colour of the very end of the tail: put a grey shape `behind` `["tail",-0.18]`. On `b738` the front door's handle also shows on the rear door.
- **Words disappear under a sign on the tail,** because `emblems` come after `titles`. Make those words an emblem too, with `text` and `"on":"tail"`.
- **`erase` and `part` measure what is left** after the one before. `recolor` wants the colour exactly as the drawing writes it, `#fc0` and not `#ffcc00`.
- **A flag or cloth in folds** looks flat in plain colours. `signs/UAE-tail-a388.svg` has every ribbon as its own piece with thin bright and dark lines that follow its curve, and gradients where one goes under the next. The same flag needed a second drawing for the 777, because its fin is steeper.
- **An airline whose old and new paint both still fly.** Photos of this year show both. Look at the newest registrations, and at the ones that came out of the paint shop last.
- **An SVG that is cut off or moves.** The kit cuts a drawing to its edges. Two tiny marks in opposite corners, or a rectangle in the colour of the body behind it, keep its size. Flags in arcs have to be `0` or `1`, not `1.00`.
- **A sign that is cut off by its own file.** What lies outside the `viewBox` of an SVG is gone, without a word: China Southern's flower flew without its outer petals on five types. Look at the drawing alone once.
- **A font that is too thin** and has no heavier weight: the same title twice, 0.03 apart.
- **`source-sans-3` and `exo-2` ignore `weight`:** the kit takes the number in their name for it, and what comes out is very bold. Take another font. Mending it would change the five airlines that have one of them.
- **No photo of the very aircraft:** two of one fleet can differ. Germany's first A350 had letters with serifs and white wing tips, the second one plain, thinner letters (Bundes Sans) and tips in the colours of the flag. Newspapers wrote it, the photos of the first one didn't show it. Since June 2024 all three look like the second one, so a photo of 10+03 from before that is out of date.
- **The wrong aircraft in the photos.** A registration is the best tag, but older photos show its former owner. The highest photo number is the newest. Run `photos.py` once at a time for each airline, or its pictures overwrite each other.
- **The picture is older than its description.** After the last change, paint every type again. `check.py` shows an old picture without a word, also when `kit.py` stopped halfway: compare the times of the files.
- **Two at once.** Two runs of `kit.py` for the same airline just after its SVG changed leave a broken `work/cache/img_*.png`, and every later run stops on it. Delete that file, paint one type first and split up the rest.
- **An emblem is painted after every shape.** On `a21n` a drawing that covers the tail therefore covers the grey shape for the wheels too: add a small grey drawing as the last emblem, `"on":"tail"` at `[1.5,-0.15]`, `h` 0.5.
- **A sign or a flag that ends just before the rear edge of the fin** leaves a white hair there. Let the drawing go on past the edge, by a tenth of the fin's width, and move `at` along.
- **Arabic in the wrong hand.** `amiri` is written, `cairo` is drawn with straight lines, as on most aircraft. A long line between two letters is a sign of its own, `ـ`, typed as often as needed: `الإمـــارات`.
- **What the wing shows underneath.** On `a21n` and `a321` a flap under the left wing takes its colour from the lower rear of the body, and on `b772` and `b77w` the wing root takes it from the lower right side behind the wing. Keep those places light, or a patch shows.
- **Letters over a door or an exit.** `check.py` is too small to see it. Look at the front third with `side.py`, on both sides. The room is in the table below.
- **`v` is the middle of a title,** and `h` counts its tails (p, g, y) too. Letters in the roof's curve look flat: `v` plus half of `h` stays below 1.35, on `e175` and `e190` too, where there is the least room.
- **What no paint reaches:** the metal front edge of the fin on the 737s, `b788` and `a359`, the dark line of the rudder on `b772`, `b77w`, `a20n` and `b752`, some strips under the tail cone of wide types, a triangle under the rudder of `c208`, and "BOEING 767" at the rear of `b763`. Compare with `Default.webp` before you try to paint them away.
- **Wheel doors that stay white under a coloured belly.** The kit knows them by their name in the model: "door", "gd", "gear_cover" or "Dr1" (`GD` in `geom.py`). A new model may call them something else. Look with `side.py --roof`, and at the nose wheel from the side.
- **A photo taken at an angle makes things narrower, but not lower.** Compare two things that lie next to each other: is the number as wide as the flag, how much white is between the flag and the line? The American number was nearly twice as wide as the real one, and nobody saw it from the side.
- **What is hidden from the side:** the tailplane covers the lowest quarter of the fin and the rear of the body, the wing the middle of the body. Put nothing there that the idea depends on.

Room for a name, in metres of the A320 behind the front door:

| Type | Next door or exit | Type | Next door or exit |
| --- | --- | --- | --- |
| `a320`, `a20n` | 8, exits over the wing | `a333` | 7.2 to 8.0 |
| `a321` | 7.7 to 8.8 | `a359` | 6.9 to 7.8 |
| `b752` | about 9 | `b772`, `b77w` | 5.9 to 6.6 |
| `a332`, `b788` | 5.1 to 5.9 | `b789`, `b78x` | 7.4 and 9.5 |
| `b77f` | none until the large door, 20.4 | `b74f`, `b48f` | none until the large door, 20.1 and 22.2 |

A longer name goes behind that door, or gets smaller. On `at76` it stands behind the wing, at `["L1",14.6]`: propeller and engine hide the front.

## A government

For a visit, and no airline: `UnitedStates`, `German` and `DubaiAirWing`.

- **Its letters go into `PAINT` and into `GOVERNMENTS`,** both in `looks.ts`. Without the second, three tests ask for an invented airline in its place and for its name in the list of airlines.
- **The website gets its picture through `GOVERNMENTS` too** (`hangar` in `tools/assets.ts`), because a visit is in no timetable.
- **No seal, no coat of arms.** The name of the country, its flag and its lines are enough.
- **`DubaiAirWing` has never been held next to a photo.** Every picture was out of reach. Written down by others: blue lines on A6-MRM and A6-MRS, red ones on A6-HEH, the flag on every tail, and a crest on the engines of A6-HRS, which stays off. Guessed: how wide the lines are and where they run, the letters, both languages on each side, and the size of the flag.
- **The pole of a flag is at the front edge of the fin, on both sides.** So the right side shows its back, mirrored: draw it for a nose to the left and use `flip`. For the Union Flag that is how the government explains it, though many took it for a mistake.
- **A flag that flies over the whole tail** is a plain flag, 60 by 30, cut into short lines. A formula moves every point: across between the front and the rear edge of the fin, down over the fin and the body, with a wave. Let the rear edge swing out below the fin in a curve, or every line has a kink where the fin meets the body.
- **A drawing on an upright wing tip:** `dx`, `at` and `h` of `tipsigns` count from the outermost points of that side and face, stray ones too. So work them out for all four.
- **To look at both sides in the game:** at San Diego the stands without a bridge (1 to 4, 8 and 9) only take freight. `cargo: true` beside `type` puts a passenger aircraft there all the same.

## The freighters 777F, 747-400F and 747-8F

`b77f`, `b74f` and `b48f` have no cabin windows and only the front door, so a name can be as large as on the real aircraft. Martinair on `b74f` and Emirates on `b77f` are good examples to start from.

- **What flies them:** every cargo flight of a B77L is a `b77f`, of a B742 or B744 a `b74f`, of a B748 a `b48f`. Passengers still see `b772` and `b77w`. An airline that has both needs both: the `b772` with its windows and without the word "Cargo", what belongs to the freighter under `types`. Many older descriptions have `panes: false` and "Cargo" for the whole airline, from when `b772` and `b77w` stood in.
- **`0` up the body** is where the windows would be, 1.2 metres above the floor. **`1`** is the top of the body behind the upper deck of a 747. The upper deck goes on to 1.27.
- **The windows of the upper deck** are 0.9 to 1.7 behind `L1`, at `v` 1.4 in a title. A name that starts in front of 1.9 has to end at 1.2 (`v` plus half of `h`).
- **`L2` of a 747** is a door that is only painted, near the tail.
- **The bulge in front of the wing** of a 747 starts about 5 behind `L1`. Letters lower than `v` -1.6 bend there.
- **All four engines of a 747 share one place in the picture.** A sign is on every one of them, on both sides. The pylons stay white.
- **The two upright wing tips of `b74f` share one place, mirrored.** A sign that is the same from both sides looks right, a word is mirrored on one wing. `b77f` and `b48f` have no upright tips: `tip` and `tipsigns` do nothing there.
- **The rear edge of the fin** of a 747 leans far back: its top is 0.41 of the fin's height behind the foot, against 0.24 on an A320. A pattern over the whole tail that is wide enough elsewhere ends too early and leaves a corner in the colour of the body. Make it larger under `b747`.
- **A tail drawing made for a 777** fits the fin of a 747 when it is turned back 5 degrees and made an eighth larger, and runs level again where it meets the body (drawings with `-tail-747` in their name). Without that the front edge cuts its top.
- **The front edge of the fin** of a 747 keeps a hair in the colour of the body at its foot.
- **Look at several registrations.** Old and new paint fly side by side: Emirates' newest 777 freighters have the new flag, its older ones and its passenger 777-200s the old one. National's 747s are white with blue bands or silver with a blue tail, and some of AeroLogic's 777s wear DHL's yellow. Etihad's facets lie differently on every type: read them off that type.
- **Places along the body, from a photo.** A metre near the nose is not as long in the picture as one near the tail. Take four places that the model has too (nose, `L1`, front and rear foot of the fin), find `a`, `b` and `c` in `x = (a z + b) / (c z + 1)`, and every other place comes out within 0.3 metres. Measure heights down from the top of the body, not up from the belly.
- **`v` and `h` of a title go along the skin,** the `v` of a shape goes straight up. A name high on the round of the body needs a larger `h` than the photo seems to show: a fifth more on a 777 just under the roof.
- **The two sides of a 747 differ.** The front door is only on the left, and stripes and names may start a metre further forward on the right (Singapore). Use `side` on a shape and `right` on a title.
- **A `below` that rises out of the belly** starts at -1.3 or lower. The belly bends down to -1 and beyond, so a line that starts at -0.999 colours the doors of the nose wheel and everything in front of it. No picture from the side shows that: look with `side.py --roof`.
- **The doors of the nose wheel take the colour of the belly from top to bottom.** Where a coloured belly ends near them, let the colour of the body go round them, a hand above and a step in front: else a square corner of the door sticks out of the line (Nippon Cargo on `b48f`).
- **Measure a sign against the word next to it,** not against the body: Silk Way's wave was a third too tall for its name, and that shows only with a photo beside it.
- **The picture that came with a model can be old.** Cargolux on `b74f` had a white tail, and ten of the thirteen 747-400s on photos wear a red one. Look at photos of those too before a type goes into `given`.
- **The game looks down on the roof.** A shape that stops at `1` with an upright edge ends there in a straight cut. Let it run into a point at `1`, and beyond that go on to 1.3.
- **A pattern on an upright wing tip:** the drawing is cut to its edges, and its middle lands on the middle of the tip. Work out `dx`, `at` and `h` from the drawing's own edges, and let it go on past the tip. `signs/NCR-tip.svg` and `signs/SIA-tip.svg` show how.
- **One type only:** `node put.ts <Name> b74f` leaves the pictures on the other types as they are.

## The two A220s

On `bcs1` and `bcs3` the inner and the outer side of each engine and of each wing tip have a place of their own in the picture, so a word there reads right on both sides. The fin, the aerials and what holds the engines are pieces of their own in the model, and `APART` in `geom.py` tells the kit so.

- **One metre in a description is 0.88 m on them,** because their body is narrower than that of an A320. A name that was as wide as four windows in the photo gets the same number as on an `a320`.
- **Write one `bcs` block for both.** The longer one has more room behind the front door, and nobody of the nine airlines uses it.
- **`nosedoor`** is the colour of the doors of the nose wheel, for airBaltic's green ones.
- **Measure the windows first, then paint.** After a new model: `windows.py bcs1 4.28 put`, `windows.py bcs3 4.34 put`, delete `work/cache/bcs*`, paint, and `node put.ts <Name> bcs1 bcs3`. Without the types it wants every type of the airline painted again.
- **Who flies whose.** Those of Austrian and Air Serbia are airBaltic's own, in airBaltic's paint, so they have no `bcs` in `on`. See `LENT` in `looks.ts`.

## The small aircraft

`cl60` (Challenger 604, 605 and 650), `e35l` (Legacy 600 and 650), `pc24`, `pc12`, `b190` (Beech 1900), `dh8a` (Dash 8-100 of the Coast Guard), `f2th` (Falcon 2000), `f900` and `f90p` (Falcon 900, with upright ends of the wings and with plain ones), `c56x` (Citation XLS), `c56p` (XLS+), `e55p` (Phenom 300), `b350` (King Air 350) and `da62` (DA62). Their pictures have a place of their own for every part, so the kit knows them by that place (`small.py`) and not by their shape. Paint goes to the very edge of each part. All words above work on them, and there are more, because their owners often paint everything:

| Word | What it colours | Without it |
| --- | --- | --- |
| `wing` | both wings, without the upright ends. A colour, or `{"top":..,"under":..}` | as in the model, light grey or white |
| `tailplane` | the same for the tailplane | as in the model |
| `tip` | the upright ends of the wings. `tipin` their inner side, the one that goes on from the top of the wing | white |
| `pylon` | what holds an engine at the tail: `cl60`, `e35l`, `pc24`, the Falcons, the Citations and `e55p` | the colour of `body` |
| `strakes` | the fins below the tail, and on `b190` also the small wings there and what hangs under the tailplane: `e35l`, `pc24`, `pc12`, `b190`, `c56x`, `c56p`, `e55p`, `b350` | the colour of `body` |
| `fintop` | the long pod where fin and tailplane meet: `e35l`, `pc12`, `b190`, `e55p`, `b350`. On the others it belongs to the fin | the colour of `fin` |
| `spinner` | the cap of the propeller: `pc12`, `b190`, `b350` | polished metal |
| `aerials` | the flat aerials on both sides of the fin: `pc24`, `pc12` | the colour of `fin` |
| `frames` | the wide grey frames of the doors: `pc24`, and `e55p` with the front door and the way out over the right wing. The paint runs over them. On `pc24` a line in this colour stays, on `e55p` nothing: draw the ring of its pattern with a shape, as `DasPrivateJets.json` does | as in the model |
| `plain` | a colour at the foot of the picture that differs between airlines: `{"band":"#b9bcbf"}` for the band round the doors, `finedge` for the front edge of the fin where that wears paint. It works on a type that has a row of that name in `private.json` | as in the model |

**An aircraft in one colour** needs `body`, `fin`, `engine`, `tip`, `wing` and `tailplane`, all six. Pylons, strakes and pod follow by themselves.

**Shapes on wings:** `"on":"wing"`, `"tailplane"` or `"tip"`, with `[s,o]`: `s` 0 front edge to 1 rear edge, `o` 0 at the body to 1 at the end (on a tip 0 is below and 1 its top). `poly`, `between`, `before`, `behind`, `below` and `above` work, `below` meaning nearer to the body. `"face"` is `top` or `under` for wing and tailplane, `out` or `in` for a tip. So an orange end of the tailplane is `{"on":"tailplane","above":[[-1,0.8],[2,0.8]],"smooth":false,"color":"#c4521d"}`. `side` works too. `"on":"strakes"` takes the same shapes as `"on":"tail"`.

**Metres are smaller here,** because a metre in a description grows with the body. Real metres divided by the first number are ours. All places are ours, behind `L1`; heights are along the skin above the row of windows, as `v` counts.

| Type | One of ours is | Nose, tail | Cabin windows | Wing | Engine | `L2` | Top of a window | Top of the body |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `cl60` | 0.68 m | -7.7, 23.0 | -0.2 to 7.6 | 2.9 to 8.5 | 8.6 to 11.8 | 9.1 | 0.30 | 2.5 |
| `e35l` | 0.57 m | -9.2, 36.7 | 3.9 to 17.6 | 10.6 to 17.8 | 20.4 to 27.8 | 23.2 | 0.31 | 2.6 |
| `pc24` | 0.47 m | -10.0, 25.6 | 1.4 to 10.3 | 3.9 to 9.7 | 13.1 to 18.9 | 9.7 | 0.44 | 2.4 |
| `pc12` | 0.43 m | -11.4, 22.4 | 0.0 to 7.3 | 0.2 to 5.1 | in the nose | 5.2 | 0.42 | 2.5 |
| `b190` | 0.36 m | -12.0, 37.7 | 2.9 to 17.9 | 5.5 to 12.6 | 1.6 to 12.1 | 19.6 | 0.58 | 3.7 |
| `dh8a` | 0.68 m | -7.8, 24.5 | 1.8 to 9.1 | 4.4 to 8.2 | 1.7 to 10.8 | 10.7 | 0.26 | 2.6 |
| `f2th` | 0.63 m | -7.4, 24.7 | 1.9 to 8.5 | 5.6 to 11.5 | 13.6 to 19.3 | 11.6 | 0.25 | 2.6 |
| `f900`, `f90p` | 0.63 m | -7.7, 24.5 | 1.6 to 10.6 | 6.0 to 12.1 | 13.1 to 17.9 | 14.8 | 0.28 | 2.6 |
| `c56x`, `c56p` | 0.48 m | -9.8, 23.4 | -0.7 to 7.6 | 3.6 to 9.9 | 8.8 to 13.4 | 11.3 | 0.33 | 2.3 |
| `e55p` | 0.43 m | -11.2, 25.1 | -0.7 to 8.0 | 2.7 to 9.4 | 10.1 to 16.1 | 13.3 | 0.39 | 2.3 |
| `b350` | 0.40 m | -5.0, 30.9 | 4.5 to 13.1 | 5.2 to 11.4 | -0.7 to 11.3 | 14.0 | 0.48 | 2.4 |
| `da62` | 0.30 m | -15.0, 15.3 | none in a row | -6.2 to -0.8 | -9.0 to 0.5 | 4.1 | | 3.6 |

- **`L2` is the front edge of the bag door,** because there is no rear door for people.
- **`b350`** has only one door, behind the wing: that is its `L2`, and its `L1` is a place behind the cockpit. **`da62`** has no door behind the wing: its `L2` is where the cabin ends, and `L1` the rear edge of the pilot's door. Its spinners and the polished edges of its wings share a place in the picture, so `spinner` does nothing there.
- **A title** needs `v` minus half of `h` above the top of a window, and `v` plus half of `h` well below the top of the body. Of `b190` that leaves 0.6 to 3.2, much more than on an airliner.
- **What stays as in the model:** glass and its frames, the lips of the engines, polished or black front edges, exhausts, the black radar on the right wing of `pc12`, everything black on the belly of `dh8a`. The aerials of the body, legs and lamps are plain spots at the foot of the picture. No word reaches them, and a white aerial stays white on a dark roof. The glass of `b350` and `da62` is a piece of its own, and the lightest model draws the panes that the white picture has under it: `UNDER` in `small.py` keeps those. After `put.ts` look into the picture itself: every window has to be dark in it.
- **`dh8a`** has no upright ends, its spinners are dark, and the fairings under its wing stay white. From the side, engines and wheels hide the middle of its body: a name stands behind them, from about 11.
- **`e35l`:** fin and pod share a hand's width of the picture. In two colours the border between them is ragged there, so give both the same, or draw the border with a shape on `fin` a little lower. Its small plates and the covers of its hinges wear what lies beside them. The right winglet has less room in the picture than the left one, so a small sign there is a little blurred.
- **`cl60`:** the pipe for cold air in front of the fin belongs to the fin. The rear of the pylons is grey metal, where the exhaust passes.
- **`f900`, `f90p`:** the housing of the middle engine, from its intake back to the fin, belongs to the body, and the fin begins above it. For one colour from the intake up use a shape on `tail`.
- **`c56x`, `c56p`:** the long hump in front of the fin belongs to the body as well. A description needs both names in `on`, because each has pictures of its own.
- **Falcons and Citations** have their tailplane low on the fin, so the straight edges that `s` counts from are measured above it.
- **`e55p`:** the first window on the left is the one in the front door, as on the Citation XLS. The elevators hang down when the aircraft stands, so look at the tailplane from behind too. The openings with slats at its tail wear the paint and keep only their shade (`GRILLES` in `small.py`), or they shine on a dark aircraft. `side.py` always shows a dark blue net below the belly behind the wing: it hangs in the hold, and in the game nobody sees it while the hold is closed.
- **The pattern that Embraer sells with the Phenom** is on four of the five in `airlines/`, `DasPrivateJets.json`, `Atmospherica.json`, `AlphaAviation.json` and `ElioJet.json`: light above, dark below, one border for all of them. The next one with it needs only its own colours. Start from the file that is closest, and compare the two thin lines above the border: one fills the room between them, one leaves them out.
- **`pc24`:** the rear doors of the wheels take the colour of the body at their height.
- **`pc12`:** the handle of the front door and the plate at its foot are grey in the white picture, and wear the paint (`WORN` in `small.py`). The skin of the body runs up into the fin without an edge. `REACH` in `small.py` says where the kit ends the one and begins the other. For another border give `fin` the colour of `body` and paint with a shape on `tail`.
- **Engines of `b190`, `dh8a`, `b350` and `da62` are flat at their sides,** so a sign goes straight up on them. On `pc12` `engine`, `engineshapes` and `enginesigns` do nothing: its cowling is the front of the body.
- **They stand level, but `e35l`, `pc24` and `e55p` a little nose down.** The kit knows that from `k` in `windows.json`, turns them back before it looks into `PARTS`, and a stripe along the windows runs level with them. A photo of one that rolls may show it otherwise.
- **Lamps in the skin and rows of slots stay as they are.** `BARE` in `small.py` has pieces that never take paint, `SLOTS` rows of dark slots so close together that the kit took them for one window and left the white between them. Both are boxes in the white picture. Look for more of them with a dark paint.
- **Windows below the panes.** On our own shapes a pane is a piece of its own, and the skin below it has the window once more in the white picture. From 300 metres on the skin closes over the panes, and then one sees that. The types in `UNDER` keep it, otherwise the colour of the body ran over it from the edges and tore the windows.
- **An engine sign on both sides** needs `"face":"out"`: the inner side of an engine at the tail lies against the body, and nobody sees a word there.
- **A band or a sign that runs over the fin's high tailplane** is cut there. Look at it from the side and slanted from behind: the tailplane hides the upper third.
- **Metal paint** (silver, champagne) comes out flat, because nothing here shines. Take the shade that the photo shows in the open, not in the sun and not in the hangar.
- **They have no nicknames,** so nothing of them belongs into `Own.json` or `names.json`. Their windows are in `windows.json` already.

**When one of these shapes changes:**

1. `node apart.mjs cl60 e35l pc24 pc12 b190 e55p`. In these a few corners were moved to another place in the picture: the roof and the belly of the Beech shared seven rows, the ends of the Legacy's winglets lay on its belly, and small pieces on all of them could take no paint. A shape that was built anew doesn't have that yet. Running it twice does no harm.
2. `$PY apart.py e35l pc24 pc12 b190 dh8a`, but only when `Default.webp` is new too, and once: it gives those places their colour, and the picture loses a little each time it is packed.
3. `node dump.mjs ../../assets/aircraft work/geo`, after `apart.mjs` and never before it: `small.py` looks at what was dumped last and would show the shape from before. Look at the test paint. Then paint every operator on it again.
   When the places in the picture have moved, the boxes in `apart.mjs` (`from`) and those in dots in `small.py` (`FRAMES`, `GRILLES`) are wrong as well, and nothing warns about it: a grille shines white on a dark aircraft again. A winglet with places of its own wants a row `TIP` in `PARTS`, above that of the wing.
4. `npx vitest run tools/paint/limits.test.ts src/client/view/hose.test.ts`. Pictures look right even when a shape names the wrong size for its pieces, but in play the aircraft vanishes as soon as its middle is off the screen. A type that is new goes into the list in `limits.test.ts`.

**A white spot, a hair or a slit of sky that no word reaches** is mended in `WRONG` in `apart.mjs`, one line for each. First find out what it is: which triangles lie there, and where in the picture. `at` is a box on the aircraft and `from` a box in the picture, and only a corner that lies in both is meant.

- **A small piece has a plain white of its own:** `skin` gives each piece the place of the paint beside it, so it wears whatever is painted there. This is the usual case. Is there a gap below the piece, there is nothing to take: say the place yourself with `to`.
- **A piece needs a colour that no other has,** such as the black inside of a pipe: `to` a dot at the foot of the picture, and its colour into `FILL` in `apart.py`. See first that the dot is free on that type.
- **A hair in many colours** is a sliver, a triangle that runs from one part to another right across the picture: `strays`. It comes last, because the other lines may make new ones.
- **The sky shows through:** two edges don't meet. `by` moves the corner, by millimetres.
- **Dark latches or seams that look like dirt on a bright paint** are in the white picture itself. `SOFT` in `apart.py` makes them lighter.

**Another one of this kind:** a row in `PARTS`, a box for each part. Of a shape that we don't give away it stands in `private.json` instead, which looks like `{"<type>":{"parts":[["wing",0.7,11,0.6,1.9,-1.7,2.3]]}}`, with the name of the part first; `bare`, `frames`, `slots`, `tips` and `plain` (a name, and the box of that colour) may stand next to `parts`, as the tables of that name in `small.py`, and `under`: `true` when the windows are painted a second time under the panes, or boxes in the picture of the body where bands are painted twice as well, and `wrong`, as in `WRONG` in `apart.mjs`, where `to` is one place, such as a free colour at the foot of the picture. That file never goes into the public copy of this kit. `$PY small.py <type>` says which places of the picture went to which part, how large they are, and what got no paint. Add the test paint and look at all six sides, close up too (`--round`): a wrong box shows as a part in the wrong colour, and a place that two parts share as a spot far from where it belongs.

## A shape that shares its pictures

The A319 wears the pictures of the A320. What is different on its shorter body has a place in a corner that the A320 leaves empty, and `kit.py` paints that corner whenever it paints an `a320`. So there is no `a319` in `on`, and `put.ts` knows only `a320`. Titles, signs and stripes keep their distance to the nose or the tail, as `letters` in `sisters.json` says for the pictures that came with the model.

**A longer or shorter body** is made by `node longer.mjs <type>`, after a block in `longer.json`: where the hull is cut in front of and behind the wing, how many metres go in or come out, and which part of the picture the new piece shows. The 757-300, the 767-400, the A350-1000, the Embraer 195, 190-E2 and 170 and the 767-200 freighter are made like that. After it: `node dump.mjs ../../assets/aircraft work/geo`, delete `work/cache/<type>*`, `$PY names.py <type>` for the nicknames, and look at every airline from both sides. Look at the airlines in `leave` once more when the cuts change: they keep the old shape, because a cut would spoil their paint. After a change of the sister, run it again. Use the way of the A319 above only when the windows of the new one don't fit those of the sister.

For another one like the A319:

1. A block in `sisters.json`: `of`, and `line`, pairs of metres on the longer or shorter one that we have and on the new one. `strips` are the rows of the picture that need a second place, and `down` how many dots further down it lies. Look at the picture first: `$PY side.py --grid` and the white one itself show what is empty.
2. `node sister.mjs <type>` makes the shape, with its doors, lamps, engines and wings, out of the one in `assets/aircraft/`.
3. `node dump.mjs ../../assets/aircraft work/geo`, delete `work/cache/<type>*`, then `$PY sister.py <type>`: the white picture, the one for nicknames, and those that came with the model.
4. Paint every airline of the other type again, and put the pictures into the game with their type: `$PY kit.py <Name> a320`, `node put.ts <Name> a320`. **Leave out those in `letters`.** With a type behind the name `put.ts` puts ours over a picture that came with the model, and says nothing. Eleven were gone like that, until Git brought them back.
5. `$PY names.py <type>`, then look at all of them from both sides: `$PY side.py work/<out.png> <type>/<Name>`.

After a change of the other shape, or of its white picture, all of it comes again, from step 2.

**The same body with other engines or wing tips** needs none of these steps. The A330-900 and A330-800 are made by `node neo.mjs a339` and `node neo.mjs a338` out of the finished A330-300 and A330-200, and wear their pictures as they are. After a change of one of the old shapes, or of its place in the pictures, run both again. The 767s with curved wing tips are made by `node winglet.mjs b763w` and `node winglet.mjs b76wf` in the same way. The A320s with the engines of the other maker or with other wing tips are made by `node a320.mjs <shape>`, whose list is at the top of that file. The new engines are in `a320.json`. `shape.mjs` opens and packs a `model.json` for all these tools, cuts a wing and puts another tip on (`trim`, `tips`).

**Another front for the engines** is made by `node intake.mjs il76`: a rounded edge, a duct, vanes that stand still and the cone in the middle of them. It also takes away the rooms that the workshop built behind the shells of the reverse thrust, as if those were doors. It works on the shape that came out of the pipeline and runs once: an engine that has its new front already stops it.

## Rules

- Photos are only for looking at. Nothing of a photo goes into a picture, a file or a drawing, not traced by a program either. Curves are placed by eye, as numbers.
- The airline's own sign, from a drawing. Never a sign of our own invention. If there is no drawing: draw the sign carefully as an SVG in `signs/<CODE>.svg`, after the photo, as close as you can get.
- Leave out every file that `THIRD_PARTY_NOTICES.md` of these collections names (`grep <file> work/npm/node_modules/flyt-wingsuit-logo/THIRD_PARTY_NOTICES.md`): those ask for a credit and the same licence.
- Today's paint, the one most of its aircraft wear, on the type that really flies. An aircraft that wears another one gets [a picture of its own](#a-special-livery), never its whole airline. No stickers, no registration ([the game writes it](#the-registration)), no names of aircraft. No flags unless they are a large part of the paint.
- A model that stands in for another type (a Superjet on `e190`) wears what the real type wears, placed where it looks right on the model.

## What a good one looks like

From 300 metres you would name the airline, and next to the photo nothing is wrong: colours, where the colour of the tail ends on the body, the size of the name against the windows, the sign on the fin upright and not cut off, the same on both sides (words readable on both, a bird that flies forward on both), engines, wing tips. Titles don't touch the windows or a door unless they do so on the real aircraft.

## A special livery

Retro paints, the silver ones of an alliance, an anniversary: each is on exactly the aircraft that wears it, so it comes with the flights which that one really made in our weeks.

1. **Who flies here?** Only aircraft in `data/schedules/` ever come. Look for the registration in the column `reg`, and for what it wore **in that week**, not today: some were painted only for a summer.
2. **Find a photo of that livery, not of that aircraft.** The newest photo of a registration can be older than its livery: PH-HSI had one of 2015, years before its own. Search for the name of the livery and look at the date.
   No photo to be had? The free paints of FlightGear show many liveries from the side, those of all alliances among them: `https://sourceforge.net/p/flightgear/fgaddon/HEAD/tree/trunk/Aircraft/777/Models/Liveries-200ER`, its sister `Liveries-300ER` and `737-800/Models/Liveries-800`; `?format=raw` behind the name of a picture opens it. We only look at them, as at a photo.
3. **May it be in here?** Yes: what belongs to the airline itself or to its alliance, and places that it flies to. No: brands, films, clubs, charities and universities, the work of an artist who signed it, portraits of real people. Leave those in their usual paint and tell the owner which ones.
4. **A file of its own** in `airlines/`, such as `KlmOrange.json`, with only the types of these aircraft in `on`. Start from a copy of the airline's file, so that doors, signs and sizes stay where they are. Paint, compare and `node put.ts` as always.
5. **One line in `SPECIALS`** in `src/sim/flights/specials.ts`: whose it is, what the card calls it and who wears it. `put.ts` and `tools/assets.ts` go by that list, and when the airline leaves, the livery leaves with it.
6. `$PY marks.py <type>`, and then `npx vitest run src/client/view/liveries.test.ts`: every aircraft comes here, its picture is there and has room for its registration.

**The letters of an alliance are larger than one thinks.** `oneworld` stands across the windows right behind the front door, its small letters as high as that door, with "member of" above it, the airline's name below it and the round sign ahead of the door (`OneworldBritish`). `STAR ALLIANCE` is 1.1 metres high on a 737, wide and thin, with its lower ends across the windows, and a small star ahead of the door (`StarUnited`). Our first ones were half as large, above the windows, and nothing looked wrong until the real one lay beside them.

The fire crew greets some of these aircraft with an arch of water (`src/sim/cases/kinds/salute.ts`), and a new one is in that as well without another line.

## Aircraft of a government

`German` and `UnitedStates` are good ones to start from. The name of the country, its flag, the lines and the number on the tail belong on it. Coats of arms, seals, eagles, the cross or star of an air force and its name don't, also where the photo shows them. An American flag has its stars towards the nose on both sides: `"flip":true`. On the 757 it is about 1.6 times as wide as it is high, and not 1.9. A name of several words goes in one title for each word when the gaps between them differ, and then `right` puts the last word nearest to the nose. Its three letters need a line in `invented.json` like those of an airline, or `src/client/airlines` fails.

## The paint for nicknames

`airlines/Own.json` is nobody's: the aircraft that carries the nickname of a player (`src/client/nick`). It is painted while the game runs, because nobody can paint them all beforehand: 26 sets of colours, six paints and 18 tails.

- **`Own.webp` of a type has no colours.** Red is what belongs to the body and the fin, green the engines, blue the tips of the wings. `kit.py Own` makes it (`own.py`), and the metal, the windows and the wings come from `Default.webp`.
- **The paint** is drawn once as one sees it from the left, in metres (`assets/aircraft/own.js`), and every dot of the skin takes the colour of its place in that drawing. So a new paint works on every type at once, and it doesn't matter how the pieces lie in the picture.
- **The tails** are shapes in `assets/aircraft/tails.js`, 100 units high, for a fin that leans back like that of a 737. They get the lean and the size of each fin by themselves. They have to fill the fin and run off its edges: small signs in the middle of it looked like icons.
- **The name** goes on last (`assets/aircraft/names.js`), over the triangles of the skin.
- **All of it stops every few milliseconds,** so that the game can draw a picture in between. In one go it takes much longer than one picture may take.

**The switch** is `FLIES` in `src/online/nicks.ts`. While it is off, the website has neither these pictures nor the places for the names, and only `npm run dev` shows them. Before it goes on, they have to be in the public source of the aircraft ([docs/new-aircraft.md](../../docs/new-aircraft.md)): `node tools/aircraft-source.ts check` says so.

`"name"` in that file says where the name begins, how high it stands and how long it may be, in metres of an A320, and under `types` what is different on one. `names.py` works that out for every model, writes `assets/aircraft/names.json`, and says where there is no skin below the letters.

**A new tail, paint, set of colours or kind of letters:**

1. A tail in `tails.js`, a paint in `PAINTS` of `own.js`, colours in `SETS` of `src/online/look.ts`, letters with `tools/nicks/letters.py` and their measures in `HANDS` of `names.js`.
2. Its name in the lists of `src/online/look.ts`, a word for it in `src/client/texts.json` under `nick.look`, and which names lead to it in `src/client/nick/words.ts`. Never take one away or give it another name: somebody may have it.
3. `npx vitest run src/online/look src/client/nick`. It says when two colours together are those of a real airline, when a name can't be read, or when a list has no word for it.
4. `node tools/nicks/looks.ts <folder>` draws every tail with paints, letters and colours in turn on every type. Look at all of them, also with `--right`, and at `--sets` for one type. Letters that are all capitals need more: `readable` in `src/online/bad-words.ts`. What is fine on a 737 can be wrong elsewhere: on the ATR the name stands so far back that two paints ran through it (`tight` in `names.json`).

**A new model of a passenger aircraft** needs both, or `src/client/nick/paint.test.ts` fails: add it to `on` in `airlines/Own.json`, then `$PY kit.py Own <type>`, `node put.ts Own` and `$PY names.py <type>`. A freighter carries no name, and nor does any type that nobody can choose for a nickname (`KINDS` in `src/online/nicks.ts`), such as the [small aircraft](#the-small-aircraft): add those to the list in `src/client/nick/paint.test.ts`. **A model that gets another shape** needs `kit.py Own`, `put.ts` and `names.py` again, and no test says so: the Embraer 175 got long wing tips, and its old picture no longer knew where they were.

**Whoever plays keeps their old page after an update,** and it asks for `Own.webp` and `names.json` again. So a picture or a list that means something else from now on needs a new name, and the old one stays online for one more version. On 28 December 2026 the picture lost its colours under the same name. That was only all right because no nickname flew for other players yet.

*Look at it in the game,* on both sides. This went wrong before:

- **A door cut the name.** Doors that open are a part of their own (`move0`), so the name is written on those too, and stops being readable while one is open. Better to end it before the door above the wing, with a smaller `w`.
- **The name was blurry on the 787.** High up on the body its picture has few dots, so the name stands lower there (`v`).
- **Dots of É and Ő were missing** on the Embraers, because the top of the body is a little higher than round. `plate` in `names.js` allows a fifth of the radius.
- The name shrinks until it fits, so sixteen wide letters get small, and that is all right. The font only has Latin letters. Others would come from the computer of whoever plays, so the game doesn't take them.
