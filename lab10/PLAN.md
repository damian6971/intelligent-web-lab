# PLAN.md: projekt inteligentnego systemu internetowego

Dokument oddawany razem z kodem na checkpoint **CP-3** (Lab 10).

## 1. Cel i zakres

System odpowiada na cztery pytania klienta w jednym API:

1. "Co jeszcze obejrzę?" — rekomendacje content-based na podstawie opisu filmu (`lab02`),
2. "Co polubili podobni do mnie?" — rekomendacje collaborative na podstawie ocen użytkowników (`lab03`),
3. "Gdzie pisaliśmy o X?" — wyszukiwanie z rankingiem BM25 i opcjonalnym filtrem działu (`lab06`),
4. "Jaki sentyment ma ta opinia?" — klasyfikacja tekstu opinii (`lab08`).

## 2. Schemat blokowy i przepływ żądania

```text
KLIENT (przeglądarka lab10/index.html / curl)
   │  żądanie HTTP (GET / POST)
   ▼
API · Flask  (lab10/app.py, port 5010)
   │
   ├──► walidacja wejścia:
   │      • brak/pusty parametr, zły top_n (poza 1–10), q > 200 zn., zły JSON, nieznana kategoria ──► HTTP 400
   │      • nieznany tytuł filmu lub użytkownik                                                 ──► HTTP 404
   │      • opinia > 4000 znaków w /api/feedback                                                ──► HTTP 413
   │
   ├──► GET /api/recommend/content       ─► TF-IDF + cosine           ─► lab02/movies.csv    (Lab 02)
   ├──► GET /api/recommend/collaborative ─► sąsiedzi + średnia ważona ─► lab03/ratings.csv   (Lab 03)
   ├──► GET /api/search (+ category)     ─► indeks odwrócony + BM25   ─► lab04/articles.csv  (Lab 06)
   └──► POST /api/feedback               ─► TF-IDF + LogisticReg.     ─► lab08/reviews.csv   (Lab 08)
   │
   ▼
JSON (query/results · label/probability_estimate · error)
```

## 3. Harmonogram

| Kiedy | Kamień milowy | Efekt w repo |
|---|---|---|
| Lab 01 | API i repozytorium | `lab01/app.py`, `.gitignore` |
| Lab 02–03 (**CP-1**) | Rekomendacje | `lab02/recommender.py`, `lab03/recommender.py`, endpointy rekomendacji |
| Lab 04–05 | Klastrowanie treści | `lab04/cluster.py`, `lab05/compare.py`, elbow (`k=5`, `ARI=1.000`) i silhouette (`DBSCAN 0.262`) |
| Lab 06–07 (**CP-2**) | Wyszukiwanie i ranking | `lab06/search_engine.py`, `lab07/search.py`, `lab07/CP2_RAPORT.md` (`BM25=0.80`, `Elastic=0.80`, `MiniLM=1.00`) |
| Lab 08–09 | Klasyfikacja | `lab08/classifier.py`, `lab09/compare.py`, macierze pomyłek, porównanie 3 modeli |
| Lab 10 (**CP-3**) | Integracja | `lab10/app.py`, `lab10/index.html`, `lab10/README.md`, `lab10/PLAN.md`, `verify_labs.py` |

## 4. Podział ról w parze i przegląd kodu

- **Osoba A (`Arttero`)**: integracja modułów w `lab10/app.py`, warstwy API i walidacje (`400`/`404`/`413`), izolacja ścieżki względnej `lab02/movies.csv` przez tymczasowy `os.chdir`, interfejs `lab10/index.html` oraz skrypt `verify_labs.py`.
- **Osoba B (`damian6971`)**: weryfikacja modeli i metryk (Lab 02–09), testy porównawcze 3 silników (w tym Elasticsearch w `lab07`) oraz próby błędnych danych wejściowych.
- **Przegląd kodu i poprawka**: sprawdzono mapowanie `endpoint → moduł`, kody błędów `400/404/413`, brak sekretów i ścieżek lokalnych w kodzie; po przeglądzie dodano obsługę opcjonalnego filtra `category` z walidacją case-insensitive w `/api/search` oraz listą działów z `/api/catalog` w UI.

