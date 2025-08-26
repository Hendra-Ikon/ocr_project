import re

def is_bni_statement(text: str) -> bool:
    return "Laporan Mutasi Rekening" in text and "BNI" in text

def parse_bni_mutasi(ocr_text: str):
    data = {}
    match_name = re.search(r'\b([A-Z\s]+)\b\s+MAY GUEST HOUSE', ocr_text)
    if match_name:
        data['nama'] = match_name.group(1).strip()

    match_rek = re.search(r'TAP(L|US)\s*-\s*(\d+)', ocr_text)
    if match_rek:
        data['rekening'] = match_rek.group(2)

    match_awal = re.search(r'Saldo Awal\s+([\d.,]+)', ocr_text)
    if match_awal:
        data['saldo_awal'] = match_awal.group(1).replace(',', '')

    match_in = re.search(r'Total Pemasukan\s*\+?([\d.,]+)', ocr_text)
    if match_in:
        data['total_pemasukan'] = match_in.group(1).replace(',', '')

    match_out = re.search(r'Total Pengeluaran\s*-?([\d.,]+)', ocr_text)
    if match_out:
        data['total_pengeluaran'] = match_out.group(1).replace(',', '')

    match_akhir = re.search(r'Saldo Akhir\s+([\d.,]+)', ocr_text)
    if match_akhir:
        data['saldo_akhir'] = match_akhir.group(1).replace(',', '')

    transaksi = []
    for line in ocr_text.splitlines():
        m = re.match(r'(\d{2}\s\w+\s\d{4}).*?([\+\-]?\d[\d.,]*)\s+(\d[\d.,]*)', line)
        if m:
            transaksi.append({
                'tanggal': m.group(1),
                'nominal': m.group(2).replace(',', ''),
                'saldo': m.group(3).replace(',', ''),
                'deskripsi': line.strip()
            })
    data['transaksi'] = transaksi
    return data
