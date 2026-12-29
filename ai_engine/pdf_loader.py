import pymupdf

def extract_pages(pdf_path):
    """PDF kholo, har page ka text page number ke saath do."""
    pages = []

    doc = pymupdf.open(pdf_path)

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        pages.append({
            "page": page_number,
            "text": text,
        })

    doc.close()
    return pages