
from flask import Flask, jsonify, request
from flask_cors import CORS
from ai_router import get_ai_reply
from database import initialize_database, save_conversation
import os
from storage import initialize_storage, get_storage_status, save_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 21 * 1024 * 1024
def require_api_key():
    expected_key = os.getenv("RAY_API_KEY")
    provided_key = request.headers.get("Authorization", "")

    if not expected_key:
        return False

    return provided_key == f"Bearer {expected_key}"
CORS(app)

initialize_database()
initialize_storage()

@app.route("/")
def home():
    return jsonify({
        "project": "RAY AI",
        "version": "3.2",
        "status": "Backend Online",
        "brain": "RAY Own Cloud Brain"
    })

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "database": "initialized",
        "ai_engine": "check_required"
    })

@app.route("/database-test", methods=["POST"])
def database_test():
    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    try:
        save_conversation(
            "RAY database test",
            "Database connection successful"
        )
        return jsonify({
            "database": "working",
            "saved": True
        })
    except Exception:
        app.logger.exception("Database test failed")
        return jsonify({
            "database": "error",
            "saved": False
        }), 500
     
from database import get_conversations

@app.route("/memory", methods=["GET"])
def memory():
    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401    
    try:
        conversations = get_conversations()

        return jsonify({
            "status": "success",
            "total": len(conversations),
            "conversations": conversations
        })
    except Exception:
        app.logger.exception("Memory read failed")
        return jsonify({
            "error": "Memory unavailable"
        }), 500
        
@app.route("/chat", methods=["POST"])
def chat():
    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message required"}), 400

    try:
        reply = get_ai_reply(message)
        save_conversation(message, reply)

        return jsonify({
            "project": "RAY AI",
            "version": "3.2",
            "reply": reply
        })

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "AI engine or database unavailable."
        }), 503
@app.route("/storage/upload", methods=["POST"])
def storage_upload():
    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return jsonify({"error": "File required"}), 400

    try:
        result = save_file(uploaded_file)

        return jsonify({
            "status": "success",
            "storage": "RAY CLOUD",
            "file": result
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        app.logger.exception("File upload failed")
        return jsonify({"error": "Upload failed"}), 500
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
