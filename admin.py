# ==========================================
# MODUL ADMIN
# Dashboard, kelola pengguna, kenaikan kelas, tryout, latihan, hasil,
# absensi, vocabulary, dan profil.
# ==========================================

from datetime import datetime, timedelta

import absensi
import konten
import kosakata
import penyimpanan as db
import pengguna
import profil
import rekap
from util import input_kelas, input_wajib

KOLOM_TAMPIL = ["id", "nama", "username", "email", "no_hp", "kelas", "status"]


def tampilkan(df):
    if df.empty:
        print("Data tidak ditemukan.")
    else:
        print(df[KOLOM_TAMPIL].to_string(index=False))


# ==========================================
# 1. DASHBOARD (F-02)
# ==========================================

def dashboard():
    df = pengguna.muat()
    siswa = df[df["peran"] == "siswa"]
    paket = konten.muat_paket()
    soal = konten.muat_soal()
    sesi = absensi.muat_sesi()
    pg = rekap.muat_pengerjaan()

    print("\n===== DASHBOARD ADMIN =====")
    print("Siswa aktif    :", (siswa["status"] == "aktif").sum())
    print("Siswa nonaktif :", (siswa["status"] == "nonaktif").sum())
    print("Alumni         :", (siswa["status"] == "alumni").sum())
    print("Tutor aktif    :", ((df["peran"] == "tutor") & (df["status"] == "aktif")).sum())
    print("Admin aktif    :", ((df["peran"] == "admin") & (df["status"] == "aktif")).sum())

    tryout = paket[paket["jenis"] == "tryout"]
    latihan = paket[paket["jenis"] == "latihan"]
    print(f"\nTryout         : {len(tryout)} (terbit {(tryout['status'] == 'terbit').sum()}, "
          f"draf {(tryout['status'] == 'draf').sum()}) | "
          f"{konten.muat_subtes()['id_paket'].isin(tryout['id_paket']).sum()} subtes | "
          f"{soal['id_paket'].isin(tryout['id_paket']).sum()} soal")
    print(f"Latihan        : {len(latihan)} | {soal['id_paket'].isin(latihan['id_paket']).sum()} soal")
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    print(f"Sesi absensi   : {len(sesi)} ({sesi['dibuat'].str.startswith(hari_ini).sum()} hari ini)")

    selesai = pg[pg["status"] == "selesai"]
    batas = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    unik = ["id_paket", "id_siswa", "percobaan_ke"]
    print("Pengerjaan 30 hari:", len(selesai[selesai["waktu_selesai"] >= batas].drop_duplicates(unik)),
          "(tryout + latihan)")

    aktif = siswa[siswa["status"] == "aktif"]
    if not aktif.empty:
        print("\nSiswa aktif per kelas:")
        per_kelas = aktif["kelas"].astype(int).value_counts().sort_index()
        for kelas, jumlah in per_kelas.items():
            print(f"  Kelas {kelas:<2} : {jumlah}")

    if not selesai.empty:
        terbaru = (selesai.groupby(unik)
                   .agg(skor=("skor", "mean"), waktu=("waktu_selesai", "max"))
                   .reset_index().sort_values("waktu", ascending=False).head(5)
                   .merge(paket[["id_paket", "judul"]], on="id_paket", how="left")
                   .merge(df[["id", "nama"]], left_on="id_siswa", right_on="id", how="left"))
        print("\nPengerjaan terbaru:")
        for _, r in terbaru.iterrows():
            print(f"  {r['nama']} | {r['judul']} | skor {r['skor']:.1f} | {r['waktu']}")

    if not siswa.empty:
        print("\nSiswa terbaru:")
        for _, r in siswa.tail(5).iloc[::-1].iterrows():
            print(f"  {r['nama']} | Kelas {r['kelas']} | {r['status']}")


# ==========================================
# 2. KELOLA PENGGUNA (F-03)
# ==========================================

