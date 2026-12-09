
from app.services.chunking_service import semantic_chunking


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

chunks = semantic_chunking(
    sample_text,
    max_sentences=3,
    overlap_sentences=1
)

print("\nTOTAL CHUNKS:", len(chunks))

for index, chunk in enumerate(chunks, start=1):

    print(f"\nCHUNK {index}")
    print("-" * 50)
    print(chunk)
