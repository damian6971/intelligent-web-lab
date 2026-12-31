"""Weryfikacja wszystkich 10 laboratoriów (lab01–lab10) bez uruchamiania zewnętrznego serwera."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

CHECKS = {
    "lab01": """
from app import app
c = app.test_client()
assert c.get('/api/health').status_code == 200
assert c.get('/api/products').status_code == 200
assert c.get('/api/products?max_price=200').status_code == 200
assert c.get('/api/products?max_price=abc').status_code == 400
assert c.get('/api/products/99').status_code == 404
assert c.post('/api/products', json={'nazwa': 'Kabel', 'kategoria': 'akcesoria', 'cena': 29.0, 'opis': 'USB-C'}).status_code == 201
print('OK')
""",
    "lab02": """
from app import app
c = app.test_client()
assert c.get('/api/recommend?title=Inception&top_n=3').status_code == 200
assert c.get('/api/recommend?title=').status_code == 400
assert c.get('/api/recommend?title=Inception&top_n=0').status_code == 400
assert c.get('/api/recommend?title=Nieznany').status_code == 404
print('OK')
""",
    "lab03": """
from app import app
c = app.test_client()
assert c.get('/api/users').status_code == 200
assert c.get('/api/recommend?user=Ania&k=3').status_code == 200
assert c.get('/api/recommend?user=').status_code == 400
assert c.get('/api/recommend?user=Ania&k=99').status_code == 400
assert c.get('/api/recommend?user=Nieznany').status_code == 404
print('OK')
""",
    "lab04": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/clusters').status_code == 200
assert c.get('/api/clusters/0').status_code == 200
assert c.get('/api/clusters/99').status_code == 404
assert len(c.get('/api/elbow').get_json()) == 7
print('OK')
""",
    "lab05": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/compare').status_code == 200
assert c.get('/api/noise').status_code == 200
assert c.post('/api/cluster/assign', json={'text': 'Nowa technologia urządzenia'}).status_code == 200
assert c.post('/api/cluster/assign', json={'text': ''}).status_code == 400
assert c.post('/api/cluster/assign', json={'text': 'x' * 4001}).status_code == 413
print('OK')
""",
    "lab06": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/search?q=procesor&top_k=3').status_code == 200
assert c.get('/api/search?q=technologia&category=Tech').status_code == 200
assert c.get('/api/search?q=technologia&category=Nieznana').status_code == 400
assert c.get('/api/search?q=').status_code == 400
assert c.get('/api/index/technologia').get_json()['document_frequency'] == 4
print('OK')
""",
    "lab07": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/status').status_code == 200
assert c.get('/api/compare?q=procesor').status_code == 200
assert c.get('/api/compare?q=').status_code == 400
assert c.get('/api/compare?q=test&top_k=0').status_code == 400
assert c.get('/api/compare?q=test&fuzzy=2').status_code == 400
print('OK')
""",
    "lab08": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/metrics').status_code == 200
assert c.post('/api/classify/sentiment', json={'text': 'Produkt działa szybko'}).status_code == 200
assert c.post('/api/classify/spam', json={'text': 'Kliknij link i podaj hasło'}).status_code == 200
assert c.post('/api/classify/spam', json={'text': ''}).status_code == 400
assert c.post('/api/classify/unknown', json={'text': 'test'}).status_code == 404
assert c.post('/api/classify/spam', json={'text': 'x' * 4001}).status_code == 413
print('OK')
""",
    "lab09": """
try:
    import torch
    import sentence_transformers
except ImportError as exc:
    print(f'SKIP: brak zależności ({exc})')
    raise SystemExit(0)
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/api/metrics').status_code == 200
assert c.post('/api/predict', json={'text': 'Bateria szybko się wyczerpuje.'}).status_code == 200
assert c.post('/api/predict', json={'text': ''}).status_code == 400
assert c.post('/api/predict', json={'text': 'x' * 4001}).status_code == 413
print('OK')
""",
    "lab10": """
from app import app
c = app.test_client()
assert c.get('/').status_code == 200
assert c.get('/plan').status_code == 200
assert c.get('/project').status_code == 200
assert c.get('/api/health').status_code == 200
assert c.get('/api/catalog').status_code == 200
assert c.get('/api/recommend/content?title=Inception&top_n=3').status_code == 200
assert c.get('/api/recommend/content?title=Nieznany').status_code == 404
assert c.get('/api/recommend/collaborative?user=Ania&top_n=3').status_code == 200
assert c.get('/api/search?q=technologia&category=Tech').status_code == 200
assert c.get('/api/search?q=technologia&category=Nieznana').status_code == 400
assert c.post('/api/feedback', json={'text': 'Produkt działa szybko.'}).status_code == 200
assert c.post('/api/feedback', data='{', content_type='application/json').status_code == 400
assert c.post('/api/feedback', json={'text': 'x' * 4001}).status_code == 413
print('OK')
""",
}


def main():
    failed = []
    for lab, script in CHECKS.items():
        proc = subprocess.run(
            [sys.executable, "-c", script],
            cwd=str(ROOT / lab),
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "").strip().splitlines()[-1:] or [""]
        if proc.returncode != 0:
            failed.append(lab)
            print(f"[FAIL] {lab}: {proc.stderr.strip()}")
        elif out[0].startswith("SKIP"):
            print(f"[SKIP] {lab}: {out[0]}")
        else:
            print(f"[OK]   {lab}")
    if failed:
        raise SystemExit(f"Niepowodzenie w: {', '.join(failed)}")
    print("Wszystkie laboratoria zweryfikowane pomyślnie.")


if __name__ == "__main__":
    main()
