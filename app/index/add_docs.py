import chromadb
from fastembed import TextEmbedding

from app.index.build_index import CHROMA_DIR, MODEL_NAME
from app.index.chunking import chunk_pages, extract_pages


def add_records(records):
    if not records:
        return 0
    model = TextEmbedding(MODEL_NAME)
    col = chromadb.PersistentClient(path=CHROMA_DIR).get_collection("circulars")
    total = 0
    for rec in records:
        chunks = chunk_pages(extract_pages(rec["pdf_path"]))
        if not chunks:
            print(f"[skip] no text: {rec['id']}")
            continue
        texts = [c["text"] for c in chunks]
        embs = [e.tolist() for e in model.embed(texts)]
        ids = [f"{rec['id']}_{j}" for j in range(len(chunks))]
        metas = [{
            "circular_id": rec["id"], "regulator": rec["regulator"], "title": rec["title"],
            "date": rec["date"] or "", "page": c["page"], "page_url": rec["page_url"],
        } for c in chunks]
        col.upsert(ids=ids, documents=texts, embeddings=embs, metadatas=metas)
        total += len(chunks)
    return total