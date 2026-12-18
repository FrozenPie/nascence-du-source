export PATH="/c/Users/USER/AppData/Local/Programs/Ollama/lib/ollama/cuda_v12:$PATH"  # CUDA 12 runtime DLLs for ggml-cuda (no toolkit installed)
# usage: run_sweep.sh <gguf> <tag> <ncmoe list...>
G=$1; TAG=$2; shift 2
for N in "$@"; do
  OUT=S_${TAG}_ncmoe${N}
  nvidia-smi -lms 200 --query-gpu=memory.used --format=csv,noheader,nounits > ${OUT}.vram 2>/dev/null &
  SP=$!
  C:/llama.cpp/bin/llama-bench.exe -m C:/llama_models/moe_bench/$G.gguf -ngl 99 -ncmoe $N -fa 1 -t 24 -p 560,1900,4000 -n 128 -r 2 -o json > ${OUT}.json 2> ${OUT}.err
  echo "$TAG ncmoe=$N exit=$? vram_peak=$(sort -n ${OUT}.vram | tail -1)"
  taskkill //F //PID $SP >/dev/null 2>&1; kill $SP 2>/dev/null
done
