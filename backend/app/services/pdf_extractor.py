
from pathlib import Path

import pymupdf as fitz


def extract_pdf_pages(pdf_path: str) -> list[dict]:
    """
    Extract text from a PDF page by page.
    Original page numbers are preserved for citations.
    """

    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages = []

    try:
        with fitz.open(file_path) as pdf:

            if pdf.is_encrypted:
                raise ValueError("This PDF is password-protected.")

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                extracted_pages.append({
                    "page_number": page_number,
                    "content": text,
                    "has_text": bool(text)
                })

    except Exception as error:
        raise RuntimeError(
            f"Failed to extract PDF: {error}"
        ) from error

    return extracted_pages


if __name__ == "__main__":
    print("PDF extractor service is ready.")
