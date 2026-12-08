"""Hybrid retrieval: Qdrant vector search + BM25 + Reciprocal Rank Fusion."""
import json
from pathlib import Path
from rank_bm25 import BM25Okapi
from .embeddings import LocalVectorStore, ROOT, CHUNKS_FILE

class HybridRetriever:
    def __init__(self):
        self.store = LocalVectorStore()
        self.documents = []
        if CHUNKS_FILE.exists():
            self.documents = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
        tokenized = [item["text"].lower().split() for item in self.documents]
        self.bm25 = BM25Okapi(tokenized) if tokenized else None

    def search(self, query, top_k=5, candidate_k=12, use_reranker=True):
        vector_results = self.store.vector_search(query, limit=candidate_k)
        bm25_results = []
        if self.bm25 and self.documents:
            scores = self.bm25.get_scores(query.lower().split())
            order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:candidate_k]
            bm25_results = [
                {"text": self.documents[i]["text"],
                 "metadata": self.documents[i].get("metadata", {}),
                 "bm25_score": float(scores[i])}
                for i in order if scores[i] > 0
            ]

        # Reciprocal Rank Fusion combines the two ranked result lists.
        combined = {}
        for result_list in (vector_results, bm25_results):
            for rank, item in enumerate(result_list, start=1):
                key = (item["metadata"].get("source", ""), item["metadata"].get("chunk_index"), item["text"])
                if key not in combined:
                    combined[key] = dict(item)
                    combined[key]["rrf_score"] = 0.0
                combined[key]["rrf_score"] += 1.0 / (60 + rank)

        results = sorted(combined.values(), key=lambda item: item["rrf_score"], reverse=True)
        if use_reranker and results:
            try:
                from sentence_transformers import CrossEncoder
                if not hasattr(self, "_reranker"):
                    self._reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
                pairs = [(query, item["text"]) for item in results[:candidate_k]]
                scores = self._reranker.predict(pairs)
                for item, score in zip(results, scores):
                    item["rerank_score"] = float(score)
                results.sort(key=lambda item: item.get("rerank_score", -999), reverse=True)
            except Exception as exc:
                print(f"Cross-encoder reranking skipped: {exc}")
        return results[:top_k]

    def close(self):
        self.store.close()
