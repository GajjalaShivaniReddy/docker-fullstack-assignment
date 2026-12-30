import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "submissions.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_submissions():
    """Load persisted submissions from disk."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_submissions(submissions):
    """Persist submissions list to disk."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(submissions, f, indent=2)


@app.after_request
def add_cors_headers(response):
    """Allow cross-origin requests from the Express frontend."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/", methods=["GET"])
def home():
    """Welcome page for the Flask backend service."""
    count = len(load_submissions())
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <title>Flask Backend | Docker Assignment</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                background: #0f172a;
                color: #e2e8f0;
                display: flex;
                justify-content: center;
                padding: 48px 20px;
                margin: 0;
            }
            .card {
                max-width: 600px;
                width: 100%;
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 32px;
                box-shadow: 0 12px 30px rgba(0,0,0,0.3);
            }
            h1 { margin-top: 0; color: #38bdf8; }
            .badge {
                display: inline-block;
                background: #065f46;
                color: #6ee7b7;
                padding: 4px 10px;
                border-radius: 999px;
                font-size: 13px;
                font-weight: 600;
            }
            ul { line-height: 1.9; padding-left: 20px; }
            code { background: #0f172a; padding: 2px 6px; border-radius: 4px; color: #7dd3fc; }
            a { color: #38bdf8; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="card">
            <span class="badge">Backend Online</span>
            <h1>Flask Backend Service</h1>
            <p>Containerized API powering the Node.js/Express frontend for the Tutedude Docker DevOps Assignment.</p>
            <p><strong>Stored Submissions:</strong> {{ count }}</p>
            <h3>Available Endpoints</h3>
            <ul>
                <li><code>GET /health</code> — <a href="/health">Health check JSON</a></li>
                <li><code>GET /submissions</code> — <a href="/submissions">View all stored submissions</a></li>
                <li><code>POST /submit</code> — Submit To-Do item form data</li>
                <li><code>POST /submittodoitem</code> — Alias for Flask Assignment 2 compatibility</li>
                <li><code>POST /process</code> — JSON greeting endpoint (reference repo compatibility)</li>
            </ul>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_content, count=count)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint used by Docker Compose and the frontend."""
    submissions = load_submissions()
    return jsonify({
        "status": "healthy",
        "service": "flask-backend",
        "submissions_count": len(submissions),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@app.route("/process", methods=["POST", "OPTIONS"])
def process():
    """Compatibility endpoint matching reference repo https://github.com/Toto3107/flaskp."""
    if request.method == "OPTIONS":
        return "", 204
    data = request.get_json(silent=True) or request.form
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Field 'name' is required."}), 400
    return jsonify({"message": f"Hello {name}! Data received successfully."}), 200


@app.route("/submit", methods=["POST", "OPTIONS"])
@app.route("/submittodoitem", methods=["POST", "OPTIONS"])
def submit_item():
    """Handle To-Do / user form submission from the Express frontend."""
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or request.form

    item_name = (data.get("itemName") or data.get("name") or "").strip()
    item_description = (data.get("itemDescription") or data.get("description") or "").strip()
    item_id = (data.get("itemId") or "").strip()
    item_uuid = (data.get("itemUuid") or "").strip() or str(uuid.uuid4())
    item_hash = (data.get("itemHash") or "").strip()
    submitted_by = (data.get("submittedBy") or "").strip()
    email = (data.get("email") or "").strip()

    if not item_name or not item_description:
        return jsonify({
            "status": "error",
            "error": "Both Item Name and Item Description are required."
        }), 400

    if not item_hash:
        raw = f"{item_id}:{item_name}:{item_uuid}".encode("utf-8")
        item_hash = hashlib.sha256(raw).hexdigest()[:16]

    submissions = load_submissions()
    record = {
        "itemId": item_id or f"ITEM-{len(submissions) + 1:03d}",
        "itemUuid": item_uuid,
        "itemHash": item_hash,
        "itemName": item_name,
        "itemDescription": item_description,
        "submittedBy": submitted_by or "Anonymous",
        "email": email,
        "createdAt": datetime.now(timezone.utc).isoformat()
    }

    submissions.insert(0, record)
    save_submissions(submissions)

    greeting = f"Hello {record['submittedBy']}! " if submitted_by else ""
    return jsonify({
        "status": "success",
        "message": f"{greeting}To-Do item '{item_name}' saved successfully by Flask backend.",
        "data": record,
        "total_submissions": len(submissions)
    }), 201


@app.route("/submissions", methods=["GET"])
def get_submissions():
    """Return all submitted To-Do items."""
    submissions = load_submissions()
    return jsonify({
        "count": len(submissions),
        "submissions": submissions
    }), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
