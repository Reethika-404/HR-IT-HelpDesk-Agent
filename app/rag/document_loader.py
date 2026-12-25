
from pathlib import Path


# Locate the project's policy folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLICY_FOLDER = PROJECT_ROOT / "data" / "policies"


def load_documents():
    documents = []

    for file_path in POLICY_FOLDER.glob("*.txt"):
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

            documents.append({
                "source": file_path.name,
                "content": content
            })

    return documents


if __name__ == "__main__":
    docs = load_documents()

    print(f"Total documents loaded: {len(docs)}")

    for doc in docs:
        print(f"\nSource: {doc['source']}")
        print(f"Content length: {len(doc['content'])} characters")
