# Aircraft source files

The editable files behind the aircraft in the browser game Mind the Wings. The aircraft are changed versions of free models from the FlightGear community. They stay under the **GNU General Public License, version 2** ([LICENSE](LICENSE)), and so does everything else in this repository. You may use, change and pass on these files under that licence.

There is no warranty, to the extent the law allows. The names and paints of the airlines and makers belong to them. None of them has anything to do with this game.

| Folder | What is in it |
|---|---|
| `originals/<owner>/<project>/` | The files we started from, exactly as their authors published them, with their own licence and author files. Only what our aircraft use |
| `build/passenger/` | Scripts, settings, reworked shapes (`.ac`) and paint sheets (`.png`) for the airliners |
| `build/freighters/` | The same for the freighters |

Pictures whose origin we could not confirm are not here and not in the game either. We drew our own instead: the sheets and the scripts that draw them are in `build/passenger/dev/own/`. Sheets of airlines that the game does not have are not here, although some scripts and settings name them. Pictures and files that were made with the help of AI tools can have a mark that says so.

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
| A320, A321, A320neo, A321neo | github.com/legoboyvdlp/A320-family `4fc54363a4b84e8373cbaad5bf719b67dded8eee`; paint from github.com/legoboyvdlp/A320-family-liveries `55a6695b87c00bd90e5d59ae1893dc7cb66e189e`; United's paint and part of the white A320neo from fgdata AI/Aircraft/A320 | Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring, Thorsten Herrmann, Semir Gebran, Nia, Andrea Vezzali, and Immersive Design Group for the aircraft it is based on. Paint: Jonathan Redpath, Semir Gebran, merspieler, Pilot2938, Mille viri mysteria, Klaudiae. fgdata: Brett Harrison |
| A330-200, A330-300 | Shape from github.com/JMaverick16/Airbus_A330 `f016c7c0ad8c6c48b7d9eed7ed7dde49dc69059d`, none of its pictures; airline colours from fgdata AI/Aircraft/A332 and A333; all other pictures drawn by the makers of this game | Josh Davidson, Jonathan Redpath, J Maverick 16, Thorsten Herrmann, merspieler, Matthew Maring, Andrea Vezzali, Narendran Muraleedharan and others. fgdata: Innis Cunningham (shape), Brett Harrison (paint) |
| A350-900 | github.com/ImFrustrated45/A350-Family `3629e8bb496742e4b9656492d474ff321f2a37fe` | Josh Looi (im_frustrated45), Asta16, Kweku Adu (Captain Jake), Matthew Maring, Juuso Tapaninen, Brendan O'Gara (Sbyx), Chris Leung (ACJZA), Chris Andrews, Joshua Davidson, Andrea Vezzali (vezza), Marsdolphin, merspieler, IAHM-COL, legoboyvdlp, RenanMsV, godarklight, JWocky, juse1235 and others |
| 737-800 | github.com/YV3399/737-800YV `2bc7d18907d4b9037d6e2eb38df6e1ab6e217abe`; colours of Alaska, United and KLM from fgdata AI/Aircraft/738 and 739; white paint drawn by the makers of this game | Michael Soitanen, Gabriel Hernandez (YV3399), Josh Davidson, legoboyvdlp, RenanMsV, Xavier Del Campo Romero, Fil0s0v, Zeke (KJ7NLL), D-ECHO, ACJZA, David Culp, Syd Adams, Innis Cunningham, pakistan-1, Kaito, CaptB, Diego Kzañaz, Thilo277, Andrea Vezzali (vezza). Paint: Brandon Amaro (omega13a), Jonathan Redpath, Suleman Siddiqui, japanair772. fgdata: Brett Harrison, Ian (Yves) Tolosa; KLM by Gooneybird |
| 737-700, 737-900 | github.com/omega13a/737-Next-Generation `f0cbdc58213a4a29e3a7b48d87dc8bdabab96458`; wings, tail, engines and gear from the 737-800 above; colours of Alaska and United from fgdata AI/Aircraft/738 and 739; white paint drawn by the makers of this game | The authors of the 737-800 and Brandon Amaro (omega13a). fgdata: Brett Harrison, Ian (Yves) Tolosa |
| 737 MAX 8, MAX 9 | Made from the 737-800 and 737-900 above, with the engine of the A320neo above | The authors of the 737-800, the 737-900 and the A320neo |
| 757-200 | github.com/FGMEMBERS/757-200 `873a9a12ec1a2451ece37dff3bc1fbc888615042`; paint from fgdata AI/Aircraft/757 | Liam Gathercole, Skyop, Isais Prestes, Juuso Tapaninen, John Williams (tikibar), evaair214, Jaap Keuter; wings and engine covers painted by japanair772. fgdata: painter unknown, modified by Brett Harrison |
| 767-300 | fgdata AI/Aircraft/767 | Ian (Yves) Tolosa; an earlier 767 there is by Camil Valiquette and Innis Cunningham. The painters are not named |
| 777-200, 777-300 | github.com/franck-vmd/Boeing-777-Flightgear `cfa61378d1210a33e0520d4459d0baf1cf1511f5`; paint also from fgdata AI/Aircraft/777 | Franck VMD, Syd Adams, Justin Smithies, Karla, Wojciech Kaczmarski, Leszek Tejwan, Joshua Davidson, Jonathan Redpath, Thorsten Brehm, Anders Gidenstam. fgdata: Ian (Yves) Tolosa |
| 787-8, 787-9, 787-10 | github.com/IskenderWang/787-family `02626b5b659d89b9399943ee167bbb0b46f0c871`; United's paint from github.com/naviat-dev/FG-Liveries `eae9eaf1d079afd4a558ad115209d25cf9346205`; paint also from fgdata AI/Aircraft/787 | IskenderWang, Marsdolphin, Pilot2938, Nicolás Castellán, Naviat, Omega95 (Narendran Muraleedharan), Redneck, Jentron, Scotth1, Bicyus, Awexome, Hooray, Zan, Nicky, Thorsten, Oliver T, Joshua W, Makoto Sakaguchi, Thomas Albrecht (radi), Jonathan Redpath, MSA-S23, evaair, gabrielyv, Wesley, Zac. FG-Liveries: Israel Emmanuel. fgdata: Ian (Yves) Tolosa |
| Embraer 175, 190, 195-E2 | github.com/YV3399/E-jet-family-YV `1338d8f4a3cb884171f7136488e069e219d06611`; colours of Air Canada, Alaska, American, Delta and Lufthansa, and KLM on the 175, from fgdata AI/Aircraft/E70 and E90; wings, engines inside, wheels and metal parts drawn by the makers of this game | Gabriel Hernandez (YV3399), D-ECHO, Tobias Dammers, Semir Gebran (CaptB), Stefan Frank, legoboyvldp, Joshua Davidson, Merspieler, Thilo277, derekverbrugge, RenanMsV. First version: Narendran Muraleedharan, Skyop, HanselVB, AndersG, Brandano, Geir, James, Tristan, Chris, Jonathan. Paint: TheOmegaHangar, John Taillor, SP-DAM. fgdata: Ian (Yves) Tolosa |
| ATR 72 | github.com/dogsaysmoo/ATR-72-500 `b764a36f091d7be2b1b8f6e3dd69a91b78b8411b` | Ryan Miller, dogsaysmoo, Keiran Smith |
| 757 freighter | Shape, wings and engine covers as the 757-200 above; paint from fgdata AI/Aircraft/757 | The authors of the 757-200. fgdata: painter unknown, modified by Brett Harrison |
| 767 freighter | fgdata AI/Aircraft/767; letters of FedEx from fgdata AI/Aircraft/M11 | Ian (Yves) Tolosa, with parts by jormapaappa1235, tikibar and Joshua Davidson. The painters are not named |
| ATR freighter | As the ATR 72 above; belly of the white one from fgdata AI/Aircraft/AT7 | Ryan Miller. fgdata: Ian Tolosa |
| Cessna 208 | fgdata AI/Aircraft/Cessna208Caravan; letters of FedEx traced from the ATR 72 above | Emmanuel Baranger; letters: Ryan Miller |

