# Python slim + Tesseract bawaan OS
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# Install Tesseract dan dependensi
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-ind \
    libjpeg62-turbo \
    libpng16-16 \
    libtiff6 \
    libwebp7 \
    && rm -rf /var/lib/apt/lists/*

ENV TESSDATA_PREFIX=/usr/share/tesseract-ocr/4.00/tessdata

# Buat workdir dan install Python dependencies
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin semua source code
COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
