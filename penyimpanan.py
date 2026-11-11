import csv
import os

# Semua file CSV disimpan di folder "data" di samping program
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Kolom tiap file CSV
KOLOM_ADMIN = ["id", "nama", "username", "jabatan"]
KOLOM_SISWA = ["id", "nama", "no_hp"]
KOLOM_AKUN_SISWA = ["username", "password", "nama", "id"]
KOLOM_TUTOR = ["id", "nama", "no_hp", "mapel"]
KOLOM_JADWAL = ["id_jadwal", "id_tutor", "mapel", "hari", "jam"]
KOLOM_RIWAYAT_JADWAL = ["id_jadwal", "id_tutor", "hari_lama", "jam_lama",
                        "hari_baru", "jam_baru"]
KOLOM_ABSENSI = ["jenis", "id_pengguna", "nama", "id_jadwal", "tanggal",
                 "status"]


def _path(nama_file):
    os.makedirs(FOLDER, exist_ok=True)
    return os.path.join(FOLDER, nama_file)


def simpan(nama_file, kolom, daftar):
    """Tulis list of dict ke file CSV (menimpa isi lama)."""
    with open(_path(nama_file), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=kolom)
        writer.writeheader()
        for baris in daftar:
            writer.writerow({k: baris.get(k, "") for k in kolom})


def muat(nama_file, kolom, daftar):
    """Isi `daftar` (in-place) dari file CSV.

    Kalau file belum ada, data bawaan di `daftar` ditulis dulu jadi file CSV.
    Diisi in-place supaya modul lain yang meng-import list yang sama
    tetap melihat data terbaru.
    """
    path = _path(nama_file)
    if not os.path.exists(path):
        simpan(nama_file, kolom, daftar)
        return

    # utf-8-sig: aman kalau file pernah disimpan Excel (ada karakter BOM)
    with open(path, newline="", encoding="utf-8-sig") as f:
        teks = f.read()

    # Excel versi Indonesia sering memakai ";" sebagai pemisah kolom
    baris_pertama = teks.splitlines()[0] if teks.strip() else ""
    pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","

    isi = []
    for baris in csv.DictReader(teks.splitlines(), delimiter=pemisah):
        baris = {(k or "").strip(): (v or "").strip() for k, v in baris.items()}
        if any(baris.values()):  # lewati baris kosong
            isi.append({k: baris.get(k, "") for k in kolom})

    daftar.clear()
    daftar.extend(isi)


def simpan_akun(nama_file, kolom, akun_dict):
    """Simpan dict {username: akun} ke CSV."""
    simpan(nama_file, kolom, list(akun_dict.values()))


def muat_akun(nama_file, kolom, akun_dict):
    """Isi dict {username: akun} (in-place) dari CSV."""
    sementara = [dict(a) for a in akun_dict.values()]
    muat(nama_file, kolom, sementara)
    akun_dict.clear()
    for akun in sementara:
        akun_dict[akun["username"]] = akun