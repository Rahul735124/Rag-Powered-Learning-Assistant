
from pathlib import Path

from app.services.document_service import extract_text
from app.services.document_analysis_service import analyze_document


# Change this to the path of your actual test document.
file_path = Path("uploads/your-test-file.pdf")

# Extract document text
extracted_text = extract_text(file_path)

# Analyze document
document_info = analyze_document(
    file_path=file_path,
    extracted_text=extracted_text
)

print("\nDOCUMENT INFORMATION")
print("--------------------")

for key, value in document_info.items():
    print(f"{key}: {value}")
