import re
from pypdf import PdfReader


def extract_pages(pdf_path):
    """Har page ka cleaned text, (page_number, text) ki list me."""
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = re.sub(r"Page \d+ of \d+", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            pages.append((i, text))
    return pages


def chunk_pages(pages, size=1000, overlap=150):
    """Fixed-size chunks (characters), page boundary ke andar rehte hain."""
    chunks = []
    for page_no, text in pages:
        start = 0
        while start < len(text):
            end = min(start + size, len(text))
            chunk = text[start:end].strip()
            if len(chunk) > 50:
                chunks.append({"page": page_no, "text": chunk})
            if end == len(text):
                break
            start = end - overlap
    return chunks