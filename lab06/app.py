"""Uruchom: python app.py; potem otwórz http://127.0.0.1:5006/."""
from flask import Flask, jsonify, request, send_from_directory

if __package__:
    from .search_engine import documents, index, search, suggest
else:
    from search_engine import documents, index, search, suggest

app = Flask(__name__)
app.json.ensure_ascii = False


@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")


@app.get("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    top_k_raw = request.args.get("top_k", "10")
    category = request.args.get("category", "").strip()
    categories = {doc["source"] for doc in documents}
    if not query or len(query) > 200:
        return jsonify({"error": "q musi mieć od 1 do 200 znaków"}), 400
    if len(top_k_raw) > 2 or not top_k_raw.isdecimal() or not 1 <= int(top_k_raw) <= 20:
        return jsonify({"error": "top_k musi być od 1 do 20"}), 400
    top_k = int(top_k_raw)
    if category and category not in categories:
        category = next((name for name in categories if name.casefold() == category.casefold()), None)
        if category is None:
            return jsonify({"error": "nieznana kategoria", "categories": sorted(categories)}), 400
    results = search(query, top_k, category or None)
    return jsonify({"query": query, "count": len(results), "results": results, "suggestions": suggest(query)})


@app.get("/api/index/<term>")
def api_index(term):
    posting = index.get(term.casefold())
    return jsonify({"term": term, "postings": posting or {}, "document_frequency": len(posting or {})})


if __name__ == "__main__":
    app.run(debug=True, port=5006)
