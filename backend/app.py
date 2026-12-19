
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return jsonify({
        "project": "RAY AI",
        "version": "2.0",
        "status": "Backend Online"
    })

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "ai_brain": "not_connected"
    })

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message required"}), 400

    return jsonify({
        "project": "RAY AI",
        "mode": "demo",
        "reply": "Your message received: " + message,
        "ai_connected": False
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
