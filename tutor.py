# ==========================================
# SISTEM ADMINISTRASI BIMBEL QTA
# MODUL TUTOR
# ==========================================

import penyimpanan as db

# DATA TUTOR
data_tutor = [
    {"id": "T001", "nama": "Andi",
     "no_hp": "081234567890", "mapel": "Matematika"},

    {"id": "T002", "nama": "Budi",
     "no_hp": "082345678901", "mapel": "Bahasa Inggris"}
]

# DATA SISWA
data_siswa = [
    {"id": "S001", "nama": "Ahmad Fauzan",
     "no_hp": "081111111111"},

    {"id": "S002", "nama": "Dina",
     "no_hp": "082222222222"}
]

# DATA JADWAL
data_jadwal = [
    {"id_jadwal": "J001", "id_tutor": "T001",
     "mapel": "Matematika", "hari": "Senin",
     "jam": "15:00"},

    {"id_jadwal": "J002", "id_tutor": "T002",
     "mapel": "Bahasa Inggris", "hari": "Selasa",
     "jam": "16:00"}
]

# RIWAYAT PERUBAHAN JADWAL
riwayat_jadwal = [
    {"id_jadwal": "J001", "id_tutor": "T001",
     "hari_lama": "Minggu", "jam_lama": "14:00",
     "hari_baru": "Senin", "jam_baru": "15:00"}
]

# DATA ABSENSI
data_absensi = []

# MUAT DATA DARI CSV (kalau file belum ada, data di atas jadi data awal)
db.muat("tutor.csv", db.KOLOM_TUTOR, data_tutor)
db.muat("siswa.csv", db.KOLOM_SISWA, data_siswa)
db.muat("jadwal.csv", db.KOLOM_JADWAL, data_jadwal)
db.muat("riwayat_jadwal.csv", db.KOLOM_RIWAYAT_JADWAL, riwayat_jadwal)
db.muat("absensi.csv", db.KOLOM_ABSENSI, data_absensi)


# ==========================================
# 1. CARI DATA TUTOR
# ==========================================

def cari_tutor():
    print("\n===== CARI DATA TUTOR =====")

    kata_kunci = input("Masukkan ID atau nama tutor: ").lower()

    ditemukan = False

    for tutor in data_tutor:
        if (kata_kunci in tutor["id"].lower()
                or kata_kunci in tutor["nama"].lower()):

            print("-------------------------")
            print("ID Tutor :", tutor["id"])
            print("Nama     :", tutor["nama"])
            print("No HP    :", tutor["no_hp"])
            print("Mapel    :", tutor["mapel"])

            ditemukan = True

    if ditemukan == False:
        print("Data tutor tidak ditemukan!")


# ==========================================
# 2. CARI DATA SISWA
# ==========================================

def cari_siswa():
    print("\n===== CARI DATA SISWA =====")

    kata_kunci = input("Masukkan ID atau nama siswa: ").lower()

    ditemukan = False

    for siswa in data_siswa:
        if (kata_kunci in siswa["id"].lower()
                or kata_kunci in siswa["nama"].lower()):

            print("-------------------------")
            print("ID Siswa :", siswa["id"])
            print("Nama     :", siswa["nama"])
            print("No HP    :", siswa["no_hp"])

            ditemukan = True

    if ditemukan == False:
        print("Data siswa tidak ditemukan!")


# ==========================================
# 3. LIHAT JADWAL MENGAJAR
# ==========================================

def lihat_jadwal(id_tutor):
    print("\n===== JADWAL MENGAJAR =====")

    ditemukan = False

    for jadwal in data_jadwal:
        if jadwal["id_tutor"] == id_tutor:

            print("-------------------------")
            print("ID Jadwal :", jadwal["id_jadwal"])
            print("Mapel     :", jadwal["mapel"])
            print("Hari      :", jadwal["hari"])
            print("Jam       :", jadwal["jam"])

            ditemukan = True

    if ditemukan == False:
        print("Belum ada jadwal mengajar!")


# ==========================================
# 4. INFORMASI PERUBAHAN JADWAL
# ==========================================

def perubahan_jadwal(id_tutor):
    print("\n===== INFORMASI PERUBAHAN JADWAL =====")

    ditemukan = False

    for perubahan in riwayat_jadwal:
        if perubahan["id_tutor"] == id_tutor:

            print("-------------------------")
            print("ID Jadwal :", perubahan["id_jadwal"])

            print("Jadwal Lama :",
                  perubahan["hari_lama"],
                  perubahan["jam_lama"])

            print("Jadwal Baru :",
                  perubahan["hari_baru"],
                  perubahan["jam_baru"])

            ditemukan = True

    if ditemukan == False:
        print("Belum ada perubahan jadwal.")


# ==========================================
# 5. CATAT KEHADIRAN SISWA
# ==========================================

