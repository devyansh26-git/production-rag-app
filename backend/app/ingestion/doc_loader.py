
from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path: str) -> str:
    """
    Extract text from a PDF document.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    reader = PdfReader(str(pdf_path))

    extracted_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            extracted_text.append(text)

    return "\n\n".join(extracted_text)
