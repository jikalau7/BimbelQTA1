
from login import login1

# Penyimpanan data admin sementara
data_admin = []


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


# MENU KELOLA ADMIN
def menu_admin():
    while True:
        print("\n================================")
        print("       MENU KELOLA ADMIN")
        print("================================")
        print("1. Tambah Data Admin")
        print("2. Lihat Data Admin")
        print("3. Ubah Data Admin")
        print("4. Hapus Data Admin")
        print("5. Cari Data Admin")
        print("0. Logout")

        pilihan = input("Pilih menu: ")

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
            print("Berhasil logout!")
            break

        else:
            print("Pilihan tidak valid!")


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
