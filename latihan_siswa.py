# ==========================================
# SISWA MENGERJAKAN LATIHAN SOAL (F-08) DAN MELIHAT HASIL (F-09)
#
# Aturan:
# - Latihan tidak punya subtes dan percobaannya tidak dibatasi (boleh diulang).
# - Siswa bisa menjawab, memeriksa jawaban (bila umpan balik langsung aktif),
#   keluar lalu melanjutkan, dan mengulang dari awal.
# - Jawaban yang sudah diperiksa MASIH boleh diganti (lalu perlu diperiksa lagi).
# - Batas waktu opsional. Perilaku timer:
#     "terus"    -> waktu tetap berjalan walau siswa keluar
#     "berhenti" -> waktu dijeda saat siswa keluar lewat menu (K)
# - Urutan soal bisa diacak; urutan acaknya tetap sama saat dilanjutkan.
# - Kunci dan pembahasan ditampilkan setelah latihan selesai.
# ==========================================

import json
import random
from datetime import datetime, timedelta

import pandas as pd

import konten
import penilaian
import penyimpanan as db
import tryout_siswa as ts
import util

TANDA = {"benar": "+", "sebagian": "~", "salah": "x", "kosong": "."}


def sekarang(): # kembalikan waktu sekarang dalam format string detik
    return datetime.now().strftime(ts.FORMAT_DETIK)


def batas_latihan(r, paket):
    """Batas waktu pengerjaan, atau None bila latihan tanpa batas waktu."""
    if not paket["batas_waktu"]: # latihan tanpa batas waktu
        return None
    return (datetime.strptime(r["waktu_mulai"], ts.FORMAT_DETIK) # ditambah durasi batas waktu
            + timedelta(minutes=int(paket["batas_waktu"])))


def selesaikan_kedaluwarsa(id_siswa): # latihan yang waktunya habis otomatis diselesaikan dan dinilai
    """Selesaikan otomatis latihan yang waktunya habis (yang sedang dijeda tidak dihitung)."""
    df = ts.muat()
    paket = konten.muat_paket().set_index("id_paket")
    jumlah = 0
    berjalan = (df["id_siswa"] == id_siswa) & (df["status"] == "berjalan") & (df["id_subtes"] == "")
    for i in df.index[berjalan]: 
        if df.at[i, "waktu_jeda"] or df.at[i, "id_paket"] not in paket.index: # jika sedang dijeda atau paket sudah dihapus, tidak dihitung
            continue
        batas = batas_latihan(df.loc[i], paket.loc[df.at[i, "id_paket"]]) # n
        if batas and datetime.now() >= batas: # jika waktu habis, selesaikan otomatis
            ts.selesaikan(df, i, True, batas.strftime(ts.FORMAT_DETIK))
            jumlah += 1
    if jumlah: # kalau ada latihan yang diselesaikan otomatis, simpan perubahan ke file
        db.simpan(ts.F, df)
    return jumlah


def soal_berurutan(r, paket):
    """[(nomor, baris_soal)] sesuai urutan tampil (acak yang konsisten per pengerjaan)."""
    soal = konten.soal_paket(r["id_paket"], "")
    if paket["acak_soal"] == "ya":
        soal = soal.loc[random.Random(r["id_pengerjaan"]).sample(list(soal.index), len(soal))]
    return list(enumerate((s for _, s in soal.iterrows()), 1))


def status_soal(s, jawab):
    return penilaian.nilai_soal(s["tipe"], penilaian.baca_json(s["kunci"], []), jawab, s["poin"])


def tampilkan_peta(daftar, jawaban, diperiksa, ada_periksa):
    baris = []
    for nomor, s in daftar:
        if s["id_soal"] in diperiksa:
            tanda = TANDA[status_soal(s, jawaban.get(s["id_soal"]))[1]]
        else:
            tanda = "v" if jawaban.get(s["id_soal"]) else "."
        baris.append(f"{nomor:>2}{tanda}")
    for awal in range(0, len(baris), 10):
        print("  " + "  ".join(baris[awal:awal + 10]))
    print("  (v = terjawab, . = belum"
          + (", + benar, ~ sebagian, x salah = sudah diperiksa)" if ada_periksa else ")"))


# ==========================================
# MENGERJAKAN
# ==========================================

