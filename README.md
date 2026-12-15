LMS Bimbel QTA (CLI) - Modul Admin

Aplikasi berbasis terminal (Python). Data disimpan sebagai file CSV di folder data/ dan diolah dengan pandas.

Menjalankan
```powershell
python -m pip install -r requirements.txt
python main.py
```

Saat pertama dijalankan, program membuat akun admin dengan password sementara yang ditampilkan satu kali di layar (wajib diganti saat login pertama).

## Akun demo

Data contoh sudah tersedia di folder `data/`. Gunakan akun berikut untuk mencoba menu berdasarkan peran:

| Peran | Username | Password |
|---|---|---|
| Admin | `admin` | `AdminDemo2026!` |
| Tutor | `rina` | `TutorDemo2026!` |
| Siswa kelas 7 | `alya` | `SiswaDemo2026!` |
| Siswa kelas 7 | `bima` | `SiswaDemo2026!` |
| Siswa kelas 7 | `citra` | `SiswaDemo2026!` |

Akun dan password tersebut hanya untuk demo lokal, bukan untuk penggunaan produksi. Password tersimpan sebagai hash di `data/pengguna.csv`.

## Data demo

CSV berisi contoh tryout matematika dan bahasa Inggris, latihan dengan tipe soal pilihan ganda/pilihan jamak/tabel benar-salah, hasil pengerjaan beberapa siswa, riwayat absensi, serta kosakata dan skor Vocabulary Game untuk kedua bahasa. Untuk mencoba absen langsung, tutor dapat membuat sesi dan kode baru dari menu **Absensi** karena kode pada riwayat demo sudah kedaluwarsa.

Struktur
File	Isi
main.py	Login dan pengarah menu per peran
admin.py	Menu admin, dashboard, kelola pengguna, kenaikan kelas
konten.py	Tryout dan latihan: pengaturan, subtes, soal, publikasi, arsip
rekap.py	Hasil dan peringkat tryout, statistik latihan
absensi.py	Sesi absensi, kode 5 menit, kehadiran, rekap 30 hari
kosakata.py	Bank kosakata dan impor massal
menu_tutor.py	Menu tutor: dashboard, tryout, latihan, hasil, absensi, vocabulary, profil
menu_siswa.py	Menu siswa: dashboard, tryout, latihan, absensi, game, profil
tryout_siswa.py	Siswa mengerjakan tryout per subtes, hasil, pembahasan
latihan_siswa.py	Siswa mengerjakan latihan: periksa jawaban, timer, ulangi
absensi_siswa.py	Siswa absen dengan kode, riwayat, persentase 30 hari
game_siswa.py	Vocabulary Game, peringkat kelas, riwayat
dashboard.py	Dashboard tutor (grafik tryout per bulan) dan siswa
profil.py	Lihat akun, ubah username, ganti password (semua peran)
pengguna.py	Tabel pengguna, hash password, pencarian
penilaian.py	Aturan nilai per jenis soal
penyimpanan.py	Baca/tulis CSV dengan pandas, kolom semua tabel
util.py	Fungsi input dan tampilan bersama
Tabel (folder data/)

pengguna, paket_soal, subtes, soal, pengerjaan, sesi_absensi, kehadiran, kosakata, skor_game. Tabel pengerjaan ditulis oleh siswa saat mengerjakan tryout; rekap admin/tutor membacanya. Format jawaban dan kunci dijelaskan di komentar penilaian.py.

## Alur fungsi aplikasi

### Alur login bersama

```text
main.py: main()
  -> pengguna.buat_admin_awal()
  -> main.py: login()
       -> pengguna.muat()
       -> pengguna.cek_login()
            -> pengguna.cek_password()
  -> cek status akun (harus "aktif")
  -> jika wajib_ganti == "ya":
       -> profil.ganti_password(id, wajib=True)
  -> arahkan berdasarkan peran:
       admin -> admin.menu_admin(id, nama)
       tutor -> menu_tutor.menu_tutor(id, nama)
       siswa -> menu_siswa.menu_siswa(id, nama)
```

