import penyimpanan as db
from login import login1
from siswa import akun_siswa
from tutor import data_absensi, data_jadwal, data_siswa, data_tutor

# Data admin (dimuat dari data/admin.csv)
data_admin = []
db.muat("admin.csv", db.KOLOM_ADMIN, data_admin)


# Fungsi simpan ke CSV (dipanggil setelah tambah/ubah/hapus)
def simpan_admin():
    db.simpan("admin.csv", db.KOLOM_ADMIN, data_admin)


def simpan_siswa():
    db.simpan("siswa.csv", db.KOLOM_SISWA, data_siswa)
    db.simpan_akun("akun_siswa.csv", db.KOLOM_AKUN_SISWA, akun_siswa)


def simpan_tutor():
    db.simpan("tutor.csv", db.KOLOM_TUTOR, data_tutor)


# Fungsi untuk input yang wajib diisi
def input_wajib(pesan):
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("Input tidak boleh kosong!")


# Fungsi mencari admin berdasarkan ID
def cari_admin(id_admin):
    for admin in data_admin:
        if admin["id"] == id_admin:
            return admin
    return None


# 1. TAMBAH DATA ADMIN
def tambah_admin():
    print("\n=== TAMBAH DATA ADMIN ===")

    id_admin = input_wajib("ID Admin: ")

    if cari_admin(id_admin):
        print("ID admin sudah digunakan!")
        return

    username = input_wajib("Username: ")

    for admin in data_admin:
        if admin["username"].lower() == username.lower():
            print("Username sudah digunakan!")
            return

    admin_baru = {
        "id": id_admin,
        "nama": input_wajib("Nama Admin: "),
        "username": username,
        "jabatan": input_wajib("Jabatan: ")
    }

    data_admin.append(admin_baru)
    print("Data admin berhasil ditambahkan!")


# 2. LIHAT DATA ADMIN
def lihat_admin():
    print("\n=== DAFTAR DATA ADMIN ===")

    if not data_admin:
        print("Belum ada data admin.")
        return

    for nomor, admin in enumerate(data_admin, start=1):
        print(f"\nData Admin ke-{nomor}")
        print("ID       :", admin["id"])
        print("Nama     :", admin["nama"])
        print("Username :", admin["username"])
        print("Jabatan  :", admin["jabatan"])


# 3. UBAH DATA ADMIN
def ubah_admin():
    print("\n=== UBAH DATA ADMIN ===")

    id_admin = input_wajib("Masukkan ID Admin: ")
    admin = cari_admin(id_admin)

    if admin is None:
        print("Admin tidak ditemukan!")
        return

    print("Tekan Enter jika tidak ingin mengubah data.")

    nama = input(f"Nama [{admin['nama']}]: ").strip()
    username = input(f"Username [{admin['username']}]: ").strip()
    jabatan = input(f"Jabatan [{admin['jabatan']}]: ").strip()

    if username:
        for data in data_admin:
            if data["username"].lower() == username.lower() and data["id"] != id_admin:
                print("Username sudah digunakan!")
                return

    if nama:
        admin["nama"] = nama

    if username:
        admin["username"] = username

    if jabatan:
        admin["jabatan"] = jabatan

    print("Data admin berhasil diperbarui!")


# 4. HAPUS DATA ADMIN
def hapus_admin():
    print("\n=== HAPUS DATA ADMIN ===")

    id_admin = input_wajib("Masukkan ID Admin: ")
    admin = cari_admin(id_admin)

    if admin is None:
        print("Admin tidak ditemukan!")
        return

    konfirmasi = input(
        f"Yakin ingin menghapus {admin['nama']}? (y/n): "
    ).lower()

    if konfirmasi == "y":
        data_admin.remove(admin)
        print("Data admin berhasil dihapus!")
    else:
        print("Penghapusan dibatalkan.")


