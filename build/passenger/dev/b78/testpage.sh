#!/bin/bash
# a private copy of the page on which the new 787 liveries can be chosen (use with PAGE=dev/b78/page)
cd "$(dirname "$0")"; rm -rf page; mkdir page; P=$(cd ../../../p4; pwd); for f in $P/*; do ln -s $f page/; done; rm page/app.js
sed -e "s/b789: \['Default', 'JAL', 'KLM', 'BritishAirways', 'UnitedAirlines', 'AirCanada'\]/b789: ['Default', 'JAL', 'KLM', 'BritishAirways', 'UnitedAirlines', 'AirCanada', 'AmericanAirlines']/" -e "s/b788: \['Default', 'UzbekistanAirways', 'LOT'\]/b788: ['Default', 'UzbekistanAirways', 'LOT', 'JAL', 'UnitedAirlines']/" $P/app.js > page/app.js; grep -o "b78[89x]: \[[^]]*\]" page/app.js
