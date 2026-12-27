"""Load data/schemes.csv (+ data/raw/*.txt) into Postgres: chunk, embed, store.
Safe to re-run: each scheme is deleted and re-inserted."""
import re
from datetime import date

import pandas as pd

from common import ROOT, connect, embed

FIELDS = ["benefits", "eligibility", "documents", "how_to_apply"]


def chunk(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    """Split on paragraph/sentence boundaries into ~size-char pieces with some overlap."""
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text)
    chunks, cur = [], ""
    for p in filter(None, (p.strip() for p in parts)):
        if cur and len(cur) + len(p) > size:
            chunks.append(cur)
            cur = cur[-overlap:]  # carry the tail into the next chunk
        cur = f"{cur} {p}".strip()
    return chunks + [cur] if cur else chunks


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def scheme_chunks(row) -> list[str]:
    text = "\n\n".join(f"{f.replace('_', ' ').title()}: {row[f]}" for f in FIELDS if row[f])
    raw = ROOT / "data" / "raw" / f"{slug(row['name'])}.txt"
    if raw.exists():
        text += "\n\n" + raw.read_text(encoding="utf-8")
    # Every chunk starts with the scheme name so it makes sense on its own.
    return [f"Scheme: {row['name']}\n{c}" for c in chunk(text)]


def main():
    df = pd.read_csv(ROOT / "data" / "schemes.csv", dtype=str).fillna("")
    with connect() as conn:
        conn.execute((ROOT / "src" / "schema.sql").read_text())
        for _, r in df.iterrows():
            pieces = scheme_chunks(r)
            vectors = embed(pieces, "RETRIEVAL_DOCUMENT")
            conn.execute("DELETE FROM schemes WHERE name = %s", (r["name"],))
            sid = conn.execute(
                """INSERT INTO schemes (name, ministry, benefits, eligibility, documents,
                   how_to_apply, source_url, date_checked, min_age, max_age, states)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                (r["name"], r["ministry"], r["benefits"], r["eligibility"], r["documents"],
                 r["how_to_apply"], r["source_url"], date.fromisoformat(r["date_checked"]),
                 int(r["min_age"]) if r["min_age"] else None,
                 int(r["max_age"]) if r["max_age"] else None,
                 [s.strip() for s in r["states"].split(";")] if r["states"] else None),
            ).fetchone()[0]
            for i, (text, vec) in enumerate(zip(pieces, vectors)):
                conn.execute(
                    "INSERT INTO chunks (scheme_id, chunk_index, content, embedding) VALUES (%s,%s,%s,%s)",
                    (sid, i, text, vec))
            print(f"{r['name']}: {len(pieces)} chunks")
    print("Done.")


if __name__ == "__main__":
    main()
