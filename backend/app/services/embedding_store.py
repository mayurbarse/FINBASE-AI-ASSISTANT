
import time
import json
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types


ROOT_DIR = Path(__file__).resolve().parents[3]

CHUNKS_FILE = ROOT_DIR / "backend" / "processed" / "chunks.jsonl"
VECTOR_DB_DIR = ROOT_DIR / "backend" / "vector_store"

MODEL_NAME = "gemini-embedding-001"
COLLECTION_NAME = "finbase_knowledge"

BATCH_SIZE = 16
EMBEDDING_DIMENSION = 768
DELAY_SECONDS = 11


def load_chunks():
    chunks = []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            item = json.loads(line)
            metadata = item.get("metadata", {})

            clean_metadata = {
                key: value
                for key, value in metadata.items()
                if value is not None
                and isinstance(value, (str, int, float, bool))
            }

            chunks.append({
                "id": str(item["chunk_id"]),
                "text": item["text"],
                "metadata": clean_metadata
            })

    return chunks


def build_vector_store():
    load_dotenv(ROOT_DIR / ".env", override=True)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    chunks = load_chunks()

    if not chunks:
        raise ValueError("No chunks found.")

    ids = [item["id"] for item in chunks]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs found.")

    print(f"Loaded {len(chunks)} chunks.")

    client = genai.Client(api_key=api_key)

    chroma_client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    try:
        chroma_client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    total_batches = (len(chunks) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_number, start in enumerate(
        range(0, len(chunks), BATCH_SIZE), start=1
    ):
        batch = chunks[start:start + BATCH_SIZE]

        response = client.models.embed_content(
            model=MODEL_NAME,
            contents=[item["text"] for item in batch],
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=EMBEDDING_DIMENSION
            )
        )

        embeddings = [
            item.values for item in response.embeddings
        ]

        collection.add(
            ids=[item["id"] for item in batch],
            documents=[item["text"] for item in batch],
            metadatas=[item["metadata"] for item in batch],
            embeddings=embeddings
        )

        stored = min(start + BATCH_SIZE, len(chunks))

        print(
            f"Stored {stored}/{len(chunks)} chunks "
            f"(Batch {batch_number}/{total_batches})"
        )

        if stored < len(chunks):
            time.sleep(DELAY_SECONDS)

    print("\n========== VECTOR DATABASE REPORT ==========")
    print("Collection:", COLLECTION_NAME)
    print("Embedding model:", MODEL_NAME)
    print("Total chunks stored:", collection.count())
    print("============================================")


if __name__ == "__main__":
    build_vector_store()
