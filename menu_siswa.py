# ==========================================
# MENU SISWA
# ==========================================

import pengguna
import profil
import tryout_siswa


def menu_siswa(id_siswa, nama_siswa):
    while True:
        df = pengguna.muat()
        kelas = df.at[pengguna.cari_indeks(df, id_siswa), "kelas"]

        print("\n================================")
        print("          MENU SISWA")
        print("================================")
        print(f"Masuk sebagai: {nama_siswa} (Kelas {kelas})")
        print("1. Tryout")
        print("2. Profil")
        print("0. Logout")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tryout_siswa.menu_tryout(id_siswa, kelas)
        elif pilihan == "2":
            profil.menu_profil(id_siswa)
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")