# ==========================================
# PROGRAM UTAMA - BIMBEL QTA (CLI)
# ==========================================

import admin
import menu_siswa
import menu_tutor
import pengguna
import profil


def login():
    """Kembalikan baris pengguna yang berhasil login, atau None."""
    for percobaan in range(3):
        akun = input("Username atau email: ")
        sandi = input("Password: ")

        baris = pengguna.cek_login(pengguna.muat(), akun, sandi)
        if baris is None:
            print("Username/email atau password salah!\n")
        elif baris["status"] != "aktif":
            print(f"Akun {baris['status']} tidak dapat masuk. Hubungi admin.\n")
        else:
            return baris
    print("Terlalu banyak percobaan. Program ditutup.")
    return None


def main():
    pengguna.buat_admin_awal()

    print("\n================================")
    print("        LOGIN BIMBEL QTA")
    print("================================")

    baris = login()
    if baris is None:
        return

    if baris["wajib_ganti"] == "ya":
        print("\nAnda memakai password sementara, silakan ganti terlebih dahulu.")
        if not profil.ganti_password(baris["id"], wajib=True):
            return

    print("\nLogin berhasil! Selamat datang,", baris["nama"])

    if baris["peran"] == "admin":
        admin.menu_admin(baris["id"], baris["nama"])
    elif baris["peran"] == "tutor":
        menu_tutor.menu_tutor(baris["id"], baris["nama"])
    else:
        menu_siswa.menu_siswa(baris["id"], baris["nama"])


if __name__ == "__main__":
    main()
# pw siswa : 8NIbZOZ7
# pw tutor : xY6hqX0T