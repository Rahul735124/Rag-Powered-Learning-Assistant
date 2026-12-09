
import re
import numpy as np

from app.services.embedding_service import generate_embeddings


def split_into_sentences(text: str):

    # Remove unnecessary extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Split text into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)

    # Remove empty sentences
    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    return sentences

def generate_sentence_embeddings(sentences: list):
    return generate_embeddings(sentences)



def calculate_similarities(embeddings):

    similarities = []

    for i in range(len(embeddings) - 1):

        current_vector = embeddings[i]
        next_vector = embeddings[i + 1]

        similarity = np.dot(
            current_vector,
            next_vector
        )

        similarities.append(float(similarity))

        print(
            f"Sentence {i + 1} -> Sentence {i + 2}: "
            f"{similarity:.4f}"
        )

    return similarities




def create_semantic_chunks(
    sentences: list,
    similarities: list,
    percentile: float = 25,
    min_sentences: int = 2,
    max_sentences: int = 8,
    min_chunk_characters: int = 100,
    overlap_sentences: int = 1
):
    if not sentences:
        return []

    if len(sentences) == 1:
        return [sentences[0]]

    if len(similarities) != len(sentences) - 1:
        raise ValueError("Similarity count does not match sentence count.")

    if overlap_sentences < 0 or overlap_sentences >= max_sentences:
        raise ValueError(
            "overlap_sentences must be >= 0 and less than max_sentences."
        )

    threshold = np.percentile(similarities, percentile)

    chunks = []
    current_chunk = [sentences[0]]

    for i, similarity in enumerate(similarities):

        next_sentence = sentences[i + 1]
        current_text = " ".join(current_chunk)

        has_minimum_size = (
            len(current_chunk) >= min_sentences
            and len(current_text) >= min_chunk_characters
        )

        remaining_sentences = len(sentences) - (i + 1)

        enough_sentences_remaining = (
            remaining_sentences >= min_sentences
        )

        semantic_boundary = similarity < threshold

        maximum_size_reached = (
            len(current_chunk) >= max_sentences
        )

        should_split_semantically = (
            semantic_boundary
            and has_minimum_size
            and enough_sentences_remaining
        )

        if should_split_semantically:
            # Strong topic boundary: do not carry unrelated context.
            chunks.append(" ".join(current_chunk))
            current_chunk = [next_sentence]

        elif maximum_size_reached:
            # Size boundary: retain the last few sentences as overlap.
            chunks.append(" ".join(current_chunk))

            overlap = current_chunk[-overlap_sentences:] if overlap_sentences else []

            current_chunk = overlap + [next_sentence]

        else:
            current_chunk.append(next_sentence)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks



def semantic_chunking(
    text: str,
    percentile: float = 25,
    min_sentences: int = 2,
    max_sentences: int = 8,
    min_chunk_characters: int = 100,
    overlap_sentences: int = 1
):
    sentences = split_into_sentences(text)

    if not sentences:
        return []

    if len(sentences) <= 2:
        return [" ".join(sentences)]

    embeddings = generate_sentence_embeddings(sentences)

    similarities = calculate_similarities(embeddings)

    chunks = create_semantic_chunks(
        sentences=sentences,
        similarities=similarities,
        percentile=percentile,
        min_sentences=min_sentences,
        max_sentences=max_sentences,
        min_chunk_characters=min_chunk_characters,
        overlap_sentences=overlap_sentences
    )

    return chunks


