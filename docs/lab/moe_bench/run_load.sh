export PATH="/c/Users/USER/AppData/Local/Programs/Ollama/lib/ollama/cuda_v12:$PATH"  # CUDA 12 runtime DLLs for ggml-cuda (no toolkit installed)
for m in gemma-4-26B-A4B-it-UD-Q4_K_M Qwen3.6-35B-A3B-Q4_K_M; do
  n=$(echo $m | cut -c1-8)
  C:/llama.cpp/bin/llama-bench.exe -m C:/llama_models/moe_bench/$m.gguf -ngl 99 -ncmoe 99 -fa 1 -t 16,24,32 -p 1100 -n 64 -r 2 -o json > L_${n}_ncmoe99.json 2> L_${n}_ncmoe99.err
  echo "$m exit=$?"
done
