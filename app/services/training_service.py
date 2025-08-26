# app/services/training_service.py
import os
import pickle
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras import Model, Input
from tensorflow.keras.layers import Embedding, Bidirectional, LSTM, Dense

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "ml/model/classifier_multilabel.h5")
TOKENIZER_PATH = os.path.join(BASE_DIR, "ml/tokenizer_multilabel.pkl")
MAPPING_PATH = os.path.join(BASE_DIR, "ml/label_mapping.pkl")

MAX_WORDS = 5000
MAX_LEN = 200

LABEL_FIELDS = [
    "nama", "bank", "no_rekening", "saldo_awal", "total_pemasukan",
    "total_pengeluaran", "saldo_akhir", "cabang", "mata_uang"
]

def train_model(train_texts, train_labels):
    tokenizer = Tokenizer(num_words=MAX_WORDS, oov_token="<OOV>")
    tokenizer.fit_on_texts(train_texts)
    sequences = tokenizer.texts_to_sequences(train_texts)
    padded = pad_sequences(sequences, maxlen=MAX_LEN, padding='post', truncating='post')

    # Buat mapping string -> index per field
    label_mappings = {}
    encoded_labels = []

    for field in LABEL_FIELDS:
        unique_vals = list({l[field] for l in train_labels if l.get(field) is not None})
        label_mappings[field] = {v: i for i, v in enumerate(unique_vals)}

    # Encode label ke index
    for l in train_labels:
        arr = []
        for field in LABEL_FIELDS:
            val = l.get(field)
            if val is None:
                arr.append(0)
            else:
                arr.append(label_mappings[field][val])
        encoded_labels.append(arr)

    # Pecah labels per field untuk multi-output
    labels_per_field = [np.array([l[i] for l in encoded_labels]) for i in range(len(LABEL_FIELDS))]

    # Build Functional API model
    inputs = Input(shape=(MAX_LEN,))
    x = Embedding(input_dim=MAX_WORDS, output_dim=64, input_length=MAX_LEN)(inputs)
    x = Bidirectional(LSTM(64))(x)
    x = Dense(128, activation='relu')(x)

    outputs = []
    for field in LABEL_FIELDS:
        num_classes = len(label_mappings[field])
        outputs.append(Dense(num_classes, activation='softmax', name=field)(x))

    model = Model(inputs=inputs, outputs=outputs)

    # Perbaiki metrics untuk multi-output
    metrics = {field: 'accuracy' for field in LABEL_FIELDS}

    model.compile(
        loss='sparse_categorical_crossentropy',
        optimizer='adam',
        metrics=metrics
    )

    model.fit(
        padded,
        labels_per_field,
        epochs=10,
        validation_split=0.2,
        batch_size=16
    )

    # Save model, tokenizer, dan mapping
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    model.save(MODEL_PATH)
    with open(TOKENIZER_PATH, 'wb') as f:
        pickle.dump(tokenizer, f)
    with open(MAPPING_PATH, 'wb') as f:
        pickle.dump(label_mappings, f)

    return {"status": "multi-label model trained", "saved_model": MODEL_PATH, "label_mapping": MAPPING_PATH}


def load_model_and_tokenizer():
    model = tf.keras.models.load_model(MODEL_PATH)
    with open(TOKENIZER_PATH, 'rb') as f:
        tokenizer = pickle.load(f)
    with open(MAPPING_PATH, 'rb') as f:
        label_mappings = pickle.load(f)
    return model, tokenizer, label_mappings
