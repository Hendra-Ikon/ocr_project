from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.ocr import router as ocr_router

app = FastAPI(
    title="FastAPI OCR Service",
    description="OCR untuk PDF & Image menggunakan Tesseract. Swagger di /docs",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}

app.include_router(ocr_router, prefix="/ocr", tags=["ocr"])
