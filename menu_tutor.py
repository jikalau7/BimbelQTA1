# ==========================================
# MENU TUTOR
# Memakai modul yang sama dengan admin, dibatasi ke konten milik tutor sendiri.
# ==========================================

import konten
import profil
import rekap


def menu_tutor(id_tutor, nama_tutor):
    while True:
        print("\n================================")
        print("          MENU TUTOR")
        print("================================")
        print("Masuk sebagai:", nama_tutor)
        print("1. Tryout")
        print("2. Hasil dan Peringkat")
        print("3. Profil")
        print("0. Logout")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            konten.menu_konten("tryout", id_tutor, "tutor")
        elif pilihan == "2":
            rekap.menu_rekap(id_tutor, "tutor")
        elif pilihan == "3":
            profil.menu_profil(id_tutor)
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")