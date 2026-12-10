# ==========================================
# KELOLA TRYOUT DAN LATIHAN SOAL (F-05, F-06)
# Dipakai admin (semua konten) dan nanti tutor (hanya miliknya).
# ==========================================

import json
from datetime import datetime

import pandas as pd

import penyimpanan as db
import util

F_PAKET = "paket_soal.csv"
F_SUBTES = "subtes.csv"
F_SOAL = "soal.csv"

NAMA_JENIS = {"tryout": "Tryout", "latihan": "Latihan Soal"}
NAMA_TIPE = {"pilihan_ganda": "Pilihan ganda",
             "pilihan_jamak": "Pilihan jamak (MCMA)",
             "tabel_bs": "Tabel Benar/Salah"}
PILIHAN_TIPE = {"1": "pilihan_ganda", "2": "pilihan_jamak", "3": "tabel_bs"}
HURUF = "ABCDEFGH"


# ==========================================
# AKSES DATA
# ==========================================

def sekarang():
    return datetime.now().strftime(util.FORMAT_SIMPAN)


def muat_paket():
    """Muat paket soal dan perbarui status otomatis:
    siap -> terbit saat waktu buka tiba, terbit -> ditutup saat waktu tutup lewat."""
    df = db.muat(F_PAKET, db.KOLOM_PAKET)
    now = sekarang()
    buka = (df["status"] == "siap") & (df["waktu_buka"] != "") & (df["waktu_buka"] <= now)
    df.loc[buka, "status"] = "terbit"
    tutup = (df["status"] == "terbit") & (df["waktu_tutup"] != "") & (df["waktu_tutup"] <= now)
    df.loc[tutup, "status"] = "ditutup"
    if buka.any() or tutup.any():
        db.simpan(F_PAKET, df)
    return df


def muat_subtes():
    return db.muat(F_SUBTES, db.KOLOM_SUBTES)


def muat_soal():
    return db.muat(F_SOAL, db.KOLOM_SOAL)


def urut(df):
    """Urutkan menurut kolom 'urutan' (disimpan sebagai teks, jadi diubah ke angka dulu)."""
    return df.assign(_u=df["urutan"].astype(int)).sort_values("_u").drop(columns="_u")


def nomori_ulang(df, mask):
    """Rapikan nomor urutan 1..n untuk baris yang cocok dengan mask."""
    idx = urut(df[mask]).index
    df.loc[idx, "urutan"] = [str(n) for n in range(1, len(idx) + 1)]


def ambil_paket(id_paket):
    paket = muat_paket()
    cocok = paket.index[paket["id_paket"] == id_paket]
    return (paket, cocok[0]) if len(cocok) else (paket, None)


def soal_paket(id_paket, id_subtes=None):
    soal = muat_soal()
    mask = soal["id_paket"] == id_paket
    if id_subtes is not None:
        mask = mask & (soal["id_subtes"] == id_subtes)
    return urut(soal[mask])


def subtes_paket(id_paket):
    sub = muat_subtes()
    return urut(sub[sub["id_paket"] == id_paket])


def kunci_teks(s):
    kunci = json.loads(s["kunci"]) if s["kunci"] else []
    if s["tipe"] == "tabel_bs":
        return ", ".join(f"{n}:{k[0]}" for n, k in enumerate(kunci, 1))
    return ",".join(kunci) if kunci else "(belum ada)"


# ==========================================
# PENGATURAN PAKET
# ==========================================

