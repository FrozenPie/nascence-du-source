#!/bin/bash
# sequential: one hub at a time, one request at a time
cd C:/Nascence
D=docs/lab/moe_bench/ramses
H=http://LAN-HOST
python -u scripts/code_bench_hub.py --base-url $H:11437 --out $D/granite3.1-moe_3b_11437.json > $D/granite.log 2>&1
python -u scripts/code_bench_hub.py --base-url $H:11436 --out $D/falcon3_7b_11436.json > $D/falcon.log 2>&1
python -u scripts/code_bench_hub.py --base-url $H:11441 --out $D/command-r7b_11441.json > $D/commandr.log 2>&1
python -u scripts/code_bench_hub.py --base-url $H:11444 --max-tokens 4096 --out $D/deepseek-r1_7b_11444.json > $D/deepseek.log 2>&1
python -u scripts/code_bench_hub.py --base-url $H:11438 --out $D/mixtral_8x7b_11438.json > $D/mixtral.log 2>&1
echo ALLDONE > $D/alldone.flag
