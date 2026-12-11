from fastapi.testclient import TestClient

import app.api.main as main

client = TestClient(main.app)


def hit(n, cid, title):
    return {"circular_id": cid, "title": title, "date": "2026-01-01", "page": n, "page_url": f"https://x/{cid}", "text": "t"}


def test_home_page_served():
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]


def test_empty_question_rejected():
    assert client.post("/ask", json={"question": "   "}).status_code == 400


def test_too_long_question_rejected():
    assert client.post("/ask", json={"question": "a" * 501}).status_code == 400


def test_only_cited_sources_are_returned_once_per_circular(monkeypatch):
    hits = [hit(1, "A", "Circular A"), hit(2, "B", "Circular B"), hit(3, "A", "Circular A")]
    monkeypatch.setattr(main, "answer", lambda q: ("Yes [1] and also [3]. Ignore [9].", hits))
    body = client.post("/ask", json={"question": "Q?"}).json()
    assert [s["title"] for s in body["sources"]] == ["Circular A"]   # [1] and [3] are the same circular; [9] is invalid
    assert "[1]" in body["answer"]


def test_not_found_answer_has_no_sources(monkeypatch):
    monkeypatch.setattr(main, "answer", lambda q: ("I could not find this in the indexed circulars.", [hit(1, "A", "A")]))
    body = client.post("/ask", json={"question": "What is the repo rate?"}).json()
    assert body["sources"] == []


def test_llm_failure_returns_502(monkeypatch):
    def boom(q):
        raise RuntimeError("quota exceeded")
    monkeypatch.setattr(main, "answer", boom)
    r = client.post("/ask", json={"question": "Q?"})
    assert r.status_code == 502
    assert "LLM call failed" in r.json()["error"]