def absensi_siswa(id_tutor):
    print("\n===== ABSENSI SISWA =====")

    id_siswa = input("Masukkan ID Siswa: ")

    nama = ""
    ditemukan = False

    for siswa in data_siswa:
        if siswa["id"] == id_siswa:
            nama = siswa["nama"]
            ditemukan = True

    if ditemukan == False:
        print("Siswa tidak ditemukan!")
        return

    lihat_jadwal(id_tutor)

    id_jadwal = input("Masukkan ID Jadwal: ")

    jadwal_valid = False

    for jadwal in data_jadwal:
        if (jadwal["id_jadwal"] == id_jadwal
                and jadwal["id_tutor"] == id_tutor):
            jadwal_valid = True

    if jadwal_valid == False:
        print("Jadwal tidak ditemukan!")
        return

    tanggal = input("Tanggal pertemuan: ")

    print("\nStatus Kehadiran")
    print("1. Hadir")
    print("2. Izin")
    print("3. Tidak Hadir")

    pilihan = input("Pilih status: ")

    if pilihan == "1":
        status = "Hadir"
    elif pilihan == "2":
        status = "Izin"
    elif pilihan == "3":
        status = "Tidak Hadir"
    else:
        print("Pilihan tidak valid!")
        return

    absensi_baru = {
        "jenis": "Siswa",
        "id_pengguna": id_siswa,
        "nama": nama,
        "id_jadwal": id_jadwal,
        "tanggal": tanggal,
        "status": status
    }

    data_absensi.append(absensi_baru)
    db.simpan("absensi.csv", db.KOLOM_ABSENSI, data_absensi)

    print("Absensi siswa berhasil dicatat!")


# ==========================================
# 6. CATAT KEHADIRAN TUTOR
# ==========================================

def absensi_tutor(id_tutor):
    print("\n===== ABSENSI TUTOR =====")

    nama = ""

    for tutor in data_tutor:
        if tutor["id"] == id_tutor:
            nama = tutor["nama"]

    lihat_jadwal(id_tutor)

    id_jadwal = input("Masukkan ID Jadwal: ")

    jadwal_valid = False

    for jadwal in data_jadwal:
        if (jadwal["id_jadwal"] == id_jadwal
                and jadwal["id_tutor"] == id_tutor):
            jadwal_valid = True

    if jadwal_valid == False:
        print("Jadwal tidak ditemukan!")
        return

    tanggal = input("Tanggal pertemuan: ")

    print("\nStatus Kehadiran")
    print("1. Hadir")
    print("2. Izin")
    print("3. Tidak Hadir")

    pilihan = input("Pilih status: ")

    if pilihan == "1":
        status = "Hadir"
    elif pilihan == "2":
        status = "Izin"
    elif pilihan == "3":
        status = "Tidak Hadir"
    else:
        print("Pilihan tidak valid!")
        return

    absensi_baru = {
        "jenis": "Tutor",
        "id_pengguna": id_tutor,
        "nama": nama,
        "id_jadwal": id_jadwal,
        "tanggal": tanggal,
        "status": status
    }

    data_absensi.append(absensi_baru)
    db.simpan("absensi.csv", db.KOLOM_ABSENSI, data_absensi)

    print("Absensi tutor berhasil dicatat!")


# ==========================================
# 7. LIHAT RIWAYAT ABSENSI
# ==========================================

def riwayat_absensi(id_tutor):
    print("\n===== RIWAYAT ABSENSI =====")

    ditemukan = False

    for absensi in data_absensi:

        for jadwal in data_jadwal:
            if (jadwal["id_jadwal"] == absensi["id_jadwal"]
                    and jadwal["id_tutor"] == id_tutor):

                print("-------------------------")
                print("Jenis     :", absensi["jenis"])
                print("Nama      :", absensi["nama"])
                print("ID Jadwal :", absensi["id_jadwal"])
                print("Tanggal   :", absensi["tanggal"])
                print("Status    :", absensi["status"])

                ditemukan = True

    if ditemukan == False:
        print("Belum ada riwayat absensi!")


# ==========================================
# MENU UTAMA TUTOR
# ==========================================

def menu_tutor():

    print("\n===== LOGIN TUTOR =====")

    id_tutor = input("Masukkan ID Tutor: ")

    nama_tutor = ""
    ditemukan = False

    for tutor in data_tutor:
        if tutor["id"] == id_tutor:
            nama_tutor = tutor["nama"]
            ditemukan = True

    if ditemukan == False:
        print("ID Tutor tidak ditemukan!")
        return

    while True:

        print("\n====================================")
        print("          BIMBEL QTA")
        print("             TUTOR")
        print("====================================")
        print("Nama Tutor :", nama_tutor)
        print("------------------------------------")

        print("1. Cari Data Tutor")
        print("2. Cari Data Siswa")
        print("3. Lihat Jadwal Mengajar")
        print("4. Informasi Perubahan Jadwal")
        print("5. Catat Kehadiran Siswa")
        print("6. Catat Kehadiran Tutor")
        print("7. Lihat Riwayat Absensi")
        print("8. Keluar")

        print("------------------------------------")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            cari_tutor()

        elif pilihan == "2":
            cari_siswa()

        elif pilihan == "3":
            lihat_jadwal(id_tutor)

        elif pilihan == "4":
            perubahan_jadwal(id_tutor)

        elif pilihan == "5":
            absensi_siswa(id_tutor)

        elif pilihan == "6":
            absensi_tutor(id_tutor)

        elif pilihan == "7":
            riwayat_absensi(id_tutor)

        elif pilihan == "8":
            print("Berhasil keluar dari menu Tutor!")
            break

        else:
            print("Pilihan tidak valid!")


if __name__ == "__main__":
    menu_tutor()