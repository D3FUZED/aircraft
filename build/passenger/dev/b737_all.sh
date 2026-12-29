cd "$(dirname "$0")/.."; P="../venv/bin/python -I"
$P dev/b737_body.py omega13a/737-next-generation/Models/737-700.ac b737_body.ac "-11.02,.508,del" "1.51,.508,del" | grep -v " x " && $P dev/b738_extra.py xml/b737_body.ac yv3399/737-800yv/Models/ b737 doorsonly && ../venv/bin/python dev/b737_cfg.py && ./make.sh b737 | tail -1
