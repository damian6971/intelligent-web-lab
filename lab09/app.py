"""Uruchom: python app.py; potem otwórz http://127.0.0.1:5009/."""
from flask import Flask, jsonify, request, send_from_directory

if __package__:
    from .compare import experiment, predict
else:
    from compare import experiment, predict

app = Flask(__name__)
app.json.ensure_ascii = False


@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")


@app.get("/api/metrics")
def metrics():
    return jsonify({"labels": ["negative", "neutral", "positive"],
                    "reports": experiment()["reports"],
                    "note": "54 sztuczne opinie; powtarzalne końcówki usunięte; test 14 tekstów"})


@app.post("/api/predict")
@app.post("/api/classify/deep")
def api_predict():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify({"text": text, "predictions": predict(text)})


if __name__ == "__main__":
    app.run(debug=True, port=5009)
