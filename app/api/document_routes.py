
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

# from app.services.document_service import validate_file, save_document
# from app.services.processing_service import process_document
# from app.services.vector_service import store_vectors
# from app.services.metadata_service import save_document_metadata
# from app.services.metadata_service import get_all_documents
# from app.services.metadata_service import get_document_by_id
from app.services.document_service import extract_text
from app.services.document_analysis_service import analyze_document
from app.services.document_service import validate_file, save_document
from app.services.processing_service import process_document

from app.services.vector_service import (
    store_vectors,
    delete_document_vectors
)

from app.services.metadata_service import (
    save_document_metadata,
    get_all_documents,
    get_document_by_id,
    delete_document_metadata
)



router = APIRouter()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    author: str | None = Form(default=None),
    subject: str | None = Form(default=None),
    description: str | None = Form(default=None)
):
    file_path = None

    try:
        # Step 1: Validate file extension
        extension = validate_file(file.filename)

        # Step 2: Read uploaded file
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="File size cannot exceed 10 MB."
            )

        # Step 3: Save file locally
        document_id, file_path = save_document(
            file_bytes,
            extension
        )

        # Step 4: Extract text, create chunks and embeddings
        # processed_chunks = process_document(
        #     Path(file_path)
        # )
        # Step 1: Extract document text
        extracted_text = extract_text(Path(file_path))

        # Step 2: Analyze document information
        document_info = analyze_document(
            file_path=Path(file_path),
            extracted_text=extracted_text
        )

        # Step 3: Generate chunks and embeddings
        processed_chunks = process_document(Path(file_path))

        if not processed_chunks:
            raise ValueError("No content could be extracted from the document.")

        # Step 5: Store vectors in Pinecone
        store_vectors(
            processed_chunks=processed_chunks,
            document_id=document_id
        )

        # Step 6: Save document information in SQLite
        # save_document_metadata(
        #     document_id=document_id,
        #     filename=file.filename,
        #     file_type=extension.lstrip("."),
        #     file_path=str(file_path),
        #     total_chunks=len(processed_chunks),
        #     title=title,
        #     author=author,
        #     subject=subject,
        #     description=description,
        #     student_id=None,
        #     total_pages=None
        # )
        save_document_metadata(
    document_id=document_id,
    filename=file.filename,
    file_type=extension.lstrip("."),
    file_path=str(file_path),
    total_chunks=len(processed_chunks),

    # User-provided information takes priority.
    title=title or document_info["detected_title"],
    author=author or document_info["detected_author"],

    subject=subject,
    description=description,
    student_id=None,

    # Automatically extracted information.
    total_pages=document_info["total_pages"],
    word_count=document_info["word_count"],
    character_count=document_info["character_count"],
    headings=document_info["headings"]
)

        # Step 7: Return upload result
        return {
            "document_information": {
            "title": title or document_info["detected_title"],
            "author": author or document_info["detected_author"],
            "total_pages": document_info["total_pages"],
            "word_count": document_info["word_count"],
            "character_count": document_info["character_count"],
            "headings": document_info["headings"]
        },
            "success": True,
            "message": "Document uploaded and processed successfully.",
            "document_id": document_id,
            "title": title or Path(file.filename).stem,
            "filename": file.filename,
            "file_type": extension.lstrip("."),
            "total_chunks": len(processed_chunks),
            "vector_dimension": len(
                processed_chunks[0]["embedding"]
            )
        }

    except HTTPException:
        raise

    except ValueError as error:
        if file_path and Path(file_path).exists():
            Path(file_path).unlink()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(
            "Document upload error:",
            type(error).__name__,
            str(error)
        )

        if file_path and Path(file_path).exists():
            Path(file_path).unlink()

        raise HTTPException(
            status_code=500,
            detail="Unable to upload and process the document."
        )

    finally:
        await file.close()