New lettering uses Inter and Liberation Sans (SIL Open Font License), DejaVu Sans (its own free licence) and Aileron (CC0).
Every `model.json` begins with a `notice` that says the same for its own type. These notices apply to `meta.json`, `lights.json` and `windows.json` as well.

## What was changed

All on 25 December 2026:

- Turned into glTF. Everything nobody sees from outside is gone, and there are three levels of detail.
- One picture for each airline, smaller and in a new layout.
- Doors, cargo doors and gear cut out and built again, with rooms behind them. They move as maintenance documents, planning manuals and patents describe it. No document confirms the path of the Embraer's passenger doors.
- Pictures whose origin was not certain are gone. Every picture of the A330, the white 737s, and the wings, wheels and metal parts of the Embraers were drawn again by our own scripts. The colours, letters and emblems of the airlines on them come from FlightGear's base package and were drawn again sharper, some with similar free letters. So were United, Alaska and KLM on the 737, and Air Canada, Delta and Lufthansa on the Embraers.
- Wheels made round again, and loose splinters and stray surfaces taken off.
- Several were set level on their wheels again. Some were made from a sister type, longer or shorter: the A320neo family, the 737-900 and the MAX.
- Paint was moved between models of one family, so some registrations are wrong, and a few airlines wear an older paint.
- Freighters: windows closed, large cargo door and hold added, small lettering drawn again. The ATR freighter has a wider body. The Cessna has new wheels, struts and paint. The size and place of FedEx's name on the 767 were not checked against a photo.
- For this game: only the types and paints above, the list `paint` in `meta.json`, the lamps of the freighters in the same `lights.json`, and in `kit.js` a folder to load from (`setBase`), without the parts for the test page.
