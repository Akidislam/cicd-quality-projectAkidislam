"""
app.py
Minimal Flask application.

Secrets management (Part 4):
- No API keys / DB passwords are hardcoded anywhere in this file.
- All secrets are read from environment variables at runtime.
- In CI/CD, these environment variables are injected via GitHub Actions
  "Secrets" (Settings > Secrets and variables > Actions) - see .github/workflows/ci.yml
- Locally, copy .env.example to .env and fill in real values (.env is git-ignored).
"""

import os
from flask import Flask, jsonify, request

from calculator import add, subtract, multiply, divide, is_palindrome, average

app = Flask(__name__)

# ---- Secrets loaded from environment (never hardcoded) ----
API_KEY = os.environ.get("API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.get_json(silent=True) or {}
    op = data.get("operation")
    a = data.get("a")
    b = data.get("b")

    if op is None or a is None or b is None:
        return jsonify({"error": "operation, a and b are required"}), 400

    try:
        a, b = float(a), float(b)
        if op == "add":
            result = add(a, b)
        elif op == "subtract":
            result = subtract(a, b)
        elif op == "multiply":
            result = multiply(a, b)
        elif op == "divide":
            result = divide(a, b)
        else:
            return jsonify({"error": f"unsupported operation: {op}"}), 400
        return jsonify({"result": result}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/palindrome", methods=["GET"])
def palindrome():
    text = request.args.get("text", "")
    return jsonify({"text": text, "is_palindrome": is_palindrome(text)}), 200


@app.route("/average", methods=["POST"])
def average_endpoint():
    data = request.get_json(silent=True) or {}
    numbers = data.get("numbers", [])
    try:
        result = average(numbers)
        return jsonify({"result": result}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    # Port/debug also configurable via env for flexibility across environments
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
