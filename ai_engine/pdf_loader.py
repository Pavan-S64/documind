import os
import fitz  # PyMuPDF
from typing import List, Dict
from ai_engine.ocr import extract_text_with_ocr

# If a page has fewer characters than this, treat it as possibly scanned and try OCR
MIN_TEXT_THRESHOLD = 20


def extract_pdf_pages(file_path: str, use_ocr_fallback: bool = True) -> List[Dict]:
    """
    Extracts text page-by-page from a PDF using PyMuPDF, with optional OCR fallback
    for scanned or image-based pages.

    Args:
        file_path (str): Path to the PDF file on disk.
        use_ocr_fallback (bool): Whether to run Tesseract OCR if digital text is missing.

    Returns:
        List[Dict]: A list of page records, each containing:
            - "page_number" (int): 1-based page number.
            - "source" (str): Base filename of the PDF.
            - "text" (str): Cleaned extracted text.
            - "extraction_method" (str): "pymupdf" or "ocr".
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    if not file_path.lower().endswith(".pdf"):
        raise ValueError(f"Invalid file type. Expected a .pdf file: {file_path}")

    file_name = os.path.basename(file_path)
    extracted_pages: List[Dict] = []

    try:
        doc = fitz.open(file_path)
    except Exception as e:
        raise RuntimeError(f"Failed to open PDF '{file_name}': {e}")

    try:
        for page_index in range(len(doc)):
            page_number = page_index + 1
            try:
                page = doc[page_index]
                text = page.get_text("text").strip()
                method = "pymupdf"

                # Fallback to OCR if page has very little or no digital text
                if len(text) < MIN_TEXT_THRESHOLD and use_ocr_fallback:
                    print(
                        f"[INFO] Page {page_number} of '{file_name}' has minimal text "
                        f"({len(text)} chars). Trying OCR fallback..."
                    )
                    ocr_text = extract_text_with_ocr(page)
                    if len(ocr_text) > len(text):
                        text = ocr_text
                        method = "ocr"

                # Skip genuinely empty/blank pages
                if not text:
                    print(f"[WARNING] Page {page_number} of '{file_name}' is empty. Skipping.")
                    continue

                extracted_pages.append(
                    {
                        "page_number": page_number,
                        "source": file_name,
                        "text": text,
                        "extraction_method": method,
                    }
                )

            except Exception as page_err:
                print(
                    f"[ERROR] Failed to process page {page_number} of '{file_name}': {page_err}"
                )
                continue
    finally:
        doc.close()

    return extracted_pages


if __name__ == "__main__":
    # Quick standalone test
    sample_pdf = "sample.pdf"  # Replace with path to any PDF in your project folder
    if os.path.exists(sample_pdf):
        pages = extract_pdf_pages(sample_pdf)
        print(f"\n[SUCCESS] Extracted {len(pages)} non-empty page(s) from '{sample_pdf}':")
        for p in pages:
            preview = p["text"][:150].replace("\n", " ")
            print(
                f"  - Page {p['page_number']} ({p['extraction_method']}): {preview}..."
            )
    else:
        print(
            f"[INFO] Place a test PDF named '{sample_pdf}' in your DocuMind folder "
            "and run: python -m ai_engine.pdf_loader"
        )