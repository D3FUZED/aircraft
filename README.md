# Aircraft source files

The editable files behind the aircraft in the browser game Mind the Wings. The aircraft are changed versions of free models from the FlightGear community. They stay under the **GNU General Public License, version 2** ([LICENSE](LICENSE)), and so does everything else in this repository. You may use, change and pass on these files under that licence.

There is no warranty, to the extent the law allows. The names and paints of the airlines and makers belong to them. None of them has anything to do with this game.

| Folder | What is in it |
|---|---|
| `originals/<owner>/<project>/` | The files we started from, exactly as their authors published them, with their own licence and author files. Only what our aircraft use |
| `build/passenger/` | Scripts, settings, reworked shapes (`.ac`) and paint sheets (`.png`) for the airliners |
| `build/freighters/` | The same for the freighters |
| `build/freighters-big/` | The 777F, 747-400F and 747-8F. How each is built stands in `BUILD.txt` in its folder under `dev/` |
| `build/paint/` | The kit that puts most airlines on every aircraft: a short description of each paint, and the program that turns it into pictures |
| `build/wreck/` | The broken 737-800 after a crash: the scripts in `tools/`, what they make in `data/`, and in `game/` the smaller version that the game shows, made by `make.mjs`. The scripts begin with the finished 737-800 of the game (`b738/model.json` and its white paint) and need Blender's `bpy`. Each says at its top what goes in and what comes out |
| `game/` | The finished aircraft, as the website of the game hands them out. `aircraft/` has the shapes, pictures and lists, and `files.txt` a fingerprint of each. The website sends the shapes in a smaller form, which `pack/` makes: `npm install && node pack.mjs <folder>` there |

`VERSION` says which version this is, and the history has the ones before it. The website has a copy of the version that belongs to it.

Pictures whose origin we could not confirm are not here and not in the game either. We drew our own instead: the sheets and the scripts that draw them are in `build/passenger/dev/own/`. The fan of the 737's engines was a photograph (`fans-spiral.png`, which some settings still name). In the game that spot is plain dark (`build/paint/mend.py`). Sheets of airlines that the game does not have are not here, although some scripts and settings name them. Pictures and files that were made with the help of AI tools can have a mark that says so.

## Build an aircraft

You need Python with numpy and pillow, and Node.js. The settings expect this repository at `/work`, `build/passenger` as `/work/w4`, a Python environment at `/work/venv` and a folder `/work/p4` for the results.

1. `npm install` in `/work/w4`.
2. `./make.sh <type>` makes the shape and the paint. The settings of each type are in `cfg/<type>.json`. Some types have a script of their own: A330 and new types `dev/make2.sh`, A350 `dev/a388_make.sh -t a359`, 757 and 767 `dev/b752/make.sh` and `dev/b763/make.sh`, 787 `dev/b78_make.sh`, Embraer 190 and 195 `dev/e190_make.sh` and `dev/e295_make.sh`, 737 `dev/b737_all.sh` and `dev/b739_all.sh`.
3. `./paint.sh <type>` only lays the paint sheets on a shape that is there already.
4. `dev/fin.sh <type>` sets the aircraft on its wheels, makes the doors (`doorspec.json`) and writes the three levels of detail.

The freighters work the same way with `build/freighters` and need the finished passenger version of their type first.

## Where they come from

Copyright of the A320 family: Copyright (c) 2025 Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring, Thorsten Herrmann, Semir Gebran.
Copyright of the A350: Copyright (c) 2025 Josh Looi (Im_Frustrated45), Matthew Maring (mattmaring), Tapaninen (jormapaappa1235), Brendan O'Gara (Sbyx), Chris Leung (ACJZA), Chris Andrews (DARK-L), Joshua Davidson (it0uchpods/411).
The other models are copyright of the authors named below. Names after "fgdata" painted or built the aircraft in FlightGear's base package, gitlab.com/flightgear/fgdata, at `ce3e2488fc2bbf32314c49a7f763f2543cd1f35c`.

