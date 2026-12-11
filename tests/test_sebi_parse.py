from app.ingest.sebi import circular_id, extract_circular_links, parse_circular_page

PAGE_URL = "https://www.sebi.gov.in/legal/circulars/dec-2026/some-circular_84390.html"


def make_page(pdf_href, title="SEBI | Review of Framework for REITs", date="Dec 03, 2026"):
    return f"""<html><head><title>{title}</title></head>
    <body><p>{date}</p><iframe src="{pdf_href}"></iframe></body></html>"""


def test_circular_id_from_url():
    assert circular_id("https://x/legal/circulars/dec-2026/abc-_105504.html") == "105504"
    assert circular_id("https://x/legal/circulars/no-id-here.html") is None


def test_parse_title_date_and_pdf():
    html = make_page("../../../web/?file=https://www.sebi.gov.in/sebi_data/attachdocs/dec-2026/1.pdf")
    title, date_iso, pdf_url = parse_circular_page(html, PAGE_URL)
    assert title == "Review of Framework for REITs"      # "SEBI |" prefix removed
    assert date_iso == "2026-12-03"                       # "Dec 03, 2026" -> ISO
    assert pdf_url == "https://www.sebi.gov.in/sebi_data/attachdocs/dec-2026/1.pdf"


def test_uppercase_pdf_extension_regression():
    # circular 105989 had a ".PDF" link, which once returned the HTML viewer instead of the PDF
    html = make_page("https://www.sebi.gov.in/web/?file=https://www.sebi.gov.in/sebi_data/attachdocs/nov-2026/1795778944519.PDF")
    _, _, pdf_url = parse_circular_page(html, PAGE_URL)
    assert pdf_url == "https://www.sebi.gov.in/sebi_data/attachdocs/nov-2026/1795778944519.PDF"
    assert "web/?file=" not in pdf_url


def test_page_without_pdf_or_date():
    html = "<html><head><title>SEBI | Something</title></head><body>nothing here</body></html>"
    title, date_iso, pdf_url = parse_circular_page(html, PAGE_URL)
    assert title == "Something"
    assert date_iso is None
    assert pdf_url is None


def test_extract_circular_links_dedupes_and_filters():
    html = """
    <a href="/legal/circulars/dec-2026/a_1.html">A</a>
    <a href="/legal/circulars/dec-2026/a_1.html">A again</a>
    <a href="/legal/circulars/nov-2026/b_2.html">B</a>
    <a href="/legal/master-circulars/jan-2026/c_3.html">not a circular</a>
    <a href="/about.html">about</a>
    """
    links = extract_circular_links(html)
    assert links == [
        "https://www.sebi.gov.in/legal/circulars/dec-2026/a_1.html",
        "https://www.sebi.gov.in/legal/circulars/nov-2026/b_2.html",
    ]