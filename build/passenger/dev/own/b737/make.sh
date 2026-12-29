#!/bin/sh
# Makes every picture of this folder again, in this order (about 6 minutes; needs only the shapes in full/, glb/fgai/b738.glb and b739.glb and the fgdata sheets AI/Aircraft/738 and 739).
cd "$(dirname "$0")" && P=../../../../venv/bin/python
for s in art_title art_alaska art_globe art_tui art_small geom paint set_cfg; do echo "== $s"; $P -I $s.py || exit 1; done