# 5. CARI DATA ADMIN
def cari_admin_menu():
    print("\n=== CARI DATA ADMIN ===")

    kata = input_wajib("Masukkan ID, nama, atau username: ").lower()

    hasil = []

    for admin in data_admin:
        if (kata in admin["id"].lower()
                or kata in admin["nama"].lower()
                or kata in admin["username"].lower()):
            hasil.append(admin)

    if not hasil:
        print("Data admin tidak ditemukan!")
        return

    for admin in hasil:
        print("\nID       :", admin["id"])
        print("Nama     :", admin["nama"])
        print("Username :", admin["username"])
        print("Jabatan  :", admin["jabatan"])


# FUNGSI KELOLA SISWA
def cari_siswa(id_siswa):
    for siswa in data_siswa:
        if siswa["id"] == id_siswa:
            return siswa
    return None


def akun_siswa_berdasarkan_id(id_siswa):
    for akun in akun_siswa.values():
        if akun["id"] == id_siswa:
            return akun
    return None


def username_tersedia(username, akun_lama=None):
    return all(
        nama.lower() != username.lower()
        for nama, akun in akun_siswa.items()
        if akun is not akun_lama
    )


def tambah_siswa():
    print("\n=== TAMBAH DATA SISWA ===")
    id_siswa = input_wajib("ID Siswa: ")

    if cari_siswa(id_siswa):
        print("ID siswa sudah digunakan!")
        return

    username = input_wajib("Username siswa: ")
    if not username_tersedia(username):
        print("Username sudah digunakan!")
        return

    siswa_baru = {
        "id": id_siswa,
        "nama": input_wajib("Nama Siswa: "),
        "no_hp": input_wajib("No HP: ")
    }
    password = input_wajib("Password siswa: ")

    data_siswa.append(siswa_baru)
    akun_siswa[username] = {
        "username": username,
        "password": password,
        "nama": siswa_baru["nama"],
        "id": id_siswa
    }
    print("Data siswa berhasil ditambahkan!")


def lihat_siswa():
    print("\n=== DAFTAR DATA SISWA ===")
    if not data_siswa:
        print("Belum ada data siswa.")
        return

    for nomor, siswa in enumerate(data_siswa, start=1):
        akun = akun_siswa_berdasarkan_id(siswa["id"])
        print(f"\nData Siswa ke-{nomor}")
        print("ID       :", siswa["id"])
        print("Nama     :", siswa["nama"])
        print("No HP    :", siswa["no_hp"])
        print("Username :", akun["username"] if akun else "-")


def ubah_siswa():
    print("\n=== UBAH DATA SISWA ===")
    id_siswa = input_wajib("Masukkan ID Siswa: ")
    siswa = cari_siswa(id_siswa)
    if siswa is None:
        print("Siswa tidak ditemukan!")
        return

    akun = akun_siswa_berdasarkan_id(id_siswa)
    print("Tekan Enter jika tidak ingin mengubah data.")
    nama = input(f"Nama [{siswa['nama']}]: ").strip()
    no_hp = input(f"No HP [{siswa['no_hp']}]: ").strip()
    username_lama = akun["username"] if akun else ""
    username = input(f"Username [{username_lama or '-'}]: ").strip()
    password = input("Password baru (kosongkan jika tetap): ").strip()

    if username and not username_tersedia(username, akun):
        print("Username sudah digunakan!")
        return
    if username and akun is None and not password:
        print("Password wajib diisi untuk membuat akun login siswa.")
        return

    if nama:
        siswa["nama"] = nama
    if no_hp:
        siswa["no_hp"] = no_hp

    if akun:
        if username and username != username_lama:
            del akun_siswa[username_lama]
            akun["username"] = username
            akun_siswa[username] = akun
        if password:
            akun["password"] = password
        akun["nama"] = siswa["nama"]
    elif username:
        akun_siswa[username] = {
            "username": username,
            "password": password,
            "nama": siswa["nama"],
            "id": id_siswa
        }

    print("Data siswa berhasil diperbarui!")


