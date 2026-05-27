from pathlib import Path

import requests
from flask import Flask, jsonify, request, send_from_directory


BASE_DIR = Path(__file__).resolve().parent
MYMEMORY_URL = "https://api.mymemory.translated.net/get"

app = Flask(__name__)


def quality_score(match):
    try:
        return float(match.get("quality") or 0)
    except (TypeError, ValueError):
        return 0


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.post("/api/translate")
def translate():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    source_lang = data.get("sourceLang") or "en"
    target_lang = data.get("targetLang") or "hi"

    if not text:
        return jsonify({"error": "Text is required"}), 400

    try:
        response = requests.get(
            MYMEMORY_URL,
            params={"q": text, "langpair": f"{source_lang}|{target_lang}"},
            timeout=15,
        )
        response.raise_for_status()
        result = response.json()
    except requests.RequestException:
        return jsonify({"error": "Translation service failed"}), 502
    except ValueError:
        return jsonify({"error": "Translation service returned invalid JSON"}), 502

    matches = result.get("matches") or []
    best_match = max(matches, key=quality_score, default={})
    translated_text = (
        best_match.get("translation")
        or result.get("responseData", {}).get("translatedText")
    )
    if not translated_text:
        return jsonify({"error": "No translation returned"}), 502

    return jsonify({"translatedText": translated_text})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
