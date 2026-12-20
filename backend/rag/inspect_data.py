
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "raw_documents.jsonl"

documents = []

with DATA_FILE.open("r", encoding="utf-8") as file:
    for line in file:
        documents.append(json.loads(line))

print("=" * 60)
print("CRAWLER DATA INSPECTION")
print("=" * 60)

print(f"\nTotal documents: {len(documents)}")

total_words = 0

for doc in documents:
    word_count = len(doc["content"].split())
    total_words += word_count

print(f"Total extracted words: {total_words}")
print(f"Average words per document: {total_words // len(documents)}")

print("\nDOCUMENT DETAILS")
print("-" * 60)

for index, doc in enumerate(documents, start=1):
    word_count = len(doc["content"].split())

    print(f"\n{index}. {doc['url']}")
    print(f"   Words: {word_count}")
    print(f"   Content preview: {doc['content'][:180]}...")

print("\n" + "=" * 60)

# Display one complete document
print("\nFIRST DOCUMENT - FULL CONTENT")
print("-" * 60)

print(documents[0]["content"])
