from app.notify.email import build_html


def rec(title="Normal title"):
    return {"id": "1", "title": title, "date": "2026-12-03", "page_url": "https://www.sebi.gov.in/legal/circulars/x_1.html"}


def good_state(title="Normal title"):
    return {
        "record": rec(title),
        "extraction": {"topic": "REITs & InvITs", "summary": "Exit offer rules changed.", "applies_to": "All REITs",
                       "effective_date": "with immediate effect", "deadline": None},
        "related": [{"title": "Older circular", "date": "2025-01-01", "url": "https://www.sebi.gov.in/legal/circulars/y_2.html"}],
    }


def test_html_contains_title_link_summary_and_related():
    out = build_html([good_state()], "2026-12-10")
    assert "Normal title" in out
    assert 'href="https://www.sebi.gov.in/legal/circulars/x_1.html"' in out
    assert "Exit offer rules changed." in out
    assert "Older circular" in out
    assert "1 new circular(s)" in out


def test_html_is_escaped():
    out = build_html([good_state(title="Bad <script>alert(1)</script> title")], "2026-12-10")
    assert "<script>" not in out
    assert "&lt;script&gt;" in out


def test_state_without_extraction_still_renders():
    out = build_html([{"record": rec(), "extraction": None}], "2026-12-10")
    assert "Summary unavailable" in out
    assert "Normal title" in out