### Próba odbiorowa własnej zmiany (`category` w `/api/search`)

- **Co zmieniamy**: dodanie filtra działu (`category`) w `GET /api/search` (zarówno w walidacji API w `lab10/app.py`, jak i w formularzu w `lab10/index.html`, z listą działów pobieraną z `/api/catalog`).
- **Jakie dane wpisuje osoba sprawdzająca**:
  1. Poprawne: `GET /api/search?q=technologia&category=Tech` → HTTP `200` i wyłącznie artykuły z działu `Tech`.
  2. Puste trafienia: `GET /api/search?q=technologia&category=Sport` → HTTP `200` i `results: []`.
  3. Błędne: `GET /api/search?q=technologia&category=Nieznana` → HTTP `400` z listą dozwolonych kategorii.
- **Ograniczenie nieusunięte przez zmianę**: filtr `category` zawęża wyniki po etykiecie działu, ale nie rozwiązuje problemu dopasowania dokładnych tokenów w BM25 (np. brak odmian i synonimów typu `"smartfon"` vs `"telefon"`).

### Zrzut działania

![Zrzut działania Lab 10](demo.png)

## 5. Wybory modeli i uzasadnienie

| Decyzja | Wybór | Uzasadnienie (metryka / własność) |
|---|---|---|
| Reprezentacja tekstu | `TfidfVectorizer` | Niski koszt na małych zbiorach (24 filmy, 40 artykułów, 54 opinie); dla klastrów `(100, min_df=2)` daje `ARI = 1.000`. |
| Rekomendacje | Content-based + Collaborative | Content-based działa dla nowych filmów z opisem; collaborative wykorzystuje macierz ocen `12×24` bez analizy treści. |
| Wyszukiwanie | Własny indeks odwrócony + BM25 | Pełna kontrola nad tokenizacją, `tf`, `df`, `avgdl=18.9` i sortowaniem remisów (`recall@3 = 0.80`); w Lab 07 porównane z Elasticsearch (`recall@3 = 0.80`, `procezor` z `fuzziness: AUTO` → art. `001`) i MiniLM (`recall@3 = 1.00`). |
| Klasyfikacja | `LogisticRegression` (bigramy TF-IDF) | Na `reviews.csv` (`test_size=14`): `accuracy = 0.929`, `macro_f1 = 0.922`; na `emails.csv` (`test_size=10`): `accuracy = 0.800`, `macro_f1 = 0.800`; zwraca `predict_proba` (w przeciwieństwie do `LinearSVC`). |

## 6. Ograniczenia i ryzyka

- Dane ćwiczeniowe są małe i syntetyczne (`24` filmy, `12` użytkowników, `40` artykułów, `54` opinie, `40` wiadomości), więc wyniki mają dużą wariancję (1 błąd na 14 opiniach to ~`7.1` p.p.).
- W `reviews.csv` powtarzalne końcówki zawyżają wynik (`0.929` z końcówkami vs `0.286` po `strip_cues=True`).
- Brak warstwy produkcyjnej (WSGI, cache, baza danych, kolejka zadań), a zimny start (cold start) blokuje rekomendacje collaborative dla nowych użytkowników.
- Modele i indeks budują się przy starcie procesu; aktualizacja danych wymaga restartu serwera.

## 7. Co dalej

- [ ] Zastąpić syntetyczne CSV bazą danych i niezależnym zbiorem testowym bez powtarzalnych końcówek.
- [ ] Dodać hybrydowe wyszukiwanie (BM25 + MiniLM) dla zapytań parafrazowanych.
- [ ] Wdrożyć serwer WSGI (np. Waitress/Gunicorn) i logowanie metryk czasu odpowiedzi.
