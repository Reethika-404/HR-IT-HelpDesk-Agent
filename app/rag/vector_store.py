from pathlib import Path
import chromadb

from app.rag.document_loader import load_documents
from app.rag.text_splitter import split_text
from app.rag.embedding_model import generate_embeddings


# Set up persistent ChromaDB storage
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_PATH))

# Create or access our policy collection
collection = client.get_or_create_collection(
    name="workmate_policies",
    metadata={"hnsw:space": "cosine"}
)


def index_documents():
    documents = load_documents()

    all_chunks = []
    all_ids = []
    all_metadata = []

    for doc in documents:
        chunks = split_text(doc["content"])

        for index, chunk in enumerate(chunks):
            all_chunks.append(chunk)

            all_ids.append(
                f"{doc['source']}_chunk_{index}"
            )

            all_metadata.append({
                "source": doc["source"],
                "chunk_number": index + 1
            })

    # Generate embeddings for all chunks
    embeddings = generate_embeddings(all_chunks)

    # Store documents, embeddings and metadata
    collection.upsert(
        ids=all_ids,
        documents=all_chunks,
        embeddings=embeddings.tolist(),
        metadatas=all_metadata
    )

    print("Documents successfully indexed!")
    print("Total chunks indexed:", collection.count())


if __name__ == "__main__":
    index_documents()

print("\nStored document count:", collection.count())