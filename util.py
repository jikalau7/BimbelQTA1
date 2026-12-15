# ==========================================
# FUNGSI INPUT & TAMPILAN YANG DIPAKAI BERSAMA
# Aturan umum: pada fungsi tanya_*, Enter = pakai nilai lama,
# ketik "-" = kosongkan (khusus isian opsional).
# ==========================================

from datetime import datetime

FORMAT_TAMPIL = "%d-%m-%Y %H:%M"
FORMAT_SIMPAN = "%Y-%m-%d %H:%M"   # urutan teksnya sama dengan urutan waktu


def input_wajib(pesan):
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("Input tidak boleh kosong!")


def input_kelas(pesan, semua=False):
    """Minta kelas 4-12; jika semua=True, Enter memilih semua kelas."""
    while True:
        nilai = input(pesan).strip()
        if semua and not nilai:
            return ""
        if nilai.isdigit() and 4 <= int(nilai) <= 12:
            return nilai
        print("Kelas harus angka 4 sampai 12!")


def konfirmasi(pesan):
    return input(f"{pesan} (y/n): ").strip().lower() == "y"


def tampil_df(df, kolom=None):
    if df.empty:
        print("Data tidak ditemukan.")
    else:
        print((df[kolom] if kolom else df).to_string(index=False))


# ---------- waktu ----------

def tampil_waktu(iso):
    """'2026-12-06 14:30' -> '06-12-2026 14:30'. Kosong -> '-'."""
    if not iso:
        return "-"
    try:
        return datetime.strptime(iso[:16], FORMAT_SIMPAN).strftime(FORMAT_TAMPIL)
    except ValueError:
        return iso


# ---------- isian dengan nilai lama ----------

def tanya_teks(pesan, lama="", wajib=False):
    tampil = f"{pesan} [{lama}]: " if lama else f"{pesan}: "
    while True:
        nilai = input(tampil).strip()
        if nilai == "-" and not wajib:
            return ""
        if nilai:
            return nilai
        if lama or not wajib:
            return lama
        print("Input tidak boleh kosong!")


def tanya_angka(pesan, lama="", minimal=1, wajib=False, desimal=False):
    tampil = f"{pesan} [{lama}]: " if lama else f"{pesan}: "
    while True:
        nilai = input(tampil).strip()
        if nilai == "-" and not wajib:
            return ""
        if not nilai:
            if lama or not wajib:
                return lama
            print("Input tidak boleh kosong!")
            continue
        try:
            angka = float(nilai.replace(",", ".")) if desimal else int(nilai)
        except ValueError:
            print("Masukkan angka yang valid!")
            continue
        if angka < minimal:
            print(f"Nilai minimal {minimal}!")
            continue
        return str(int(angka)) if float(angka).is_integer() else str(angka)


def tanya_pilihan(pesan, pilihan, lama=""):
    tampil = f"{pesan} ({'/'.join(pilihan)})" + (f" [{lama}]: " if lama else ": ")
    while True:
        nilai = input(tampil).strip().lower()
        if not nilai and lama:
            return lama
        if nilai in pilihan:
            return nilai
        print("Pilihan tidak valid!")


def tanya_yatidak(pesan, lama="tidak"):
    nilai = tanya_pilihan(pesan, ["ya", "tidak"], lama)
    return nilai


def tanya_kelas(pesan, lama=""):
    tampil = f"{pesan} [{lama}]: " if lama else f"{pesan}: "
    while True:
        nilai = input(tampil).strip()
        if not nilai and lama:
            return lama
        if nilai.isdigit() and 4 <= int(nilai) <= 12:
            return nilai
        print("Kelas harus angka 4 sampai 12!")


def tanya_waktu(pesan, lama=""):
    """Format input DD-MM-YYYY JJ:MM. Hasil disimpan sebagai YYYY-MM-DD JJ:MM."""
    awal = tampil_waktu(lama) if lama else ""
    tampil = f"{pesan} [{awal}]: " if lama else f"{pesan}: "
    while True:
        nilai = input(tampil).strip()
        if nilai == "-":
            return ""
        if not nilai:
            return lama
        try:
            return datetime.strptime(nilai, FORMAT_TAMPIL).strftime(FORMAT_SIMPAN)
        except ValueError:
            print("Format salah! Contoh: 15-12-2026 08:00")


def tanya_tanggal(pesan, lama=""):
    """Format input DD-MM-YYYY. Disimpan sebagai YYYY-MM-DD."""
    awal = datetime.strptime(lama, "%Y-%m-%d").strftime("%d-%m-%Y") if lama else ""
    tampil = f"{pesan} [{awal}]: " if lama else f"{pesan}: "
    while True:
        nilai = input(tampil).strip()
        if nilai == "-":
            return ""
        if not nilai:
            return lama
        try:
            return datetime.strptime(nilai, "%d-%m-%Y").strftime("%Y-%m-%d")
        except ValueError:
            print("Format salah! Contoh: 15-12-2026")