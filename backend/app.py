
import os

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from ai_router import get_ai_reply
from database import (
    initialize_database,
    save_conversation,
    get_conversations,
    save_file_metadata,
    get_files,
    delete_file_metadata
)
from storage import (
    initialize_storage,
    get_storage_status,
    save_file
)

app = Flask(__name__)

# Maximum request size: 21 MB
app.config["MAX_CONTENT_LENGTH"] = 21 * 1024 * 1024

CORS(app)


# API SECURITY
def require_api_key():
    expected_key = os.getenv("RAY_API_KEY")
    provided_key = request.headers.get("Authorization", "")

    if not expected_key:
        return False

    return provided_key == f"Bearer {expected_key}"


# INITIALIZATION
initialize_database()
initialize_storage()


# HOME
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "RAY AI",
        "version": "4.0",
        "status": "Backend Online",
        "system": "RAY CLOUD"
    })


# HEALTH CHECK
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "database": "initialized",
        "storage": "initialized",
        "ai_engine": "check_required"
    })


# DATABASE TEST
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
        return jsonify({"error": "Database error"}), 500


# AI MEMORY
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
        return jsonify({"error": "Memory unavailable"}), 500


# AI CHAT
@app.route("/chat", methods=["POST"])
def chat():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message required"}), 400

    message = message.strip()

    if len(message) > 10000:
        return jsonify({"error": "Message too long"}), 400

    try:
        reply = get_ai_reply(message)
        save_conversation(message, reply)

        return jsonify({
            "project": "RAY AI",
            "version": "4.0",
            "reply": reply
        })

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "AI engine or database unavailable"
        }), 503


# STORAGE STATUS
@app.route("/storage/status", methods=["GET"])
def storage_status():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify(get_storage_status())


# SECURE FILE UPLOAD
@app.route("/storage/upload", methods=["POST"])
def storage_upload():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return jsonify({"error": "File required"}), 400

    try:
        result = save_file(uploaded_file)

save_file_metadata(
    result["file_id"],
    result["filename"],
    result["category"],
    result["size_bytes"]
)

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


# UPLOAD SIZE ERROR
@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(error):
    return jsonify({
        "error": "Request too large",
        "maximum_file_size": "20 MB"
    }), 413



@app.route("/storage/upload", methods=["POST"])
def storage_upload():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return jsonify({"error": "File required"}), 400

    result = None

    try:
        result = save_file(uploaded_file)

        save_file_metadata(
            result["file_id"],
            result["filename"],
            result["category"],
            result["size_bytes"]
        )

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
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
