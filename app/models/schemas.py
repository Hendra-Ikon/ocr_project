from pydantic import BaseModel, Field
from typing import List, Optional
from typing import Union

class OCRImageResponse(BaseModel):
    language: str
    text: str

class OCRPdfPageResult(BaseModel):
    page: int = Field(description="Halaman dimulai dari 1")
    text: str

class OCRPdfResponse(BaseModel):
    language: str
    pages: List[OCRPdfPageResult]
    combined_text: Optional[str] = None


class OCRResponse(BaseModel):
    text: str

class BNIMutasiTransaksi(BaseModel):
    tanggal: str
    nominal: str
    saldo: str
    deskripsi: str

class BNIMutasiResponse(BaseModel):
    nama: Optional[str]
    rekening: Optional[str]
    saldo_awal: Optional[str]
    total_pemasukan: Optional[str]
    total_pengeluaran: Optional[str]
    saldo_akhir: Optional[str]
    transaksi: List[BNIMutasiTransaksi]

# Gabungan: bisa OCR biasa atau hasil parsing BNI
class OCRUnifiedResponse(BaseModel):
    result: Union[OCRResponse, BNIMutasiResponse]
    type: str  # "bni" atau "generic"
