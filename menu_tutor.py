# ==========================================
# MENU TUTOR
# Memakai modul yang sama dengan admin, dibatasi ke konten milik tutor sendiri.
# Bank kosakata dikelola bersama oleh semua tutor dan admin.
# ==========================================

import absensi
import dashboard
import konten
import kosakata
import profil
import rekap


def menu_tutor(id_tutor, nama_tutor):
    while True:
        print("\n================================")
        print("          MENU TUTOR")
        print("================================")
        print("Masuk sebagai:", nama_tutor)
        print("1. Dashboard")
        print("2. Tryout")
        print("3. Latihan Soal")
        print("4. Hasil dan Peringkat")
        print("5. Absensi")
        print("6. Vocabulary (bank kosakata)")
        print("7. Profil")
        print("0. Logout")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            dashboard.dashboard_tutor(id_tutor)
        elif pilihan == "2":
            konten.menu_konten("tryout", id_tutor, "tutor")
        elif pilihan == "3":
            konten.menu_konten("latihan", id_tutor, "tutor")
        elif pilihan == "4":
            rekap.menu_rekap(id_tutor, "tutor")
        elif pilihan == "5":
            absensi.menu_absensi(id_tutor, "tutor")
        elif pilihan == "6":
            kosakata.menu_kosakata()
        elif pilihan == "7":
            profil.menu_profil(id_tutor)
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")
