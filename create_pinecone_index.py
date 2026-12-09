
from pinecone import Pinecone

from app.core.config import settings

pc = Pinecone(
    api_key=settings.PINECONE_API_KEY
)

index_name = "raglearning-custom"

schema = {
    "fields": {
        "embedding": {
            "type": "dense_vector",
            "dimension": 384,
            "metric": "cosine"
        }
    }
}

if index_name in [index.name for index in pc.indexes.list()]:
    print("Index already exists:", index_name)

else:
    pc.indexes.create(
        name=index_name,
        schema=schema
    )

    print("Index created successfully!")

description = pc.indexes.describe(index_name)

print("\nIndex name:", description.name)
print("Index status:", description.status)
print("Index schema:", description.schema)
