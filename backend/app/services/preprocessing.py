
import json
import logging
import re
import unicodedata
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PROCESSED_DIR = PROJECT_ROOT / "backend" / "processed"

INPUT_FILE = PROCESSED_DIR / "pages.jsonl"
OUTPUT_FILE = PROCESSED_DIR / "cleaned_pages.jsonl"
REPORT_FILE = PROCESSED_DIR / "preprocessing_report.json"

CATEGORY_MAP = {
    "sample_1.pdf": "fixed_deposits_wealth",
    "sample_2.pdf": "payments_upi",
    "sample_3.pdf": "credit_cards",
    "sample_4.pdf": "savings_banking",
    "sample_5.pdf": "personal_loans",
    "sample_6.pdf": "kyc_security",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """
    Perform conservative text cleaning.

    Important:
    - Do not change financial amounts.
    - Do not replace suspicious currency symbols automatically.
    - Preserve table rows and policy wording.
    """

    if not text:
        return ""

    # Normalize Unicode characters.
    text = unicodedata.normalize("NFC", text)

    # Normalize line endings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Replace non-breaking spaces.
    text = text.replace("\u00a0", " ")

    # Remove zero-width formatting characters.
    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    # Remove trailing spaces without changing table spacing.
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Limit excessive blank lines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def preprocess_pages():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}. "
            "Run document_loader.py first."
        )

    cleaned_pages = []

    total_pages = 0
    empty_pages = 0
    total_characters = 0
    replacement_characters = 0

    category_counts = Counter()

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            page = json.loads(line)

            cleaned = clean_text(page.get("text", ""))

            page["text"] = cleaned
            page["category"] = CATEGORY_MAP.get(
                page["source"],
                "uncategorized"
            )

            # Preserve original source and page metadata.
            cleaned_pages.append(page)

            total_pages += 1
            total_characters += len(cleaned)

            if not cleaned:
                empty_pages += 1

            replacement_characters += cleaned.count("\ufffd")

            category_counts[page["category"]] += 1

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for page in cleaned_pages:
            file.write(
                json.dumps(page, ensure_ascii=False) + "\n"
            )

    # Record quality information for inspection.
    report = {
        "total_pages": total_pages,
        "total_characters": total_characters,
        "empty_pages": empty_pages,
        "replacement_characters": replacement_characters,
        "pages_by_category": dict(category_counts),
        "output_file": str(OUTPUT_FILE),
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\n========== PREPROCESSING REPORT ==========")
    print(f"Pages processed: {total_pages}")
    print(f"Characters after cleaning: {total_characters:,}")
    print(f"Empty pages: {empty_pages}")
    print(f"Replacement characters: {replacement_characters}")
    print("\nPages by category:")

    for category, count in category_counts.items():
        print(f"  {category}: {count}")

    print("\nCleaned file:", OUTPUT_FILE)
    print("Report file:", REPORT_FILE)
    print("==========================================")

    return cleaned_pages


if __name__ == "__main__":
    preprocess_pages()
