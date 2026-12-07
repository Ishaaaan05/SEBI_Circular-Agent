import re
from bs4 import BeautifulSoup

html = open("data/raw/sebi_listing.html", encoding="utf-8").read()
soup = BeautifulSoup(html, "html.parser")

print("== Forms ==")
for f in soup.find_all("form"):
    print("action:", f.get("action"), "| method:", f.get("method"), "| id:", f.get("id"), "| name:", f.get("name"))
    for i in f.find_all("input"):
        print("   input:", i.get("name"), "=", (i.get("value") or "")[:60])

print("\n== Pagination-like links ==")
for a in soup.find_all("a"):
    onclick = a.get("onclick") or ""
    href = a.get("href") or ""
    if re.search(r"page|next|search|ajax", onclick + href, re.I) and "legal/circulars" not in href:
        print(a.get_text(strip=True)[:20], "|", href[:100], "|", onclick[:140])

print("\n== Script snippets mentioning ajax/post ==")
for s in soup.find_all("script"):
    txt = s.get_text()
    for m in re.finditer(r"(ajax|\.post\(|\.load\(|XMLHttpRequest)", txt):
        start = max(0, m.start() - 100)
        print("...", re.sub(r"\s+", " ", txt[start:m.start() + 300]), "...\n")
        break