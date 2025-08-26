# app/services/model_service.py
from .training_service import load_model_and_tokenizer, MAX_LEN, LABEL_FIELDS
from tensorflow.keras.preprocessing.sequence import pad_sequences
import numpy as np
from difflib import get_close_matches

model = None
tokenizer = None
label_mappings = None

# Daftar opsi field yang ingin dipastikan match dengan data training
# Bisa diisi dari label_mappings setelah load model
EXACT_FIELDS =  [
    "nama", "bank", "no_rekening", "saldo_awal", "total_pemasukan",
    "total_pengeluaran", "saldo_akhir", "cabang", "mata_uang"
]

def get_model():
    global model, tokenizer, label_mappings
    if model is None or tokenizer is None or label_mappings is None:
        model, tokenizer, label_mappings = load_model_and_tokenizer()
    return model, tokenizer, label_mappings

def predict_label(text: str, name_override: str = None, branch_override: str = None):
    model, tokenizer, label_mappings = get_model()
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=MAX_LEN, padding='post', truncating='post')

    # Prediksi
    preds = model.predict(padded)

    # Model multi-output → dict per field
    result = {}
    for i, field in enumerate(LABEL_FIELDS):
        pred_array = preds[i][0] if isinstance(preds[i], np.ndarray) else preds[i]
        # ambil kelas dengan probabilitas tertinggi
        pred_index = int(np.argmax(pred_array))
        probability = float(np.max(pred_array))
        # ambil label sesuai mapping
        label_map = {v: k for k, v in label_mappings[field].items()}
        label = label_map.get(pred_index, "")

        # post-processing untuk match dengan data training
        if field in EXACT_FIELDS:
            closest = get_close_matches(label, label_mappings[field].keys(), n=1, cutoff=0.6)
            if closest:
                label = closest[0]
                probability = 1.0  # override probability jadi 1 untuk exact match

        # override nama dari OCR jika tersedia
        if field == "nama" and name_override:
            label = name_override
            probability = 1.0

        # override cabang dari OCR jika tersedia
        if field == "cabang" and branch_override:
            label = branch_override
            probability = 1.0

        result[field] = {
            "label": label,
            "probability": probability
        }

    return result

