
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.document_routes import router as document_router
from app.api.chat_routes import router as chat_router

app = FastAPI(
    title="RAG Backend",
    description="Document-based AI Question Answering System",
    version="1.0.0"
)

# Allow the React dev server (and local builds) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():

    return {
        "message": "RAG Backend is running successfully!"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# Register document APIs
app.include_router(
    document_router,
    prefix="/api/documents",
    tags=["Documents"]
)

# Register Chat APIS
app.include_router(
    chat_router,
    prefix="/api/chat",
    tags=["Chat"]
)