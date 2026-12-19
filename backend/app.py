
from flask import Flask, jsonify, request
from flask_cors import CORS
from ai_router import get_ai_reply

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return jsonify({
        "project": "RAY AI",
        "version": "3.0",
        "status": "Backend Online",
        "brain": "Hybrid Router"
    })

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "ai_brain": "hybrid_router_ready"
    })

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message required"}), 400

    try:
        reply = get_ai_reply(message)
        return jsonify({
            "project": "RAY AI",
            "version": "3.0",
            "reply": reply
        })
    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "AI engine is not connected yet."
        }), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
