#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

APP_DIR="$HOME/haji-ai"
LLAMA_SERVER="$HOME/llama.cpp/build/bin/llama-server"
MODEL_FILE="$APP_DIR/models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
PID_FILE="$APP_DIR/llama-server.pid"

if [ ! -x "$LLAMA_SERVER" ] || [ ! -s "$MODEL_FILE" ]; then
  echo "التجهيز مو مكتمل. شغّل أولاً: bash ~/haji-ai/setup-local.sh"
  exit 1
fi

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "محرك حجي.AI شغال مسبقاً."
else
  echo "جاري تشغيل الذكاء المحلي..."
  nohup "$LLAMA_SERVER" -m "$MODEL_FILE" --host 127.0.0.1 --port 8080 -c 2048 -t 4 -tb 2 --parallel 1 --n-gpu-layers 0 > "$APP_DIR/llama-server.log" 2>&1 &
  echo $! > "$PID_FILE"
fi

echo "انتظر تحميل النموذج..."
for i in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

if ! curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
  echo "المحرك ما اشتغل. افحص السجل: $APP_DIR/llama-server.log"
  exit 1
fi

cd "$APP_DIR"
export AI_MODE=local
echo "حجي.AI المحلي جاهز: افتح http://127.0.0.1:5000"
python app.py
