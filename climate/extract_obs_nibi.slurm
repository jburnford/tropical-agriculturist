#!/bin/bash
# Observation extraction (extract_observations.py) with Qwen3.8-27B-FP8 behind vLLM on one Nibi H100.
# Same model and revision as the Trillium NER run (../ner/extract.slurm); vLLM from the chandra2 venv
# (0.17.1) instead of the 0.17.0 container. Expects (via --export): IN, OUT (paths under $BASE).
#SBATCH --gres=gpu:h100:1
#SBATCH --cpus-per-task=12
#SBATCH --mem=128G
#SBATCH --time=1:30:00
#SBATCH --job-name=ta-obs
#SBATCH --output=/scratch/jic823/tropical/climate/logs/%x-%j.out
set -uo pipefail
BASE=/scratch/jic823/tropical/climate
VENV=/project/def-jic823/chandra2/venv
MODEL=/scratch/jic823/hf_cache/hub/models--Qwen--Qwen3.8-27B-FP8/snapshots/017b9c7af6b5689d5dd426a76e0bc077eb5ca20a
MAX_MODEL_LEN=32768

export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export XDG_CACHE_HOME="/scratch/$USER/.cache"
export VLLM_CACHE_ROOT="$XDG_CACHE_HOME/vllm" FLASHINFER_WORKSPACE_BASE="$XDG_CACHE_HOME/flashinfer"
mkdir -p "$VLLM_CACHE_ROOT" "$FLASHINFER_WORKSPACE_BASE"
module load python/3.11 gcc opencv/4.13.0 cuda/12.9
source "$VENV/bin/activate"

echo "[job] node=$(hostname) job=$SLURM_JOB_ID in=$IN out=$OUT $(date -Is)"
echo "[job] md5 $(md5sum $BASE/extract_observations.py | cut -c1-8) extract_observations.py; $(md5sum $IN | cut -c1-8) $(basename $IN)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null
[ -d "$MODEL" ] || { echo "[job] no model at $MODEL"; exit 1; }

PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1]);s.close()')
SLOG="$BASE/logs/vllm-obs-$SLURM_JOB_ID.log"
vllm serve "$MODEL" \
    --host 127.0.0.1 --port "$PORT" \
    --served-model-name qwen38 \
    --max-model-len "$MAX_MODEL_LEN" \
    --max-num-seqs 32 \
    --gpu-memory-utilization 0.90 \
    --enable-prefix-caching \
    --limit-mm-per-prompt '{"image":0,"video":0}' \
    > "$SLOG" 2>&1 &
VLLM_PID=$!
cleanup() { kill "$VLLM_PID" 2>/dev/null || true; wait "$VLLM_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM

READY=0
for i in $(seq 1 120); do
    code=$(curl -s -m 5 -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT}/v1/models" 2>/dev/null || echo 000)
    if [ "$code" = "200" ]; then READY=1; echo "[job] server ready after $((i*10))s"; break; fi
    if ! kill -0 "$VLLM_PID" 2>/dev/null; then echo "[job] SERVER DIED during startup"; tail -40 "$SLOG"; exit 1; fi
    sleep 10
done
[ "$READY" -eq 1 ] || { echo "[job] server not ready in 20 min"; tail -40 "$SLOG"; exit 1; }

python3 "$BASE/extract_observations.py" --base-url "http://127.0.0.1:${PORT}/v1" --model qwen38 \
    --in "$IN" --out "$OUT" --parallel 32
echo "[job] done $(date -Is) exit=$?"