def tanya_pengaturan(jenis, peran, lama=None):
    """Tanyakan pengaturan. 'lama' berisi nilai saat ini (mode ubah)."""
    L = lama if lama is not None else {}
    g = lambda kunci, awal="": L.get(kunci, awal)
    h = {}
    print("(Enter = tetap/kosong, ketik - untuk mengosongkan isian opsional)")

    h["judul"] = util.tanya_teks("Judul", g("judul"), wajib=True)
    h["kelas_target"] = util.tanya_kelas("Kelas target (4-12)", g("kelas_target"))

    if jenis == "tryout":
        h["deskripsi"] = util.tanya_teks("Deskripsi (opsional)", g("deskripsi"))
        h["tanggal_pelaksanaan"] = util.tanya_tanggal(
            "Tanggal pelaksanaan (opsional, DD-MM-YYYY)", g("tanggal_pelaksanaan"))
        h["waktu_buka"] = util.tanya_waktu(
            "Buka (WIB, DD-MM-YYYY JJ:MM; kosongkan bila dibuka manual)", g("waktu_buka"))
        h["waktu_tutup"] = util.tanya_waktu(
            "Tutup (WIB, DD-MM-YYYY JJ:MM; opsional)", g("waktu_tutup"))
        h["percobaan_maks"] = util.tanya_angka(
            "Percobaan maksimal", g("percobaan_maks", "1"), minimal=1)
        h["skor_dipakai"] = util.tanya_pilihan(
            "Skor yang dipakai", ["terakhir", "tertinggi"], g("skor_dipakai", "terakhir"))
        h["boleh_pembahasan"] = util.tanya_yatidak(
            "Boleh melihat pembahasan setelah selesai?", g("boleh_pembahasan", "ya"))
        if h["boleh_pembahasan"] == "ya":
            h["waktu_buka_pembahasan"] = util.tanya_pilihan(
                "Kunci & pembahasan dibuka (setelah_ditutup agar kunci tidak menyebar)",
                ["setelah_ditutup", "setelah_selesai"],
                g("waktu_buka_pembahasan", "setelah_ditutup"))
        else:
            h["waktu_buka_pembahasan"] = ""
        if peran == "admin":   # SKPL F-05: hanya admin yang boleh mengubah
            h["tampil_skor"] = util.tanya_yatidak(
                "Tampilkan skor ke siswa?", g("tampil_skor", "ya"))
        else:
            h["tampil_skor"] = g("tampil_skor", "ya")
        if h["waktu_buka"] and h["waktu_tutup"] and h["waktu_tutup"] <= h["waktu_buka"]:
            print("Waktu tutup harus setelah waktu buka!")
            return None
    else:
        h["batas_waktu"] = util.tanya_angka(
            "Batas waktu (menit, kosongkan bila tanpa batas)", g("batas_waktu"), minimal=1)
        if h["batas_waktu"]:
            h["perilaku_timer"] = util.tanya_pilihan(
                "Perilaku timer (terus = tetap berjalan walau siswa keluar)",
                ["terus", "berhenti"], g("perilaku_timer", "terus"))
        else:
            h["perilaku_timer"] = ""
        h["umpan_balik_langsung"] = util.tanya_yatidak(
            "Umpan balik langsung (benar/salah tiap soal)?", g("umpan_balik_langsung", "ya"))
        h["acak_soal"] = util.tanya_yatidak("Acak urutan soal?", g("acak_soal", "tidak"))
    return h


def buat(jenis, id_pengguna, peran):
    print(f"\n=== BUAT {NAMA_JENIS[jenis].upper()} ===")
    h = tanya_pengaturan(jenis, peran)
    if h is None:
        return None
    paket = muat_paket()
    baris = {k: "" for k in db.KOLOM_PAKET}
    baris.update(h)
    baris.update({"id_paket": db.id_berikut(paket, "id_paket", "P"),
                  "jenis": jenis, "id_pembuat": id_pengguna, "status": "draf",
                  "dibuat": sekarang()})
    db.simpan(F_PAKET, db.tambah_baris(paket, baris, db.KOLOM_PAKET))
    print(f"{NAMA_JENIS[jenis]} dibuat dengan ID {baris['id_paket']} (status: draf).")
    return baris["id_paket"]


def ubah_pengaturan(id_paket, peran):
    paket, i = ambil_paket(id_paket)
    p = paket.loc[i]
    if p["status"] == "arsip":
        print("Konten yang diarsipkan tidak dapat diubah.")
        return
    print("\n=== UBAH PENGATURAN ===")
    h = tanya_pengaturan(p["jenis"], peran, lama=p.to_dict())
    if h is None:
        return
    for kolom, nilai in h.items():
        paket.at[i, kolom] = nilai
    db.simpan(F_PAKET, paket)
    print("Pengaturan disimpan.")


# ==========================================
# KELENGKAPAN, PUBLIKASI, ARSIP
# ==========================================

