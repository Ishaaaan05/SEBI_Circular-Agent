import sys
from pypdf import PdfReader

pdf = f"data/raw/sebi/{sys.argv[1]}.pdf"
text = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(pdf).pages[:2]).split())
print(text[:2500])