| Type | Made from | Authors |
|---|---|---|
| A320, A321, A320neo, A321neo | github.com/legoboyvdlp/A320-family `4fc54363a4b84e8373cbaad5bf719b67dded8eee`; paint from github.com/legoboyvdlp/A320-family-liveries `55a6695b87c00bd90e5d59ae1893dc7cb66e189e`; the paint of United and the colours of Uzbekistan Airways, Ural Airlines and Vueling, and part of the white A320neo, from fgdata AI/Aircraft/A320; the bird on Uzbekistan Airways' engines from fgdata AI/Aircraft/767; its letters written by the makers of this game | Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring, Thorsten Herrmann, Semir Gebran, Nia, Andrea Vezzali, and Immersive Design Group for the aircraft it is based on. Paint: Jonathan Redpath, Semir Gebran, merspieler, Pilot2938, Mille viri mysteria, Klaudiae. fgdata: Brett Harrison, Ian (Yves) Tolosa |
| A330-200, A330-300 | Shape from github.com/JMaverick16/Airbus_A330 `f016c7c0ad8c6c48b7d9eed7ed7dde49dc69059d`, none of its pictures; airline colours from fgdata AI/Aircraft/A332 and A333; all other pictures drawn by the makers of this game | Josh Davidson, Jonathan Redpath, J Maverick 16, Thorsten Herrmann, merspieler, Matthew Maring, Andrea Vezzali, Narendran Muraleedharan and others. fgdata: Innis Cunningham (shape), Brett Harrison (paint) |
| A350-900 | github.com/ImFrustrated45/A350-Family `3629e8bb496742e4b9656492d474ff321f2a37fe`; colours of Singapore Airlines from fgdata AI/Aircraft/A350 | Josh Looi (im_frustrated45), Asta16, Kweku Adu (Captain Jake), Matthew Maring, Juuso Tapaninen, Brendan O'Gara (Sbyx), Chris Leung (ACJZA), Chris Andrews, Joshua Davidson, Andrea Vezzali (vezza), Marsdolphin, merspieler, IAHM-COL, legoboyvdlp, RenanMsV, godarklight, JWocky, juse1235, Pilot2938 and others. fgdata: Ian (Yves) Tolosa |
| A380-800 | Shape from github.com/LincolnWorks-FlightGear/a380-omega `fb38d6792824a604d721fb6beedf9b5c93b54456`, none of its pictures; airline colours from fgdata AI/Aircraft/A380; all other pictures drawn by the makers of this game | Ampere K., Innis Cunningham, Fahim Dalvi, S. Hamilton (shape), with edits by Juuso Tapaninen and Toryx; Narendran Muraleedharan, Marsdolphin. fgdata: Ian (Yves) Tolosa |
| A220-100, A220-300 | Shape, gear and its movements from github.com/GodBoyBr/CSeries `867b3cc7bb062e1f2634aeb3abb3aea99374f641`, its CS100, with the shading of the landing gear from its picture cs100.png; all other pictures drawn by the makers of this game | ACJZA, Joshua Davidson, Jonathan Redpath, D-ECHO, Pakistan-1, Gabriel Hernandez, Wesley Ou |
| 737-800 | github.com/YV3399/737-800YV `2bc7d18907d4b9037d6e2eb38df6e1ab6e217abe`; colours of Alaska, United and KLM from fgdata AI/Aircraft/738 and 739; white paint, and the colours of TUI around its own letters and smile, drawn by the makers of this game | Michael Soitanen, Gabriel Hernandez (YV3399), Josh Davidson, legoboyvdlp, RenanMsV, Xavier Del Campo Romero, Fil0s0v, Zeke (KJ7NLL), D-ECHO, ACJZA, David Culp, Syd Adams, Innis Cunningham, pakistan-1, Kaito, CaptB, Diego Kzañaz, Thilo277, Andrea Vezzali (vezza). Paint: Brandon Amaro (omega13a), Jonathan Redpath, Suleman Siddiqui, japanair772, IskenderWang, Laurent Basset. fgdata: Brett Harrison, Ian (Yves) Tolosa; KLM by Gooneybird |
| 737-700, 737-900 | github.com/omega13a/737-Next-Generation `f0cbdc58213a4a29e3a7b48d87dc8bdabab96458`; wings, tail, engines and gear from the 737-800 above; colours of Alaska and United from fgdata AI/Aircraft/738 and 739; white paint drawn by the makers of this game | The authors of the 737-800 and Brandon Amaro (omega13a). fgdata: Brett Harrison, Ian (Yves) Tolosa |
| 737 MAX 8, MAX 9 | Made from the 737-800 and 737-900 above, with the engine of the A320neo above | The authors of the 737-800, the 737-900 and the A320neo |
| 757-200 | github.com/FGMEMBERS/757-200 `873a9a12ec1a2451ece37dff3bc1fbc888615042`; paint from fgdata AI/Aircraft/757 | Liam Gathercole, Skyop, Isais Prestes, Juuso Tapaninen, John Williams (tikibar), evaair214, Jaap Keuter; wings and engine covers painted by japanair772. fgdata: painter unknown, modified by Brett Harrison |
| 767-300 | fgdata AI/Aircraft/767 | Ian (Yves) Tolosa; an earlier 767 there is by Camil Valiquette and Innis Cunningham. The painters are not named |
| 777-200, 777-300 | github.com/franck-vmd/Boeing-777-Flightgear `cfa61378d1210a33e0520d4459d0baf1cf1511f5`; paint also from fgdata AI/Aircraft/777 | Franck VMD, Syd Adams, Justin Smithies, Karla, Wojciech Kaczmarski, Leszek Tejwan, Joshua Davidson, Jonathan Redpath, Thorsten Brehm, Anders Gidenstam. fgdata: Ian (Yves) Tolosa |
| 787-8, 787-9, 787-10 | github.com/IskenderWang/787-family `02626b5b659d89b9399943ee167bbb0b46f0c871`; United's paint from github.com/naviat-dev/FG-Liveries `eae9eaf1d079afd4a558ad115209d25cf9346205`; paint also from fgdata AI/Aircraft/787; Uzbekistan Airways' bird from fgdata AI/Aircraft/767 | IskenderWang, Marsdolphin, Pilot2938, Nicolás Castellán, Naviat, Omega95 (Narendran Muraleedharan), Redneck, Jentron, Scotth1, Bicyus, Awexome, Hooray, Zan, Nicky, Thorsten, Oliver T, Joshua W, Makoto Sakaguchi, Thomas Albrecht (radi), Jonathan Redpath, MSA-S23, evaair, gabrielyv, Wesley, Zac. FG-Liveries: Israel Emmanuel. fgdata: Ian (Yves) Tolosa |
| Embraer 175, 190, 195-E2 | github.com/YV3399/E-jet-family-YV `1338d8f4a3cb884171f7136488e069e219d06611`; colours of Air Canada, Alaska, American, Delta, LOT and Lufthansa, and KLM on the 175, from fgdata AI/Aircraft/E70 and E90; wings, engines inside, wheels and metal parts drawn by the makers of this game | Gabriel Hernandez (YV3399), D-ECHO, Tobias Dammers, Semir Gebran (CaptB), Stefan Frank, legoboyvldp, Joshua Davidson, Merspieler, Thilo277, derekverbrugge, RenanMsV. First version: Narendran Muraleedharan, Skyop, HanselVB, AndersG, Brandano, Geir, James, Tristan, Chris, Jonathan. Paint: TheOmegaHangar, John Taillor, SP-DAM, Pilot2938. fgdata: Ian (Yves) Tolosa |
| ATR 72 | github.com/dogsaysmoo/ATR-72-500 `b764a36f091d7be2b1b8f6e3dd69a91b78b8411b` | Ryan Miller, dogsaysmoo, Keiran Smith |
| 757 freighter | Shape, wings and engine covers as the 757-200 above; paint from fgdata AI/Aircraft/757 | The authors of the 757-200. fgdata: painter unknown, modified by Brett Harrison |
| 767 freighter | fgdata AI/Aircraft/767; letters of FedEx from fgdata AI/Aircraft/M11 | Ian (Yves) Tolosa, with parts by jormapaappa1235, tikibar and Joshua Davidson. The painters are not named |
| ATR freighter | As the ATR 72 above; belly of the white one from fgdata AI/Aircraft/AT7 | Ryan Miller. fgdata: Ian Tolosa |
| Cessna 208 | fgdata AI/Aircraft/Cessna208Caravan; letters of FedEx traced from the ATR 72 above | Emmanuel Baranger; letters: Ryan Miller |
| 777 freighter | github.com/franck-vmd/Boeing-777-Flightgear `cfa61378d1210a33e0520d4459d0baf1cf1511f5`: shape, gear, and the pictures of the wing, the tailplane and the gear; all other pictures drawn by the makers of this game | Franck VMD, Syd Adams, Justin Smithies, Karla, Wojciech Kaczmarski, Leszek Tejwan, Joshua Davidson, Jonathan Redpath, Thorsten Brehm, Anders Gidenstam |
| 747-400 freighter | Shape of the body, the fin and the tailplane from fgdata AI/Aircraft/747; landing gear, cockpit windows and the outline of the engines from FlightGear's add-ons, sourceforge.net/p/flightgear/fgaddon, revision 21934, Aircraft/747-400 and Aircraft/747-8i; the wing and all pictures drawn by the makers of this game | Yves Tolosa-Joas (the 747 in fgdata); Gijs de Rooy, Jonathan Redpath, Ivan Ngeow, Markus Bulik, Alexander Barrett, Ron Jensen (747-400); John Williams, Grupo FGBr (Aurino das Neves, Isaias Prestes, Rick Britto, Wagner Silva), Syd Adams, Torsten Dreyer (747-8) |
| 747-8 freighter | As the 747-400 freighter above, made longer; the wing measured from fgdata AI/Aircraft/747; all pictures drawn by the makers of this game | The authors of the 747-400 freighter |

