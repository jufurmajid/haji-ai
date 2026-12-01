#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

APP_DIR="$HOME/haji-ai"
LLAMA_DIR="$HOME/llama.cpp"
MODEL_DIR="$APP_DIR/models"
MODEL_FILE="$MODEL_DIR/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
MODEL_URL="https://huggingface.co/second-state/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf?download=true"

echo "== تجهيز حجي.AI المحلي =="
if [ ! -d "$APP_DIR" ]; then
  echo "ما لكيت مجلد ~/haji-ai. نزّل المشروع أولاً من GitHub."
  exit 1
fi

pkg update -y
pkg install -y git cmake clang make libandroid-spawn curl

if [ ! -d "$LLAMA_DIR/.git" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "$LLAMA_DIR"
else
  git -C "$LLAMA_DIR" pull --ff-only
fi

echo "== بناء محرك الذكاء الاصطناعي (قد يستغرق وقتاً) =="
cd "$LLAMA_DIR"
cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF
cmake --build build --target llama-server -j1

mkdir -p "$MODEL_DIR"
if [ ! -s "$MODEL_FILE" ]; then
  echo "== تنزيل النموذج المحلي (حوالي 400 ميغابايت) =="
  curl -L --fail --retry 3 "$MODEL_URL" -o "$MODEL_FILE"
fi

echo
echo "اكتمل التجهيز الأولي."
echo "شغّل حجي.AI بالأمر: bash ~/haji-ai/start-local.sh"
