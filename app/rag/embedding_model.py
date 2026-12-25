from sentence_transformers import SentenceTransformer

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(texts):
    embeddings = model.encode(texts)

    return embeddings


if __name__ == "__main__":
    sample_texts = [
        "Employees receive 18 paid annual leave days.",
        "Employees must contact IT for password resets."
    ]

    vectors = generate_embeddings(sample_texts)

    print("Number of embeddings:", len(vectors))
    print("Embedding dimensions:", vectors.shape[1])
    print("First embedding:")
    print(vectors[0])
