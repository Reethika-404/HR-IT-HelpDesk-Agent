
import re


def split_text(text):
    sections = re.split(
        r"(?m)(?=^\d+\.\s+[A-Z][A-Z\s&/-]+$)",
        text
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if section:
            chunks.append(section)

    return chunks


if __name__ == "__main__":
    from app.rag.document_loader import load_documents

    documents = load_documents()

    for doc in documents:
        chunks = split_text(doc["content"])

        print(f"\nSource: {doc['source']}")
        print(f"Total chunks: {len(chunks)}")

        for index, chunk in enumerate(chunks, start=1):
            print(f"\nChunk {index}:")
            print(chunk)
