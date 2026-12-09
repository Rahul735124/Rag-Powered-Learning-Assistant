
from pathlib import Path
import uuid

from app.services.processing_service import process_document
from app.services.vector_service import store_vectors, index


# Sample TXT document
sample_file = Path("sample_rag_document.txt")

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

sample_file.write_text(sample_text, encoding="utf-8")

try:

    # Step 1: Generate chunks and embeddings
    document_id = str(uuid.uuid4())

    processed_chunks = process_document(sample_file)

    print("\nTotal chunks:", len(processed_chunks))

    # Step 2: Store chunks in Pinecone
    response = store_vectors(
        processed_chunks=processed_chunks,
        document_id=document_id
    )

    print("\nUpsert response:", response)

    # Step 3: Verify vector count
    stats = index.describe_index_stats()

    print("\nUpdated Pinecone statistics:")
    print(stats)

finally:

    if sample_file.exists():
        sample_file.unlink()