`login()` memberi maksimal tiga percobaan. Akun nonaktif/alumni tidak dapat masuk. Jika proses ganti password sementara tidak berhasil, alur berhenti sebelum masuk ke menu role.

### Admin

Setelah `main.main()` memanggil `admin.menu_admin()`, admin memilih salah satu alur berikut:

| Pilihan menu | Urutan fungsi |
|---|---|
| Dashboard | `admin.menu_admin()` -> `admin.dashboard()` |
| Kelola siswa/tutor/admin | `admin.menu_admin()` -> `admin.menu_kelola(peran, id_admin)` -> `admin.tambah()`, `admin.lihat()`, `admin.cari()`, `admin.ubah()`, `admin.ubah_status()`, atau `admin.reset_password()` |
| Kenaikan kelas | `admin.menu_admin()` -> `admin.kenaikan_kelas()` |
| Tryout / latihan | `admin.menu_admin()` -> `konten.menu_konten(jenis, id_admin, "admin")` -> `konten.buat()` atau `konten.daftar()` -> `konten.detail()` -> pengaturan / subtes dan soal / publikasi / arsip |
| Hasil dan peringkat | `admin.menu_admin()` -> `rekap.menu_rekap(id_admin, "admin")` -> `rekap.rekap_tryout()` atau `rekap.rekap_latihan()` |
| Absensi | `admin.menu_admin()` -> `absensi.menu_absensi(id_admin, "admin")` -> buat sesi dengan `absensi.buat_sesi()` lalu `absensi.detail_sesi()`, atau buka daftar/rekap |
| Vocabulary | `admin.menu_admin()` -> `kosakata.menu_kosakata()` -> tambah, cari/lihat, ubah, hapus, atau impor massal |
| Profil | `admin.menu_admin()` -> `profil.menu_profil(id_admin)` -> `profil.ubah_username()` atau `profil.ganti_password()` |

Saat membuat konten, `konten.detail()` mengarahkan tryout ke `konten.kelola_subtes()` lalu `konten.kelola_soal()` untuk tiap subtes. Untuk latihan, `konten.detail()` langsung ke `konten.kelola_soal()`. Setelah isi lengkap, lanjutkan ke `konten.publikasikan()`. Tryout juga dapat ditandai siap agar terbit pada waktu buka.

### Tutor

Setelah `main.main()` memanggil `menu_tutor.menu_tutor()`:

| Pilihan menu | Urutan fungsi |
|---|---|
| Dashboard | `menu_tutor.menu_tutor()` -> `dashboard.dashboard_tutor(id_tutor)` |
| Tryout / latihan | `menu_tutor.menu_tutor()` -> `konten.menu_konten(jenis, id_tutor, "tutor")` -> `konten.buat()` atau `konten.daftar()` -> `konten.detail()` -> kelola subtes/soal, pengaturan, dan publikasi |
| Hasil dan peringkat | `menu_tutor.menu_tutor()` -> `rekap.menu_rekap(id_tutor, "tutor")` -> `rekap.rekap_tryout()` atau `rekap.rekap_latihan()`; daftar dibatasi ke konten milik tutor |
| Absensi | `menu_tutor.menu_tutor()` -> `absensi.menu_absensi(id_tutor, "tutor")` -> `absensi.buat_sesi()` -> `absensi.detail_sesi()` untuk membagikan kode dan mengelola kehadiran |
| Vocabulary | `menu_tutor.menu_tutor()` -> `kosakata.menu_kosakata()` |
| Profil | `menu_tutor.menu_tutor()` -> `profil.menu_profil(id_tutor)` -> ubah username atau ganti password |

### Siswa

