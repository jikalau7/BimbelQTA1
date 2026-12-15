# ==========================================
# KELOLA ABSENSI (F-11)
# Sesi absensi dengan kode yang berlaku 5 menit dan dapat dibuat ulang.
# (QR tidak tersedia di CLI, jadi siswa memasukkan kode.)
# ==========================================

import secrets
from datetime import datetime, timedelta

import pandas as pd

import pengguna
import penyimpanan as db
import util

F_SESI = "sesi_absensi.csv"
F_KEHADIRAN = "kehadiran.csv"
ALFABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # tanpa O/0/I/1 agar tidak membingungkan
MASA_KODE_MENIT = 5
FORMAT_DETIK = "%Y-%m-%d %H:%M:%S"


def sekarang(): # kembalikan waktu sekarang dalam format detik
    return datetime.now().strftime(FORMAT_DETIK)


def muat_sesi():
    return db.muat(F_SESI, db.KOLOM_SESI)


def muat_kehadiran():
    return db.muat(F_KEHADIRAN, db.KOLOM_KEHADIRAN)


def kode_baru():
    return "".join(secrets.choice(ALFABET) for _ in range(6))


def kedaluwarsa_baru():
    return (datetime.now() + timedelta(minutes=MASA_KODE_MENIT)).strftime(FORMAT_DETIK)


def kode_berlaku(sesi): # kode masih berlaku dan sesi aktif
    return sesi["status"] == "aktif" and sesi["kedaluwarsa"] > sekarang()


def sisa_waktu(sesi):
    sisa = datetime.strptime(sesi["kedaluwarsa"], FORMAT_DETIK) - datetime.now()
    detik = max(0, int(sisa.total_seconds()))
    return f"{detik // 60} menit {detik % 60} detik"


# ---------- dipakai juga oleh sisi siswa nanti ----------

def cari_sesi_dari_kode(kode):
    """Sesi aktif dengan kode yang masih berlaku, atau None."""
    sesi = muat_sesi()
    cocok = sesi[sesi["kode"].str.upper() == kode.strip().upper()] # cocokkan kode tanpa peduli huruf besar/kecil
    if cocok.empty or not kode_berlaku(cocok.iloc[0]): # kode tidak berlaku atau sesi sudah ditutup
        return None
    return cocok.iloc[0] 


def catat_kehadiran(id_sesi, id_siswa, perangkat):
    """Simpan kehadiran. Mengembalikan (berhasil, pesan)."""
    kehadiran = muat_kehadiran()
    sudah = (kehadiran["id_sesi"] == id_sesi) & (kehadiran["id_siswa"] == id_siswa)
    if sudah.any():
        return False, "Siswa sudah tercatat hadir pada sesi ini." #waktu input id siswa di absen manual, jika sudah tercatat hadir maka tidak bisa diinput lagi
    baris = {"id_kehadiran": db.id_berikut(kehadiran, "id_kehadiran", "H", 4),
             "id_sesi": id_sesi, "id_siswa": id_siswa,
             "waktu_hadir": sekarang(), "perangkat": perangkat}
    db.simpan(F_KEHADIRAN, db.tambah_baris(kehadiran, baris, db.KOLOM_KEHADIRAN))
    return True, "Kehadiran tercatat."


def merge_sort_kehadiran(hasil): # urutin hasil berdasarkan jumlah hadir terbanyak
    """Urutkan rekap kehadiran dari jumlah hadir terbanyak."""
    jumlah_hadir = hasil["Hadir"].tolist()

    def urutkan(indeks):
        if len(indeks) <= 1:
            return indeks

        tengah = len(indeks) // 2
        kiri = urutkan(indeks[:tengah])
        kanan = urutkan(indeks[tengah:])
        gabungan = []
        i = j = 0

        while i < len(kiri) and j < len(kanan):
            if jumlah_hadir[kiri[i]] >= jumlah_hadir[kanan[j]]:
                gabungan.append(kiri[i])
                i += 1
            else:
                gabungan.append(kanan[j])
                j += 1

        return gabungan + kiri[i:] + kanan[j:]

    return hasil.iloc[urutkan(list(range(len(hasil))))]


