# ==========================================
# DASHBOARD TUTOR DAN SISWA (F-02)
# ==========================================

from datetime import datetime, timedelta

import pandas as pd

import absensi
import absensi_siswa
import game_siswa
import konten
import tryout_siswa as ts

NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
              "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def bulan_terakhir(jumlah=6):
    """Daftar 'YYYY-MM' dari yang tertua sampai bulan ini."""
    sekarang = datetime.now()
    hasil = []
    for mundur in range(jumlah - 1, -1, -1):
        indeks = sekarang.year * 12 + (sekarang.month - 1) - mundur
        hasil.append(f"{indeks // 12}-{indeks % 12 + 1:02d}")
    return hasil


def grafik_tryout_per_bulan(tryout):
    """Grafik batang teks: jumlah tryout yang dibuat per bulan (6 bulan terakhir)."""
    # tryout lama belum punya 'dibuat' -> pakai waktu buka bila ada
    tanggal = tryout["dibuat"].where(tryout["dibuat"] != "", tryout["waktu_buka"])
    hitung = tanggal.str[:7].value_counts()
    print("\nTryout yang dibuat per bulan:")
    for bulan in bulan_terakhir():
        jumlah = int(hitung.get(bulan, 0))
        label = f"{NAMA_BULAN[int(bulan[5:]) - 1]} {bulan[:4]}"
        print(f"  {label} | {'#' * jumlah} {jumlah}")


def dashboard_tutor(id_tutor):
    paket = konten.muat_paket()
    saya = paket[paket["id_pembuat"] == id_tutor]
    tryout = saya[saya["jenis"] == "tryout"]
    latihan = saya[saya["jenis"] == "latihan"]
    soal = konten.muat_soal()
    sesi = absensi.muat_sesi()
    sesi = sesi[sesi["id_pembuat"] == id_tutor]
    pg = ts.muat()
    batas = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    mine = pg[pg["id_paket"].isin(saya["id_paket"]) & (pg["status"] == "selesai")
              & (pg["waktu_selesai"] >= batas)]

    print("\n===== DASHBOARD TUTOR =====")
    print(f"Tryout saya    : {len(tryout)} (terbit {(tryout['status'] == 'terbit').sum()}, "
          f"draf {(tryout['status'] == 'draf').sum()}, ditutup {(tryout['status'] == 'ditutup').sum()})")
    print(f"Latihan saya   : {len(latihan)} ({(latihan['status'] == 'terbit').sum()} terbit)")
    print(f"Total soal     : {soal['id_paket'].isin(saya['id_paket']).sum()}")
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    print(f"Sesi absensi   : {len(sesi)} ({sesi['dibuat'].str.startswith(hari_ini).sum()} hari ini)")
    unik = ["id_paket", "id_siswa", "percobaan_ke"]
    print(f"Pengerjaan siswa pada konten saya (30 hari): {len(mine.drop_duplicates(unik))}")
    grafik_tryout_per_bulan(tryout)


def dashboard_siswa(id_siswa, kelas):
    paket = konten.muat_paket()
    paket = paket[(paket["kelas_target"] == kelas)]
    pg = ts.muat()
    pg = pg[pg["id_siswa"] == id_siswa]
    judul = dict(zip(paket["id_paket"], paket["judul"]))

    tryout = paket[(paket["jenis"] == "tryout") & (paket["status"] == "terbit")]
    latihan = paket[(paket["jenis"] == "latihan") & (paket["status"] == "terbit")]
    print(f"\n===== DASHBOARD SISWA (Kelas {kelas}) =====")
    print(f"Tryout dibuka   : {len(tryout)}")
    print(f"Latihan tersedia: {len(latihan)} "
          f"({pg[(pg['id_subtes'] == '') & (pg['status'] == 'selesai')]['id_paket'].nunique()} pernah dikerjakan)")

    hadir, sesi, persen = absensi_siswa.ringkasan(id_siswa, kelas)
    print(f"Kehadiran 30 hari: Hadir {hadir} dari {sesi} sesi ({persen})")

    for bahasa in ("indonesia", "inggris"):
        skor = game_siswa.muat_skor()
        skor = skor[(skor["id_siswa"] == id_siswa) & (skor["bahasa"] == bahasa)]
        if not skor.empty:
            print(f"Skor terbaik game {bahasa.capitalize()}: {pd.to_numeric(skor['skor']).max():g}")

    berjalan = pg[pg["status"] == "berjalan"]
    if not berjalan.empty:
        print("\nSedang berjalan (lanjutkan segera):")
        for _, r in berjalan.iterrows():
            jenis = "Latihan" if r["id_subtes"] == "" else "Tryout"
            print(f"  - {jenis}: {judul.get(r['id_paket'], r['id_paket'])}")
