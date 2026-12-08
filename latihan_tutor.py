"""
Fitur Latihan untuk Tutor - LMS Bimbel QTA
Dibuat sederhana untuk pemula (Python + pandas + CLI)

Cara menjalankan:
    pip install pandas
    python latihan_tutor.py
"""

import os
from datetime import datetime

import pandas as pd

# ---------------------------------------------------------------
# 1. NAMA FILE DATA (disimpan sebagai CSV, sebagai pengganti database)
# ---------------------------------------------------------------
FILE_TUTOR = "tutor.csv"
FILE_MAPEL = "mapel.csv"
FILE_LATIHAN = "latihan.csv"


# ---------------------------------------------------------------
# 2. FUNGSI MEMBACA & MENYIMPAN DATA
# ---------------------------------------------------------------
def siapkan_data():
    """Membuat file CSV contoh kalau filenya belum ada."""
    if not os.path.exists(FILE_TUTOR):
        tutor = pd.DataFrame({
            "id_tutor": [1, 2],
            "nama": ["Budi Santoso", "Siti Aminah"],
            "no_hp": ["081234567890", "081298765432"],
        })
        tutor.to_csv(FILE_TUTOR, index=False)

    if not os.path.exists(FILE_MAPEL):
        mapel = pd.DataFrame({
            "id_mapel": [1, 2, 3],
            "nama_mapel": ["Matematika", "Bahasa Inggris", "IPA"],
        })
        mapel.to_csv(FILE_MAPEL, index=False)

    if not os.path.exists(FILE_LATIHAN):
        latihan = pd.DataFrame(columns=[
            "id_latihan", "id_tutor", "id_mapel",
            "judul", "soal", "tanggal_dibuat", "batas_waktu",
        ])
        latihan.to_csv(FILE_LATIHAN, index=False)


def baca_latihan():
    return pd.read_csv(FILE_LATIHAN)


def simpan_latihan(df):
    df.to_csv(FILE_LATIHAN, index=False)


def baca_mapel():
    return pd.read_csv(FILE_MAPEL)


def baca_tutor():
    return pd.read_csv(FILE_TUTOR)


# ---------------------------------------------------------------
# 3. FUNGSI BANTUAN
# ---------------------------------------------------------------
def garis():
    print("-" * 70)


def buat_id_baru(df):
    """ID baru = ID terbesar + 1 (kalau kosong mulai dari 1)."""
    if df.empty:
        return 1
    return int(df["id_latihan"].max()) + 1


def tampilkan_tabel(df):
    """Menampilkan latihan beserta nama mata pelajarannya."""
    if df.empty:
        print("Belum ada data latihan.")
        return

    mapel = baca_mapel()
    # gabungkan tabel latihan dengan tabel mapel supaya tampil nama mapel
    gabung = pd.merge(df, mapel, on="id_mapel", how="left")
    tampil = gabung[["id_latihan", "judul", "nama_mapel",
                     "tanggal_dibuat", "batas_waktu"]]
    tampil.columns = ["ID", "Judul Latihan", "Mata Pelajaran",
                      "Dibuat", "Batas Waktu"]
    print(tampil.to_string(index=False))


def input_tanggal(pesan):
    """Meminta tanggal format YYYY-MM-DD sampai benar."""
    while True:
        teks = input(pesan)
        try:
            datetime.strptime(teks, "%Y-%m-%d")
            return teks
        except ValueError:
            print("Format salah! Contoh yang benar: 2026-12-31")


def pilih_mapel():
    """Menampilkan daftar mapel lalu meminta tutor memilih satu."""
    mapel = baca_mapel()
    print(mapel.to_string(index=False))
    while True:
        try:
            pilihan = int(input("Masukkan ID mata pelajaran: "))
        except ValueError:
            print("Masukkan angka!")
            continue
        if pilihan in mapel["id_mapel"].values:
            return pilihan
        print("ID mapel tidak ditemukan.")


def ambil_latihan_milik_tutor(id_tutor):
    """Hanya latihan milik tutor yang sedang login."""
    df = baca_latihan()
    return df[df["id_tutor"] == id_tutor]


def minta_id_latihan(id_tutor):
    """Meminta ID latihan dan cek apakah milik tutor ini."""
    try:
        id_latihan = int(input("Masukkan ID latihan: "))
    except ValueError:
        print("ID harus berupa angka.")
        return None

    milik_tutor = ambil_latihan_milik_tutor(id_tutor)
    if id_latihan not in milik_tutor["id_latihan"].values:
        print("Latihan tidak ditemukan.")
        return None
    return id_latihan


# ---------------------------------------------------------------
# 4. FITUR-FITUR LATIHAN
# ---------------------------------------------------------------
def lihat_latihan(id_tutor):
    print("\n=== DAFTAR LATIHAN ===")
    tampilkan_tabel(ambil_latihan_milik_tutor(id_tutor))


