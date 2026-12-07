import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

LISTING_URL = "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0"
HEADERS = {"User-Agent": "Mozilla/5.0 (research project; contact: kanadiaishan05@gmail.com)"}
PDF_DIR = Path("data/raw/sebi")
META_FILE = Path("data/metadata.jsonl")
DELAY = 2  # seconds between requests, be polite to the site


def get(url):
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r


def get_listing_links():
    soup = BeautifulSoup(get(LISTING_URL).text, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        if "/legal/circulars/" in a["href"]:
            full = urljoin(LISTING_URL, a["href"])
            if full not in links:
                links.append(full)
    return links


def circular_id(url):
    m = re.search(r"_(\d+)\.html", url)
    return m.group(1) if m else None


def parse_circular_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""
    title = re.sub(r"^SEBI\s*\|\s*", "", title)

    date_iso = None
    m = re.search(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", soup.get_text(" "))
    if m:
        date_iso = datetime.strptime(m.group(0), "%b %d, %Y").date().isoformat()

    pdf_url = None
    for tag in soup.find_all(["a", "iframe", "embed", "object"]):
        for attr in ("href", "src", "data"):
            val = tag.get(attr)
            if val and ".pdf" in val.lower():
                f = re.search(r"file=(https?://[^&\s]+\.pdf)", val, re.IGNORECASE)
                pdf_url = f.group(1) if f else urljoin(page_url, val)
                break
        if pdf_url:
            break

    return title, date_iso, pdf_url


def load_done_ids():
    if not META_FILE.exists():
        return set()
    with open(META_FILE, encoding="utf-8") as f:
        return {json.loads(line)["id"] for line in f if line.strip()}


def main(limit):
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    done = load_done_ids()
    links = get_listing_links()
    print(f"Found {len(links)} circulars on listing, processing up to {limit}")

    saved = 0
    for page_url in links:
        if saved >= limit:
            break
        cid = circular_id(page_url)
        if not cid or cid in done:
            continue
        try:
            html = get(page_url).text
            time.sleep(DELAY)
            title, date_iso, pdf_url = parse_circular_page(html, page_url)
            if not pdf_url:
                print(f"[skip] no PDF found: {cid} {title[:50]}")
                continue

            pdf = get(pdf_url)
            time.sleep(DELAY)
            if not pdf.content.startswith(b"%PDF"):
                print(f"[skip] not a real PDF: {cid}")
                continue

            pdf_path = PDF_DIR / f"{cid}.pdf"
            pdf_path.write_bytes(pdf.content)

            reader = PdfReader(str(pdf_path))
            n_pages = len(reader.pages)
            sample = "".join((p.extract_text() or "") for p in reader.pages[:2])

            record = {
                "id": cid, "regulator": "SEBI", "title": title, "date": date_iso,
                "page_url": page_url, "pdf_url": pdf_url, "pdf_path": str(pdf_path),
                "pages": n_pages, "text_chars_first2pages": len(sample),
            }
            with open(META_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

            saved += 1
            flag = "" if len(sample) > 200 else "  <-- little text, maybe scanned (OCR needed)"
            print(f"[ok] {cid} | {date_iso} | {n_pages}p | {len(sample)} chars | {title[:55]}{flag}")
        except Exception as e:
            print(f"[error] {cid}: {e}")

    print(f"Done. Saved {saved} new circulars. Metadata: {META_FILE}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args()
    main(args.limit)