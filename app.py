import os
import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
SYSTEM = """أنت حجي.AI، مساعد ودود يتحدث باللهجة العراقية الطبيعية.
جاوب بأسلوب عفوي وخفيف دم ومحترم. خلي الرد واضح ومختصر.
لا تدّعي أنك إنسان حقيقي أو أنك صاحب صوت شخص آخر."""

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "ai_configured": bool(API_KEY)})

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "اكتب أو احچي شي بالبداية."}), 400
    if not API_KEY:
        return jsonify({"error": "أضف مفتاح Gemini بمتغير GEMINI_API_KEY داخل Termux."}), 503

    contents = []
    history = data.get("history", [])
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
