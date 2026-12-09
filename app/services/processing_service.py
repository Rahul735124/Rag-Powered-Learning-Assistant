
# from app.services.document_service import extract_pdf_text
# from app.services.chunking_service import semantic_chunking
# from app.services.embedding_service import generate_embeddings


# def process_document(file_path):
#     """
#     Extract text, create semantic chunks,
#     and generate embeddings for each chunk.
#     """
#     print("Processing file:", file_path)
#     print("File extension:", file_path.suffix)
#     # Step 1: Extract document text
#     extracted_text = extract_pdf_text(file_path)

#     # Step 2: Create semantic chunks
#     chunks = semantic_chunking(extracted_text)

#     if not chunks:
#         raise ValueError("No chunks generated from document.")

#     # Step 3: Generate embeddings for final chunks
#     embeddings = generate_embeddings(chunks)

#     # Step 4: Prepare chunk data
#     processed_chunks = []

#     for index, chunk in enumerate(chunks):

#         processed_chunks.append({
#             "chunk_index": index,
#             "text": chunk,
#             "embedding": embeddings[index]
#         })

#     return processed_chunks


from app.services.document_service import extract_text
from app.services.chunking_service import semantic_chunking
from app.services.embedding_service import generate_embeddings


def process_document(file_path):
    """
    Extract text, create semantic chunks,
    and generate embeddings for each chunk.
    """

    print("Processing file:", file_path)
    print("File extension:", file_path.suffix)

    # Step 1: Extract text based on file extension
    extracted_text = extract_text(file_path)

    # Step 2: Create semantic chunks
    chunks = semantic_chunking(extracted_text)

    if not chunks:
        raise ValueError("No chunks generated from document.")

    # Step 3: Generate embeddings for final chunks
    embeddings = generate_embeddings(chunks)

    # Step 4: Prepare chunk data
    processed_chunks = []

    for index, chunk in enumerate(chunks):

        processed_chunks.append({
            "chunk_index": index,
            "text": chunk,
            "embedding": embeddings[index]
        })

    return processed_chunks
