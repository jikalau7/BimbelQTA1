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