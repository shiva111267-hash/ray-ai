
import os

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from ai_router import get_ai_reply
from database import (
    initialize_database,
    save_conversation,
    get_conversations,
    search_conversations,
    save_file_metadata,
    get_files
)
from storage import (
    initialize_storage,
    get_storage_status,
    save_file
)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 21 * 1024 * 1024

CORS(app)

# -------------------------
# SECURITY
# -------------------------

def require_api_key():
    expected_key = os.getenv("RAY_API_KEY")
    provided_key = request.headers.get("Authorization", "")

    if not expected_key:
        return False

    return provided_key == f"Bearer {expected_key}"


# -------------------------
# INITIALIZATION
# -------------------------

initialize_database()
initialize_storage()


# -------------------------
# HOME
# -------------------------

@app.route("/")
def home():
    return jsonify({
        "project": "RAY AI",
        "version": "7.0",
        "status": "Backend Online",
        "system": "RAY CLOUD"
    })


# -------------------------
# HEALTH
# -------------------------

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "database": "initialized",
        "storage": "initialized",
        "ai_engine": "check_required"
    })


# -------------------------
# DATABASE TEST
# -------------------------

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


# -------------------------
# AI MEMORY
# -------------------------


@app.route("/memory/search", methods=["GET"])
def memory_search():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Search query required"}), 400

    if len(query) > 200:
        return jsonify({"error": "Search query too long"}), 400

    try:
        results = search_conversations(query)

        return jsonify({
            "status": "success",
            "query": query,
            "total": len(results),
            "results": results
        })

    except Exception:
        app.logger.exception("Memory search failed")
        return jsonify({
            "error": "Memory search unavailable"
        }), 500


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


# -------------------------
# AI CHAT
# -------------------------


@app.route("/chat", methods=["POST"])
def chat():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not isinstance(message, str):
        return jsonify({"error": "Message must be text"}), 400

    message = message.strip()

    if not message:
        return jsonify({"error": "Message required"}), 400

    if len(message) > 10000:
        return jsonify({"error": "Message too long"}), 400

    try:
        history = get_conversations(limit=5)
        history.reverse()

        context = ""

        for item in history:
            context += (
                "\nPrevious user: "
                + item["message"][:2000]
                + "\nPrevious assistant: "
                + item["reply"][:2000]
                + "\n"
            )

        prompt = (
            "Use the following previous conversation only when "
            "relevant to the user's new message.\n"
            + context
            + "\nCurrent user message:\n"
            + message
        )

        reply = get_ai_reply(prompt)

        save_conversation(message, reply)

        return jsonify({
            "project": "RAY AI",
            "version": "10.0",
            "memory_context": len(history),
            "reply": reply
        })

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "AI engine or database unavailable"
        }), 503



# -------------------------
# STORAGE STATUS
# -------------------------

@app.route("/storage/status", methods=["GET"])
def storage_status():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    try:
        status = get_storage_status()

        # Do not expose internal server paths.
        status.pop("local_path", None)

        return jsonify(status)

    except Exception:
        app.logger.exception("Storage status failed")
        return jsonify({
            "error": "Storage unavailable"
        }), 500


# -------------------------
# STORAGE UPLOAD
# -------------------------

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
        return jsonify({
            "error": "Upload failed"
        }), 500


# -------------------------
# STORAGE FILE LIST
# -------------------------

@app.route("/storage/files", methods=["GET"])
def storage_files():

    if not require_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    try:
        files = get_files()

        return jsonify({
            "status": "success",
            "total": len(files),
            "files": files
        })

    except Exception:
        app.logger.exception("File listing failed")
        return jsonify({
            "error": "Could not list files"
        }), 500


# -------------------------
# ERROR HANDLERS
# -------------------------

@app.errorhandler(RequestEntityTooLarge)
def file_too_large(error):
    return jsonify({
        "error": "Request exceeds 21 MB limit"
    }), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "error": "Internal server error"
    }), 500


# -------------------------
# LOCAL START
# -------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