def hapus_siswa():
    print("\n=== HAPUS DATA SISWA ===")
    id_siswa = input_wajib("Masukkan ID Siswa: ")
    siswa = cari_siswa(id_siswa)
    if siswa is None:
        print("Siswa tidak ditemukan!")
        return

    if any(
        absensi.get("jenis") == "Siswa"
        and absensi.get("id_pengguna") == id_siswa
        for absensi in data_absensi
    ):
        print("Siswa tidak dapat dihapus karena memiliki riwayat absensi.")
        return

    if input(f"Yakin ingin menghapus {siswa['nama']}? (y/n): ").strip().lower() == "y":
        data_siswa.remove(siswa)
        akun = akun_siswa_berdasarkan_id(id_siswa)
        if akun:
            del akun_siswa[akun["username"]]
        print("Data siswa berhasil dihapus!")
    else:
        print("Penghapusan dibatalkan.")


def cari_siswa_menu():
    print("\n=== CARI DATA SISWA ===")
    kata = input_wajib("Masukkan ID, nama, atau username: ").lower()
    hasil = []
    for siswa in data_siswa:
        akun = akun_siswa_berdasarkan_id(siswa["id"])
        username = akun["username"] if akun else ""
        if (kata in siswa["id"].lower()
                or kata in siswa["nama"].lower()
                or kata in username.lower()):
            hasil.append((siswa, username))

    if not hasil:
        print("Data siswa tidak ditemukan!")
        return

    for siswa, username in hasil:
        print("\nID       :", siswa["id"])
        print("Nama     :", siswa["nama"])
        print("No HP    :", siswa["no_hp"])
        print("Username :", username or "-")


