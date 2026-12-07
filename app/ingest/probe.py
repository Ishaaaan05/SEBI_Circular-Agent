import requests
from bs4 import BeautifulSoup

URL = "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0"
HEADERS = {"User-Agent": "Mozilla/5.0 (research project; contact: your-email)"}

r = requests.get(URL, headers=HEADERS, timeout=30)
print("Status:", r.status_code)
print("Length:", len(r.text))

soup = BeautifulSoup(r.text, "html.parser")
links = [a for a in soup.find_all("a", href=True) if "/legal/circulars/" in a["href"]]
print("Circular links found:", len(links))
for a in links[:10]:
    print("-", a.get_text(strip=True)[:80], "|", a["href"])

with open("data/raw/sebi_listing.html", "w", encoding="utf-8") as f:
    f.write(r.text)