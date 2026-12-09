
from pathlib import Path

from app.services.processing_service import process_document

# Create a temporary sample document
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
    # Process the document through the complete service
    processed_chunks = process_document(sample_file)

    print("\nDOCUMENT PROCESSING SUCCESSFUL")
    print("Total chunks:", len(processed_chunks))

    for chunk in processed_chunks:
        print(f"\nCHUNK {chunk['chunk_index'] + 1}")
        print("-" * 50)

        print("Text:", chunk["text"])
        print("Vector dimensions:", len(chunk["embedding"]))

finally:
    # Delete the temporary test document
    if sample_file.exists():
        sample_file.unlink()
