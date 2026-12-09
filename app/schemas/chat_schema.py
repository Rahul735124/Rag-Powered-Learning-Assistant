from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Question asked by the user"
    )


class SourceResponse(BaseModel):
    source: str
    document_id: str
    chunk_id: str
    chunk_index: int
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]