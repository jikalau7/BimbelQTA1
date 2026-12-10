# ==========================================
# PROFIL AKUN (F-15) - dipakai semua peran
# Lihat data akun, ubah username, ganti password.
# ==========================================

import pengguna
import util


def ganti_password(id_pengguna, wajib=False):
    """wajib=True: dipakai saat login dengan password sementara (tanpa password lama)."""
    print("\n===== GANTI PASSWORD =====")
    df = pengguna.muat()
    i = pengguna.cari_indeks(df, id_pengguna)

    if not wajib:
        lama = input("Password lama: ")
        if not pengguna.cek_password(lama, df.at[i, "kata_sandi"]):
            print("Password lama salah!")
            return False

    while True:
        baru = input("Password baru (min. 6 karakter): ")
        ulang = input("Ulangi password baru: ")
        if len(baru) < 6:
            print("Password terlalu pendek!")
        elif baru != ulang:
            print("Password tidak sama!")
        else:
            break

    df.at[i, "kata_sandi"] = pengguna.hash_password(baru)
    df.at[i, "wajib_ganti"] = "tidak"
    pengguna.simpan(df)
    print("Password berhasil diganti!")
    return True


def ubah_username(id_pengguna):
    df = pengguna.muat()
    i = pengguna.cari_indeks(df, id_pengguna)
    baru = input(f"Username baru [{df.at[i, 'username']}] (Enter = batal): ").strip()
    if not baru:
        return
    if pengguna.username_dipakai(df, baru, id_pengguna):
        print("Username sudah digunakan!")
        return
    df.at[i, "username"] = baru
    pengguna.simpan(df)
    print("Username berhasil diubah!")


def menu_profil(id_pengguna):
    while True:
        df = pengguna.muat()
        p = df.loc[pengguna.cari_indeks(df, id_pengguna)]
        print("\n===== PROFIL =====")
        print("Data akun Anda. Untuk mengubah nama, email, atau kelas, hubungi admin.")
        print("Nama     :", p["nama"])
        print("Username :", p["username"])
        print("Email    :", p["email"] or "-")
        print("No. HP   :", p["no_hp"] or "-")
        print("Peran    :", p["peran"])
        if p["peran"] == "siswa":
            print("Kelas    :", p["kelas"])
        print("Status   :", p["status"])
        print("\n1. Ubah username\n2. Ganti password\n0. Kembali")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            ubah_username(id_pengguna)
        elif pilihan == "2":
            ganti_password(id_pengguna)
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid!")