def tambah_latihan(id_tutor):
    print("\n=== TAMBAH LATIHAN ===")
    df = baca_latihan()

    id_mapel = pilih_mapel()
    judul = input("Judul latihan : ")
    soal = input("Isi soal      : ")
    batas = input_tanggal("Batas waktu (YYYY-MM-DD): ")

    data_baru = pd.DataFrame([{
        "id_latihan": buat_id_baru(df),
        "id_tutor": id_tutor,
        "id_mapel": id_mapel,
        "judul": judul,
        "soal": soal,
        "tanggal_dibuat": datetime.now().strftime("%Y-%m-%d"),
        "batas_waktu": batas,
    }])

    df = pd.concat([df, data_baru], ignore_index=True)
    simpan_latihan(df)
    print("Latihan berhasil ditambahkan!")


def ubah_latihan(id_tutor):
    print("\n=== UBAH LATIHAN ===")
    tampilkan_tabel(ambil_latihan_milik_tutor(id_tutor))

    id_latihan = minta_id_latihan(id_tutor)
    if id_latihan is None:
        return

    df = baca_latihan()
    baris = df["id_latihan"] == id_latihan

    print("(Kosongkan lalu tekan Enter jika tidak ingin mengubah)")
    judul = input("Judul baru : ")
    soal = input("Soal baru  : ")
    batas = input("Batas waktu baru (YYYY-MM-DD): ")

    if judul != "":
        df.loc[baris, "judul"] = judul
    if soal != "":
        df.loc[baris, "soal"] = soal
    if batas != "":
        try:
            datetime.strptime(batas, "%Y-%m-%d")
            df.loc[baris, "batas_waktu"] = batas
        except ValueError:
            print("Format tanggal salah, batas waktu tidak diubah.")

    simpan_latihan(df)
    print("Latihan berhasil diubah!")


def hapus_latihan(id_tutor):
    print("\n=== HAPUS LATIHAN ===")
    tampilkan_tabel(ambil_latihan_milik_tutor(id_tutor))

    id_latihan = minta_id_latihan(id_tutor)
    if id_latihan is None:
        return

    yakin = input("Yakin ingin menghapus? (y/n): ").lower()
    if yakin == "y":
        df = baca_latihan()
        df = df[df["id_latihan"] != id_latihan]
        simpan_latihan(df)
        print("Latihan berhasil dihapus!")
    else:
        print("Penghapusan dibatalkan.")


def cari_latihan(id_tutor):
    print("\n=== CARI / FILTER LATIHAN ===")
    df = ambil_latihan_milik_tutor(id_tutor)

    kata = input("Kata kunci judul (kosongkan jika tidak perlu): ")
    if kata != "":
        df = df[df["judul"].str.contains(kata, case=False, na=False)]

    filter_mapel = input("Filter per mata pelajaran? (y/n): ").lower()
    if filter_mapel == "y":
        id_mapel = pilih_mapel()
        df = df[df["id_mapel"] == id_mapel]

    print("\nHasil pencarian:")
    tampilkan_tabel(df)


def lihat_detail(id_tutor):
    print("\n=== DETAIL LATIHAN ===")
    id_latihan = minta_id_latihan(id_tutor)
    if id_latihan is None:
        return

    df = baca_latihan()
    data = df[df["id_latihan"] == id_latihan].iloc[0]
    print(f"Judul          : {data['judul']}")
    print(f"Tanggal dibuat : {data['tanggal_dibuat']}")
    print(f"Batas waktu    : {data['batas_waktu']}")
    print(f"Soal           : {data['soal']}")


# ---------------------------------------------------------------
# 5. LOGIN TUTOR & MENU UTAMA
# ---------------------------------------------------------------
def login_tutor():
    """Login sederhana: tutor memilih ID-nya."""
    tutor = baca_tutor()
    print("=== LOGIN TUTOR ===")
    print(tutor[["id_tutor", "nama"]].to_string(index=False))

    try:
        id_tutor = int(input("Masukkan ID tutor Anda: "))
    except ValueError:
        print("ID harus berupa angka.")
        return None

    if id_tutor in tutor["id_tutor"].values:
        nama = tutor[tutor["id_tutor"] == id_tutor]["nama"].iloc[0]
        print(f"\nSelamat datang, {nama}!")
        return id_tutor

    print("ID tutor tidak ditemukan.")
    return None


def menu_utama(id_tutor):
    while True:
        print()
        garis()
        print("   LMS BIMBEL QTA - DASHBOARD TUTOR > LATIHAN")
        garis()
        print("1. Lihat daftar latihan")
        print("2. Tambah latihan")
        print("3. Ubah latihan")
        print("4. Hapus latihan")
        print("5. Cari / filter latihan")
        print("6. Lihat detail latihan")
        print("0. Keluar")
        garis()

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            lihat_latihan(id_tutor)
        elif pilihan == "2":
            tambah_latihan(id_tutor)
        elif pilihan == "3":
            ubah_latihan(id_tutor)
        elif pilihan == "4":
            hapus_latihan(id_tutor)
        elif pilihan == "5":
            cari_latihan(id_tutor)
        elif pilihan == "6":
            lihat_detail(id_tutor)
        elif pilihan == "0":
            print("Terima kasih, sampai jumpa!")
            break
        else:
            print("Pilihan tidak valid, coba lagi.")


def main():
    siapkan_data()
    id_tutor = login_tutor()
    if id_tutor is not None:
        menu_utama(id_tutor)


if __name__ == "__main__":
    main()