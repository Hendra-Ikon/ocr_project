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

# def ocr_pdf_bytes(pdf_bytes: bytes, lang="eng", do_preprocess=True) -> str:
#     """OCR untuk file PDF (render per halaman ke gambar, lalu OCR)."""
#     text_output = []
#     pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
#     for page_num in range(len(pdf_document)):
#         page = pdf_document.load_page(page_num)
#         pix = page.get_pixmap(dpi=300)
#         img = Image.open(io.BytesIO(pix.tobytes("png")))
#         if do_preprocess:
#             img = preprocess_image(img)
#         text_output.append(pytesseract.image_to_string(img, lang=lang))
#     pdf_document.close()
#     return "\n".join(text_output)

def ocr_pdf_bytes(pdf_bytes: bytes, lang="eng", do_preprocess=True, extract_name=False):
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
    logger.info("test1: %s", name)
    print("Hendra1",name)
    return full_text, name


def extract_name_from_text(text: str) -> str | None:
    """
    Cari nama di teks hasil OCR berdasarkan label 'Nama:'.
    Lebih fleksibel: spasi, newline, huruf kapital.
    """
    # Cari 'Nama:' dan ambil sampai akhir baris atau sampai ada kata kunci lain
    match = re.search(r'Nama:\s*([\w ]+)', text, re.IGNORECASE | re.MULTILINE)
    if match:
        # Bersihkan spasi berlebih
        return match.group(1).strip()
    return None

def ocr_pdf_bytes(pdf_bytes: bytes, lang="eng", do_preprocess=True, extract_name=False):
    """OCR untuk file PDF (render per halaman ke gambar, lalu OCR)."""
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
    return full_text, name
