
import re
from pathlib import Path

# import fitz
import pymupdf
from docx import Document


def analyze_document(file_path: Path, extracted_text: str):
    """
    Extract basic information about an uploaded document.
    """

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    detected_title = None
    detected_author = None
    total_pages = None
    headings = []

    # PDF analysis
    if extension == ".pdf":
        # with fitz.open(file_path) as pdf:
        with pymupdf.open(file_path) as pdf:

            total_pages = len(pdf)

            metadata = pdf.metadata or {}

            detected_title = metadata.get("title") or None
            detected_author = metadata.get("author") or None

    # DOCX analysis
    elif extension == ".docx":
        doc = Document(file_path)

        properties = doc.core_properties

        detected_title = properties.title or None
        detected_author = properties.author or None

        # Extract headings from Word document styles
        for paragraph in doc.paragraphs:
            if paragraph.style and paragraph.style.name:
                if paragraph.style.name.startswith("Heading"):
                    heading_text = paragraph.text.strip()

                    if heading_text:
                        headings.append(heading_text)

    # TXT analysis
    elif extension == ".txt":
        # TXT files do not have a reliable page structure.
        pass

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    # Count words
    words = re.findall(
        r"\b[\w'-]+\b",
        extracted_text
    )

    word_count = len(words)
    character_count = len(extracted_text)

    # Remove duplicate headings while preserving order
    headings = list(dict.fromkeys(headings))

    # Use filename if document metadata has no title
    if not detected_title:
        detected_title = file_path.stem

    return {
        "detected_title": detected_title,
        "detected_author": detected_author,
        "total_pages": total_pages,
        "word_count": word_count,
        "character_count": character_count,
        "headings": headings
    }
