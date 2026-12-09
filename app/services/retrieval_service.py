
from pinecone import DenseVectorQuery, Pinecone

from app.core.config import settings
from app.services.embedding_service import generate_embeddings


# Step 1: Connect to Pinecone
pc = Pinecone(
    api_key=settings.PINECONE_API_KEY
)

index = pc.Index(settings.PINECONE_INDEX_NAME)


# Step 2: Search for relevant document chunks
def retrieve_relevant_chunks(
    question: str,
    top_k: int = 3,
    namespace: str = "rag-pro"
):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Generate embedding for the user's question
    query_embeddings = generate_embeddings([question])

    query_embedding = query_embeddings[0]

    # Search Pinecone using the question embedding
    response = index.documents.search(
        namespace=namespace,
        top_k=top_k,
        score_by=[
            DenseVectorQuery(
                field="embedding",
                values=query_embedding.tolist()
            )
        ],
        include_fields=[
            "document_id",
            "chunk_index",
            "chunk_text"
        ]
    )

    # Prepare search results
    results = []

    for match in response.matches:

        results.append({
            "id": match.id,
            "score": match.score,
            "document_id": match.document_id,
            "chunk_index": match.chunk_index,
            "text": match.chunk_text
        })

    return results
