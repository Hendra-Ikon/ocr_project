# app/models/training_data.py
from pydantic import BaseModel
from typing import Optional

class TrainingLabel(BaseModel):
    nama: Optional[str] = None
    no_rekening: Optional[str] = None
    bank: Optional[str] = None
    saldo_awal: Optional[str] = None
    total_pemasukan: Optional[str] = None
    total_pengeluaran: Optional[str] = None
    saldo_akhir: Optional[str] = None
    cabang: Optional[str] = None
    mata_uang: Optional[str] = None

class TrainingSample(BaseModel):
    text: str                # hasil OCR mentah
    label: TrainingLabel     # informasi penting yang diekstrak
