# ==========================================
# SISWA MENGERJAKAN TRYOUT (F-07) DAN MELIHAT HASIL (F-09)
#
# Aturan (mengikuti SKPL):
# - Tryout dikerjakan per subtes. Waktu subtes mulai berjalan saat "Mulai"
#   dan TETAP berjalan walau siswa keluar (dihitung dari waktu_mulai).
# - Hanya satu subtes yang boleh berjalan dalam satu waktu.
# - Jawaban tersimpan otomatis setiap kali dijawab.
# - Waktu habis -> subtes otomatis selesai dan dinilai dari jawaban tersimpan.
# - Percobaan dibatasi 'percobaan_maks'. Satu percobaan = semua subtes dikerjakan;
#   percobaan baru dimulai setelah semua subtes percobaan sebelumnya selesai.
# - Siswa tidak melihat peringkat. Skor ditampilkan bila 'tampil_skor' = ya.
# ==========================================

import json
from datetime import datetime, timedelta

import pandas as pd

import konten
import penilaian
import penyimpanan as db
import rekap
import util

F = rekap.F_PENGERJAAN
FORMAT_DETIK = "%Y-%m-%d %H:%M:%S"


# ==========================================
# DATA DAN WAKTU
# ==========================================

def muat(): 
    """Pengerjaan sebagai teks murni (jangan diubah ke angka agar CSV tidak rusak)."""
    df = db.muat(F, db.KOLOM_PENGERJAAN)
    for kolom in db.KOLOM_PENGERJAAN:
        if kolom not in df.columns:
            df[kolom] = ""
    return df


def durasi_subtes():
    sub = konten.muat_subtes()
    return dict(zip(sub["id_subtes"], sub["durasi"]))


def batas_waktu(baris, durasi):
    return datetime.strptime(baris["waktu_mulai"], FORMAT_DETIK) + timedelta(minutes=int(durasi))


def sisa_detik(baris, durasi):
    return int((batas_waktu(baris, durasi) - datetime.now()).total_seconds())


def mmss(detik):
    detik = max(0, detik)
    return f"{detik // 60:02d}:{detik % 60:02d}"


def baris_siswa(df, id_paket, id_siswa):
    return df[(df["id_paket"] == id_paket) & (df["id_siswa"] == id_siswa)]


# ==========================================
# PENILAIAN
# ==========================================

def hitung_subtes(soal, jawaban):
    """Kembalikan (poin_diperoleh, poin_total, hitungan_per_status)."""
    diperoleh, total = 0.0, 0.0
    hitung = {"benar": 0, "sebagian": 0, "salah": 0, "kosong": 0}
    for _, s in soal.iterrows():
        poin, status = penilaian.nilai_soal(
            s["tipe"], penilaian.baca_json(s["kunci"], []),
            jawaban.get(s["id_soal"]), s["poin"])
        diperoleh += poin
        total += float(s["poin"])
        hitung[status] += 1
    return round(diperoleh, 2), total, hitung


def selesaikan(df, i, otomatis, waktu):
    soal = konten.soal_paket(df.at[i, "id_paket"], df.at[i, "id_subtes"])
    jawaban = penilaian.baca_json(df.at[i, "jawaban"], {})
    diperoleh, total, _ = hitung_subtes(soal, jawaban)
    df.at[i, "skor"] = str(penilaian.skor_100(diperoleh, total))
    df.at[i, "status"] = "selesai"
    df.at[i, "waktu_selesai"] = waktu
    df.at[i, "selesai_otomatis"] = "ya" if otomatis else "tidak"


def selesaikan_kedaluwarsa(id_siswa):
    """Selesaikan otomatis semua subtes siswa yang waktunya sudah habis."""
    df = muat()
    durasi = durasi_subtes()
    jumlah = 0
    tryout = (df["id_siswa"] == id_siswa) & (df["status"] == "berjalan") & (df["id_subtes"] != "")
    for i in df.index[tryout]:     # baris latihan (id_subtes kosong) diurus latihan_siswa.py
        batas = batas_waktu(df.loc[i], durasi.get(df.at[i, "id_subtes"], "0"))
        if datetime.now() >= batas:
            selesaikan(df, i, True, batas.strftime(FORMAT_DETIK))
            jumlah += 1
    if jumlah:
        db.simpan(F, df)
    return jumlah


