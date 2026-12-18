export PATH="/c/Users/USER/AppData/Local/Programs/Ollama/lib/ollama/cuda_v12:$PATH"  # CUDA 12 runtime DLLs for ggml-cuda (no toolkit installed)
# usage: run_code.sh <gguf> <tag> <think>
G=$1; TAG=$2; TH=$3; PORT=8099
C:/llama.cpp/bin/llama-server.exe -m C:/llama_models/moe_bench/$G.gguf -ngl 99 -ncmoe ${NCMOE:-99} -fa on -t 24 -c 8192 --port $PORT --jinja > srv_$TAG.log 2>&1 &
SP=$!
for i in $(seq 1 120); do curl -s http://127.0.0.1:$PORT/health | grep -q ok && break; sleep 3; done
python C:/Nascence/scripts/code_bench.py --base-url http://127.0.0.1:$PORT --model $TAG --think $TH --max-tokens 4096 --timeout 600 --out code_${TAG}_${TH}${ONLY:+_only}.json ${ONLY:+--only $ONLY} --meta "{\"gguf\":\"$G\",\"ngl\":99,\"ncmoe\":${NCMOE:-99},\"threads\":24,\"ctx\":8192,\"hubs\":\"stopped\"}"
kill $SP 2>/dev/null; taskkill //F //IM llama-server.exe >/dev/null 2>&1
