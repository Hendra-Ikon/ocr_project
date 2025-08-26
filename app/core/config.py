import os
from pydantic import BaseModel

class Settings(BaseModel):
    # Bahasa default OCR: eng (English) + ind (Indonesian) bisa dipakai "ind" juga
    default_lang: str = os.getenv("OCR_DEFAULT_LANG", "eng")
    # TESSDATA_PREFIX diarahkan oleh Docker (lihat Dockerfile)
    tessdata_prefix: str | None = os.getenv("TESSDATA_PREFIX")

settings = Settings()
