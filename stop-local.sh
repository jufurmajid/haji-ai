#!/data/data/com.termux/files/usr/bin/bash
APP_DIR="$HOME/haji-ai"
PID_FILE="$APP_DIR/llama-server.pid"
if [ -f "$PID_FILE" ]; then
  PID="$(cat "$PID_FILE")"
  kill "$PID" 2>/dev/null || true
  rm -f "$PID_FILE"
  echo "تم إيقاف محرك حجي.AI."
else
  echo "محرك حجي.AI مو شغال."
fi
