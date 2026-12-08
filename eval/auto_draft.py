import csv
import json
import os
import random
import re
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
OUT = Path("eval/questions_hard.csv")
N = 25

PROMPT = """Below is an excerpt from a SEBI circular. Write ONE question that this excerpt answers.
Rules:
- The question MUST name the specific instrument, regulation, or entity involved (for example "InvIT", "Specialized Investment Fund", "KYC Registration Agency"), so that it cannot be confused with other circulars.
- The question must make sense on its own (do not say "this excerpt" or "this circular").
- Do NOT copy phrases from the excerpt; paraphrase naturally, as a compliance officer would ask.
- Prefer questions about timelines, limits, conditions, or who must comply.
- Also give ONE short keyword or number copied EXACTLY from the excerpt that the answer depends on.
- If the excerpt is only a table, form, or unclear, return {{"skip": true}}.
Return ONLY JSON: {{"question": "...", "keyword": "..."}}

EXCERPT:
{chunk}"""


def main():
    col = chromadb.PersistentClient(path="data/chroma").get_collection("circulars")
    data = col.get(include=["documents", "metadatas"])
    items = [(d, m) for d, m in zip(data["documents"], data["metadatas"]) if len(d) > 600 and m["page"] >= 2]
    random.shuffle(items)

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    new_file = not OUT.exists()
    made = 0
    with open(OUT, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["question", "expected_circular_id", "answer_keyword"])
        for doc, m in items:
            if made >= N:
                break
            try:
                resp = client.models.generate_content(model=MODEL, contents=PROMPT.format(chunk=doc))
                obj = json.loads(re.search(r"\{.*\}", resp.text, re.S).group(0))
            except Exception as e:
                print("[skip] error:", str(e)[:100])
                time.sleep(3)
                continue
            q, kw = obj.get("question"), obj.get("keyword")
            if obj.get("skip") or not q or not kw or kw.lower() not in doc.lower():
                continue
            w.writerow([q, m["circular_id"], kw])
            f.flush()
            made += 1
            print(f"[{made}] {q}  | keyword: {kw}  | circular {m['circular_id']}")
            time.sleep(5)
    print(f"Done. {made} drafted questions in {OUT}")


if __name__ == "__main__":
    main()