def menu_siswa_admin():
    while True:
        print("\n=== KELOLA DATA SISWA ===")
        print("1. Tambah Data Siswa")
        print("2. Lihat Data Siswa")
        print("3. Ubah Data Siswa")
        print("4. Hapus Data Siswa")
        print("5. Cari Data Siswa")
        print("0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tambah_siswa()
        elif pilihan == "2":
            lihat_siswa()
        elif pilihan == "3":
            ubah_siswa()
        elif pilihan == "4":
            hapus_siswa()
        elif pilihan == "5":
            cari_siswa_menu()
        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak valid!")

        simpan_siswa()


# FUNGSI KELOLA TUTOR
def cari_tutor(id_tutor):
    for tutor in data_tutor:
        if tutor["id"] == id_tutor:
            return tutor
    return None


def tambah_tutor():
    print("\n=== TAMBAH DATA TUTOR ===")
    id_tutor = input_wajib("ID Tutor: ")
    if cari_tutor(id_tutor):
        print("ID tutor sudah digunakan!")
        return

    data_tutor.append({
        "id": id_tutor,
        "nama": input_wajib("Nama Tutor: "),
        "no_hp": input_wajib("No HP: "),
        "mapel": input_wajib("Mata Pelajaran: ")
    })
    print("Data tutor berhasil ditambahkan!")


def lihat_tutor():
    print("\n=== DAFTAR DATA TUTOR ===")
    if not data_tutor:
        print("Belum ada data tutor.")
        return

    for nomor, tutor in enumerate(data_tutor, start=1):
        print(f"\nData Tutor ke-{nomor}")
        print("ID     :", tutor["id"])
        print("Nama   :", tutor["nama"])
        print("No HP  :", tutor["no_hp"])
        print("Mapel  :", tutor["mapel"])


def ubah_tutor():
    print("\n=== UBAH DATA TUTOR ===")
    id_tutor = input_wajib("Masukkan ID Tutor: ")
    tutor = cari_tutor(id_tutor)
    if tutor is None:
        print("Tutor tidak ditemukan!")
        return

    print("Tekan Enter jika tidak ingin mengubah data.")
    nama = input(f"Nama [{tutor['nama']}]: ").strip()
    no_hp = input(f"No HP [{tutor['no_hp']}]: ").strip()
    mapel = input(f"Mapel [{tutor['mapel']}]: ").strip()
    if nama:
        tutor["nama"] = nama
    if no_hp:
        tutor["no_hp"] = no_hp
    if mapel:
        tutor["mapel"] = mapel
    print("Data tutor berhasil diperbarui!")


def hapus_tutor():
    print("\n=== HAPUS DATA TUTOR ===")
    id_tutor = input_wajib("Masukkan ID Tutor: ")
    tutor = cari_tutor(id_tutor)
    if tutor is None:
        print("Tutor tidak ditemukan!")
        return

    if any(jadwal["id_tutor"] == id_tutor for jadwal in data_jadwal):
        print("Tutor tidak dapat dihapus karena masih memiliki jadwal mengajar.")
        return

    if input(f"Yakin ingin menghapus {tutor['nama']}? (y/n): ").strip().lower() == "y":
        data_tutor.remove(tutor)
        print("Data tutor berhasil dihapus!")
    else:
        print("Penghapusan dibatalkan.")


def cari_tutor_menu():
    print("\n=== CARI DATA TUTOR ===")
    kata = input_wajib("Masukkan ID, nama, atau mapel: ").lower()
    hasil = [
        tutor for tutor in data_tutor
        if kata in tutor["id"].lower()
        or kata in tutor["nama"].lower()
        or kata in tutor["mapel"].lower()
    ]
    if not hasil:
        print("Data tutor tidak ditemukan!")
        return

    for tutor in hasil:
        print("\nID     :", tutor["id"])
        print("Nama   :", tutor["nama"])
        print("No HP  :", tutor["no_hp"])
        print("Mapel  :", tutor["mapel"])


def menu_tutor_admin():
    while True:
        print("\n=== KELOLA DATA TUTOR ===")
        print("1. Tambah Data Tutor")
        print("2. Lihat Data Tutor")
        print("3. Ubah Data Tutor")
        print("4. Hapus Data Tutor")
        print("5. Cari Data Tutor")
        print("0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tambah_tutor()
        elif pilihan == "2":
            lihat_tutor()
        elif pilihan == "3":
            ubah_tutor()
        elif pilihan == "4":
            hapus_tutor()
        elif pilihan == "5":
            cari_tutor_menu()
        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak valid!")

        simpan_tutor()


# MENU UTAMA ADMIN
def menu_admin():
    while True:
        print("\n================================")
        print("          MENU ADMIN")
        print("================================")
        print("1. Kelola Admin")
        print("2. Kelola Siswa")
        print("3. Kelola Tutor")
        print("0. Logout")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            menu_kelola_admin()
        elif pilihan == "2":
            menu_siswa_admin()
        elif pilihan == "3":
            menu_tutor_admin()
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")


def menu_kelola_admin():
    while True:
        print("\n=== KELOLA DATA ADMIN ===")
        print("1. Tambah Data Admin")
        print("2. Lihat Data Admin")
        print("3. Ubah Data Admin")
        print("4. Hapus Data Admin")
        print("5. Cari Data Admin")
        print("0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tambah_admin()
        elif pilihan == "2":
            lihat_admin()
        elif pilihan == "3":
            ubah_admin()
        elif pilihan == "4":
            hapus_admin()
        elif pilihan == "5":
            cari_admin_menu()
        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak valid!")

        simpan_admin()


# PROGRAM UTAMA
def main():
    print("\n================================")
    print("        LOGIN BIMBEL QTA")
    print("================================")

    username = input("Masukkan username: ")
    password = input("Masukkan password: ")

    if login1(username, password):
        print("\nLogin berhasil!")
        menu_admin()

    else:
        print("\nLogin gagal! Username atau password salah.")


if __name__ == "__main__":
    main()