# ==========================================
# JAWABAN
# ==========================================

def tampil_jawaban(s, jawab):
    if jawab in (None, "", []):
        return ""
    if s["tipe"] == "tabel_bs":
        return ", ".join(f"{n}:{x[:1] if x else '-'}" for n, x in enumerate(jawab, 1))
    if isinstance(jawab, list):
        return ",".join(jawab)
    return str(jawab)


def tanya_jawaban(s, lama):
    """Nilai jawaban baru. None = tidak diubah, '' = dihapus."""
    opsi = json.loads(s["opsi"])
    huruf = konten.HURUF[:len(opsi)]
    print("Jawaban Anda saat ini:", tampil_jawaban(s, lama) or "(kosong)")

    if s["tipe"] == "pilihan_ganda":
        #input jawaban
        v = input(f"Jawaban ({huruf[0]}-{huruf[-1]}, Enter = tetap, - = hapus): ").strip().upper() 
        if not v:
            return None
        if v == "-":
            return ""
        if len(v) == 1 and v in huruf:
            return v
        print("Pilihan tidak valid, jawaban tidak diubah.")
        return None

    if s["tipe"] == "pilihan_jamak":
        v = input("Jawaban (semua huruf benar dipisah koma, Enter = tetap, - = hapus): ").strip()
        if not v:
            return None
        if v == "-":
            return ""
        pilih = sorted({x.strip().upper() for x in v.split(",") if x.strip()})
        if pilih and all(p in huruf for p in pilih):
            return pilih
        print("Pilihan tidak valid, jawaban tidak diubah.")
        return None

    # tabel Benar/Salah: satu jawaban per pernyataan
    lama_list = lama if isinstance(lama, list) else [""] * len(opsi)
    hasil = []
    for n in range(len(opsi)):
        awal = lama_list[n] if n < len(lama_list) else ""
        while True:
            v = input(f"Pernyataan {n + 1} [{awal[:1] or '-'}] (b/s, Enter = tetap, - = kosongkan): ").strip().lower()
            if not v:
                hasil.append(awal)
            elif v == "-":
                hasil.append("")
            elif v in ("b", "benar"):
                hasil.append("Benar")
            elif v in ("s", "salah"):
                hasil.append("Salah")
            else:
                print("Ketik b atau s!")
                continue
            break
    return hasil if any(hasil) else ""


# ==========================================
# MENGERJAKAN SUBTES
# ==========================================

def peta_soal(soal, jawaban, ragu):
    baris = []
    for _, s in soal.iterrows():
        tanda = "?" if s["id_soal"] in ragu else ("v" if jawaban.get(s["id_soal"]) else ".")
        baris.append(f"{s['urutan']:>2}{tanda}")
    for awal in range(0, len(baris), 10):
        print("  " + "  ".join(baris[awal:awal + 10]))
    print("  (v = terjawab, . = belum, ? = ragu)")


