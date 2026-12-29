cd "$(dirname "$0")/.."; P="../venv/bin/python -I"
$P dev/b737_body.py omega13a/737-next-generation/Models/737-900.ac b739_body.ac "-4.80,.508,dup" "1.97,.508,del" "-5.5,0,split" "3.45,0,split" | grep -v " x " && $P dev/b738_extra.py xml/b739_body.ac yv3399/737-800yv/Models/ b739 doorsonly && ../venv/bin/python dev/b739_cfg.py && ./make.sh ${1:-b739} | tail -${2:-7}
