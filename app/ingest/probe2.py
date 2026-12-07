import re
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (research project; contact: kanadiaishan05@gmail.com)"}

with open("data/raw/sebi_listing.html", encoding="utf-8") as f:
    listing = BeautifulSoup(f.read(), "html.parser")

links = []
for a in listing.find_all("a", href=True):
    if "/legal/circulars/" in a["href"] and a["href"] not in links:
        links.append(a["href"])

url = links[0]
print("Fetching:", url)
time.sleep(2)
r = requests.get(url, headers=HEADERS, timeout=30)
print("Status:", r.status_code, "| Length:", len(r.text))

soup = BeautifulSoup(r.text, "html.parser")
print("Title:", soup.title.get_text(strip=True) if soup.title else None)

# PDF ya embed hone wale kisi bhi link/attribute ko dhoondho
found = set()
for tag in soup.find_all(["a", "iframe", "embed", "object"]):
    for attr in ("href", "src", "data"):
        val = tag.get(attr)
        if val and ".pdf" in val.lower():
            found.add(val)
print("PDF candidates:")
for v in found:
    print("-", v)

# Date dhoondho (jaise "Dec 05, 2026")
m = re.search(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", soup.get_text(" "))
print("Date guess:", m.group(0) if m else None)

with open("data/raw/sebi_circular_sample.html", "w", encoding="utf-8") as f:
    f.write(r.text)