def cek_kelengkapan(id_paket):
    """Daftar masalah yang menghalangi publikasi (kosong = lengkap)."""
    paket, i = ambil_paket(id_paket)
    p = paket.loc[i]
    soal = soal_paket(id_paket)
    masalah = []
    if p["jenis"] == "tryout":
        sub = subtes_paket(id_paket)
        if sub.empty:
            masalah.append("Belum ada subtes.")
        for _, s in sub.iterrows():
            if soal[soal["id_subtes"] == s["id_subtes"]].empty:
                masalah.append(f'Subtes "{s["nama"]}" belum punya soal.')
    elif soal.empty:
        masalah.append("Belum ada soal.")
    tanpa_kunci = soal[soal["kunci"].isin(["", "[]"])]
    if not tanpa_kunci.empty:
        masalah.append(f"{len(tanpa_kunci)} soal belum punya kunci.")
    return masalah


def ganti_status(id_paket, status_baru, **perubahan):
    paket, i = ambil_paket(id_paket)
    paket.at[i, "status"] = status_baru
    for kolom, nilai in perubahan.items():
        paket.at[i, kolom] = nilai
    db.simpan(F_PAKET, paket)


def publikasikan(id_paket):
    paket, i = ambil_paket(id_paket)
    p = paket.loc[i]
    if p["status"] != "draf":
        print("Hanya konten berstatus draf yang dapat dipublikasikan.")
        return
    masalah = cek_kelengkapan(id_paket)
    if masalah:
        print("Belum lengkap, perbaiki dulu:")
        for m in masalah:
            print(" -", m)
        return
    print("Setelah dipublikasikan, subtes, soal, dan kunci tidak bisa diubah lagi.")
    if not util.konfirmasi("Publikasikan sekarang?"):
        return
    perubahan = {}
    if p["jenis"] == "tryout" and (not p["waktu_buka"] or p["waktu_buka"] > sekarang()):
        perubahan["waktu_buka"] = sekarang()
        print("Waktu buka diatur ke sekarang.")
    ganti_status(id_paket, "terbit", **perubahan)
    print("Berhasil dipublikasikan.")


def tandai_siap(id_paket):
    paket, i = ambil_paket(id_paket)
    p = paket.loc[i]
    if p["jenis"] != "tryout":
        print("Tandai siap hanya untuk tryout.")
        return
    if p["status"] != "draf":
        print("Hanya tryout berstatus draf yang dapat ditandai siap.")
        return
    if not p["waktu_buka"]:
        print("Isi waktu buka dulu lewat Ubah pengaturan.")
        return
    masalah = cek_kelengkapan(id_paket)
    if masalah:
        print("Belum lengkap, perbaiki dulu:")
        for m in masalah:
            print(" -", m)
        return
    ganti_status(id_paket, "siap")
    print(f"Ditandai siap. Akan dipublikasikan otomatis pada {util.tampil_waktu(p['waktu_buka'])}.")


def tutup_sekarang(id_paket):
    paket, i = ambil_paket(id_paket)
    if paket.at[i, "jenis"] != "tryout" or paket.at[i, "status"] != "terbit":
        print("Hanya tryout berstatus terbit yang dapat ditutup.")
        return
    print("Siswa tidak dapat memulai subtes baru. Subtes yang sedang berjalan "
          "tetap selesai pada waktunya.")
    if util.konfirmasi("Tutup tryout sekarang?"):
        ganti_status(id_paket, "ditutup", waktu_tutup=sekarang())
        print("Tryout ditutup.")


def batalkan_siap(id_paket):
    paket, i = ambil_paket(id_paket)
    if paket.at[i, "status"] != "siap":
        print("Konten ini tidak berstatus siap.")
        return
    ganti_status(id_paket, "draf")
    print("Dikembalikan ke draf.")


def arsipkan(id_paket):
    paket, i = ambil_paket(id_paket)
    if paket.at[i, "status"] == "arsip":
        print("Sudah diarsipkan.")
        return
    print("Mengarsipkan menyembunyikan konten dari daftar aktif. "
          "Konten tidak dihapus, riwayat siswa tetap tersimpan.")
    if util.konfirmasi("Arsipkan?"):
        ganti_status(id_paket, "arsip")
        print("Berhasil diarsipkan.")


# ==========================================
# SUBTES (khusus tryout)
# ==========================================

