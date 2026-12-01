import os
import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
AI_MODE = os.getenv("AI_MODE", "gemini").strip().lower()
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
LOCAL_URL = os.getenv("LOCAL_LLM_URL", "http://127.0.0.1:8080/v1/chat/completions").strip()
SYSTEM = """أنت حجي.AI، مساعد ودود يتحدث باللهجة العراقية الطبيعية.
جاوب بأسلوب عفوي وخفيف دم ومحترم. خلي الرد واضح ومختصر.
لا تدّعي أنك إنسان حقيقي أو أنك صاحب صوت شخص آخر."""

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    local_ready = False
    if AI_MODE == "local":
        try:
            base = LOCAL_URL.rsplit("/v1/", 1)[0]
            local_ready = requests.get(base + "/health", timeout=1.5).ok
        except requests.RequestException:
            pass
    return jsonify({
        "ok": True,
        "ai_mode": AI_MODE,
        "ai_configured": bool(API_KEY) if AI_MODE == "gemini" else local_ready,
        "local_ready": local_ready if AI_MODE == "local" else None
    })

def local_chat(message, history):
    messages = [{"role": "system", "content": SYSTEM}]
    if isinstance(history, list):
        for item in history[-8:]:
            if isinstance(item, dict):
                role = "assistant" if item.get("role") == "assistant" else "user"
                txt = str(item.get("text", "")).strip()
                if txt:
                    messages.append({"role": role, "content": txt[:2500]})
    messages.append({"role": "user", "content": message[:2500]})
    try:
        res = requests.post(
            LOCAL_URL,
            json={
                "model": "local-model",
                "messages": messages,
                "temperature": 0.75,
                "max_tokens": 350,
                "stream": False
            },
            timeout=180
        )
        res.raise_for_status()
        answer = res.json()["choices"][0]["message"]["content"].strip()
        if not answer:
            raise ValueError("empty response")
        return jsonify({"reply": answer})
    except requests.ConnectionError:
        return jsonify({"error": "محرك الذكاء المحلي مو شغال. شغّل start-local.sh أولاً."}), 503
    except requests.Timeout:
        return jsonify({"error": "النموذج أخذ وقت طويل. جرّب رسالة أقصر."}), 504
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return jsonify({"error": "صار خطأ بتشغيل النموذج المحلي. راجع ملف llama-server.log."}), 502

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "اكتب أو احچي شي بالبداية."}), 400
    history = data.get("history", [])

    if AI_MODE == "local":
        return local_chat(message, history)

    if not API_KEY:
        return jsonify({"error": "أضف مفتاح Gemini بمتغير GEMINI_API_KEY داخل Termux."}), 503

    contents = []
    if isinstance(history, list):
        for item in history[-10:]:
            if isinstance(item, dict):
                role = "model" if item.get("role") == "assistant" else "user"
                txt = str(item.get("text", "")).strip()
                if txt:
                    contents.append({"role": role, "parts": [{"text": txt[:4000]}]})
    contents.append({"role": "user", "parts": [{"text": message[:4000]}]})
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.8, "maxOutputTokens": 500}
    }
    try:
        res = requests.post(url, json=payload, timeout=45)
        res.raise_for_status()
        answer = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        return jsonify({"reply": answer})
    except requests.Timeout:
        return jsonify({"error": "تأخر الرد، جرّب مرة ثانية."}), 504
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return jsonify({"error": "تعذر الاتصال بالذكاء الاصطناعي. تأكد من المفتاح والإنترنت."}), 502

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
