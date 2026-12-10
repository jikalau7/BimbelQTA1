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
            print("Pilihan tidak valid!")# ==========================================
# MENU SISWA
# ==========================================

import absensi_siswa
import dashboard
import game_siswa
import latihan_siswa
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
        print("1. Dashboard")
        print("2. Tryout")
        print("3. Latihan Soal")
        print("4. Absensi")
        print("5. Vocabulary Game")
        print("6. Profil")
        print("0. Logout")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            dashboard.dashboard_siswa(id_siswa, kelas)
        elif pilihan == "2":
            tryout_siswa.menu_tryout(id_siswa, kelas)
        elif pilihan == "3":
            latihan_siswa.menu_latihan(id_siswa, kelas)
        elif pilihan == "4":
            absensi_siswa.menu_absensi_siswa(id_siswa, kelas)
        elif pilihan == "5":
            game_siswa.menu_game(id_siswa, kelas)
        elif pilihan == "6":
            profil.menu_profil(id_siswa)
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")
