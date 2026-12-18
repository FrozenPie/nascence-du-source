# usage: run_ollama_code.sh  (Ollama on :11433, Du down, hubs stopped)
run() { M=$1; TAG=$2; CTX=$3
  python C:/Nascence/scripts/code_bench.py --ollama --base-url http://127.0.0.1:11433 --model "$M" --think off --ctx $CTX --max-tokens 2048 --timeout 900 \
    --out code_ollama_${TAG}_off.json --meta "{\"runtime\":\"ollama\",\"model\":\"$M\",\"ctx\":$CTX,\"hubs\":\"stopped\"}"
  ollama ps 2>&1 | grep -v level= > ps_${TAG}.txt
}
run qwen3.5:9b qwen35_9b 8192
run gemma4:12b gemma4_12b 8192
run phi4:latest phi4 8192
run MichelRosselli/bonsai-27b:latest bonsai27 4096
run qwen2.5-coder:32b qwen25coder32 8192
