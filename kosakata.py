# ==========================================
# KELOLA BANK KOSAKATA (F-13)
# Bahasa Indonesia / Inggris, dengan sinonim dan antonim.
# ==========================================

import io

import pandas as pd

import penyimpanan as db
import util

FILE = "kosakata.csv"
BAHASA = ["indonesia", "inggris"]
MAKS_IMPOR = 500
ANTONIM_WAJIB = True    # USULAN: antonim dipakai sebagai pengecoh di Vocabulary Game
MIN_KATA_GAME = 10      # USULAN: satu ronde game butuh 10 kata


def muat():
    return db.muat(FILE, db.KOLOM_KOSAKATA)


def simpan(df):
    db.simpan(FILE, df)


def sudah_ada(df, bahasa, kata):
    return bool(((df["bahasa"] == bahasa) & (df["kata"].str.lower() == kata.lower())).any())


# ---------- CRUD ----------

def tambah():
    print("\n=== TAMBAH KATA ===")
    df = muat()
    bahasa = util.tanya_pilihan("Bahasa", BAHASA)
    kata = util.tanya_teks("Kata", wajib=True)
    if sudah_ada(df, bahasa, kata):
        print("Kata tersebut sudah ada!")
        return
    sinonim = util.tanya_teks("Sinonim", wajib=True)
    antonim = util.tanya_teks("Antonim", wajib=ANTONIM_WAJIB)
    baris = {"id_kata": db.id_berikut(df, "id_kata", "K", 4), "bahasa": bahasa,
             "kata": kata, "sinonim": sinonim, "antonim": antonim}
    simpan(db.tambah_baris(df, baris, db.KOLOM_KOSAKATA))
    print(f"Kata ditambahkan dengan ID {baris['id_kata']}.")


def lihat_cari():
    print("\n=== DAFTAR / CARI KATA ===")
    df = muat()
    bahasa = input("Filter bahasa (indonesia/inggris, Enter = semua): ").strip().lower()
    if bahasa:
        df = df[df["bahasa"] == bahasa]
    kata = input("Cari kata/sinonim/antonim (Enter = semua): ").strip()
    if kata:
        cocok = pd.Series(False, index=df.index)
        for kolom in ["kata", "sinonim", "antonim"]:
            cocok = cocok | df[kolom].str.contains(kata, case=False, regex=False)
        df = df[cocok]
    util.tampil_df(df.sort_values(["bahasa", "kata"]))
    print(f"Total: {len(df)} kata")


def ubah():
    print("\n=== UBAH KATA ===")
    id_kata = util.input_wajib("ID kata: ")
    df = muat()
    cocok = df.index[df["id_kata"] == id_kata]
    if not len(cocok):
        print("Kata tidak ditemukan!")
        return
    i = cocok[0]
    print("(Enter = tetap)")
    bahasa = util.tanya_pilihan("Bahasa", BAHASA, df.at[i, "bahasa"])
    kata = util.tanya_teks("Kata", df.at[i, "kata"], wajib=True)
    ganda = df[(df["id_kata"] != id_kata) & (df["bahasa"] == bahasa)
               & (df["kata"].str.lower() == kata.lower())]
    if not ganda.empty:
        print("Kata tersebut sudah ada!")
        return
    df.at[i, "bahasa"] = bahasa
    df.at[i, "kata"] = kata
    df.at[i, "sinonim"] = util.tanya_teks("Sinonim", df.at[i, "sinonim"], wajib=True)
    df.at[i, "antonim"] = util.tanya_teks("Antonim", df.at[i, "antonim"], wajib=ANTONIM_WAJIB)
    simpan(df)
    print("Kata disimpan.")


def hapus():
    print("\n=== HAPUS KATA ===")
    id_kata = util.input_wajib("ID kata: ")
    df = muat()
    cocok = df.index[df["id_kata"] == id_kata]
    if not len(cocok):
        print("Kata tidak ditemukan!")
        return
    if util.konfirmasi(f'Hapus kata "{df.at[cocok[0], "kata"]}"?'):
        simpan(df.drop(index=cocok[0]))
        print("Kata dihapus.")


