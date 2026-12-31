"""Lab 10: jeden interfejs i API dla modeli oraz indeksu z wcześniejszych zajęć."""
from html import escape
import os
from pathlib import Path
import sys

from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# lab02/recommender.py wczytuje movies.csv ścieżką względną, więc tymczasowo przełączamy CWD.
_prev_cwd = os.getcwd()
try:
    os.chdir(ROOT / "lab02")
    from lab02.recommender import df as movies, recommend as by_content  # noqa: E402
finally:
    os.chdir(_prev_cwd)

from lab03.recommender import matrix as ratings, recommend as by_user  # noqa: E402
from lab06.search_engine import documents, search  # noqa: E402
from lab08.classifier import classify  # noqa: E402

app = Flask(__name__)
app.json.ensure_ascii = False


@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")


@app.get("/project")
@app.get("/plan")
def project_docs():
    name = "PLAN.md" if request.path == "/plan" else "README.md"
    content = escape((Path(app.root_path) / name).read_text(encoding="utf-8"))
    return (f'<!doctype html><html lang="pl"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{name} · Lab 10</title>'
            '<style>body{max-width:900px;margin:3rem auto;padding:0 1.5rem;background:#0e2027;'
            'color:#d7f6f3;font:17px/1.6 system-ui}a{color:#ff82ac}pre{white-space:pre-wrap;'
            'overflow-wrap:anywhere;font:inherit}</style><a href="/">← Lab 10</a>'
            f'<pre>{content}</pre></html>')


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "movies": len(movies), "users": len(ratings),
                    "articles": len(documents), "services": ["content", "collaborative", "search", "feedback"]})


@app.get("/api/catalog")
def catalog():
    categories = sorted({doc["source"] for doc in documents})
    return jsonify({"movies": sorted(movies["title"].tolist()),
                    "users": sorted(ratings.index.tolist()),
                    "categories": categories})


def top_n():
    try:
        count = int(request.args.get("top_n", "5"))
    except ValueError:
        return None
    return count if 1 <= count <= 10 else None


@app.get("/api/recommend/content")
def content_recommend():
    title = request.args.get("title", "").strip()
    count = top_n()
    if not title or count is None:
        return jsonify({"error": "podaj title i top_n od 1 do 10"}), 400
    result = by_content(title, top_n=count)
    return jsonify({"query": title, "results": result}) if result is not None else (
        jsonify({"error": "nie znam takiego filmu"}), 404)


@app.get("/api/recommend/collaborative")
def collaborative_recommend():
    user = request.args.get("user", "").strip()
    count = top_n()
    if not user or count is None:
        return jsonify({"error": "podaj user i top_n od 1 do 10"}), 400
    result = by_user(user, top_n=count)
    return jsonify({"query": user, "results": result}) if result is not None else (
        jsonify({"error": "nie znam takiego użytkownika"}), 404)


@app.get("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    count = top_n()
    if not query or len(query) > 200 or count is None:
        return jsonify({"error": "podaj q (1-200 znaków) i top_n od 1 do 10"}), 400
    category = request.args.get("category", "").strip()
    categories = {doc["source"] for doc in documents}
    if category and category not in categories:
        category = next((name for name in categories if name.casefold() == category.casefold()), None)
        if category is None:
            return jsonify({"error": "nieznana kategoria", "categories": sorted(categories)}), 400
    return jsonify({"query": query, "category": category or None,
                    "results": search(query, count, category or None)})


@app.post("/api/feedback")
def feedback():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify(classify("sentiment", text))


if __name__ == "__main__":
    app.run(debug=True, port=5010)
