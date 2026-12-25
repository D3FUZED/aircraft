#!/bin/bash
# install.sh <page folder> <types...>: put finished types on the page. Safe when several people do it at once.
P=$1; shift; cd "$(dirname "$0")"
for t in "$@"; do mkdir -p $P/$t; cp n/$t/model.json $P/$t/model.json
( flock 9; node -e "const f=require('fs'),P='$P',a=JSON.parse(f.readFileSync('n/$t/meta.json')),b=JSON.parse(f.readFileSync(P+'/meta.json'));b['$t']=a;f.writeFileSync(P+'/meta.tmp',JSON.stringify(b));f.renameSync(P+'/meta.tmp',P+'/meta.json')" ) 9>/work/w4/.lock; done
../venv/bin/python -I notice.py $P # the licence and the authors, inside every model.json
