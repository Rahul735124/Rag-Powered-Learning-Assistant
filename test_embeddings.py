
from app.services.embedding_service import generate_embeddings

sample_chunks = [
    "Python is a popular programming language.",
    "India has a growing economy and technology industry."
]

embeddings = generate_embeddings(sample_chunks)

print("Total chunks:", len(sample_chunks))
print("Embedding shape:", embeddings.shape)

for index, embedding in enumerate(embeddings, start=1):
    print(f"\nChunk {index}")
    print("Vector dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])
