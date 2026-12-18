

from pathlib import Path
from io import BytesIO

import fitz
import pytesseract
from PIL import Image


# Tell Python where Tesseract is installed on Windows.
# On Linux, pytesseract will automatically find it through PATH.
if Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe").exists():
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )


def load_pdf(file_path: str) -> str:
    """
    Extract normal PDF text and use OCR to read text inside images
    and scanned PDF pages.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extracted_text = []

    # Open PDF using PyMuPDF
    document = fitz.open(str(pdf_path))

    try:
        for page_number, page in enumerate(document, start=1):

            print(f"Processing page {page_number}...")

            # 1. Extract normally selectable PDF text
            page_text = page.get_text("text") or ""

            if page_text.strip():
                extracted_text.append(
                    f"\n--- Page {page_number}: PDF Text ---\n"
                    + page_text
                )

            # 2. If the page has very little selectable text,
            # OCR the entire page (useful for scanned documents).
            if len(page_text.strip()) < 30:

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(BytesIO(pix.tobytes("png")))

                ocr_text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                )

                if ocr_text.strip():
                    extracted_text.append(
                        f"\n--- Page {page_number}: OCR Text ---\n"
                        + ocr_text
                    )

            # 3. If the page already has normal text,
            # OCR its embedded images separately.
            else:

                for image_info in page.get_images(full=True):

                    xref = image_info[0]

                    try:
                        image_data = document.extract_image(xref)
                        image_bytes = image_data["image"]

                        image = Image.open(
                            BytesIO(image_bytes)
                        )

                        ocr_text = pytesseract.image_to_string(
                            image,
                            lang="eng"
                        )

                        if ocr_text.strip():
                            extracted_text.append(
                                f"\n--- Page {page_number}: Embedded Image OCR ---\n"
                                + ocr_text
                            )

                    except Exception as error:
                        print(
                            f"Could not OCR an embedded image "
                            f"on page {page_number}: {error}"
                        )

    finally:
        document.close()

    return "\n\n".join(extracted_text)
