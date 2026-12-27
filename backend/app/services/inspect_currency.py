
import pymupdf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PDF = ROOT / "backend" / "data" / "sample_1.pdf"
OUTPUT = ROOT / "backend" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

with pymupdf.open(PDF) as doc:
    page = doc[1]  # PDF page 2

    # Render the original page for visual verification.
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
    image_path = OUTPUT / "currency_inspection.png"
    pix.save(image_path)

    print("Original PDF page:", 2)
    print("Rendered image:", image_path)

    # Inspect the extracted text and font information.
    raw = page.get_text("rawdict")

    print("\n========== CURRENCY FONT INSPECTION ==========")

    for block in raw["blocks"]:
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                chars = span.get("chars", [])
                text = "".join(c["c"] for c in chars)

                if "I10" in text or "I50" in text:
                    print("\nExtracted text:", repr(text))
                    print("Font:", span.get("font"))
                    print("Character details:")

                    for char in chars:
                        if char["c"] in ["I", "1", "0", "₹"]:
                            print(
                                repr(char["c"]),
                                "Unicode:",
                                hex(ord(char["c"]))
                            )

    print("\n==============================================")