def tambah(peran):
    print(f"\n=== TAMBAH {peran.upper()} ===")
    df = pengguna.muat()

    nama = input_wajib("Nama lengkap : ")
    username = input_wajib("Username     : ")
    if pengguna.username_dipakai(df, username):
        print("Username sudah digunakan!")
        return
    email = input("Email (boleh kosong): ").strip()
    no_hp = input("No HP (boleh kosong): ").strip()
    kelas = input_kelas("Kelas (4-12)  : ") if peran == "siswa" else ""

    sandi = pengguna.password_sementara()
    id_pengguna = pengguna.id_baru(df, peran)
    df = pengguna.tambah_baris(df, {
        "id": id_pengguna, "nama": nama, "username": username,
        "email": email, "no_hp": no_hp, "peran": peran, "kelas": kelas,
        "status": "aktif", "kata_sandi": pengguna.hash_password(sandi),
        "wajib_ganti": "ya"})
    pengguna.simpan(df)

    print(f"\n{peran.capitalize()} berhasil ditambahkan dengan ID {id_pengguna}.")
    print(f"Password sementara: {sandi}")
    print("Catat sekarang, password ini tidak akan ditampilkan lagi.")


def lihat(peran):
    print(f"\n=== DAFTAR {peran.upper()} ===")
    df = pengguna.muat()
    df = df[df["peran"] == peran]

    status = input("Filter status (aktif/nonaktif/alumni, Enter = semua): ").strip().lower()
    if status:
        df = df[df["status"] == status]
    if peran == "siswa":
        kelas = input("Filter kelas (Enter = semua): ").strip()
        if kelas:
            df = df[df["kelas"] == kelas]

    tampilkan(df)


def cari(peran):
    print(f"\n=== CARI {peran.upper()} ===")
    kata = input_wajib("Masukkan ID, nama, username, atau email: ")
    df = pengguna.muat()
    tampilkan(pengguna.cari_kata(df[df["peran"] == peran], kata))


def ubah(peran):
    print(f"\n=== UBAH DATA {peran.upper()} ===")
    id_pengguna = input_wajib("Masukkan ID: ")
    df = pengguna.muat()
    i = pengguna.cari_indeks(df, id_pengguna, peran)
    if i is None:
        print("Data tidak ditemukan!")
        return

    print("Tekan Enter jika tidak ingin mengubah data. (Peran tidak bisa diubah.)")
    baru = {}
    for kolom, label in [("nama", "Nama"), ("username", "Username"),
                         ("email", "Email"), ("no_hp", "No HP")]:
        baru[kolom] = input(f"{label} [{df.at[i, kolom]}]: ").strip()
    if peran == "siswa":
        baru["kelas"] = input(f"Kelas [{df.at[i, 'kelas']}]: ").strip()

    if baru["username"] and pengguna.username_dipakai(df, baru["username"], id_pengguna):
        print("Username sudah digunakan!")
        return
    if baru.get("kelas") and not (baru["kelas"].isdigit() and 4 <= int(baru["kelas"]) <= 12):
        print("Kelas harus angka 4 sampai 12!")
        return

    for kolom, nilai in baru.items():
        if nilai:
            df.at[i, kolom] = nilai
    pengguna.simpan(df)
    print("Data berhasil diperbarui!")


def ubah_status(peran, id_admin):
    print(f"\n=== UBAH STATUS {peran.upper()} ===")
    id_pengguna = input_wajib("Masukkan ID: ")
    df = pengguna.muat()
    i = pengguna.cari_indeks(df, id_pengguna, peran)
    if i is None:
        print("Data tidak ditemukan!")
        return
    if id_pengguna == id_admin:
        print("Anda tidak dapat mengubah status akun sendiri!")
        return

    print(f"Status saat ini: {df.at[i, 'status']}")
    pilihan = ["aktif", "nonaktif"] + (["alumni"] if peran == "siswa" else [])
    status = input_wajib(f"Status baru ({'/'.join(pilihan)}): ").lower()
    if status not in pilihan:
        print("Status tidak valid!")
        return

    df.at[i, "status"] = status
    pengguna.simpan(df)
    print("Status berhasil diubah! (Akun nonaktif/alumni tidak dapat login.)")


def reset_password(peran):
    print(f"\n=== RESET PASSWORD {peran.upper()} ===")
    id_pengguna = input_wajib("Masukkan ID: ")
    df = pengguna.muat()
    i = pengguna.cari_indeks(df, id_pengguna, peran)
    if i is None:
        print("Data tidak ditemukan!")
        return

    sandi = pengguna.password_sementara()
    df.at[i, "kata_sandi"] = pengguna.hash_password(sandi)
    df.at[i, "wajib_ganti"] = "ya"
    pengguna.simpan(df)
    print(f"Password sementara untuk {df.at[i, 'nama']}: {sandi}")
    print("Pengguna wajib menggantinya saat login pertama.")


