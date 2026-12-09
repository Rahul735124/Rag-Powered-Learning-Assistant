from fastapi import APIRouter, HTTPException

from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.llm_service import generate_answer


router = APIRouter()

DEFAULT_TOP_K = 3


@router.post("/ask", response_model=ChatResponse)
def ask_question(request: ChatRequest):

    try:
        retrieved_chunks = retrieve_relevant_chunks(
            question=request.question,
            top_k=DEFAULT_TOP_K
        )

        result = generate_answer(
            question=request.question,
            retrieved_chunks=retrieved_chunks
        )

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"]
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("Chat API error:", type(error).__name__, str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please try again later."
        )