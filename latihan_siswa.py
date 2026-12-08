
import pandas as pd
import os
import json
import random
import time
import uuid
from datetime import datetime

# ==========================================
# 1. MENYIAPKAN DATABASE CSV
# ==========================================

def siapkan_database():

    struktur = {
        "paket_soal.csv": [
            "id_paket", "jenis", "judul", "kelas_target",
            "waktu_buka", "waktu_tutup", "durasi",
            "status", "tampil_kunci", "umpan_balik",
            "acak_soal", "maks_percobaan"
        ],

        "soal.csv": [
            "id_soal", "id_paket", "subtes", "tipe",
            "pertanyaan", "opsi_a", "opsi_b",
            "opsi_c", "opsi_d", "kunci",
            "poin", "pembahasan"
        ],

        "pengerjaan.csv": [
            "id_pengerjaan", "id_paket", "id_siswa",
            "jawaban", "skor", "waktu_mulai",
            "waktu_selesai"
        ]
    }

    for nama_file, kolom in struktur.items():
        if not os.path.exists(nama_file):
            pd.DataFrame(columns=kolom).to_csv(
                nama_file, index=False
            )


def baca_data(nama_file):
    return pd.read_csv(
        nama_file,
        dtype=str,
        keep_default_na=False
    )


# ==========================================
# 2. MELIHAT PAKET SOAL
# ==========================================

def lihat_paket(kelas_siswa):

    paket = baca_data("paket_soal.csv")

    paket = paket[
        (paket["kelas_target"].str.lower() ==
         kelas_siswa.lower()) &
        (paket["status"].str.lower() == "aktif")
    ]

    sekarang = datetime.now()

    def waktu_tersedia(baris):
        try:
            buka = baris["waktu_buka"]
            tutup = baris["waktu_tutup"]

            if buka and sekarang < datetime.strptime(
                buka, "%Y-%m-%d %H:%M"
            ):
                return False

            if tutup and sekarang > datetime.strptime(
                tutup, "%Y-%m-%d %H:%M"
            ):
                return False

            return True

        except ValueError:
            return False

    paket = paket[paket.apply(waktu_tersedia, axis=1)]

    if paket.empty:
        print("\nBelum ada paket soal yang tersedia.")
        return None

    print("\n========== DAFTAR PAKET SOAL ==========")

    for i, (_, baris) in enumerate(paket.iterrows(), 1):
        print(f"\n{i}. {baris['judul']}")
        print(f"   Jenis  : {baris['jenis']}")
        print(f"   Durasi : {baris['durasi']} menit")

    return paket.reset_index(drop=True)


# ==========================================
# 3. MENYIMPAN JAWABAN OTOMATIS
# ==========================================

def simpan_jawaban(id_pengerjaan, id_paket,
                    id_siswa, jawaban, skor,
                    waktu_mulai, waktu_selesai=""):

    data = baca_data("pengerjaan.csv")

    data_baru = {
        "id_pengerjaan": id_pengerjaan,
        "id_paket": id_paket,
        "id_siswa": id_siswa,
        "jawaban": json.dumps(jawaban),
        "skor": str(skor),
        "waktu_mulai": waktu_mulai,
        "waktu_selesai": waktu_selesai
    }

    # Jika pengerjaan sudah ada, perbarui datanya.
    if id_pengerjaan in data["id_pengerjaan"].values:

        indeks = data.index[
            data["id_pengerjaan"] == id_pengerjaan
        ][0]

        for kolom, nilai in data_baru.items():
            data.at[indeks, kolom] = nilai

    else:
        data = pd.concat(
            [data, pd.DataFrame([data_baru])],
            ignore_index=True
        )

    data.to_csv("pengerjaan.csv", index=False)


# ==========================================
# 4. MENGHITUNG HASIL PENGERJAAN
# ==========================================

def hitung_hasil(soal, jawaban):

    benar = 0
    salah = 0
    kosong = 0
    total_poin = 0
    poin_diperoleh = 0

    for _, baris in soal.iterrows():

        id_soal = baris["id_soal"]
        kunci = baris["kunci"].strip().upper()
        jawaban_siswa = jawaban.get(id_soal, "").upper()

        poin = int(baris["poin"] or 1)
        total_poin += poin

        if jawaban_siswa == "":
            kosong += 1

        elif jawaban_siswa == kunci:
            benar += 1
            poin_diperoleh += poin

        else:
            salah += 1

    if total_poin > 0:
        nilai = (poin_diperoleh / total_poin) * 100
    else:
        nilai = 0

    return benar, salah, kosong, round(nilai, 2)