def menu_kelola(peran, id_admin):
    while True:
        print(f"\n=== KELOLA {peran.upper()} ===")
        print("1. Tambah")
        print("2. Lihat")
        print("3. Cari")
        print("4. Ubah data")
        print("5. Ubah status (aktif / nonaktif" + (" / alumni)" if peran == "siswa" else ")"))
        print("6. Reset password")
        print("0. Kembali")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tambah(peran)
        elif pilihan == "2":
            lihat(peran)
        elif pilihan == "3":
            cari(peran)
        elif pilihan == "4":
            ubah(peran)
        elif pilihan == "5":
            ubah_status(peran, id_admin)
        elif pilihan == "6":
            reset_password(peran)
        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak valid!")


# ==========================================
# 3. KENAIKAN KELAS (F-04)
# ==========================================

def kenaikan_kelas():
    print("\n===== KENAIKAN KELAS =====")
    df = pengguna.muat()

    aktif = (df["peran"] == "siswa") & (df["status"] == "aktif")
    lulus = aktif & (df["kelas"] == "12")
    naik = aktif & ~lulus
    tetap = (df["peran"] == "siswa").sum() - aktif.sum()

    print("Pratinjau (belum ada data yang diubah):")
    print("  Naik kelas :", naik.sum())
    print("  Jadi alumni:", lulus.sum())
    print("  Tidak berubah (nonaktif/alumni):", tetap)

    if aktif.sum() == 0:
        print("Tidak ada siswa aktif.")
        return

    print("\nKelas sekarang -> menjadi:")
    per_kelas = df.loc[aktif, "kelas"].astype(int).value_counts().sort_index()
    for kelas, jumlah in per_kelas.items():
        tujuan = "Alumni" if kelas == 12 else f"Kelas {kelas + 1}"
        print(f"  Kelas {kelas:<2} ({jumlah} siswa) -> {tujuan}")

    print("\nTindakan ini mengubah semua siswa aktif sekaligus dan tidak punya tombol batalkan.")
    if input("Ketik NAIKKAN KELAS untuk konfirmasi: ").strip() != "NAIKKAN KELAS":
        print("Dibatalkan.")
        return

    cadangan = db.buat_cadangan(pengguna.FILE)
    df.loc[naik, "kelas"] = (df.loc[naik, "kelas"].astype(int) + 1).astype(str)
    df.loc[lulus, "status"] = "alumni"
    pengguna.simpan(df)

    print("Kenaikan kelas berhasil!")
    print("Cadangan data sebelum perubahan:", cadangan)


# ==========================================
# MENU UTAMA ADMIN
# ==========================================

def menu_admin(id_admin, nama_admin):
    while True:
        print("\n================================")
        print("          MENU ADMIN")
        print("================================")
        print("Masuk sebagai:", nama_admin)
        print("1. Dashboard")
        print("2. Kelola Siswa")
        print("3. Kelola Tutor")
        print("4. Kelola Admin")
        print("5. Kenaikan Kelas")
        print("6. Tryout")
        print("7. Latihan Soal")
        print("8. Hasil dan Peringkat")
        print("9. Absensi")
        print("10. Vocabulary")
        print("11. Profil")
        print("0. Logout")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            dashboard()
        elif pilihan == "2":
            menu_kelola("siswa", id_admin)
        elif pilihan == "3":
            menu_kelola("tutor", id_admin)
        elif pilihan == "4":
            menu_kelola("admin", id_admin)
        elif pilihan == "5":
            kenaikan_kelas()
        elif pilihan == "6":
            konten.menu_konten("tryout", id_admin, "admin")
        elif pilihan == "7":
            konten.menu_konten("latihan", id_admin, "admin")
        elif pilihan == "8":
            rekap.menu_rekap(id_admin, "admin")
        elif pilihan == "9":
            absensi.menu_absensi(id_admin, "admin")
        elif pilihan == "10":
            kosakata.menu_kosakata()
        elif pilihan == "11":
            profil.menu_profil(id_admin)
        elif pilihan == "0":
            print("Berhasil logout!")
            break
        else:
            print("Pilihan tidak valid!")