def kerjakan_subtes(id_pengerjaan):
    durasi = durasi_subtes()
    sub_semua = konten.muat_subtes().set_index("id_subtes")

    while True:
        df = muat()
        i = df.index[df["id_pengerjaan"] == id_pengerjaan][0]
        r = df.loc[i]
        if r["status"] != "berjalan":
            print("Subtes ini sudah selesai.")
            return

        sisa = sisa_detik(r, durasi[r["id_subtes"]])
        if sisa <= 0:
            selesaikan_kedaluwarsa(r["id_siswa"])
            print("Waktu subtes habis. Subtes otomatis diselesaikan dan dinilai.")
            return

        soal = konten.soal_paket(r["id_paket"], r["id_subtes"])
        jawaban = penilaian.baca_json(r["jawaban"], {})
        ragu = set(penilaian.baca_json(r["tanda_ragu"], []))

        print(f"\n===== SUBTES: {sub_semua.at[r['id_subtes'], 'nama']} =====")
        print(f"Sisa waktu: {mmss(sisa)}")
        peta_soal(soal, jawaban, ragu)
        pilihan = input("Nomor soal (S = selesaikan subtes, K = keluar; "
                        "waktu tetap berjalan): ").strip().upper()

        if pilihan == "K":
            print("Anda keluar. Waktu subtes tetap berjalan, masuk lagi untuk melanjutkan.")
            return
        if pilihan == "S":
            belum = sum(1 for _, s in soal.iterrows() if not jawaban.get(s["id_soal"]))
            if util.konfirmasi(f"Selesaikan subtes? ({belum} soal belum dijawab)"):
                selesaikan(df, i, False, datetime.now().strftime(FORMAT_DETIK))
                db.simpan(F, df)
                print("Subtes selesai.")
                return
            continue

        cocok = soal[soal["urutan"] == pilihan]
        if cocok.empty:
            print("Nomor soal tidak ditemukan!")
            continue
        s = cocok.iloc[0]
        konten.pratinjau(s, s["urutan"])
        baru = tanya_jawaban(s, jawaban.get(s["id_soal"]))
        tanda = util.tanya_yatidak("Tandai ragu", "ya" if s["id_soal"] in ragu else "tidak")

        if sisa_detik(r, durasi[r["id_subtes"]]) <= 0:      # habis saat mengisi
            selesaikan_kedaluwarsa(r["id_siswa"])
            print("Waktu habis sebelum jawaban tersimpan. Subtes otomatis diselesaikan.")
            return

        if baru == "":
            jawaban.pop(s["id_soal"], None)
        elif baru is not None:
            jawaban[s["id_soal"]] = baru
        ragu.add(s["id_soal"]) if tanda == "ya" else ragu.discard(s["id_soal"])
        df.at[i, "jawaban"] = json.dumps(jawaban, ensure_ascii=False)
        df.at[i, "tanda_ragu"] = json.dumps(sorted(ragu))
        db.simpan(F, df)
        print("Jawaban tersimpan otomatis.")


def percobaan_aktif(paket, sub, rows):
    """Nomor percobaan yang sedang dipakai (atau yang berikutnya bila sudah lengkap)."""
    if rows.empty:
        return 1
    k = int(pd.to_numeric(rows["percobaan_ke"]).max())
    selesai = set(rows[(rows["percobaan_ke"] == str(k)) & (rows["status"] == "selesai")]["id_subtes"])
    lengkap = set(sub["id_subtes"]) <= selesai
    maks = int(paket["percobaan_maks"] or 1)
    if lengkap and k < maks and paket["status"] == "terbit":
        return k + 1
    return k


def mulai_subtes(paket, s, id_siswa, p):
    df = muat()
    rows = baris_siswa(df, paket["id_paket"], id_siswa)
    ada = rows[(rows["id_subtes"] == s["id_subtes"]) & (rows["percobaan_ke"] == str(p))]

    if not ada.empty:
        if ada.iloc[0]["status"] == "selesai":
            if p >= int(paket["percobaan_maks"] or 1):
                print("Subtes ini sudah selesai dan percobaan Anda sudah habis.")
            else:
                print("Subtes ini sudah Anda selesaikan pada percobaan ini.")
            return
        kerjakan_subtes(ada.iloc[0]["id_pengerjaan"])
        return

    if paket["status"] != "terbit":
        print("Tryout ini sudah ditutup, subtes baru tidak dapat dimulai.")
        return
    if not df[(df["id_siswa"] == id_siswa) & (df["status"] == "berjalan")
              & (df["id_subtes"] != "")].empty:
        print("Anda masih punya subtes yang sedang berjalan. Selesaikan dulu sebelum memulai yang lain.")
        return
    if konten.soal_paket(paket["id_paket"], s["id_subtes"]).empty:
        print("Subtes ini belum punya soal.")
        return
    if not util.konfirmasi(f'Mulai subtes "{s["nama"]}"? Waktu {s["durasi"]} menit langsung berjalan '
                           f'dan tidak berhenti walau Anda keluar'):
        return

    baris = {k: "" for k in db.KOLOM_PENGERJAAN}
    baris.update({"id_pengerjaan": db.id_berikut(df, "id_pengerjaan", "R", 4),
                  "id_paket": paket["id_paket"], "id_subtes": s["id_subtes"],
                  "id_siswa": id_siswa, "percobaan_ke": str(p), "status": "berjalan",
                  "jawaban": "{}", "tanda_ragu": "[]",
                  "waktu_mulai": datetime.now().strftime(FORMAT_DETIK)})
    db.simpan(F, db.tambah_baris(df, baris, db.KOLOM_PENGERJAAN))
    print("Subtes dimulai.")
    kerjakan_subtes(baris["id_pengerjaan"])


