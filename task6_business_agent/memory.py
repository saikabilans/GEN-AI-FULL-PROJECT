import os
import uuid
from collections import defaultdict, deque
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


class AgentMemory:


    def __init__(self, window_size=8):


        self.messages = defaultdict(
            lambda: deque(maxlen=window_size)
        )


        self.client = None
        self.embedding_model = None


        self.collection_name = os.getenv(
            "AGENT_MEMORY_COLLECTION",
            "business_agent_memory"
        )


    def add_message(self, user_id, role, content):


        self.messages[user_id].append({
            "role": role,
            "content": content
        })


    def get_messages(self, user_id):


        return list(self.messages[user_id])


    def connect_qdrant(self):


        if self.client is not None:
            return


        qdrant_url = os.getenv(
            "QDRANT_URL",
            "http://localhost:6333"
        )


        model_name = os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2"
        )


        self.client = QdrantClient(url=qdrant_url)


        self.embedding_model = SentenceTransformer(
            model_name
        )


        collections = self.client.get_collections()


        collection_names = [
            collection.name
            for collection in collections.collections
        ]


        if self.collection_name not in collection_names:


            vector_size = (
                self.embedding_model
                .get_sentence_embedding_dimension()
            )


            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )


    def save_fact(self, user_id, fact):


        self.connect_qdrant()


        vector = self.embedding_model.encode(
            fact,
            normalize_embeddings=True
        ).tolist()


        point = models.PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "user_id": user_id,
                "fact": fact
            }
        )


        self.client.upsert(
            collection_name=self.collection_name,
            points=[point]
        )


        return point.id

    def search_facts(self, user_id, question, limit=3):


        self.connect_qdrant()


        query_vector = self.embedding_model.encode(
            question,
            normalize_embeddings=True
        ).tolist()


        result = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="user_id",
                        match=models.MatchValue(
                            value=user_id
                        )
                    )
                ]
            ),
            with_payload=True
        )


        return [
            point.payload.get("fact", "")
            for point in result.points
        ]

    def close(self):

        if self.client is not None:
            self.client.close()
            self.client = None