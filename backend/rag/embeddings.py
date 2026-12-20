
import json
import uuid
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHUNKS_FILE = PROJECT_ROOT / "data" / "chunks.jsonl"
QDRANT_PATH = PROJECT_ROOT / "data" / "qdrant_db"
COLLECTION_NAME = "gole_knowledge"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 32
POINT_NAMESPACE = uuid.UUID(
    "12345678-1234-5678-1234-567812345678"
)


def load_chunks():
    chunks = []

    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {CHUNKS_FILE}"
        )

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    if not chunks:
        raise ValueError("No chunks found in chunks.jsonl")

    print(f"Loaded chunks: {len(chunks)}")

    return chunks


def generate_embeddings(chunks, model):
    texts = [chunk["text"] for chunk in chunks]

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    print("Embedding shape:", embeddings.shape)

    return embeddings

def store_in_qdrant(chunks, embeddings, client):
    vector_size = embeddings.shape[1]
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)
        print("Deleted old collection for fresh indexing.")

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=vector_size,
            distance=models.Distance.COSINE
        )
    )

    print("Created Qdrant collection:", COLLECTION_NAME)

    # Insert embeddings in batches.
    for start in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[start:start + BATCH_SIZE]
        batch_embeddings = embeddings[start:start + BATCH_SIZE]

        points = []

        for chunk, embedding in zip(
            batch_chunks,
            batch_embeddings
        ):
            point_id = str(
                uuid.uuid5(POINT_NAMESPACE, chunk["id"])
            )

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding.tolist(),
                    payload={
                        "text": chunk["text"],
                        "source": chunk["source"],
                        "chunk_index": chunk["chunk_index"]
                    }
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

        stored = min(start + BATCH_SIZE, len(chunks))
        print(f"Stored {stored}/{len(chunks)} chunks")

    print("All embeddings stored successfully.")

def main():
    print("Loading embedding model:", MODEL_NAME)

    model = SentenceTransformer(MODEL_NAME)

    vector_size = model.get_embedding_dimension()

    print("Vector dimensions:", vector_size)

    chunks = load_chunks()

    embeddings = generate_embeddings(chunks, model)

    if embeddings.shape[1] != vector_size:
        raise ValueError(
            "Embedding dimensions do not match model dimensions."
        )

    # Initialize local Qdrant database.
    QDRANT_PATH.mkdir(parents=True, exist_ok=True)

    client = QdrantClient(path=str(QDRANT_PATH))

    try:
        store_in_qdrant(chunks, embeddings, client)

        collection_info = client.get_collection(COLLECTION_NAME)

        print("\nIndexing completed successfully.")
        print("Stored points:", collection_info.points_count)
        print("Vector dimensions:", vector_size)
        print("Database location:", QDRANT_PATH)

    finally:
        client.close()


if __name__ == "__main__":
    main()
