# Painting an airline

One short file, `airlines/<Name>.json`, describes the paint of an airline. `kit.py` puts it on every type, because everything is placed by where it lies on a real aircraft and not by where it is in the picture. The tools read the game's own files only. When to use this, and what comes before and after, is in [the guide for aircraft](../../docs/new-aircraft.md#c-new-colours-on-a-model-that-we-have).

Once: `bash setup.sh` (it needs Python, Node and Playwright with its browser). Run everything from this folder, with `PY=work/venv/bin/python`. What can be made again is in `work/`, and Git leaves that out: photos, finished pictures, fonts, signs from collections.

| Do | Command |
|---|---|
| Get photos to look at | `python3 photos.py work/photos/<Name> tag 5 <tag> [tag...]`, tags in one word: `centrumair`, `klma321neo`, or a registration, `uk32130`. `python3 photos.py work/photos/<Name> page <address>` for a page that web search found |
| Photos on one sheet | `$PY montage.py work/photos/<Name>/sheet.jpg work/photos/<Name>/[0-9]*.jpg` |
| Look for a drawing | `ls ../../src/client/timetable/logos | grep <CODE>`, `ls work/npm/node_modules/flyt-wingsuit-{logo/logos/full,symbol/logos/symbol} | grep -i <name>`, and `$PY sign.py <out.png> flyt:<name> symbol:<name> game:<CODE>` shows them |
| Paint | `$PY kit.py <Name> [type...]` writes `work/out/<type>/<Name>.webp` |
| All again, after a model changed | `bash setup.sh`, then `$PY kit.py all` |
| A new model | `$PY kit.py test <type>`, then `$PY check.py work/test.jpg test --types <type>`: every part has a colour of its own, so a part that was measured wrongly shows at once |
| Cabin windows that glow at night | `$PY winrow.py <type>` finds the height of the row, then `$PY windows.py <type> <height> [height of the upper deck] put` measures every window and writes them to `windows.json`. On `b77w`, `b789` and `b738` it finds what was measured before within 6 cm, all but two windows of the 777, and one to four dark spots more on each side: compare both sides |
| Put into the game | `node put.ts <Name>`, then the line in `PAINT` that it asks for |
| Judge | `$PY check.py work/photos/<Name>/check.jpg <Name> work/photos/<Name>/2.jpg work/photos/<Name>/5.jpg`: photos on top, both sides of every type under them. `$PY side.py work/<out.png> <type>/<Name>` is larger, with nose and tail close up |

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
- **`enginesigns`**: `x` from the front of the cover, `v` above its middle, `h`, all in radii of the engine; `face` `out`, `in` or `both`; `flip`. **`engineshapes`**: `behind`, `before`, `below`, `poly`, same measure. **`tipsigns`**: `side`, `face`, `at` (0 bottom to 1 top), `h` as a share.
- **`belly`**: what one sees from below, as Emirates has it. `poly` with `[place along the body, metres to the left wing]`, or a sign with `x` its front end, `v` metres to the left wing, `h`. The picture of a model may have only a line for the underside, because it was laid out from the side: then the letters become stripes. `node belly.mjs <type>` gives it room of its own where the picture is empty (say where in `ROOM`, and in `BELOW` of `kit.py`), and `$PY belly.py <type>` copies what every airline has there, so that none looks different. Both once for each model, then `bash setup.sh`. The `a388` has it.
- **`panes`**: `false` paints the cabin windows over, for a freighter on a passenger model. **`plates`**: `false` paints over the sign of the engine's maker, for an airline with its own sign there. Only the white `a388` has one (`PLATES` in `kit.py`).
- **`types`**: what is different on one type or group: `a32x` (a320, a321, a20n, a21n), `b73x`, `b78`, `b77`, `ejet`, `a33x`, `wide`. A list there replaces the whole list.
- **Drawings**: `game:<CODE>` (the logos of the flight list), `flyt:<file>` (whole logos with the name), `symbol:<file>` (signs only), `file:<file>` in `signs/`. `color` paints all of it in one colour, `recolor` `{"#old":"#new"}` changes one, `part` `[x0,y0,x1,y1]` takes a piece, `erase` `[[x0,y0,x1,y1]]` clears one, `stretch` 1.1 makes it wider.
- **Fonts**: free ones only, `ls work/fonts`, `amiri` and `cairo` for Arabic. For words that no drawing has, such as "Cargo". Never a font of your own computer, and no `<text>` in an SVG: on the next computer it looks different.

## What went wrong before

The first 130 airlines ran into these:

