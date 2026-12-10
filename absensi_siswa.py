# ==========================================
# SISWA: ABSENSI (F-12)
# Siswa memasukkan kode dari tutor, lalu melihat persentase dan riwayat kehadiran.
# ==========================================

import platform

import absensi
import penyimpanan as db
import util


def perangkat():
    """Penanda perangkat yang dipakai absen (dicatat di detail sesi)."""
    return f"CLI {platform.system()} ({platform.node()})"


def absen(id_siswa, kelas):
    print("\n=== ABSEN DENGAN KODE ===")
    while True:
        kode = input("Masukkan kode absensi (Enter = batal): ").strip()
        if not kode:
            return
        sesi = absensi.cari_sesi_dari_kode(kode)
        if sesi is None:
            print("Kode salah atau sudah kedaluwarsa. Minta kode terbaru dari tutor.")
            continue
        if sesi["kelas_target"] != kelas:
            print(f"Kode ini untuk kelas {sesi['kelas_target']}, bukan kelas Anda.")
            continue
        berhasil, pesan = absensi.catat_kehadiran(sesi["id_sesi"], id_siswa, perangkat())
        print(pesan)
        if berhasil:
            print(f"{sesi['mata_pelajaran']}" + (f" - {sesi['topik']}" if sesi["topik"] else ""))
        return


def ringkasan(id_siswa, kelas, mapel=""):
    """(hadir, sesi, persen_teks) untuk 30 hari terakhir."""
    tabel = absensi.hitung_kehadiran(kelas, mapel)
    baris = tabel[tabel["id"] == id_siswa]
    if baris.empty:
        return 0, 0, "-"
    b = baris.iloc[0]
    return b["Hadir"], b["Sesi"], b["Persen"]


def riwayat(id_siswa, kelas):
    print("\n=== RIWAYAT KEHADIRAN ===")
    mapel = input("Filter mata pelajaran (Enter = semua): ").strip()
    hadir, sesi, persen = ringkasan(id_siswa, kelas, mapel)
    print(f"30 hari terakhir: Hadir {hadir} dari {sesi} sesi ({persen})")

    kehadiran = absensi.muat_kehadiran()
    kehadiran = kehadiran[kehadiran["id_siswa"] == id_siswa]
    data = kehadiran.merge(absensi.muat_sesi(), on="id_sesi", how="left")
    if mapel:
        data = data[data["mata_pelajaran"].str.lower() == mapel.lower()]
    data = data.sort_values("waktu_hadir", ascending=False)
    data = data.assign(Tanggal=data["waktu_hadir"].str[:16].map(util.tampil_waktu))
    util.tampil_df(data.rename(columns={"mata_pelajaran": "Mapel", "topik": "Topik"}),
                   ["Tanggal", "Mapel", "Topik"])


def menu_absensi_siswa(id_siswa, kelas):
    while True:
        hadir, sesi, persen = ringkasan(id_siswa, kelas)
        print("\n===== ABSENSI =====")
        print(f"Kehadiran 30 hari terakhir: Hadir {hadir} dari {sesi} sesi ({persen})")
        print("1. Absen dengan kode\n2. Riwayat kehadiran\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            absen(id_siswa, kelas)
        elif pilihan == "2":
            riwayat(id_siswa, kelas)
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")
