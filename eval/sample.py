import json
import random
import sys

from pypdf import PdfReader

recs = [json.loads(l) for l in open("data/metadata.jsonl", encoding="utf-8") if l.strip()]
n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
random.shuffle(recs)
for r in recs[:n]:
    text = " ".join((p.extract_text() or "") for p in PdfReader(r["pdf_path"]).pages[:2])
    text = " ".join(text.split())
    print(f"\n=== id {r['id']} | {r['date']} | {r['title']}\n{text[:1500]}\n")