# ==========================================
# HASIL DAN PEMBAHASAN
# ==========================================

def pembahasan_terbuka(paket):
    if paket["boleh_pembahasan"] != "ya":
        return False, "Pembahasan tidak diaktifkan untuk tryout ini."
    if paket["waktu_buka_pembahasan"] == "setelah_selesai" or paket["status"] in ("ditutup", "arsip"):
        return True, ""
    return False, "Kunci dan pembahasan dibuka setelah tryout ditutup."


def tampilkan_pembahasan(soal, jawaban, tampil_poin):
    for _, s in soal.iterrows():
        poin, status = penilaian.nilai_soal(
            s["tipe"], penilaian.baca_json(s["kunci"], []), jawaban.get(s["id_soal"]), s["poin"])
        konten.pratinjau(s, s["urutan"])
        print("  Jawaban Anda :", tampil_jawaban(s, jawaban.get(s["id_soal"])) or "(kosong)")
        print("  Kunci        :", konten.kunci_teks(s))
        print("  Hasil        :", status + (f" ({poin:g}/{float(s['poin']):g} poin)" if tampil_poin else ""))
        if s["pembahasan"]:
            print("  Pembahasan   :", s["pembahasan"])
        if s["tautan_video"]:
            print("  Video        :", s["tautan_video"])


def lihat_hasil(paket, sub, id_siswa):
    df = muat()
    rows = baris_siswa(df, paket["id_paket"], id_siswa)
    if rows.empty:
        print("Anda belum mengerjakan tryout ini.")
        return
    daftar = sorted(set(pd.to_numeric(rows["percobaan_ke"]).astype(int)))
    p = daftar[-1]
    if len(daftar) > 1:
        while True:
            p = int(util.tanya_angka(f"Lihat percobaan ke- (tersedia {daftar[0]}-{daftar[-1]})", str(daftar[-1])))
            if p in daftar:
                break
            print("Percobaan tidak ada!")

    tampil_skor = paket["tampil_skor"] != "tidak"
    soal_semua = konten.soal_paket(paket["id_paket"])
    tabel, skor_subtes = [], []
    for _, s in sub.iterrows():
        r = rows[(rows["id_subtes"] == s["id_subtes"]) & (rows["percobaan_ke"] == str(p))]
        if r.empty or r.iloc[0]["status"] != "selesai":
            status = "sedang berjalan" if (not r.empty) else "belum dikerjakan"
            tabel.append({"Subtes": s["nama"], "Status": status, "Poin": "-", "Skor": "-",
                          "Benar": "-", "Salah/sebagian": "-", "Kosong": "-"})
            skor_subtes.append(0.0)
            continue
        r = r.iloc[0]
        soal_s = soal_semua[soal_semua["id_subtes"] == s["id_subtes"]]
        diperoleh, total, h = hitung_subtes(soal_s, penilaian.baca_json(r["jawaban"], {}))
        skor_subtes.append(float(r["skor"]))
        tabel.append({"Subtes": s["nama"],
                      "Status": "selesai" + (" (waktu habis)" if r["selesai_otomatis"] == "ya" else ""),
                      "Poin": f"{diperoleh:g}/{total:g}", "Skor": f"{float(r['skor']):g}",
                      "Benar": h["benar"], "Salah/sebagian": h["salah"] + h["sebagian"],
                      "Kosong": h["kosong"]})

    print(f"\n===== HASIL: {paket['judul']} | Percobaan ke-{p} =====")
    hasil = pd.DataFrame(tabel)
    if tampil_skor:
        util.tampil_df(hasil)
        print(f"\nSkor total (rata-rata semua subtes; yang belum dikerjakan dihitung 0): "
              f"{sum(skor_subtes) / len(skor_subtes):.2f}")
    else:
        util.tampil_df(hasil, ["Subtes", "Status"])
        print("\nSkor tidak ditampilkan oleh pengajar.")

    terbuka, alasan = pembahasan_terbuka(paket)
    if not terbuka:
        print(alasan)
        return
    if not util.konfirmasi("\nLihat kunci dan pembahasan?"):
        return
    nomor = input("Nomor subtes: ").strip()
    pilih = sub[sub["urutan"] == nomor]
    if pilih.empty:
        print("Nomor subtes tidak ditemukan!")
        return
    s = pilih.iloc[0]
    r = rows[(rows["id_subtes"] == s["id_subtes"]) & (rows["percobaan_ke"] == str(p))
             & (rows["status"] == "selesai")]
    if r.empty:
        print("Subtes tersebut belum selesai pada percobaan ini.")
        return
    tampilkan_pembahasan(soal_semua[soal_semua["id_subtes"] == s["id_subtes"]],
                         penilaian.baca_json(r.iloc[0]["jawaban"], {}), tampil_skor)


