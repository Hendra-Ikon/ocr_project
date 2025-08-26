from fastapi import APIRouter, UploadFile, File, Query
from typing import List
from ..models.training_data import TrainingSample
from ..services.ocr_service import ocr_image_bytes, ocr_pdf_bytes, extract_name_from_text, extract_branch_from_text
from ..services.training_service import train_model
from ..services.model_service import predict_label
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/train")
async def train(samples: List[TrainingSample]):
    texts = [s.text for s in samples]
    labels = [s.label.dict() for s in samples]  # konversi ke dict jika pakai pydantic
    return train_model(texts, labels)


@router.post("/ocr")
async def ocr_file(file: UploadFile = File(...), return_name: bool = Query(False), return_branch: bool = Query(False)):
    content = await file.read()

    # --- OCR ---
    if file.filename.lower().endswith((".jpg", ".jpeg", ".png")):
        text = ocr_image_bytes(content)
        name_from_ocr = extract_name_from_text(text) if return_name else None
        branch_from_ocr = extract_branch_from_text(text) if return_branch else None
    elif file.filename.lower().endswith(".pdf"):
        text, name_from_ocr, branch_from_ocr = ocr_pdf_bytes(
            content,
            extract_name=return_name,
            extract_branch=return_branch
        )
    else:
        return {"error": "Unsupported file type"}

    # --- Prediksi field lain dari model ---
    model_result = predict_label(text, name_override=name_from_ocr, branch_override=branch_from_ocr)

    # --- Gabungkan hasil ---
    classification = {}
    for field, value in model_result.items():
        if field == "nama" and name_from_ocr:
            classification[field] = {"label": name_from_ocr, "probability": 1.0}
        elif field == "cabang" and branch_from_ocr:
            classification[field] = {"label": branch_from_ocr, "probability": 1.0}
        else:
            classification[field] = value

    # --- Logging ---
    logger.info("OCR text extracted: %s", text[:200])
    if return_name and name_from_ocr:
        logger.info("Extracted name from OCR: %s", name_from_ocr)
    if return_branch and branch_from_ocr:
        logger.info("Extracted branch from OCR: %s", branch_from_ocr)

    response = {"ocr_text": text, "classification": classification}
    if return_name and name_from_ocr:
        response["name"] = name_from_ocr
    if return_branch and branch_from_ocr:
        response["branch"] = branch_from_ocr

    return response
