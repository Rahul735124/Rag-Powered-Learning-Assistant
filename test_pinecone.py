from app.services.vector_service import index

print("Connecting to Pinecone...")

stats = index.describe_index_stats()

print("Pinecone connection successful!")
print("Index statistics:", stats)