# go.sh <type> <livery> ... : bake these paints and put them on our own page copy (for trying)
cd "$(dirname "$0")/../../.." && t=$1; shift; ../venv/bin/python -I bake.py $t full/$t liv/$t "$@" && for l in "$@"; do cp liv/$t/$l.webp ../p4_b737/$t/; done
