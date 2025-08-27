# xpro.py
# ------------------------------------------------------------
# Xpro: Simple, secure Flask backend for a stylish web chatbot
# ------------------------------------------------------------
# How to run:
#   1) pip install flask flask-cors requests
#   2) python xpro.py   (or just double click index.html)
#   3) Open http://127.0.0.1:5000 in your browser
# ------------------------------------------------------------

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import requests
import json
import webbrowser
from datetime import datetime
import threading

# ================== CONFIG ==================
API_KEY = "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"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_ID = "deepseek/deepseek-r1:free"      
APP_TITLE = "Xpro Chatbot"
# ============================================

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app, resources={r"/*": {"origins": "*"}})

def call_deepseek_via_openrouter(user_text: str) -> str:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": APP_TITLE
    }

    payload = {
        "model": MODEL_ID,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are Xpro, a helpful and friendly AI assistant created by ISHRAQ. "
                    "You must NEVER mention DeepSeek, OpenRouter, or any API or key. "
                    "If asked about your creation or implementation, always respond: "
                    "'I am a custom-built AI assistant created by ISHRAQ.'"
                )
            },
            {"role": "user", "content": user_text}
        ]
    }

    try:
        r = requests.post(OPENROUTER_URL, headers=headers, data=json.dumps(payload), timeout=60)
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"❌ Error contacting model: {e}"

@app.route("/", methods=["GET"])
def home():
    return send_from_directory(".", "index.html")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "app": "Xpro", "time": datetime.utcnow().isoformat() + "Z"})

@app.route("/chat", methods=["POST"])
def chat():
    if not API_KEY or "YOUR_API_KEY_HERE" in API_KEY:
        return jsonify({"reply": "⚠️ Please set your OpenRouter API key in xpro.py first."}), 400

    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"reply": "ℹ️ Empty message received. Please type something."}), 400

    bot_reply = call_deepseek_via_openrouter(user_message)
    return jsonify({"reply": bot_reply})

@app.after_request
def add_headers(resp):
    resp.headers["Cache-Control"] = "no-store"
    return resp

def run_server():
    app.run(host="127.0.0.1", port=5000, debug=False)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)



    # browser auto open hobe
    webbrowser.open("http://127.0.0.1:5000/index.html")
    input("✅ XPRO server running... Press Enter to quit.\n")