def tampilkan_subtes(id_paket):
    sub = subtes_paket(id_paket)
    soal = muat_soal()
    if sub.empty:
        print("Belum ada subtes.")
        return sub
    jumlah = soal["id_subtes"].value_counts()
    sub = sub.assign(soal=sub["id_subtes"].map(jumlah).fillna(0).astype(int))
    for _, s in sub.iterrows():
        print(f"  {s['urutan']}. {s['nama']} | {s['durasi']} menit | "
              f"{s['soal']} soal dari target {s['target_soal']}")
    return sub


def pilih_subtes(sub):
    if sub.empty:
        print("Belum ada subtes.")
        return None
    nomor = input("Nomor subtes: ").strip()
    cocok = sub[sub["urutan"] == nomor]
    if cocok.empty:
        print("Nomor subtes tidak ditemukan!")
        return None
    return cocok.iloc[0]


def kelola_subtes(id_paket, bisa_ubah, id_pengguna, peran):
    while True:
        print("\n=== SUBTES ===")
        sub = tampilkan_subtes(id_paket)
        print("\n1. Tambah subtes\n2. Ubah subtes\n3. Hapus subtes\n"
              "4. Naikkan urutan\n5. Turunkan urutan\n6. Kelola soal subtes\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            return
        if pilihan in ("1", "2", "3", "4", "5") and not bisa_ubah:
            print("Subtes tidak dapat diubah setelah dipublikasikan.")
            continue

        if pilihan == "1":
            nama = util.tanya_teks("Nama subtes", wajib=True)
            durasi = util.tanya_angka("Durasi (menit)", wajib=True, minimal=1)
            target = util.tanya_angka("Target jumlah soal", wajib=True, minimal=1)
            semua = muat_subtes()
            baris = {"id_subtes": db.id_berikut(semua, "id_subtes", "SB"),
                     "id_paket": id_paket, "nama": nama, "durasi": durasi,
                     "target_soal": target, "urutan": str(len(sub) + 1)}
            db.simpan(F_SUBTES, db.tambah_baris(semua, baris, db.KOLOM_SUBTES))
            print("Subtes ditambahkan.")

        elif pilihan in ("2", "3", "4", "5", "6"):
            s = pilih_subtes(sub)
            if s is None:
                continue
            semua = muat_subtes()
            i = semua.index[semua["id_subtes"] == s["id_subtes"]][0]

            if pilihan == "2":
                semua.at[i, "nama"] = util.tanya_teks("Nama subtes", s["nama"], wajib=True)
                semua.at[i, "durasi"] = util.tanya_angka("Durasi (menit)", s["durasi"], minimal=1)
                semua.at[i, "target_soal"] = util.tanya_angka("Target soal", s["target_soal"], minimal=1)
                db.simpan(F_SUBTES, semua)
                print("Subtes disimpan.")

            elif pilihan == "3":
                if util.konfirmasi(f'Hapus subtes "{s["nama"]}" beserta semua soalnya?'):
                    semua = semua.drop(index=i)
                    nomori_ulang(semua, semua["id_paket"] == id_paket)
                    db.simpan(F_SUBTES, semua)
                    soal = muat_soal()
                    db.simpan(F_SOAL, soal[soal["id_subtes"] != s["id_subtes"]])
                    print("Subtes dihapus.")

            elif pilihan in ("4", "5"):
                geser = -1 if pilihan == "4" else 1
                nomor = int(s["urutan"])
                tetangga = semua[(semua["id_paket"] == id_paket)
                                 & (semua["urutan"] == str(nomor + geser))]
                if tetangga.empty:
                    print("Subtes sudah berada di ujung daftar.")
                else:
                    semua.at[i, "urutan"] = str(nomor + geser)
                    semua.at[tetangga.index[0], "urutan"] = str(nomor)
                    db.simpan(F_SUBTES, semua)
                    print("Urutan diubah.")

            else:
                kelola_soal(id_paket, s["id_subtes"], bisa_ubah, f'Subtes {s["nama"]}')
        else:
            print("Pilihan tidak valid!")


# ==========================================
# SOAL
# ==========================================

def pratinjau(s, nomor):
    """Tampilan soal seperti yang dilihat siswa (tanpa kunci)."""
    print(f"\nNo. {nomor} | {NAMA_TIPE[s['tipe']]} | {s['poin']} poin")
    print(s["isi"])
    if s["gambar"]:
        print("[Gambar]", s["gambar"])
    opsi = json.loads(s["opsi"])
    if s["tipe"] == "tabel_bs":
        for n, teks in enumerate(opsi, 1):
            print(f"  {n}. {teks}   [Benar / Salah]")
    else:
        for huruf, teks in zip(HURUF, opsi):
            print(f"  {huruf}. {teks}")
        if s["tipe"] == "pilihan_jamak":
            print("  (pilih semua jawaban yang benar)")


def tanya_opsi_kunci(tipe):
    """Minta pilihan/pernyataan dan kunci. Mengembalikan (opsi, kunci)."""
    opsi = []
    if tipe == "tabel_bs":
        print("Isi pernyataan satu per satu. Kosongkan untuk selesai (minimal 2).")
        while len(opsi) < 10:
            teks = input(f"Pernyataan {len(opsi) + 1}: ").strip()
            if not teks:
                if len(opsi) >= 2:
                    break
                print("Minimal 2 pernyataan!")
                continue
            opsi.append(teks)
        kunci = []
        for n, teks in enumerate(opsi, 1):
            jawab = util.tanya_pilihan(f"Kunci pernyataan {n}", ["benar", "salah"])
            kunci.append(jawab.capitalize())
        return opsi, kunci

    print("Isi pilihan jawaban satu per satu. Kosongkan untuk selesai (minimal 2).")
    while len(opsi) < len(HURUF):
        teks = input(f"Pilihan {HURUF[len(opsi)]}: ").strip()
        if not teks:
            if len(opsi) >= 2:
                break
            print("Minimal 2 pilihan!")
            continue
        opsi.append(teks)
    huruf = HURUF[:len(opsi)]
    while True:
        if tipe == "pilihan_ganda":
            jawab = input(f"Kunci (satu huruf {huruf[0]}-{huruf[-1]}): ").strip().upper()
            kunci = [jawab]
            valid = len(jawab) == 1 and jawab in huruf
        else:
            jawab = input("Kunci (semua huruf benar, pisahkan koma, mis. A,C): ")
            kunci = sorted({x.strip().upper() for x in jawab.split(",") if x.strip()})
            valid = bool(kunci) and all(k in huruf for k in kunci)
        if valid:
            return opsi, kunci
        print("Kunci tidak valid!")


def tambah_soal(id_paket, id_subtes):
    print("\n=== TAMBAH SOAL ===")
    print("1. Pilihan ganda\n2. Pilihan jamak (MCMA)\n3. Tabel Benar/Salah")
    tipe = PILIHAN_TIPE.get(input("Jenis soal: ").strip())
    if tipe is None:
        print("Jenis soal tidak valid!")
        return
    poin = util.tanya_angka("Poin", "1", minimal=0.01, desimal=True)
    isi = util.tanya_teks("Isi soal (mendukung Markdown/rumus, ditulis apa adanya)", wajib=True)
    gambar = util.tanya_teks("Gambar (path/URL, opsional)")
    opsi, kunci = tanya_opsi_kunci(tipe)
    pembahasan = util.tanya_teks("Pembahasan (opsional)")
    video = util.tanya_teks("Tautan video pembahasan (opsional, https://...)")

    semua = muat_soal()
    mask = (semua["id_paket"] == id_paket) & (semua["id_subtes"] == id_subtes)
    baris = {"id_soal": db.id_berikut(semua, "id_soal", "Q", 4), "id_paket": id_paket,
             "id_subtes": id_subtes, "urutan": str(mask.sum() + 1), "tipe": tipe,
             "isi": isi, "gambar": gambar,
             "opsi": json.dumps(opsi, ensure_ascii=False),
             "kunci": json.dumps(kunci, ensure_ascii=False), "poin": poin,
             "pembahasan": pembahasan, "tautan_video": video}
    db.simpan(F_SOAL, db.tambah_baris(semua, baris, db.KOLOM_SOAL))
    print("Soal ditambahkan.")
    pratinjau(pd.Series(baris), baris["urutan"])


def daftar_soal(soal):
    if soal.empty:
        print("Belum ada soal.")
        return
    for _, s in soal.iterrows():
        isi = s["isi"] if len(s["isi"]) <= 40 else s["isi"][:37] + "..."
        print(f"  {s['urutan']}. [{NAMA_TIPE[s['tipe']]}] {s['poin']} poin | kunci: "
              f"{kunci_teks(s)} | {isi}")


def pilih_soal(soal):
    if soal.empty:
        print("Belum ada soal.")
        return None
    nomor = input("Nomor soal: ").strip()
    cocok = soal[soal["urutan"] == nomor]
    if cocok.empty:
        print("Nomor soal tidak ditemukan!")
        return None
    return cocok.iloc[0]


def ubah_soal(s):
    semua = muat_soal()
    i = semua.index[semua["id_soal"] == s["id_soal"]][0]
    print("(Jenis soal tidak bisa diubah. Hapus lalu buat ulang bila perlu.)")
    semua.at[i, "poin"] = util.tanya_angka("Poin", s["poin"], minimal=0.01, desimal=True)
    semua.at[i, "isi"] = util.tanya_teks("Isi soal", s["isi"], wajib=True)
    semua.at[i, "gambar"] = util.tanya_teks("Gambar (path/URL)", s["gambar"])
    semua.at[i, "pembahasan"] = util.tanya_teks("Pembahasan", s["pembahasan"])
    semua.at[i, "tautan_video"] = util.tanya_teks("Tautan video", s["tautan_video"])
    if util.konfirmasi("Ubah pilihan/pernyataan dan kunci?"):
        opsi, kunci = tanya_opsi_kunci(s["tipe"])
        semua.at[i, "opsi"] = json.dumps(opsi, ensure_ascii=False)
        semua.at[i, "kunci"] = json.dumps(kunci, ensure_ascii=False)
    db.simpan(F_SOAL, semua)
    print("Soal disimpan.")


def hapus_soal(s):
    if not util.konfirmasi(f"Hapus soal nomor {s['urutan']}?"):
        return
    semua = muat_soal()
    semua = semua.drop(index=semua.index[semua["id_soal"] == s["id_soal"]])
    nomori_ulang(semua, (semua["id_paket"] == s["id_paket"])
                 & (semua["id_subtes"] == s["id_subtes"]))
    db.simpan(F_SOAL, semua)
    print("Soal dihapus.")


def kelola_soal(id_paket, id_subtes, bisa_ubah, judul):
    """id_subtes = '' untuk latihan."""
    while True:
        soal = soal_paket(id_paket, id_subtes)
        print(f"\n=== SOAL: {judul} ({len(soal)} soal) ===")
        daftar_soal(soal)
        print("\n1. Tambah soal\n2. Pratinjau soal\n3. Ubah soal\n4. Hapus soal\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            return
        if pilihan in ("1", "3", "4") and not bisa_ubah:
            print("Soal dan kunci tidak dapat diubah setelah dipublikasikan.")
        elif pilihan == "1":
            tambah_soal(id_paket, id_subtes)
        elif pilihan in ("2", "3", "4"):
            s = pilih_soal(soal)
            if s is None:
                continue
            if pilihan == "2":
                pratinjau(s, s["urutan"])
            elif pilihan == "3":
                ubah_soal(s)
            else:
                hapus_soal(s)
        else:
            print("Pilihan tidak valid!")


# ==========================================
# DETAIL, DAFTAR, MENU
# ==========================================

def tampilkan_ringkasan(p):
    print(f"\n===== {NAMA_JENIS[p['jenis']].upper()}: {p['judul']} =====")
    print(f"ID {p['id_paket']} | Kelas {p['kelas_target']} | Status: {p['status']}")
    if p["jenis"] == "tryout":
        if p["deskripsi"]:
            print("Deskripsi        :", p["deskripsi"])
        print("Tanggal          :", p["tanggal_pelaksanaan"] or "-")
        print("Buka / Tutup     :", util.tampil_waktu(p["waktu_buka"]), "/",
              util.tampil_waktu(p["waktu_tutup"]))
        print("Percobaan maks   :", p["percobaan_maks"], "| skor dipakai:", p["skor_dipakai"])
        pembahasan = p["waktu_buka_pembahasan"] if p["boleh_pembahasan"] == "ya" else "tidak"
        print("Pembahasan       :", pembahasan, "| tampil skor:", p["tampil_skor"])
    else:
        print("Batas waktu      :", p["batas_waktu"] + " menit" if p["batas_waktu"] else "tanpa batas",
              ("| timer: " + p["perilaku_timer"]) if p["perilaku_timer"] else "")
        print("Umpan balik      :", p["umpan_balik_langsung"], "| acak soal:", p["acak_soal"])


def detail(id_paket, id_pengguna, peran):
    while True:
        paket, i = ambil_paket(id_paket)
        p = paket.loc[i]
        if peran != "admin" and p["id_pembuat"] != id_pengguna:
            print("Anda hanya dapat mengelola konten milik sendiri.")
            return
        tampilkan_ringkasan(p)
        bisa_ubah = p["status"] == "draf"

        if p["jenis"] == "tryout":
            print("\nSubtes:")
            tampilkan_subtes(id_paket)
        else:
            print(f"\nJumlah soal: {len(soal_paket(id_paket))}")
        if bisa_ubah:
            masalah = cek_kelengkapan(id_paket)
            if masalah:
                print("\nBelum lengkap, perbaiki dulu:")
                for m in masalah:
                    print(" -", m)

        etiket = "Kelola subtes dan soal" if p["jenis"] == "tryout" else "Kelola soal"
        terbit = "Publikasikan sekarang" if p["jenis"] == "tryout" else "Terbitkan"
        print(f"\n1. Ubah pengaturan\n2. {etiket}\n3. {terbit}")
        if p["jenis"] == "tryout":
            print("4. Tandai siap (publikasi otomatis saat waktu buka)")
            print("5. Batalkan siap (kembali ke draf)")
        print("6. Arsipkan")
        if p["jenis"] == "tryout":
            print("7. Tutup tryout sekarang")
        print("0. Kembali ke daftar")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            return
        elif pilihan == "1":
            ubah_pengaturan(id_paket, peran)
        elif pilihan == "2":
            if p["jenis"] == "tryout":
                kelola_subtes(id_paket, bisa_ubah, id_pengguna, peran)
            else:
                kelola_soal(id_paket, "", bisa_ubah, p["judul"])
        elif pilihan == "3":
            publikasikan(id_paket)
        elif pilihan == "4" and p["jenis"] == "tryout":
            tandai_siap(id_paket)
        elif pilihan == "5" and p["jenis"] == "tryout":
            batalkan_siap(id_paket)
        elif pilihan == "6":
            arsipkan(id_paket)
        elif pilihan == "7" and p["jenis"] == "tryout":
            tutup_sekarang(id_paket)
        else:
            print("Pilihan tidak valid!")


def daftar(jenis, id_pengguna, peran):
    paket = muat_paket()
    paket = paket[paket["jenis"] == jenis]
    if peran != "admin":
        paket = paket[paket["id_pembuat"] == id_pengguna]

    tampil = util.tanya_pilihan("Tampilkan", ["aktif", "arsip", "semua"], "aktif")
    if tampil == "aktif":
        paket = paket[paket["status"] != "arsip"]
    elif tampil == "arsip":
        paket = paket[paket["status"] == "arsip"]
    kata = input("Cari judul (Enter = semua): ").strip()
    if kata:
        paket = paket[paket["judul"].str.contains(kata, case=False, regex=False)]

    paket = paket.assign(soal=paket["id_paket"].map(muat_soal()["id_paket"].value_counts())
                         .fillna(0).astype(int))
    kolom = ["id_paket", "judul", "kelas_target", "status", "soal"]
    if jenis == "tryout":
        paket = paket.assign(subtes=paket["id_paket"].map(
            muat_subtes()["id_paket"].value_counts()).fillna(0).astype(int))
        kolom.insert(4, "subtes")
    util.tampil_df(paket.rename(columns={"kelas_target": "kelas"}),
                   [("kelas" if k == "kelas_target" else k) for k in kolom])
    return paket


def menu_konten(jenis, id_pengguna, peran):
    while True:
        print(f"\n===== {NAMA_JENIS[jenis].upper()} =====")
        print("1. Buat baru\n2. Daftar dan buka detail\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            id_paket = buat(jenis, id_pengguna, peran)
            if id_paket:
                detail(id_paket, id_pengguna, peran)
        elif pilihan == "2":
            paket = daftar(jenis, id_pengguna, peran)
            if not paket.empty:
                id_paket = input("Masukkan ID untuk membuka detail (Enter = kembali): ").strip()
                if id_paket:
                    if id_paket in set(paket["id_paket"]):
                        detail(id_paket, id_pengguna, peran)
                    else:
                        print("ID tidak ada di daftar!")
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")
