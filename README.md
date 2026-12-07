# LMS Bimbel QTA (CLI) - Modul Admin

Aplikasi berbasis terminal (Python). Data disimpan sebagai file CSV di folder `data/`
dan diolah dengan **pandas**.

## Menjalankan
    pip install pandas
    python main.py

Saat pertama dijalankan, program membuat akun `admin` dengan password sementara
yang ditampilkan satu kali di layar (wajib diganti saat login pertama).

## Struktur
| File | Isi |
|---|---|
| `main.py` | Login dan pengarah menu per peran |
| `admin.py` | Menu admin, dashboard, kelola pengguna, kenaikan kelas |
| `konten.py` | Tryout dan latihan: pengaturan, subtes, soal, publikasi, arsip |
| `rekap.py` | Hasil dan peringkat tryout, statistik latihan |
| `absensi.py` | Sesi absensi, kode 5 menit, kehadiran, rekap 30 hari |
| `kosakata.py` | Bank kosakata dan impor massal |
| `profil.py` | Lihat akun, ubah username, ganti password (semua peran) |
| `pengguna.py` | Tabel pengguna, hash password, pencarian |
| `penilaian.py` | Aturan nilai per jenis soal |
| `penyimpanan.py` | Baca/tulis CSV dengan pandas, kolom semua tabel |
| `util.py` | Fungsi input dan tampilan bersama |

## Tabel (folder data/)
pengguna, paket_soal, subtes, soal, pengerjaan, sesi_absensi, kehadiran, kosakata.
Tabel `pengerjaan` ditulis oleh sisi siswa (belum ada); rekap admin membacanya.
Format jawaban dan kunci dijelaskan di komentar `penilaian.py`.