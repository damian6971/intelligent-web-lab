# Raport porównawczy CP-2 (Lab 06–07: wyszukiwanie i ranking)

Porównałem trzy silniki wyszukiwania na tym samym zbiorze **40 polskich artykułów** (`lab04/articles.csv`):
- **BM25 (`lab06/search_engine.py`)**: własny odwrócony indeks na złączonych polach `title + text` (`K1 = 1.2`, `B = 0.75`).
- **Elasticsearch (`lab07/search.py`, port `9207`)**: `multi_match` na osobnych polach (`title^2`, `text`) z opcjonalnym `fuzziness: AUTO`.
- **Semantyczne MiniLM (`lab07/search.py`)**: zamrożony model `paraphrase-multilingual-MiniLM-L12-v2` (384 wymiary, limit 128 tokenów) i podobieństwo kosinusowe.

## 1. Zestawienie wyników

| Cecha / Pomiar | `BM25` (Lab 06) | `Elasticsearch` (`fuzzy=0`) | `Elasticsearch` (`fuzzy=1`) | `MiniLM` (Semantyczne) |
|---|---|---|---|---|
| Dopasowanie | dokładne tokeny | dokładne tokeny + `title^2` | tokeny + `fuzziness: AUTO` | wektory znaczeń (cosinus) |
| `"procesor laptopów"` (poz. art. `001`) | 1. (`8.8216`) | 1. (`12.6571`) | 1. (`12.6571`) | 1. (`0.7659`) |
| `"komputer przenośny"` (parafraza, art. `001`) | poza listą (`0`) | poza listą (`0`) | poza listą (`0`) | 1. (`0.4909`) |
| `"procezor"` (literówka, art. `001`) | `0` trafień | `0` trafień | 1. (`5.5375`, bez szumu) | poza top-3 (`6, 14, 11`) |
| `recall@3` (5 pytań testowych) | `4/5` (`0.80`) | `4/5` (`0.80`) | `4/5` (`0.80`) | `5/5` (`1.00`) |

Surowych punktów między silnikami nie porównuję liczbowo, bo każdy liczy je na innej skali. Liczy się pozycja trafnego artykułu i `recall@3`.

## 2. Pomiar `recall@3` na 5 pytaniach

| Zapytanie | Oczekiwany art. | `BM25` top-3 | `Elastic (f=0)` top-3 | `Elastic (f=1)` top-3 | `MiniLM` top-3 |
|---|---:|---|---|---|---|
| `komputer przenośny` | `1` | `[]` (`0`) | `[]` (`0`) | `[]` (`0`) | `[1, 6, 4]` (`1`) |
| `telefon komórkowy zdjęcia w nocy` | `2` | `[2]` (`1`) | `[2, 6, 5]` (`1`) | `[2, 1, 7]` (`1`) | `[2, 6, 4]` (`1`) |
| `ochrona lasu po pożarze` | `35` | `[35, 33, 34]` (`1`) | `[35, 29, 19]` (`1`) | `[35, 29, 19]` (`1`) | `[35, 37, 38]` (`1`) |
| `kredyt mieszkaniowy oprocentowanie` | `18` | `[18]` (`1`) | `[18]` (`1`) | `[18, 22]` (`1`) | `[18, 22, 21]` (`1`) |
| `mecz tenisa w hali` | `11` | `[11]` (`1`) | `[11, 6, 5]` (`1`) | `[11, 6, 5]` (`1`) | `[11, 14, 15]` (`1`) |

## 3. Usunięcie powtarzalnego zdania redakcyjnego

Po wycięciu z kopii artykułów `001` i `005` zdania *"Technologia i urządzenia będą testowane przez użytkowników."* i przebudowaniu indeksów (`DELETE /isi_articles_v1` w Elasticsearch):
- Dla `"technologia urządzenia"` artykuły `001` i `005` wypadają z rankingu `BM25` i `Elasticsearch`, a na 1. miejsce wchodzi `[4] Aktualizacja systemu mobilnego` (`BM25: 2.8347`, `Elastic: 2.8841`). W `MiniLM` top-3 zostaje identyczne (`[2, 4, 6]`), bo model patrzy na sens reszty tekstu.
- Dla `"procesor laptopów"` wynik art. `001` w `BM25` rośnie z `8.8216` do `9.6210` (krótszy dokument dostaje mniejszą karę za długość), w `Elastic` zostaje `12.6571`, a w `MiniLM` spada lekko z `0.7659` do `0.7515`.

## 4. Architektura i rekomendacja

```text
Zapytanie q
   │
   ├──► Elasticsearch (multi_match + fuzziness: AUTO) ──► trafienia dokładne i literówki ("procezor" → art. 001)
   │         │ (gdy 0 trafień albo zapytanie opisowe)
   └──► MiniLM (wektory 384-D, cosinus)               ──► parafrazy bez wspólnych słów ("komputer przenośny" → art. 001)
```

Do zapytań o dokładne nazwy, kody i przy literówkach warto używać `Elasticsearch (fuzziness: AUTO)` (lub własnego `BM25`). `MiniLM` dobrze sprawdza się jako warstwa zapasowa dla parafraz, chociaż trzeba uważać na luźne dopasowania z tej samej kategorii (jak art. `006` "Robot w magazynie" na 2. miejscu dla `"komputer przenośny"`).
