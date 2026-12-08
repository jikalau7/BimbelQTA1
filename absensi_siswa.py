# absensi_kode.py - Fitur Absensi sesuai SKPL revisi (F-11 dan F-12)
#
# Cara jalanin sendiri : python absensi_siswa.py
# Cara disambung ke menu tutor.py / main.py (nanti):
#     from absensi_siswa import menu_tutor, menu_siswa
#     menu_tutor("T01")     # untuk tutor yang login
#     menu_siswa("S01")     # untuk siswa yang login
#
# Aturan (dari SKPL):
#   - Tutor membuat sesi absensi dengan mengetik mata pelajaran.
#   - Sistem membuat kode yang berlaku 5 menit.
#   - Tutor bisa tambah kehadiran manual, tutup sesi, dan lihat rekap.
#   - Siswa absen dengan memasukkan kode, lalu lihat riwayat + persentase.
#
# Data disimpan di 2 file CSV (otomatis dibuat), sesuai kamus data SKPL:
#   sesi_absensi.csv : id_sesi, id_pembuat, mata_pelajaran, kode, kedaluwarsa, status
#   kehadiran.csv    : id_kehadiran, id_sesi, id_siswa, waktu_hadir

import csv
import os
import random
from datetime import datetime, timedelta

FILE_SESI = "sesi_absensi.csv"
FILE_HADIR = "kehadiran.csv"
KOLOM_SESI = ["id_sesi", "id_pembuat", "mata_pelajaran", "kode", "kedaluwarsa", "status"]
KOLOM_HADIR = ["id_kehadiran", "id_sesi", "id_siswa", "waktu_hadir"]

MENIT_BERLAKU = 5
FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"

# Data contoh. Nanti diganti dengan data pengguna dari login.
DAFTAR_SISWA = {"S01": "Andi", "S02": "Budi", "S03": "Citra"}
DAFTAR_TUTOR = {"T01": "Tutor Contoh"}


