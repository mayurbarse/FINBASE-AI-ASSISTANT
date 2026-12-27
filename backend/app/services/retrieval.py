
import json
import math
import re
from pathlib import Path
from collections import Counter, defaultdict


ROOT_DIR = Path(__file__).resolve().parents[3]
CHUNKS_FILE = ROOT_DIR / "backend" / "processed" / "chunks.jsonl"

TOP_K = 5


class FinBaseRetriever:
    def __init__(self):
        print("Loading BM25 retrieval index...")

        self.documents = []

        with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    self.documents.append(json.loads(line))

        self.tokenized_documents = [
            self._tokenize(item["text"])
            for item in self.documents
        ]

        self.document_lengths = [
            len(tokens) for tokens in self.tokenized_documents
        ]

        self.average_length = (
            sum(self.document_lengths) / len(self.document_lengths)
            if self.document_lengths else 0
        )

        self.document_frequency = defaultdict(int)
        self.term_frequencies = []

        for tokens in self.tokenized_documents:
            frequencies = Counter(tokens)
            self.term_frequencies.append(frequencies)

            for term in frequencies:
                self.document_frequency[term] += 1

        print("BM25 retriever ready. Stored chunks:", len(self.documents))

    @staticmethod
    def _tokenize(text):
        return re.findall(r"[a-z0-9]+", text.lower())

    def search(self, question: str, top_k: int = TOP_K):
        query_terms = self._tokenize(question)

        if not query_terms or not self.documents:
            return []

        k1 = 1.5
        b = 0.75
        total_documents = len(self.documents)

        scores = []

        for index, frequencies in enumerate(self.term_frequencies):
            document_length = self.document_lengths[index]
            score = 0.0

            for term in query_terms:
                frequency = frequencies.get(term, 0)

                if frequency == 0:
                    continue

                df = self.document_frequency[term]

                idf = math.log(
                    1 + (
                        total_documents - df + 0.5
                    ) / (df + 0.5)
                )

                denominator = frequency + k1 * (
                    1 - b + b * document_length / self.average_length
                )

                score += idf * (
                    frequency * (k1 + 1) / denominator
                )

            if score > 0:
                scores.append((score, index))

        scores.sort(reverse=True)

        results = []

        for score, index in scores[:top_k]:
            item = self.documents[index]
            metadata = item.get("metadata", {})

            results.append({
                "text": item["text"],
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown"),
                "category": metadata.get("category", "Unknown"),
                "distance": round(1 / (1 + score), 4)
            })

        return results


if __name__ == "__main__":
    retriever = FinBaseRetriever()

    question = "What additional interest rate do senior citizens get on fixed deposits?"

    print("\nQUESTION:", question)
    print("\n========== RETRIEVED RESULTS ==========")

    for index, result in enumerate(retriever.search(question), start=1):
        print(f"\nResult {index}")
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Text:", result["text"][:400])

    print("\n======================================")
