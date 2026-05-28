from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from encryptor import process, METHODS

app = Flask(__name__)
CORS(app)

ALLOWED = {"png", "jpg", "jpeg", "bmp", "webp"}


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/methods")
def methods():
    return jsonify({
        "methods": [{"id": k, "name": v[0], "description": v[1]} for k, v in METHODS.items()]
    })


@app.route("/api/process", methods=["POST"])
def process_image():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "Empty filename"}), 400

    ext = f.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED:
        return jsonify({"error": f"Unsupported type. Use: {', '.join(ALLOWED)}"}), 400

    file_bytes = f.read()
    if len(file_bytes) > 10 * 1024 * 1024:
        return jsonify({"error": "File too large. Max 10MB"}), 400

    try:
        key    = int(request.form.get("key", 42))
        method = request.form.get("method", "xor")
        mode   = request.form.get("mode", "encrypt")

        if mode not in ("encrypt", "decrypt"):
            return jsonify({"error": "mode must be encrypt or decrypt"}), 400

        out_bytes, info = process(file_bytes, key, method, mode)
        return jsonify({
            "success": True,
            "image":   base64.b64encode(out_bytes).decode(),
            "format":  "image/png",
            "info":    info,
        })

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Processing failed: {e}"}), 500
