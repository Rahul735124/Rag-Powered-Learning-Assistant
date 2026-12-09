
from app.services.retrieval_service import retrieve_relevant_chunks


question = "How is Python used in artificial intelligence?"

print("\nUser Question:")
print(question)

results = retrieve_relevant_chunks(
    question=question,
    top_k=3
)

print("\nRetrieved Chunks:")
print("-----------------------------")

if not results:
    print("No relevant chunks found.")

for result in results:

    print("\nChunk ID:", result["id"])

    print("Similarity Score:", result["score"])

    print("Document ID:", result["document_id"])

    print("Chunk Index:", result["chunk_index"])

    print("Chunk Text:", result["text"])

    print("-----------------------------")
