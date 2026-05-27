import json
import math
import re
from collections import Counter
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

try:
    from nltk.stem import PorterStemmer
    from nltk.tokenize import word_tokenize
except ImportError:
    PorterStemmer = None
    word_tokenize = None


BASE_DIR = Path(__file__).resolve().parent
FAQ_PATH = BASE_DIR / "faqs.json"
SIMILARITY_THRESHOLD = 0.18

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
    "you",
    "your",
}

app = Flask(__name__)
stemmer = PorterStemmer() if PorterStemmer else None


def load_faqs():
    with FAQ_PATH.open(encoding="utf-8") as faq_file:
        return json.load(faq_file)


def fallback_stem(token):
    for suffix in ("ing", "edly", "ed", "ly", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[: -len(suffix)]
    return token


def tokenize(text):
    if word_tokenize:
        try:
            return word_tokenize(text)
        except LookupError:
            pass
    return re.findall(r"[a-zA-Z0-9]+", text)


def preprocess(text):
    tokens = tokenize(text.lower())
    clean_tokens = []

    for token in tokens:
        token = re.sub(r"[^a-z0-9]", "", token)
        if not token or token in STOP_WORDS:
            continue
        clean_tokens.append(stemmer.stem(token) if stemmer else fallback_stem(token))

    return clean_tokens


def build_vector(tokens):
    return Counter(tokens)


def cosine_similarity(vector_a, vector_b):
    common_terms = set(vector_a) & set(vector_b)
    dot_product = sum(vector_a[term] * vector_b[term] for term in common_terms)
    magnitude_a = math.sqrt(sum(value * value for value in vector_a.values()))
    magnitude_b = math.sqrt(sum(value * value for value in vector_b.values()))

    if not magnitude_a or not magnitude_b:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


FAQS = load_faqs()
FAQ_VECTORS = [build_vector(preprocess(item["question"])) for item in FAQS]


def find_best_answer(user_question):
    user_vector = build_vector(preprocess(user_question))
    scored_matches = [
        (cosine_similarity(user_vector, faq_vector), index)
        for index, faq_vector in enumerate(FAQ_VECTORS)
    ]
    best_score, best_index = max(scored_matches, key=lambda match: match[0], default=(0, -1))

    if best_index == -1 or best_score < SIMILARITY_THRESHOLD:
        return {
            "answer": "I am not sure about that yet. Try asking about AI, machine learning, NLP, text preprocessing, or cosine similarity.",
            "confidence": round(best_score, 3),
            "matchedQuestion": None,
        }

    matched_faq = FAQS[best_index]
    return {
        "answer": matched_faq["answer"],
        "confidence": round(best_score, 3),
        "matchedQuestion": matched_faq["question"],
    }


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.get("/api/faqs")
def list_faqs():
    return jsonify({"faqs": FAQS})


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Question is required"}), 400

    return jsonify(find_best_answer(question))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
