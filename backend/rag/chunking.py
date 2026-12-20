
import json
import re
import hashlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "raw_documents.jsonl"
OUTPUT_FILE = PROJECT_ROOT / "data" / "chunks.jsonl"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


def clean_text(text):
    """Normalize whitespace without destroying paragraph structure."""

    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()



def split_into_chunks(text):
    """Create overlapping chunks without splitting words."""

    paragraphs = [
        p.strip()
        for p in text.split("\n")
        if p.strip()
    ]

    chunks = []
    current = ""

    def split_long_paragraph(paragraph):
        words = paragraph.split()
        result = []
        current_words = []

        for word in words:
            candidate = " ".join(current_words + [word])

            if len(candidate) <= CHUNK_SIZE:
                current_words.append(word)
            else:
                if current_words:
                    result.append(" ".join(current_words))

                overlap_words = []
                overlap_length = 0

                for previous_word in reversed(current_words):
                    if overlap_length + len(previous_word) + 1 > CHUNK_OVERLAP:
                        break

                    overlap_words.insert(0, previous_word)
                    overlap_length += len(previous_word) + 1

                current_words = overlap_words + [word]

        if current_words:
            result.append(" ".join(current_words))

        return result

    for paragraph in paragraphs:

        if len(paragraph) > CHUNK_SIZE:

            if current:
                chunks.append(current)
                current = ""

            chunks.extend(split_long_paragraph(paragraph))
            continue

        candidate = (
            current + "\n" + paragraph
            if current else paragraph
        )

        if len(candidate) <= CHUNK_SIZE:
            current = candidate

        else:
            if current:
                chunks.append(current)

            overlap = current[-CHUNK_OVERLAP:].strip() if current else ""

            current = (overlap + "\n" + paragraph).strip()

    if current:
        chunks.append(current)

    return chunks



def process_documents():

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        documents = [
            json.loads(line)
            for line in file
        ]

    all_chunks = []

    for document in documents:

        content = clean_text(document["content"])

        chunks = split_into_chunks(content)

        for index, chunk in enumerate(chunks):

            chunk_id = hashlib.sha256(
                f"{document['url']}:{index}:{chunk}".encode("utf-8")
            ).hexdigest()

            all_chunks.append({
                "id": chunk_id,
                "source": document["url"],
                "chunk_index": index,
                "text": chunk
            })

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:

        for chunk in all_chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    print("=" * 50)
    print("CHUNKING COMPLETED")
    print("=" * 50)

    print(f"Documents processed: {len(documents)}")
    print(f"Total chunks generated: {len(all_chunks)}")

    if all_chunks:
        print(
            "Average chunk length:",
            round(
                sum(len(c["text"]) for c in all_chunks)
                / len(all_chunks)
            )
        )

    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    process_documents()