# ==========================================
# 5. MENAMPILKAN HASIL DAN PEMBAHASAN
# ==========================================

def tampilkan_hasil(soal, jawaban, paket):

    benar, salah, kosong, nilai = hitung_hasil(
        soal, jawaban
    )

    print("\n========== HASIL PENGERJAAN ==========")
    print(f"Jumlah soal       : {len(soal)}")
    print(f"Jawaban benar     : {benar}")
    print(f"Jawaban salah     : {salah}")
    print(f"Jawaban kosong    : {kosong}")
    print(f"Nilai akhir       : {nilai}")

    tampil_kunci = paket["tampil_kunci"].lower() == "ya"
    umpan_balik = paket["umpan_balik"].lower() == "ya"

    if tampil_kunci or umpan_balik:

        print("\n========== PEMBAHASAN ==========")

        for nomor, (_, baris) in enumerate(
            soal.iterrows(), 1
        ):

            id_soal = baris["id_soal"]
            kunci = baris["kunci"].upper()
            jawaban_siswa = jawaban.get(
                id_soal, ""
            ).upper()

            print(f"\nSoal {nomor}: {baris['pertanyaan']}")

            if umpan_balik:
                print(f"Jawaban kamu: {jawaban_siswa or 'Kosong'}")

            if tampil_kunci:
                print(f"Kunci jawaban: {kunci}")

            if umpan_balik:
                if jawaban_siswa == kunci:
                    print("Status: Benar")
                else:
                    print("Status: Salah")

            if tampil_kunci:
                print(f"Pembahasan: {baris['pembahasan']}")


# ==========================================
# 6. MULAI MENGERJAKAN SOAL
# ==========================================

def kerjakan_soal(id_siswa, paket):

    semua_soal = baca_data("soal.csv")

    soal = semua_soal[
        semua_soal["id_paket"] == paket["id_paket"]
    ].copy()

    if soal.empty:
        print("\nSoal belum tersedia.")
        return

    # Mengacak soal jika diatur oleh tutor.
    if paket["acak_soal"].lower() == "ya":
        soal = soal.sample(frac=1).reset_index(drop=True)
    else:
        soal = soal.reset_index(drop=True)

    # Menghitung jumlah percobaan.
    data_pengerjaan = baca_data("pengerjaan.csv")

    riwayat = data_pengerjaan[
        (data_pengerjaan["id_siswa"] == id_siswa) &
        (data_pengerjaan["id_paket"] == paket["id_paket"]) &
        (data_pengerjaan["waktu_selesai"] != "")
    ]

    if paket["jenis"].lower() == "tryout":

        batas = int(paket["maks_percobaan"] or 1)

        if len(riwayat) >= batas:
            print("\nBatas percobaan tryout sudah habis.")
            return

    id_pengerjaan = str(uuid.uuid4())[:8]

    waktu_mulai = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    jawaban = {}

    durasi = int(paket["durasi"] or 0)

    waktu_akhir = (
        time.monotonic() + durasi * 60
        if durasi > 0 else None
    )

    jenis = paket["jenis"].lower()

    print("\n======================================")
    print(f"PAKET: {paket['judul']}")
    print("Ketik A, B, C, atau D untuk menjawab.")
    print("Ketik X untuk mengosongkan jawaban.")
    print("======================================")

    if waktu_akhir:
        print(f"Waktu pengerjaan: {durasi} menit")

    # ======================================
    # LOOP PENGERJAAN SOAL
    # ======================================

    for nomor, (_, baris) in enumerate(
        soal.iterrows(), 1
    ):

        # Memeriksa waktu pengerjaan.
        if waktu_akhir and time.monotonic() >= waktu_akhir:
            print("\nWaktu pengerjaan sudah habis!")
            break

        print(f"\nSOAL NOMOR {nomor}")
        print(baris["pertanyaan"])

        print(f"A. {baris['opsi_a']}")
        print(f"B. {baris['opsi_b']}")
        print(f"C. {baris['opsi_c']}")
        print(f"D. {baris['opsi_d']}")

        print("\nJawaban sebelumnya:",
              jawaban.get(baris["id_soal"], "Belum dijawab"))

        while True:

            pilihan = input("Jawaban kamu (A/B/C/D/X): ").strip().upper()

            if pilihan in ["A", "B", "C", "D", "X"]:
                break

            print("Pilihan tidak valid. Silakan coba lagi.")

        if pilihan == "X":
            jawaban.pop(baris["id_soal"], None)
        else:
            jawaban[baris["id_soal"]] = pilihan

        # Menyimpan jawaban secara otomatis.
        benar, salah, kosong, nilai = hitung_hasil(
            soal, jawaban
        )

        simpan_jawaban(
            id_pengerjaan,
            paket["id_paket"],
            id_siswa,
            jawaban,
            nilai,
            waktu_mulai
        )

        print("Jawaban berhasil disimpan!")

        # Umpan balik langsung khusus latihan.
        if jenis == "latihan" and paket[
            "umpan_balik"
        ].lower() == "ya":

            if pilihan == baris["kunci"].upper():
                print("Jawaban benar!")
            else:
                print("Jawaban belum tepat.")

        if nomor < len(soal):
            print("\nLanjut ke soal berikutnya.")

    # ======================================
    # SELESAI MENGERJAKAN
    # ======================================

    waktu_selesai = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    benar, salah, kosong, nilai = hitung_hasil(
        soal, jawaban
    )

    simpan_jawaban(
        id_pengerjaan,
        paket["id_paket"],
        id_siswa,
        jawaban,
        nilai,
        waktu_mulai,
        waktu_selesai
    )

    print("\nPengerjaan selesai!")

    tampilkan_hasil(soal, jawaban, paket)


