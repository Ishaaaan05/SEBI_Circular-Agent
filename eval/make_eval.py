import csv
import random
from pathlib import Path

import chromadb

OUT = Path("eval/questions_hard.csv")


def main():
    col = chromadb.PersistentClient(path="data/chroma").get_collection("circulars")
    data = col.get(include=["documents", "metadatas"])
    items = [
        (d, m) for d, m in zip(data["documents"], data["metadatas"])
        if len(d) > 600 and m["page"] >= 2
    ]
    random.shuffle(items)

    new_file = not OUT.exists()
    with open(OUT, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["question", "expected_circular_id", "answer_keyword"])
        count = 0
        for doc, m in items:
            print("\n" + "=" * 70)
            print(f"Circular {m['circular_id']} | {m['title'][:70]} | page {m['page']}")
            print("-" * 70)
            print(doc)
            print("-" * 70)
            q = input("Your question (Enter = skip, q = quit): ").strip()
            if q.lower() == "q":
                break
            if not q:
                continue
            while True:
                kw = input("Keyword/number from the chunk that the answer needs: ").strip()
                if kw and kw.lower() in doc.lower():
                    break
                print("That text is not in the chunk. Copy a word/number exactly as written.")
            w.writerow([q, m["circular_id"], kw])
            f.flush()
            count += 1
            print(f"Saved ({count} this session)")


if __name__ == "__main__":
    main()