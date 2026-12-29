#!/bin/bash
# setup.sh: gets everything that the paint kit needs into work/ beside it: Python's picture tools, free fonts, airline signs, and the shapes of all our aircraft.
# A few minutes and about 500 MB. Git leaves work/ out. Run it again after a model changed.
set -e; cd "$(dirname "$0")"; mkdir -p work/{geo,cache,fonts,out,photos,npm}
[ -x work/venv/bin/python ] || python3 -m venv work/venv
work/venv/bin/python -m pip install -q numpy scipy pillow
FONTS="amiri archivo arimo barlow barlow-condensed cairo cinzel comfortaa cormorant-garamond dm-sans eb-garamond encode-sans exo-2 figtree great-vibes inter josefin-sans jost kumbh-sans lato libre-baskerville lora marcellus merriweather michroma montserrat mulish nunito nunito-sans open-sans orbitron oswald philosopher playfair-display poppins quicksand raleway red-hat-display roboto rubik saira source-sans-3 tenor-sans tinos titillium-web ubuntu-sans urbanist varela-round work-sans"
if [ ! -d work/npm/node_modules/flyt-wingsuit-symbol ]; then
  echo '{"private":true}' > work/npm/package.json
  (cd work/npm; npm install --silent --no-fund --no-audit --ignore-scripts flyt-wingsuit-logo flyt-wingsuit-symbol $(for f in $FONTS; do echo "@expo-google-fonts/$f"; done))
fi
for f in $FONTS; do for t in work/npm/node_modules/@expo-google-fonts/$f/*/*.ttf; do
  w=$(basename "$(dirname "$t")"); n=${w//[!0-9]/}; case $w in *Italic*) n=$n-italic;; esac; cp "$t" "work/fonts/$f-$n.ttf"
done; done
node dump.mjs ../../assets/aircraft work/geo
echo "Ready. Next: README.md"
