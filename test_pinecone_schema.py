
from pinecone import Pinecone
from app.core.config import settings

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

description = pc.indexes.describe(
    settings.PINECONE_INDEX_NAME
)

print("Index name:", settings.PINECONE_INDEX_NAME)
print("\nFull index description:")
print(description)

print("\nIndex schema:")
print(description.schema)

print("\nIndex status:")
print(description.status)
