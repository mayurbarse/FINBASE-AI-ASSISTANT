
import hashlib
import json
import logging
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "cleaned_pages.jsonl"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "chunks.jsonl"
REPORT_FILE = OUTPUT_DIR / "chunking_report.json"

CHUNK_SIZE = 700
CHUNK_OVERLAP = 100

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


def create_chunk_id(source: str, page: int, start_index: int, text: str):
    """
    Create a deterministic unique ID for every chunk.
    """
    content = f"{source}|{page}|{start_index}|{text}"

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def load_cleaned_pages():
    """
    Read the cleaned page-level JSONL file.
    """
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Cleaned data not found: {INPUT_FILE}. "
            "Run preprocessing.py first."
        )

    pages = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                pages.append(json.loads(line))

    return pages


def split_page(page, splitter):
    """
    Split one PDF page into smaller chunks.

    Each chunk inherits the source PDF, page number
    and document category from its original page.
    """
    text = page.get("text", "").strip()

    if not text:
        return []

    metadata = {
        "source": page["source"],
        "page": page["page"],
        "total_pages": page["total_pages"],
        "category": page["category"],
    }

    split_documents = splitter.create_documents(
        texts=[text],
        metadatas=[metadata]
    )

    chunks = []

    for document in split_documents:
        chunk_text = document.page_content.strip()

        if not chunk_text:
            continue

        start_index = document.metadata.get("start_index", -1)

        chunk_id = create_chunk_id(
            source=metadata["source"],
            page=metadata["page"],
            start_index=start_index,
            text=chunk_text
        )

        chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "metadata": {
                **metadata,
                "start_index": start_index,
                "chunk_size": len(chunk_text)
            }
        })

    return chunks


def create_chunks(pages):
    """
    Create chunks from all cleaned PDF pages.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,

        # Prefer keeping paragraphs and table rows together.
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],

        length_function=len,
        add_start_index=True,
        strip_whitespace=True
    )

    all_chunks = []

    for page in pages:
        page_chunks = split_page(page, splitter)
        all_chunks.extend(page_chunks)

        logger.info(
            "%s | Page %s | Created %s chunks",
            page["source"],
            page["page"],
            len(page_chunks)
        )

    return all_chunks


def save_chunks(chunks):
    """
    Save chunks and their metadata as JSONL.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    sizes = [len(chunk["text"]) for chunk in chunks]

    report = {
        "total_chunks": len(chunks),
        "chunk_size_setting": CHUNK_SIZE,
        "chunk_overlap_setting": CHUNK_OVERLAP,
        "minimum_chunk_length": min(sizes, default=0),
        "maximum_chunk_length": max(sizes, default=0),
        "average_chunk_length": (
            round(sum(sizes) / len(sizes), 2)
            if sizes else 0
        ),
        "unique_chunk_ids": len({
            chunk["chunk_id"] for chunk in chunks
        }),
        "output_file": str(OUTPUT_FILE)
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report


def main():
    print("\nStarting FinBase document chunking...\n")

    pages = load_cleaned_pages()

    if not pages:
        raise RuntimeError("No cleaned pages available.")

    chunks = create_chunks(pages)

    if not chunks:
        raise RuntimeError("No chunks were created.")

    report = save_chunks(chunks)

    print("\n========== CHUNKING REPORT ==========")
    print(f"Pages processed: {len(pages)}")
    print(f"Total chunks: {report['total_chunks']}")
    print(f"Configured chunk size: {CHUNK_SIZE}")
    print(f"Configured overlap: {CHUNK_OVERLAP}")
    print(
        f"Minimum chunk length: "
        f"{report['minimum_chunk_length']}"
    )
    print(
        f"Maximum chunk length: "
        f"{report['maximum_chunk_length']}"
    )
    print(
        f"Average chunk length: "
        f"{report['average_chunk_length']}"
    )
    print(
        f"Unique chunk IDs: "
        f"{report['unique_chunk_ids']}"
    )
    print(f"Saved to: {OUTPUT_FILE}")
    print("=====================================")

    print("\nChunking completed successfully!")


if __name__ == "__main__":
    main()
