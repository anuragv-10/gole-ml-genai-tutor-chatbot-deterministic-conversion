
from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "qdrant_db"
COLLECTION_NAME = "gole_knowledge"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5


class GoleRetriever:

    def __init__(self):

        print("Loading embedding model...")

        self.model = SentenceTransformer(MODEL_NAME)

        print("Connecting to Qdrant...")

        self.client = QdrantClient(path=str(DB_PATH))

        if not self.client.collection_exists(COLLECTION_NAME):
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' not found."
            )

        print("Retriever initialized successfully.")

    def search(self, question, top_k=TOP_K):

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Convert question into an embedding.
        query_vector = self.model.encode(
            question,
            normalize_embeddings=True
        ).tolist()

        # Search Qdrant.
        results = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=top_k,
            with_payload=True
        ).points

        retrieved_documents = []

        for result in results:

            payload = result.payload or {}

            retrieved_documents.append({
                "text": payload.get("text", ""),
                "source": payload.get("source", ""),
                "chunk_index": payload.get("chunk_index", -1),
                "score": float(result.score)
            })

        return retrieved_documents

    def close(self):
        self.client.close()


if __name__ == "__main__":

    retriever = GoleRetriever()

    try:

        question = "How are Gole symbols constructed?"

        print("\nQuestion:", question)
        print("\nRetrieving relevant documents...\n")

        results = retriever.search(question)

        for index, result in enumerate(results, start=1):

            print("=" * 65)
            print(f"RESULT {index}")
            print("=" * 65)

            print("Similarity score:", round(result["score"], 4))
            print("Source:", result["source"])
            print("Chunk index:", result["chunk_index"])

            print("\nContent:")
            print(result["text"])

            print()

    finally:
        retriever.close()