def kerjakan_latihan(id_pengerjaan):
    while True:
        df = ts.muat() # ts = tryout_siswa
        i = df.index[df["id_pengerjaan"] == id_pengerjaan][0]
        r = df.loc[i]
        if r["status"] != "berjalan":
            print("Latihan ini sudah selesai.")
            return
        paket, j = konten.ambil_paket(r["id_paket"])
        p = paket.loc[j]

        batas = batas_latihan(r, p)
        sisa = int((batas - datetime.now()).total_seconds()) if batas else None
        if sisa is not None and sisa <= 0:
            selesaikan_kedaluwarsa(r["id_siswa"])
            print("Waktu habis. Latihan otomatis diselesaikan dan dinilai.")
            return

        daftar = soal_berurutan(r, p)
        jawaban = penilaian.baca_json(r["jawaban"], {})
        diperiksa = set(penilaian.baca_json(r["diperiksa"], []))
        ada_periksa = p["umpan_balik_langsung"] == "ya"

        print(f"\n===== LATIHAN: {p['judul']} (percobaan ke-{r['percobaan_ke']}) =====")
        print(f"Sisa waktu: {ts.mmss(sisa)}" if batas else "Tanpa batas waktu.")
        tampilkan_peta(daftar, jawaban, diperiksa, ada_periksa)
        pilihan = input("Nomor soal (S = selesaikan, K = keluar): ").strip().upper()

        if pilihan == "K":
            if batas and p["perilaku_timer"] == "berhenti":
                df.at[i, "waktu_jeda"] = sekarang()
                db.simpan(ts.F, df)
                print("Anda keluar. Waktu dijeda dan dilanjutkan saat Anda kembali.")
            elif batas:
                print("Anda keluar. Waktu tetap berjalan.")
            else:
                print("Anda keluar. Pengerjaan tersimpan, bisa dilanjutkan.")
            return

        if pilihan == "S":
            belum = sum(1 for _, s in daftar if not jawaban.get(s["id_soal"]))
            if util.konfirmasi(f"Selesaikan latihan? ({belum} soal belum dijawab)"):
                ts.selesaikan(df, i, False, sekarang())
                db.simpan(ts.F, df)
                print("Latihan selesai.")
                tampilkan_hasil(p, df.loc[i])
                return
            continue

        terpilih = [(n, s) for n, s in daftar if str(n) == pilihan]
        if not terpilih:
            print("Nomor soal tidak ditemukan!")
            continue
        nomor, s = terpilih[0]
        konten.pratinjau(s, nomor) #nampiin soal sama pilihan jawabannya
        baru = ts.tanya_jawaban(s, jawaban.get(s["id_soal"]))

        if baru == "":
            jawaban.pop(s["id_soal"], None)
            diperiksa.discard(s["id_soal"])
        elif baru is not None:
            jawaban[s["id_soal"]] = baru
            diperiksa.discard(s["id_soal"])     # jawaban berubah -> perlu diperiksa lagi

        if ada_periksa and jawaban.get(s["id_soal"]) \
                and util.tanya_yatidak("Periksa jawaban ini", "ya") == "ya":
            _, status = status_soal(s, jawaban[s["id_soal"]])
            print({"benar": "Benar!", "sebagian": "Sebagian benar.",
                   "salah": "Belum tepat, Anda masih bisa mengubah jawaban."}[status])
            if s["pembahasan"]:
                print("Pembahasan:", s["pembahasan"])
            diperiksa.add(s["id_soal"])

        if batas and int((batas - datetime.now()).total_seconds()) <= 0:   # habis saat mengisi
            selesaikan_kedaluwarsa(r["id_siswa"])
            print("Waktu habis sebelum jawaban tersimpan. Latihan otomatis diselesaikan.")
            return

        df.at[i, "jawaban"] = json.dumps(jawaban, ensure_ascii=False)
        df.at[i, "diperiksa"] = json.dumps(sorted(diperiksa))
        db.simpan(ts.F, df)
        print("Jawaban tersimpan otomatis.")


def mulai_atau_lanjutkan(paket, id_siswa):
    df = ts.muat()
    rows = ts.baris_siswa(df, paket["id_paket"], id_siswa)
    berjalan = rows[rows["status"] == "berjalan"]

    if not berjalan.empty:
        i = berjalan.index[0]
        if df.at[i, "waktu_jeda"] and paket["perilaku_timer"] == "berhenti":
            jeda = datetime.now() - datetime.strptime(df.at[i, "waktu_jeda"], ts.FORMAT_DETIK)
            mulai = datetime.strptime(df.at[i, "waktu_mulai"], ts.FORMAT_DETIK) + jeda
            df.at[i, "waktu_mulai"] = mulai.strftime(ts.FORMAT_DETIK)
        df.at[i, "waktu_jeda"] = ""
        db.simpan(ts.F, df)
        kerjakan_latihan(df.at[i, "id_pengerjaan"])
        return

    if konten.soal_paket(paket["id_paket"], "").empty:
        print("Latihan ini belum punya soal.")
        return
    ke = int(pd.to_numeric(rows["percobaan_ke"]).max()) + 1 if not rows.empty else 1
    ket = f"Batas waktu {paket['batas_waktu']} menit. " if paket["batas_waktu"] else ""
    if not util.konfirmasi(f"Mulai percobaan ke-{ke}? {ket}"):
        return
    baris = {k: "" for k in db.KOLOM_PENGERJAAN}
    baris.update({"id_pengerjaan": db.id_berikut(df, "id_pengerjaan", "R", 4),
                  "id_paket": paket["id_paket"], "id_siswa": id_siswa,
                  "percobaan_ke": str(ke), "status": "berjalan", "jawaban": "{}",
                  "tanda_ragu": "[]", "diperiksa": "[]", "waktu_mulai": sekarang()})
    db.simpan(ts.F, db.tambah_baris(df, baris, db.KOLOM_PENGERJAAN))
    kerjakan_latihan(baris["id_pengerjaan"])


