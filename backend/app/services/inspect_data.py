
import json
import re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "backend" / "processed" / "cleaned_pages.jsonl"

pages = []

with INPUT.open("r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            pages.append(json.loads(line))

all_text = "\n".join(page["text"] for page in pages)

print("\n========== DATA QUALITY DIAGNOSTICS ==========")

# 1. Check whether suspicious encoding sequences exist in stored data.
patterns = ["â€¢", "â€™", "â€œ", "â€", "Ã", "\ufffd"]

print("\n1. Encoding indicators:")
for pattern in patterns:
    print(f"{repr(pattern)}: {all_text.count(pattern)} occurrences")

# 2. Find possible currency extraction problems.
currency_candidates = re.findall(
    r"\bI(?=\s*\d)[I\d,\.]*",
    all_text
)

print("\n2. Possible currency extraction issues:")
print("Occurrences:", len(currency_candidates))
print("Examples:", currency_candidates[:25])

# 3. Print actual stored text around Digital Gold.
print("\n3. Digital Gold sample:")
for page in pages:
    if "Digital Gold" in page["text"]:
        position = page["text"].find("Digital Gold")
        sample = page["text"][max(0, position - 100):position + 500]
        print("Source:", page["source"])
        print("Page:", page["page"])
        print("Stored text:", repr(sample))
        break

# 4. Check Unicode code points for the bullet.
print("\n4. Unicode inspection:")
for char in ["•", "â", "€", "₹"]:
    print(
        repr(char),
        "Unicode:",
        [hex(ord(c)) for c in char]
    )

print("\n==============================================")

