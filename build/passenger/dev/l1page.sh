#!/bin/bash
# l1page.sh: a copy of the page that always draws the middle detail level (for close pictures of it)
S=/work; rm -rf $S/p4_l1; cp -r $S/p4 $S/p4_l1; sed -i "s/const l = detail === 'full' ? 0/const l = 1; const l_ = detail === 'full' ? 0/" $S/p4_l1/kit.js