# ==========================================
# 7. MENU UTAMA SISWA
# ==========================================

def menu_siswa():

    siapkan_database()

    print("================================")
    print("      LMS BIMBEL QTA")
    print("       MENU SISWA")
    print("================================")

    id_siswa = input("Masukkan ID siswa: ").strip()
    kelas_siswa = input("Masukkan kelas: ").strip()

    if not id_siswa or not kelas_siswa:
        print("ID dan kelas harus diisi.")
        return

    while True:

        print("\n========== MENU SISWA ==========")
        print("1. Lihat daftar paket soal")
        print("2. Kerjakan soal")
        print("3. Lihat riwayat pengerjaan")
        print("4. Logout")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":

            lihat_paket(kelas_siswa)

        elif pilihan == "2":

            paket = lihat_paket(kelas_siswa)

            if paket is not None:

                try:
                    nomor = int(input(
                        "\nPilih nomor paket soal: "
                    ))

                    if nomor < 1 or nomor > len(paket):
                        print("Nomor paket tidak tersedia.")
                        continue

                    paket_dipilih = paket.iloc[nomor - 1]

                    kerjakan_soal(
                        id_siswa,
                        paket_dipilih
                    )

                except ValueError:
                    print("Masukkan nomor yang benar.")

        elif pilihan == "3":

            data = baca_data("pengerjaan.csv")

            riwayat = data[
                (data["id_siswa"] == id_siswa) &
                (data["waktu_selesai"] != "")
            ]

            if riwayat.empty:
                print("\nBelum ada riwayat pengerjaan.")

            else:
                print("\n========== RIWAYAT ==========")

                paket = baca_data("paket_soal.csv")

                riwayat = riwayat.merge(
                    paket[["id_paket", "judul", "jenis"]],
                    on="id_paket",
                    how="left"
                )

                for _, baris in riwayat.iterrows():

                    print(f"\nJudul: {baris['judul']}")
                    print(f"Jenis: {baris['jenis']}")
                    print(f"Nilai: {baris['skor']}")
                    print(f"Selesai: {baris['waktu_selesai']}")

        elif pilihan == "4":

            print("\nBerhasil logout.")
            break

        else:
            print("Pilihan tidak tersedia.")


# ==========================================
# 8. MENJALANKAN PROGRAM
# ==========================================

if __name__ == "__main__":
    menu_siswa()