@router.get("/")
def list_documents():
    try:
        documents = get_all_documents()

        return {
            "success": True,
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as error:
        print(
            "Get documents error:",
            type(error).__name__,
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents."
        )


@router.get("/{document_id}")
def get_document_details(document_id: str):
    try:
        document = get_document_by_id(document_id)

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        # Do not expose the server's local file path.
        document.pop("file_path", None)

        return {
            "success": True,
            "document": document
        }

    except HTTPException:
        raise

    except Exception as error:
        print(
            "Get document details error:",
            type(error).__name__,
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve document details."
        )



@router.delete("/{document_id}")
def delete_document(document_id: str):
    try:
        # Step 1: Find document in SQLite
        document = get_document_by_id(document_id)

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        # Step 2: Validate the file path
        uploads_dir = (
            Path(__file__).resolve().parents[2] / "uploads"
        ).resolve()

        file_path = Path(document["file_path"]).resolve()

        if uploads_dir not in file_path.parents:
            raise HTTPException(
                status_code=400,
                detail="Invalid document file path."
            )

        # Step 3: Delete vectors from Pinecone
        delete_document_vectors(
            document_id=document_id,
            total_chunks=document["total_chunks"]
        )

        # Step 4: Delete original uploaded file
        if file_path.exists():
            file_path.unlink()

        # Step 5: Delete metadata from SQLite
        delete_document_metadata(document_id)

        return {
            "success": True,
            "message": "Document deleted successfully.",
            "document_id": document_id
        }

    except HTTPException:
        raise

    except Exception as error:
        print(
            "Delete document error:",
            type(error).__name__,
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to delete the document."
        )




# from fastapi import APIRouter, UploadFile, File, HTTPException
# from pathlib import Path

# from app.services.document_service import (
#     validate_file,
#     save_document
# )

# from app.services.processing_service import process_document
# from app.services.vector_service import store_vectors


# router = APIRouter()

# MAX_FILE_SIZE = 10 * 1024 * 1024


# @router.post("/upload")
# async def upload_document(file: UploadFile = File(...)):

#     file_path = None

#     try:

#         # Step 1: Validate filename
#         if not file.filename:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Filename is required."
#             )

#         # Step 2: Validate file extension
#         try:
#             extension = validate_file(file.filename)
#         except ValueError as error:
#             raise HTTPException(
#                 status_code=400,
#                 detail=str(error)
#             )

#         # Step 3: Read file
#         file_bytes = await file.read(MAX_FILE_SIZE + 1)

#         if not file_bytes:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Uploaded file is empty."
#             )

#         if len(file_bytes) > MAX_FILE_SIZE:
#             raise HTTPException(
#                 status_code=413,
#                 detail="File size cannot exceed 10 MB."
#             )

#         # Step 4: Save document
#         document_id, file_path = save_document(
#             file_bytes,
#             extension
#         )

#         # Step 5: Extract text, perform semantic chunking,
#         # and generate embeddings
#         processed_chunks = process_document(file_path)

#         # Step 6: Store embeddings and text in Pinecone
#         store_vectors(
#             processed_chunks=processed_chunks,
#             document_id=document_id
#         )

#         # Step 7: Return response
#         return {
#             "success": True,
#             "message": "Document uploaded and stored successfully.",
#             "document": {
#                 "document_id": document_id,
#                 "filename": Path(file.filename).name,
#                 "file_type": extension,
#                 "total_chunks": len(processed_chunks),
#                 "vector_dimension": len(
#                     processed_chunks[0]["embedding"]
#                 )
#             }
#         }

#     except HTTPException:
#         raise

#     except Exception as error:

#         if file_path and file_path.exists():
#             file_path.unlink()

#         raise HTTPException(
#             status_code=500,
#             detail=f"Document processing failed: {str(error)}"
#         )

#     finally:
#         await file.close()



# # from fastapi import APIRouter, UploadFile, File, HTTPException
# # from pathlib import Path

# # from app.services.document_service import (
# #     validate_file,
# #     save_document,
# #     extract_pdf_text
# # )

# # router = APIRouter()

# # # Maximum upload size: 10 MB
# # MAX_FILE_SIZE = 10 * 1024 * 1024


# # @router.post("/upload")
# # async def upload_document(file: UploadFile = File(...)):

# #     file_path = None

# #     try:

# #         # Step 1: Check filename
# #         if not file.filename:
# #             raise HTTPException(
# #                 status_code=400,
# #                 detail="Filename is required."
# #             )

# #         # Step 2: Validate extension
# #         try:
# #             extension = validate_file(file.filename)

# #         except ValueError as error:
# #             raise HTTPException(
# #                 status_code=400,
# #                 detail=str(error)
# #             )

# #         # Step 3: Read uploaded file
# #         file_bytes = await file.read(MAX_FILE_SIZE + 1)

# #         # Step 4: Validate empty file
# #         if not file_bytes:
# #             raise HTTPException(
# #                 status_code=400,
# #                 detail="Uploaded file is empty."
# #             )

# #         # Step 5: Validate file size
# #         if len(file_bytes) > MAX_FILE_SIZE:
# #             raise HTTPException(
# #                 status_code=413,
# #                 detail="File size cannot exceed 10 MB."
# #             )

# #         # Step 6: Save document
# #         document_id, file_path = save_document(
# #             file_bytes,
# #             extension
# #         )

# #         # Step 7: Extract text
# #         extracted_text = extract_pdf_text(file_path)

# #         # Step 8: Return response
# #         return {
# #             "success": True,
# #             "message": "Document uploaded and processed successfully",

# #             "document": {
# #                 "document_id": document_id,
# #                 "filename": Path(file.filename).name,
# #                 "file_type": extension,
# #                 "characters": len(extracted_text),
# #                 "text_preview": extracted_text[:60000]
# #             }
# #         }

# #     except HTTPException:
# #         raise

# #     except Exception as error:

# #         # Remove file if processing fails
# #         if file_path and file_path.exists():
# #             file_path.unlink()

# #         raise HTTPException(
# #             status_code=500,
# #             detail=f"Document processing failed: {str(error)}"
# #         )
# #     except ValueError as error:

# #         if file_path and file_path.exists():
# #             file_path.unlink()

# #         raise HTTPException(
# #             status_code=422,
# #             detail=str(error)
# #         )    
# #     finally:
# #         await file.close()
