# ==========================================
# ATURAN PENILAIAN (dipakai rekap admin; nanti juga oleh sisi siswa)
#
# Format jawaban siswa yang disimpan di kolom "jawaban" tabel pengerjaan:
#   JSON {id_soal: jawaban}, dengan jawaban:
#     pilihan_ganda -> "B"
#     pilihan_jamak -> ["A", "C"]
#     tabel_bs      -> ["Benar", "Salah", "Benar"]  (urut sesuai pernyataan)
# Format kunci di tabel soal: JSON list, mis. ["B"], ["A","C"], ["Benar","Salah"].
#
# CATATAN: aturan nilai sebagian di bawah masih USULAN (SKPL F-09 belum final).
# ==========================================

import json


def baca_json(teks, default):
    try:
        return json.loads(teks) if teks else default
    except json.JSONDecodeError:
        return default


def nilai_soal(tipe, kunci, jawaban, poin):
    """Kembalikan (poin_diperoleh, status).
    status: 'benar', 'sebagian', 'salah', atau 'kosong'."""
    poin = float(poin)
    if jawaban in (None, "", []) or (isinstance(jawaban, list) and not any(jawaban)):
        return 0.0, "kosong"
    if not kunci:
        return 0.0, "salah"

    if tipe == "pilihan_ganda":
        skor = 1.0 if jawaban == kunci[0] else 0.0
    elif tipe == "pilihan_jamak":
        pilih, benar = set(jawaban), set(kunci)
        skor = max(0, len(pilih & benar) - len(pilih - benar)) / len(benar)
    else:  # tabel_bs: poin dibagi rata per pernyataan
        cocok = sum(1 for j, k in zip(jawaban, kunci) if j == k)
        skor = cocok / len(kunci)

    status = "benar" if skor == 1 else ("sebagian" if skor > 0 else "salah")
    return round(poin * skor, 2), status


def skor_100(poin_diperoleh, poin_total):
    """Skor skala 100 (SKPL F-09)."""
    return round(poin_diperoleh / poin_total * 100, 2) if poin_total else 0.0