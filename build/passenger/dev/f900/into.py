# into.py <page folder> <game folder>: puts both Falcon 900 (f900 with winglets, f90p with plain wing tips) into a game folder: the shape with its notice, the white picture, and its entries in meta.json, lights.json, engines.json, wings.json and windows.json. Run it after every all.sh; it can be run again.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../own-jets'); from togame import FREE, put
page, game = sys.argv[1:3]
NOTICE = f"Dassault Falcon 900, for the game Mind the Wings. Drawn by the makers of the game on 29 December 2026: every surface was worked out from measures, with the maker's published sizes and the type certificate as the frame and photos that were only looked at and measured. Nothing is copied from another model, a photo or a drawing. The pictures beside it are drawn new as well. {FREE} Names of makers and airlines belong to their owners, who have nothing to do with this game."
for T in ('f900', 'f90p'):
    if os.path.exists(f'{page}/{T}/model.json') and os.path.exists(f'{HERE}/{T}.game.json'): put(page, game, T, NOTICE, f'{HERE}/{T}.game.json')
    else: print('not made yet:', T)