New lettering uses Inter and Liberation Sans (SIL Open Font License), DejaVu Sans (its own free licence) and Aileron (CC0).
Every `model.json` begins with a `notice` that says the same for its own type. These notices apply to `meta.json`, `lights.json` and `windows.json` as well.

## What was changed

All on 25 December 2026, unless a line says otherwise:

- The broken 737-800 that the game shows after a crash (`wreck.json` and `wreck.webp` in `assets/emergency/runtime/`) is made from the 737-800 above, with the white paint drawn by the makers of this game. Its authors and its licence are the same. 26 December 2026.
- Turned into glTF. Everything nobody sees from outside is gone, and there are three levels of detail.
- One picture for each airline, smaller and in a new layout.
- Doors, cargo doors and gear cut out and built again, with rooms behind them. They move as maintenance documents, planning manuals and patents describe it. No document confirms the path of the Embraer's passenger doors or the small cargo door of the A380.
- Pictures whose origin was not certain are gone. Every picture of the A330 and A380, the white 737s, and the wings, wheels and metal parts of the Embraers were drawn again by our own scripts. The colours, letters and emblems of the airlines on them come from FlightGear's base package and were drawn again sharper, some with similar free letters. So were United, Alaska and KLM on the 737, and Air Canada, Delta and Lufthansa on the Embraers.
- Wheels made round again, and loose splinters and stray surfaces taken off.
- Several were set level on their wheels again. Some were made from a sister type, longer or shorter: the A320neo family, the 737-900 and the MAX.
- Paint was moved between models of one family, so some registrations are wrong, and a few airlines wear an older paint.
- Freighters: windows closed, large cargo door and hold added, small lettering drawn again. The ATR freighter has a wider body. The Cessna has new wheels, struts and paint. The size and place of FedEx's name on the 767 were not checked against a photo.
- 26 December 2026, the paints of 18 more airlines: the letters, type and registration of Uzbekistan Airways written again sharp and its bird put on the engines, TUI drawn in its real colours (the source calls its own fictional), TAP's emblem no longer in mirror writing on one side of the fin, easyJet's wing tips made orange, bare metal rings on the engines of three airlines' 737-800.
- 26 December 2026, paints made by `tools/paint`: drawn over our white pictures, which keep the lines, doors and windows of the models they came from. The shapes and colours were drawn by eye from photos, and nothing was copied out of a photo. Names and signs are the airlines' own.
- 26 December 2026, repairs: a plain dark spot instead of the old picture of a fan in the engines of the 737-700, -800, -900 and the 777s, dark cockpit windows on every A350, and no sticker on easyJet.
- 27 December 2026: the sign of an alliance beside a door of the white 767 and the badge of an engine maker on the white A350 painted over. The wheels roll, and flaps, slats and spoilers are cut out of the wings when the game loads a shape, by the numbers in `wings.json`.
- 27 December 2026, the large freighters: the 777F, the 747-400F and the 747-8F have their body, engines and wing moved to the measures in Boeing's planning papers, with new engine covers, fans and cones. Their doors, the main deck and the lower holds are built new, with the gear and its doors. Of the source's pictures only wing, tailplane and gear of the 777F are left. The signs of Qatar Airways and Cargolux were drawn by eye.
- 27 December 2026, Emirates painted by `tools/paint` in the colours it has flown since 2023: new on the A380, and in place of the older paint on the 777-300. The flag on the tail and the Arabic name are drawings of our own, after photos. The sign of the engine maker on the A380's engines is painted over there, because the airline has its own sign on them.
- 27 December 2026, the underside of the A380 between the wings moved to an empty part of its picture (`tools/paint/belly.mjs`), in all three levels of detail, and what the pictures show there copied along (`belly.py`). The shape is the same. Emirates has its name there now.
- 27 December 2026, the places of the A380's cabin windows measured for `windows.json` with `tools/paint/windows.py`, on both decks, so that they are lit in the dark like those of the others.
- 28 December 2026, the A220-100 and A220-300, both made from the smaller one: the body, the wings and the gear moved to the measures in Airbus's planning paper, and two plain rings put into the body of the longer one. The skin was closed, then doors, hold doors and windows were cut where they are on the real aircraft. New wheel wells, and new fans when the game loads the shape. The pictures are our own, only the shading of the landing gear is the source's: the white one by the scripts that made the shape, the airlines by `tools/paint`.
- For this game: only the types and paints above, the list `paint` in `meta.json`, the lamps of the freighters in the same `lights.json`, and in `kit.js` a folder to load from (`setBase`), without the parts for the test page.
