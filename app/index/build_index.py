import json
from pathlib import Path

import chromadb
from fastembed import TextEmbedding

from app.index.chunking import extract_pages, chunk_pages

META_FILE = Path("data/metadata.jsonl")
CHROMA_DIR = "data/chroma"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
BATCH = 64


def main():
    records = [json.loads(l) for l in META_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    model = TextEmbedding(MODEL_NAME)

    client = chromadb.PersistentClient(path=CHROMA_DIR)
    try:
        client.delete_collection("circulars")
    except Exception:
        pass
    col = client.create_collection("circulars", metadata={"hnsw:space": "cosine"})

    total = 0
    for rec in records:
        pages = extract_pages(rec["pdf_path"])
        chunks = chunk_pages(pages)
        if not chunks:
            print(f"[skip] no text: {rec['id']}")
            continue

        texts = [c["text"] for c in chunks]
        embeddings = [e.tolist() for e in model.embed(texts)]
        ids = [f"{rec['id']}_{j}" for j in range(len(chunks))]
        metas = [{
            "circular_id": rec["id"], "regulator": rec["regulator"],
            "title": rec["title"], "date": rec["date"] or "",
            "page": c["page"], "page_url": rec["page_url"],
        } for c in chunks]

        for i in range(0, len(ids), BATCH):
            col.add(ids=ids[i:i+BATCH], documents=texts[i:i+BATCH],
                    embeddings=embeddings[i:i+BATCH], metadatas=metas[i:i+BATCH])
        total += len(chunks)
        print(f"[ok] {rec['id']} -> {len(chunks)} chunks | {rec['title'][:50]}")

    print(f"Done. Total chunks indexed: {total}")


if __name__ == "__main__":
    main()