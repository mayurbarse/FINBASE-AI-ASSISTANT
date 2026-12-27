
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


ROOT_DIR = Path(__file__).resolve().parents[3]
VECTOR_DB_DIR = ROOT_DIR / "backend" / "vector_store"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "finbase_knowledge"

TOP_K = 5


class FinBaseRetriever:
    def __init__(self):
        print("Loading retrieval model...")

        self.model = SentenceTransformer(MODEL_NAME)

        self.client = chromadb.PersistentClient(
            path=str(VECTOR_DB_DIR)
        )

        self.collection = self.client.get_collection(
            name=COLLECTION_NAME
        )

        print(
            "Retriever ready. Stored chunks:",
            self.collection.count()
        )

    def search(self, question: str, top_k: int = TOP_K):
        if not question or not question.strip():
            return []

        question_embedding = self.model.encode(
            [question],
            normalize_embeddings=True
        ).tolist()

        results = self.collection.query(
            query_embeddings=question_embedding,
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        retrieved_chunks = []

        for i in range(len(results["documents"][0])):
            metadata = results["metadatas"][0][i]

            retrieved_chunks.append({
                "text": results["documents"][0][i],
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown"),
                "category": metadata.get("category", "Unknown"),
                "distance": round(
                    results["distances"][0][i], 4
                )
            })

        return retrieved_chunks


if __name__ == "__main__":
    retriever = FinBaseRetriever()

    question = "What additional interest rate do senior citizens get on fixed deposits?"

    print("\nQUESTION:", question)
    print("\n========== RETRIEVED RESULTS ==========")

    results = retriever.search(question)

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Category:", result["category"])
        print("Distance:", result["distance"])
        print("Text:", result["text"][:500])

    print("\n======================================")
