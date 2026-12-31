from flask import Flask, jsonify, request
from flask_cors import CORS

from analyzer import TOPICS, analyze

app = Flask(__name__)
CORS(app, origins=["https://kalaiyarasi-1420.github.io"])


@app.get("/")
def home():
    return "BriefReady backend is running"


@app.post("/api/analyze")
def analyze_route():
    data = request.get_json(silent=True)
    text = data.get("text") if isinstance(data, dict) else None
    if not isinstance(text, str) or not text.strip() or len(text) > 5000:
        return jsonify(error="Send 1 to 5000 characters in 'text'."), 400
    answers = data.get("answers", {})
    if not isinstance(answers, dict) or not all(
        topic in TOPICS and isinstance(a, str) and 0 < len(a.strip()) <= 500
        for topic, a in answers.items()
    ):
        return jsonify(error="Invalid 'answers'."), 400
    return jsonify(analyze(text, answers))


if __name__ == "__main__":
    app.run(debug=True)
