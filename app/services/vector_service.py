
from pinecone import Pinecone

from app.core.config import settings


# Step 1: Connect to Pinecone
pc = Pinecone(
    api_key=settings.PINECONE_API_KEY
)

# Step 2: Connect to our index
index = pc.Index(settings.PINECONE_INDEX_NAME)


# Step 3: Store processed document chunks
def store_vectors(processed_chunks, document_id):

    documents = []

    for chunk in processed_chunks:

        documents.append({

            "_id": f"{document_id}_chunk_{chunk['chunk_index']}",

            "embedding": chunk["embedding"].tolist(),

            "document_id": document_id,

            "chunk_index": chunk["chunk_index"],

            "chunk_text": chunk["text"]

        })

    # Step 4: Upload documents to Pinecone
    response = index.documents.upsert(
        namespace="rag-pro",
        documents=documents
    )

    print("Documents stored successfully!")

    return response



def delete_document_vectors(
    document_id: str,
    total_chunks: int,
    namespace: str = "rag-pro"
):
    """Delete all Pinecone vectors belonging to a document."""

    if total_chunks <= 0:
        return None

    vector_ids = [
        f"{document_id}_chunk_{index}"
        for index in range(total_chunks)
    ]

    response = index.documents.delete(
        namespace=namespace,
        ids=vector_ids
    )

    print(
        f"Delete request sent for {len(vector_ids)} vectors."
    )

    return response

