# ==========================================
# SISWA: VOCABULARY GAME (F-14)
# Pilih Indonesia/Inggris, satu ronde 10 kata. Pilih sinonim yang tepat
# (antonim sebagai pengecoh). Benar = 10 poin, skor maksimal 100.
# ==========================================

import random
from datetime import datetime

import pandas as pd

import kosakata
import pengguna
import penyimpanan as db
import util

F_SKOR = "skor_game.csv"
KATA_PER_RONDE = 10
POIN_BENAR = 10


def muat_skor():
    return db.muat(F_SKOR, db.KOLOM_SKOR_GAME)


def kata_tersedia(bahasa):
    """Kata yang punya sinonim dan antonim (agar ada pengecoh)."""
    df = kosakata.muat()
    return df[(df["bahasa"] == bahasa) & (df["sinonim"] != "") & (df["antonim"] != "")]


def peringkat_kelas(bahasa, kelas):
    """Skor terbaik tiap siswa aktif di kelas yang sama, urut dari tertinggi."""
    skor = muat_skor()
    skor = skor[skor["bahasa"] == bahasa].assign(skor=lambda d: pd.to_numeric(d["skor"]))
    terbaik = skor.groupby("id_siswa")["skor"].max().reset_index()
    siswa = pengguna.muat()
    siswa = siswa[(siswa["peran"] == "siswa") & (siswa["status"] == "aktif") & (siswa["kelas"] == kelas)]
    tabel = terbaik.merge(siswa[["id", "nama"]], left_on="id_siswa", right_on="id")
    tabel = tabel.sort_values("skor", ascending=False)
    tabel.insert(0, "Peringkat", tabel["skor"].rank(method="min", ascending=False).astype(int))
    return tabel


def tampilkan_peringkat(id_siswa, bahasa, kelas):
    tabel = peringkat_kelas(bahasa, kelas)
    print(f"\nPeringkat kelas {kelas} - Bahasa {bahasa.capitalize()}:")
    if tabel.empty:
        print("  Belum ada yang bermain.")
        return
    for _, r in tabel.head(5).iterrows():
        tanda = "  <- Anda" if r["id_siswa"] == id_siswa else ""
        print(f"  {r['Peringkat']}. {r['nama']} - {r['skor']:g}{tanda}")
    saya = tabel[tabel["id_siswa"] == id_siswa]
    if not saya.empty and saya.iloc[0]["Peringkat"] > 5:
        print(f"  ...\n  {saya.iloc[0]['Peringkat']}. Anda - {saya.iloc[0]['skor']:g}")


def tampilkan_riwayat(id_siswa, bahasa):
    skor = muat_skor()
    skor = skor[(skor["id_siswa"] == id_siswa) & (skor["bahasa"] == bahasa)]
    if skor.empty:
        print("Belum ada riwayat permainan.")
        return
    angka = pd.to_numeric(skor["skor"])
    print(f"Skor terbaik Anda: {angka.max():g} | Dimainkan: {len(skor)} kali")
    terakhir = skor.sort_values("waktu_main", ascending=False).head(5)
    for _, r in terakhir.iterrows():
        print(f"  {util.tampil_waktu(r['waktu_main'])} - skor {float(r['skor']):g}")


def main_ronde(id_siswa, bahasa):
    kata = kata_tersedia(bahasa)
    if len(kata) < KATA_PER_RONDE:
        print(f"Bank kosakata belum cukup ({len(kata)} dari {KATA_PER_RONDE} kata). "
              "Minta tutor menambah kosakata.")
        return None

    print(f"\n=== VOCABULARY GAME - {bahasa.upper()} ===")
    print("Pilih kata yang merupakan SINONIM. Benar = +10 poin.\n")
    skor = 0
    for nomor, (_, r) in enumerate(kata.sample(n=KATA_PER_RONDE).iterrows(), 1):
        pilihan = [r["sinonim"], r["antonim"]]
        random.shuffle(pilihan)
        print(f"{nomor}/{KATA_PER_RONDE}  Kata: {r['kata'].upper()}")
        print(f"   1. {pilihan[0]}\n   2. {pilihan[1]}")
        while True:
            jawab = input("Pilih (1/2): ").strip()
            if jawab in ("1", "2"):
                break
            print("Ketik 1 atau 2!")
        if pilihan[int(jawab) - 1] == r["sinonim"]:
            skor += POIN_BENAR
            print("Benar! +10\n")
        else:
            print(f"Salah. Sinonimnya: {r['sinonim']}\n")

    semua = muat_skor()
    baris = {"id_skor": db.id_berikut(semua, "id_skor", "G", 4), "id_siswa": id_siswa,
             "bahasa": bahasa, "skor": str(skor),
             "waktu_main": datetime.now().strftime("%Y-%m-%d %H:%M")}
    db.simpan(F_SKOR, db.tambah_baris(semua, baris, db.KOLOM_SKOR_GAME))
    print(f"Ronde selesai! Skor Anda: {skor} dari {KATA_PER_RONDE * POIN_BENAR}")
    return skor


def menu_game(id_siswa, kelas):
    while True:
        print("\n===== VOCABULARY GAME =====")
        print("1. Main - Bahasa Indonesia\n2. Main - Bahasa Inggris\n"
              "3. Peringkat dan riwayat\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan in ("1", "2"):
            bahasa = "indonesia" if pilihan == "1" else "inggris"
            while True:
                if main_ronde(id_siswa, bahasa) is None:
                    break
                tampilkan_riwayat(id_siswa, bahasa)
                tampilkan_peringkat(id_siswa, bahasa, kelas)
                if not util.konfirmasi("\nMain lagi"):
                    break
        elif pilihan == "3":
            bahasa = util.tanya_pilihan("Bahasa", ["indonesia", "inggris"])
            tampilkan_riwayat(id_siswa, bahasa)
            tampilkan_peringkat(id_siswa, bahasa, kelas)
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")
