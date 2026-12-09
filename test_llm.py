
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.llm_service import generate_answer


# Step 1: User question
question = "How is Python used in artificial intelligence?"

print("\nUser Question:")
print(question)


# Step 2: Retrieve relevant chunks from Pinecone
retrieved_chunks = retrieve_relevant_chunks(
    question=question,
    top_k=3
)

print("\nRetrieved Chunks:")
print("Total:", len(retrieved_chunks))


# Step 3: Generate answer using OpenAI
result = generate_answer(
    question=question,
    retrieved_chunks=retrieved_chunks
)


# Step 4: Display final answer
print("\n========== AI GENERATED ANSWER ==========")

print(result["answer"])


# Step 5: Display source information
print("\n========== SOURCES ==========")

for source in result["sources"]:

    print("\nSource:", source["source"])
    print("Document ID:", source["document_id"])
    print("Chunk ID:", source["chunk_id"])
    print("Similarity Score:", source["score"])
