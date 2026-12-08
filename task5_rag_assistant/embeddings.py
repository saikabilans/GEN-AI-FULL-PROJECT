import json
import os
import uuid
from pathlib import Path
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
CHUNKS_FILE = ROOT / "models" / "rag_chunks.json"
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION = os.getenv("QDRANT_COLLECTION", "Product-Market")
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

class LocalVectorStore:
    def __init__(self):
        self.model = SentenceTransformer(MODEL_NAME)
        self.client = QdrantClient(url=QDRANT_URL, timeout=30)
        self.vector_size = self.model.get_sentence_embedding_dimension()

    def index_chunks(self, chunks, recreate=True):
        if not chunks:
            raise ValueError("No chunks to index. Check your documents folder.")
        names = [item.name for item in self.client.get_collections().collections]
        if recreate and COLLECTION in names:
            self.client.delete_collection(collection_name=COLLECTION)
        if COLLECTION not in names or recreate:
            self.client.create_collection(
                collection_name=COLLECTION,
                vectors_config=models.VectorParams(
                    size=self.vector_size,
                    distance=models.Distance.COSINE
                )
            )
        texts = [item["text"] for item in chunks]
        vectors = self.model.encode(
            texts, normalize_embeddings=True, show_progress_bar=True
        ).tolist()
        points = []
        saved = []
        for chunk, vector in zip(chunks, vectors):
            payload = {"text": chunk["text"], "metadata": chunk["metadata"]}
            points.append(models.PointStruct(
                id=str(uuid.uuid4()), vector=vector, payload=payload
            ))
            saved.append(payload)
        batch_size = 64
        for start in range(0, len(points), batch_size):
            self.client.upsert(
                collection_name=COLLECTION,
                points=points[start:start + batch_size],
                wait=True
            )
        CHUNKS_FILE.parent.mkdir(parents=True, exist_ok=True)
        CHUNKS_FILE.write_text(
            json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Indexed {len(points)} chunks in Docker Qdrant at {QDRANT_URL}.")
        return len(points)

    def vector_search(self, query, limit=12):
        vector = self.model.encode(query, normalize_embeddings=True).tolist()
        response = self.client.query_points(
            collection_name=COLLECTION,
            query=vector,
            limit=limit,
            with_payload=True
        )
        results = []
        for point in response.points:
            payload = point.payload or {}
            results.append({
                "text": payload.get("text", ""),
                "metadata": payload.get("metadata", {}),
                "vector_score": float(point.score)
            })
        return results

    def close(self):
        self.client.close()