# ==========================================
# HASIL
# ==========================================

def tampilkan_hasil(paket, r):
    soal = konten.soal_paket(paket["id_paket"], "")
    jawaban = penilaian.baca_json(r["jawaban"], {})
    diperoleh, total, h = ts.hitung_subtes(soal, jawaban)
    print(f"\n===== HASIL: {paket['judul']} | Percobaan ke-{r['percobaan_ke']} =====")
    print(f"Skor   : {float(r['skor']):g}" + ("  (waktu habis)" if r["selesai_otomatis"] == "ya" else ""))
    print(f"Poin   : {diperoleh:g} dari {total:g}")
    print(f"Benar  : {h['benar']} | Salah/sebagian: {h['salah'] + h['sebagian']} | Kosong: {h['kosong']}")
    if util.konfirmasi("Lihat kunci dan pembahasan?"):
        ts.tampilkan_pembahasan(soal, jawaban, True)


def riwayat(paket, id_siswa):
    rows = ts.baris_siswa(ts.muat(), paket["id_paket"], id_siswa).copy()
    if rows.empty:
        print("Anda belum pernah mengerjakan latihan ini.")
        return
    rows["_ke"] = pd.to_numeric(rows["percobaan_ke"])
    rows = rows.sort_values("_ke")
    rows["Skor"] = [f"{float(s):g}" if st == "selesai" else "-" for s, st in zip(rows["skor"], rows["status"])]
    rows["Selesai"] = rows["waktu_selesai"].map(util.tampil_waktu)
    print("\nRiwayat pengerjaan:")
    util.tampil_df(rows.rename(columns={"percobaan_ke": "Percobaan", "status": "Status"}),
                   ["Percobaan", "Status", "Skor", "Selesai"])
    nomor = input("Lihat hasil percobaan ke- (Enter = kembali): ").strip()
    if not nomor:
        return
    cocok = rows[(rows["percobaan_ke"] == nomor) & (rows["status"] == "selesai")]
    if cocok.empty:
        print("Percobaan tidak ditemukan atau belum selesai.")
    else:
        tampilkan_hasil(paket, cocok.iloc[0])


# ==========================================
# MENU
# ==========================================

def buka_latihan(id_paket, id_siswa):
    while True:
        selesaikan_kedaluwarsa(id_siswa)
        paket, i = konten.ambil_paket(id_paket)
        p = paket.loc[i]
        rows = ts.baris_siswa(ts.muat(), id_paket, id_siswa)
        sedang = not rows[rows["status"] == "berjalan"].empty

        print(f"\n===== {p['judul'].upper()} =====")
        print(f"Soal: {len(konten.soal_paket(id_paket, ''))} | Batas waktu: "
              f"{p['batas_waktu'] + ' menit' if p['batas_waktu'] else 'tanpa batas'}"
              f" | Umpan balik langsung: {p['umpan_balik_langsung']}")
        print("Ada pengerjaan yang sedang berjalan." if sedang else "")
        print("1. " + ("Lanjutkan latihan" if sedang else "Mulai latihan baru (ulangi)"))
        print("2. Riwayat dan hasil\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            return
        elif pilihan == "1":
            mulai_atau_lanjutkan(p, id_siswa)
        elif pilihan == "2":
            riwayat(p, id_siswa)
        else:
            print("Pilihan tidak valid!")


def menu_latihan(id_siswa, kelas):
    while True:
        selesaikan_kedaluwarsa(id_siswa)
        paket = konten.muat_paket()
        paket = paket[(paket["jenis"] == "latihan") & (paket["kelas_target"] == kelas)
                      & (paket["status"] == "terbit")]
        print(f"\n===== LATIHAN SOAL KELAS {kelas} =====")
        if paket.empty:
            print("Belum ada latihan untuk kelas Anda.")
            return

        pg = ts.muat()
        pg = pg[pg["id_siswa"] == id_siswa]
        selesai = pg[pg["status"] == "selesai"].assign(_skor=lambda d: pd.to_numeric(d["skor"]))
        terbaik = selesai.groupby("id_paket")["_skor"].max()
        berjalan = set(pg[pg["status"] == "berjalan"]["id_paket"])
        jumlah_soal = konten.muat_soal()["id_paket"].value_counts()
        tampil = pd.DataFrame({
            "ID": paket["id_paket"], "Judul": paket["judul"],
            "Soal": paket["id_paket"].map(jumlah_soal).fillna(0).astype(int),
            "Skor terbaik": [f"{terbaik[i]:g}" if i in terbaik.index else "-" for i in paket["id_paket"]],
            "Status": ["sedang berjalan" if i in berjalan else "" for i in paket["id_paket"]]})
        util.tampil_df(tampil)

        id_paket = input("Masukkan ID latihan (Enter = kembali): ").strip()
        if not id_paket:
            return
        if id_paket in set(paket["id_paket"]):
            buka_latihan(id_paket, id_siswa)
        else:
            print("ID tidak ada di daftar!")