def hitung_kehadiran(kelas, mapel=""):
    """Kehadiran 30 hari terakhir per siswa aktif di satu kelas atau semua kelas.
    Pembagi = jumlah sesi terpilih yang punya minimal satu kehadiran."""
    sesi, kehadiran = muat_sesi(), muat_kehadiran()
    batas = (datetime.now() - timedelta(days=30)).strftime(FORMAT_DETIK)
    mask_sesi = ((sesi["dibuat"] >= batas)
                 & sesi["id_sesi"].isin(kehadiran["id_sesi"]))
    if kelas:
        mask_sesi &= sesi["kelas_target"] == kelas
    sesi = sesi[mask_sesi]
    if mapel:
        sesi = sesi[sesi["mata_pelajaran"].str.lower() == mapel.lower()]

    siswa = pengguna.muat()
    mask_siswa = (siswa["peran"] == "siswa") & (siswa["status"] == "aktif")
    if kelas:
        mask_siswa &= siswa["kelas"] == kelas
    siswa = siswa[mask_siswa]
    hadir = kehadiran[kehadiran["id_sesi"].isin(sesi["id_sesi"])].groupby("id_siswa").size()

    hasil = siswa[["id", "nama"]].copy()
    hasil["Hadir"] = hasil["id"].map(hadir).fillna(0).astype(int)
    hasil["Sesi"] = len(sesi)
    hasil["Persen"] = [f"{h / len(sesi) * 100:.0f}%" if len(sesi) else "-" for h in hasil["Hadir"]]
    return merge_sort_kehadiran(hasil)


# ==========================================
# SESI
# ==========================================

def buat_sesi(id_pengguna):
    print("\n=== MULAI SESI ABSENSI ===")
    mapel = util.tanya_teks("Mata pelajaran", wajib=True)
    topik = util.tanya_teks("Topik (opsional)")
    durasi = util.tanya_angka("Durasi pertemuan, menit (opsional, hanya keterangan)", minimal=1)
    kelas = util.tanya_kelas("Kelas target (4-12)")

    sesi = muat_sesi()
    baris = {"id_sesi": db.id_berikut(sesi, "id_sesi", "SE", 4), "id_pembuat": id_pengguna,
             "mata_pelajaran": mapel, "topik": topik, "durasi_pertemuan": durasi,
             "kelas_target": kelas, "kode": kode_baru(), "kedaluwarsa": kedaluwarsa_baru(),
             "status": "aktif", "dibuat": sekarang()}
    db.simpan(F_SESI, db.tambah_baris(sesi, baris, db.KOLOM_SESI))
    print(f"Sesi dibuat dengan ID {baris['id_sesi']}.")
    return baris["id_sesi"]


def tampilkan_sesi(s):
    print(f"\n===== SESI {s['id_sesi']}: {s['mata_pelajaran']} (Kelas {s['kelas_target']}) =====")
    print("Topik   :", s["topik"] or "-", "| Durasi:", (s["durasi_pertemuan"] + " menit") if s["durasi_pertemuan"] else "-")
    print("Dibuat  :", util.tampil_waktu(s["dibuat"]), "| Status:", s["status"])
    if kode_berlaku(s):
        print(f"KODE ABSEN: {s['kode']}   (berlaku {sisa_waktu(s)} lagi)")
    elif s["status"] == "aktif":
        print("Kode sudah kedaluwarsa. Pilih menu 1 untuk membuat kode baru.")
    else:
        print("Sesi sudah ditutup.")


def tabel_hadir(id_sesi):
    kehadiran = muat_kehadiran()
    hadir = kehadiran[kehadiran["id_sesi"] == id_sesi]
    siswa = pengguna.muat()[["id", "nama", "kelas"]]
    hadir = hadir.merge(siswa, left_on="id_siswa", right_on="id", how="left")
    hadir["jam"] = hadir["waktu_hadir"].str[11:16]
    return hadir.sort_values("waktu_hadir")


