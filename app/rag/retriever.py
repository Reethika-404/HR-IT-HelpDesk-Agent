from app.rag.vector_store import collection
from app.rag.embedding_model import generate_embeddings


def retrieve_relevant_chunks(query, n_results=3):

    query_embedding = generate_embeddings([query])

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    return results


if __name__ == "__main__":

    question = "What should I do if I forget my company account password?"

    results = retrieve_relevant_chunks(question)

    for i, document in enumerate(results["documents"][0]):
        print(f"\nResult {i + 1}:")
        print("Document:", document)
        print("Metadata:", results["metadatas"][0][i])
        print("Distance:", results["distances"][0][i])
