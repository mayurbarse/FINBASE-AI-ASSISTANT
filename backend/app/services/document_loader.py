
import json
import logging
from pathlib import Path

import pymupdf


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "backend" / "data"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "processed"

JSONL_PATH = OUTPUT_DIR / "pages.jsonl"
TEXT_PATH = OUTPUT_DIR / "extracted_text.txt"

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


def extract_pdf_pages(pdf_path: Path) -> list[dict]:
    """
    Extract text page by page from one PDF.

    Each page retains its source filename and page number.
    """
    extracted_pages = []

    try:
        with pymupdf.open(pdf_path) as pdf:
            for page_index, page in enumerate(pdf):
                text = page.get_text("text", sort=True)

                extracted_pages.append({
                    "source": pdf_path.name,
                    "page": page_index + 1,
                    "total_pages": len(pdf),
                    "text": text.strip()
                })

        logger.info(
            "Extracted %s pages from %s",
            len(extracted_pages),
            pdf_path.name
        )

    except Exception:
        logger.exception("Failed to read PDF: %s", pdf_path.name)

    return extracted_pages


def load_all_pdfs() -> list[dict]:
    """
    Load every PDF from backend/data.
    """
    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"PDF data directory not found: {DATA_DIR}"
        )

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in: {DATA_DIR}"
        )

    all_pages = []

    for pdf_path in pdf_files:
        pages = extract_pdf_pages(pdf_path)
        all_pages.extend(pages)

    return all_pages


def save_extracted_data(pages: list[dict]) -> None:
    """
    Save extracted pages as JSONL and readable text.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with JSONL_PATH.open("w", encoding="utf-8") as jsonl_file:
        for page in pages:
            jsonl_file.write(
                json.dumps(page, ensure_ascii=False) + "\n"
            )

    with TEXT_PATH.open("w", encoding="utf-8") as text_file:
        for page in pages:
            text_file.write(
                f"\n\n{'=' * 70}\n"
                f"SOURCE: {page['source']}\n"
                f"PAGE: {page['page']}\n"
                f"{'=' * 70}\n\n"
            )
            text_file.write(page["text"])

    logger.info("Saved JSONL data to: %s", JSONL_PATH)
    logger.info("Saved readable text to: %s", TEXT_PATH)


def main():
    print("\nStarting FinBase PDF ingestion...\n")

    pages = load_all_pdfs()

    if not pages:
        raise RuntimeError(
            "No pages were extracted. Check the PDF files."
        )

    save_extracted_data(pages)

    total_characters = sum(
        len(page["text"]) for page in pages
    )

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"PDF files found: {len(list(DATA_DIR.glob('*.pdf')))}")
    print(f"Pages extracted: {len(pages)}")
    print(f"Total characters: {total_characters:,}")
    print(f"Output directory: {OUTPUT_DIR}")
    print("========================================")
    print("\nPDF ingestion completed successfully!")


if __name__ == "__main__":
    main()
