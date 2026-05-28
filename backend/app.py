from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import io
import base64
from encryptor import process, METHODS

app = Flask(__name__)
CORS(app)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}
MAX_FILE_SIZE_MB = 10


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "Image Encryptor API"})


@app.route("/api/methods", methods=["GET"])
def get_methods():
    """Return all available encryption methods."""
    return jsonify({
        "methods": [
            {"id": k, "name": v[0], "description": v[1]}
            for k, v in METHODS.items()
        ]
    })


@app.route("/api/process", methods=["POST"])
def process_image():
    
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if not file or file.filename == "":
        return jsonify({"error": "Empty file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": f"File type not allowed. Use: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

    file_bytes = file.read()
    if len(file_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        return jsonify({"error": f"File too large. Max {MAX_FILE_SIZE_MB}MB"}), 400

    try:
        key    = int(request.form.get("key", 42))
        method = request.form.get("method", "xor")
        mode   = request.form.get("mode", "encrypt")

        if mode not in ("encrypt", "decrypt"):
            return jsonify({"error": "mode must be 'encrypt' or 'decrypt'"}), 400

        output_bytes, info = process(file_bytes, key, method, mode)

        b64 = base64.b64encode(output_bytes).decode("utf-8")

        return jsonify({
            "success": True,
            "image":   b64,
            "format":  "image/png",
            "info":    info,
        })

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500


if __name__ == "__main__":
    print("\n  Image Encryptor API running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