# ---------- IMPOR MASSAL: kata;sinonim;antonim;bahasa ----------

def proses_impor(baru):
    """baru: DataFrame berkolom kata, sinonim, antonim, bahasa."""
    if len(baru) > MAKS_IMPOR:
        print(f"Maksimal {MAKS_IMPOR} baris sekali impor! Anda memasukkan {len(baru)} baris.")
        return
    baru = baru.fillna("").apply(lambda kolom: kolom.astype(str).str.strip())
    baru["bahasa"] = baru["bahasa"].str.lower()

    df = muat()
    ada = set(zip(df["bahasa"], df["kata"].str.lower()))
    diterima, dilewati, tidak_valid = [], 0, []

    for nomor, r in enumerate(baru.itertuples(index=False), 1):
        lengkap = r.kata and r.sinonim and (r.antonim or not ANTONIM_WAJIB)
        if r.bahasa not in BAHASA or not lengkap:
            tidak_valid.append(nomor)
        elif (r.bahasa, r.kata.lower()) in ada:
            dilewati += 1
        else:
            ada.add((r.bahasa, r.kata.lower()))
            diterima.append({"bahasa": r.bahasa, "kata": r.kata,
                             "sinonim": r.sinonim, "antonim": r.antonim})

    for baris in diterima:
        baris["id_kata"] = db.id_berikut(df, "id_kata", "K", 4)
        df = db.tambah_baris(df, baris, db.KOLOM_KOSAKATA)
    simpan(df)

    print(f"\nDitambahkan: {len(diterima)} | Dilewati (sudah ada): {dilewati} | "
          f"Tidak valid: {len(tidak_valid)}")
    if tidak_valid:
        print("Baris tidak valid (nomor):", ", ".join(map(str, tidak_valid[:20])),
              "... " if len(tidak_valid) > 20 else "")
        print("Penyebab umum: bahasa bukan indonesia/inggris, atau kata/sinonim/antonim kosong.")


def baca_teks(teks):
    return pd.read_csv(io.StringIO(teks), sep=";", header=None, index_col=False,
                       names=["kata", "sinonim", "antonim", "bahasa"],
                       dtype=str, keep_default_na=False, skip_blank_lines=True)


def impor_massal():
    print("\n=== IMPOR KATA MASSAL ===")
    print("Format tiap baris: kata;sinonim;antonim;bahasa  (maks. 500 baris)")
    print("Contoh: besar;agung;kecil;indonesia")
    print("1. Tempel/ketik baris (kosongkan baris untuk selesai)\n2. Baca dari file\n0. Batal")
    pilihan = input("Pilih: ").strip()
    try:
        if pilihan == "1":
            baris = []
            while True:
                teks = input("> ")
                if not teks.strip():
                    break
                baris.append(teks)
            if not baris:
                print("Tidak ada baris.")
                return
            proses_impor(baca_teks("\n".join(baris)))
        elif pilihan == "2":
            path = util.input_wajib("Path file (.txt/.csv): ")
            with open(path, encoding="utf-8-sig") as f:
                proses_impor(baca_teks(f.read()))
        elif pilihan != "0":
            print("Pilihan tidak valid!")
    except FileNotFoundError:
        print("File tidak ditemukan!")
    except pd.errors.ParserError as galat:
        print("Format baris tidak sesuai:", galat)
    except pd.errors.EmptyDataError:
        print("File kosong.")


def menu_kosakata():
    while True:
        df = muat()
        jumlah = df["bahasa"].value_counts()
        print("\n===== VOCABULARY (BANK KOSAKATA) =====")
        print(f"Indonesia: {jumlah.get('indonesia', 0)} kata | Inggris: {jumlah.get('inggris', 0)} kata "
              f"(game butuh minimal {MIN_KATA_GAME} per bahasa)")
        print("1. Tambah kata\n2. Lihat/cari kata\n3. Ubah kata\n4. Hapus kata\n5. Impor massal\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            tambah()
        elif pilihan == "2":
            lihat_cari()
        elif pilihan == "3":
            ubah()
        elif pilihan == "4":
            hapus()
        elif pilihan == "5":
            impor_massal()
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")