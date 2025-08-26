import pytesseract
from PIL import Image
import io
import fitz  # PyMuPDF untuk PDF
import cv2
import numpy as np
import re
import logging

logger = logging.getLogger(__name__)

def preprocess_image(image: Image.Image) -> Image.Image:
    """Opsional: ubah ke grayscale dan threshold untuk meningkatkan OCR."""
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    img_cv = cv2.threshold(img_cv, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    return Image.fromarray(img_cv)

def ocr_image_bytes(image_bytes: bytes, lang="eng", do_preprocess=True) -> str:
    """OCR untuk file gambar (jpg/png)."""
    image = Image.open(io.BytesIO(image_bytes))
    if do_preprocess:
        image = preprocess_image(image)
    text = pytesseract.image_to_string(image, lang=lang)
    return text

def extract_name_from_text(text: str) -> str | None:
    """
    Ekstrak nama dari teks OCR.
    - Prioritas pola "Nama: ..." atau "Nama\n..."
    - Fallback: cari pola ALL CAPS diikuti nomor rekening
    """
    # Pola regex untuk 'Nama: ...' atau 'Nama\n ...'
    patterns = [
        r'Nama\s*:\s*([^\n\r]+)',
        r'Nama\s*\n\s*([^\n\r]+)'
    ]
    for pat in patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    # Fallback: pola ALL CAPS sebelum nomor rekening
    match = re.search(r'\n([A-Z][A-Z\s]+?)\s*-\s*\d{6,}', text)
    if match:
        return match.group(1).title()  # ubah jadi format Title Case

    # fallback: ambil baris pertama yang kemungkinan nama
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if lines:
        return lines[0]
    return None

def extract_branch_from_text(text: str) -> str | None:
    """
    Ekstrak nama cabang dari teks OCR berdasarkan 'Kantor Cabang: ...'.
    """
    match = re.search(r'Kantor Cabang\s*:\s*([A-Za-z\s]+)', text, re.IGNORECASE)
    if match:
        return match.group(1).strip().title()  # Bekasi
    return None

def ocr_pdf_bytes(pdf_bytes: bytes, lang="eng", do_preprocess=True, extract_name=False, extract_branch=False):
    """OCR PDF, render per halaman ke gambar, bisa ekstrak nama dan cabang."""
    text_output = []
    pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
    for page_num in range(len(pdf_document)):
        page = pdf_document.load_page(page_num)
        pix = page.get_pixmap(dpi=300)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        if do_preprocess:
            img = preprocess_image(img)
        text_output.append(pytesseract.image_to_string(img, lang=lang))
    pdf_document.close()

    full_text = "\n".join(text_output)
    name = extract_name_from_text(full_text) if extract_name else None
    branch = extract_branch_from_text(full_text) if extract_branch else None

    logger.info("Extracted name: %s", name)
    logger.info("Extracted branch: %s", branch)
    print("Hendra1", name, branch)

    return full_text, name, branch
