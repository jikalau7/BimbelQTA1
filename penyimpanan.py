# ==========================================
# PENYIMPANAN DATA (CSV + pandas)
# File CSV di folder "data" berperan sebagai database.
# ==========================================

import os
import shutil
from datetime import datetime

import pandas as pd

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Kolom tabel Pengguna (mengikuti kamus data SKPL)
KOLOM_PENGGUNA = ["id", "nama", "username", "email", "no_hp",
                  "peran", "kelas", "status", "kata_sandi", "wajib_ganti"]
KOLOM_PAKET = ["id_paket", "jenis", "judul", "deskripsi", "tanggal_pelaksanaan",
               "id_pembuat", "kelas_target", "status", "waktu_buka",
               "waktu_tutup", "percobaan_maks", "skor_dipakai",
               "boleh_pembahasan", "waktu_buka_pembahasan", "tampil_skor",
               "batas_waktu", "perilaku_timer", "umpan_balik_langsung",
               "acak_soal", "dibuat"]
KOLOM_SUBTES = ["id_subtes", "id_paket", "nama", "durasi", "target_soal",
                "urutan"]
KOLOM_SOAL = ["id_soal", "id_paket", "id_subtes", "urutan", "tipe", "isi",
              "gambar", "opsi", "kunci", "poin", "pembahasan", "tautan_video"]
KOLOM_PENGERJAAN = ["id_pengerjaan", "id_paket", "id_subtes", "id_siswa",
                    "percobaan_ke", "status", "jawaban", "tanda_ragu", "skor",
                    "waktu_mulai", "waktu_selesai", "selesai_otomatis",
                    "diperiksa", "waktu_jeda"]
KOLOM_SESI = ["id_sesi", "id_pembuat", "mata_pelajaran", "topik",
              "durasi_pertemuan", "kelas_target", "kode", "kedaluwarsa",
              "status", "dibuat"]
KOLOM_KEHADIRAN = ["id_kehadiran", "id_sesi", "id_siswa", "waktu_hadir",
                   "perangkat"]
KOLOM_KOSAKATA = ["id_kata", "bahasa", "kata", "sinonim", "antonim"]
KOLOM_SKOR_GAME = ["id_skor", "id_siswa", "bahasa", "skor", "waktu_main"]


def _path(nama_file):
    os.makedirs(FOLDER, exist_ok=True)
    return os.path.join(FOLDER, nama_file)


def muat(nama_file, kolom):
    """Baca CSV jadi DataFrame. Kalau file belum ada, buat tabel kosong."""
    path = _path(nama_file)
    if not os.path.exists(path):
        return pd.DataFrame(columns=kolom)
    # dtype=str: supaya no_hp "0812..." tidak kehilangan angka 0 di depan
    # keep_default_na=False: sel kosong tetap "" (bukan NaN)
    df = pd.read_csv(path, dtype=str, keep_default_na=False,
                     encoding="utf-8-sig")
    # CSV lama mungkin belum punya kolom baru: lengkapi dengan nilai kosong
    for k in kolom:
        if k not in df.columns:
            df[k] = ""
    return df


def simpan(nama_file, df):
    """Tulis DataFrame ke CSV (menimpa isi lama)."""
    df.to_csv(_path(nama_file), index=False)


def buat_cadangan(nama_file):
    """Salin file CSV ke data/cadangan/ dengan cap waktu. Mengembalikan path."""
    folder = os.path.join(FOLDER, "cadangan")
    os.makedirs(folder, exist_ok=True)
    cap = datetime.now().strftime("%Y%m%d_%H%M%S")
    tujuan = os.path.join(folder, f"{cap}_{nama_file}")
    shutil.copy2(_path(nama_file), tujuan)
    return tujuan


def tambah_baris(df, baris, kolom):
    """DataFrame baru = df + satu baris (dict) di bagian akhir."""
    return pd.DataFrame(df.to_dict("records") + [baris], columns=kolom)


def id_berikut(df, kolom, awalan, lebar=3):
    """ID berikutnya, mis. P001 -> P002. Awalan harus tetap per tabel."""
    if df.empty:
        nomor = 1
    else:
        nomor = df[kolom].str[len(awalan):].astype(int).max() + 1
    return f"{awalan}{nomor:0{lebar}d}"
