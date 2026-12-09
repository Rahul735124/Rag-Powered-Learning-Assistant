
import uuid
import pymupdf

from pathlib import Path
from docx import Document


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Directory where uploaded documents will be stored
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# Supported document formats
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def validate_file(filename: str):
    """Validate uploaded document extension."""

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Only PDF, DOCX and TXT are allowed."
        )

    return extension


def save_document(file_bytes: bytes, extension: str):
    """Save uploaded document with a unique filename."""

    document_id = str(uuid.uuid4())

    stored_filename = f"{document_id}{extension}"

    file_path = UPLOAD_DIR / stored_filename

    with open(file_path, "wb") as file:
        file.write(file_bytes)

    return document_id, file_path


def extract_pdf_text(file_path: Path):
    """Extract text from all PDF pages."""

    extracted_text = []

    with pymupdf.open(str(file_path)) as pdf_document:

        print("Total pages:", len(pdf_document))

        for page_number, page in enumerate(pdf_document, start=1):

            page_text = page.get_text("text")

            print(
                f"Page {page_number}: "
                f"{len(page_text)} characters extracted"
            )

            extracted_text.append(page_text)

    return "\n".join(extracted_text)


def extract_docx_text(file_path: Path):
    """Extract text from DOCX paragraphs and tables."""

    document = Document(str(file_path))

    extracted_text = []

    # Extract paragraphs
    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            extracted_text.append(paragraph.text)

    # Extract table content
    for table in document.tables:

        for row in table.rows:

            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                extracted_text.append(" | ".join(row_text))

    return "\n".join(extracted_text)


def extract_txt_text(file_path: Path):
    """Extract text from TXT files."""

    with open(file_path, "r", encoding="utf-8-sig") as file:
        return file.read()


def extract_text(file_path: Path):

    extension = file_path.suffix.lower()

    print("\n--- DOCUMENT EXTRACTION DEBUG ---")
    print("File path:", file_path)
    print("Detected extension:", extension)

    if extension == ".pdf":

        print("Using PDF extraction")
        extracted_text = extract_pdf_text(file_path)

    elif extension == ".docx":

        print("Using DOCX extraction")
        extracted_text = extract_docx_text(file_path)

    elif extension == ".txt":

        print("Using TXT extraction")
        extracted_text = extract_txt_text(file_path)

    else:
        raise ValueError("Unsupported document format.")

    print("Extraction completed.")
    print("---------------------------------\n")

    if not extracted_text.strip():
        raise ValueError("No readable text found.")

    return extracted_text.strip()