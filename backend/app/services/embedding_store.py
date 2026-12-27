import json
from pathlib import Path
from collections import Counter

import chromadb
from sentence_transformers import SentenceTransformer


ROOT_DIR = Path(__file__).resolve().parents[3]

CHUNKS_FILE = ROOT_DIR / "backend" / "processed" / "chunks.jsonl"
VECTOR_DB_DIR = ROOT_DIR / "backend" / "vector_store"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "finbase_knowledge"
BATCH_SIZE = 64


def load_chunks():
    chunks = []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            item = json.loads(line)

            # IMPORTANT: The actual field is chunk_id, not id.
            chunk_id = item["chunk_id"]
            text = item["text"]
            metadata = item.get("metadata", {})

            clean_metadata = {
                key: value
                for key, value in metadata.items()
                if value is not None
                and isinstance(value, (str, int, float, bool))
            }

            chunks.append({
                "id": str(chunk_id),
                "text": text,
                "metadata": clean_metadata
            })

    return chunks


def build_vector_store():
    print("Loading chunks...")
    chunks = load_chunks()

    if not chunks:
        raise ValueError("No chunks found.")

    print(f"Loaded {len(chunks)} chunks.")

    # Validate IDs before modifying the database.
    ids = [item["id"] for item in chunks]
    duplicates = [
        key for key, count in Counter(ids).items()
        if count > 1
    ]

    if duplicates:
        raise ValueError(f"Duplicate chunk IDs found: {duplicates[:5]}")

    print("Chunk IDs validated: all unique.")

    print(f"Loading embedding model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    print("Connecting to ChromaDB...")
    client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))

    # Rebuild collection.
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    print("Generating embeddings and storing chunks...")

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]

        texts = [item["text"] for item in batch]

        embeddings = model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        ).tolist()

        collection.add(
            ids=[item["id"] for item in batch],
            documents=texts,
            metadatas=[item["metadata"] for item in batch],
            embeddings=embeddings
        )

        print(
            f"Stored {min(start + BATCH_SIZE, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    print("\n========== VECTOR DATABASE REPORT ==========")
    print("Collection:", COLLECTION_NAME)
    print("Embedding model:", MODEL_NAME)
    print("Total chunks stored:", collection.count())
    print("============================================")


if __name__ == "__main__":
    build_vector_store()