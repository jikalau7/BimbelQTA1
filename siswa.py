
# ==================================
# SISTEM LEARNING MANAGEMENT BIMBEL QTA
# FITUR SISWA
# ==================================

# DATA AKUN SISWA
akun_siswa = {
    "siswa01": {
        "username": "siswa01",
        "password": "12345",
        "nama": "Ahmad Fauzan",
        "id": "S001"
    }
}

# DATA JADWAL
jadwal = [
    {"hari": "Senin", "mapel": "Matematika", "jam": "15.00 - 16.30", "mentor": "Pak Andi"},
    {"hari": "Rabu", "mapel": "Bahasa Inggris", "jam": "16.00 - 17.30", "mentor": "Bu Rina"},
    {"hari": "Jumat", "mapel": "IPA", "jam": "15.00 - 16.30", "mentor": "Pak Budi"}
]

# DATA ABSENSI
absensi = [
    {"tanggal": "03-11-2026", "mapel": "Matematika", "status": "Hadir"},
    {"tanggal": "05-11-2026", "mapel": "Bahasa Inggris", "status": "Izin"},
    {"tanggal": "07-11-2026", "mapel": "IPA", "status": "Hadir"}
]

# DATA PEMBAYARAN
pembayaran = [
    {"bulan": "November", "jumlah": 300000, "status": "Lunas"},
    {"bulan": "Desember", "jumlah": 300000, "status": "Belum Lunas"}
]


# ==================================
# FUNGSI LOGIN
# ==================================

def login():
    print("\n===== LOGIN SISWA BIMBEL QTA =====")

    username = input("Username : ")
    password = input("Password : ")

    if username in akun_siswa:
        if akun_siswa[username]["password"] == password:
            print("\nLogin berhasil!")
            print("Selamat datang,", akun_siswa[username]["nama"])
            return True
        else:
            print("Password salah!")
    else:
        print("Username tidak ditemukan!")

    return False


# ==================================
# FUNGSI MELIHAT JADWAL
# ==================================

def lihat_jadwal():
    print("\n===== JADWAL BELAJAR =====")

    for data in jadwal:
        print("----------------------------")
        print("Hari   :", data["hari"])
        print("Mapel  :", data["mapel"])
        print("Jam    :", data["jam"])
        print("Mentor :", data["mentor"])


# ==================================
# FUNGSI RIWAYAT ABSENSI
# ==================================

def lihat_absensi():
    print("\n===== RIWAYAT ABSENSI =====")

    for data in absensi:
        print("----------------------------")
        print("Tanggal :", data["tanggal"])
        print("Mapel   :", data["mapel"])
        print("Status  :", data["status"])


# ==================================
# FUNGSI STATUS PEMBAYARAN
# ==================================

def lihat_pembayaran():
    print("\n===== RIWAYAT PEMBAYARAN =====")

    for data in pembayaran:
        print("----------------------------")
        print("Bulan  :", data["bulan"])
        print("Jumlah : Rp", data["jumlah"])
        print("Status :", data["status"])


# ==================================
# MENU UTAMA SISWA
# ==================================

def menu_siswa():
    while True:
        print("\n===== MENU SISWA BIMBEL QTA =====")
        print("1. Lihat Jadwal Belajar")
        print("2. Lihat Riwayat Absensi")
        print("3. Lihat Status Pembayaran")
        print("4. Logout")

        pilihan = input("Pilih menu (1-4): ")

        if pilihan == "1":
            lihat_jadwal()

        elif pilihan == "2":
            lihat_absensi()

        elif pilihan == "3":
            lihat_pembayaran()

        elif pilihan == "4":
            print("\nAnda berhasil logout.")
            break

        else:
            print("\nPilihan tidak valid! Silakan pilih kembali.")


# ==================================
# PROGRAM UTAMA
# ==================================

print("================================")
print(" LEARNING MANAGEMENT SYSTEM")
print("          BIMBEL QTA")
print("================================")

if login():
    menu_siswa()
else:
    print("\nSilakan jalankan program kembali.")
