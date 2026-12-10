# import re
# from pathlib import Path

# from fastapi import FastAPI
# from fastapi.responses import FileResponse, JSONResponse
# from pydantic import BaseModel

# from app.index.answer import answer

# app = FastAPI(title="SEBI Circular Assistant")
# INDEX_HTML = Path(__file__).parent / "index.html"


# class Question(BaseModel):
#     question: str


# @app.get("/")
# def home():
#     return FileResponse(INDEX_HTML)


# @app.post("/ask")
# def ask(body: Question):
#     q = body.question.strip()
#     if not q or len(q) > 500:
#         return JSONResponse({"error": "Question must be 1-500 characters."}, status_code=400)
#     try:
#         text, hits = answer(q)
#     except Exception as e:
#         return JSONResponse({"error": "LLM call failed: " + str(e)[:200]}, status_code=502)

#     cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= len(hits)})
#     sources, seen = [], set()
#     for n in cited:
#         h = hits[n - 1]
#         if h["circular_id"] in seen:
#             continue
#         seen.add(h["circular_id"])
#         sources.append({"title": h["title"], "date": h["date"], "page": h["page"], "url": h["page_url"]})
#     return {"answer": text.strip(), "sources": sources}
import json
import logging
import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.index.answer import answer

log = logging.getLogger("uvicorn.error")

app = FastAPI(title="SEBI Circular Assistant")
INDEX_HTML = Path(__file__).parent / "index.html"
META = Path("data/metadata.jsonl")

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "what", "how", "when",
    "where", "why", "which", "who", "do", "does", "did", "can", "could",
    "should", "would", "in", "on", "at", "to", "for", "of", "with", "by",
    "from", "and", "or", "about", "sebi", "circular", "circulars", "rules",
    "rule", "guidelines", "indian", "india",
}

_titles = {"mtime": None, "items": []}


class Question(BaseModel):
    question: str


def _clean(text):
    text = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text or "")   # zero-width characters
    return re.sub(r"\s+", " ", text).strip().rstrip(".")


def _terms(text):
    return [t for t in re.findall(r"[a-z0-9]{2,}", (text or "").lower()) if t not in STOPWORDS]


def _match(q, t):
    """Typed term q matches title term t: exact, prefix while typing ('mutu'), or plural/singular ('fpi'/'fpis')."""
    if q == t:
        return True
    return len(q) >= 3 and len(t) >= 3 and (t.startswith(q) or q.startswith(t))


def _title_to_question(title):
    clean = _clean(title)
    if not clean:
        return ""
    if clean.endswith("?"):
        return clean
    if clean.lower().startswith(("what ", "how ", "when ", "where ", "why ", "which ", "who ",
                                 "can ", "is ", "are ", "do ", "does ")):
        return clean + "?"
    clean = re.sub(r"^(?:SEBI\s+)?Circular\s+(?:on|regarding|for)\s+", "", clean, flags=re.IGNORECASE)
    return f"What are the SEBI guidelines on {clean}?"


def _load_titles():
    """Titles come from data/metadata.jsonl (re-read only when the file changes)."""
    try:
        mtime = META.stat().st_mtime
    except FileNotFoundError:
        return []
    if _titles["mtime"] != mtime:
        items = []
        for line in META.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            title = _clean(r.get("title"))
            if title:
                items.append({"title": title, "date": r.get("date") or "", "terms": _terms(title)})
        _titles.update(mtime=mtime, items=items)
    return _titles["items"]


def _suggestions(query, limit):
    items = _load_titles()
    q_terms = _terms(query)
    if not query.strip():                                   # nothing typed: newest circulars
        picked = sorted(items, key=lambda i: i["date"], reverse=True)
    elif not q_terms:                                       # only stop words ("what is the")
        return []
    else:
        scored = []
        for it in items:
            score = sum(any(_match(q, t) for t in it["terms"]) for q in q_terms)
            if score:
                scored.append((score, it["date"], it))
        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)  # more matches first, newer first
        picked = [x[2] for x in scored]
    out, seen = [], set()
    for it in picked:
        q = _title_to_question(it["title"])
        if q and q not in seen:
            seen.add(q)
            out.append(q)
        if len(out) == limit:
            break
    return out


@app.get("/")
def home():
    return FileResponse(INDEX_HTML)


@app.get("/suggest")
def suggest(q: str = "", limit: int = 5):
    limit = max(1, min(limit, 8))
    try:
        return {"suggestions": _suggestions(q[:100], limit)}
    except Exception:
        log.exception("suggest failed")
        return {"suggestions": []}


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