# ---------------------------------------------------------------
# Bagian 1: baca dan simpan file CSV
# ---------------------------------------------------------------
def baca(nama_file):
    """Baca isi file CSV jadi daftar. Kalau file belum ada, hasilnya kosong."""
    if not os.path.exists(nama_file):
        return []
    with open(nama_file, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def simpan(nama_file, kolom, data):
    """Tulis ulang seluruh isi file CSV."""
    with open(nama_file, "w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=kolom)
        penulis.writeheader()
        penulis.writerows(data)


def sekarang():
    return datetime.now().replace(microsecond=0)


# ---------------------------------------------------------------
# Bagian 2: fungsi-fungsi inti (dipakai tutor dan siswa)
# ---------------------------------------------------------------
def buat_sesi(id_tutor, mata_pelajaran):
    """Tutor membuat sesi baru. Mengembalikan data sesi (ada kodenya)."""
    semua = baca(FILE_SESI)

    # kode 4 angka, pastikan tidak sama dengan kode sesi lain yang masih buka
    kode_dipakai = [s["kode"] for s in semua if s["status"] == "buka"]
    kode = str(random.randint(1000, 9999))
    while kode in kode_dipakai:
        kode = str(random.randint(1000, 9999))

    sesi = {
        "id_sesi": str(len(semua) + 1),
        "id_pembuat": id_tutor,
        "mata_pelajaran": mata_pelajaran,
        "kode": kode,
        "kedaluwarsa": (sekarang() + timedelta(minutes=MENIT_BERLAKU)).strftime(FORMAT_WAKTU),
        "status": "buka",
    }
    semua.append(sesi)
    simpan(FILE_SESI, KOLOM_SESI, semua)
    return sesi


def sudah_hadir(id_sesi, id_siswa):
    for h in baca(FILE_HADIR):
        if h["id_sesi"] == id_sesi and h["id_siswa"] == id_siswa:
            return True
    return False


def catat_hadir(id_sesi, id_siswa):
    semua = baca(FILE_HADIR)
    semua.append({
        "id_kehadiran": str(len(semua) + 1),
        "id_sesi": id_sesi,
        "id_siswa": id_siswa,
        "waktu_hadir": sekarang().strftime(FORMAT_WAKTU),
    })
    simpan(FILE_HADIR, KOLOM_HADIR, semua)


def absen_siswa(id_siswa, kode):
    """Siswa absen pakai kode. Mengembalikan (berhasil, pesan)."""
    if id_siswa not in DAFTAR_SISWA:
        return False, "ID siswa tidak terdaftar."

    # cari sesi dengan kode itu (ambil yang paling baru)
    cocok = [s for s in baca(FILE_SESI) if s["kode"] == kode]
    if not cocok:
        return False, "Kode salah."
    sesi = cocok[-1]

    if sesi["status"] == "tutup":
        return False, "Sesi absensi sudah ditutup."
    if sekarang() > datetime.strptime(sesi["kedaluwarsa"], FORMAT_WAKTU):
        return False, "Kode sudah kedaluarsa (lebih dari 5 menit)."
    if sudah_hadir(sesi["id_sesi"], id_siswa):
        return False, "Kamu sudah absen di sesi ini."

    catat_hadir(sesi["id_sesi"], id_siswa)
    return True, "Absen berhasil! Mata pelajaran: " + sesi["mata_pelajaran"]


def cari_sesi_milik(id_sesi, id_tutor):
    """Cari sesi, hanya kalau memang dibuat oleh tutor ini."""
    for s in baca(FILE_SESI):
        if s["id_sesi"] == id_sesi and s["id_pembuat"] == id_tutor:
            return s
    return None


def tambah_manual(id_sesi, id_tutor, id_siswa):
    """Tutor menambah kehadiran siswa secara manual."""
    if cari_sesi_milik(id_sesi, id_tutor) is None:
        return False, "Sesi tidak ditemukan (atau bukan sesi milikmu)."
    if id_siswa not in DAFTAR_SISWA:
        return False, "ID siswa tidak terdaftar."
    if sudah_hadir(id_sesi, id_siswa):
        return False, DAFTAR_SISWA[id_siswa] + " sudah tercatat hadir."
    catat_hadir(id_sesi, id_siswa)
    return True, DAFTAR_SISWA[id_siswa] + " dicatat hadir."


def tutup_sesi(id_sesi, id_tutor):
    semua = baca(FILE_SESI)
    for s in semua:
        if s["id_sesi"] == id_sesi and s["id_pembuat"] == id_tutor:
            s["status"] = "tutup"
            simpan(FILE_SESI, KOLOM_SESI, semua)
            return True, "Sesi ditutup."
    return False, "Sesi tidak ditemukan (atau bukan sesi milikmu)."


def rekap_sesi(id_sesi):
    """Mengembalikan (daftar yang hadir, daftar yang belum hadir)."""
    hadir_id = [h["id_siswa"] for h in baca(FILE_HADIR) if h["id_sesi"] == id_sesi]
    hadir = [DAFTAR_SISWA[i] for i in hadir_id if i in DAFTAR_SISWA]
    belum = [nama for i, nama in DAFTAR_SISWA.items() if i not in hadir_id]
    return hadir, belum


def riwayat_siswa(id_siswa):
    """Mengembalikan (daftar riwayat, jumlah hadir, total sesi, persentase)."""
    sesi_semua = baca(FILE_SESI)
    nama_mapel = {s["id_sesi"]: s["mata_pelajaran"] for s in sesi_semua}

    riwayat = []
    for h in baca(FILE_HADIR):
        if h["id_siswa"] == id_siswa:
            riwayat.append((h["waktu_hadir"], nama_mapel.get(h["id_sesi"], "-")))

    total = len(sesi_semua)
    persen = 0
    if total > 0:
        persen = round(len(riwayat) / total * 100)
    return riwayat, len(riwayat), total, persen


# ---------------------------------------------------------------
# Bagian 3: menu tampilan terminal
# ---------------------------------------------------------------
def menu_tutor(id_tutor):
    print()
    print("=== MENU ABSENSI TUTOR ===")
    while True:
        print()
        print("1. Buat sesi absensi")
        print("2. Tambah kehadiran manual")
        print("3. Tutup sesi")
        print("4. Lihat rekap kehadiran")
        print("5. Kembali")
        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            mapel = input("Mata pelajaran: ").strip()
            if mapel == "":
                print("Mata pelajaran tidak boleh kosong.")
                continue
            sesi = buat_sesi(id_tutor, mapel)
            print("Sesi dibuat! ID sesi:", sesi["id_sesi"])
            print("KODE ABSEN:", sesi["kode"])
            print("Berlaku sampai", sesi["kedaluwarsa"], "(5 menit). Bagikan ke siswa!")

        elif pilihan == "2":
            tampilkan_sesi_milik(id_tutor)
            id_sesi = input("ID sesi: ")
            print("Siswa:", DAFTAR_SISWA)
            id_siswa = input("ID siswa: ")
            print(tambah_manual(id_sesi, id_tutor, id_siswa)[1])

        elif pilihan == "3":
            tampilkan_sesi_milik(id_tutor)
            id_sesi = input("ID sesi yang mau ditutup: ")
            print(tutup_sesi(id_sesi, id_tutor)[1])

        elif pilihan == "4":
            tampilkan_sesi_milik(id_tutor)
            id_sesi = input("ID sesi: ")
            if cari_sesi_milik(id_sesi, id_tutor) is None:
                print("Sesi tidak ditemukan (atau bukan sesi milikmu).")
            else:
                hadir, belum = rekap_sesi(id_sesi)
                print("Sudah hadir:", hadir)
                print("Belum hadir:", belum)

        elif pilihan == "5":
            break
        else:
            print("Pilihan tidak ada.")


def tampilkan_sesi_milik(id_tutor):
    milik = [s for s in baca(FILE_SESI) if s["id_pembuat"] == id_tutor]
    if not milik:
        print("(Kamu belum punya sesi.)")
    for s in milik:
        print("  ID", s["id_sesi"], "|", s["mata_pelajaran"], "|", s["status"])


def menu_siswa(id_siswa):
    print()
    print("=== MENU ABSENSI SISWA ===")
    while True:
        print()
        print("1. Absen pakai kode")
        print("2. Lihat riwayat dan persentase kehadiran")
        print("3. Kembali")
        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            kode = input("Masukkan kode dari tutor: ").strip()
            print(absen_siswa(id_siswa, kode)[1])

        elif pilihan == "2":
            riwayat, hadir, total, persen = riwayat_siswa(id_siswa)
            if not riwayat:
                print("Belum ada riwayat kehadiran.")
            for waktu, mapel in riwayat:
                print(" ", waktu, "|", mapel)
            print("Hadir", hadir, "dari", total, "sesi =", str(persen) + "%")

        elif pilihan == "3":
            break
        else:
            print("Pilihan tidak ada.")


# ---------------------------------------------------------------
# Bagian 4: jalan sendiri (untuk latihan/tes)
# ---------------------------------------------------------------
if __name__ == "__main__":
    print("=== ABSENSI BIMBEL QTA (mode tes) ===")
    while True:
        print()
        print("Masuk sebagai: 1. Tutor   2. Siswa   3. Keluar")
        peran = input("Pilih: ")
        if peran == "1":
            id_tutor = input("ID tutor (contoh T01): ").strip()
            if id_tutor in DAFTAR_TUTOR:
                menu_tutor(id_tutor)
            else:
                print("ID tutor tidak terdaftar.")
        elif peran == "2":
            print("Siswa:", DAFTAR_SISWA)
            id_siswa = input("ID siswa (contoh S01): ").strip()
            if id_siswa in DAFTAR_SISWA:
                menu_siswa(id_siswa)
            else:
                print("ID siswa tidak terdaftar.")
        elif peran == "3":
            print("Sampai jumpa!")
            break
        else:
            print("Pilihan tidak ada.")
