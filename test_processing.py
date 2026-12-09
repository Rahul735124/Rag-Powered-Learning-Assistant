
from app.services.chunking_service import semantic_chunking
from app.services.embedding_service import generate_embeddings

sample_text = """
Python is a popular programming language.
Python supports object-oriented programming.
Python is widely used in artificial intelligence.
Machine learning is a subset of artificial intelligence.
Deep learning uses neural networks to learn patterns.

India is a developing country.
India has a growing economy.
The technology industry is expanding rapidly.
Many companies are investing in artificial intelligence.
"""

# Step 1: Generate semantic chunks
chunks = semantic_chunking(sample_text)

# Step 2: Generate embeddings for those chunks
embeddings = generate_embeddings(chunks)

# Step 3: Display the results
print("\nTOTAL CHUNKS:", len(chunks))
print("EMBEDDING SHAPE:", embeddings.shape)

for index, chunk in enumerate(chunks):

    print(f"\nCHUNK {index + 1}")
    print("-" * 50)

    print("Text:", chunk)
    print("Vector dimensions:", len(embeddings[index]))
