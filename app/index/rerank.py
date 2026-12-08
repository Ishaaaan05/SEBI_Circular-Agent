from fastembed.rerank.cross_encoder import TextCrossEncoder

from app.index.hybrid import search_hybrid

RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
_encoder = None


def _enc():
    global _encoder
    if _encoder is None:
        _encoder = TextCrossEncoder(model_name=RERANK_MODEL)
    return _encoder


def search_rerank(query, k=5, pool=30):
    cands = search_hybrid(query, k=pool)
    scores = list(_enc().rerank(query, [c["text"] for c in cands]))
    order = sorted(range(len(cands)), key=lambda i: scores[i], reverse=True)
    return [{**cands[i], "rerank_score": float(scores[i])} for i in order[:k]]


if __name__ == "__main__":
    print(TextCrossEncoder.list_supported_models()[:5])