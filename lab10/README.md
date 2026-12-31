# Inteligentny system internetowy: projekt zaliczeniowy (Lab 10)

Jeden serwis Flask, który spina moduły z wcześniejszych laboratoriów za jednym interfejsem:

| Moduł | Skąd | Endpoint |
|---|---|---|
| Rekomendacje content-based (na podstawie opisu filmu) | Lab 02 (TF-IDF + cosine) | `GET /api/recommend/content?title=Inception&top_n=3` |
| Rekomendacje collaborative (na podstawie ocen użytkowników) | Lab 03 (sąsiedzi, ważona średnia) | `GET /api/recommend/collaborative?user=Ania&top_n=3` |
| Wyszukiwanie (z opcjonalnym filtrem `category`) | Lab 06 (indeks odwrócony + BM25) | `GET /api/search?q=procesor&top_n=3&category=Tech` |
| Klasyfikacja opinii | Lab 08 (TF-IDF + regresja logistyczna) | `POST /api/feedback` (JSON `{"text": "..."}`) |
| Katalog danych (filmy, użytkownicy, działy) | Lab 02 / 03 / 06 | `GET /api/catalog` |
| Stan systemu | bezpośrednio w aplikacji | `GET /api/health` |

## Uruchomienie

```powershell
.\.venv\Scripts\python.exe lab10\app.py
```

Następnie otwórz `http://127.0.0.1:5010/`. Strony pomocnicze: `/project` (ten plik) i `/plan` (`PLAN.md`).

## Kody błędów

- brak lub pusty parametr → `400`
- zły JSON albo brak pola `text` → `400`
- `top_n` poza zakresem `1–10` → `400`
- `q` w `/api/search` dłuższe niż `200` znaków lub nieznana kategoria → `400`
- nieznany tytuł / użytkownik → `404`
- `text` w `/api/feedback` dłuższy niż `4000` znaków → `413`
