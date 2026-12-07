import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.index.answer import answer

app = FastAPI(title="SEBI Circular Assistant")
INDEX_HTML = Path(__file__).parent / "index.html"


class Question(BaseModel):
    question: str


@app.get("/")
def home():
    return FileResponse(INDEX_HTML)


@app.post("/ask")
def ask(body: Question):
    q = body.question.strip()
    if not q or len(q) > 500:
        return JSONResponse({"error": "Question must be 1-500 characters."}, status_code=400)
    try:
        text, hits = answer(q)
    except Exception as e:
        return JSONResponse({"error": "LLM call failed: " + str(e)[:200]}, status_code=502)

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= len(hits)})
    sources, seen = [], set()
    for n in cited:
        h = hits[n - 1]
        if h["circular_id"] in seen:
            continue
        seen.add(h["circular_id"])
        sources.append({"title": h["title"], "date": h["date"], "page": h["page"], "url": h["page_url"]})
    return {"answer": text.strip(), "sources": sources}