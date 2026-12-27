"""Filter by hard rules (age, state), then rank chunks by meaning.
Try it:  python src/search.py "pension for farmers" --age 45 --state Bihar"""
import argparse

from common import connect, embed

SQL = """
SELECT s.name, s.source_url, c.content, 1 - (c.embedding <=> %(q)s) AS score
FROM chunks c JOIN schemes s ON s.id = c.scheme_id
WHERE (%(age)s::int IS NULL
       OR ((s.min_age IS NULL OR s.min_age <= %(age)s::int)
       AND (s.max_age IS NULL OR s.max_age >= %(age)s::int)))
  AND (%(state)s::text IS NULL OR s.states IS NULL OR %(state)s::text = ANY(s.states))
ORDER BY c.embedding <=> %(q)s
LIMIT 20
"""


def search(query: str, age: int | None = None, state: str | None = None,
           top_schemes: int = 5, chunks_per_scheme: int = 2) -> list[dict]:
    """Returns up to `top_schemes` schemes, best first, each with its best chunks."""
    q = embed([query], "RETRIEVAL_QUERY")[0]
    with connect() as conn:
        rows = conn.execute(SQL, {"q": q, "age": age, "state": state}).fetchall()
    results: dict[str, dict] = {}
    for name, url, content, score in rows:  # rows are already sorted best-first
        r = results.setdefault(name, {"name": name, "source_url": url,
                                      "score": round(score, 3), "chunks": []})
        if len(r["chunks"]) < chunks_per_scheme:
            r["chunks"].append(content)
    return list(results.values())[:top_schemes]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--age", type=int)
    p.add_argument("--state")
    a = p.parse_args()
    for r in search(a.query, a.age, a.state):
        print(f"\n{r['score']}  {r['name']}  ({r['source_url']})")
        print("   ", r["chunks"][0][:200].replace("\n", " "), "...")
