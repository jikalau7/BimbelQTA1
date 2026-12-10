# ==========================================
# REKAP HASIL DAN PERINGKAT (F-10)
# Dibaca dari pengerjaan.csv (ditulis oleh sisi siswa).
# Peringkat tryout hanya tampil untuk admin dan tutor.
# ==========================================

import pandas as pd

import konten
import penilaian
import pengguna
import penyimpanan as db
import util

F_PENGERJAAN = "pengerjaan.csv"


def muat_pengerjaan():
    df = db.muat(F_PENGERJAAN, db.KOLOM_PENGERJAAN)
    df["skor"] = pd.to_numeric(df["skor"], errors="coerce")
    df["percobaan_ke"] = pd.to_numeric(df["percobaan_ke"], errors="coerce")
    return df


# ==========================================
# TRYOUT
# ==========================================

def tabel_tryout(paket, subtes, p, siswa):
    """Peringkat tryout. Skor per subtes mengikuti 'skor_dipakai',
    skor total = rata-rata semua subtes (subtes yang belum dikerjakan = 0)."""
    peserta = p["id_siswa"].unique()
    selesai = p[p["status"] == "selesai"]

    if selesai.empty:
        tabel = pd.DataFrame(0.0, index=peserta, columns=subtes["id_subtes"])
    else:
        kelompok = ["id_siswa", "id_subtes"]
        if paket["skor_dipakai"] == "tertinggi":
            pilih = selesai.groupby(kelompok)["skor"].max()
        else:
            pilih = selesai.sort_values("percobaan_ke").groupby(kelompok)["skor"].last()
        tabel = pilih.unstack("id_subtes").reindex(
            index=peserta, columns=subtes["id_subtes"]).fillna(0)

    nama_subtes = list(subtes["nama"])
    tabel.columns = nama_subtes
    tabel["Total"] = tabel.mean(axis=1)
    tabel.index.name = "id"
    tabel = tabel.reset_index().merge(siswa[["id", "nama", "kelas"]], on="id", how="left")
    tabel = tabel.sort_values("Total", ascending=False)
    tabel.insert(0, "Peringkat", tabel["Total"].rank(method="min", ascending=False).astype(int))
    return tabel[["Peringkat", "nama", "kelas"] + nama_subtes + ["Total"]].round(2)


def rekap_tryout(paket, p, siswa):
    subtes = konten.subtes_paket(paket["id_paket"])
    if p.empty or subtes.empty:
        print("Belum ada pengerjaan untuk tryout ini.")
        return
    tabel = tabel_tryout(paket, subtes, p, siswa)
    print(f"\nPeserta   : {len(tabel)}")
    print(f"Rata-rata : {tabel['Total'].mean():.2f}")
    print(f"Tertinggi : {tabel['Total'].max():.2f}")
    print(f"Terendah  : {tabel['Total'].min():.2f}")
    print(f"(Skor total = rata-rata skor semua subtes; skor yang dipakai: {paket['skor_dipakai']})\n")
    util.tampil_df(tabel)


# ==========================================
# LATIHAN
# ==========================================

def statistik_soal(soal, selesai):
    """Per soal: jumlah yang menjawab, jumlah yang tepat, tingkat benar."""
    kamus = soal.set_index("id_soal")
    catatan = []
    for teks in selesai["jawaban"]:
        for id_soal, jawab in penilaian.baca_json(teks, {}).items():
            if id_soal not in kamus.index:
                continue
            s = kamus.loc[id_soal]
            _, status = penilaian.nilai_soal(
                s["tipe"], penilaian.baca_json(s["kunci"], []), jawab, s["poin"])
            catatan.append({"id_soal": id_soal, "dijawab": status != "kosong",
                            "tepat": status == "benar"})

    if catatan:
        hitung = pd.DataFrame(catatan).groupby("id_soal").agg(
            Dijawab=("dijawab", "sum"), Tepat=("tepat", "sum")).reset_index()
    else:
        hitung = pd.DataFrame(columns=["id_soal", "Dijawab", "Tepat"])

    hasil = soal[["id_soal", "urutan", "tipe"]].merge(hitung, on="id_soal", how="left")
    hasil[["Dijawab", "Tepat"]] = hasil[["Dijawab", "Tepat"]].fillna(0).astype(int)
    hasil["Tingkat benar"] = [
        f"{t / d * 100:.0f}%" if d else "-" for t, d in zip(hasil["Tepat"], hasil["Dijawab"])]
    hasil["Soal"] = ["No. " + n + " (" + konten.NAMA_TIPE[t] + ")"
                     for n, t in zip(hasil["urutan"], hasil["tipe"])]
    return hasil[["Soal", "Dijawab", "Tepat", "Tingkat benar"]]


def rekap_latihan(paket, p, siswa):
    selesai = p[p["status"] == "selesai"]
    print(f"\nSiswa             : {p['id_siswa'].nunique()}")
    print(f"Pengerjaan selesai: {len(selesai)}")
    print(f"Sedang berjalan   : {(p['status'] == 'berjalan').sum()}")
    if selesai.empty:
        print("Belum ada pengerjaan yang selesai.")
        return
    print(f"Rata-rata skor    : {selesai['skor'].mean():.2f}")

    per_siswa = selesai.groupby("id_siswa").agg(
        Skor=("skor", "max"), Percobaan=("percobaan_ke", "count")).reset_index()
    per_siswa = per_siswa.merge(siswa[["id", "nama", "kelas"]],
                                left_on="id_siswa", right_on="id", how="left")
    per_siswa = per_siswa.sort_values("Skor", ascending=False)
    per_siswa.insert(0, "Peringkat", per_siswa["Skor"].rank(method="min", ascending=False).astype(int))
    print("\nPeringkat (skor tertinggi tiap siswa):")
    util.tampil_df(per_siswa.round(2), ["Peringkat", "nama", "kelas", "Skor", "Percobaan"])

    print("\nStatistik per soal:")
    util.tampil_df(statistik_soal(konten.soal_paket(paket["id_paket"]), selesai))


# ==========================================
# MENU
# ==========================================

def menu_rekap(id_pengguna, peran):
    while True:
        print("\n===== HASIL DAN PERINGKAT =====")
        print("1. Hasil tryout\n2. Hasil latihan\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            return
        if pilihan not in ("1", "2"):
            print("Pilihan tidak valid!")
            continue

        jenis = "tryout" if pilihan == "1" else "latihan"
        paket = konten.muat_paket()
        paket = paket[(paket["jenis"] == jenis) & (~paket["status"].isin(["draf", "siap"]))]
        if peran != "admin":
            paket = paket[paket["id_pembuat"] == id_pengguna]
        util.tampil_df(paket, ["id_paket", "judul", "kelas_target", "status"])
        if paket.empty:
            continue

        id_paket = input("Masukkan ID untuk melihat hasil (Enter = kembali): ").strip()
        if not id_paket:
            continue
        cocok = paket[paket["id_paket"] == id_paket]
        if cocok.empty:
            print("ID tidak ada di daftar!")
            continue

        pg = muat_pengerjaan()
        p = pg[pg["id_paket"] == id_paket]
        siswa = pengguna.muat()
        siswa = siswa[siswa["peran"] == "siswa"]
        print(f"\n===== HASIL: {cocok.iloc[0]['judul']} =====")
        if jenis == "tryout":
            rekap_tryout(cocok.iloc[0], p, siswa)
        elif p.empty:
            print("Belum ada pengerjaan untuk latihan ini.")
        else:
            rekap_latihan(cocok.iloc[0], p, siswa)