#!/bin/bash
# private viewing page: ../p4 plus the type b772 (not yet in ../p4/app.js)
D=/work/w4/dev/b77w/page; cd /work/p4; for f in *; do [ $f = app.js ] || ln -sfn /work/p4/$f $D/$f; done
sed "s/b77w: 'Boeing 777-300ER',/b77w: 'Boeing 777-300ER', b772: 'Boeing 777-200ER',/; s/a388: \['Default'/b772: ['Default','KLM','BritishAirways','UnitedAirlines','AirFrance'], a388: ['Default'/; s/'b77w', 'a388'\]/'b77w', 'b772', 'a388']/" app.js > $D/app.js; grep -c b772 $D/app.js
rm -f $D/lights.json; /work/venv/bin/python -I -c "
import json; L=json.load(open('/work/p4/lights.json')); L['types'].setdefault('b772',L['types']['b77w']); json.dump(L,open('$D/lights.json','w'))"