# ==========================================
# MENU
# ==========================================

def buka_tryout(id_paket, id_siswa):
    while True:
        selesaikan_kedaluwarsa(id_siswa)
        paket, i = konten.ambil_paket(id_paket)
        p_row = paket.loc[i]
        sub = konten.subtes_paket(id_paket)
        rows = baris_siswa(muat(), id_paket, id_siswa)
        p = percobaan_aktif(p_row, sub, rows)
        maks = int(p_row["percobaan_maks"] or 1)
        durasi = durasi_subtes()

        print(f"\n===== {p_row['judul'].upper()} =====")
        print(f"Status: {'dibuka' if p_row['status'] == 'terbit' else 'ditutup'}"
              f" | Tutup: {util.tampil_waktu(p_row['waktu_tutup'])}")
        if p_row["deskripsi"]:
            print(p_row["deskripsi"])
        mulai = "" if (not rows.empty and (rows["percobaan_ke"] == str(p)).any()) else " (belum dimulai)"
        print(f"Percobaan ke-{p} dari {maks}{mulai}\n")

        for _, s in sub.iterrows():
            r = rows[(rows["id_subtes"] == s["id_subtes"]) & (rows["percobaan_ke"] == str(p))]
            if r.empty:
                status = "belum dikerjakan"
            elif r.iloc[0]["status"] == "berjalan":
                status = f"SEDANG BERJALAN, sisa {mmss(sisa_detik(r.iloc[0], durasi[s['id_subtes']]))}"
            else:
                status = "selesai"
            print(f"  {s['urutan']}. {s['nama']} | {s['durasi']} menit | "
                  f"{len(konten.soal_paket(id_paket, s['id_subtes']))} soal | {status}")

        print("\n1. Mulai / lanjutkan subtes\n2. Lihat hasil\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            return
        elif pilihan == "1":
            nomor = input("Nomor subtes: ").strip()
            cocok = sub[sub["urutan"] == nomor]
            if cocok.empty:
                print("Nomor subtes tidak ditemukan!")
            else:
                mulai_subtes(p_row, cocok.iloc[0], id_siswa, p)
        elif pilihan == "2":
            lihat_hasil(p_row, sub, id_siswa)
        else:
            print("Pilihan tidak valid!")


def menu_tryout(id_siswa, kelas):
    while True:
        selesaikan_kedaluwarsa(id_siswa)
        paket = konten.muat_paket()
        paket = paket[(paket["jenis"] == "tryout") & (paket["kelas_target"] == kelas)
                      & paket["status"].isin(["terbit", "ditutup"])]

        print(f"\n===== TRYOUT KELAS {kelas} =====")
        if paket.empty:
            print("Belum ada tryout untuk kelas Anda.")
            return
        pg = muat()
        pg = pg[pg["id_siswa"] == id_siswa]
        terpakai = pd.to_numeric(pg["percobaan_ke"]).groupby(pg["id_paket"]).max()
        tampil = pd.DataFrame({
            "ID": paket["id_paket"], "Judul": paket["judul"],
            "Status": ["dibuka" if s == "terbit" else "ditutup" for s in paket["status"]],
            "Tutup": [util.tampil_waktu(w) for w in paket["waktu_tutup"]],
            "Percobaan": [f"{int(terpakai.get(i, 0))} dari {m or 1}"
                          for i, m in zip(paket["id_paket"], paket["percobaan_maks"])]})
        util.tampil_df(tampil)

        id_paket = input("Masukkan ID tryout (Enter = kembali): ").strip()
        if not id_paket:
            return
        if id_paket in set(paket["id_paket"]):
            buka_tryout(id_paket, id_siswa)
        else:
            print("ID tidak ada di daftar!")
