import csv

from app.index.search import search

K = 5


def run():
    rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8")))
    hits = {1: 0, 3: 0, 5: 0}
    misses = []

    for r in rows:
        results = search(r["question"], k=30)
        ranked = []
        for h in results:
            if h["circular_id"] not in ranked:
                ranked.append(h["circular_id"])
        exp = r["expected_circular_id"]
        pos = ranked.index(exp) + 1 if exp in ranked else None
        for k in hits:
            if pos and pos <= k:
                hits[k] += 1
        if not pos or pos > K:
            misses.append((r["question"], exp, ranked[:3]))

    n = len(rows)
    print(f"Questions: {n}")
    for k in (1, 3, 5):
        print(f"hit@{k}: {hits[k]}/{n} = {hits[k]/n:.0%}")
    print("\nMisses:")
    for q, exp, got in misses:
        print(f"- {q}\n   expected {exp}, got {got}")


if __name__ == "__main__":
    run()