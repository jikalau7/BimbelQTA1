# ==========================================
# DATA PENGGUNA (admin, tutor, siswa) + KEAMANAN PASSWORD
# Satu tabel "pengguna.csv" untuk semua peran, dibedakan kolom "peran".
# ==========================================

import hashlib
import secrets
import string

import pandas as pd

import penyimpanan as db

FILE = "pengguna.csv"
AWALAN_ID = {"siswa": "S", "tutor": "T", "admin": "A"}


def muat():
    return db.muat(FILE, db.KOLOM_PENGGUNA)


def simpan(df):
    db.simpan(FILE, df)


def tambah_baris(df, baris):
    """Kembalikan DataFrame baru dengan satu baris (dict) di bagian akhir."""
    return db.tambah_baris(df, baris, db.KOLOM_PENGGUNA)


# ---------- password ----------

def hash_password(password):
    """Hash + garam acak. Disimpan sebagai 'garam$hash'."""
    garam = secrets.token_hex(8)
    hasil = hashlib.pbkdf2_hmac("sha256", password.encode(),
                                garam.encode(), 100_000).hex()
    return f"{garam}${hasil}"


def cek_password(password, tersimpan):
    garam, hasil = tersimpan.split("$")
    hitung = hashlib.pbkdf2_hmac("sha256", password.encode(),
                                 garam.encode(), 100_000).hex()
    return secrets.compare_digest(hitung, hasil)


def password_sementara(panjang=8):
    pilihan = string.ascii_letters + string.digits
    return "".join(secrets.choice(pilihan) for _ in range(panjang))


# ---------- pencarian & validasi ----------

def id_baru(df, peran):
    """Contoh: S001, S002, T001, A001."""
    ada = df.loc[df["peran"] == peran, "id"]
    nomor = ada.str[1:].astype(int).max() + 1 if not ada.empty else 1
    return f"{AWALAN_ID[peran]}{nomor:03d}"


def cari_indeks(df, id_pengguna, peran=None):
    """Indeks baris untuk ID tertentu, atau None kalau tidak ada."""
    cocok = df["id"] == id_pengguna
    if peran:
        cocok = cocok & (df["peran"] == peran)
    hasil = df.index[cocok]
    return hasil[0] if len(hasil) else None


def username_dipakai(df, username, kecuali_id=""):
    sama = df["username"].str.lower() == username.lower()
    return bool((sama & (df["id"] != kecuali_id)).any())


def cari_kata(df, kata):
    """Baris yang id/nama/username/emailnya mengandung kata (tanpa huruf besar-kecil)."""
    cocok = pd.Series(False, index=df.index)
    for kolom in ["id", "nama", "username", "email"]:
        cocok = cocok | df[kolom].str.contains(kata, case=False, regex=False)
    return df[cocok]


def cek_login(df, akun, password):
    """Kembalikan baris pengguna bila akun+password benar, selain itu None."""
    akun = akun.strip().lower()
    cocok = df[(df["username"].str.lower() == akun)
               | (df["email"].str.lower() == akun)]
    if cocok.empty:
        return None
    baris = cocok.iloc[0]
    return baris if cek_password(password, baris["kata_sandi"]) else None


def buat_admin_awal():
    """Dijalankan saat pertama kali: bila belum ada pengguna, buat admin pertama."""
    df = muat()
    if not df.empty:
        return
    sandi = password_sementara()
    df = tambah_baris(df, {
        "id": "A001", "nama": "Administrator", "username": "admin",
        "email": "", "no_hp": "", "peran": "admin", "kelas": "",
        "status": "aktif", "kata_sandi": hash_password(sandi),
        "wajib_ganti": "ya"})
    simpan(df)
    print("\n*** Akun admin pertama dibuat ***")
    print("Username :", "admin")
    print("Password :", sandi, "(sementara, wajib diganti saat login)")