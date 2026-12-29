import io
import os
import pytesseract
from PIL import Image

# Optional: Uncomment and adjust if Tesseract is not in your Windows PATH
# TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# if os.path.exists(TESSERACT_CMD):
#     pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def extract_text_with_ocr(page, dpi: int = 200) -> str:
    """
    Renders a single PyMuPDF page to an image and extracts text via Tesseract OCR.

    Args:
        page: A PyMuPDF (fitz.Page) object.
        dpi (int): Resolution for rendering the page image (higher = better accuracy, slower).

    Returns:
        str: Extracted text from the page image, or empty string on failure.
    """
    try:
        # Render page to a pixel map (image) at the specified DPI
        pix = page.get_pixmap(dpi=dpi)
        img_bytes = pix.tobytes("png")
        image = Image.open(io.BytesIO(img_bytes))

        # Run Tesseract OCR on the image
        text = pytesseract.image_to_string(image)
        return text.strip()
    except pytesseract.TesseractNotFoundError:
        print(
            "[ERROR] Tesseract OCR executable not found. "
            "Install Tesseract on your system or set pytesseract.pytesseract.tesseract_cmd."
        )
        return ""
    except Exception as e:
        print(f"[ERROR] OCR failed on page {page.number + 1}: {e}")
        return ""