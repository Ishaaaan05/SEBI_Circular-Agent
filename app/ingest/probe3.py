from app.ingest.sebi import get, parse_circular_page, get_listing_links

url = next(u for u in get_listing_links() if "_105989" in u)
print("Page:", url)

title, date_iso, pdf_url = parse_circular_page(get(url).text, url)
print("Title:", title)
print("Date:", date_iso)
print("PDF URL:", pdf_url)

r = get(pdf_url)
print("Status:", r.status_code)
print("Content-Type:", r.headers.get("Content-Type"))
print("Size:", len(r.content))
print("First 200 bytes:", r.content[:200])