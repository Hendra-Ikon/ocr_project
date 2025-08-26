from typing import Iterable, Optional, List
from PIL import Image
import fitz  # PyMuPDF

def pdf_to_images(
    pdf_bytes: bytes,
    dpi: int = 200,
    page_from: Optional[int] = None,
    page_to: Optional[int] = None
) -> List[Image.Image]:
    """
    Render PDF menjadi list PIL.Image. Halaman dihitung dari 1.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    n = doc.page_count

    start = 1 if page_from is None else max(1, page_from)
    end = n if page_to is None else min(n, page_to)
    if start > end:
        return []

    images = []
    zoom = dpi / 72.0  # 72 dpi = 1.0 zoom
    mat = fitz.Matrix(zoom, zoom)

    for p in range(start-1, end):
        page = doc.load_page(p)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)
    doc.close()
    return images
