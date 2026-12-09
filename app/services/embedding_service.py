
from sentence_transformers import SentenceTransformer

# Model configuration
MODEL_NAME = "all-MiniLM-L6-v2"

# Load the model once when this module is imported
embedding_model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts: list[str]):
    """
    Generate normalized embeddings for a list of texts.
    Each text gets one 384-dimensional vector.
    """

    if not texts:
        return []

    embeddings = embedding_model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings
