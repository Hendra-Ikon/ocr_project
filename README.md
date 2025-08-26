# FastAPI OCR (PDF & Image) dengan Tesseract

## Fitur
- Endpoint `/ocr/image` untuk gambar (PNG/JPG/JPEG/BMP/TIFF)
- Endpoint `/ocr/pdf` untuk PDF (proses per halaman, bisa pilih rentang)
- Preprocessing sederhana (grayscale + threshold)
- Pilih bahasa (default `eng`, tersedia `ind`)
- Swagger UI: `/docs` dan ReDoc: `/redoc`

## Cara Jalankan (Docker)
```bash
# build image
docker build -t fastapi-ocr:latest .

# run container
docker run --rm -p 8000:8000 --name fastapi-ocr \
  -e OCR_DEFAULT_LANG=eng \
  -e TESSDATA_PREFIX=/usr/share/tesseract-ocr/4.00/tessdata \
  fastapi-ocr:latest
