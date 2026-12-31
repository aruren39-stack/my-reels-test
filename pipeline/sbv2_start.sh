#!/usr/bin/env bash
# Style-Bert-VITS2 を専用の場所に入れて、読み上げサーバーを起動する（GitHub Actions 用）。 usage: bash pipeline/sbv2_start.sh [モデル名]
# このキットの道具と混ざらないように、Python の環境を分ける
set -euo pipefail
cd "$(dirname "$0")/.."
export SBV2_MODEL="${1:-jvnv-M2-jp}"
V="${RUNNER_TEMP:-/tmp}/sbv2"; LOG="$V/server.log"
pip install -q uv
uv venv -q --python 3.11 "$V/venv"
uv pip install -q --python "$V/venv/bin/python" --index-url https://download.pytorch.org/whl/cpu "torch==2.7.1"
uv pip install -q --python "$V/venv/bin/python" -r pipeline/sbv2_requirements.txt
nohup "$V/venv/bin/python" pipeline/sbv2_server.py > "$LOG" 2>&1 &
pid=$!
for _ in $(seq 1 300); do
  if curl -sf "http://127.0.0.1:${SBV2_PORT:-50022}/" > /dev/null; then grep -E '^(model|weights):' "$LOG"; exit 0; fi
  kill -0 "$pid" 2>/dev/null || break
  sleep 2
done
echo "Style-Bert-VITS2 を起動できませんでした"; tail -40 "$LOG"; exit 1