- **Something faces the wrong way.** `flip` needs a drawing that is right with the nose to the LEFT. If the logo looks to the right, put a mirrored copy in `signs/` first. And the two sides can differ in words: Aeroflot has Russian on the left and Latin letters on the right, Royal Air Maroc swaps Arabic and Latin, and Chinese airlines mostly write from the nose to the tail, so on the right the characters stand in reverse order. Use `right`.
- **Dark specks on the roof, or at the end of the tail.** Small aerials and bits of the tail cone count as fin and take its colour. Give `fin` the colour of the body and paint the real fin with a `poly` on `fin` or `tail`.
- **A white strip between fin and body, or a front edge that bends.** Below `t` 0 a point goes straight down. A shape that crosses that line needs a point of its own at `t` 0, and one that ends there should go on to -0.1.
- **Round corners that should be sharp:** `"smooth":false`, with many points where it is a curve.
- **A tail with a pattern** (stripes, a bird, facets) is easiest as one SVG in `signs/`, laid on as an emblem with `"on":"tail"` and `flip`. Gradients work in it.
- **The fin of the model is not as wide as the real one,** most of all on `b77w` that stands in for a 747. Read `s` between the front and rear edge of the fin in the photo, and make the sign smaller until nothing is cut off.
- **Measure from door to door,** not from nose to tail: in a photo the ends are out of proportion.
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
- **The wrong aircraft in the photos.** A registration is the best tag, but older photos show its former owner. The highest photo number is the newest. Run `photos.py` once at a time for each airline, or its pictures overwrite each other.
- **The picture is older than its description.** After the last change, paint every type again. `check.py` shows an old picture without a word, also when `kit.py` stopped halfway: compare the times of the files.
- **Two at once.** Two runs of `kit.py` for the same airline just after its SVG changed leave a broken `work/cache/img_*.png`, and every later run stops on it. Delete that file, paint one type first and split up the rest.
- **A group in `types` wins over a single type.** With a list for `b77` and one for `b772`, the one for `b772` is never used. And a list replaces the whole list: repeat every other title or sign in it.
- **An emblem is painted after every shape.** On `a21n` a drawing that covers the tail therefore covers the grey shape for the wheels too: add a small grey drawing as the last emblem, `"on":"tail"` at `[1.5,-0.15]`, `h` 0.5.
- **What the wing shows underneath.** On `a21n` and `a321` a flap under the left wing takes its colour from the lower rear of the body, and on `b772` and `b77w` the wing root takes it from the lower right side behind the wing. Keep those places light, or a patch shows.
- **Letters over a door or an exit.** `check.py` is too small to see it. Look at the front third with `side.py`, on both sides. The room is in the table below.
- **`v` is the middle of a title,** and `h` counts its tails (p, g, y) too. Letters in the roof's curve look flat: `v` plus half of `h` stays below 1.35, on `e175` and `e190` too, where there is the least room.
- **What no paint reaches:** the metal front edge of the fin on the 737s, `b788` and `a359`, the dark line of the rudder on `b772`, `b77w`, `a20n` and `b752`, some strips under the tail cone of wide types, a triangle under the rudder of `c208`, and "BOEING 767" at the rear of `b763`. Compare with `Default.webp` before you try to paint them away.
- **What is hidden from the side:** the tailplane covers the lowest quarter of the fin and the rear of the body, the wing the middle of the body. Put nothing there that the idea depends on.

Room for a name, in metres of the A320 behind the front door:

| Type | Next door or exit | Type | Next door or exit |
| --- | --- | --- | --- |
| `a320`, `a20n` | 8, exits over the wing | `a333` | 7.2 to 8.0 |
| `a321` | 7.7 to 8.8 | `a359` | 6.9 to 7.8 |
| `b752` | about 9 | `b772`, `b77w` | 5.9 to 6.6 |
| `a332`, `b788` | 5.1 to 5.9 | `b789`, `b78x` | 7.4 and 9.5 |

A longer name goes behind that door, or gets smaller. On `at76` it stands behind the wing, at `["L1",14.6]`: propeller and engine hide the front.

## Rules

- Photos are only for looking at. Nothing of a photo goes into a picture, a file or a drawing, not traced by a program either. Curves are placed by eye, as numbers.
- The airline's own sign, from a drawing. Never a sign of our own invention. If there is no drawing: draw the sign carefully as an SVG in `signs/<CODE>.svg`, after the photo, as close as you can get.
- Leave out every file that `THIRD_PARTY_NOTICES.md` of these collections names (`grep <file> work/npm/node_modules/flyt-wingsuit-logo/THIRD_PARTY_NOTICES.md`): those ask for a credit and the same licence.
- Today's paint, the one most of its aircraft wear, on the type that really flies. No special paints, no old ones, no alliance paints, no stickers, no registration, no names of aircraft. No flags unless they are a large part of the paint.
- A model that stands in for another type (an A220 on `a20n`, a 747 freighter on `b77w`, a CRJ on `e175`) wears what the real type wears, placed where it looks right on the model.

## What a good one looks like

From 300 metres you would name the airline, and next to the photo nothing is wrong: colours, where the colour of the tail ends on the body, the size of the name against the windows, the sign on the fin upright and not cut off, the same on both sides (words readable on both, a bird that flies forward on both), engines, wing tips. Titles don't touch the windows or a door unless they do so on the real aircraft.