def detail_sesi(id_sesi):
    while True:
        sesi = muat_sesi()
        cocok = sesi.index[sesi["id_sesi"] == id_sesi]
        if not len(cocok):
            print("Sesi tidak ditemukan.")
            return
        i = cocok[0]
        s = sesi.loc[i]
        tampilkan_sesi(s)

        hadir = tabel_hadir(id_sesi)
        print(f"\nSiswa hadir ({len(hadir)}):")
        util.tampil_df(hadir, ["id_siswa", "nama", "kelas", "jam", "perangkat"])

        print("\n1. Buat ulang kode\n2. Tambah kehadiran manual\n3. Batalkan kehadiran siswa\n"
              "4. Tutup sesi\n5. Hapus sesi\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            return
        elif pilihan == "1":
            if s["status"] != "aktif":
                print("Sesi sudah ditutup.")
                continue
            sesi.at[i, "kode"] = kode_baru()
            sesi.at[i, "kedaluwarsa"] = kedaluwarsa_baru()
            db.simpan(F_SESI, sesi)
            print("Kode baru dibuat.")
        elif pilihan == "2":
            id_siswa = util.input_wajib("ID siswa: ")
            siswa = pengguna.muat()
            j = pengguna.cari_indeks(siswa, id_siswa, "siswa")
            if j is None:
                print("Siswa tidak ditemukan!")
            elif siswa.at[j, "status"] != "aktif" or siswa.at[j, "kelas"] != s["kelas_target"]:
                print(f"Siswa harus aktif dan berada di kelas {s['kelas_target']}!")
            else:
                print(catat_kehadiran(id_sesi, id_siswa, "manual")[1])
        elif pilihan == "3":
            id_siswa = util.input_wajib("ID siswa yang dibatalkan: ")
            kehadiran = muat_kehadiran()
            mask = (kehadiran["id_sesi"] == id_sesi) & (kehadiran["id_siswa"] == id_siswa)
            if not mask.any():
                print("Siswa tersebut tidak tercatat hadir di sesi ini!")
            elif util.konfirmasi("Batalkan kehadiran siswa ini?"):
                db.simpan(F_KEHADIRAN, kehadiran[~mask])
                print("Kehadiran dibatalkan.")
        elif pilihan == "4":
            if s["status"] != "aktif":
                print("Sesi sudah ditutup.")
            elif util.konfirmasi("Tutup sesi? Kode tidak berlaku lagi."):
                sesi.at[i, "status"] = "ditutup"
                sesi.at[i, "kedaluwarsa"] = sekarang()
                db.simpan(F_SESI, sesi)
                print("Sesi ditutup.")
        elif pilihan == "5":
            if util.konfirmasi("Hapus sesi beserta seluruh data kehadirannya?"):
                db.simpan(F_SESI, sesi.drop(index=i))
                kehadiran = muat_kehadiran()
                db.simpan(F_KEHADIRAN, kehadiran[kehadiran["id_sesi"] != id_sesi])
                print("Sesi dihapus.")
                return
        else:
            print("Pilihan tidak valid!")


def daftar_sesi(id_pengguna, peran): # muncul setelah pilih menu 2 di menu_absensi, bisa untuk tutor dan admin
    sesi = muat_sesi()
    if peran != "admin": # tutor hanya bisa lihat sesi yang dibuatnya sendiri
        sesi = sesi[sesi["id_pembuat"] == id_pengguna]
    status = input("Filter status (aktif/ditutup, Enter = semua): ").strip().lower()
    if status:
        sesi = sesi[sesi["status"] == status]
    kelas = input("Filter kelas (Enter = semua): ").strip()
    if kelas:
        sesi = sesi[sesi["kelas_target"] == kelas]
    kata = input("Cari mata pelajaran/topik (Enter = semua): ").strip()
    if kata:
        sesi = sesi[sesi["mata_pelajaran"].str.contains(kata, case=False, regex=False)
                    | sesi["topik"].str.contains(kata, case=False, regex=False)]

    jumlah = muat_kehadiran()["id_sesi"].value_counts()
    sesi = sesi.assign(hadir=sesi["id_sesi"].map(jumlah).fillna(0).astype(int),
                       tanggal=sesi["dibuat"].map(util.tampil_waktu))
    util.tampil_df(sesi.sort_values("dibuat", ascending=False),
                   ["id_sesi", "tanggal", "mata_pelajaran", "kelas_target", "status", "hadir"])
    return sesi


def rekap_kehadiran():
    print("\n=== REKAP KEHADIRAN SISWA (30 HARI TERAKHIR) ===")
    kelas = util.input_kelas("Kelas (4-12, Enter = semua kelas): ", semua=True)
    mapel = input("Filter mata pelajaran (Enter = semua): ").strip()
    hasil = hitung_kehadiran(kelas, mapel)
    cakupan = f"kelas {kelas}" if kelas else "semua kelas"
    print(f"(Persen = hadir dibagi jumlah sesi {cakupan} yang punya minimal satu kehadiran)")
    util.tampil_df(hasil, ["id", "nama", "Hadir", "Sesi", "Persen"])


def menu_absensi(id_pengguna, peran):
    while True:
        print("\n===== ABSENSI =====")
        print("1. Mulai sesi baru\n2. Daftar sesi dan buka detail\n3. Rekap kehadiran siswa\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            detail_sesi(buat_sesi(id_pengguna))
        elif pilihan == "2":
            sesi = daftar_sesi(id_pengguna, peran)
            if not sesi.empty: # ada sesi yang ditampilkan, minta ID untuk buka detail
                id_sesi = input("Masukkan ID sesi (Enter = kembali): ").strip()
                if id_sesi in set(sesi["id_sesi"]):
                    detail_sesi(id_sesi)
                elif id_sesi: # user memasukkan ID tapi tidak ada di daftar
                    print("ID tidak ada di daftar!")
        elif pilihan == "3":
            rekap_kehadiran()
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")