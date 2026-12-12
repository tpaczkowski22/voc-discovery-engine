# Kontekst projektu i architektura — AI Product Discovery & Voice of the Customer Engine

Budujemy aplikację dla Product Managerów, która pobiera opinie z Google Play, grupuje je tematycznie (NLP), wylicza twardy koszt ocenowy błędów (*Rating Drag* + symulator ROI), generuje gotowe User Stories / PRD przez Gemini API oraz wysyła je przez webhook do n8n.

## Struktura repozytorium (`voc-discovery-engine`)
- `src/scraper.py` — pobieranie i czyszczenie opinii z Google Play (`google-play-scraper`) — **Jeremi & Janusz**
- `src/clustering.py` — embeddingi i klasteryzacja tematyczna opinii 1–3★ (`scikit-learn` / `google-genai` embeddings) — **Wiktor**
- `src/scoring.py` — obliczanie metryk biznesowych: wolumen, średnia, *Rating Drag*, trend 30-dniowy i symulacja „What-If” — **Tomasz**
- `src/llm_synthesizer.py` — synteza Top klastrów i generowanie PRD w JSON przez `google-genai` (`gemini-2.5-flash`) — **Mateusz**
- `app/streamlit_app.py` — interaktywny dashboard w Streamlit + wykresy Plotly — **Janusz & Jeremi**
- `n8n/` — eksport workflow webhook -> Discord/Slack + backlog — **Tomasz**
- `data/` — pliki `.parquet` z recenzjami

## Tech Stack (trzymaj się wyłącznie tych bibliotek)
`python 3.11+`, `streamlit`, `pandas`, `plotly`, `google-play-scraper`, `scikit-learn`, `google-genai` (nowe oficjalne SDK Google, NIE stare `google-generativeai`), `python-dotenv`, `pyarrow`, `requests`.

## Żelazny Kontrakt Danych (KRYTYCZNE — nie zmieniaj nazw kolumn!)
Wszystkie moduły wymieniają dane w formacie DataFrame / `.parquet` o dokładnie takim schemacie:
- `review_id` (`str`) — unikalne ID recenzji
- `content` (`str`) — treść opinii
- `score` (`int`) — ocena 1–5
- `at` (`datetime`) — data dodania opinii
- `app_version` (`str`) — wersja aplikacji (np. `"4.15.0"` lub `"unknown"`)
- `cluster_id` (`int`) — ID klastra (`-1` dla pozytywnych 4–5★, `0..9` dla klastrów problemów) — *dodaje `clustering.py`*
- `cluster_name` (`str`) — nazwa problemu nadana przez AI — *dodaje `llm_synthesizer.py`*

## Zasady pisania kodu
1. **Modułowość i czystość:** Każdy skrypt ma mieć czytelne funkcje z podpowiedziami typów (*type hints*) i krótkimi docstringami, tak aby można je było łatwo zaimportować w `app/streamlit_app.py` (np. `from src.scoring import calculate_metrics`).
2. **Odporność na błędy (Edge cases):** Zawsze obsługuj brakujące dane (`None` / `NaN` w `app_version` lub `content`), puste filtry oraz błędy sieciowe/API (`try-except` z czytelnym komunikatem).
3. **Bezpieczeństwo:** Klucz `GEMINI_API_KEY` ładuj wyłącznie przez `os.getenv("GEMINI_API_KEY")` i `dotenv.load_dotenv()` — nigdy nie wpisuj kluczy na sztywno.
4. **Szybkość i czytelność:** Pisz prosty, idiomatyczny kod w `pandas` bez zbędnego komplikowania architektury — liczy się niezawodne działanie na demo na żywo.
5. **Brak ingerencji w cudze pliki:** Generuj lub modyfikuj wyłącznie kod dotyczący modułu wskazanego w bieżącym zadaniu.
