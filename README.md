# Scheme Finder

**🔗 Live demo: [czb5kqpvk232zpebaava7w.streamlit.app](https://czb5kqpvk232zpebaava7w.streamlit.app/)**

> If the page shows "This app has gone to sleep", click the button to wake it. Free Streamlit
> apps sleep after a period with no visits and take about 30 seconds to start again.

A retrieval-augmented (RAG) web app that helps people in India find central government
schemes they **may** qualify for. It answers only from official scheme documents, cites the
source for every scheme it lists, and says "I don't know" when the documents don't cover the
question.

> Not an official government service. Always confirm eligibility on the official website.

## How it works

```
question + optional profile (age, state, occupation, income, category)
        │
        ▼
 1. Hard filters in SQL (age range, state)          ── src/search.py
 2. Vector search over chunks (pgvector, cosine)    ── Gemini embeddings
 3. Top 5 schemes → under the score cut-off? → "I don't know" (no model call)
 4. Gemini answers ONLY from the retrieved text     ── src/answer.py
    • retrieved text wrapped in <source> tags and treated as data, not instructions
    • structured JSON output, each scheme must cite source ids
 5. Code-level guards: drop uncited schemes, source URLs come from the DB,
    "you are eligible" → "you may qualify"
        │
        ▼
 Streamlit UI (app.py)
```

| Part | Choice |
|---|---|
| Embeddings | `gemini-embedding-001`, 768 dims, `RETRIEVAL_DOCUMENT` / `RETRIEVAL_QUERY` |
| Answers | `gemini-3.5-flash-lite`, temperature 0, JSON schema output |
| Database | PostgreSQL + pgvector on Neon (exact search; no index needed at this size) |
| UI | Streamlit |

## Project layout

```
data/schemes.csv      scheme data (one row per scheme; blank = not stated on source)
data/SOURCES.md       where each row came from, site terms, known gaps
data/raw/             optional full page text: <scheme-name-slug>.txt
src/check_data.py     validates the CSV (columns, official URLs, dates, ages, states)
src/ingest.py         chunk → embed → store
src/search.py         filtered vector search
src/answer.py         grounded answer + guards
src/states.py         canonical state/UT names
app.py                Streamlit website
tests/questions.csv   30 test questions (20 answerable, 5 unclear, 5 no-answer)
tests/evaluate.py     runs them and records metrics
```

## Run locally

Needs Python 3.11 or newer, a free [Neon](https://neon.tech) database and a
[Gemini API key](https://aistudio.google.com).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # then paste your keys in
python src/check_data.py
python src/ingest.py
streamlit run app.py
```

## Evaluation

```powershell
python tests/evaluate.py --label baseline
```

This writes `tests/results/run_<time>_<label>.csv` and adds a line to `tests/results/summary.csv`:

| Metric | Meaning |
|---|---|
| hit@5 | answerable questions whose correct scheme is in the top 5 retrieved |
| correct IDK | no-answer questions where the app said "I don't know" |
| false IDK | answerable questions where the app wrongly said "I don't know" |
| answers correct | marked by hand: fill `answer_correct` with y/n, then `python tests/evaluate.py --score <file>` |
| avg seconds | mean end-to-end response time |

Re-run with a new `--label` after each change (chunk size, `MIN_SCORE`, model) and compare the
rows in `summary.csv`.

## Deploy (Streamlit Community Cloud)

1. Push this folder to a GitHub repository. `.gitignore` keeps `secrets.toml` and `.venv` out.
2. On share.streamlit.io choose **Create app**, pick the repo, set the main file to `app.py`,
   and under Advanced settings pick Python 3.12.
3. In **Secrets**, paste the same two lines as your local `secrets.toml`.
4. Run `python src/ingest.py` from your own machine whenever the data changes. The deployed
   app only reads from Neon.

## Safety and privacy

- Says "may qualify", never "you are eligible", and points users to the official site.
- Asks for no names, Aadhaar or phone numbers, and stores nothing users type. The question
  text is sent to the Gemini API to produce an answer.
- API keys live only in `secrets.toml` / the host's secrets settings, never in code.
- Scheme text is condensed from official pages; see `data/SOURCES.md` for terms and gaps.

## Limitations

- Covers only the schemes in `data/schemes.csv` (currently 8; see `SOURCES.md` for the rest).
- Data can go out of date: check `date_checked`.
- Sources are attached per scheme, not per sentence.
- `MIN_SCORE` (0.45), chunk size (800) and overlap (150) are starting guesses, to be tuned
  with `tests/evaluate.py`.
