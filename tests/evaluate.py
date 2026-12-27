"""Run every test question through the real pipeline and save the results.

  python tests/evaluate.py --label baseline       # run all 30 questions
  python tests/evaluate.py --score tests/results/run_....csv   # after marking answers by hand

Measured automatically (never estimated):
  hit@5         answerable questions whose expected scheme is in the top 5 retrieved
  correct IDK   no-answer questions where the app said "I don't know"
  false IDK     answerable questions where the app wrongly said "I don't know"
  avg seconds   mean response time
Answer correctness needs a human: fill the `answer_correct` column with y/n, then use --score."""
import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RESULTS = ROOT / "tests" / "results"


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"


def run(label: str, pause: float):
    from answer import answer  # imported here so --score works without API keys
    with open(ROOT / "tests" / "questions.csv", encoding="utf-8") as f:
        questions = list(csv.DictReader(f))
    rows = []
    for q in questions:
        print(f"[{q['id']}/{len(questions)}] {q['question'][:60]}")
        row = {k: q[k] for k in ("id", "type", "question", "expected_scheme")}
        try:
            r = answer(q["question"], age=int(q["age"]) if q["age"] else None,
                       state=q["state"] or None)
            expected = [s for s in q["expected_scheme"].split(";") if s]
            row.update(
                retrieved_top5=" | ".join(r["retrieved"]),
                hit_at_5=("" if not expected else int(any(e in r["retrieved"] for e in expected))),
                returned_schemes=" | ".join(s["name"] for s in r["schemes"]),
                dont_know=int(r["dont_know"]),
                seconds=r["seconds"],
                answer=json.dumps(r["schemes"], ensure_ascii=False) if r["schemes"] else r["message"],
                error="")
        except Exception as e:  # record the failure, never invent a result
            row.update(retrieved_top5="", hit_at_5="", returned_schemes="", dont_know="",
                       seconds="", answer="", error=repr(e)[:300])
        row["answer_correct"] = ""  # you fill this in: y / n
        rows.append(row)
        time.sleep(pause)  # stay under free-tier rate limits

    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / f"run_{datetime.now():%Y%m%d_%H%M}_{label}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nSaved {out}")
    summarise(out, label)


def summarise(path: Path, label: str):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ok = [r for r in rows if not r["error"]]
    ans = [r for r in ok if r["type"] == "answerable"]
    no = [r for r in ok if r["type"] == "no_answer"]
    marked = [r for r in ok if r["answer_correct"].strip().lower() in ("y", "n")]
    secs = [float(r["seconds"]) for r in ok if r["seconds"]]
    s = {
        "run": path.name, "label": label,
        "errors": len(rows) - len(ok),
        "hit_at_5": pct(sum(r["hit_at_5"] == "1" for r in ans), len(ans)),
        "correct_idk": pct(sum(r["dont_know"] == "1" for r in no), len(no)),
        "false_idk": pct(sum(r["dont_know"] == "1" for r in ans), len(ans)),
        "answers_correct": pct(sum(r["answer_correct"].strip().lower() == "y" for r in marked),
                               len(marked)) + ("" if marked else " (not marked yet)"),
        "avg_seconds": f"{sum(secs) / len(secs):.2f}" if secs else "n/a",
    }
    for k, v in s.items():
        print(f"{k:>16}: {v}")
    summary = RESULTS / "summary.csv"
    new = not summary.exists()
    with open(summary, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(s))
        if new:
            w.writeheader()
        w.writerow(s)
    print(f"Appended to {summary}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--label", default="run", help="short name for this run, e.g. baseline")
    p.add_argument("--pause", type=float, default=4.0, help="seconds between questions (guess)")
    p.add_argument("--score", type=Path, help="re-score a run CSV after marking answer_correct")
    a = p.parse_args()
    if a.score:
        summarise(a.score, a.label)
    else:
        run(a.label, a.pause)