Setelah `main.main()` memanggil `menu_siswa.menu_siswa()`, aplikasi membaca kelas siswa melalui `pengguna.muat()` dan `pengguna.cari_indeks()`. Pilihan menu kemudian berjalan sebagai berikut:

| Pilihan menu | Urutan fungsi |
|---|---|
| Dashboard | `menu_siswa.menu_siswa()` -> `dashboard.dashboard_siswa(id_siswa, kelas)` |
| Tryout | `menu_siswa.menu_siswa()` -> `tryout_siswa.menu_tryout()` -> pilih paket -> `tryout_siswa.buka_tryout()` -> pilih subtes -> `tryout_siswa.mulai_subtes()` -> `tryout_siswa.kerjakan_subtes()` -> selesai/dinilai; hasil melalui `tryout_siswa.lihat_hasil()` |
| Latihan soal | `menu_siswa.menu_siswa()` -> `latihan_siswa.menu_latihan()` -> pilih paket -> `latihan_siswa.buka_latihan()` -> `latihan_siswa.mulai_atau_lanjutkan()` -> `latihan_siswa.kerjakan_latihan()` -> `latihan_siswa.tampilkan_hasil()`; riwayat/hasil lama melalui `latihan_siswa.riwayat()` |
| Absensi | `menu_siswa.menu_siswa()` -> `absensi_siswa.menu_absensi_siswa()` -> masukkan kode melalui `absensi_siswa.absen()` -> `absensi.cari_sesi_dari_kode()` -> `absensi.catat_kehadiran()`; riwayat melalui `absensi_siswa.riwayat()` |
| Vocabulary Game | `menu_siswa.menu_siswa()` -> `game_siswa.menu_game()` -> `game_siswa.main_ronde()` -> simpan skor -> tampilkan riwayat/peringkat |
| Profil | `menu_siswa.menu_siswa()` -> `profil.menu_profil(id_siswa)` -> ubah username atau ganti password |

Semua role kembali ke menu role masing-masing setelah menyelesaikan submenu. Memilih `0. Logout` keluar dari loop menu dan mengakhiri sesi aplikasi.

> Catatan: `siswa.py` dan `tutor.py` berisi alur login/menu versi lama yang terpisah. Keduanya tidak dipanggil oleh `main.py`; alur utama aplikasi adalah yang menggunakan `menu_siswa.py` dan `menu_tutor.py`.

## Kekurangan fitur saat ini

Berikut batasan yang terlihat pada implementasi sekarang (aplikasi berbasis CLI dan penyimpanan CSV):

| Fitur | Kekurangan |
|---|---|
| Tryout | Timer per subtes terus berjalan saat siswa keluar dan tidak dapat dijeda; hanya satu subtes boleh berjalan pada satu waktu; urutan soal tidak diacak; siswa tidak mendapat tampilan peringkat dan skor dapat disembunyikan oleh pengajar. |
| Latihan soal | Jenis soal masih terbatas pada pilihan ganda, pilihan jamak, dan tabel benar/salah; tidak ada batas jumlah percobaan; siswa hanya melihat hasil/riwayat sendiri, bukan peringkat kelas. |
| Absensi | Siswa harus mengetik kode secara manual (belum ada QR); kode berlaku 5 menit sehingga tutor perlu membuat ulang kode bila kedaluwarsa; sistem hanya mencatat kehadiran, belum mencatat status izin/sakit/tidak hadir; rekap persentase hanya menghitung sesi yang memiliki setidaknya satu catatan kehadiran, sehingga sesi tanpa kehadiran tidak masuk penyebut. |
| Vocabulary Game | Format permainan masih satu jenis: 10 soal memilih sinonim dari dua opsi (sinonim atau antonim), tanpa variasi tingkat kesulitan atau tipe soal; perlu minimal 10 kosakata lengkap per bahasa; skor baru tersimpan setelah satu ronde selesai dan jawaban per kata tidak disimpan untuk analisis; peringkat menggunakan skor terbaik saja. |
